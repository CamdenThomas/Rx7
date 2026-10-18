"""overhaul.py - phase 3 of the library (L3, D-576): every staged fact folded into the record, with the full picture.

    python3 02-PROJECTS/00-library/tools/overhaul.py sort  [--dry]    the free first pass (no model)
    python3 02-PROJECTS/00-library/tools/overhaul.py group [--dry]    topic groups -> merge items in the queue
    python3 02-PROJECTS/00-library/tools/overhaul.py run   [--workers N] [--max-usd X] [--minutes M] [--dry]
    python3 02-PROJECTS/00-library/tools/overhaul.py close            duplicates take their canonical's target; pages link

sort - decides what needs no judgement, and writes it on the facts (state, target, note):
  * a fact said again (the same kind, subject, item, value and unit, read from several pages or documents) is a
    duplicate of one canonical copy - the most authoritative document's (docs.tier, then this-car first);
  * a fact already in its home table (a catalogue part number the catalogue holds; a spec whose item and value
    a specs row already states) is a duplicate of that row;
  * a fact nobody needs is rejected, with why: an index or abbreviation line, a caption that only says a drawing
    exists, a page of 12A engine material (the D-620 rule, build_queue.engine_pages), a bulb the car does not use
    (the miniature-lamp catalogue).
group - clusters what is left by home table, system and subject across every document, so one merge worker sees
  every page that speaks of one thing (the 1981, 1982, 1983 and 1985 manuals, the bulletins, the datasheets) and
  the record's existing rows on it together; one merge item per cluster (kind merge, rows = its facts).
run - the manager of the merge workers, a script like run_session.py: each worker (Sonnet, an empty folder, no
  tools) gets the overhaul playbook's worker text, its cluster and the candidate home rows, and answers with one
  JSON block; the manager checks it, writes the new rows through rx7.py (ids issued, source and page filled from
  the facts each row came from), adds sources to the rows facts duplicated, and sets every fact's state.
close - points each fact-duplicate at its canonical's home row, links every page to the rows its facts became
  (pages.rows), and prints what is left (conflicts are raised as blocks by the orchestrating run).

Owns: 00-library facts (state, target, note) and queue (merge items); writes 00-CAR specs, procedures,
procedure_steps, diagnosis, intervals, terminals, catalogue and pages (rows) through rx7.py. Reads 00-CAR docs,
pages, parts and every home table. Workers can touch nothing in the tree.
"""
import argparse
import collections
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LIB, CAR = ROOT / "02-PROJECTS" / "00-library", ROOT / "00-CAR"
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(LIB / "tools"))
import rx7  # noqa: E402
import build_queue as bq  # noqa: E402

RX7 = [sys.executable, str(ROOT / "tools" / "rx7.py")]
SCRATCH = Path("/tmp/rx7-overhaul")
APPLIES_RANK = {"this-car": 0, "unknown": 1, "other-year": 2, "other-model": 3}


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, **kw)


def norm(s):
    return re.sub(r"[^a-z0-9.]+", " ", (s or "").lower()).strip()


def table(area, name):
    return rx7.read_table(area, name)[1]


def write_set(area, tbl, key_col, rows, cols, label):
    """Many rows changed through `rx7.py set --rows` (one checked write); rows: [{key_col: k, col: v}]."""
    if not rows:
        return 0
    SCRATCH.mkdir(exist_ok=True)
    p = SCRATCH / f"set-{tbl}-{label}.txt"
    clean = lambda v: str(v).replace("\t", " ").replace("\n", " ").strip()
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("\t".join([key_col] + cols) + "\n")
        for r in rows:
            fh.write("\t".join(clean(r.get(c, "")) for c in [key_col] + cols) + "\n")
    r = sh(RX7 + ["set", str(area.relative_to(ROOT)), tbl, "--rows", str(p), "--sep", "\t"])
    if r.returncode != 0:
        print(r.stdout[-2000:], r.stderr[-1000:])
        raise SystemExit(f"{tbl}: rx7 set --rows refused ({p})")
    return len(rows)


# ---------------------------------------------------------------------------------------------- sort
INDEX_RX = re.compile(r"\b(index|abbreviation|abbreviations|contents|table of contents)\b", re.I)
CAPTION_RX = re.compile(r"^(drawing shown|shows|figure|fig\.?|illustration|diagram|view|drawing|photo)\b", re.I)
PN_RX = re.compile(r"\b([0-9A-Z]{4}-[0-9A-Z]{2}-[0-9A-Z]{3,5}[A-Z]?)\b")
OTHER_CAR_RX = re.compile(r"\b(626|glc|323|pickup|pick-up|b2000|b2200|b1600|truck|cosmo|luce|rx-?2|rx-?3|rx-?4|13b|cx-?\d|"
                          r"protege|navajo|mpv|929|millenia|nissan|toyota|honda|ford|chevrolet|gm|datsun)\b", re.I)
SWAP_UNUSED = {"body", "lighting", "brakes", "climate", "steering", "suspension", "wheels"}   # the Miata's, not the swap's
ENGINE_ELEC_RX = re.compile(r"\b(sensor|injector|ignit|igniter|coil|spark|ecu|pcm|engine|alternator|generator|charging|starter|starting|"
                            r"fuel pump|crank|cam|oxygen|o2|idle|throttle|coolant|water temp|air ?flow|afm|maf|map|knock|tach|"
                            r"main relay|fan|thermo|oil pressure|purge|solenoid|vss|speed sensor|clutch switch|neutral|ground)", re.I)


def car_bulbs():
    """The trade numbers of the bulbs the car uses, from 00-CAR parts' names and notes."""
    out = set()
    for p in table(CAR, "parts"):
        txt = (p.get("name") or "") + " " + (p.get("note") or "")
        if re.search(r"\b(bulb|lamp|light)\b", txt, re.I):
            out |= set(re.findall(r"\b(\d{2,4}[A-Z]?)\b", txt))
    return out


def sort(dry):
    facts = table(LIB, "facts")
    docs = {d["id"]: d for d in table(CAR, "docs")}
    pages = {p["id"]: p for p in table(CAR, "pages")}
    cat = {}
    for r in table(CAR, "catalogue"):
        cat.setdefault((r.get("part_no") or "").strip(), r["id"])
    specs = collections.defaultdict(list)                 # value -> [(the item's words, id)]
    for r in table(CAR, "specs"):
        specs[norm(r.get("value"))].append((set(norm(r.get("item")).split()), r["id"]))
    stop = {"the", "a", "of", "and", "to", "in", "on", "at", "for", "with", "standard", "spec", "specification"}
    bulbs = car_bulbs()
    engine_page = {}
    out, why = {}, collections.Counter()

    def rank(f):
        d = docs.get(f["page"].split(".")[0], {})
        return (int(d.get("tier") or 5), APPLIES_RANK.get(f["applies"], 1), f["id"])

    canon = {}
    for f in sorted((f for f in facts if f.get("state") == "new"), key=rank):
        fid, kind = f["id"], f["kind"]
        doc = docs.get(f["page"].split(".")[0], {})
        pg = pages.get(f["page"], {})
        if f["page"] not in engine_page:
            engine_page[f["page"]] = bool(doc) and bq.engine_pages(doc, [pg]) if pg else False
        text = " ".join([f.get("subject", ""), f.get("item", ""), f.get("context", "")])
        if engine_page[f["page"]]:
            if bq.ls_doc(doc):
                out[fid] = ("rejected", "", "the LS swap's documents, reference only since the BP (D-632)")
                why["LS documents"] += 1
                continue
            if bq.miata_keep(doc) is not None:
                out[fid] = ("rejected", "", "a Miata page the BP swap does not need (D-634)")
                why["Miata page the swap does not need"] += 1
                continue
            if (f.get("system") or "") in ("engine", "ignition", "transmission", ""):
                out[fid] = ("rejected", "", "engine material that leaves with the 12A (D-620): not folded in")
                why["12A engine material"] += 1
                continue
        owner = doc.get("owner") or "00-CAR"
        if f["applies"] == "other-model":
            if owner == "01-engine" and f.get("system") in SWAP_UNUSED:
                out[fid] = ("rejected", "", "the Miata's %s: the swap takes only the engine, its 5-speed and their drive" % f["system"])
                why["the Miata's systems the swap does not use"] += 1
                continue
            if owner == "01-engine" and f.get("system") == "electrical" and not ENGINE_ELEC_RX.search(text + " " + f.get("value", "")):
                out[fid] = ("rejected", "", "the Miata's body wiring: the swap wires only the engine (01-engine bp_devices)")
                why["the Miata's body wiring"] += 1
                continue
            if owner == "00-CAR" and (OTHER_CAR_RX.search(text + " " + f.get("value", "")) or
                                      re.search(r"cross reference|valve catalog", doc.get("title") or "", re.I)):
                out[fid] = ("rejected", "", "another vehicle's, in a reference for this car: nothing this car or a project fits")
                why["another vehicle in the car's references"] += 1
                continue
            if owner == "03-cad":
                out[fid] = ("rejected", "", "a 3D-model library sheet: its dimensions live in 03-cad's models")
                why["3D-model library sheet"] += 1
                continue
        if kind in ("note", "catalogue") and INDEX_RX.search(f.get("subject", "") + " " + f.get("context", "")) and \
                not PN_RX.search(f.get("value", "")):
            out[fid] = ("rejected", "", "an index or abbreviation line: the rows it points at hold the facts")
            why["index or abbreviation line"] += 1
            continue
        if kind == "note" and re.search(r"index page|page/line", f.get("item", ""), re.I):
            out[fid] = ("rejected", "", "an index line")
            why["index or abbreviation line"] += 1
            continue
        if kind == "figure" and CAPTION_RX.search(f.get("item", "")) and not re.search(r"\d", f.get("value", "")):
            out[fid] = ("rejected", "", "a caption that only says what a drawing shows; the facts it fixes are their own rows")
            why["drawing caption"] += 1
            continue
        if (doc.get("title") or "").lower().startswith("candela"):
            num = re.match(r"\s*(\d{2,4}[A-Z]?)\b", f.get("subject", "") or f.get("item", ""))
            if not num or num.group(1) not in bulbs:
                out[fid] = ("rejected", "", "a bulb the car does not use (the miniature-lamp catalogue)")
                why["bulb the car does not use"] += 1
                continue
        if kind == "catalogue":
            pns = PN_RX.findall(f.get("value", "") + " " + f.get("item", ""))
            hit = next((cat[p] for p in pns if p in cat), None)
            if hit:
                out[fid] = ("duplicate", f"catalogue:{hit}", "the catalogue holds this part number")
                why["in the catalogue already"] += 1
                continue
        if kind in ("spec", "dimension") and norm(f.get("value")):
            want = set(norm(f.get("subject", "") + " " + f.get("item", "")).split()) - stop
            hit = next((sid for words, sid in specs.get(norm(f.get("value")), []) if want and want <= words), None)
            if hit:
                out[fid] = ("duplicate", f"specs:{hit}", "a specs row states this item and value")
                why["in specs already"] += 1
                continue
        key = (kind, norm(f.get("subject")), norm(f.get("item")), norm(f.get("value")), norm(f.get("unit")),
               "other" if f["applies"] in ("other-year", "other-model") else "car")
        if key in canon and norm(f.get("value")) + norm(f.get("item")):
            out[fid] = ("duplicate", "", f"the same fact as {canon[key]} (its target is set once that is merged)")
            why["said again (fact-duplicate)"] += 1
            continue
        canon[key] = fid
    left = sum(1 for f in facts if f.get("state") == "new") - len(out)
    for k, v in why.most_common():
        print(f"  {v:6d}  {k}")
    print(f"sorted {len(out)} of {sum(1 for f in facts if f.get('state') == 'new')} new facts; {left} left for the merge workers")
    if dry:
        return 0
    rows = [{"id": fid, "state": st, "target": tg, "note+": nt} for fid, (st, tg, nt) in out.items()]
    write_set(LIB, "facts", "id", rows, ["state", "target", "note+"], "sort")
    return 0

# --------------------------------------------------------------------------------------------- group
HOME = {"spec": "specs", "dimension": "specs", "step": "procedures", "procedure": "procedures", "diagnosis": "diagnosis",
        "interval": "intervals", "terminal": "terminals", "circuit": "circuits", "catalogue": "catalogue", "part": "catalogue",
        "figure": "notes", "note": "notes", "issue": "issues"}
STOP = set("""the a an of and to in on at for with by from front rear left right upper lower inner outer no assy assembly set kit
fig figure page section step steps check checking inspection inspect removal remove installation install replacement replace
type system unit part parts 1 2 3 4 5 6 7 8 9 0 lh rh r l side main sub""".split())
MAX_GROUP = 60


def owner_class(f, docs):
    d = docs.get(f["page"].split(".")[0], {})
    o = d.get("owner") or "00-CAR"
    return {"01-engine": "swap", "02-electrical": "elec", "03-cad": "cad"}.get(o, "car")


def sig(subject):
    words = [w for w in norm(re.sub(r"\b\d{3,5}[A-Z]{0,2}-\d\b|fig\.? ?[\w-]+", " ", subject or "")).split()
             if w not in STOP and not w.replace(".", "").isdigit() and len(w) > 1]
    return " ".join(words[:2]) or "-"


def groups(facts, docs):
    """[(label, [fact rows])]: clusters by home, owner class, system and subject, packed to MAX_GROUP."""
    base = collections.defaultdict(list)
    for f in facts:
        topic = sig(f.get("subject"))
        if HOME[f["kind"]] == "catalogue":                   # a catalogue's cluster is its figure (1040A-1, 6132AC-1)
            m = re.search(r"\b(\d{4}[A-Z]{0,2})-?\d?\b", f.get("subject", "") + " " + f.get("context", ""))
            topic = m.group(1) if m else topic
        base[(HOME[f["kind"]], owner_class(f, docs), f.get("system") or "-", topic)].append(f)
    by_shelf = collections.defaultdict(list)
    for k, fs in base.items():
        by_shelf[k[:3]].append((k[3], sorted(fs, key=lambda f: (f["page"], f["id"]))))
    out = []
    for shelf, clusters in sorted(by_shelf.items()):
        cur, names = [], []
        for name, fs in sorted(clusters):
            while len(fs) > MAX_GROUP:                       # a big cluster in chunks, page order kept
                out.append(("%s %s %s: %s" % (shelf + (name,)), fs[:MAX_GROUP]))
                fs = fs[MAX_GROUP:]
            if cur and len(cur) + len(fs) > MAX_GROUP:
                out.append(("%s %s %s: %s" % (shelf + (", ".join(names[:4]) + (" ..." if len(names) > 4 else ""),)), cur))
                cur, names = [], []
            cur += fs
            names.append(name)
        if cur:
            out.append(("%s %s %s: %s" % (shelf + (", ".join(names[:4]) + (" ..." if len(names) > 4 else ""),)), cur))
    return out


def ranges(ids):
    """F-000101..F-000134 F-000140 - the facts ids as runs."""
    nums = sorted(int(i.split("-")[1]) for i in ids)
    out, start, prev = [], None, None
    for n in nums:
        if start is None:
            start = prev = n
        elif n == prev + 1:
            prev = n
        else:
            out.append((start, prev))
            start = prev = n
    if start is not None:
        out.append((start, prev))
    return " ".join("F-%06d" % a if a == b else "F-%06d..F-%06d" % (a, b) for a, b in out)


def expand(spec):
    out = []
    for part in (spec or "").split():
        a, _, b = part.partition("..")
        x, y = int(a.split("-")[1]), int((b or a).split("-")[1])
        out += ["F-%06d" % n for n in range(x, y + 1)]
    return out


def group(dry):
    facts = [f for f in table(LIB, "facts") if f.get("state") == "new"]
    docs = {d["id"]: d for d in table(CAR, "docs")}
    taken = set()
    for q in table(LIB, "queue"):
        if q.get("kind") == "merge" and q.get("state") in ("open", "claimed"):   # a fact a finished item left undecided is grouped again
            taken |= set(expand(q.get("rows")))
    facts = [f for f in facts if f["id"] not in taken]
    gs = groups(facts, docs)
    sizes = collections.Counter(len(fs) // 10 * 10 for _, fs in gs)
    by_home = collections.Counter(lbl.split()[0] for lbl, _ in gs)
    print(f"{len(gs)} merge groups for {len(facts)} facts; by home {dict(by_home)}; sizes {sorted(sizes.items())}")
    for lbl, fs in gs[:5] + gs[len(gs) // 2: len(gs) // 2 + 5]:
        print(f"  {len(fs):3d}  {lbl[:110]}")
    if dry:
        return 0
    SCRATCH.mkdir(exist_ok=True)
    p = SCRATCH / "merge-items.txt"
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("id\tpriority\tkind\tsection\tbrief\tstate\tmodel\trows\n")
        for lbl, fs in gs:
            home = lbl.split()[0]
            m = "haiku" if home in ("catalogue", "notes") else "sonnet"
            fh.write("\t".join(["next", "300", "merge", lbl[:200].replace("\t", " "),
                                 f"Fold {len(fs)} facts about one topic into {home} (playbook overhaul).", "open", m,
                                 ranges([f["id"] for f in fs])]) + "\n")
    r = sh(RX7 + ["add", "02-PROJECTS/00-library", "queue", "--rows", str(p), "--sep", "\t"])
    print(r.stdout.strip()[-300:] or r.stderr[-300:])
    return 0 if r.returncode == 0 else 1

# ----------------------------------------------------------------------------------------------- run
WORK = Path("/tmp/rx7-overhaul-work")
CLAUDE = shutil.which("claude") or str(Path.home() / ".local/bin/claude")
CHEAP_HOMES = {"catalogue", "notes"}          # transcription and triage: Haiku; judgement: Sonnet
ITEM_TIMEOUT = 15 * 60
SYSTEMS = None


def words(*txt):
    return {w for w in norm(" ".join(t or "" for t in txt)).split() if w not in STOP and len(w) > 2 and not w.isdigit()}


class Ctx:
    """The record as the manager needs it, read once per ingest (the tables change as items land)."""

    def __init__(self):
        self.docs = {d["id"]: d for d in table(CAR, "docs")}
        self.pages = {p["id"]: p for p in table(CAR, "pages")}
        self.src = {s["id"]: s for s in table(CAR, "sources")}
        self.parts = table(CAR, "parts")
        self.part_ids = {p["id"] for p in self.parts}
        self.systems = {r["id"] for r in table(CAR, "systems")}
        self.tables = {t: table(CAR, t) for t in ("specs", "procedures", "procedure_steps", "diagnosis", "intervals",
                                                    "terminals", "catalogue", "circuit_paths")}

    def doc_of(self, f):
        return self.docs.get(f["page"].split(".")[0], {})

    def printed(self, f):
        pg = self.pages.get(f["page"], {})
        return (pg.get("printed") or "").strip() or "PDF %s" % (pg.get("n") or f["page"].split(".")[1].lstrip("0"))


def candidates(ctx, home, fs):
    """The record's rows a group's facts might already be in, and the parts they might name."""
    want = words(*[f.get("subject", "") + " " + f.get("item", "") for f in fs])
    sysset = {f.get("system") for f in fs if f.get("system")}

    def top(rows, text, n, sysf=None):
        sc = []
        for r in rows:
            ov = len(want & words(text(r)))
            if ov and (sysf is None or not sysset or (r.get(sysf) or "") in sysset | {""}):
                sc.append((-ov, r.get("id", "")))
        keep = {k for _, k in sorted(sc)[:n]}
        return [r for r in rows if r.get("id") in keep]
    out = []
    T = ctx.tables
    if home in ("specs", "notes", "issues", "circuits"):
        for r in top(T["specs"], lambda r: r.get("item"), 60, "system"):
            out.append("specs:%s | %s | %s %s | applies=%s | %s" % (r["id"], r.get("item"), r.get("value"), r.get("unit"), r.get("applies"), (r.get("note") or "")[:80]))
    if home in ("procedures", "notes", "diagnosis", "issues"):
        steps = collections.Counter(r.get("procedure") for r in T["procedure_steps"])
        for r in top(T["procedures"], lambda r: r.get("title"), 25):
            out.append("procedures:%s | %s | applies=%s | %d steps" % (r["id"], r.get("title"), r.get("applies"), steps[r["id"]]))
    if home in ("diagnosis", "issues"):
        for r in top(T["diagnosis"], lambda r: (r.get("symptom") or "") + " " + (r.get("cause") or ""), 30):
            out.append("diagnosis:%s | %s | %s | %s" % (r["id"], r.get("symptom"), r.get("cause"), r.get("remedy")))
    if home == "intervals":
        for r in T["intervals"]:
            out.append("intervals:%s | %s | %s mi | %s months | applies=%s" % (r["id"], r.get("item"), r.get("every_miles"), r.get("every_months"), r.get("applies")))
    if home in ("terminals", "circuits"):
        for r in top(T["terminals"], lambda r: (r.get("part") or "") + " " + (r.get("function") or "") + " " + (r.get("to") or ""), 40):
            out.append("terminals:%s | part %s | %s | %s | wire %s | to %s" % (r["id"], r.get("part"), r.get("terminal"), r.get("function"), r.get("wire"), r.get("to")))
    if home == "circuits":
        for r in top(T["circuit_paths"], lambda r: (r.get("what") or "") + " " + (r.get("from") or "") + " " + (r.get("to") or ""), 40):
            out.append("circuit_paths:%s | %s | wire %s | %s -> %s | fuse %s" % (r["id"], r.get("what"), r.get("wire"), r.get("from"), r.get("to"), r.get("fuse")))
    if home == "catalogue":
        figs = {m for f in fs for m in re.findall(r"\b(\d{4}[A-Z]{0,2}-\d)\b", f.get("subject", "") + " " + f.get("context", ""))}
        rows = [r for r in T["catalogue"] if r.get("figure") in figs][:120]
        for r in rows:
            out.append("catalogue:%s | %s | %s | %s | qty %s | fits %s" % (r["id"], r.get("figure"), r.get("description"), r.get("part_no"), r.get("qty"), r.get("fits")))
    parts = sorted(((len(want & words(p.get("name"))), p["id"], p.get("name"), p.get("system")) for p in ctx.parts), reverse=True)
    plist = ["%s | %s | %s" % (i, n, sy) for ov, i, n, sy in parts[:25] if ov]
    return out, plist


def instructions():
    t = (ROOT / "tools/doc/playbooks/overhaul.md").read_text(encoding="utf-8")
    return t.split("\n---\n", 1)[1].strip()


def group_facts(q):
    ids = set(expand(q.get("rows")))
    return [f for f in table(LIB, "facts") if f["id"] in ids and f.get("state") == "new"]


INDEX_WHY = "a body or engine index line (a name, its 5-digit index number, its drawing location): the part line in its figure holds the part"


def index_line(f):
    return f["page"].split(".")[0] in ("DOC-063", "DOC-064") and re.fullmatch(r"\d{5}", (f.get("value") or "").strip())


def prepare(ctx, q):
    fs = group_facts(q)
    idx = [f for f in fs if index_line(f)]
    if idx:
        write_set(LIB, "facts", "id", [{"id": f["id"], "state": "rejected", "target": "", "note+": INDEX_WHY} for f in idx],
                  ["state", "target", "note+"], q["id"] + "-index")
        fs = [f for f in fs if not index_line(f)]
    home = (q.get("section") or "").split()[0]
    cands, plist = candidates(ctx, home, fs)
    d = WORK / q["id"]
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    lines = []
    for f in fs:
        doc = ctx.doc_of(f)
        lines.append(" | ".join([f["id"], "%s %s (%s)" % (doc.get("source", ""), (doc.get("title") or "")[:45], doc.get("scope", "")),
                                 "p." + ctx.printed(f), f["kind"], f.get("system", ""), f.get("subject", ""), f.get("item", ""),
                                 f.get("value", ""), f.get("unit", ""), f.get("context", ""), f.get("applies", ""), f.get("note", "")[:120]]))
    prompt = (instructions() + f"\n\n## Your group: {q['id']} - {q.get('section', '')}\n\n"
              "FACTS (id | source, document (whom it describes) | page | kind | system | subject | item | value | unit | context | applies as read | note):\n"
              + "\n".join(lines) + "\n\nEXISTING (rows the record has on this topic; key | fields):\n" + ("\n".join(cands) or "(none)")
              + "\n\nPARTS (this car's parts: id | name | system):\n" + ("\n".join(plist) or "(none)") + "\n")
    (d / "prompt.md").write_text(prompt, encoding="utf-8")
    return d, prompt, fs


def launch(q, d, prompt):
    m = q.get("model") or "sonnet"
    cmd = [CLAUDE, "-p", prompt, "--model", m, "--effort", "low" if m == "haiku" else "medium",
           "--max-budget-usd", q.get("cap_usd") or ("0.15" if m == "haiku" else "0.60"), "--output-format", "json",
           "--allowedTools", "Read"]
    return subprocess.Popen(cmd, cwd=d, stdin=subprocess.DEVNULL, stdout=open(d / "answer.json", "w"),
                            stderr=open(d / "stderr.txt", "w"), env=dict(os.environ))


APPLIES_MAP = {"": "", "this-car": "", "this car": "", "blank": "", "other-car": "other-car", "other-year": "other-car",
               "not-fitted": "not-fitted", "other-model": "not-fitted", "replaced": "replaced"}
FIELDS = {"specs": ["category", "item", "value", "unit", "system", "part", "applies", "note"],
          "procedures": ["system", "title", "when", "tools", "applies"],
          "diagnosis": ["system", "symptom", "cause", "check", "remedy", "part", "applies", "note"],
          "intervals": ["item", "every_miles", "every_months", "spec", "applies", "note"],
          "terminals": ["part", "terminal", "function", "inside", "wire", "to", "note"],
          "catalogue": ["figure", "figure_title", "dcode", "description", "part_no", "qty", "model", "remarks", "fits", "fits_why"]}


def json_block(text):
    m = re.search(r"```json\s*\n(.*?)```", text, re.S)
    raw = m.group(1) if m else text[text.find("{"): text.rfind("}") + 1]
    return json.loads(raw)


def ingest(ctx, q, answer, usage, fs):
    """Check a worker's answer and write it. Returns (state, n facts settled, result text)."""
    byid = {f["id"]: f for f in fs}
    try:
        a = json_block(answer)
    except Exception as e:
        return "failed", 0, "answer is not one JSON block: %s" % str(e)[:120]
    seen, fact_set, adds, src_add, note_add = set(), [], collections.defaultdict(list), {}, {}
    T = ctx.tables
    keys = {t: {r.get("id") for r in rows} for t, rows in T.items()}

    def srcpage(fids):
        ss, pp = [], []
        for fid in fids:
            f = byid.get(fid)
            if not f:
                continue
            sid = ctx.doc_of(f).get("source", "")
            if sid and sid not in ss:
                ss.append(sid)
            pp.append((sid, ctx.printed(f)))
        if len(ss) <= 1:
            page = ", ".join(dict.fromkeys(p for _, p in pp))
            page = ("p." + page) if page and not page.startswith("PDF") else page
        else:
            page = "; ".join("%s p.%s" % (s, ", ".join(dict.fromkeys(p for s2, p in pp if s2 == s))) for s in ss)
        cred = min((ctx.src.get(s, {}).get("credibility") or "secondary" for s in ss), default="secondary",
                   key=lambda c: {"primary": 0, "secondary": 1, "tertiary": 2}.get(c, 1))
        return ",".join(ss), page, {"primary": "primary", "secondary": "secondary"}.get(cred, "unverified")

    def take(fids, state, target, note=""):
        for fid in fids or []:
            if fid in byid and fid not in seen:
                seen.add(fid)
                fact_set.append({"id": fid, "state": state, "target": target, "note+": note})

    new_specs = []
    next_ids = {}

    def fresh(tbl, seed=None):
        lst = next_ids.setdefault(tbl, [])
        if not lst:
            base = keys[tbl] | set(seed or [])
            lst.extend(rx7.next_keys(base, 400) or [])
        k = lst.pop(0)
        keys[tbl].add(k)
        return k
    for r in a.get("rows", []):
        tbl, fl = r.get("table"), dict(r.get("fields") or {})
        if tbl not in FIELDS:
            continue
        fids = [x for x in (r.get("facts") or []) if x in byid and x not in seen]
        step_fids = [x for st in (r.get("steps") or []) for x in (st.get("facts") or []) if x in byid and x not in seen]
        allf = fids + step_fids
        if not allf:
            continue
        source, page, conf = srcpage(allf)
        row = {c: str(fl.get(c, "") if fl.get(c) is not None else "").strip() for c in FIELDS[tbl]}
        for c in row:                                  # 00-CAR never cites a decision or a block (CLAUDE.md 1)
            row[c] = re.sub(r"[,;(]?\s*\b(D-\d{3,4}|block (?:\d{2}|CAR|REF|APP|VER)\.\d{2,3})\b\)?", "", row[c]).strip(" ,;")
        if "applies" in row:
            row["applies"] = APPLIES_MAP.get(row["applies"].lower(), "")
        if "system" in row and row["system"] not in ctx.systems:
            row["system"] = ""
        if "part" in row and row["part"] not in ctx.part_ids:
            row["part"] = ""
        if tbl == "specs":
            if not row["item"]:
                continue
            row.update(id=fresh("specs"), source=source, page=page, confidence=conf)
        elif tbl == "diagnosis":
            if not row["symptom"]:
                continue
            row.update(id=fresh("diagnosis", ["DG-000"]), source=source, page=page)
        elif tbl == "intervals":
            slug = re.sub(r"[^a-z0-9]+", "-", row["item"].lower()).strip("-")[:30] or "interval"
            k, n = slug, 2
            while k in keys["intervals"]:
                k, n = "%s-%d" % (slug, n), n + 1
            keys["intervals"].add(k)
            for c in ("every_miles",):
                row[c] = re.sub(r"[^\d]", "", row[c])
            row["every_months"] = re.sub(r"[^\d.]", "", row["every_months"])
            row.update(id=k, source=source)
        elif tbl == "terminals":
            if not row["part"] or not row["terminal"]:
                take(allf, "rejected", "", "a terminal of a part the car's parts list does not name")
                continue
            k = "%s-%s" % (row["part"], re.sub(r"[^A-Za-z0-9+]+", "", row["terminal"]))
            if k in keys["terminals"]:
                take(allf, "duplicate", "terminals:" + k, "")
                continue
            keys["terminals"].add(k)
            row.update(id=k, source=source, page=page)
        elif tbl == "catalogue":
            docid = byid[allf[0]]["page"].split(".")[0]
            book = {"DOC-063": "BI", "DOC-064": "EC"}.get(docid)
            if not book or not row["description"]:
                take(allf, "rejected", "", "a part number outside the FB microfiche with no project use")
                continue
            if not row["part_no"]:
                take(allf, "rejected", "", INDEX_WHY)
                continue
            if not row["figure"]:
                m = re.search(r"\b(\d{4}[A-Z]{0,2}-\d)\b", " ".join(byid[x].get("subject", "") + " " + byid[x].get("context", "") for x in allf))
                if not m:
                    take(allf, "rejected", "", "a part line whose figure the page does not show")
                    continue
                row["figure"] = m.group(1)
            pg = re.sub(r"[^\d]", "", ctx.printed(byid[allf[0]])) or byid[allf[0]]["page"].split(".")[1]
            n = 1
            while "%s-%03d-%02d" % (book, int(pg), n) in keys["catalogue"]:
                n += 1
            k = "%s-%03d-%02d" % (book, int(pg), n)
            keys["catalogue"].add(k)
            row["fits"] = row["fits"] if row["fits"] in ("yes", "no", "unclear") else "unclear"
            row.update(id=k, book=book, page=str(int(pg)))
        elif tbl == "procedures":
            if not row["title"]:
                continue
            k = fresh("procedures")
            row.update(id=k, source=source)
            for i, st in enumerate(sorted(r.get("steps") or [], key=lambda st: int(st.get("n") or 0)), 1):
                sf = [x for x in (st.get("facts") or []) if x in byid and x not in seen]
                if not st.get("do"):
                    continue
                adds["procedure_steps"].append({"id": "%s.%02d" % (k, i), "procedure": k, "n": str(i), "do": str(st.get("do"))[:200],
                                                "how": str(st.get("how") or ""), "expect": str(st.get("expect") or ""),
                                                "caution": str(st.get("caution") or ""),
                                                "page": srcpage(sf)[1] if sf else page})
                take(sf, "merged", "procedure_steps:%s.%02d" % (k, i))
        adds[tbl].append(row)
        take(fids, "merged", "%s:%s" % (tbl, row["id"]))
    for e in a.get("existing", []):
        tgt = str(e.get("target") or "")
        tbl, _, key = tgt.partition(":")
        if tbl not in keys or key not in keys[tbl]:
            continue
        fids = [x for x in (e.get("facts") or []) if x in byid and x not in seen]
        if not fids:
            continue
        s_, p_, _ = srcpage(fids)
        if tbl in ("specs", "procedures", "diagnosis", "intervals", "terminals"):
            src_add.setdefault((tbl, key), set()).update(x for x in s_.split(",") if x)
        if e.get("note_add") and tbl in ("specs", "diagnosis", "terminals", "intervals"):
            note_add[(tbl, key)] = str(e["note_add"])[:300]
        take(fids, "duplicate", tgt)
    for c in a.get("conflicts", []):
        take(c.get("facts"), "conflict", str(c.get("target") or ""), str(c.get("note") or "")[:300])
    for rj in a.get("rejected", []):
        take(rj.get("facts"), "rejected", "", str(rj.get("why") or "")[:200])
    # write: new rows table by table, then the sources the duplicates add, then every fact's state
    refused = []
    cols_of = {t: [c["column"] for c in rx7.schema(CAR)[1][t]] for t in list(FIELDS) + ["procedure_steps"]}
    for tbl in ("specs", "procedures", "procedure_steps", "diagnosis", "intervals", "terminals", "catalogue"):
        rows = adds.get(tbl)
        if not rows:
            continue
        SCRATCH.mkdir(exist_ok=True)
        pth = WORK / q["id"] / ("add-%s.txt" % tbl)
        cols = [c for c in cols_of[tbl] if any(c in r for r in rows)]
        with open(pth, "w", encoding="utf-8") as fh:
            fh.write("\t".join(cols) + "\n")
            for r in rows:
                fh.write("\t".join(str(r.get(c, "")).replace("\t", " ").replace("\n", " ").strip() for c in cols) + "\n")
        res = sh(RX7 + ["add", "00-CAR", tbl, "--rows", str(pth), "--sep", "\t"])
        if res.returncode != 0:
            refused.append("%s refused: %s" % (tbl, (res.stdout + res.stderr).strip().replace("\n", " ")[-200:]))
            gone = {"%s:%s" % (tbl, r["id"]) for r in rows}
            if tbl == "procedures":
                gone |= {"procedure_steps:" + r["id"] for r in adds.get("procedure_steps", [])}
                adds["procedure_steps"] = []
            for x in fact_set:
                if x["target"] in gone:
                    seen.discard(x["id"])
            fact_set[:] = [x for x in fact_set if x["target"] not in gone]
            adds[tbl] = []
    for tbl in ("specs", "procedures", "diagnosis", "intervals", "terminals"):
        ups = []
        for (t, key), ss in src_add.items():
            if t != tbl:
                continue
            row = next((r for r in T[tbl] if r.get("id") == key), {})
            have = [x.strip() for x in (row.get("source") or "").split(",") if x.strip()]
            more = [x for x in sorted(ss) if x not in have]
            u = {"id": key}
            if more:
                u["source"] = ",".join(have + more)
            if (t, key) in note_add:
                u["note+"] = note_add[(t, key)]
            if len(u) > 1:
                ups.append(u)
        for (t, key), nt in note_add.items():
            if t == tbl and not any(u["id"] == key for u in ups):
                ups.append({"id": key, "note+": nt})
        by_cols = collections.defaultdict(list)          # one write per column set: a row never gets a blank it did not ask for
        for u in ups:
            by_cols[tuple(sorted(c for c in u if c != "id"))].append(u)
        for cols, us in by_cols.items():
            write_set(CAR, tbl, "id", us, list(cols), "%s-%s" % (q["id"], "-".join(cols).replace("+", "p")))
    missing = [f["id"] for f in fs if f["id"] not in seen]
    write_set(LIB, "facts", "id", fact_set, ["state", "target", "note+"], q["id"])
    n_new = sum(len(v) for v in adds.values())
    cnt = collections.Counter(x["state"] for x in fact_set)
    res = "%d facts: %s; %d new rows" % (len(fact_set), ", ".join("%d %s" % (v, k) for k, v in cnt.most_common()), n_new) + \
          ("; %d undecided (left new)" % len(missing) if missing else "") + ("; " + "; ".join(refused) if refused else "")
    return ("done" if not missing or len(missing) < len(fs) // 4 else "failed"), len(fact_set), res


def finish(q, state, result, usage):
    tok_in = sum(int(usage.get(k) or 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
    sh(RX7 + ["finish", "02-PROJECTS/00-library", q["id"], "state=%s" % state, "result=%s" % result[:300],
              "tok_in=%d" % tok_in, "tok_out=%s" % (usage.get("output_tokens") or 0), "cost_usd=%.4f" % usage.get("_cost", 0)])


def harvest(ctx, q, d, fs):
    try:
        raw = (d / "answer.json").read_text(encoding="utf-8")
        j = json.loads(raw[raw.index("{"):])
    except Exception:
        finish(q, "failed", "worker crashed", {})
        return "failed", 0, 0.0
    usage = dict(j.get("usage") or {})
    usage["_cost"] = float(j.get("total_cost_usd") or 0)
    if j.get("is_error") or j.get("subtype") != "success":
        finish(q, "failed", "worker stopped: %s" % j.get("subtype"), usage)
        return "failed", 0, usage["_cost"]
    st, n, res = ingest(ctx, q, j.get("result") or "", usage, fs)
    finish(q, st, res, usage)
    return st, n, usage["_cost"]


def claim(agent, model=None):
    cmd = RX7 + ["claim", "02-PROJECTS/00-library", "--kind", "merge", "--agent", agent] + (["--model", model] if model else [])
    r = sh(cmd)
    if r.returncode != 0:
        return None
    qid = re.search(r"^id\s+(Q-\d+)", r.stdout, re.M).group(1)
    return next(q for q in table(LIB, "queue") if q["id"] == qid)


def run(a):
    qs = [q for q in table(LIB, "queue") if q.get("kind") == "merge" and q.get("state") == "open"]
    if a.dry:
        est = {"haiku": 0.015, "sonnet": 0.08}
        tot = sum(est.get(q.get("model"), 0.08) for q in qs)
        print("%d open merge items (%s); predicted about $%.2f" % (len(qs), dict(collections.Counter(q.get("model") for q in qs)), tot))
        return 0
    WORK.mkdir(exist_ok=True)
    stop_at = time.time() + a.minutes * 60
    session = time.strftime("o%m%d%H%M")
    running, done, spent, k = {}, [], 0.0, 0
    ledger = collections.Counter()
    while True:
        caps = sum(float(q.get("cap_usd") or 0.6) for q, *_ in running.values())
        can_start = time.time() < stop_at and (not a.max_usd or spent + caps < a.max_usd)
        while can_start and len(running) < a.workers:
            k += 1
            q = claim("%s-w%d" % (session, k), a.model)
            if not q:
                can_start = False
                break
            ctx = Ctx()
            d, prompt, fs = prepare(ctx, q)
            if not fs:
                finish(q, "done", "no facts left new", {})
                continue
            running[q["id"]] = (q, d, fs, launch(q, d, prompt), time.time())
            print("start  %s %-6s %3d facts  %s" % (q["id"], q.get("model"), len(fs), q.get("section", "")[:70]), flush=True)
        for qid in list(running):
            q, d, fs, proc, t0 = running[qid]
            if proc.poll() is None and time.time() - t0 < ITEM_TIMEOUT:
                continue
            if proc.poll() is None:
                proc.kill()
            st, n, cost = harvest(Ctx(), q, d, fs)
            spent += cost
            ledger[st] += 1
            ledger["facts"] += n
            done.append(qid)
            del running[qid]
            print("%-6s %s %3d facts  $%.4f  (run $%.2f)" % (st, qid, n, cost, spent), flush=True)
        if not running and not can_start:
            break
        time.sleep(2)
    print("\noverhaul %s: %d done, %d failed, %d facts settled, $%.2f" % (session, ledger["done"], ledger["failed"], ledger["facts"], spent))
    if done:
        sh(RX7 + ["log", "02-PROJECTS/00-library", "overhaul",
                  "overhaul run %s: %d merge items done, %d failed, %d facts settled, $%.2f" % (session, ledger["done"], ledger["failed"], ledger["facts"], spent)] + sorted(done)[:1])
    return 0


# --------------------------------------------------------------------------------------------- close
def close(dry):
    """Fact-duplicates take their canonical's target; every page lists the rows its facts became; what is left."""
    facts = table(LIB, "facts")
    byid = {f["id"]: f for f in facts}
    ups = []
    for f in facts:
        if f.get("state") != "duplicate" or f.get("target"):
            continue
        m = re.search(r"the same fact as (F-\d+)", f.get("note") or "")
        c = byid.get(m.group(1)) if m else None
        hops = 0
        while c and c.get("state") == "duplicate" and not c.get("target") and hops < 5:
            m2 = re.search(r"the same fact as (F-\d+)", c.get("note") or "")
            c, hops = (byid.get(m2.group(1)) if m2 else None), hops + 1
        if c and c.get("target"):
            ups.append({"id": f["id"], "state": "duplicate", "target": c["target"]})
        elif c and c.get("state") == "rejected":
            ups.append({"id": f["id"], "state": "rejected", "target": "", "note+": "rejected with its canonical %s" % c["id"]})
    print("fact-duplicates pointed at their canonical's row: %d" % len(ups))
    if ups and not dry:
        write_set(LIB, "facts", "id", ups, ["state", "target", "note+"], "close")
        facts = table(LIB, "facts")
    links = collections.defaultdict(list)
    for f in facts:
        t = f.get("target") or ""
        if f.get("state") in ("merged", "duplicate") and t:
            if t not in links[f["page"]]:
                links[f["page"]].append(t)
    pages = {p["id"]: p for p in table(CAR, "pages")}
    pu = []
    for pid, ts in links.items():
        if pid not in pages:
            continue
        have = [x.strip() for x in (pages[pid].get("rows") or "").split() if x.strip()]
        new = have + [x for x in ts if x not in have]
        if new != have:
            pu.append({"id": pid, "rows": " ".join(new[:80])})
    print("pages linked to their rows: %d" % len(pu))
    if pu and not dry:
        write_set(CAR, "pages", "id", pu, ["rows"], "close")
    st = collections.Counter(f.get("state") for f in table(LIB, "facts"))
    print("facts now: " + ", ".join("%d %s" % (v, k) for k, v in st.most_common()))
    return 0 if not st.get("new") else 2


def conflicts(dry):
    """Every conflict written onto the row it disagrees with (00-library D-660): the row keeps its value - the most
    authoritative source's, as the merge chose it - and its note (catalogue: remarks) gains "Sources disagree: ...",
    so a reader sees the other figure and where it was printed. A conflict a worker aimed at a row it was making
    ("r3", "new ...") is resolved through the facts its note names. Facts stay state conflict, target the row."""
    facts = table(LIB, "facts")
    byid = {f["id"]: f for f in facts}
    col = {"specs": "note", "intervals": "note", "diagnosis": "note", "terminals": "note", "catalogue": "remarks"}
    keys = {t: {r["id"] for r in table(CAR, t)} for t in col}
    fixed, adds, left = [], collections.defaultdict(list), 0
    group_of = {}
    for q in table(LIB, "queue"):
        if q.get("kind") == "merge":
            ids = expand(q.get("rows"))
            for x in ids:
                group_of[x] = ids
    for f in facts:
        if f.get("state") != "conflict":
            continue
        t = f.get("target") or ""
        tb, _, k = t.partition(":")
        if not (tb in keys and k in keys[tb]):
            t = ""
            for ref in re.findall(r"F-\d{6}", f.get("note") or ""):
                o = byid.get(ref)
                ot = (o or {}).get("target") or ""
                otb, _, ok = ot.partition(":")
                if o and o.get("state") in ("merged", "duplicate") and otb in keys and ok in keys[otb]:
                    t = ot
                    break
            if not t:                                  # the row its group's same-topic facts became
                mine = words(f.get("subject", ""), f.get("item", ""))
                best = (0, "")
                for o in (byid[x] for x in group_of.get(f["id"], ()) if x in byid):
                    ot = o.get("target") or ""
                    otb, _, ok = ot.partition(":")
                    if o.get("state") == "merged" and otb in keys and ok in keys[otb]:
                        ov = len(mine & words(o.get("subject", ""), o.get("item", "")))
                        best = max(best, (ov, ot))
                t = best[1] if best[0] >= 2 else ""
            if not t:
                left += 1
                continue
            fixed.append({"id": f["id"], "target": t})
        tb, _, k = t.partition(":")
        why = re.sub(r"\s+", " ", (f.get("note") or "").split(" · ")[-1]).strip()
        if why and why not in adds[t]:
            adds[t].append(why)
    print("conflicts aimed at a new row, resolved: %d; left with no row: %d; rows noted: %d" % (len(fixed), left, len(adds)))
    if dry:
        return 0
    if fixed:
        write_set(LIB, "facts", "id", fixed, ["target"], "conflicts")
    for tb, c in col.items():
        rows = {r["id"]: r for r in table(CAR, tb)}
        ups = []
        for t, whys in adds.items():
            if not t.startswith(tb + ":"):
                continue
            k = t.split(":", 1)[1]
            text = "Sources disagree: " + " / ".join(whys)
            if len(text) > 700:
                text = text[:697] + "..."
            if text not in (rows[k].get(c) or ""):
                ups.append({"id": k, c + "+": text})
        if ups:
            write_set(CAR, tb, "id", ups, [c + "+"], "conflicts")
    return 0


def dedupe(dry):
    """The specs rx7.py dups names (one item, value, part and applies held twice) made one (L3's last check):
    the lowest id keeps, its source, page and note take the others', every cell in the tree that names a
    dropped id (decisions excepted, R4 - their old cites resolve through the note) names the kept one, and the
    dropped rows go. Writes 00-CAR specs, every table naming a spec, and 00-library facts (target)."""
    groups = rx7.dup_specs()
    if not groups:
        print("no fact is held twice")
        return 0
    specs = {r["id"]: r for r in table(CAR, "specs")}
    swap = {}
    for ids in groups:
        ids = sorted(ids, key=lambda k: int(re.sub(r"\D", "", k)))
        keep, drop = ids[0], ids[1:]
        r = specs[keep]
        srcs = [x for x in re.split(r"[,;]\s*", r.get("source") or "") if x]
        pages = [r.get("page") or ""]
        notes = [r.get("note") or ""]
        for d in drop:
            o = specs[d]
            srcs += [x for x in re.split(r"[,;]\s*", o.get("source") or "") if x and x not in srcs]
            if o.get("page") and o["page"] not in pages:
                pages.append(o["page"])
            if o.get("note") and o["note"] not in notes:
                notes.append(o["note"])
            swap[d] = keep
        r["source"] = ",".join(dict.fromkeys(srcs))
        r["page"] = "; ".join(x for x in pages if x)
        r["note"] = " · ".join(x for x in notes if x) + " · Also held as " + ", ".join(drop) + " until the library's overhaul joined them"
    print("specs joined: %d groups, %d rows dropped" % (len(groups), len(swap)))
    if dry:
        return 0
    tok = re.compile(r"\b(" + "|".join(map(re.escape, swap)) + r")\b")
    for a in rx7.areas():
        for p in sorted((a / "data").glob("*.csv")):
            t = p.stem
            if t.startswith("_") or t in ("decisions", "log", "retired"):
                continue
            hdr, rows = rx7.read_table(a, t)
            hit = False
            for row in rows:
                for c, v in row.items():
                    if v and tok.search(v) and not (a == CAR and t == "specs" and c == "id"):
                        row[c] = tok.sub(lambda m: swap[m.group(1)], v)
                        hit = True
            if a == CAR and t == "specs":
                for row in rows:
                    if row["id"] in specs and row["id"] not in swap:
                        row.update({k: specs[row["id"]][k] for k in ("source", "page", "note")})
                rows = [row for row in rows if row["id"] not in swap]
                hit = True
            if hit:
                rx7.write_table(a, t, hdr, rows)
                print("  rewrote", rx7.rel(a), t)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["sort", "group", "run", "close", "conflicts", "dedupe"])
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--max-usd", type=float, default=0)
    ap.add_argument("--minutes", type=float, default=60)
    ap.add_argument("--model", choices=["haiku", "sonnet"])
    a = ap.parse_args()
    if a.stage == "sort":
        return sort(a.dry)
    if a.stage == "group":
        return group(a.dry)
    if a.stage == "run":
        return run(a)
    if a.stage == "dedupe":
        return dedupe(a.dry)
    if a.stage == "conflicts":
        return conflicts(a.dry)
    return close(a.dry)


if __name__ == "__main__":
    sys.exit(main())
