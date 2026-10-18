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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["sort", "group", "run", "close"])
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--max-usd", type=float, default=0)
    ap.add_argument("--minutes", type=float, default=60)
    a = ap.parse_args()
    if a.stage == "sort":
        return sort(a.dry)
    raise SystemExit(f"{a.stage}: not written yet")


if __name__ == "__main__":
    sys.exit(main())
