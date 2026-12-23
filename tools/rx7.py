#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rx7.py - the one tool that reads and writes the record. Standard library only, one file: the
phone loads this same file into Pyodide to write his answers, so it is never split into a package.

THE RECORD IS CSV, AND IT DESCRIBES ITSELF.
Every area (00-CAR, 02-APP, each project under 02-PROJECTS; 00-CAR/library is bulk, not an
area, D-519) keeps its facts in <area>/data/*.csv. Two of those tables declare all the others:

    data/_tables.csv   table,purpose
    data/_schema.csv   table,column,type,required,ref,note

Both are ordinary tables, so the description of the record is checked by the
same code that checks the record. A table that exists but is not declared, a
declared table with no file, an undeclared column, a missing column, a bad
type, a duplicate key, a reference to a row that is not there - each is a
refusal naming the exact row.

THERE ARE NO PAGES (D-405). Blocks are rows in `blocks`, Camden's answers are
rows in `inbox`, decisions carry their text in `decisions.body`. The Rx7 app
reads all of it through `export` and writes his answers through `answer`.

NO COUNTERS ARE EVER STORED. The next D- is max(decisions.id)+1; the next
block in a project is the highest <prefix>.<n> that project has ever used, +1.
A stored counter can disagree with reality; a derived one cannot.

EXIT CODES ARE THE ONLY SIGNAL A CALLER MAY BRANCH ON:
    0  valid / done
    1  invalid - the record contradicts itself. The ONLY code that blocks a commit.
    2  nothing to do, or something is waiting on a person. Advisory. Blocks nothing.
    3  a usage error or a crash in this tool - never a verdict on the record.
Never branch on this tool's words, and never grep its output. If a caller needs
a machine-readable fact it does not have, add a command or a column: `export`
is the machine-readable view of everything.
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import datetime
import io
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 3 is a usage error or a crash in this tool: never "the record contradicts itself" (§1),
# so a hook that blocks only on 1 cannot be tripped by a typo or a missing interpreter.
RC_OK, RC_INVALID, RC_WAITING, RC_USAGE = 0, 1, 2, 3

PHASES = ("PERMANENT", "PROPOSED", "PLANNING", "SOURCING", "BUILDING", "COMPLETE")
# `inherited` is a decision this project reads but another project owns.
DEC_STATUS = ("standing", "superseded", "withdrawn", "inherited")
WORK_STATE = ("open", "done", "blocked", "dropped")
WORK_OWNER = ("agent", "camden")
# How Camden answers a work row in the app (D-406): a check, a measured value, or a choice.
WORK_REPLY = ("check", "value", "choice")
INBOX_KIND = ("block", "pick", "work", "run", "project", "drive", "note", "place")
INBOX_DEVICE = ("desktop", "phone")
# Save place on the Design page (D-520): the target is the scene part he moved (scene.json's id,
# like `cur`), the choice its place in the car's frame - the `place` type below. The apply
# playbook writes it into the `place` cell of the row that part names.
PLACE_TARGET_RE = re.compile(r"^[a-z0-9][a-z0-9:-]*$")
RUN_WORKFLOWS = ("apply", "plan", "review", "parts")
# Log drive and Set odo in the Manual (D-417): the target names the moment, the choice is the
# odometer reading. drive- is a drive he logged; odo- is a reading with nothing else known.
DRIVE_TARGET_RE = re.compile(r"^(drive|odo)-\d{8}T\d{6}$")
# A note he makes on words he selected in the Manual (D-426): a log, never applied. The
# target names the moment; `context` says where he was and what he selected.
NOTE_TARGET_RE = re.compile(r"^note-\d{8}T\d{6}$")
# Kinds the agent applies; a note stays in the inbox as his log until he deletes it (D-426).
APPLIED_KINDS = tuple(k for k in INBOX_KIND if k != "note")


def waiting(rows):
    """The inbox rows that wait to be applied: every one but his notes (D-426)."""
    return [r for r in rows if (r.get("kind") or "").strip() in APPLIED_KINDS]

# Columns whose vocabulary THIS TOOL owns, not the project. Every area's _schema.csv must
# declare exactly these, so the same column cannot mean different things in two projects.
# (Inferring them per project from the values that happened to exist produced four false
# refusals on 2026-09-11 - `blocked` work, a `standing` 01-engine decision. R7.)
# The log's workflow names: the playbooks' and the kinds every area has used (2026-10-18), one
# vocabulary, so `rx7.py log AREA KIND` means the same thing in every area.
LOG_WORKFLOWS = ("answers", "apply", "build", "cad", "clean", "closed", "complete", "decision", "issue",
                 "merge", "new", "overhaul", "parse", "parts", "plan", "repair", "review", "service",
                 "session", "source")
VOCAB = {
    ("decisions", "status"): "enum(" + "|".join(sorted(DEC_STATUS)) + ")",
    ("work", "state"): "enum(" + "|".join(sorted(WORK_STATE)) + ")",
    ("work", "owner"): "enum(" + "|".join(sorted(WORK_OWNER)) + ")",
    ("work", "reply"): "enum(" + "|".join(sorted(WORK_REPLY)) + ")",
    ("inbox", "kind"): "enum(" + "|".join(sorted(INBOX_KIND)) + ")",
    ("inbox", "device"): "enum(" + "|".join(sorted(INBOX_DEVICE)) + ")",
    ("log", "workflow"): "enum(" + "|".join(sorted(LOG_WORKFLOWS)) + ")",
}
# Every work table declares these as well (D-659): the app's Later and Bring back write `later`,
# and the TODO reads in `seq`; an area without them refused those answers until 2026-10-18.
WORK_COLUMNS = ("later", "seq")

# Tables whose columns the tool and the app depend on. An area that declares one must declare
# every one of these columns (it may add its own).
TOOL_COLUMNS = {
    "blocks": ("id", "title", "opened", "ask", "why", "options", "recommend", "stops"),
    "inbox": ("id", "target", "kind", "choice", "text", "context", "device", "at"),
    "decisions": ("id", "system", "title", "date", "status", "supersedes", "superseded_by",
                  "closes", "also", "body"),
}
INBOX_COLUMNS = TOOL_COLUMNS["inbox"]

# A folder table keeps one row per file, data/<table>/<key>.csv, so two writers - the phone
# committing through GitHub and the desktop committing through git - never touch the same
# file and can never conflict (D-405). Only the tool may declare one.
FOLDER_TABLES = ("inbox",)
FILE_KEY_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._~-]*$")

DATE_RE = re.compile(r"^\d{4}-\d{2}(-\d{2})?$")
DATETIME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:\d{2})?$")
ID_RE = re.compile(r"^[A-Z]{1,4}-\d{1,4}$")
# Blocks are numbered per project, <prefix>.<n>: `02.12` is the twelfth block raised for
# 02-PROJECTS/02-electrical, `04.07` the seventh for 04-luxury (D-356). The prefix is
# the project directory's two-digit number; 00-CAR and the areas that are not numbered projects
# take a word (CAR, APP; REF and VER for the archived reference and verify areas). The number has
# at least two digits, so no id is shorter than `00.01` — but a bare `13.80` in prose is a
# voltage, so a block id is only recognised where it is structure: a `blocks` key, `closes`, a
# gate. Never in prose. Blocks were BLK-### until 2026-09-21; each old id is a `retired` row in
# its project. The projects were renumbered on 2026-09-25, 2026-10-14 and 2026-10-16 (`rx7.py doc
# ids` has the history): a block id in a decision keeps the project it had when written,
# `_project.inherits_blocks` names the prefixes an area carried before, and next_block_id never
# repeats a number any area ever used.
BLOCK_ID_RE = re.compile(r"^(\d{2}|CAR|REF|APP|VER|PRO)\.(\d{2,3})$")
# 00-verify was a record-kind area like 00-CAR (D-427): it took a word, not the `00` that
# electrical's history uses (plan P21). It and 01-REFERENCE are archived now
# (99-ARCHIVE/2026-10-13_*, D-498, D-519) and no live area owns VER or REF: their ids stay
# known through BLOCK_ID_RE and the archive's `retired` and `decisions`, which next_block_id
# reads, so no number of theirs is handed out again. The names stay mapped so a directory
# revived under either name takes its old prefix back, not 00 or 01.
BLOCK_PREFIX_FIXED = {"00-CAR": "CAR", "01-REFERENCE": "REF", "02-APP": "APP", "00-verify": "VER", "01-PROCESS": "PRO"}
# THE PROCESS (00-CAR D-877, 01-PROCESS D-878). Every task of every project lives in one area,
# 01-PROCESS: its `work`, `briefs` and `steps`, in nine global waves and a tools lane (`waves`).
# The projects keep their data and no work table. A row's id is its project's `work_prefix`
# (_project.csv: EN, EL, CD, LX, CH, AP) and the project's own id - EN.CP21 - and its `project`
# column names the area whose data it serves; a project's TODO is the Process filtered by it.
PROCESS = "01-PROCESS"
# The reference is the intake now, not a home (D-519): its tables (sources, catalogue, cad,
# suppliers, connector_dims, circuits) are 00-CAR's, and so are his photos (06-intake T2). The
# factory-circuit write-ups are circuit_paths rows (D-522); CIRCUITS_DIR is read only for a
# write-up not yet parsed. These two paths, from the tree root, and nowhere else.
PHOTOS_DIR = "00-CAR/photos"
CIRCUITS_DIR = "00-CAR/library/factory-circuits"  # empty since D-522; read only as a fallback
# Block ids were renumbered on 2026-09-25 (D-427, D-428). A decision dated before that closes
# whatever id it names; one dated from then on closes only its own area's ids.
RENUMBER_DATE = "2026-09-25"
# Prose cites are checked by `rx7.py cites` (advisory), never by `check`. D- only, three
# digits only, because this car's factory diagrams use D-01 and B-12 as component codes.
CITE_RE = re.compile(r"\b(D-\d{3})\b")
# One option per line in blocks.options, each `(a) …` - the app shows each as a button.
OPTION_RE = re.compile(r"^\(([a-z])\)\s+(\S.*)$")
DECISION_STUB = "**Decision.** \n\n**Why.** \n\n**In the data.** "
STUB_RE = re.compile(r"\*\*Decision\.\*\*\s*\*\*Why\.\*\*")


def today() -> str:
    return datetime.date.today().isoformat()


def now_iso() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def rel(p: Path) -> str:
    try:
        return p.relative_to(ROOT).as_posix()
    except ValueError:
        return str(p)


def natural(s: str):
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", s or "")]


# --------------------------------------------------------------------------- IO

class RecordFileError(Exception):
    """A file of the record cannot be read at all - a byte that is not UTF-8, an unbalanced
    quote. That is a contradiction in the record (rc 1) naming the file, never a crash of
    the tool (rc 3), because a crash lets the commit through (plan P19, 2026-09-26)."""


def read_csv_text(text: str, where: str = "<text>"):
    try:
        rows = list(csv.reader(io.StringIO(text), strict=True))
    except csv.Error as e:
        raise RecordFileError(f"{where}: {e} - an unbalanced quote or a broken row; the file cannot be read")
    if not rows:
        return [], []
    hdr = [c.strip() for c in rows[0]]
    body = []
    for r in rows[1:]:
        if not any((c or "").strip() for c in r):
            continue
        body.append(list(r) + [""] * (len(hdr) - len(r)))
    return hdr, body


# Every CSV parsed once per process (plan P15): keyed by path, stale when the file's mtime or
# size changes, dropped by write_atomic. check read decisions.csv seventeen times before this.
_FILES: dict = {}


def read_csv_rows(p: Path):
    if not p.exists():
        return [], []
    st = p.stat()
    stamp = (st.st_mtime_ns, st.st_size)
    hit = _FILES.get(str(p))
    if hit is None or hit[0] != stamp:
        try:
            with open(p, encoding="utf-8-sig", newline="") as f:
                text = f.read()
        except UnicodeDecodeError as e:
            raise RecordFileError(f"{rel(p)}: byte {e.start} is not UTF-8 - the file cannot be read; "
                                  "fix or restore it (git shows the last good copy)")
        hit = (stamp, read_csv_text(text, rel(p)))
        _FILES[str(p)] = hit
    hdr, body = hit[1]
    return list(hdr), list(body)


def folder_files(area: Path, table: str):
    d = area / "data" / table
    return sorted(d.glob("*.csv")) if d.is_dir() else []


def read_table(area: Path, table: str):
    if table in FOLDER_TABLES:
        hdr, rows = [], []
        for f in folder_files(area, table):
            h, body = read_csv_rows(f)
            hdr = hdr or h
            rows += [dict(zip(h, r)) for r in body]
        return hdr or list(TOOL_COLUMNS.get(table, ())), rows
    hdr, body = read_csv_rows(area / "data" / f"{table}.csv")
    return hdr, [dict(zip(hdr, r)) for r in body]


def csv_text(hdr, dicts) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(hdr)
    for d in dicts:
        w.writerow([(d.get(c, "") or "") for c in hdr])
    return buf.getvalue()


def write_atomic(p: Path, text: str) -> None:
    """Whole or not at all: written to a sibling .tmp, flushed to disk, then renamed over the
    target, so a crash leaves either the old file or the new one and never an empty one."""
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(p)
    _FILES.pop(str(p), None)


def write_table(area: Path, table: str, hdr, dicts) -> None:
    # A key the header does not have would be dropped without a word — which is exactly how
    # `log` wrote nothing but ids and dates from v3's first run to 2026-09-21. Refuse it.
    stray = sorted({k for d in dicts for k in d if k not in hdr})
    if stray:
        die(f"{rel(area)}/data/{table}: refusing to write columns the header does not have: "
            f"{', '.join(stray)} (nothing was written)")
    if table in FOLDER_TABLES:
        # One file per row, named by its key (the first column). Only rows that changed are
        # written, and only files whose row is gone are removed.
        d, key = area / "data" / table, hdr[0]
        keep = set()
        for row in dicts:
            k = (row.get(key) or "").strip()
            if not FILE_KEY_RE.match(k):
                die(f"{rel(d)}: {k!r} cannot be a file name (nothing was written)")
            keep.add(k)
            p, text = d / f"{k}.csv", csv_text(hdr, [row])
            if not p.exists() or p.read_text(encoding="utf-8") != text:
                write_atomic(p, text)
        for f in folder_files(area, table):
            if f.stem not in keep:
                f.unlink()
        return
    write_atomic(area / "data" / f"{table}.csv", csv_text(hdr, dicts))


# The areas live where CLAUDE.md §1 says and nowhere else: ROOT/<area>/data and
# ROOT/02-PROJECTS/<project>/data. Two globs, cached per process (plan P14). The rglob this
# replaces walked the app's 18 GB build folder on every call - six times per check.
_AREAS = None


def areas():
    global _AREAS
    if _AREAS is None:
        found = list(ROOT.glob("*/data/_tables.csv")) + list(ROOT.glob("02-PROJECTS/*/data/_tables.csv"))
        _AREAS = sorted({p.parent.parent for p in found if "99-ARCHIVE" not in p.parts})
    return list(_AREAS)


def _use_tree(root: Path):
    """Point the tool at another tree (the selftest's scratch fixture). Returns the old root."""
    global ROOT, _AREAS, _TREE, _ARCHIVED
    old = ROOT
    ROOT, _AREAS, _TREE, _ARCHIVED = root, None, None, None
    _FILES.clear()
    return old


def resolve_area(name: str | None):
    if not name:
        return None
    cand = ROOT / name
    if (cand / "data" / "_tables.csv").exists():
        return cand
    for a in areas():
        if a.name == name or rel(a) == name.replace("\\", "/"):
            return a
    die(f"no area named {name!r} - areas are: " + ", ".join(rel(a) for a in areas()))


def die(msg: str, code: int = RC_USAGE):
    print(msg)
    sys.exit(code)


def project_kv(area: Path) -> dict:
    _, rows = read_table(area, "_project")
    return {(r.get("key") or "").strip(): (r.get("value") or "").strip() for r in rows}


def process_area():
    """The Process (D-878) if this tree has one: the one home of every work, briefs and steps row."""
    p = ROOT / PROCESS
    return p if (p / "data" / "_tables.csv").exists() else None


def project_work(area: Path):
    """(header, rows) of one area's work: its own table where it keeps one (a tree without the
    Process, the selftest's fixtures), else the Process's rows whose `project` is this area."""
    if (area / "data" / "work.csv").exists():
        return read_table(area, "work")
    pa = process_area()
    if pa is None:
        return [], []
    hdr, rows = read_table(pa, "work")
    return hdr, [r for r in rows if (r.get("project") or "").strip() == area.name]


# ----------------------------------------------------------------------- schema

def schema(area: Path):
    _, trows = read_table(area, "_tables")
    _, srows = read_table(area, "_schema")
    tables = {r["table"]: r for r in trows if r.get("table")}
    cols: dict[str, list[dict]] = {}
    for r in srows:
        if r.get("table"):
            cols.setdefault(r["table"], []).append(r)
    return tables, cols


def key_column(spec) -> str | None:
    keys = [c["column"] for c in spec if c.get("type") == "key"]
    return keys[0] if len(keys) == 1 else None


def _real_date(v: str) -> bool:
    """The regex says the shape; this says the calendar agrees (2026-13-45 is no date, P20)."""
    try:
        if len(v) == 7:
            return 1 <= int(v[5:7]) <= 12
        datetime.date.fromisoformat(v)
        return True
    except ValueError:
        return False


def _real_datetime(v: str) -> bool:
    try:
        datetime.datetime.fromisoformat(v.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def bad_value(typ: str, v: str):
    if typ in ("key", "str", "text", "list"):
        return None
    if typ == "int":
        try:
            int(v)
        except ValueError:
            return "is not an integer"
    elif typ == "num":
        try:
            float(v)
        except ValueError:
            return "is not a number"
    elif typ == "bool":
        if v not in ("yes", "no"):
            return "is not yes/no"
    elif typ == "date":
        if not DATE_RE.match(v) or not _real_date(v):
            return "is not a date (YYYY-MM-DD or YYYY-MM)"
    elif typ == "datetime":
        if not DATETIME_RE.match(v) or not _real_datetime(v):
            return "is not a date and time (YYYY-MM-DDTHH:MM:SS+hh:mm)"
    elif typ == "id":
        if not ID_RE.match(v):
            return "is not an id (like D-123)"
    elif typ == "place":
        # x y z in mm and rx ry rz in degrees (three.js Euler XYZ), the car's frame (D-418, D-520)
        try:
            ok = len(v.split()) == 6 and all(math.isfinite(float(n)) for n in v.split())
        except ValueError:
            ok = False
        if not ok:
            return "is not a place (x y z mm, rx ry rz degrees: six numbers)"
    elif typ.startswith("enum(") and typ.endswith(")"):
        allowed = typ[5:-1].split("|")
        if v not in allowed:
            return "is not one of " + "/".join(allowed)
    else:
        return f"has an unknown declared type {typ!r}"
    return None


# ------------------------------------------------------------------------ blocks
#
# A block is a row in its project's `blocks` table: id, title, opened, ask, why, options,
# recommend, stops. It stays until a decision closes it, and is then deleted (§4) — the
# decision is where a settled question lives. His answer is never in this table: it is an
# `inbox` row until the agent has applied it.

def block_prefix(area: Path):
    """The block-id prefix an area owns: CAR, REF, or a project's two-digit number."""
    if area.name in BLOCK_PREFIX_FIXED:
        return BLOCK_PREFIX_FIXED[area.name]
    m = re.match(r"^(\d{2})-", area.name)
    return m.group(1) if m and area.parent.name == "02-PROJECTS" else None


def block_prefixes(area: Path) -> list:
    """Every block-id prefix an area answers for: its own, then those of projects merged into
    it or that it carried before a renumbering, which its `_project` names under
    `inherits_blocks` (space-separated: 04-luxury's `03`, its number until D-572, and the merged
    04-beauty's `04`, D-570) - those blocks' closing decisions are its own."""
    own = block_prefix(area)
    extra = project_kv(area).get("inherits_blocks", "").split() if (area / "data" / "_project.csv").exists() else []
    return ([own] if own else []) + [x for x in extra if x != own]


def prefix_areas():
    """{prefix: area} — the only map from a block id to the project it belongs to. A prefix an
    area owns today wins over the same prefix inherited by another (D-572)."""
    own = {p: a for a in areas() if (p := block_prefix(a))}
    for a in areas():
        for p in block_prefixes(a)[1:]:
            own.setdefault(p, a)
    return own


def parse_options(cell: str):
    """[(letter, text)] from blocks.options, or None if any line is not `(x) text`."""
    out = []
    for line in (cell or "").splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("- "):
            s = s[2:].strip()
        m = OPTION_RE.match(s)
        if not m:
            return None
        out.append((m.group(1), m.group(2).strip()))
    return out


def recommended_letter(recommend: str, letters) -> str:
    """The option the Recommend line names first, if it names one: `(a), unless …` → a."""
    for m in re.finditer(r"\(([a-z])\)", recommend or ""):
        if m.group(1) in letters:
            return m.group(1)
    return ""


def open_blocks():
    """Every block row in the tree, each with its area."""
    out = []
    for a in areas():
        for r in read_table(a, "blocks")[1]:
            if (r.get("id") or "").strip():
                out.append(dict(r, _area=a))
    return out


def _closes_tokens(path: Path):
    """Every token in the `closes` column of one decisions.csv."""
    hdr, body = read_csv_rows(path)
    if "closes" not in hdr:
        return []
    i = hdr.index("closes")
    return [t for row in body if len(row) > i for t in re.split(r"[\s,;·]+", row[i]) if t]


def next_block_id(prefix: str) -> str:
    """The highest number this project has ever used, plus one — derived, never stored (R5).

    A block is DELETED once its answer is a decision, so the table alone no longer knows how
    high a project's numbering went: the decisions do, in `closes` — including the decisions
    of a project that has since been archived. Counting only the table would hand out 00.05
    twice, and an id that means two things is the one mistake this record cannot recover from."""
    toks = [(r.get("id") or "").strip() for r in open_blocks()]
    files = [a / "data" / "decisions.csv" for a in areas()]
    files += list((ROOT / "99-ARCHIVE").rglob("decisions.csv"))
    toks += [t for f in files for t in _closes_tokens(f)]
    # A block withdrawn WITHOUT a decision (moot, merged) leaves no `closes`; its id goes
    # into `retired` as a term so the number is still never handed out again.
    for f in [a / "data" / "retired.csv" for a in areas()] + list((ROOT / "99-ARCHIVE").rglob("retired.csv")):
        hdr, body = read_csv_rows(f)
        if "term" in hdr:
            toks += [row[hdr.index("term")].strip() for row in body]
    highest = 0
    for tok in toks:
        m = BLOCK_ID_RE.match(tok)
        if m and m.group(1) == prefix:
            highest = max(highest, int(m.group(2)))
    return f"{prefix}.{highest + 1:02d}"


# ------------------------------------------------------------------------- inbox
#
# Camden's answers, one row per answer per device, each in its own file (D-405). Written by
# `answer` on the desktop and by the same function on the phone, which runs this file in the
# app. Deleted only by the agent, once his words are saved in the decision or row they rule.

def inbox_entry(target: str, device: str, kind: str, choice: str = "", text: str = "",
                context: str = "", at: str = ""):
    """(id, file text) for one answer. Pure: validates the shape, touches no file."""
    if kind not in INBOX_KIND:
        raise ValueError(f"kind must be one of {'/'.join(INBOX_KIND)}")
    if device not in INBOX_DEVICE:
        raise ValueError(f"device must be one of {'/'.join(INBOX_DEVICE)}")
    iid = f"{target}~{device}"
    if not FILE_KEY_RE.match(iid):
        raise ValueError(f"{target!r} cannot be answered - not a plain id")
    if not (choice or "").strip() and not (text or "").strip():
        raise ValueError("an answer needs a choice or some words")
    at = at or now_iso()
    if not DATETIME_RE.match(at):
        raise ValueError(f"{at!r} is not a date and time")
    row = {"id": iid, "target": target, "kind": kind, "choice": choice.strip(), "text": text,
           "context": context, "device": device, "at": at}
    return iid, csv_text(list(INBOX_COLUMNS), [row])


def resolve_target(area: Path, target: str, kind: str = ""):
    """(kind, row) for what an answer targets in this area, or raise ValueError saying why."""
    if kind in ("run", "project"):
        if kind == "run" and target not in RUN_WORKFLOWS:
            raise ValueError(f"a run is one of {'/'.join(RUN_WORKFLOWS)}")
        if kind == "project" and not re.match(r"^[a-z0-9][a-z0-9-]*$", target):
            raise ValueError("a new project's name is lowercase words joined by -")
        return kind, {}
    if kind == "drive" or (not kind and DRIVE_TARGET_RE.match(target)):
        if not DRIVE_TARGET_RE.match(target):
            raise ValueError("a drive is drive-<YYYYMMDDTHHMMSS> or odo-<YYYYMMDDTHHMMSS>")
        if not (area / "data" / "drives.csv").exists():
            raise ValueError(f"{rel(area)} keeps no drives - they belong to 00-CAR")
        return "drive", {}
    if kind == "note" or (not kind and NOTE_TARGET_RE.match(target)):
        if not NOTE_TARGET_RE.match(target):
            raise ValueError("a note is note-<YYYYMMDDTHHMMSS>")
        if not (area / "data" / "parts.csv").exists():
            raise ValueError(f"{rel(area)} holds no Manual - notes belong to 00-CAR")
        return "note", {}
    if kind == "place":
        if not PLACE_TARGET_RE.match(target):
            raise ValueError("a place names a part of the Design page's scene, like cur")
        if "place" not in (read_table(area, "parts")[0] if (area / "data" / "parts.csv").exists() else []):
            raise ValueError(f"{rel(area)} keeps no places - its parts table has no place column")
        return "place", {}
    if BLOCK_ID_RE.match(target):
        for r in read_table(area, "blocks")[1]:
            if (r.get("id") or "").strip() == target:
                return "block", r
        raise ValueError(f"{target} is not an open block in {rel(area)}")
    for t, k in (("picks", "pick"), ("work", "work")):
        if (area / "data" / f"{t}.csv").exists():
            for r in read_table(area, t)[1]:
                if (r.get("id") or "").strip() == target:
                    return k, r
    raise ValueError(f"{target} is no block, pick or work row in {rel(area)}")


# The two answers every row of his takes besides its own (01-engine D-659): put it off (later),
# bring it back (resume), or drop it as not worth it (skip). His words ride along as the reason.
WORK_ASIDE = ("later", "resume", "skip")


def check_choice(kind: str, row: dict, choice: str):
    """Why this choice cannot answer that row, or None."""
    c = (choice or "").strip()
    if kind == "drive" and not c:
        return "a drive needs the odometer reading"
    if kind == "place":
        return bad_value("place", c) and "a place is x y z mm, rx ry rz degrees: six numbers"
    if not c:
        return None
    if kind == "block":
        letters = [x for x, _ in parse_options(row.get("options", "")) or []]
        return None if c in letters else f"{c!r} is not one of the options {', '.join(letters)}"
    if kind == "pick":
        return None if c in ("yes", "no", "question") else "a pick is answered yes, no or question"
    if kind == "drive":
        return None if re.fullmatch(r"[1-9]\d{0,6}", c) else "an odometer reading is whole miles"
    if kind == "work":
        if c in WORK_ASIDE:
            return None
        reply = (row.get("reply") or "check").strip() or "check"
        if reply == "check" and c not in ("done", "not done"):
            return "a check is answered done or not done"
        if reply == "choice":
            opts = split_choices(row.get("choices", ""))
            if c not in opts:
                return f"{c!r} is not one of {', '.join(opts)}"
    return None


def split_choices(cell: str):
    return [x.strip() for x in (cell or "").split("|") if x.strip()]


# ------------------------------------------------------------------------- gates
#
# `work.gate` holds REFERENCES, all of which must be met before the row can be started.
# Nothing else: prose belongs in `note`. The references, resolved across the whole tree:
#
#   D-274                 met when that decision is standing or inherited
#   01.07                 met when that block is gone from `blocks` and a decision names it
#                         in `closes` — i.e. it has been answered and applied
#   A5                    met when that work row is done or dropped, in this area
#   04-luxury:F-012  the same, in another area (work ids are only unique per area)
#   EN.CP21               a Process row (D-878): its project's prefix and the project's own id
#   phase:SOURCING        met when the owning area is at that phase or past it
#   phase:02-electrical:SOURCING   the same, for a named area - how a Process row waits on a
#                         project's phase (electrical's build list waits on its freeze)
#
# An empty gate is met. READY is every open row whose gate is met; that list is the only
# answer to "what can be started now", and the plan playbook takes its work from it.
#
# Why this is code and not a convention: a gate that quietly never opens looks exactly
# like a finished project — the planner reports "nothing to do" and stops. Nothing else
# in the tree can tell those two apart, so the check has to (R7).

GATE_SPLIT = re.compile(r"[\s,;]+")
WORK_REF_RE = re.compile(r"^(?:(?P<area>[A-Za-z0-9_.-]+):)?(?P<id>(?:[A-Z]{2}\.)?[A-Za-z]{1,4}-?\d{1,4}[a-z]?)$")
PHASE_REF_RE = re.compile(r"^phase:(?:(?P<area>[A-Za-z0-9_-]+):)?(?P<phase>[A-Za-z]+)$")
GATE_DONE = ("done", "dropped")
GATE_LIVE_DEC = ("standing", "inherited")

_TREE = None


def tree_index(fresh: bool = False):
    """Every gate-addressable fact in the tree, read straight from the CSVs.

    {"decisions": {id: status}, "blocks": {id: "OPEN"}, "phase": {area: phase},
     "work": {(area, id): state}, "work_ids": {id: [area…]}, "row": {(area, id): row}}
    """
    global _TREE
    if _TREE is not None and not fresh:
        return _TREE
    idx = {"decisions": {}, "blocks": {}, "phase": {}, "work": {}, "work_ids": {}, "row": {}}
    for a in areas():
        name = a.name
        idx["phase"][name] = project_kv(a).get("phase", "")
        _, drows = read_table(a, "decisions")
        for r in drows:
            i = (r.get("id") or "").strip()
            st = (r.get("status") or "").strip()
            # The owner's row decides. An `inherited` copy in another area only fills in when
            # no owner row exists - it must never re-open a decision its owner superseded
            # (D-208 read `inherited` in luxury after electrical had superseded it).
            if i and (i not in idx["decisions"] or idx["decisions"][i] == "inherited"):
                idx["decisions"][i] = st
        _, wrows = read_table(a, "work")
        for r in wrows:
            i = (r.get("id") or "").strip()
            if not i:
                continue
            idx["work"][(name, i)] = (r.get("state") or "").strip()
            idx["work_ids"].setdefault(i, []).append(name)
            idx["row"][(name, i)] = r
        for r in read_table(a, "blocks")[1]:
            if (r.get("id") or "").strip():
                idx["blocks"][r["id"].strip()] = "OPEN"
    # A block leaves `blocks` the moment its answer is a decision, so "was it answered?" is
    # whether a decision says it closed it. That is the one home for the fact (R2), and it is
    # why a gate on a removed block still resolves. Only a STANDING (or inherited) decision
    # closes a block (§4), and a project that has been archived still closed what it closed.
    closed, closed_by = set(), {}
    for a in areas():
        hdr, _b = read_csv_rows(a / "data" / "decisions.csv")
        if "closes" not in hdr or "status" not in hdr:
            continue
        ci, si = hdr.index("closes"), hdr.index("status")
        di = hdr.index("date") if "date" in hdr else None
        pxs = block_prefixes(a) or [""]
        for row in _b:
            if row[si].strip() not in GATE_LIVE_DEC:
                continue
            old = di is None or not row[di].strip() or row[di].strip() < RENUMBER_DATE
            for t in re.split(r"[\s,;·]+", row[ci]):
                if BLOCK_ID_RE.match(t):
                    closed.add(t)
                    closed_by.setdefault(t, set()).update({"*"} if old else set(pxs))
    for f in (ROOT / "99-ARCHIVE").rglob("decisions.csv"):
        hdr, _b = read_csv_rows(f)
        if "closes" not in hdr or "status" not in hdr:
            continue
        ci, si = hdr.index("closes"), hdr.index("status")
        for row in _b:
            if row[si].strip() in GATE_LIVE_DEC:
                for t in re.split(r"[\s,;·]+", row[ci]):
                    if BLOCK_ID_RE.match(t):
                        closed.add(t)
                        closed_by.setdefault(t, set()).add("*")
    idx["blocks_closed"] = closed
    idx["closed_by"] = closed_by
    _TREE = idx
    return idx


def block_closed(ref: str, idx) -> bool:
    """Whether a decision closes this block id - for an id issued after the renumbering, only
    a decision of the area whose prefix it carries (plan P21)."""
    who = idx.get("closed_by", {}).get(ref)
    if not who:
        return ref in idx.get("blocks_closed", ())
    if "*" in who:
        return True
    return ref.split(".")[0] in who


def parse_gate(cell: str):
    return [x for x in GATE_SPLIT.split((cell or "").strip()) if x]


def _resolve_work(ref_area, wid, area, idx):
    """Which area owns the work id this reference names — [] none, >1 ambiguous."""
    if ref_area:
        return sorted({x for x in idx["work_ids"].get(wid, []) if x == ref_area})
    if (area, wid) in idx["work"]:
        return [area]
    return sorted(set(idx["work_ids"].get(wid, [])))


def gate_ref_state(ref: str, area: str, idx=None):
    """(met, why). `why` starts with '?' when the reference resolves to nothing at all."""
    idx = idx or tree_index()
    m = PHASE_REF_RE.match(ref)
    if m:
        want = m.group("phase").upper()
        if want not in PHASES:
            return False, f"? unknown phase {want!r}"
        whose = m.group("area") or area
        if whose not in idx["phase"]:
            return False, f"? {whose} is no area"
        have = idx["phase"].get(whose, "")
        if have not in PHASES:
            return False, f"? {whose} has no phase to compare"
        label = f"{whose} phase" if m.group("area") else "phase"
        return PHASES.index(have) >= PHASES.index(want), f"{label} {want} (now {have or '-'})"
    if ref in idx["decisions"]:
        st = idx["decisions"][ref]
        if st in ("superseded", "withdrawn"):
            # It can never open, and silently waiting forever is the failure gates exist to
            # prevent: name its closer instead.
            return False, f"? {ref} is {st} - gate on the decision that replaced it"
        return st in GATE_LIVE_DEC, f"{ref} {st}"
    if ref in idx["blocks"]:
        return False, f"{ref} open"
    if block_closed(ref, idx):
        return True, f"{ref} closed"
    if BLOCK_ID_RE.match(ref):
        if ref in idx.get("blocks_closed", ()):
            return False, f"? {ref} is closed only by another area's decision (the ids were renumbered on {RENUMBER_DATE})"
        return False, f"? {ref} is no open block and no decision closes it"
    m = WORK_REF_RE.match(ref)
    if m:
        wid = m.group("id")
        hits = _resolve_work(m.group("area"), wid, area, idx)
        if len(hits) > 1:
            return False, f"? {ref} is ambiguous ({', '.join(hits)}) — qualify it as <area>:{wid}"
        if hits and not m.group("area") and hits[0] != area:
            short = hits[0]
            return False, (f"? {ref} is a work row in {short}, not here - qualify it as "
                           f"{short}:{wid} (§1: always qualify across areas)")
        if hits:
            st = idx["work"].get((hits[0], wid), "")
            label = wid if hits[0] == area else f"{hits[0]}:{wid}"
            return st in GATE_DONE, f"{label} {st or 'unknown'}"
        if ref.startswith("D-"):
            return False, f"? {ref} is no decision in the tree"
        return False, f"? {ref} is no decision, block or work item in the tree"
    return False, (f"? {ref!r} is not a reference — a gate holds D-/block/work ids and "
                   f"phase:<PHASE>, nothing else; prose belongs in `note`")


def gate_state(cell: str, area: str, idx=None):
    """(met, unmet_reasons, bad_refs) for a whole gate cell."""
    idx = idx or tree_index()
    unmet, bad = [], []
    for ref in parse_gate(cell):
        ok, why = gate_ref_state(ref, area, idx)
        if why.startswith("?"):
            bad.append(why[2:])
        elif not ok:
            unmet.append(why)
    return (not unmet and not bad), unmet, bad


def gate_cycles(idx=None):
    """Every dependency ring among work items, tree-wide, as readable chains."""
    idx = idx or tree_index()
    edges = {}
    for (ar, wid) in idx["work"]:
        outs = []
        for ref in parse_gate(idx["row"][(ar, wid)].get("gate", "")):
            if PHASE_REF_RE.match(ref) or ref in idx["decisions"] or ref in idx["blocks"]:
                continue
            m = WORK_REF_RE.match(ref)
            if not m:
                continue
            hits = _resolve_work(m.group("area"), m.group("id"), ar, idx)
            if len(hits) == 1:
                outs.append((hits[0], m.group("id")))
        edges[(ar, wid)] = outs
    # Iterative depth-first walk with an explicit stack: a long chain must never overflow the
    # recursion limit, because a crash here exits 3 and lets a commit through (plan P19).
    colour, cycles = {}, []
    for start in edges:
        if colour.get(start, 0):
            continue
        stack = [(start, iter(edges.get(start, ())))]
        path = [start]
        colour[start] = 1
        while stack:
            node, it = stack[-1]
            nxt = next(it, None)
            if nxt is None:
                colour[node] = 2
                stack.pop()
                path.pop()
                continue
            c = colour.get(nxt, 0)
            if c == 1:
                i = path.index(nxt) if nxt in path else 0
                cycles.append(" -> ".join(f"{x}:{y}" for x, y in path[i:] + [nxt]))
            elif c == 0:
                colour[nxt] = 1
                stack.append((nxt, iter(edges.get(nxt, ()))))
                path.append(nxt)
    return sorted(set(cycles))


def ready_report(area: str, idx=None):
    """(ready, blocked) for one area's open work. Each entry is (id, row, [reasons])."""
    idx = idx or tree_index()
    ready, blocked = [], []
    # A project keeps no work table once the Process exists (D-878): its rows are the Process's
    # rows that name it.
    home, proj = (area, None) if any(ar == area for ar, _ in idx["work"]) else (PROCESS, area)
    for (ar, wid), st in idx["work"].items():
        if ar != home or st != "open":
            continue
        row = idx["row"][(ar, wid)]
        if proj and (row.get("project") or "").strip() != proj:
            continue
        met, unmet, bad = gate_state(row.get("gate", ""), ar, idx)
        (ready if met else blocked).append((wid, row, unmet + bad))
    # The working order (seq, D-659), then natural order, so A2 comes before A10: the planner
    # takes the FIRST agent row (plan P20).
    order = lambda t: (_int(t[1].get("seq")) is None, _int(t[1].get("seq")) or 0,
                       natural(t[1].get("stage", "")), natural(t[0]))
    return sorted(ready, key=order), sorted(blocked, key=order)


def walled_off(area: str, idx=None):
    """'' unless this area has open work, none startable, and every blocker is its own.

    All-blocked on a BLOCK or on another area is a real state — it means something waits
    on Camden, which is exit code 2 and refuses nothing. All-blocked on your own rows or
    your own phase cannot be true, so it is a contradiction and refuses (exit 1).
    """
    idx = idx or tree_index()
    ready, blocked = ready_report(area, idx)
    if ready or not blocked:
        return ""
    for _, row, _ in blocked:
        for ref in parse_gate(row.get("gate", "")):
            if ref in idx["blocks"]:
                return ""
            m = WORK_REF_RE.match(ref)
            if m and ref not in idx["decisions"]:
                hits = _resolve_work(m.group("area"), m.group("id"), area, idx)
                if hits and hits[0] != area:
                    return ""
    return (f"{area}: all {len(blocked)} open work row(s) are gated on this area's own rows "
            f"or its own phase, so nothing here can ever start — a gate is wrong")


def check_gates(area: Path, idx=None) -> list[str]:
    """Gates are structure, so they are checked like structure (R7)."""
    if not (area / "data" / "work.csv").exists():
        return []
    idx = idx or tree_index()
    name = area.name
    p = []
    _, rows = read_table(area, "work")
    for r in rows:
        wid = (r.get("id") or "").strip()
        for bad in gate_state(r.get("gate", ""), name, idx)[2]:
            p.append(f"{rel(area)}:work:{wid}: gate — {bad}")
    for chain in gate_cycles(idx):
        if any(n.split(":", 1)[0] == name for n in chain.split(" -> ")):
            p.append(f"{rel(area)}:work: dependency ring {chain}")
    wall = walled_off(name, idx)
    if wall:
        p.append(f"{rel(area)}:work: {wall.split(': ', 1)[1]}")
    return p


# ------------------------------------------------------------------------ checks

def value_problems(area: Path, t: str, spec, r: dict, k: str, keyidx, only=None) -> list[str]:
    """Every refusal one row earns: a bad type, a required cell empty, a reference to no row.
    `check` runs it over every row; `set` and `add` run it over the cells they are about to
    write, so a bad value is refused at the keyboard and not at the commit (plan P17)."""
    p = []
    for c in spec:
        col, typ = c["column"], (c.get("type") or "str")
        if col not in r or (only is not None and col not in only):
            continue
        v = (r[col] or "").strip()
        if not v:
            if (c.get("required") or "").lower() == "yes" and typ != "key":
                p.append(f"{rel(area)}:{t}:{k}: {col} is required but empty")
            continue
        why = bad_value(typ, v)
        if why and not why.startswith("has an unknown declared type"):
            p.append(f"{rel(area)}:{t}:{k}: {col}={v!r} {why}")
        target = (c.get("ref") or "").strip()
        if target:
            toks = re.split(r"[\s,;|]+", v) if typ == "list" else [v]
            for tok in [x for x in toks if x]:
                if not ref_ok(area, target, tok, keyidx):
                    p.append(f"{rel(area)}:{t}:{k}: {col}={tok!r} is not a key in {target}")
    return p


def ref_target_problem(area: Path, target: str):
    """Why a `ref` in _schema cannot be checked: `[area:]table[.column]` must name a declared
    table and, if it names a column, that table's key - values are only ever compared with
    keys (plan P20)."""
    aname, rest = target.split(":", 1) if ":" in target else (area.name, target)
    tname, _, col = rest.partition(".")
    tarea = next((a for a in areas() if a.name == aname), None)
    if tarea is None:
        return f"names no area {aname!r}"
    tables, cols = schema(tarea)
    if tname not in tables:
        return f"names no table {tname!r} in {aname}"
    kc = key_column(cols.get(tname) or [])
    if col and kc and col != kc:
        return f"names column {col!r} but only the key column {kc!r} can be referenced"
    return ""


def check_meta(area: Path) -> list[str]:
    """The three tables that describe the record are checked too (plan P20): a duplicate
    `phase` key in _project.csv would silently pick whichever came last."""
    p = []
    _, prows = read_table(area, "_project")
    seen = {}
    for i, r in enumerate(prows, start=2):
        k = (r.get("key") or "").strip()
        if not k:
            p.append(f"{rel(area)}:_project line {i}: empty key")
        elif k in seen:
            p.append(f"{rel(area)}:_project: duplicate key {k!r} (lines {seen[k]} and {i})")
        else:
            seen[k] = i
    _, srows = read_table(area, "_schema")
    seen = {}
    for i, r in enumerate(srows, start=2):
        tc = ((r.get("table") or "").strip(), (r.get("column") or "").strip())
        if not tc[0] or not tc[1]:
            p.append(f"{rel(area)}:_schema line {i}: table or column is empty")
        elif tc in seen:
            p.append(f"{rel(area)}:_schema: {tc[0]}.{tc[1]} is declared twice (lines {seen[tc]} and {i})")
        else:
            seen[tc] = i
    _, trows = read_table(area, "_tables")
    seen = {}
    for i, r in enumerate(trows, start=2):
        t = (r.get("table") or "").strip()
        if t in seen:
            p.append(f"{rel(area)}:_tables: {t!r} is declared twice (lines {seen[t]} and {i})")
        seen[t] = i
        if not (r.get("purpose") or "").strip():
            p.append(f"{rel(area)}:_tables: {t!r} has no purpose - the record describes itself (CLAUDE.md §1)")
    return p


def load_keys():
    """Global index: (area_name, table) -> set of key values."""
    idx = {}
    for a in areas():
        tables, cols = schema(a)
        for t in tables:
            spec = cols.get(t) or []
            kc = key_column(spec)
            if not kc:
                continue
            _, rows = read_table(a, t)
            idx[(a.name, t)] = {(r.get(kc) or "").strip() for r in rows}
    return idx


def check_area(area: Path, keyidx) -> list[str]:
    p: list[str] = []
    tables, cols = schema(area)
    if not tables:
        return [f"{rel(area)}: data/_tables.csv is missing or empty"]

    files = {f.stem for f in (area / "data").glob("*.csv") if not f.name.startswith("_")}
    folders = {t for t in FOLDER_TABLES if (area / "data" / t).is_dir()}
    for t in sorted(files - set(tables)):
        p.append(f"{rel(area)}: data/{t}.csv exists but {t!r} is not declared in _tables.csv")
    for t in sorted(folders - set(tables)):
        p.append(f"{rel(area)}: data/{t}/ exists but {t!r} is not declared in _tables.csv")
    for t in sorted(set(tables) - files - set(FOLDER_TABLES)):
        p.append(f"{rel(area)}: _tables.csv declares {t!r} but data/{t}.csv does not exist")
    for t in sorted(files & set(FOLDER_TABLES)):
        p.append(f"{rel(area)}: {t} keeps one row per file in data/{t}/, not in data/{t}.csv")

    for t in sorted(set(tables) & (files | set(FOLDER_TABLES))):
        spec = cols.get(t) or []
        if not spec:
            p.append(f"{rel(area)}:{t} has no columns declared in _schema.csv")
            continue
        kc = key_column(spec)
        if not kc:
            n = len([c for c in spec if c.get("type") == "key"])
            p.append(f"{rel(area)}:{t} declares {n} key columns in _schema.csv (want exactly 1)")
            continue
        for c in spec:
            canon = VOCAB.get((t, c["column"]))
            if canon and (c.get("type") or "") != canon:
                p.append(
                    f"{rel(area)}:_schema: {t}.{c['column']} is declared {c.get('type')!r} "
                    f"but this column's vocabulary belongs to the tool: it must be {canon}"
                )
        declared = [c["column"] for c in spec]
        for c in TOOL_COLUMNS.get(t, ()):
            if c not in declared:
                p.append(f"{rel(area)}:_schema: {t} must declare {c!r} - the tool and the app read it")
        if t in ("work", "briefs", "steps") and area.name != PROCESS and process_area() is not None:
            p.append(f"{rel(area)}: keeps a {t} table, but every task lives in the Process (01-PROCESS, D-878) - "
                     "move its rows there with the project's prefix")
        if t == "work":
            for c in WORK_COLUMNS:
                if c not in declared:
                    p.append(f"{rel(area)}:_schema: work must declare {c!r} - the app's Later and the reading order need it in every project (D-659)")
        if t in FOLDER_TABLES:
            if declared[0] != kc:
                p.append(f"{rel(area)}:_schema: {t}'s key must be its first column (it names the file)")
            p += check_folder(area, t, declared, kc)
        hdr, rows = read_table(area, t)
        want = set(declared)
        have = set(hdr)
        for c in sorted(want - have):
            p.append(f"{rel(area)}:{t} is missing declared column {c!r}")
        for c in sorted(have - want):
            p.append(f"{rel(area)}:{t} has column {c!r}, which _schema.csv does not declare")

        # A schema mistake is one problem, not one per row (plan P20/P22).
        for c in spec:
            typ = (c.get("type") or "str")
            if (bad_value(typ, "x") or "").startswith("has an unknown declared type"):
                p.append(f"{rel(area)}:_schema: {t}.{c['column']} has an unknown type {typ!r}")
            if (c.get("required") or "").lower() not in ("", "yes", "no"):
                p.append(f"{rel(area)}:_schema: {t}.{c['column']} required must be yes or no")
            target = (c.get("ref") or "").strip()
            if target:
                bad = ref_target_problem(area, target)
                if bad:
                    p.append(f"{rel(area)}:_schema: {t}.{c['column']} ref={target!r} {bad}")
        seen = {}
        for i, r in enumerate(rows, start=2):
            k = (r.get(kc) or "").strip()
            if not k:
                p.append(f"{rel(area)}:{t} line {i}: the key column {kc!r} is empty")
                continue
            if k in seen:
                p.append(f"{rel(area)}:{t}: duplicate key {k!r} (lines {seen[k]} and {i})")
            else:
                seen[k] = i
            p += value_problems(area, t, spec, r, k, keyidx)
        if t not in FOLDER_TABLES:
            # A row with more cells than its header loses them on the next write (read_table
            # zips to the header), so it is refused while the cells are still there to rescue.
            _raw_hdr, raw_body = read_csv_rows(area / "data" / f"{t}.csv")
            for i, raw in enumerate(raw_body, start=2):
                if len(raw) > len(_raw_hdr) and any(x.strip() for x in raw[len(_raw_hdr):]):
                    p.append(f"{rel(area)}:{t} line {i}: {len(raw)} cells under a {len(_raw_hdr)}-column "
                             "header - the extra cells would be lost on the next write")
        if t == "blocks":
            p += check_blocks(area, rows)
        if t == "inbox":
            p += check_inbox(area, rows)
        if t in ("decisions", "log", "retired", "inbox"):
            continue
        for r in rows:
            k = (r.get(kc) or "").strip()
            if t == "work" and (r.get("reply") or "").strip() == "value" and not (r.get("unit") or "").strip():
                p.append(f"{rel(area)}:work:{k}: reply is value but unit is empty - say what number he types (D-406)")
            for col, v in r.items():
                v = v or ""
                # CLAUDE.md §1: 00-CAR states what IS, never how it was decided.
                if block_prefix(area) == "CAR" and t != "blocks":
                    for hit in re.findall(r"\b(?:D-\d{3}|BLK-\d{1,4})\b", v):
                        p.append(f"{rel(area)}:{t}:{k}: {col} cites {hit} - 00-CAR never cites a "
                                 "decision or a block (CLAUDE.md §1); say what the car is")
                # The cad/ fence: nothing in the record cites a drawing as evidence.
                if re.search(r"(?<![\w-])cad/", v):
                    p.append(f"{rel(area)}:{t}:{k}: {col} cites a file in cad/ - the record never "
                             "cites a drawing (00-design/README.md); promote the fact into a row instead")
    p += check_meta(area)
    p += check_decisions(area)
    p += check_phase(area)
    p += check_briefs(area)
    p += check_process(area)
    p += check_gates(area)
    p += check_electrical(area)[0]
    return p


# ------------------------------------------------------------- electrical (Y1, R7)
#
# The structural checks above ask whether the record describes itself consistently. These ask
# whether it describes a harness that can carry its own currents: a wire behind a fuse that
# would melt before the fuse opened, a PMU output set above what its pin can do, a lamp's inrush
# past the hardware peak, a star-stud return too thin for its leg, a Deutsch pin carrying more
# than its series rating, a load with no fuse, a fuse with no wire, a relay contact that nothing
# feeds. Each was found by hand once (the 2026-09-28 review, R8-R16); twice is a pattern.
#
# Tables read (R6): awg (ampacity in air and in a bundle, ohms per kft, by gauge); params
# (bundle_derate is applied by the awg table itself; vdrop_max_v, pmu_total_a); pins (the PMU's
# outputs: ch, awg, est_a, enable_a, hw_max_a, peak_a, inrush_x, state, hold); fuses (rating,
# state); relays (c30, c85, c86, c87, state); cavities (housing, src, awg, state, route, hold);
# node_conductors (src, dst, awg, hold); housings (code, leg); series (rated, by DT / DTP);
# routes (ft, model_ft); devices (terminals, route); grounds (kind, zone, awg); loads (ch).
#
# A finding on a row whose `hold` names an open block is not a refusal: the question is already
# his, and a record that waits on a person is exit code 2 (CLAUDE.md §1). Once the block is gone
# the hold is a reference to nothing, the structural check refuses it, and the finding returns.

ELECTRICAL_TABLES = ("awg", "params", "pins", "fuses", "relays", "cavities", "node_conductors",
                     "housings", "series", "routes", "devices", "grounds", "loads", "backbone",
                     "cables", "colours")


def _first_num(v):
    """The first number in a cell: '7.5 A' -> 7.5, '12.8 / 13.1 stall' -> 12.8, '' -> None."""
    m = re.search(r"\d+(?:\.\d+)?", v or "")
    return float(m.group(0)) if m else None


def _gauge(v):
    """The first gauge in a cell: '16 sh' -> '16', '12 / 16' -> '12', '1/0' -> '1/0', '—' -> None."""
    m = re.search(r"(?<![\d/])(1/0|2/0|\d{1,2})(?![\d/])", v or "")
    return m.group(1) if m else None


class _Electrical:
    """Everything the electrical checks look up, indexed once per area."""

    def __init__(self, rows):
        self.rows = rows
        self.awg = {r["awg"].strip(): r for r in rows["awg"] if (r.get("awg") or "").strip()}
        self.params = {(r.get("key") or "").strip(): (r.get("value") or "").strip() for r in rows["params"]}
        self.pins = {(r.get("ch") or "").strip(): r for r in rows["pins"] if (r.get("ch") or "").strip()}
        self.fuses = {(r.get("id") or "").strip(): r for r in rows["fuses"]}
        self.relays = {(r.get("id") or "").strip(): r for r in rows["relays"]}
        self.cavs = {(r.get("id") or "").strip(): r for r in rows["cavities"]}
        self.conds = {(r.get("id") or "").strip(): r for r in rows["node_conductors"]}
        self.housings = {(r.get("code") or "").strip(): r for r in rows["housings"]}
        self.routes = {(r.get("id") or "").strip(): r for r in rows["routes"]}
        self.series = {(r.get("id") or "").strip(): _first_num(r.get("rated")) for r in rows["series"]}
        self.series_rows = {(r.get("id") or "").strip(): r for r in rows["series"]}
        self.colours = {(r.get("id") or "").strip(): r for r in rows["colours"]}
        codes = sorted(self.housings, key=len, reverse=True)
        self.cav_re = re.compile(r"\b(" + "|".join(re.escape(c) for c in codes) + r")\s+(\d{1,2})\b") if codes else None
        # devices.terminals ties '<terminal> → <housing> <cav>' to the device (as rx7.py diagrams reads it)
        self.device_of = {}
        for d in rows["devices"]:
            if not self.cav_re:
                break
            for h, c in self.cav_re.findall(d.get("terminals") or ""):
                self.device_of.setdefault(f"{h} {int(c)}", d)

    def amps(self, gauge, bundled):
        r = self.awg.get(gauge or "")
        if not r:
            return None
        return _first_num(r.get("amp_bundle" if bundled else "amp_air"))

    def ohm_kft(self, gauge):
        r = self.awg.get(gauge or "")
        return _first_num(r.get("ohm_per_kft")) if r else None

    def leg_of(self, housing):
        return (self.housings.get(housing, {}).get("leg") or "").split(" (")[0].strip()

    def series_of(self, housing, cavity=None):
        """The contact a conductor is crimped in, as a `series` row id. A housing's own `series`
        column says it (DT, DTP, DRC16, DRC20, HW for a bundle hard-wired at a box, HD for a
        mixed-contact Deutsch circular, DRB for the Fuse & Relay Box's Deutsch DRB); in an HD or
        a DRB housing the cavity's `contact` picks HD12 / HD16 / HD20 or DRB4 / DRB8 / DRB12 /
        DRB16 (D-600, D-606, D-612, D-764). A housing that says nothing is DTP where its leg_side
        or box_side names a DTP part, else DT, as before."""
        h = self.housings.get(housing, {})
        s = (h.get("series") or "").strip()
        if s in ("HD", "DRB"):
            c = self.cavs.get(cavity) if cavity else None
            size = ((c or {}).get("contact") or "16").strip()
            return s + size
        if s:
            return s
        return "DTP" if "DTP" in ((h.get("leg_side") or "") + " " + (h.get("box_side") or "")) else "DT"

    def seal_range(self, series):
        """(low, high) AWG the series' contact seals - from series.wire, '14–20 AWG seal'."""
        r = self.series_rows.get(series, {})
        nums = [int(x) for x in re.findall(r"\d{1,2}", r.get("wire") or "")]
        return (min(nums), max(nums)) if len(nums) >= 2 else None

    def at_post(self, housing):
        """Where a leg leaves the dash: the dash post until the overhaul, the PMU box (D-596), the
        distribution panel (D-689), the FRB since D-727 (housings.where, Y157)."""
        return (self.housings.get(housing, {}).get("where") or "").strip() in ("Dash post", "PMU box", "distribution panel", "FRB")

    def protection(self, text, depth=0):
        """(amps, basis) that the device upstream of a conductor lets through: a PMU channel's
        soft fuse (enable_a), a fuse's rating, the Class-T behind the busbar, a relay contact's
        own feed, another cavity's or node conductor's protection. (None, '') for ground,
        signal, module-switched and anything the record does not size."""
        s = text or ""
        if depth > 6 or not s.strip():
            return None, ""
        m = re.search(r"\bO(\d{1,2})\b", s)
        if m:
            pin = self.pins.get("O" + m.group(1))
            if pin:
                a = _first_num(pin.get("enable_a"))
                return (a, f"O{m.group(1)} soft fuse {a:g} A") if a is not None else (None, "")
        m = re.search(r"\bF(\d{1,2})\b", s)
        if m and ("F" + m.group(1)) in self.fuses:
            f = self.fuses["F" + m.group(1)]
            a = _first_num(f.get("rating"))
            return (a, f"F{m.group(1)} {a:g} A") if a is not None else (None, "")
        if re.search(r"Class-T|busbar|DP-BAT", s, re.I):
            a = _first_num((self.fuses.get("Class-T") or {}).get("rating"))
            return (a, f"Class-T {a:g} A") if a is not None else (None, "")
        m = re.search(r"\bK(\d{1,2})\b(?:\s+terminal)?\s+87a?\b", s)
        if m and ("K" + m.group(1)) in self.relays:
            return self.protection(self.relays["K" + m.group(1)].get("c30"), depth + 1)
        m = re.search(r"\bN(\d{2})\b", s)
        if m and ("N" + m.group(1)) in self.conds:
            return self.protection(self.conds["N" + m.group(1)].get("src"), depth + 1)
        if self.cav_re:
            m = self.cav_re.search(s)
            if m:
                cid = f"{m.group(1)} {int(m.group(2))}"
                if cid in self.cavs:
                    return self.protection(self.cavs[cid].get("src"), depth + 1)
        return None, ""

    def route_ft(self, cav):
        """(feet, 'measured'|'estimate') for a cavity's run: its own route, else its device's."""
        rid = (cav.get("route") or "").strip()
        if not rid:
            d = self.device_of.get((cav.get("id") or "").strip())
            rid = (d.get("route") or "").strip() if d else ""
        r = self.routes.get(rid)
        if not r:
            return None, ""
        ft = _first_num(r.get("ft"))
        if ft is not None:
            return ft, "measured"
        ft = _first_num(r.get("model_ft"))
        return (ft, "estimate") if ft is not None else (None, "")


def check_electrical(area: Path, rows=None):
    """Y1. Returns (problems, waits). `rows` lets the selftest hand in tables without files."""
    if rows is None:
        tables, _ = schema(area)
        if not all(t in tables for t in ELECTRICAL_TABLES):
            return [], []
        rows = {t: read_table(area, t)[1] for t in ELECTRICAL_TABLES}
    e = _Electrical(rows)
    problems, waits = [], []
    where = rel(area)

    def report(table, key, hold, msg):
        (waits if (hold or "").strip() else problems).append(
            f"{where}:{table}:{key}: {msg}" + (f" (held by block {hold.strip()})" if (hold or "").strip() else ""))

    # E1 - the wire behind a protection device must carry what that device lets through.
    for c in rows["cavities"]:
        cid = (c.get("id") or "").strip()
        if (c.get("state") or "") not in ("LIVE", "CAPPED"):
            continue
        g = _gauge(c.get("awg"))
        amps, basis = e.protection(c.get("src"))
        if g is None or amps is None:
            continue
        bundled = e.leg_of(c.get("housing") or "") != "Drop"
        cap = e.amps(g, bundled)
        if cap is None:
            report("cavities", cid, c.get("hold"), f"awg={g!r} is not in the awg table")
        elif amps > cap:
            report("cavities", cid, c.get("hold"),
                   f"{g} AWG carries {cap:g} A {'in a bundle' if bundled else 'in air'} but sits behind {basis}")
    for n in rows["node_conductors"]:
        nid = (n.get("id") or "").strip()
        g = _gauge(n.get("awg"))
        amps, basis = e.protection(n.get("src"))
        if g is None or amps is None:
            continue
        cap = e.amps(g, False)
        if cap is None:
            report("node_conductors", nid, n.get("hold"), f"awg={g!r} is not in the awg table")
        elif amps > cap:
            report("node_conductors", nid, n.get("hold"),
                   f"{g} AWG carries {cap:g} A in air but sits behind {basis}")

    # E11 - a heavy cable carries what the fuse protecting it lets through (Y165): its own rated
    # ampacity where a decision gives one (cables.ampacity), else the awg table's figure in air.
    frate = {(f.get("id") or "").strip(): _first_num(f.get("rating")) for f in rows["fuses"]}
    for cb in rows.get("cables", []):
        cid, fid = (cb.get("id") or "").strip(), (cb.get("fuse") or "").strip()
        if not fid:
            continue
        amps = frate.get(fid)
        cap = _first_num(cb.get("ampacity")) or e.amps(_gauge(cb.get("awg")), False)
        if amps is None or cap is None:
            report("cables", cid, "", f"no rating to weigh: fuse {fid} or awg {cb.get('awg')!r} has no figure")
        elif amps > cap:
            report("cables", cid, "", f"{cb.get('awg')} AWG carries {cap:g} A but sits behind {fid} at {amps:g} A")

    # E2 - a PMU output is set within its pin, its wire and the unit; E3 - its inrush within the peak.
    total = 0.0
    for p in rows["pins"]:
        ch = (p.get("ch") or "").strip()
        if (p.get("type") or "") != "output" or (p.get("state") or "") != "LIVE":
            continue
        en, hw, peak = _first_num(p.get("enable_a")), _first_num(p.get("hw_max_a")), _first_num(p.get("peak_a"))
        est, ix = _first_num(p.get("est_a")), _first_num(p.get("inrush_x"))
        if en is not None and hw is not None and en > hw:
            report("pins", ch, p.get("hold"), f"enable_a {en:g} A is above the pin's hardware maximum {hw:g} A")
        g = _gauge(p.get("awg"))
        cap = e.amps(g, False) if g else None
        if en is not None and cap is not None and en > cap:
            report("pins", ch, p.get("hold"), f"{g} AWG carries {cap:g} A in air but the soft fuse is {en:g} A")
        if est is not None and ix is not None and peak is not None and est * ix > peak:
            report("pins", ch, p.get("hold"),
                   f"inrush {ix:g} x {est:g} A = {est * ix:g} A is above the pin's peak {peak:g} A")
        total += est or 0.0
    cap_total = _first_num(e.params.get("pmu_total_a"))
    if cap_total is not None and total > cap_total:
        problems.append(f"{where}:pins: the outputs' est_a sum to {total:g} A, above the unit's {cap_total:g} A")

    # E4 - voltage drop along a measured or estimated route, out and back.
    vmax = _first_num(e.params.get("vdrop_max_v"))
    for c in rows["cavities"]:
        cid = (c.get("id") or "").strip()
        if vmax is None or (c.get("state") or "") not in ("LIVE", "CAPPED"):
            continue
        m = re.match(r"\s*O(\d{1,2})\s*$", c.get("src") or "")
        if not m:
            continue
        est = _first_num((e.pins.get("O" + m.group(1)) or {}).get("est_a"))
        g = _gauge(c.get("awg"))
        ohm = e.ohm_kft(g)
        ft, how = e.route_ft(c)
        if est is None or ohm is None or ft is None:
            continue
        drop = 2 * ft / 1000.0 * ohm * est
        if drop > vmax:
            report("cavities", cid, c.get("hold"),
                   f"{drop:.2f} V drop over {ft:g} ft ({how}) of {g} AWG at {est:g} A, above {vmax:g} V")

    # E5 - each leg's star stud carries the leg's outputs.
    by_leg = {}
    for c in rows["cavities"]:
        if (c.get("state") or "") != "LIVE":
            continue
        m = re.match(r"\s*O(\d{1,2})\s*$", c.get("src") or "")
        if not m:
            continue
        leg = e.leg_of(c.get("housing") or "")
        if leg and leg != "Drop":
            by_leg.setdefault(leg, {})["O" + m.group(1)] = _first_num((e.pins.get("O" + m.group(1)) or {}).get("est_a")) or 0.0
    for gnd in rows["grounds"]:
        if (gnd.get("kind") or "") != "stud":
            continue
        zone = (gnd.get("zone") or "").strip()
        leg = next((l for l in by_leg if l.startswith(zone)), None)
        if not leg:
            continue
        need = sum(by_leg[leg].values())
        cap = e.amps(_gauge(gnd.get("awg")), False)
        if cap is not None and need > cap:
            report("grounds", (gnd.get("id") or "").strip(), gnd.get("hold"),
                   f"{gnd.get('awg')} AWG stud carries {cap:g} A but {leg} returns {need:g} A of outputs through it")

    # E6 - a Deutsch pin never carries more than its series rating.
    for c in rows["cavities"]:
        cid = (c.get("id") or "").strip()
        if (c.get("state") or "") not in ("LIVE", "CAPPED"):
            continue
        amps, basis = e.protection(c.get("src"))
        if amps is None:
            continue
        series = e.series_of(c.get("housing") or "", (c.get("id") or "").strip())
        rated = e.series.get(series)
        if rated is not None and amps > rated:
            m = re.search(r"\d+$", series)
            size = m.group(0) if m else ("12" if series == "DTP" else "16")
            report("cavities", cid, c.get("hold"), f"a {series} size-{size} contact is rated {rated:g} A but sits behind {basis}")

    # E7 - nothing is left out: every live output, fuse and relay contact lands somewhere; every
    # load names a real channel; every live leg conductor has a run to follow.
    text = " ".join((c.get("src") or "") for c in rows["cavities"]) + " " + " ".join(
        (n.get("src") or "") + " " + (n.get("dst") or "") for n in rows["node_conductors"]) + " " + " ".join(
        (r.get("c30") or "") + " " + (r.get("c86") or "") for r in rows["relays"]) + " " + " ".join(
        (b.get("protection") or "") + " " + (b.get("run") or "") for b in rows["backbone"]) + " " + " ".join(
        (cb.get("run") or "") + " " + (cb.get("note") or "") for cb in rows["cables"]) + " " + " ".join(
        (d.get("terminals") or "") for d in rows["devices"])
    for p in rows["pins"]:
        ch = (p.get("ch") or "").strip()
        if (p.get("type") or "") == "output" and (p.get("state") or "") == "LIVE" and not re.search(rf"\b{ch}\b", text):
            report("pins", ch, p.get("hold"), "a LIVE output that no cavity, node conductor or relay names")
    for f in rows["fuses"]:
        fid = (f.get("id") or "").strip()
        if (f.get("state") or "") == "LIVE" and re.match(r"F\d+$", fid) and not re.search(rf"\b{fid}\b", text):
            report("fuses", fid, f.get("hold"), "a LIVE fuse that no cavity or node conductor names - the wire it protects is missing")
    for r in rows["relays"]:
        rid = (r.get("id") or "").strip()
        if (r.get("state") or "") not in ("LIVE", "SPARE"):
            continue
        for col in ("c86", "c85", "c30", "c87"):
            if not (r.get(col) or "").strip():
                report("relays", rid, r.get("hold"), f"{col} is empty - the coil or the contact has nowhere to go")
        if (r.get("state") or "") == "LIVE" and not re.search(rf"\b{rid}\s+(?:terminal\s+)?87a?\b", text) \
                and not re.search(r"starter|block", r.get("c87") or "", re.I):
            report("relays", rid, r.get("hold"), "a LIVE relay whose 87 contact no cavity or node conductor names")
    for ld in rows["loads"]:
        for ch in re.findall(r"\bO\d{1,2}\b", ld.get("ch") or ""):
            if ch not in e.pins:
                report("loads", (ld.get("id") or "").strip(), ld.get("hold"), f"ch names {ch}, which is not a pin")
    for c in rows["cavities"]:
        cid = (c.get("id") or "").strip()
        leg = e.leg_of(c.get("housing") or "")
        if (c.get("state") or "") in ("LIVE", "CAPPED") and leg and leg != "Drop" and e.at_post(c.get("housing") or ""):
            if (c.get("route") or "").strip() == "" and cid not in e.device_of:
                report("cavities", cid, c.get("hold"), "no run to follow: neither cavities.route nor a device's terminals names it")
    # E8 - a cavity fed by a node conductor names the same source the conductor does.
    feeds = {}
    for n in rows["node_conductors"]:
        if e.cav_re:
            for h, cv in e.cav_re.findall(n.get("dst") or ""):
                feeds.setdefault(f"{h} {int(cv)}", []).append(n)
    for c in rows["cavities"]:
        cid = (c.get("id") or "").strip()
        m = re.match(r"\s*(O\d{1,2}|F\d{1,2})\s*$", c.get("src") or "")
        if not m or cid not in feeds:
            continue
        srcs = feeds[cid]
        if not any(re.search(rf"\b{m.group(1)}\b", n.get("src") or "") or re.search(rf"\b{m.group(1)}\b", n.get("dst") or "") for n in srcs):
            names = ", ".join((n.get("id") or "") + " from " + (n.get("src") or "") for n in srcs)
            report("cavities", cid, c.get("hold"), f"src is {m.group(1)} but the node feeds it by {names}")

    # E9 - a wire fits the contact it is crimped in: the series' seal range, both sides.
    for c in rows["cavities"]:
        cid = (c.get("id") or "").strip()
        g = _gauge(c.get("awg"))
        ser = e.series_of(c.get("housing") or "", (c.get("id") or "").strip())
        rng = e.seal_range(ser)
        if g and g.isdigit() and rng and (c.get("state") or "") in ("LIVE", "CAPPED") and not rng[0] <= int(g) <= rng[1]:
            report("cavities", cid, c.get("hold"), f"{g} AWG is outside the {ser} contact's {rng[0]}-{rng[1]} AWG seal range")
    for n in rows["node_conductors"]:
        nid = (n.get("id") or "").strip()
        gs = [int(x) for x in re.findall(r"(?<![\d/])\d{1,2}(?![\d/])", n.get("awg") or "")]
        if not gs or not e.cav_re:
            continue
        for h, cv in e.cav_re.findall(n.get("dst") or ""):
            ser = e.series_of(h, "%s %d" % (h, int(cv)))
            rng = e.seal_range(ser)
            if rng and not any(rng[0] <= g <= rng[1] for g in gs):
                report("node_conductors", nid, n.get("hold"), f"{n.get('awg')} AWG lands in {h} {int(cv)}, a {ser} contact sealing {rng[0]}-{rng[1]} AWG")
                break

    # E10 - the colour family allows the gauge (colours.gauges).
    def colour_ok(colour, gauge):
        toks = re.findall(r"[A-Za-z]+", colour or "")
        if not toks or not gauge:
            return True
        for cid_, row in e.colours.items():
            if any(re.search(rf"\b{t}\b", cid_) for t in toks):
                allowed = re.findall(r"(?<![\d/])(1/0|\d{1,2})(?![\d/])", row.get("gauges") or "")
                return gauge in allowed
        return True
    def _last_gauge(v):
        gs = re.findall(r"(?<![\d/])(1/0|2/0|\d{1,2})(?![\d/])", v or "")
        return gs[-1] if gs else None
    for c in rows["cavities"]:
        g = _last_gauge(c.get("awg"))
        if (c.get("state") or "") in ("LIVE", "CAPPED") and not colour_ok(c.get("colour"), g):
            report("cavities", (c.get("id") or "").strip(), c.get("hold"), f"{c.get('colour')} is not a {g} AWG colour (colours)")
    for n in rows["node_conductors"]:
        g = _last_gauge(n.get("awg"))
        if not colour_ok(n.get("colour"), g):
            report("node_conductors", (n.get("id") or "").strip(), n.get("hold"), f"{n.get('colour')} is not a {g} AWG colour (colours)")
    return problems, waits


def distance_to_done(area: Path):
    """Y9: how far an electrical area is from done, as numbers - the electrical checks' problems
    and held findings, the sim decks' last result (00-design/sim/.results, written by run.sh:
    'passed total date'), the rows still marked confirm among what is bought (parts: need_rule,
    spec, used_for, basis) and what is cut (live or capped cavities' lands_on and src_note, node
    conductors' notes, routes without a measured ft), the open blocks, and the review rows still
    open (work stage R). None for an area without the electrical tables."""
    tables, _ = schema(area)
    if not all(t in tables for t in ELECTRICAL_TABLES):
        return None
    problems, waits = check_electrical(area)
    d = {"problems": len(problems), "held": len(waits)}
    res = area / "00-design" / "sim" / ".results"
    d["sims"] = None
    if res.exists():
        parts = res.read_text().split()
        if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
            d["sims"] = (int(parts[0]), int(parts[1]), parts[2] if len(parts) > 2 else "")
    _, prows = read_table(area, "parts")
    d["confirm_parts"] = sum(1 for r in prows if (r.get("need_rule") or "") == "confirm" or any(
        "confirm" in (r.get(c) or "").lower() for c in ("spec", "used_for", "basis")))
    _, cavs = read_table(area, "cavities")
    _, conds = read_table(area, "node_conductors")
    d["confirm_cut"] = sum(1 for r in cavs if (r.get("state") or "") in ("LIVE", "CAPPED") and any(
        "confirm" in (r.get(c) or "").lower() for c in ("lands_on", "src_note"))) + sum(
        1 for r in conds if "confirm" in (r.get("note") or "").lower())
    _, routes = read_table(area, "routes")
    d["routes_unmeasured"] = sum(1 for r in routes if not (r.get("ft") or "").strip())
    d["routes"] = len(routes)
    d["blocks"] = len(read_table(area, "blocks")[1]) if "blocks" in tables else 0
    _, work = project_work(area)
    d["review_open"] = sum(1 for r in work if (r.get("stage") or "") == "R" and (r.get("state") or "") == "open")
    return d


def done_line(d) -> str:
    sims = f"{d['sims'][0]}/{d['sims'][1]}" + (f" ({d['sims'][2]})" if d["sims"][2] else "") if d["sims"] else "not run"
    return (f"   DONE   checks {d['problems']} · held {d['held']} · sims {sims} · confirm: {d['confirm_parts']} parts, "
            f"{d['confirm_cut']} cut rows, {d['routes_unmeasured']}/{d['routes']} routes unmeasured · blocks {d['blocks']} · "
            f"review rows open {d['review_open']}")


def check_folder(area: Path, t: str, declared, kc) -> list[str]:
    """Each file of a folder table is one row, under the declared header, named by its key."""
    p = []
    for f in folder_files(area, t):
        hdr, body = read_csv_rows(f)
        where = rel(f)
        if set(hdr) != set(declared):
            p.append(f"{where}: its header is not {t}'s declared columns")
            continue
        if len(body) != 1:
            p.append(f"{where}: holds {len(body)} rows - a {t} file holds exactly one")
            continue
        if len(body[0]) > len(hdr) and any(x.strip() for x in body[0][len(hdr):]):
            p.append(f"{where}: {len(body[0])} cells under a {len(hdr)}-column header - the extra "
                     "cells (his words?) would be lost on the next write")
        key = body[0][hdr.index(kc)].strip()
        if key != f.stem:
            p.append(f"{where}: its {kc} is {key!r} - the file must be named {key}.csv")
    return p


def check_blocks(area: Path, rows) -> list[str]:
    """The clarity bar (§4): every block answerable from its row alone."""
    p, px = [], block_prefix(area)
    closed = tree_index().get("blocks_closed", set())
    for r in rows:
        bid = (r.get("id") or "").strip()
        m = BLOCK_ID_RE.match(bid)
        if not m:
            p.append(f"{rel(area)}:blocks:{bid}: not a block id (<prefix>.<nn>, D-356)")
            continue
        if m.group(1) != px:
            p.append(f"{rel(area)}:blocks:{bid}: this area's blocks are {px}.<nn>")
        opts = parse_options(r.get("options", ""))
        if opts is None:
            p.append(f"{rel(area)}:blocks:{bid}: options must be one per line, each starting "
                     "(a) , (b) … - the app shows each as a button")
        elif len(opts) < 2:
            p.append(f"{rel(area)}:blocks:{bid}: a block offers at least two options")
        elif [x for x, _ in opts] != [chr(ord("a") + i) for i in range(len(opts))]:
            p.append(f"{rel(area)}:blocks:{bid}: options are lettered (a), (b), (c) … in order")
        for col in ("ask", "why", "options", "recommend", "stops", "title"):
            if "TO WRITE" in (r.get(col) or ""):
                p.append(f"{rel(area)}:blocks:{bid}: {col} still says TO WRITE")
        if opts and len(opts) >= 2 and not recommended_letter(r.get("recommend", ""), [x for x, _ in opts]):
            p.append(f"{rel(area)}:blocks:{bid}: recommend must name an option first - '(a), unless …' - "
                     "the app's 'follow the recommendation' reads that letter")
        if bid in closed:
            p.append(f"{rel(area)}:blocks:{bid}: a standing decision closes it - delete the block (§4)")
    return p


def check_inbox(area: Path, rows) -> list[str]:
    p = []
    for r in rows:
        iid = (r.get("id") or "").strip()
        want = f"{(r.get('target') or '').strip()}~{(r.get('device') or '').strip()}"
        if iid != want:
            p.append(f"{rel(area)}:inbox:{iid}: its id must be <target>~<device> ({want})")
        if not (r.get("choice") or "").strip() and not (r.get("text") or "").strip():
            p.append(f"{rel(area)}:inbox:{iid}: holds neither a choice nor any words")
    return p


def ref_ok(area: Path, target: str, value: str, keyidx) -> bool:
    if ":" in target:
        aname, rest = target.split(":", 1)
    else:
        aname, rest = area.name, target
    tname = rest.split(".", 1)[0]
    keys = keyidx.get((aname, tname))
    if keys is None:
        return False
    return value in keys


def check_decisions(area: Path) -> list[str]:
    p = []
    if not (area / "data" / "decisions.csv").exists():
        return p
    idx = tree_index()
    archived = archived_decision_ids()
    _, rows = read_table(area, "decisions")
    for r in rows:
        i = (r.get("id") or "").strip()
        if not i:
            continue
        st = (r.get("status") or "").strip()
        body = (r.get("body") or "").strip()
        # Only a standing decision must have a body. A superseded, withdrawn or inherited
        # row is allowed to be a tombstone: the id is reserved, the reasoning lives in the
        # decision that replaced it.
        if st == "standing" and not body:
            p.append(f"{rel(area)}:decisions:{i}: standing, but its body is empty")
        if st == "standing" and STUB_RE.search(body):
            p.append(f"{rel(area)}:decisions:{i}: standing, but its body is still the empty "
                     "stub `rx7.py new` wrote - write it or withdraw it")
        if st == "superseded" and not (r.get("superseded_by") or "").strip():
            p.append(f"{rel(area)}:decisions:{i}: superseded with no superseded_by")
        # The two columns gates and ids are derived from must hold ids, not prose (plan P20):
        # a typo in `closes` would close a phantom block and open every gate on it.
        known = idx["decisions"].keys() | archived
        for tok in re.findall(r"\S+", r.get("superseded_by") or ""):
            tok = tok.strip(",;")
            if tok and re.match(r"^D-\d+$", tok) and tok not in known:
                p.append(f"{rel(area)}:decisions:{i}: superseded_by names {tok}, which is no decision anywhere")
        for tok in re.split(r"[\s,;·]+", r.get("closes") or ""):
            if tok and not (BLOCK_ID_RE.match(tok) or re.match(r"^[A-Z]{1,4}-\d{1,4}[a-z]?$", tok) or tok == "chat"):
                p.append(f"{rel(area)}:decisions:{i}: closes has {tok!r}, which is not a block id, "
                         "a v2 question id or 'chat' - prose belongs in body")
    if (area / "data" / "decisions").is_dir():
        p.append(f"{rel(area)}: data/decisions/ exists - decision text lives in decisions.body (D-405)")
    return p


def check_phase(area: Path) -> list[str]:
    ph = project_kv(area).get("phase", "")
    if ph and ph not in PHASES:
        return [f"{rel(area)}:_project: phase {ph!r} is not one of " + "/".join(PHASES)]
    return []


def briefs_missing(work, briefs, steps):
    """The open rows of his that have no brief or no step (D-533): the TODO page is the
    step-by-step manual, so a row of his without them is a hole in it. Pure, for the
    selftest. Reads work, briefs, steps."""
    have = {(b.get("id") or "").strip() for b in briefs}
    stepped = {(x.get("work") or "").strip() for x in steps}
    out = []
    for w in work:
        if (w.get("owner") or "") != "camden" or (w.get("state") or "") not in ("open", "blocked"):
            continue
        wid = (w.get("id") or "").strip()
        lack = [n for n, ok in (("a brief", wid in have), ("steps", wid in stepped)) if not ok]
        if lack:
            out.append((wid, " and ".join(lack)))
    return out


def check_briefs(area: Path) -> list[str]:
    """In an area that declares `briefs` and `steps`, every open row of his has both (D-533)."""
    d = area / "data"
    if not ((d / "briefs.csv").exists() and (d / "steps.csv").exists() and (d / "work.csv").exists()):
        return []
    miss = briefs_missing(read_table(area, "work")[1], read_table(area, "briefs")[1], read_table(area, "steps")[1])
    return [f"{rel(area)}:work:{wid}: his open row has no {lack} - write its briefs row and its steps rows "
            "in the same pass (the TODO page is the step-by-step manual, D-533)" for wid, lack in miss]


def wave_order_problems(rows, wave_ids):
    """Open rows that wait on an open row of a LATER wave (D-878): a wave is an outcome, and an
    outcome cannot wait on one that comes after it. The tools lane (TL) is outside the order. Pure,
    for the selftest. Reads work (id, wave, state, gate) and the waves' order."""
    rank = {w: i for i, w in enumerate(wave_ids)}
    by_id = {(r.get("id") or "").strip(): r for r in rows}
    live = ("open", "blocked")
    out = []
    for r in rows:
        w = (r.get("wave") or "").strip()
        if (r.get("state") or "").strip() not in live or w == "TL" or w not in rank:
            continue
        for ref in parse_gate(r.get("gate", "")):
            g = by_id.get(ref)
            gw = (g.get("wave") or "").strip() if g else ""
            if g and gw != "TL" and gw in rank and (g.get("state") or "").strip() in live and rank[gw] > rank[w]:
                out.append(((r.get("id") or "").strip(), w, ref, gw))
    return out


def flow_problems(rows, wave_ids):
    """The Process's flow (D-878, D-885, D-909; sweep 4, 2026-12-07), three rules on the open rows:
    (1) the working order follows the gates - no row's seq is below the seq of an open row it waits
    on; (2) each wave's preparation (its PR row whose item begins "Prepare") stands, directly or
    through other rows, in the gate of every open row of his in that wave; (3) each fold row (a PR
    row whose item begins "Fold") waits, directly or through other rows, on every open row of his
    in its own wave, and the next wave's preparation waits on it. Pure, for the selftest. Reads
    work (id, wave, owner, state, gate, seq, item) and the waves' order."""
    live = ("open", "blocked")
    by_id = {(r.get("id") or "").strip(): r for r in rows}
    seq = lambda r: float((r.get("seq") or "0").strip() or 0)
    is_live = lambda r: (r.get("state") or "").strip() in live
    memo = {}
    def anc(i, path=()):
        if i in memo:
            return memo[i]
        if i in path:
            return set()
        out = set()
        for g in parse_gate(by_id[i].get("gate", "")):
            if g in by_id:
                out.add(g)
                out |= anc(g, path + (i,))
        memo[i] = out
        return out
    out = []
    for r in rows:
        if not is_live(r):
            continue
        for g in parse_gate(r.get("gate", "")):
            if g in by_id and is_live(by_id[g]) and seq(by_id[g]) > seq(r):
                out.append(f"{r['id']}: seq {r.get('seq')} is ahead of {g} (seq {by_id[g].get('seq')}), "
                           "which it waits on - move it after its gate in the working order")
    pr = [r for r in rows if (r.get("id") or "").startswith("PR.")]
    prep = {}
    for r in pr:
        if (r.get("item") or "").startswith("Prepare "):
            prep[(r.get("wave") or "").strip()] = r["id"]
    his = [r for r in rows if is_live(r) and (r.get("owner") or "") == "camden"]
    for r in his:
        w = (r.get("wave") or "").strip()
        if w in prep and r["id"] != prep[w] and prep[w] not in anc(r["id"]):
            out.append(f"{r['id']}: his row in {w} is not behind {prep[w]}, the wave's preparation - "
                       f"add {prep[w]} to the gate of the first row of its chain")
    order = [w for w in wave_ids if w != "TL"]
    for f in pr:
        if not is_live(f) or not (f.get("item") or "").startswith("Fold "):
            continue
        w = (f.get("wave") or "").strip()
        for r in his:
            if (r.get("wave") or "").strip() == w and r["id"] != f["id"] and r["id"] not in anc(f["id"]):
                out.append(f"{f['id']}: the fold of {w} does not wait on {r['id']} - add the wave's last rows to its gate")
        nxt = [x for x in order[order.index(w) + 1:] if x in prep] if w in order else []
        if nxt and is_live(by_id[prep[nxt[0]]]) and f["id"] not in anc(prep[nxt[0]]):
            out.append(f"{prep[nxt[0]]}: the preparation of {nxt[0]} does not wait on {f['id']}, the fold before it")
    return out


def check_process(area: Path) -> list[str]:
    """The Process's own rules (D-878): every row names a live project whose prefix it carries,
    no row waits on a later wave, and a brief's parts are rows of its project's parts (or
    00-CAR's). Reads 01-PROCESS work, waves, briefs; each area's _project and parts."""
    if area.name != PROCESS:
        return []
    p = []
    # The Process's own rows (PR: the deep research, each wave's preparation, the one freeze, the
    # road-legal checks) take its own prefix; every other row serves a project (D-879).
    prefix = {a.name: project_kv(a).get("work_prefix", "") for a in areas()}
    _, rows = read_table(area, "work")
    proj_of = {}
    for r in rows:
        wid, proj = (r.get("id") or "").strip(), (r.get("project") or "").strip()
        proj_of[wid] = proj
        if proj not in prefix or not prefix[proj]:
            p.append(f"{rel(area)}:work:{wid}: project {proj!r} is no area with a work_prefix in its _project")
        elif not wid.startswith(prefix[proj] + "."):
            p.append(f"{rel(area)}:work:{wid}: a {proj} row's id starts {prefix[proj]}. (its _project work_prefix)")
    taken = {}
    for a, px in prefix.items():
        if px:
            taken.setdefault(px, []).append(a)
    for px, who in taken.items():
        if len(who) > 1:
            p.append(f"{rel(area)}: work_prefix {px} is claimed by {', '.join(sorted(who))} - one project each")
    waves = [(r.get("id") or "").strip() for r in read_table(area, "waves")[1]] if "waves" in schema(area)[0] else []
    for msg in flow_problems(rows, waves):
        p.append(f"{rel(area)}:work:{msg}")
    for wid, w, ref, gw in wave_order_problems(rows, waves):
        p.append(f"{rel(area)}:work:{wid}: in {w} but waits on {ref} in {gw} - a row never waits on a later wave; "
                 "move one of them or rewrite the gate")
    if (area / "data" / "briefs.csv").exists():
        keys = {}
        for a in areas():
            if (a / "data" / "parts.csv").exists():
                keys[a.name] = {(r.get("id") or "").strip() for r in read_table(a, "parts")[1]}
        car = keys.get("00-CAR", set())
        for b in read_table(area, "briefs")[1]:
            bid = (b.get("id") or "").strip()
            own = keys.get(proj_of.get(bid, ""), set())
            for pid in [x for x in re.split(r"[\s,;|]+", b.get("parts") or "") if x]:
                if pid not in own and pid not in car:
                    p.append(f"{rel(area)}:briefs:{bid}: parts names {pid!r}, which is no parts row of "
                             f"{proj_of.get(bid) or 'its project'} or 00-CAR")
    return p


def run_check(sel=None):
    keyidx = load_keys()
    tree_index(fresh=True)
    problems = []
    for a in sel or areas():
        problems += check_area(a, keyidx)
        for t, i, key, pid in area_dropped_cites(a)[0]:
            problems.append(f"{rel(a)}:{t}:{key}: cites {pid}, a dropped part (line {i}) - "
                            "rewrite it to what stands, or say it is history")
    problems += check_supersedes()
    seen_prefix = {}
    for a in areas():
        px = block_prefix(a)
        if px and px in seen_prefix:
            problems.append(f"{rel(a)} and {rel(seen_prefix[px])} both own block prefix {px!r} - "
                            "their block ids would collide; renumber one directory")
        elif px:
            seen_prefix[px] = a
    problems += check_library(keyidx)
    # one fact, one row (R2): since the library's overhaul joined them (00-library L3), a spec
    # held twice is a contradiction, not an advisory
    for ids in dup_specs():
        problems.append(f"00-CAR:specs:{ids[1]}: states the same fact as {ids[0]} (item, value, part, applies) - "
                        f"join them (overhaul.py dedupe) or tell them apart in item")
    for stray in ("BLOCKS.md", "DECISIONS.md"):
        if (ROOT / stray).exists():
            problems.append(f"{stray} exists - blocks and decisions live in the record now (D-405)")
    return problems


PAGE_ROW_RE = re.compile(r"^(?:(?P<area>[0-9A-Za-z-]+):)?(?P<table>[a-z_]+):(?P<key>\S+)$")
PAGE_FINAL = ("parsed", "held", "indexed", "duplicate", "empty", "skipped")


def check_library(keyidx):
    """The library's own rules (D-574), when 00-CAR has `docs` and `pages`:
    - a page's `rows` name only rows that exist (`table:key`, or `area:table:key` elsewhere);
    - a page's id is its doc and its number, `<doc>.<nnn>`;
    - a doc marked `gone` has every page finished, and its file is no longer on disk;
    - a queue item that is claimed says by whom and when; a done one says when."""
    car = ROOT / "00-CAR"
    p = []
    if (car / "data" / "docs.csv").exists() and (car / "data" / "pages.csv").exists():
        docs = {(d.get("id") or "").strip(): d for d in read_table(car, "docs")[1]}
        open_pages = {}
        for r in read_table(car, "pages")[1]:
            pid, doc = (r.get("id") or "").strip(), (r.get("doc") or "").strip()
            n = _int(r.get("n"))
            if n is None or pid != f"{doc}.{n:03d}":
                p.append(f"00-CAR:pages:{pid}: its id is not <doc>.<nnn> for doc {doc!r} page {r.get('n')!r}")
            if (r.get("status") or "").strip() not in PAGE_FINAL:
                open_pages[doc] = open_pages.get(doc, 0) + 1
            for t in (r.get("rows") or "").split():
                m = PAGE_ROW_RE.match(t)
                if not m:
                    p.append(f"00-CAR:pages:{pid}: rows {t!r} is not table:key or area:table:key")
                    continue
                area = m.group("area") or "00-CAR"
                if m.group("key") not in keyidx.get((area, m.group("table")), set()):
                    p.append(f"00-CAR:pages:{pid}: rows {t!r} names no row")
        for did, d in docs.items():
            if (d.get("file") or "").strip() == "gone":
                if open_pages.get(did):
                    p.append(f"00-CAR:docs:{did}: marked gone with {open_pages[did]} page(s) not finished")
                if (d.get("path") or "").strip() and (ROOT / d["path"].strip()).exists():
                    p.append(f"00-CAR:docs:{did}: marked gone but {d['path'].strip()} is still on disk")
    for a in areas():
        if not (a / "data" / "queue.csv").exists():
            continue
        for r in read_table(a, "queue")[1]:
            st, qid = (r.get("state") or "").strip(), (r.get("id") or "").strip()
            if st == "claimed" and not ((r.get("agent") or "").strip() and (r.get("claimed") or "").strip()):
                p.append(f"{rel(a)}:queue:{qid}: claimed, but by whom or when is missing")
            if st == "done" and not (r.get("finished") or "").strip():
                p.append(f"{rel(a)}:queue:{qid}: done, but finished is empty")
    return p


def check_supersedes():
    """R4 both ways round: a standing decision that supersedes D-x means D-x is superseded,
    everywhere it has a row, and says by what. §3 calls two standing rulings that disagree a
    contradiction - which is exactly what an un-marked supersede is (D-355 / D-210 sat that
    way until 2026-09-21, and a gate on D-210 would have opened)."""
    rows = {}
    for a in areas():
        _, rs = read_table(a, "decisions")
        for r in rs:
            i = (r.get("id") or "").strip()
            if i:
                rows.setdefault(i, []).append((a, r))
    p = []
    archived = None
    for i, lst in rows.items():
        # An `inherited` copy with no owner anywhere would open every gate on it (plan P20).
        if all((r.get("status") or "").strip() == "inherited" for _a, r in lst):
            archived = archived_decision_ids() if archived is None else archived
            if i not in archived:
                p.append(f"{rel(lst[0][0])}:decisions:{i}: inherited, but no area or archive owns it - "
                         "carry the owner's row or withdraw it")
        for a, r in lst:
            if (r.get("status") or "").strip() != "standing":
                continue
            for old in re.findall(r"\bD-\d{3}\b", r.get("supersedes") or ""):
                for oa, orow in rows.get(old, []):
                    ost = (orow.get("status") or "").strip()
                    if ost not in ("superseded", "withdrawn"):
                        p.append(f"{rel(oa)}:decisions:{old}: {ost or 'no status'}, but {rel(a)} {i} "
                                 f"supersedes it - set status=superseded, superseded_by={i}")
    return p


_ARCHIVED = None


def archived_decision_ids():
    """Every decision id the archive still knows: v3 tables, v2 one-file decisions, and the
    v2 rendered DECISIONS.md pages (their `**D-### —` headings), so a cite to a v2 ruling
    resolves instead of counting as nothing (plan P22). Cached per process."""
    global _ARCHIVED
    if _ARCHIVED is not None and _ARCHIVED[0] == str(ROOT):
        return _ARCHIVED[1]
    ids = set()
    arch = ROOT / "99-ARCHIVE"
    for d in arch.rglob("D-*.md"):
        ids.add(d.stem)
    for f in arch.rglob("decisions.csv"):
        hdr, body = read_csv_rows(f)
        if "id" in hdr:
            ids |= {row[hdr.index("id")].strip() for row in body}
    # v2 pages head each ruling `**D-171 / D-172 — …**` (or `# D-…`), and the v2 registry
    # lists them as `| D-172 | active |`; only those line shapes count, never a cite in prose.
    heading = re.compile(r"^(?:\*\*|#{1,4}\s+\**|\|\s*)((?:D-\d{3}\s*/?\s*)+)", re.M)
    for f in arch.rglob("*.md"):
        if f.name not in ("DECISIONS.md", "ID-REGISTRY.md"):
            continue
        try:
            for run in heading.findall(f.read_text(encoding="utf-8", errors="replace")):
                ids |= set(re.findall(r"D-\d{3}", run))
        except OSError:
            pass
    _ARCHIVED = (str(ROOT), ids)
    return ids


def retired_pattern(term):
    """Whole-term matcher for the retired-term scan. Not inside a longer word or dotted
    number (before: no word char or full stop; after: no word char, and no full stop that
    continues into more text, so 01.11.3 and 01.110 stay silent), but a full stop that ends
    a sentence - followed by whitespace, a closing bracket or quote, or the end - is caught (MF1)."""
    return re.compile(r"(?<![\w.])" + re.escape(term) + r"(?!\w|\.[^\s)\]}\"'\u201d\u2019])", re.I)


DROPPED_PAST = re.compile(r"\b(was|were|replaces?|replaced|old|in place of|before that|formerly|retired|"
                          r"superseded|renamed|dropped|drops|not)\b[^.;\u00b7]{0,40}$", re.I)
DROPPED_AFTER = re.compile(r"^[^.;\u00b7]{0,25}\b(dropped|gone|withdrawn|removed|retired|superseded|"
                           r"not bought|left)\b", re.I)


def dropped_part_cites(tables, closed, ready):
    """A live row that names a dropped part is stale (Y158, D-802). `tables` is {name: (header,
    rows)} for one area, `closed` its done / dropped work ids, `ready` its READY work ids.
    Returns (refused, listed), each [(table, line, key, part)].

    History is not live: decisions, the log, retired terms, the inbox, his ideas, the carts as
    last reviewed; a closed work row and its briefs and steps; a dropped part's own row; a pick
    withdrawn, unused or vetoed; every work row's item and note (the task and its log); and a
    mention that says it is history ("was P047", "P053, dropped"). A brief or step of an open
    row that is not READY yet is listed, not refused: it is rewritten when it is taken (the
    build track's at Y183). Everything else that cites a dropped part is refused."""
    _, prow = tables.get("parts", ([], []))
    ph = tables.get("parts", ([], []))[0]
    if not ph or "status" not in ph:
        return [], []
    ki, si = 0, ph.index("status")
    dropped = {r[ki].strip() for r in prow if len(r) > si and r[si].strip() == "dropped"}
    if not dropped:
        return [], []
    idre = re.compile(r"(?<![\w:-])(" + "|".join(sorted(map(re.escape, dropped), key=len, reverse=True)) + r")(?![\w])")
    refused, listed = [], []
    for t, (hdr, body) in sorted(tables.items()):
        if t.startswith("_") or t in ("decisions", "log", "retired", "inbox", "ideas", "carts", "work"):
            continue
        col = {h: j for j, h in enumerate(hdr)}
        for i, row in enumerate(body, start=2):
            cell = lambda name: (row[col[name]] if name in col and col[name] < len(row) else "").strip()
            key = row[0].strip() if row else ""
            wid = cell("work") if t == "steps" else (key if t == "briefs" else "")
            if wid and wid in closed:
                continue
            if t == "parts" and key in dropped:
                continue
            if t == "picks" and cell("verdict") in ("withdrawn", "unused", "vetoed"):
                continue
            for v in row:
                for m in idre.finditer(v or ""):
                    if DROPPED_PAST.search(v[max(0, m.start() - 50):m.start()]) or DROPPED_AFTER.search(v[m.end():m.end() + 30]):
                        continue
                    hit = (t, i, key, m.group(1))
                    (listed if wid and wid not in ready else refused).append(hit)
    return sorted(set(refused)), sorted(set(listed))


def area_dropped_cites(area: Path, idx=None):
    """dropped_part_cites on one area's own files (R6: reads every table but the history ones)."""
    if not (area / "data" / "parts.csv").exists():
        return [], []
    idx = idx or tree_index()
    tables = {}
    for f in sorted((area / "data").glob("*.csv")):
        if f.stem in FOLDER_TABLES:
            continue
        tables[f.stem] = read_csv_rows(f)
    _, wrows = project_work(area)
    pa = process_area()
    if pa is not None and "work" not in tables:
        # Its briefs and steps are the Process's rows of its own work rows (D-878).
        mine = {(r.get("id") or "").strip() for r in wrows}
        for t, kcol in (("briefs", "id"), ("steps", "work")):
            hdr, body = read_csv_rows(pa / "data" / f"{t}.csv")
            if kcol in hdr:
                ci = hdr.index(kcol)
                tables[t] = (hdr, [r for r in body if len(r) > ci and r[ci].strip() in mine])
    closed = {(r.get("id") or "").strip() for r in wrows if (r.get("state") or "").strip() in ("done", "dropped")}
    ready = {wid for wid, _, _ in ready_report(area.name, idx)[0]}
    return dropped_part_cites(tables, closed, ready)


def unresolved_cites():
    """ADVISORY ONLY. Ids written inside prose cells are documentation, not structure:
    a cite that no longer resolves is worth knowing about and must never refuse a commit.
    Structural references are the `ref` column in _schema.csv, which `check` does enforce
    exactly. This scan is deliberately narrow - D- with three digits only - because this
    car's own diagrams use two-digit codes like D-01 and B-12 for components, and a block
    id like `00.18` cannot be told from a number in prose, so it is not scanned at all."""
    known = archived_decision_ids()
    for a in areas():
        _, rows = read_table(a, "decisions")
        known |= {(r.get("id") or "").strip() for r in rows}
    out = []
    # retired.csv exists "so it can never come back" - so say where it has.
    terms = set()
    for a in areas():
        _, rr = read_table(a, "retired")
        terms |= {(r.get("term") or "").strip() for r in rr}
    terms = {t for t in terms if len(t) >= 5 and not t.startswith("BLK-")}
    # History may name a retired term; live rows may not (Y157). History is: a closed work row
    # (done or dropped) and its briefs and steps, a dropped part, his own words in an idea or
    # the inbox, and a mention that says it is history ("was the bin box", "replaces ...").
    past = re.compile(r"\b(was|were|replaces?|replaced|old|in place of|before that|formerly|"
                      r"retired|superseded|renamed)\b[^.;\u00b7]{0,60}$", re.I)
    for a in areas():
        _, wrows = read_table(a, "work")
        closed = {(r.get("id") or "").strip() for r in wrows
                  if (r.get("state") or "").strip() in ("done", "dropped")}
        for f in sorted((a / "data").glob("*.csv")):
            if f.stem.startswith("_") or f.stem in ("decisions", "retired", "log", "inbox"):
                continue
            hdr, body = read_csv_rows(f)
            col = {h: j for j, h in enumerate(hdr)}
            # Whole terms only: the retired block id 03.05 must not match 203.058 in a note.
            pats = [(t, retired_pattern(t)) for t in terms]
            for i, row in enumerate(body, start=2):
                cell_of = lambda name: (row[col[name]] if name in col and col[name] < len(row) else "").strip()
                wid = cell_of("work") if f.stem == "steps" else (cell_of("id") if f.stem in ("work", "briefs") else "")
                if wid in closed or (f.stem == "parts" and cell_of("status") == "dropped") \
                        or (f.stem == "picks" and cell_of("verdict") in ("withdrawn", "unused", "vetoed")):
                    continue
                for j, cell in enumerate(row):
                    if f.stem == "ideas" and j == col.get("idea"):
                        continue
                    for t, pat in pats:
                        if any(not past.search(cell[max(0, m.start() - 70):m.start()])
                               for m in pat.finditer(cell or "")):
                            out.append(f"{rel(a)}:{f.stem} line {i} uses the retired term {t!r}")
    for a in areas():
        for f in sorted((a / "data").glob("*.csv")):
            _, body = read_csv_rows(f)
            for i, row in enumerate(body, start=2):
                for cell in row:
                    for ident in CITE_RE.findall(cell or ""):
                        if ident not in known:
                            out.append(f"{rel(a)}:{f.stem} line {i} cites {ident}, which resolves to nothing")
    for a in areas():
        for t, i, key, pid in area_dropped_cites(a)[1]:
            out.append(f"{rel(a)}:{t} line {i} cites the dropped part {pid} (its row is rewritten when taken)")
    return sorted(set(out))


# ------------------------------------------------------------------------- views
#
# What the app shows, computed from the record each time and never stored: the working order
# of each project's work, what holds each row, and the links between decisions. Reads every
# area's work, blocks, inbox, picks, parts, decisions and log; writes nothing.

def work_view(a: Path, idx) -> list[dict]:
    """Every work row of one area - the Process (D-878) - with its status, what holds it, and its
    place in the one working order. Reads work and waves, plus the tree index for gates.

    The order is the waves' order, then `seq` (the working order Claude planned, D-659); a row
    without a seq follows in its wave by how deep its gate chain runs. `part` is its wave's place
    (1 the first, the tools lane last), so the app heads each wave; `project` is the area whose
    data the row serves, which a project's TODO filters on."""
    hdr, rows = read_table(a, "work")
    rows = [r for r in rows if (r.get("id") or "").strip()]
    by_id = {r["id"].strip(): r for r in rows}
    wave_ids = [(r.get("id") or "").strip() for r in read_table(a, "waves")[1]] if "waves" in schema(a)[0] else []
    wrank = {w: i + 1 for i, w in enumerate(wave_ids)}
    titles = {(r.get("id") or "").strip(): (r.get("title") or "").strip()
              for ar in areas() for r in read_table(ar, "blocks")[1]}
    answered = {(r.get("target") or "").strip() for ar in areas() for r in read_table(ar, "inbox")[1]}

    def status(r):
        st = (r.get("state") or "").strip()
        if st in ("done", "dropped"):
            return st
        met, _, _ = gate_state(r.get("gate", ""), a.name, idx)
        return "ready" if st == "open" and met else "waiting"

    stat = {w: status(r) for w, r in by_id.items()}
    memo = {}

    def depth(wid, seen=()):
        # A phase gate sits after the whole design; a gate on another area or a block is one step.
        if wid in memo:
            return memo[wid]
        if stat[wid] in ("ready", "done", "dropped"):
            memo[wid] = 0
            return 0
        d = 1
        for ref in parse_gate(by_id[wid].get("gate", "")):
            if ref.startswith("phase:"):
                d = max(d, 50)
            elif ref in by_id and ref not in seen:
                d = max(d, 1 + depth(ref, seen + (wid,)))
        memo[wid] = d
        return d

    def blockers(w):
        r, out = by_id[w], []
        for ref in parse_gate(r.get("gate", "")):
            ok, why = gate_ref_state(ref, a.name, idx)
            if ok:
                continue
            m = PHASE_REF_RE.match(ref)
            if why.startswith("?"):
                out.append({"ref": ref, "kind": "bad", "label": why[2:]})
            elif m:
                out.append({"ref": ref, "kind": "phase", "label": why,
                            "freeze": m.group("phase").upper() == "SOURCING"})
            elif ref in by_id:
                out.append({"ref": ref, "kind": "work", "label": (by_id[ref].get("item") or "").strip(),
                            "owner": (by_id[ref].get("owner") or "").strip(), "state": stat[ref],
                            "project": (by_id[ref].get("project") or "").strip()})
            elif ref in idx["blocks"]:
                out.append({"ref": ref, "kind": "block", "label": titles.get(ref, ""),
                            "answered": ref in answered})
            elif ":" in ref:
                other, wid = ref.split(":", 1)
                orow = idx["row"].get((other, wid), {})
                out.append({"ref": ref, "kind": "area-work", "area": other,
                            "label": (orow.get("item") or "").strip(),
                            "state": idx["work"].get((other, wid), "")})
            else:
                out.append({"ref": ref, "kind": "decision", "label": why})
        if not out and (r.get("state") or "").strip() == "blocked":
            out.append({"ref": "", "kind": "marked", "label": "marked blocked - see its note"})
        return out

    def wave_of(w):
        return (by_id[w].get("wave") or "").strip()

    def key(w):
        s = _int(by_id[w].get("seq"))
        return (wrank.get(wave_of(w), len(wrank) + 1), s is None, s or 0, depth(w), natural(w))

    order = sorted(by_id, key=key)
    out = []
    for n, w in enumerate(order):
        r = by_id[w]
        out.append({
            "area": a.name, "project": (r.get("project") or "").strip() or a.name, "id": w,
            "order": n, "seq": n, "wave": wave_of(w), "part": wrank.get(wave_of(w), 0),
            "stage": (r.get("stage") or "").strip(), "stage_title": (r.get("stage_title") or "").strip(),
            "item": (r.get("item") or "").strip(), "owner": (r.get("owner") or "").strip(),
            "state": (r.get("state") or "").strip(), "status": stat[w],
            "gate": parse_gate(r.get("gate", "")), "blockers": blockers(w) if stat[w] == "waiting" else [],
            "note": (r.get("note") or "").strip(), "track": (r.get("track") or "").strip(),
            "zone": (r.get("zone") or "").strip(), "depth": depth(w),
            "reply": (r.get("reply") or "").strip() or "check",
            "choices": split_choices(r.get("choices", "")), "unit": (r.get("unit") or "").strip(),
            "later": (r.get("later") or "").strip(), "planned": _int(r.get("seq")) is not None,
        })
    # A stage's title belongs to the stage of its project, and only one row of it carries it.
    stage_titles = {}
    for x in out:
        if x["stage_title"]:
            stage_titles.setdefault((x["project"], x["stage"]), x["stage_title"])
    for x in out:
        x["stage_title"] = stage_titles.get((x["project"], x["stage"]), "")
    return out


def export_data() -> dict:
    """Everything the Rx7 app shows, as one JSON-ready dict (R9: the app never reads words).
    Reads every table of every area, the archive's decision ids and the photos (PHOTOS_DIR);
    `manual` is manual_view() (D-417)."""
    problems = run_check()
    idx = tree_index()
    out = {"version": 1, "generated": now_iso(),
           "record": {"valid": not problems, "problems": problems[:100]},
           "areas": [], "blocks": [], "picks": [], "work": [], "decisions": [], "inbox": [],
           "log": [], "tables": [], "photos": []}
    structured = {"blocks", "inbox", "work", "decisions", "log", "retired", "picks"}
    cites_in = {}
    for a in areas():
        tables, cols = schema(a)
        kv = project_kv(a)
        kind = {"00-CAR": "car", "02-APP": "app", PROCESS: "process"}.get(a.name, "project")
        meta = []
        for t in sorted(tables):
            spec = cols.get(t) or []
            hdr, rows = read_table(a, t)
            meta.append({"name": t, "purpose": (tables[t].get("purpose") or "").strip(),
                         "key": key_column(spec), "rows": len(rows),
                         "columns": [{k: (c.get(k) or "").strip() for k in
                                      ("column", "type", "required", "ref", "note")} for c in spec]})
            if t not in structured:
                out["tables"].append({"area": a.name, "table": t, "columns": hdr,
                                      "rows": [[r.get(c, "") for c in hdr] for r in rows]})
            for r in rows:
                for col, v in r.items():
                    for d in set(CITE_RE.findall(v or "")):
                        cites_in.setdefault(d, []).append({"area": a.name, "table": t,
                                                           "key": (r.get(key_column(spec) or "") or "").strip()})
        out["areas"].append({"path": rel(a), "name": a.name, "prefix": block_prefix(a) or "",
                             "kind": kind, "project": kv, "tables": meta})
        for r in read_table(a, "inbox")[1]:
            out["inbox"].append(dict(r, area=a.name))
        for r in read_table(a, "log")[1][-40:]:
            out["log"].append(dict(r, area=a.name))
        if (a / "data" / "work.csv").exists():
            out["work"] += work_view(a, idx)
        for r in read_table(a, "decisions")[1]:
            i = (r.get("id") or "").strip()
            out["decisions"].append({
                "area": a.name, "id": i, "system": (r.get("system") or "").strip(),
                "title": (r.get("title") or "").strip(), "date": (r.get("date") or "").strip(),
                "status": (r.get("status") or "").strip(),
                "supersedes": CITE_RE.findall(r.get("supersedes") or ""),
                "superseded_by": (r.get("superseded_by") or "").strip(),
                "closes": [t for t in re.split(r"[\s,;·]+", r.get("closes") or "") if t],
                "also": (r.get("also") or "").strip(), "body": (r.get("body") or "").strip()})
        if (a / "data" / "picks.csv").exists():
            _, parts = read_table(a, "parts")
            part = {(p.get("id") or "").strip(): p for p in parts}
            for r in read_table(a, "picks")[1]:
                pr = part.get((r.get("part") or "").strip(), {})
                out["picks"].append(dict({k: (v or "").strip() for k, v in r.items()}, area=a.name,
                                         part_item=(pr.get("item") or "").strip(),
                                         part_spec=(pr.get("spec") or "").strip()))
    answered = {(e["area"], e["target"]) for e in out["inbox"]}
    for r in open_blocks():
        a = r["_area"]
        opts = parse_options(r.get("options", "")) or []
        bid = r["id"].strip()
        text = " ".join(r.get(c, "") or "" for c in ("ask", "why", "options", "recommend", "stops"))
        out["blocks"].append({
            "area": a.name, "id": bid, "title": (r.get("title") or "").strip(),
            "opened": (r.get("opened") or "").strip(), "age": days_since(r.get("opened", "")),
            "ask": (r.get("ask") or "").strip(), "why": (r.get("why") or "").strip(),
            "options": [{"letter": x, "text": t} for x, t in opts],
            "recommend": (r.get("recommend") or "").strip(),
            "recommended": recommended_letter(r.get("recommend", ""), [x for x, _ in opts]),
            "stops": (r.get("stops") or "").strip(),
            "touches": sorted(set(CITE_RE.findall(text)), key=natural),
            "unblocks": [{"area": ar, "id": w, "item": (row.get("item") or "").strip(),
                          "owner": (row.get("owner") or "").strip()}
                         for (ar, w), row in sorted(idx["row"].items())
                         if bid in parse_gate(row.get("gate", ""))],
            "answered": (a.name, bid) in answered})
    by_dec = {}
    for d in out["decisions"]:
        by_dec.setdefault(d["id"], []).append(d)
    for d in out["decisions"]:
        refs = cites_in.get(d["id"], [])
        d["cited_by"] = sorted({x["key"] for x in refs if x["table"] == "decisions" and x["key"] != d["id"]},
                               key=natural)
        d["cited_in"] = [x for x in refs if x["table"] != "decisions"][:60]
    # The generated harness drawings (D-385), one pin ladder and one route map per leg, so the
    # Manual's Diagrams page can show the new harness beside the factory circuits (plan P41).
    out["diagrams"] = []
    dg = ROOT / "02-PROJECTS" / "02-electrical" / "00-design" / "harness" / "diagrams"
    if dg.is_dir():
        for leg in sorted(p for p in dg.iterdir() if p.is_dir() and (p / "A-pin-ladder.svg").is_file()):
            for sheet, fname in (("pin ladder", "A-pin-ladder.svg"), ("route map", "B-route-map.svg")):
                if (leg / fname).is_file():
                    out["diagrams"].append({"leg": leg.name, "sheet": sheet, "path": rel(leg / fname)})
    photos = ROOT / PHOTOS_DIR
    if photos.is_dir():
        out["photos"] = sorted(rel(p) for p in photos.rglob("*")
                               if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"))
    out["manual"] = manual_view()
    return out


# ------------------------------------------------------------------------ manual
#
# The Manual (D-417): one spine of verified facts about the car as it is now, and every screen
# a query over it. This is that query. The app shows only what comes out of here and computes
# nothing of its own; the phone runs this same function.
#
# A row reaches the Manual only when it is a backed fact about this car now (his 4.5):
#   - no shown cell still says `confirm` (R11's marker for a value nobody has checked),
#   - a spec is not `unverified`, and it is this car's figure (`applies` blank).
# `other-car` rows and the two above are HELD: they are listed with the reason, because they
# are what the verify work is made of. `replaced` and `not-fitted` rows are not facts about
# the car at all (his 5.6, 5.13) and are neither shown nor listed.

CONFIRM_RE = re.compile(r"\bconfirm\b", re.I)
MANUAL_SHOWN = {
    "vehicle": ("field", "value", "note"),
    "systems": ("name", "state", "since", "note"),
    "zones": ("name", "note"),
    "parts": ("name", "maker", "part_no", "factory_code", "link", "support", "note"),
    "specs": ("item", "value", "unit", "source", "page", "note"),
    "service": ("date", "mileage", "work", "notes"),
    "intervals": ("item", "every_miles", "every_months", "spec", "note"),
    "issues": ("issue", "status"),
    "drives": ("date", "odometer", "from", "to", "note"),
    "procedures": ("system", "title", "when", "tools"),
    "diagnosis": ("symptom", "cause", "check", "remedy", "note"),
}
HELD_WHY = {"confirm": "marked confirm - not yet measured or checked on the car",
            "unverified": "its only source is not a factory document",
            "other-car": "another year's, trim's or gearbox's figure, and this car's differs or is in doubt"}
DUE_SOON_MILES, DUE_SOON_DAYS = 1000, 30


def manual_hold(table: str, row: dict):
    """'shown', 'gone' (not a fact about the car now) or a HELD_WHY key.

    A part Camden has confirmed on the car (`parts.checked`, a date written by `apply` from
    his 'yes, as described') is shown whatever its note still says: the doubt the note
    recorded was his to settle, and he settled it (plan P07, 2026-09-26)."""
    applies = (row.get("applies") or "").strip()
    if applies in ("replaced", "not-fitted"):
        return "gone"
    if applies == "other-car":
        return "other-car"
    if table == "specs" and (row.get("confidence") or "").strip() == "unverified":
        return "unverified"
    if (row.get("checked") or "").strip():
        return "shown"
    if any(CONFIRM_RE.search(row.get(c) or "") for c in MANUAL_SHOWN.get(table, ())):
        return "confirm"
    return "shown"


def _as_date(v: str):
    """A record date (YYYY-MM or YYYY-MM-DD) as a date; a month is its first day."""
    v = (v or "").strip()
    if not DATE_RE.match(v):
        return None
    y, m, *d = (int(x) for x in v.split("-"))
    return datetime.date(y, m, d[0] if d else 1)


def _int(v):
    try:
        return int(str(v).strip())
    except (TypeError, ValueError):
        return None


def odometer_now(drives, service, vehicle):
    """The newest odometer reading: a drive, a Set odo or a service visit, whichever is latest
    (on the same day, the higher reading). Only when none has one, vehicle.mileage."""
    seen = []
    for r in drives:
        if _int(r.get("odometer")) is not None and _as_date(r.get("date")):
            seen.append((_as_date(r["date"]), _int(r["odometer"]), (r.get("kind") or "drive").strip(), r["id"]))
    for r in service:
        if _int(r.get("mileage")) is not None and _as_date(r.get("date")):
            seen.append((_as_date(r["date"]), _int(r["mileage"]), "service", r["id"]))
    if seen:
        d, miles, source, ref = max(seen)
        return {"miles": miles, "date": d.isoformat(), "source": source, "ref": ref}
    v = next((r for r in vehicle if r.get("key") == "mileage"), {})
    miles = _int(v.get("value"))
    return {"miles": miles, "date": "", "source": "vehicle" if miles is not None else "", "ref": "mileage"}


def interval_due(iv: dict, service, odo: dict, today_d):
    """When an interval is next due, from the newest service visit whose `items` names it.
    status: overdue · soon · ok · never (no visit has done it) · each (no interval, e.g. every fill)."""
    every_mi = _int(iv.get("every_miles"))
    try:
        every_mo = float(iv.get("every_months") or "")
    except ValueError:
        every_mo = None
    last = None
    for r in service:
        if iv["id"] in (r.get("items") or "").split() and _as_date(r.get("date")):
            if last is None or _as_date(r["date"]) > _as_date(last["date"]):
                last = r
    out = {"last": None, "next_miles": None, "next_date": "", "status": "each"}
    if not every_mi and not every_mo:
        return out
    if not last:
        out["status"] = "never"
        return out
    out["last"] = {"service": last["id"], "date": last["date"], "miles": _int(last.get("mileage"))}
    if every_mi and out["last"]["miles"] is not None:
        out["next_miles"] = out["last"]["miles"] + every_mi
    if every_mo:
        out["next_date"] = (_as_date(last["date"]) + datetime.timedelta(days=round(every_mo * 30.44))).isoformat()
    miles_left = out["next_miles"] - odo["miles"] if out["next_miles"] is not None and odo.get("miles") is not None else None
    days_left = (datetime.date.fromisoformat(out["next_date"]) - today_d).days if out["next_date"] else None
    if (miles_left is not None and miles_left <= 0) or (days_left is not None and days_left <= 0):
        out["status"] = "overdue"
    elif (miles_left is not None and miles_left <= DUE_SOON_MILES) or (days_left is not None and days_left <= DUE_SOON_DAYS):
        out["status"] = "soon"
    else:
        out["status"] = "ok"
    out["miles_left"], out["days_left"] = miles_left, days_left
    return out



def manual_terminals(terms, pid):
    """A part's terminals for the Manual (D-512): every row 00-CAR terminals gives it, in label
    order, each with its `checked` day (empty = the 1982 diagram's claim, not checked on the car).
    The part page lists the unchecked ones under that heading. Reads 00-CAR terminals."""
    keys = ("terminal", "function", "inside", "wire", "to", "checked")
    rows = [{k: (x.get(k) or "").strip() for k in keys} for x in terms if (x.get("part") or "").strip() == pid]
    return sorted(rows, key=lambda r: (len(r["terminal"]), r["terminal"]))

def procedure_body(steps: list) -> str:
    """A procedure's body as the app renders it, built from its procedure_steps rows (in order)
    when it has no Markdown file: the numbered action, then how, expect, caution and the page."""
    out = []
    for i, s in enumerate(steps, 1):
        out.append(f"{i}. **{s.get('do', '')}**" + (f" ({s['page']})" if s.get("page") else ""))
        for label, col in (("", "how"), ("Expect: ", "expect"), ("**Caution:** ", "caution")):
            if s.get(col):
                out.append(f"   {label}{s[col]}")
    return "\n".join(out)

CIRCUIT_COLS = {"device": [("ref", "Ref"), ("what", "Device"), ("where", "Where"), ("wire", "Wires"), ("note", "Note")],
                "wire": [("wire", "Wire"), ("what", "Carries"), ("from", "From"), ("to", "To"), ("fuse", "Fuse"), ("note", "Note")],
                "fact": [("ref", "Ref"), ("what", "What"), ("wire", "Wire"), ("from", "From"), ("to", "To"),
                         ("fuse", "Fuse"), ("where", "Where"), ("note", "Note")]}


def circuit_body(rows: list) -> str:
    """A factory circuit's write-up as the app renders it, built from its circuit_paths rows (in
    order, D-522): each section a heading, a run of devices, wires or facts a table with only the
    columns that hold something, a text row a paragraph."""
    out, section, i = [], None, 0
    while i < len(rows):
        r = rows[i]
        if r.get("section", "") != section:
            section = r.get("section", "")
            if section:
                out += ["", f"## {section}", ""]
        if r["kind"] == "text":
            out += [r.get("note", ""), ""]
            i += 1
            continue
        j = i
        while j < len(rows) and rows[j]["kind"] == r["kind"] and rows[j].get("section", "") == section:
            j += 1
        cols = [(c, h) for c, h in CIRCUIT_COLS[r["kind"]] if any(x.get(c) for x in rows[i:j])]
        out.append("| " + " | ".join(h for _, h in cols) + " |")
        out.append("|" + "---|" * len(cols))
        for x in rows[i:j]:
            out.append("| " + " | ".join(x.get(c, "") or "—" for c, _ in cols) + " |")
        out.append("")
        i = j
    return "\n".join(out).strip() + "\n"


def manual_references(car: Path, sources: dict) -> list:
    """The Manual's References page (00-library L4): every 00-CAR docs row that is not a duplicate,
    its pages counted by status, and each page that rows cite (pages.rows) with those rows."""
    if not (car / "data" / "docs.csv").exists():
        return []
    pages = {}
    if (car / "data" / "pages.csv").exists():
        for p in read_table(car, "pages")[1]:
            pages.setdefault((p.get("doc") or "").strip(), []).append(p)
    out = []
    for d in read_table(car, "docs")[1]:
        if (d.get("duplicate_of") or "").strip():
            continue
        ps = sorted(pages.get(d["id"], []), key=lambda p: _int(p.get("n")) or 0)
        cov = {}
        for p in ps:
            st = (p.get("status") or "").strip()
            cov[st] = cov.get(st, 0) + 1
        lst = [{"n": _int(p.get("n")) or 0, "printed": (p.get("printed") or "").strip(), "topic": (p.get("topic") or "").strip(),
                "rows": (p.get("rows") or "").split()} for p in ps if (p.get("rows") or "").strip()]
        src = (d.get("source") or "").strip()
        out.append({"id": d["id"], "source": src, "title": (d.get("title") or "").strip() or sources.get(src, {}).get("title", ""),
                    "scope": (d.get("scope") or "").strip(), "owner": (d.get("owner") or "").strip(),
                    "file": (d.get("file") or "").strip(), "offline": (d.get("offline") or "").strip(),
                    "url": sources.get(src, {}).get("url", ""), "pages": len(ps),
                    "coverage": dict(sorted(cov.items(), key=lambda kv: -kv[1])), "rows": sum(len(x["rows"]) for x in lst), "list": lst})
    out.sort(key=lambda r: (-r["rows"], r["id"]))
    return out


def manual_view(today_iso: str = "") -> dict:
    """The Manual, computed. Reads 00-CAR vehicle, systems, zones, parts, specs, service, terminals,
    intervals, issues, diagnosis, drives, procedures and procedure_steps (and data/procedures/<id>.md), parts_history, catalogue
    (a part's Mazda number), sources and circuits (and the files they name, under CIRCUITS_DIR).
    Writes nothing (D-417)."""
    car = ROOT / "00-CAR"
    if not (car / "data" / "parts.csv").exists():
        return {}
    today_d = datetime.date.fromisoformat(today_iso) if today_iso else datetime.date.today()
    t = {n: read_table(car, n)[1] for n in ("vehicle", "systems", "zones", "parts", "specs", "service",
                                            "intervals", "issues", "drives", "procedures", "parts_history", "diagnosis")}
    clean = lambda r: {k: (v or "").strip() for k, v in r.items()}
    held, shown = [], {}
    for name in MANUAL_SHOWN:
        shown[name] = []
        for r in map(clean, t[name]):
            why = manual_hold(name, r)
            if why == "shown":
                shown[name].append(r)
            elif why != "gone":
                label = r.get("item") or r.get("name") or r.get("field") or r.get("issue") or r.get("title") or ""
                held.append({"table": name, "key": next(iter(r.values()), ""), "label": label,
                             "reason": why, "why": HELD_WHY[why]})
    part_ids = {p["id"] for p in shown["parts"]}
    history = {r["id"]: clean(r) for r in t["parts_history"]}

    # each part's fitting is read from the service visit that fitted it (never typed)
    fitted = {}
    for s in sorted(shown["service"], key=lambda r: _as_date(r["date"]) or datetime.date.min):
        for pid in (s.get("fitted") or "").split():
            fitted[pid] = {"service": s["id"], "date": s["date"], "miles": _int(s.get("mileage"))}
    for p in shown["parts"]:
        p["fitted"] = fitted.get(p["id"])
        p["specs"] = [s["id"] for s in shown["specs"] if s.get("part") == p["id"]]
        p["service"] = [s["id"] for s in shown["service"] if p["id"] in (s.get("fitted") or "").split()]
        p["bought"] = [{"id": b, "part": history.get(b, {}).get("part", ""), "source": history.get(b, {}).get("source", "")}
                       for b in (p.get("bought") or "").split() if b in history]
    # layers (D-429): a part's parent is the part it sits in; its children are computed here
    for p in shown["parts"]:
        if p.get("parent") not in part_ids:
            p["parent"] = ""
    for p in shown["parts"]:
        p["children"] = [c["id"] for c in shown["parts"] if c.get("parent") == p["id"]]
    # its terminals from the 1982 wiring diagram are shown, labelled as the diagram's claim until
    # `checked` carries the day each was metered on the car (D-512; R11)
    terms = read_table(car, "terminals")[1] if (car / "data" / "terminals.csv").exists() else []
    for p in shown["parts"]:
        p["terminals"] = manual_terminals(terms, p["id"])
    # Derived, never typed (R2, plan P50): a spec's system is its part's; a part's Mazda number
    # is the catalogue row it names when the cell is blank.
    by_part = {p["id"]: p for p in shown["parts"]}
    for s in shown["specs"]:
        if s.get("part") not in part_ids:
            s["part"] = ""
        elif by_part[s["part"]].get("system"):
            s["system"] = by_part[s["part"]]["system"]
    cat_no = {}
    if (car / "data" / "catalogue.csv").exists():
        cat_no = {(r.get("id") or "").strip(): (r.get("part_no") or "").strip()
                  for r in read_table(car, "catalogue")[1]}
    for p in shown["parts"]:
        if not p.get("oem_no"):
            for tok in (p.get("catalogue") or "").split():
                if cat_no.get(tok):
                    p["oem_no"] = cat_no[tok]
                    break
    for s in shown["service"]:
        s["fitted"] = [x for x in (s.get("fitted") or "").split() if x in part_ids]

    systems = sorted(shown["systems"], key=lambda r: (_int(r.get("order")) or 999, r["name"]))
    for s in systems:
        s["children"] = [c["id"] for c in systems if c.get("parent") == s["id"]]
        s["parts"] = [p["id"] for p in shown["parts"] if p["system"] == s["id"]]
        s["specs"] = len([x for x in shown["specs"] if x.get("system") == s["id"]])
    zones = sorted(shown["zones"], key=lambda r: (_int(r.get("order")) or 999, r["name"]))
    for z in zones:
        z["parts"] = [p["id"] for p in shown["parts"] if p.get("zone") == z["id"]]

    drives = sorted(shown["drives"], key=lambda r: (_as_date(r["date"]) or datetime.date.min, _int(r["odometer"]) or 0))
    prev = None
    for d in drives:
        d["miles"] = (_int(d["odometer"]) - prev) if prev is not None and _int(d["odometer"]) is not None else None
        prev = _int(d["odometer"]) if _int(d["odometer"]) is not None else prev
    odo = odometer_now(drives, shown["service"], t["vehicle"])

    intervals = []
    for iv in shown["intervals"]:
        intervals.append(dict(iv, due=interval_due(iv, shown["service"], odo, today_d)))
    rank = {"overdue": 0, "soon": 1, "never": 2, "ok": 3, "each": 4}
    intervals.sort(key=lambda iv: (rank[iv["due"]["status"]], iv["due"].get("next_date") or "9999"))

    psteps = {}
    if (car / "data" / "procedure_steps.csv").exists():
        for s in map(clean, read_table(car, "procedure_steps")[1]):
            psteps.setdefault(s["procedure"], []).append(s)
    for pr in shown["procedures"]:
        f = car / "data" / "procedures" / f"{pr['id']}.md"
        pr["steps"] = sorted(psteps.get(pr["id"], []), key=lambda s: _int(s["n"]) or 0)
        pr["body"] = f.read_text(encoding="utf-8") if f.exists() else procedure_body(pr["steps"])

    sources = {r["id"]: {"title": (r.get("title") or "").strip(), "url": (r.get("url") or "").strip(),
                         "local_path": (r.get("local_path") or "").strip()}
               for r in read_table(car, "sources")[1]} if (car / "data" / "sources.csv").exists() else {}
    # each circuit with the systems it is filed under and its text, since the app reads the tree
    # only through this export: built from its circuit_paths rows (D-522), else a Markdown file
    # still in CIRCUITS_DIR; the scan itself is found through its source's local_path
    cpaths = {}
    if (car / "data" / "circuit_paths.csv").exists():
        for s in map(clean, read_table(car, "circuit_paths")[1]):
            cpaths.setdefault(s["circuit"], []).append(s)
    circuits = []
    if (car / "data" / "circuits.csv").exists():
        for r in map(clean, read_table(car, "circuits")[1]):
            # another year's diagram read against this car's is held back like any other-car row
            why = manual_hold("circuits", r)
            if why != "shown":
                if why != "gone":
                    held.append({"table": "circuits", "key": r["file"], "label": r["title"],
                                 "reason": why, "why": HELD_WHY[why]})
                continue
            f = ROOT / CIRCUITS_DIR / r["file"]
            if not f.exists():
                lp = sources.get(r.get("source", "").split()[0] if r.get("source") else "", {}).get("local_path", "")
                f = ROOT / lp if lp.endswith(r["file"]) else f
            rows_ = sorted(cpaths.get(r["file"], []), key=lambda s: _int(s["n"]) or 0)
            if not rows_ and not f.exists():
                continue
            body = circuit_body(rows_) if rows_ else (f.read_text(encoding="utf-8") if f.suffix.lower() == ".md" else "")
            circuits.append({"file": r["file"], "path": rel(f) if f.exists() else "", "title": r["title"],
                             "systems": r["systems"].split(), "source": r.get("source", ""), "note": r.get("note", ""),
                             "body": body})

    for d in shown["diagnosis"]:
        if d.get("part") not in part_ids:
            d["part"] = ""
    return {"today": today_d.isoformat(), "odometer": odo, "diagnosis": shown["diagnosis"],
            "references": manual_references(car, sources),
            "vehicle": [r for r in shown["vehicle"] if r.get("key") != "mileage"],
            "systems": systems, "zones": zones, "parts": shown["parts"], "specs": shown["specs"],
            "service": sorted(shown["service"], key=lambda r: _as_date(r["date"]) or datetime.date.min, reverse=True),
            "intervals": intervals, "issues": shown["issues"], "drives": list(reversed(drives)),
            "procedures": shown["procedures"], "sources": sources, "circuits": circuits, "held": held}


# --------------------------------------------------------------------- commands

def cmd_check(args):
    sel = [resolve_area(args.area)] if args.area else None
    problems = run_check(sel)
    if problems:
        for x in problems:
            print(x)
        print(f"\n{len(problems)} problem(s) - the record contradicts itself. Fix the rows named above.")
        return RC_INVALID
    # An electrical finding on a row that an open block holds is his question, not a
    # contradiction: printed, and exit code 2 (CLAUDE.md §1), which refuses nothing.
    waits = []
    for a in sel or areas():
        waits += check_electrical(a)[1]
    if waits:
        for x in waits:
            print(x)
        print(f"\nrecord valid - {len(waits)} finding(s) wait on a block")
        return RC_WAITING
    print("record valid")
    return RC_OK


def cmd_status(args):
    """One screen. The default is what an agent acts on (plan P22): the record's verdict with
    its first problems, each area in one line, EVERY agent row that is READY, his rows and the
    blocked rows as counts, blocks as one line each, the inbox. `--all` restores the long view
    with his rows and what blocks each row; `-p AREA` shows one area's queue, blocks and inbox."""
    problems = run_check()
    sel = [resolve_area(args.area)] if getattr(args, "area", None) else areas()
    names = {a.name for a in sel}
    blocks = [b for b in open_blocks() if b["_area"].name in names]
    everything = [(a, r) for a in sel for r in read_table(a, "inbox")[1]]
    inbox = [(a, r) for a, r in everything if r in waiting([r])]
    notes = len(everything) - len(inbox)
    answered = {(a.name, (r.get("target") or "").strip()) for a, r in inbox}
    idx = tree_index()
    full = getattr(args, "all", False)
    print(f"RECORD   {'valid' if not problems else str(len(problems)) + ' problem(s)'}")
    for x in problems[:5]:
        print(f"  {x}")
    if len(problems) > 5:
        print(f"  … {len(problems) - 5} more (rx7.py check)")
    for a in sel:
        kv = project_kv(a)
        line = f"{rel(a):<34} {kv.get('phase','-'):<10}"
        _, w = project_work(a)
        if w:
            ag = sum(1 for r in w if r.get("state") == "open" and r.get("owner") == "agent")
            cm = sum(1 for r in w if r.get("state") == "open" and r.get("owner") == "camden")
            line += f" work: {ag} agent / {cm} camden"
        alone, standing = decisions_made_alone(a)
        if standing:
            line += f"   decisions {len(standing)} ({len(alone)} nobody was asked)"
        print(line)
        if a.name == PROCESS:
            # The waves in order, each with its open rows; the projects below list their READY rows.
            open_by = {}
            for r in w:
                if (r.get("state") or "").strip() in ("open", "blocked"):
                    open_by[(r.get("wave") or "").strip()] = open_by.get((r.get("wave") or "").strip(), 0) + 1
            wv = [(r.get("id") or "").strip() for r in read_table(a, "waves")[1]]
            print("   waves open: " + " · ".join(f"{x} {open_by.get(x, 0)}" for x in wv))
            ready = ready_report(a.name, idx)[0]
            if ready:
                wid, row, _ = ready[0]
                print(f"   first READY in the working order: {wid} ({row.get('owner')}, {row.get('wave')}) {(row.get('item') or '')[:70]}")
            # Its own rows (PR: the deep research, each wave's preparation, the freeze, D-879).
            for wid, row, _ in ready:
                if (row.get("project") or "").strip() == PROCESS and (row.get("owner") or "") == "agent":
                    print(f"     agent   {wid:<7} {(row.get('item') or '')[:90]}")
            continue
        dist = distance_to_done(a)
        if dist:
            print(done_line(dist))
        if (a / "data" / "cad_plan.csv").exists():
            counts, nxt = cad_queue(read_table(a, "cad_plan")[1])
            line = "   cad jobs: " + " · ".join(f"{s} {counts.get(s, 0)}" for s in ("ready", "partial", "blocked", "done"))
            if nxt:
                line += f"   next {nxt.get('id')} (seq {nxt.get('seq')}): {(nxt.get('job') or '')[:60]}"
            print(line + "   (playbook cad)")
        if full:
            print_queue(a.name, idx)
        else:
            print_queue_brief(a.name, idx)
    stuck = [b for b in blocks if (b["_area"].name, b["id"].strip()) not in answered]
    print(f"BLOCKS   {len(stuck)} unanswered")
    for b in stuck:
        d = days_since(b.get("opened", ""))
        what = (b.get("ask") or "")[:80] if full else (b.get("title") or b.get("ask") or "")[:60]
        print(f"  {b['id']} {b['_area'].name}: {what}" + (f"  ({d}d)" if d is not None else ""))
    print(f"INBOX    {len(inbox)} answer(s) waiting to be applied")
    for a, r in inbox:
        print(f"  {r.get('target')} {a.name}: {r.get('kind')} from the {r.get('device')} {r.get('at', '')[:16]}")
    if notes:
        print(f"NOTES    {notes} of his notes in the Manual's log - kept, never applied (D-426)")
    if problems:
        return RC_INVALID
    if inbox or stuck:
        return RC_WAITING
    return RC_OK


def cad_queue(rows):
    """The CAD session's queue (03-cad cad_plan, D-657) as status shows it: how many jobs stand in
    each state, and the next job a session takes - the lowest seq that is ready or partial. READY
    cannot show these (their owner rows live in other projects, their gates are the inputs in hand),
    so status does (R12; tidy.md 2026-10-18)."""
    counts = {}
    for r in rows:
        st = (r.get("state") or "").strip() or "?"
        counts[st] = counts.get(st, 0) + 1
    nxt = sorted((r for r in rows if (r.get("state") or "").strip() in ("ready", "partial")),
                 key=lambda r: _int(r.get("seq")) or 0)
    return counts, (nxt[0] if nxt else None)


def print_queue_brief(area: str, idx):
    """Every READY agent row in full (the planner's list), everything else as a count."""
    ready, blocked = ready_report(area, idx)
    if not ready and not blocked:
        return
    agent = [(w, r) for w, r, _ in ready if (r.get("owner") or "") == "agent"]
    camden = sum(1 for _, r, _ in ready if (r.get("owner") or "") != "agent")
    print(f"   ready: agent {len(agent)} · camden {camden}   blocked {len(blocked)}")
    for wid, row in agent:
        print(f"     agent   {wid:<7} {(row.get('item') or '')[:90]}")


def days_since(iso: str):
    """Whole days from an ISO date to today; None if the text is not a date."""
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", (iso or "").strip())
    if not m:
        return None
    return (datetime.date.today() - datetime.date(*(int(x) for x in m.groups()))).days


def decisions_made_alone(area: Path):
    """(alone, standing) — standing decisions that closed nothing at all.

    Not a stored flag: §3 already partitions every ruling into one he answered and one
    made alone, and `closes` says which — a block id (or, from v2, a Q-/V- question) means he
    ruled it; empty means nobody was asked. One home per fact (R2).

    It is a number to watch, not a refusal: some of these are the small calls §3 exists to
    authorise. It earns its place in `status` because nothing else in the tree counts how
    much of the design was settled without him."""
    _, rows = read_table(area, "decisions")
    standing = [r for r in rows if (r.get("status") or "").strip() == "standing"]
    alone = [(r.get("id") or "").strip() for r in standing if not (r.get("closes") or "").strip()]
    return alone, standing


def print_queue(area: str, idx, limit=6):
    """READY and BLOCKED — the only two lists that answer 'what can start now'."""
    ready, blocked = ready_report(area, idx)
    if not ready and not blocked:
        return
    if ready:
        by_owner = {}
        for wid, row, _ in ready:
            by_owner.setdefault(row.get("owner", "?"), []).append((wid, row))
        print("   ready: " + " · ".join(f"{o} {len(v)}" for o, v in sorted(by_owner.items()))
              + (f"   blocked {len(blocked)}" if blocked else ""))
        for owner, items in sorted(by_owner.items()):
            for wid, row in items[:limit]:
                print(f"     {owner:<7} {wid:<7} {(row.get('item') or '')[:70]}")
            if len(items) > limit:
                print(f"     {'':<7} {'':<7} … {len(items) - limit} more")
    else:
        print(f"   ready: nothing — all {len(blocked)} open row(s) are gated")
    for wid, row, why in blocked[:limit]:
        print(f"     blocked {wid:<7} {(row.get('item') or '')[:46]:<46} waits on {', '.join(why) or '?'}")
    if len(blocked) > limit:
        print(f"     blocked … {len(blocked) - limit} more")


def cmd_tables(args):
    a = resolve_area(args.area)
    tables, cols = schema(a)
    for t in sorted(tables):
        _, rows = read_table(a, t)
        spec = cols.get(t) or []
        print(f"{t:<20} {len(rows):>5} rows  key={key_column(spec) or '?':<12} {tables[t].get('purpose','')}")
    return RC_OK


def archived_decision_row(key: str):
    """A decision of an archived area, by id (D-660 and D-661 and every ruling archived with its
    project): the area folder under 99-ARCHIVE and the row, or None. `get - decisions D-661` reads
    it; nothing live may gate on it (the complete playbook)."""
    for f in sorted((ROOT / "99-ARCHIVE").rglob("decisions.csv")):
        hdr, body = read_csv_rows(f)
        if "id" not in hdr:
            continue
        for row in body:
            if row[hdr.index("id")].strip() == key:
                return f.parent.parent, dict(zip(hdr, row))
    return None


def cmd_get(args):
    """One row. AREA may be `-` for a decision or block id, which are unique tree-wide; COLS
    names the columns to print (a 7 KB decision body need not ride along, plan P22). A decision
    no live area holds is looked for in the archive."""
    if args.area == "-":
        hits = [a for a in areas() if args.table in schema(a)[0]
                and any((r.get(key_column(schema(a)[1][args.table]) or "id") or "").strip() == args.key
                        for r in read_table(a, args.table)[1])]
        if not hits:
            arch = archived_decision_row(args.key) if args.table == "decisions" else None
            if arch:
                folder, row = arch
                print(f"{'area':<18} {rel(folder)} (archived)")
                for c, v in row.items():
                    if args.cols and c not in args.cols:
                        continue
                    print(f"{c:<18} {v}")
                return RC_OK
            print(f"{args.table}:{args.key} has no row in any area")
            return RC_WAITING
        if len(hits) > 1:
            die(f"{args.table}:{args.key} exists in {', '.join(rel(a) for a in hits)} - name the area")
        a = hits[0]
        print(f"{'area':<18} {rel(a)}")
    else:
        a = resolve_area(args.area)
    _, cols = schema(a)
    spec = cols.get(args.table)
    if not spec:
        die(f"{args.table!r} is not a declared table in {rel(a)}")
    kc = key_column(spec)
    want = set(args.cols or [])
    for c in want - {c["column"] for c in spec}:
        die(f"{args.table} has no column {c!r}")
    _, rows = read_table(a, args.table)
    for r in rows:
        if (r.get(kc) or "").strip() == args.key:
            for c in spec:
                if want and c["column"] not in want:
                    continue
                print(f"{c['column']:<18} {r.get(c['column'],'')}")
            return RC_OK
    print(f"{args.table}:{args.key} has no row")
    return RC_WAITING


def _pairs(items):
    """col=value pairs. `col=@path` reads the value from a file (a decision body, a block's
    why); `col=@@text` is a value that really starts with @."""
    out = {}
    for it in items:
        if "=" not in it:
            die(f"{it!r} is not col=value")
        k, v = it.split("=", 1)
        if v.startswith("@@"):
            v = v[1:]
        elif v == "-":
            # The value from stdin, so a long body rides in the same call as its row changes.
            v = sys.stdin.read().strip("\n")
        elif v.startswith("@"):
            p = Path(v[1:]).expanduser()
            if not p.is_file():
                die(f"{k}=@{v[1:]}: no such file (nothing was written)")
            v = p.read_text(encoding="utf-8").strip("\n")
        out[k.strip()] = v
    return out


# ------------------------------------------------------------------ many writers (D-574)
#
# Many small agents parse the library at once (00-library's queue). Every command that writes
# takes one exclusive lock on the tree for its whole read-change-write, so two writers never
# read the same table and each write over the other's row. Readers take no lock.

WRITE_CMDS = {"set", "add", "del", "new", "answer", "apply", "block", "log", "claim", "finish"}
_LOCK = None


def take_write_lock():
    """Block until this process holds the tree's write lock; released when the process exits."""
    global _LOCK
    if _LOCK is not None:
        return
    try:
        import fcntl
    except ImportError:  # no flock (Windows): one writer at a time is then the caller's job
        return
    d = ROOT / ".git" if (ROOT / ".git").is_dir() else ROOT
    _LOCK = open(d / "rx7.lock", "a")
    fcntl.flock(_LOCK.fileno(), fcntl.LOCK_EX)


NEXT_KEY_RE = re.compile(r"^(?P<pre>.*?)(?P<num>\d+)$")


def next_keys(existing, n):
    """`n` fresh keys after the most common `<prefix><digits>` pattern among `existing`, padded
    to its widest number: SP-1826 -> SP-1827, Q-0099 -> Q-0100. For `add id=next` (D-574): an
    agent never reads the table to pick a key, so two agents never pick the same one."""
    pats = {}
    for k in existing:
        m = NEXT_KEY_RE.match(k)
        if m:
            pre, num = m.group("pre"), m.group("num")
            c = pats.setdefault(pre, [0, 0, 0])
            c[0] += 1; c[1] = max(c[1], int(num)); c[2] = max(c[2], len(num))
    if not pats:
        return None
    pre = max(pats, key=lambda x: (pats[x][0], x))
    top, width = pats[pre][1], pats[pre][2]
    return [f"{pre}{top + i:0{width}d}" for i in range(1, n + 1)]


def appended(row, adds):
    """{col: new value} for `col+=text`: the cell's text, " · ", the new text (just the new text if empty)."""
    out = {}
    for k, v in adds.items():
        old, v = (row.get(k) or "").strip(), (v or "").strip()
        out[k] = (old + " · " + v) if old and v else (old or v)
    return out


def cmd_set_rows(args, a, spec):
    """`set AREA TABLE --rows FILE`: many rows changed at once. The file's first column is the key column,
    the others the columns to change (a header ending in + adds to the cell, as col+=); every row is
    checked before any is written, so one refusal leaves the table as it was."""
    declared = {c["column"] for c in spec}
    kc = key_column(spec)
    p = Path(args.rows).expanduser()
    if not p.is_file():
        die(f"--rows {args.rows}: no such file (nothing was written)")
    many, why = rows_from_file(p.read_text(encoding="utf-8"), args.sep, _pairs(args.pairs or []))
    if why:
        die(f"--rows {args.rows}: {why} (nothing was written)")
    hdr, rows = read_table(a, args.table)
    by = {(r.get(kc) or "").strip(): r for r in rows}
    keys, bad, changed = load_keys(), [], 0
    plan = []
    for vals in many:
        key = (vals.pop(kc, None) or "").strip()
        if not key:
            die(f"--rows {args.rows}: the first column must be {kc} and every row needs one (nothing was written)")
        hit = by.get(key)
        if hit is None:
            die(f"{args.table}:{key} has no row (nothing was written)")
        adds = {k[:-1].strip(): v for k, v in vals.items() if k.endswith("+")}
        vals = {k: v for k, v in vals.items() if not k.endswith("+")}
        for k in list(vals) + list(adds):
            if k not in declared:
                die(f"{args.table} has no declared column {k!r} - add it to _schema.csv first")
        vals.update(appended(hit, adds))
        trial = dict(hit, **vals)
        bad += value_problems(a, args.table, spec, trial, key, keys, only=set(vals))
        plan.append((hit, vals))
    if bad:
        for x in bad[:50]:
            print(x)
        die(f"{len(bad)} problem(s) - nothing was written", RC_INVALID)
    for hit, vals in plan:
        if any((hit.get(k) or "") != v for k, v in vals.items()):
            changed += 1
        hit.update(vals)
    write_table(a, args.table, hdr, rows)
    print(f"{args.table}: {len(plan)} rows set, {changed} changed")
    return RC_OK


def cmd_set(args):
    """col=value replaces a cell; col+=value adds to it after " · " (a note that grows keeps what it had);
    --rows FILE sets many rows at once (cmd_set_rows)."""
    a = resolve_area(args.area)
    _, cols = schema(a)
    spec = cols.get(args.table)
    if not spec:
        die(f"{args.table!r} is not a declared table in {rel(a)}")
    if getattr(args, "rows", None):
        if args.key and "=" in args.key:                  # no key was given: the first pair landed in its place
            args.pairs = [args.key] + list(args.pairs or [])
        return cmd_set_rows(args, a, spec)
    if not args.key or not args.pairs:
        die("set needs KEY col=value ..., or --rows FILE")
    declared = {c["column"] for c in spec}
    kc = key_column(spec)
    vals = _pairs(args.pairs)
    # `col+=text` adds to what the cell holds (" · " between) instead of replacing it - for notes that grow
    adds = {k[:-1].strip(): v for k, v in vals.items() if k.endswith("+")}
    vals = {k: v for k, v in vals.items() if not k.endswith("+")}
    for k in list(vals) + list(adds):
        if k not in declared:
            die(f"{args.table} has no declared column {k!r} - add it to _schema.csv first")
    hdr, rows = read_table(a, args.table)
    hit = None
    for r in rows:
        if (r.get(kc) or "").strip() == args.key:
            hit = r
            break
    if hit is None:
        die(f"{args.table}:{args.key} has no row - use `add`")
    vals.update(appended(hit, adds))
    if args.table == "decisions" and "body" in vals and (hit.get("body") or "").strip() \
            and not STUB_RE.search(hit.get("body") or "") and not getattr(args, "amend", False):
        die(f"decisions:{args.key} already has a body - a decision is never edited (R4); supersede "
            "it with `new`, or pass --amend if you are finishing the same decision (nothing was written)")
    before = {k: hit.get(k, "") for k in vals}
    trial = dict(hit, **vals)
    bad = value_problems(a, args.table, spec, trial, args.key, load_keys(), only=set(vals))
    if bad:
        for x in bad:
            print(x)
        die(f"{len(bad)} problem(s) - nothing was written", RC_INVALID)
    hit.update(vals)
    write_table(a, args.table, hdr, rows)
    for k, v in vals.items():
        show = lambda s: repr(s if len(s) <= 120 else s[:117] + "...")
        print(f"{args.table}:{args.key} {k}: {show(before[k])} -> {show(v)}")
    return RC_OK


def rows_from_file(text: str, sep: str, consts: dict):
    """The rows of an `add --rows` file: its first line names the columns, every later line is
    one row split on `sep`; a blank line and a line starting with // are skipped. `consts` are
    the col=value pairs of the command line and go on every row. Returns (rows, problem)."""
    lines = [ln for ln in text.split("\n") if ln.strip() and not ln.startswith("//")]
    if len(lines) < 2:
        return [], "no rows under the header line"
    hdr = [h.strip() for h in lines[0].split(sep)]
    out = []
    for i, ln in enumerate(lines[1:], 2):
        f = [x.strip() for x in ln.split(sep)]
        if len(f) != len(hdr):
            return [], f"row {i} has {len(f)} fields, the header has {len(hdr)}: {ln[:60]!r}"
        out.append(dict(consts, **dict(zip(hdr, f))))
    return out, ""


def cmd_add(args):
    """One row from col=value pairs, or many from a file (`--rows FILE`, D-546): every row is
    checked before any is written, so a refused row leaves the table as it was."""
    a = resolve_area(args.area)
    _, cols = schema(a)
    spec = cols.get(args.table)
    if not spec:
        die(f"{args.table!r} is not a declared table in {rel(a)}")
    declared = [c["column"] for c in spec]
    kc = key_column(spec)
    src = getattr(args, "rows", None) or []
    # col=value pairs written after the file name land in --rows; they are the same pairs.
    consts = _pairs(list(args.pairs) + src[1:])
    if src:
        p = Path(src[0]).expanduser()
        if not p.is_file():
            die(f"--rows {src[0]}: no such file (nothing was written)")
        many, why = rows_from_file(p.read_text(encoding="utf-8"), args.sep, consts)
        if why:
            die(f"--rows {src[0]}: {why} (nothing was written)")
    elif consts:
        many = [consts]
    else:
        die("add needs col=value pairs, or --rows FILE")
    hdr, rows = read_table(a, args.table)
    hdr = hdr or declared
    have = {(r.get(kc) or "").strip() for r in rows}
    want = [v for v in many if (v.get(kc) or "").strip().lower() == "next"]
    if want:
        seed = set(have)
        if not seed:  # an empty table: its key column's note shows the first key, e.g. F-000001
            m = re.search(r"\b([A-Z][A-Z0-9]*-)(\d+)\b", next((c.get("note") or "" for c in spec if c["column"] == kc), ""))
            if m:
                seed = {f"{m.group(1)}{0:0{len(m.group(2))}d}"}
        fresh = next_keys(seed, len(want))
        if not fresh:
            die(f"{args.table} has no numbered key to follow - name {kc}= yourself (nothing was written)")
        for v, k in zip(want, fresh):
            v[kc] = k
    keys = load_keys()
    bad, new = [], []
    for vals in many:
        for k in vals:
            if k not in declared:
                die(f"{args.table} has no declared column {k!r} - add it to _schema.csv first")
        key = (vals.get(kc) or "").strip()
        if not key:
            die(f"{args.table} needs {kc}=<key>")
        if key in have:
            die(f"{args.table}:{key} already exists - use `set` (nothing was written)")
        have.add(key)
        row = {c: vals.get(c, "") for c in hdr}
        bad += value_problems(a, args.table, spec, row, key, keys)
        new.append(row)
    if bad:
        for x in bad:
            print(x)
        die(f"{len(bad)} problem(s) - nothing was written", RC_INVALID)
    rows.extend(new)
    write_table(a, args.table, hdr, rows)
    if len(new) == 1:
        print(f"{args.table}:{new[0][kc]} added")
    else:
        print(f"{args.table}: {len(new)} rows added, {new[0][kc]} to {new[-1][kc]}")
    return RC_OK


def _now_iso():
    return datetime.datetime.now().replace(microsecond=0).isoformat()


def cmd_claim(args):
    """Hand the caller the next item of an area's `queue` and mark it claimed, under the write
    lock, so any number of agents can call it at once and never get the same item (D-574).
    Picks the highest priority open item whose `after` items are all done; a claim older than
    --stale minutes is treated as open again (its agent died). --owner takes only items whose
    document (00-CAR docs.owner) belongs to that area, e.g. 01-engine's manuals first (D-632).
    rc 2 when nothing is left."""
    a = resolve_area(args.area)
    hdr, rows = read_table(a, "queue")
    if not hdr:
        die(f"{rel(a)} has no queue table")
    now = datetime.datetime.now()
    done = {(r.get("id") or "").strip() for r in rows if (r.get("state") or "").strip() in ("done", "skipped")}
    owner_docs = None
    if getattr(args, "owner", None):
        docs_csv = ROOT / "00-CAR" / "data" / "docs.csv"
        owner_docs = {(d.get("id") or "").strip() for d in (read_table(ROOT / "00-CAR", "docs")[1] if docs_csv.exists() else [])
                      if (d.get("owner") or "").strip() == args.owner}

    def stale(r):
        try:
            t = datetime.datetime.fromisoformat((r.get("claimed") or "").strip())
        except ValueError:
            return True
        return (now - t).total_seconds() > args.stale * 60

    def ready(r):
        st = (r.get("state") or "").strip()
        if st not in ("open", "claimed") or (st == "claimed" and not stale(r)):
            return False
        if args.kind and (r.get("kind") or "").strip() != args.kind:
            return False
        if getattr(args, "model", None) and (r.get("model") or "").strip() != args.model:
            return False
        if owner_docs is not None and (r.get("doc") or "").strip() not in owner_docs:
            return False
        return all(x in done for x in (r.get("after") or "").split())

    pick = sorted((r for r in rows if ready(r)), key=lambda r: (-(_int(r.get("priority")) or 0), r.get("id") or ""))
    if not pick:
        print("nothing to claim")
        return RC_WAITING
    r = pick[0]
    r.update({"state": "claimed", "agent": args.agent or f"pid{os.getpid()}", "claimed": now.replace(microsecond=0).isoformat()})
    write_table(a, "queue", hdr, rows)
    doc = {}
    car = ROOT / "00-CAR"
    if (car / "data" / "docs.csv").exists():
        doc = next((d for d in read_table(car, "docs")[1] if (d.get("id") or "").strip() == (r.get("doc") or "").strip()), {})
    for k in ("id", "priority", "kind", "doc", "pages", "section", "brief", "rows"):
        if r.get(k, "") or k in ("id", "kind", "brief"):
            print(f"{k:9} {r.get(k, '')}")
    for k in ("source", "path", "text"):
        if doc.get(k):
            print(f"{'doc.' + k:9} {doc[k]}")
    book = "merge" if (r.get("kind") or "") == "merge" else "parse"
    print(f"then     python3 tools/rx7.py finish {rel(a)} {r['id']} result=\"...\"  (playbook: rx7.py playbook {book})")
    return RC_OK


def cmd_finish(args):
    """Close a claimed queue item: state (done unless named), finished = now, and any col=value
    pairs (result, rows). Under the write lock, like claim."""
    a = resolve_area(args.area)
    hdr, rows = read_table(a, "queue")
    hit = next((r for r in rows if (r.get("id") or "").strip() == args.key), None)
    if hit is None:
        die(f"queue:{args.key} has no row")
    vals = _pairs(args.pairs)
    vals.setdefault("state", "done")
    vals["finished"] = _now_iso()
    stray = [k for k in vals if k not in hdr]
    if stray:
        die(f"queue has no column {stray[0]!r} (nothing was written)")
    _, cols = schema(a)
    trial = dict(hit, **vals)
    bad = value_problems(a, "queue", cols["queue"], trial, args.key, load_keys(), only=set(vals))
    if bad:
        for x in bad:
            print(x)
        die(f"{len(bad)} problem(s) - nothing was written", RC_INVALID)
    hit.update(vals)
    write_table(a, "queue", hdr, rows)
    print(f"queue:{args.key} {vals['state']}")
    return RC_OK


def dup_specs(rows=None):
    """Specs that state the same fact twice: one item, one value, one part, one `applies` (R2) - the
    same figure for two parts (a union nut torque at each brake tube) is two facts. `check` refuses
    them since 00-library's overhaul joined the last ones (L3). `rows` for the selftest."""
    car = ROOT / "00-CAR"
    if rows is None:
        if not (car / "data" / "specs.csv").exists():
            return []
        rows = read_table(car, "specs")[1]
    norm = lambda x: re.sub(r"[^a-z0-9.]+", " ", (x or "").lower()).strip()
    seen = {}
    for r in rows:
        k = (norm(r.get("item")), norm(r.get("value")), (r.get("part") or "").strip(), (r.get("applies") or "").strip())
        if k[0] and k[1]:
            seen.setdefault(k, []).append((r.get("id") or "").strip())
    return [ids for ids in seen.values() if len(ids) > 1]


def cmd_dups(args):
    d = dup_specs()
    for ids in d:
        print(" ".join(ids))
    print(f"{len(d)} fact(s) held more than once" if d else "no fact is held twice")
    return RC_WAITING if d else RC_OK


# The cells that name a file on this machine, out of git: a source's file, a found model, a document
# in transit, one of his photos (under PHOTOS_DIR).
PATH_COLUMNS = (("sources", "local_path"), ("cad", "local_path"), ("docs", "path"), ("photos", "file"),
                ("parts", "photo"))


def dangling_paths():
    """Every path cell of 00-CAR that names no file on this machine. Advisory, never a refusal: the
    files live out of git, so another clone or CI holds different ones; a row is wrong only where
    this machine should have the file. Found twice by hand (the library's folders, then four
    sources rows, 2026-10-18), so a command (R7)."""
    car = ROOT / "00-CAR"
    out = []
    for table, col in PATH_COLUMNS:
        if not (car / "data" / f"{table}.csv").exists():
            continue
        _, rows = read_table(car, table)
        for r in rows:
            v = (r.get(col) or "").strip()
            if not v:
                continue
            p = ROOT / (f"{PHOTOS_DIR}/{v}" if table == "photos" else v)
            if not p.exists():
                out.append((f"00-CAR:{table}:{(r.get('id') or '').strip()}", col, v))
    return out


def cmd_paths(args):
    d = dangling_paths()
    for where, col, v in d:
        print(f"{where} {col}: {v}")
    print(f"{len(d)} path(s) name no file on this machine" if d else "every path names a file on this machine")
    return RC_WAITING if d else RC_OK


def cmd_del(args):
    a = resolve_area(args.area)
    _, cols = schema(a)
    spec = cols.get(args.table)
    if not spec:
        die(f"{args.table!r} is not a declared table in {rel(a)}")
    kc = key_column(spec)
    hdr, rows = read_table(a, args.table)
    gone = [r for r in rows if (r.get(kc) or "").strip() == args.key]
    keep = [r for r in rows if (r.get(kc) or "").strip() != args.key]
    if not gone:
        die(f"{args.table}:{args.key} has no row")
    # §4's lifecycle, enforced (plan P17): a block goes only when a standing decision names it
    # in `closes`, or when a plainer block replaces it (--replaced-by, which retires the id);
    # an answer with his words goes only once those words are saved somewhere in the record.
    if args.table == "blocks" and not block_closed(args.key, tree_index(fresh=True)):
        new = getattr(args, "replaced_by", None)
        if not new:
            die(f"blocks:{args.key} is closed by no standing decision - write the decision first (§4), "
                f"or `del … --replaced-by <new block id>` if a plainer block replaced it (nothing was deleted)")
        rh, rr = read_table(a, "retired")
        rh = rh or ["term", "retired_by", "note"]
        if not any((r.get("term") or "").strip() == args.key for r in rr):
            rr.append({"term": args.key, "retired_by": new,
                       "note": f"replaced by a plainer block on {today()}; his words are in its why"})
            write_table(a, "retired", rh, rr)
    if args.table == "inbox":
        words = " ".join((gone[0].get("text") or "").split())
        if words and not getattr(args, "force", False) and not words_saved(words):
            die(f"inbox:{args.key} holds his words and they are saved nowhere in the record yet (R3) - "
                "quote them in the decision, the pick's said, the row's note or the new block's why first "
                "(nothing was deleted; --force overrides)")
        if table_is_folder := args.table in FOLDER_TABLES:
            f = a / "data" / "inbox" / f"{args.key}.csv"
            if f.exists():
                f.unlink()
            print(f"{args.table}:{args.key} deleted")
            return RC_OK
    write_table(a, args.table, hdr, keep)
    print(f"{args.table}:{args.key} deleted")
    return RC_OK


def words_saved(words: str) -> bool:
    """Whether his words (whitespace-normalised) appear verbatim in any decision body, pick
    said, work note or block why/ask anywhere in the tree."""
    homes = (("decisions", "body"), ("picks", "said"), ("work", "note"), ("blocks", "why"), ("blocks", "ask"))
    for a in areas():
        tables = schema(a)[0]
        for t, col in homes:
            if t not in tables:
                continue
            for r in read_table(a, t)[1]:
                if words in " ".join((r.get(col) or "").split()):
                    return True
    return False


def cmd_sql(args):
    """A read-only query over one area, or with AREA `-` over the whole tree (plan P22): each
    area is a schema named after it (`"02-electrical".work`), and the tables every area shares
    - work, decisions, blocks, inbox, log, picks, parts - are also one view each with an
    `area` column."""
    import sqlite3  # here, not at the top: the phone runs this file without sqlite3
    con = sqlite3.connect(":memory:")

    def load(a, into):
        tables, _ = schema(a)
        cols_of = {}
        for t in tables:
            hdr, rows = read_table(a, t)
            if not hdr:
                continue
            cq = ",".join('"%s"' % c for c in hdr)
            con.execute(f'create table {into}."{t}" ({cq})')
            con.executemany(
                f'insert into {into}."{t}" values ({",".join("?" * len(hdr))})',
                [[r.get(c, "") for c in hdr] for r in rows],
            )
            cols_of[t] = hdr
        return cols_of

    if args.area == "-":
        shared = {}
        for a in areas():
            con.execute(f'attach database \':memory:\' as "{a.name}"')
            for t, hdr in load(a, f'"{a.name}"').items():
                shared.setdefault(t, []).append((a.name, hdr))
        for t, parts in shared.items():
            if t.startswith("_") or len(parts) < 2:
                continue
            cols = sorted({c for _, hdr in parts for c in hdr}, key=lambda c: min(h.index(c) if c in h else 99 for _, h in parts))
            selects = []
            for name, hdr in parts:
                picks = ", ".join(f'"{c}"' if c in hdr else f"'' as \"{c}\"" for c in cols)
                selects.append(f"select '{name}' as area, {picks} from \"{name}\".\"{t}\"")
            con.execute(f'create temp view "{t}" as ' + " union all ".join(selects))
    else:
        load(resolve_area(args.area), "main")
    try:
        cur = con.execute(args.query)
    except sqlite3.Error as e:
        die(f"sql: {e}")
    names = [d[0] for d in cur.description or []]
    out = cur.fetchall()
    if names:
        print(" | ".join(names))
    for row in out:
        print(" | ".join("" if v is None else str(v) for v in row))
    print(f"({len(out)} row(s))")
    return RC_OK if out else RC_WAITING


def cmd_find(args):
    """Every cell that holds TEXT, with a snippet around the first hit so the row need not be
    fetched to see why it matched (plan P22). --word matches whole words; --limit caps the list."""
    sel = [resolve_area(args.area)] if args.area else areas()
    if getattr(args, "word", False):
        pat = re.compile(r"(?<!\w)" + re.escape(args.text) + r"(?!\w)", re.I)
    else:
        pat = re.compile(re.escape(args.text), re.I)
    limit = getattr(args, "limit", None) or 0
    n = shown = 0
    for a in sel:
        tables, cols = schema(a)
        for t in sorted(tables):
            kc = key_column(cols.get(t) or []) or ""
            for r in read_table(a, t)[1]:
                hits = [(c, pat.search(v or "")) for c, v in r.items()]
                hits = [(c, m) for c, m in hits if m]
                if not hits:
                    continue
                n += 1
                if limit and shown >= limit:
                    continue
                shown += 1
                c, m = hits[0]
                v = " ".join((r.get(c) or "").split())
                m = pat.search(v) or m
                s, e = max(0, m.start() - 60), min(len(v), m.end() + 60)
                snip = ("…" if s else "") + v[s:e] + ("…" if e < len(v) else "")
                more = f" +{len(hits) - 1} col" if len(hits) > 1 else ""
                print(f"{rel(a)}:{t}:{(r.get(kc) or '').strip()} [{c}{more}] {snip}")
    if limit and n > shown:
        print(f"… {n - shown} more (raise --limit)")
    print(f"({n} hit(s))")
    return RC_OK if n else RC_WAITING


def next_decision_id() -> str:
    """The highest D- anywhere in the tree or the archive, plus one (R5)."""
    nums = [int(m.group(1)) for i in archived_decision_ids() if (m := re.match(r"D-(\d+)$", i))]
    for a in areas():
        for r in read_table(a, "decisions")[1]:
            m = re.match(r"D-(\d+)$", (r.get("id") or "").strip())
            if m:
                nums.append(int(m.group(1)))
    return f"D-{max(nums, default=0) + 1:03d}"


def cmd_new(args):
    a = resolve_area(args.area)
    hdr, rows = read_table(a, "decisions")
    nid = next_decision_id()
    vals = _pairs(args.pairs)
    stray = [k for k in vals if hdr and k not in hdr]
    if stray:
        die(f"decisions has no column {', '.join(stray)} - nothing reserved (a typo here would "
            "silently lose a `closes`)")
    row = {c: vals.get(c, "") for c in (hdr or list(TOOL_COLUMNS["decisions"]))}
    row["id"] = nid
    row["date"] = vals.get("date", today())
    row["title"] = args.title
    row["status"] = vals.get("status", "standing")
    row["body"] = vals.get("body") or DECISION_STUB
    write_table(a, "decisions", hdr or list(row), rows + [row])
    if "body" in vals:
        print(f"{nid} written")
    else:
        print(f"{nid} reserved - write its body: rx7.py set {rel(a)} decisions {nid} body=@<file>")
    return RC_OK


def cmd_export(args):
    """The whole record as JSON, to a file (--out) or, for the app, to stdout (--stdout). One
    of the two is required: 3.9 MB poured into an agent's context by a slip was the reason
    (plan P22)."""
    if not args.out and not args.stdout:
        die("export writes 3.9 MB: say where - `--out FILE` (an agent) or `--stdout` (the app)")
    data = export_data()
    text = json.dumps(data, ensure_ascii=False, indent=1 if args.pretty else None,
                      separators=None if args.pretty else (",", ":"))
    if args.out:
        write_atomic(Path(args.out), text)
    else:
        sys.stdout.write(text)
    return RC_OK if data["record"]["valid"] else RC_INVALID


def cmd_answer(args):
    """Save one of Camden's answers into the area's inbox: data/inbox/<target>~<device>.csv.
    The desktop app calls this; the phone calls inbox_entry() itself. Reads blocks, picks and
    work to check the target; writes that one file and nothing else."""
    a = resolve_area(args.area)
    text = args.text or ""
    if args.text_file:
        text = Path(args.text_file).read_text(encoding="utf-8")
    context = Path(args.context_file).read_text(encoding="utf-8") if args.context_file else ""
    try:
        kind, row = resolve_target(a, args.target, args.kind or "")
        why = check_choice(kind, row, args.choice or "")
        if why:
            raise ValueError(why)
        iid, body = inbox_entry(args.target, args.device, kind, args.choice or "", text, context, args.at or "")
    except ValueError as e:
        die(f"not saved: {e}")
    f = a / "data" / "inbox" / f"{iid}.csv"
    if f.exists() and f.read_text(encoding="utf-8") != body:
        # His earlier answer is never overwritten without a trace (R3, plan P18): the app
        # passes --replace when he chose Change, and the earlier choice and words ride along.
        ohdr, orows = read_csv_rows(f)
        old = dict(zip(ohdr, orows[0])) if orows else {}
        if not args.replace:
            die(f"not saved: {rel(f)} already holds his answer of {old.get('at', '?')} "
                f"({old.get('choice') or 'no choice'}) - pass --replace to answer again; the earlier words are kept in context")
        earlier = f"earlier answer {old.get('at', '')}: {old.get('choice', '')} {old.get('text', '')}".strip()
        if old.get("context"):
            earlier += "\n" + old["context"]
        context = (earlier + "\n" + context).strip("\n") if context else earlier
        iid, body = inbox_entry(args.target, args.device, kind, args.choice or "", text, context, args.at or "")
    write_atomic(f, body)
    print(f"saved {rel(a)}/data/inbox/{iid}.csv")
    return RC_OK


def cmd_inbox(args):
    """Every answer waiting to be applied, with his words. rc 2 when there are any. His notes
    (kind note, D-426) are a log, not answers, and are not listed."""
    sel = [resolve_area(args.area)] if args.area else areas()
    n = 0
    for a in sel:
        for r in sorted(waiting(read_table(a, "inbox")[1]), key=lambda r: r.get("at", "")):
            n += 1
            print(f"{rel(a)} · {r.get('kind')} {r.get('target')} · {r.get('device')} {r.get('at')}")
            if (r.get("choice") or "").strip():
                print(f"   choice:  {r['choice']}")
            if (r.get("text") or "").strip():
                print("   his words: " + r["text"].strip().replace("\n", "\n              "))
            if (r.get("context") or "").strip():
                print("   from the discussion: " + r["context"].strip().replace("\n", "\n              "))
    print(f"({n} answer(s) waiting)")
    return RC_WAITING if n else RC_OK


# ------------------------------------------------------------------------- apply
#
# The answers with one right answer are applied here, by the tool, and Claude is called only
# for judgement (D-405 carrying D-399; plan P07, 2026-09-26). Two kinds qualify:
#
#   work, with no words   a tick, a value or one of the row's choices: the row is set
#                         (state=done, result=<what he said>) and, where the row names the
#                         rows it settles (`settles`, or the PT ids in its item), a
#                         "not fitted" choice marks those parts applies=not-fitted and a
#                         "yes, as described" choice dates parts.checked.
#   drive                 one drives row (the service playbook); a reading lower than the newest is a
#                         finding and is left for a run.
#
# Everything else - every block, every pick, a work answer with his words, 'not done',
# 'different part', runs and project requests - is left in the inbox and named, so the run
# that follows knows exactly what waits. Applied rows' inbox files are deleted here, which
# is allowed because the row itself now carries his answer (R3, §4).

NOT_FITTED_CHOICES = {"not fitted", "not on the car"}
FITTED_CHOICES = {"yes, as described", "fitted", "yes", "on the car"}
PART_ID_RE = re.compile(r"\bPT\d{3,4}\b")


def settles_of(area: Path, row: dict):
    """The rows a work answer flips: `settles` tokens <area>:<table>:<key>, or, when blank, the
    PT ids its item names as 00-CAR parts."""
    cell = (row.get("settles") or "").strip()
    if cell:
        out = []
        for tok in cell.split():
            bits = tok.split(":")
            if len(bits) != 3:
                raise ValueError(f"settles token {tok!r} is not <area>:<table>:<key>")
            out.append((resolve_area(bits[0]), bits[1], bits[2]))
        return out
    car = ROOT / "00-CAR"
    if not (car / "data" / "parts.csv").exists():
        return []
    ids = PART_ID_RE.findall(row.get("item") or "")
    return [(car, "parts", i) for i in dict.fromkeys(ids)]


def apply_aside(area: Path, row: dict, ans: dict, when: str):
    """Later, Bring back or Not worth it on one of his rows (D-659): `later` takes the day (the row
    moves to the end of his list), `resume` clears it, `skip` drops the row. His words, if any, go
    into the note as the reason, so the inbox row may go. Rows gated on a dropped row are met by
    it, so what they lose is the brief's `if_skipped`, written before he chose; the rows that named
    it are printed for the run that reads the log."""
    choice = (ans.get("choice") or "").strip()
    words = " ".join((ans.get("text") or "").split())
    hdr, rows = read_table(area, "work")
    if choice in ("later", "resume") and "later" not in hdr:
        raise ValueError(f"{rel(area)} work has no later column; a run reads it")
    wid = (row.get("id") or "").strip()
    tail = {"later": "Put off in the app", "resume": "Brought back in the app",
            "skip": "Dropped in the app as not worth it"}[choice] + f" {when[:10]}" + (f": {words}" if words else ".")
    for r in rows:
        if (r.get("id") or "").strip() == wid:
            if choice == "skip":
                r["state"] = "dropped"
            else:
                r["later"] = when[:10] if choice == "later" else ""
            r["note"] = appended(r, {"note": tail})["note"]
    write_table(area, "work", hdr, rows)
    if choice == "skip":
        after = [(r.get("id") or "").strip() for r in rows if wid in parse_gate(r.get("gate", ""))]
        if after:
            print(f"  {wid} dropped: {', '.join(after)} no longer wait on it")
    return [f"{rel(area)}/data/work.csv"]


def apply_work(area: Path, row: dict, ans: dict, when: str):
    """Set one wordless work answer into its row and the rows it settles. Returns the paths it
    wrote (relative), or raises ValueError with the reason it must wait for a run."""
    choice = (ans.get("choice") or "").strip()
    if (row.get("state") or "").strip() not in ("open", "blocked"):
        raise ValueError(f"work row {row.get('id')} is {row.get('state') or 'blank'}, not open")
    if choice in WORK_ASIDE:
        return apply_aside(area, row, ans, when)
    if (row.get("state") or "").strip() != "open":
        raise ValueError(f"work row {row.get('id')} is {row.get('state') or 'blank'}, not open")
    why = check_choice("work", row, choice)
    if why:
        raise ValueError(why)
    reply = (row.get("reply") or "check").strip() or "check"
    if reply == "check" and choice != "done":
        raise ValueError("'not done' needs a run to read what stopped him")
    if reply == "choice" and choice.lower() not in NOT_FITTED_CHOICES | FITTED_CHOICES:
        raise ValueError(f"the choice {choice!r} has no rule; a run reads it")
    if reply == "value" and (row.get("unit") or "").strip() and not re.fullmatch(r"-?\d+(\.\d+)?( ?x ?-?\d+(\.\d+)?)*", choice):
        raise ValueError(f"{choice!r} is not a number in {row.get('unit')}; a run reads it")
    touched = []
    hdr, rows = read_table(area, "work")
    for r in rows:
        if (r.get("id") or "").strip() == (row.get("id") or "").strip():
            r["state"] = "done"
            if "result" in hdr:
                r["result"] = choice
            if "note" in hdr:
                tail = f"Answered in the app {when[:10]}: {choice}."
                r["note"] = ((r.get("note") or "").rstrip() + " " + tail).strip()
    write_table(area, "work", hdr, rows)
    touched.append(f"{rel(area)}/data/work.csv")
    if reply == "choice":
        flip = "not-fitted" if choice.lower() in NOT_FITTED_CHOICES else "checked"
        for tarea, table, key in settles_of(area, row):
            thdr, trows = read_table(tarea, table)
            hit = [r for r in trows if (r.get(thdr[0]) or "").strip() == key]
            if not hit:
                raise ValueError(f"settles {rel(tarea)}:{table}:{key} names no row")
            if flip == "not-fitted" and "applies" in thdr:
                hit[0]["applies"] = "not-fitted"
            elif flip == "checked" and "checked" in thdr:
                hit[0]["checked"] = when[:10]
            else:
                continue
            write_table(tarea, table, thdr, trows)
            touched.append(f"{rel(tarea)}/data/{table}.csv")
    return touched


def apply_drive(area: Path, ans: dict):
    """One drives row from a kind=drive answer (the service playbook). A reading lower than the newest one is a
    finding, not a row."""
    target = (ans.get("target") or "").strip()
    reading = (ans.get("choice") or "").strip()
    why = check_choice("drive", {}, reading)
    if why:
        raise ValueError(why)
    hdr, rows = read_table(area, "drives")
    if any((r.get("id") or "").strip() == target for r in rows):
        raise ValueError(f"drives already has {target}")
    newest = max((_int(r.get("odometer")) or 0 for r in rows), default=0)
    if int(reading) < newest:
        raise ValueError(f"reading {reading} is lower than the newest {newest} - a finding for a run")
    rows.append({"id": target, "date": (ans.get("at") or "")[:10], "odometer": reading,
                 "kind": "set" if target.startswith("odo-") else "drive",
                 "from": "", "to": "", "note": (ans.get("text") or "").strip()})
    write_table(area, "drives", hdr, rows)
    return [f"{rel(area)}/data/drives.csv"]


def log_row(area: Path, kind: str, what: str, refs: str = ""):
    """Append one log row if the area declares log and its vocabulary allows `kind`."""
    if "log" not in schema(area)[1]:
        return False
    _s, srows = read_table(area, "_schema")
    typ = next(((r.get("type") or "") for r in srows
                if r.get("table") == "log" and r.get("column") == "workflow"), "")
    if typ.startswith("enum(") and kind not in typ[5:-1].split("|"):
        return False
    hdr, rows = read_table(area, "log")
    hdr = hdr or ["id", "date", "workflow", "ids", "summary"]
    nums = [int(m.group(1)) for m in (re.match(r"L-?(\d+)$", (r.get("id") or "")) for r in rows) if m]
    rows.append({"id": f"L-{max(nums, default=0) + 1:04d}", "date": today(), "workflow": kind,
                 "ids": refs, "summary": what})
    write_table(area, "log", hdr, rows)
    return True


def cmd_apply(args):
    """Apply every answer that has one right answer; name the rest. rc 0 when nothing is left
    in the inbox(es) looked at, rc 2 when answers wait for a run, rc 1 if the record is then
    invalid (what was written stays for the check to name)."""
    sel = [resolve_area(args.area)] if args.area else areas()
    applied, left = [], []
    for a in sel:
        done_here = []
        for r in sorted(waiting(read_table(a, "inbox")[1]), key=lambda r: r.get("at", "")):
            kind = (r.get("kind") or "").strip()
            target = (r.get("target") or "").strip()
            try:
                if kind == "work" and (not (r.get("text") or "").strip() or (r.get("choice") or "").strip() in WORK_ASIDE):
                    _k, row = resolve_target(a, target, "work")
                    apply_work(a, row, r, r.get("at") or now_iso())
                elif kind == "drive":
                    apply_drive(a, r)
                else:
                    raise ValueError("needs judgement" if kind in ("block", "pick") else
                                     "has his words" if kind == "work" else f"a {kind} request")
            except ValueError as e:
                left.append((a, r, str(e)))
                continue
            f = a / "data" / "inbox" / f"{r['id']}.csv"
            if f.exists():
                f.unlink()
            done_here.append(f"{target}={r.get('choice', '').strip()}")
            applied.append((a, r))
            print(f"applied {rel(a)} {kind} {target}: {r.get('choice', '').strip()}")
        if done_here:
            log_row(a, "answers", f"rx7.py apply: {len(done_here)} answer(s) of his set by rule - "
                    + ", ".join(done_here), " ".join(t.split("=")[0] for t in done_here))
    for a, r, why in left:
        print(f"waits for a run: {rel(a)} {r.get('kind')} {r.get('target')} - {why}")
    problems = run_check(sel)
    for x in problems:
        print(x)
    print(f"({len(applied)} applied, {len(left)} left for a run)")
    if problems:
        return RC_INVALID
    return RC_WAITING if left else RC_OK


DOC_DIR = ROOT / "tools" / "doc"


def cmd_doc(args):
    """Print one playbook (`playbook NAME`) or one description (`doc TOPIC`) from tools/doc/,
    the sections of CLAUDE.md v3 a run reads only when it needs them (plan P24). With no name,
    list what there is."""
    folder = DOC_DIR / "playbooks" if args.cmd == "playbook" else DOC_DIR
    have = sorted(p.stem for p in folder.glob("*.md") if p.stem != "README")
    if not args.name:
        print(f"{args.cmd}s: " + ", ".join(have))
        return RC_OK
    p = folder / f"{args.name}.md"
    if not p.is_file():
        die(f"no {args.cmd} named {args.name!r} - there are: {', '.join(have)}")
    sys.stdout.write(p.read_text(encoding="utf-8"))
    return RC_OK


def cmd_picks(args):
    """Where every parts pick stands (D-388). Reads picks, parts and inbox; writes nothing.
    His answers to proposed picks arrive in `inbox` (kind pick) - `rx7.py inbox` lists them."""
    sel = [resolve_area(args.area)] if args.area else [a for a in areas() if (a / "data" / "picks.csv").exists()]
    for a in sel:
        _, picks = read_table(a, "picks")
        _, parts = read_table(a, "parts")
        cell = lambda r, k: re.sub(r"\s+", " ", (r.get(k) or "").strip())
        waiting = {(r.get("target") or "").strip() for r in read_table(a, "inbox")[1] if r.get("kind") == "pick"}
        proposed = [r for r in picks if cell(r, "verdict") == "proposed"]
        chosen = [r for r in picks if cell(r, "verdict") == "accepted"]
        vetoed = [r for r in picks if cell(r, "verdict") == "vetoed"]
        touched = {cell(r, "part") for r in picks}
        todo = [r for r in parts if cell(r, "id") not in touched and cell(r, "status") not in ("in hand", "chosen")]
        print(f"{rel(a)}: {len(proposed)} proposed ({len(waiting)} answered, not applied) · {len(chosen)} chosen · "
              f"{len(vetoed)} vetoed · {len(todo)} parts not yet searched")
        for r in proposed:
            print(f"   {'answered' if cell(r, 'id') in waiting else 'proposed'}  {cell(r, 'id')}  {cell(r, 'part')}  {cell(r, 'product')}")
        for r in chosen:
            print(f"   chosen  {cell(r, 'part')}  {cell(r, 'product')}  {cell(r, 'decision')}")
        for r in vetoed:
            print(f"   vetoed  {cell(r, 'part')}  {cell(r, 'product')} - \"{cell(r, 'said')}\"")
        for r in todo:
            print(f"   search  {cell(r, 'id')}  {cell(r, 'item')}" + (f" (waits on {cell(r, 'gate')})" if cell(r, "gate") else ""))
    return RC_OK


def cmd_diagrams(args):
    """Regenerate the two drawings of every harness leg (D-385): 02-electrical/00-design/harness/diagrams/<leg>/
    A-pin-ladder.svg and B-route-map.svg; and the plan sheet of every box with the boxes' overview
    (D-613): <part>/diagrams/<box>-plan.svg and 00-design/diagrams/boxes-plan.svg. Reads 02-electrical
    housings, cavities, devices, routes, boxes, fuses, relays, node_conductors, cables and work;
    writes those SVGs and nothing else. A read-only projection: `check` never looks at it and it
    never refuses a commit. rc 2 when a sheet fails the overlap rule and is not written.
    The drawing code is tools/diagrams.py and tools/box_sheets.py (Pillow, which this file does not need)."""
    sys.path.insert(0, str(ROOT / "tools"))
    import box_sheets
    import diagrams
    return max(diagrams.main(), box_sheets.main())


def cmd_cites(args):
    """Advisory. Grouped by the id or term cited, with where (plan P22); `--table T` lists one
    table's lines in full, for when you are already in that file."""
    out = unresolved_cites()
    table = getattr(args, "table", None)
    if table:
        out = [x for x in out if f":{table} line " in x]
        for x in out:
            print(x)
    else:
        groups = {}
        for x in out:
            m = re.search(r"(cites (D-\d{3})|retired term ('[^']*')|cites the dropped part (\S+))", x)
            key = (m.group(2) or m.group(3) or m.group(4)) if m else x
            groups.setdefault(key, []).append(x.split(" line ")[0])
        for key, where in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
            places = sorted(set(where))
            print(f"{key}: {len(where)} cell(s) in {', '.join(places[:6])}{' …' if len(places) > 6 else ''}")
    print(f"({len(out)} unresolved cite(s) in prose - advisory, nothing is refused)")
    return RC_WAITING if out else RC_OK


def cmd_block(args):
    """Raise a block: one row in the project's `blocks`, every field written at once. Reads the
    tree's blocks, decisions and retired terms for the next number; writes that one row."""
    area = resolve_area(args.area)
    prefix = block_prefix(area)
    if not prefix:
        live = [n for n in BLOCK_PREFIX_FIXED if any(a.name == n for a in areas())]
        die(f"{rel(area)} owns no block prefix - only " + ", ".join(live)
            + " and 02-PROJECTS/NN-* do")
    vals = _pairs(args.pairs)
    need = [c for c in ("ask", "why", "options", "recommend", "stops") if not (vals.get(c) or "").strip()]
    if need:
        die(f"a block is answerable from its row alone (§4) - missing {', '.join(need)} (nothing was written)")
    opts = parse_options(vals["options"])
    if not opts or len(opts) < 2:
        die("options: one per line, each starting (a) , (b) … and at least two (nothing was written)")
    vals["options"] = "\n".join(f"({x}) {t}" for x, t in opts)
    title = re.sub(r"\s+", " ", vals.get("title") or vals["ask"]).strip()
    vals["title"] = title if len(title) <= 70 else title[:70].rsplit(" ", 1)[0].rstrip(" -,;") + " …"
    vals["opened"] = vals.get("opened") or today()
    vals["id"] = next_block_id(prefix)
    hdr, rows = read_table(area, "blocks")
    hdr = hdr or list(TOOL_COLUMNS["blocks"])
    stray = [k for k in vals if k not in hdr]
    if stray:
        die(f"blocks has no column {', '.join(stray)} (nothing was written)")
    write_table(area, "blocks", hdr, rows + [vals])
    print(f"{vals['id']} raised in {rel(area)}")
    return RC_OK


def cmd_blocks(args):
    """Open blocks; with --answered, only those with an answer in the inbox (rc 2 if any)."""
    answers = {}
    for a in areas():
        for r in read_table(a, "inbox")[1]:
            answers.setdefault((a.name, (r.get("target") or "").strip()), []).append(r)
    sel = [b for b in open_blocks() if not args.answered or (b["_area"].name, b["id"].strip()) in answers]
    for b in sel:
        mine = answers.get((b["_area"].name, b["id"].strip()), [])
        print(f"{b['id']} · {b['_area'].name} · {'answered' if mine else 'waiting'} · {b.get('title', '')}")
        print(f"   ask:   {b.get('ask', '')}")
        for r in mine:
            print(f"   {r.get('device')}: {(r.get('choice') or '').strip()} {(r.get('text') or '').strip()}".rstrip())
    print(f"({len(sel)} block(s))")
    if args.answered:
        return RC_WAITING if sel else RC_OK
    return RC_OK if sel else RC_WAITING


def cmd_selftest(args):
    """The tool's own tests, in memory and in a scratch folder: never the real record.

    `check` asks whether THIS tree's gates are sound. This asks whether the thing that
    decides that is itself right — because a resolver that wrongly calls a gate 'met'
    puts the planner to work on something that is not ready, and one that wrongly calls
    it 'unmet' stops the project with no error anywhere. Both fail silently (R7). The same
    goes for the writer of his answers: one that loses a character loses his words (R3)."""
    A, B = "02-electrical", "04-luxury"
    fails = []

    def mk(rows, phase="PLANNING", blocks=None):
        # 00.90 is still open (a row in `blocks`). 00.91 is gone from `blocks` and named in
        # some decision's `closes` — that is what "answered and applied" means.
        idx = {"decisions": {"D-900": "standing", "D-901": "superseded"},
               "blocks": dict(blocks or {"00.90": "OPEN"}),
               "blocks_closed": {"00.91"},
               "phase": {A: phase, B: "PLANNING"},
               "work": {}, "work_ids": {}, "row": {}}
        for wid, gate, state in rows:
            idx["work"][(A, wid)] = state
            idx["work_ids"].setdefault(wid, []).append(A)
            idx["row"][(A, wid)] = {"id": wid, "gate": gate, "state": state,
                                    "owner": "agent", "item": wid, "stage": "A"}
        return idx

    verbose = getattr(args, "verbose", False)
    passes = []

    def expect(label, got, want=True):
        if bool(got) != want:
            fails.append(label)
            print(f"FAIL {label}   got={got!r}")
        else:
            passes.append(label)
            if verbose:
                print(f"PASS {label}")

    idx = mk([("A1", "D-404", "open")])
    expect("a reference to nothing is refused", gate_state("D-999", A, idx)[2])
    expect("prose in a gate is refused", gate_state("install M-1", A, idx)[2])
    expect("a block that does not exist is refused", gate_state("00.94", A, idx)[2])

    amb = mk([("A1", "", "open")])
    amb["work_ids"]["A1"].append(B)
    amb["work"][(B, "A1")] = "open"
    expect("an ambiguous unqualified work id is refused", gate_state("A1", "01-engine", amb)[2])

    expect("a dependency ring is found",
           gate_cycles(mk([("A1", "A2", "open"), ("A2", "A3", "open"), ("A3", "A1", "open")])))
    expect("an area gated only on itself is refused",
           walled_off(A, mk([("A1", "A2", "open"), ("A2", "A1", "open")])))
    expect("an area waiting on a block is NOT refused",
           walled_off(A, mk([("A1", "00.90", "open")])), want=False)

    ext = mk([("A1", f"{B}:F1", "open")])
    ext["work"][(B, "F1")] = "open"
    ext["work_ids"].setdefault("F1", []).append(B)
    ext["row"][(B, "F1")] = {"id": "F1", "gate": "", "state": "open"}
    expect("an area waiting on another area is NOT refused", walled_off(A, ext), want=False)

    suf = mk([("A1", "W-330b", "open"), ("W-330b", "", "done")])
    expect("a work id with a letter suffix is a reference, not prose",
           gate_state("W-330b", A, suf)[2], want=False)
    expect("a done work id with a letter suffix opens its gate", gate_state("W-330b", A, suf)[0])

    # The Process (D-878): prefixed ids, a named area's phase, and the waves in order.
    pro = mk([("EN.CP21", "EN.CP12", "open"), ("EN.CP12", "", "done"), ("EL.E9", "phase:04-luxury:SOURCING", "open")])
    expect("a Process id (EN.CP21) is a reference, not prose", gate_state("EN.CP12", A, pro)[2], want=False)
    expect("a done Process row opens its gate", gate_state("EN.CP12", A, pro)[0])
    expect("a named area's phase is read from that area", gate_state("phase:04-luxury:PLANNING", A, pro)[0])
    expect("a named area's phase not reached holds the gate", gate_state("phase:04-luxury:SOURCING", A, pro)[0], want=False)
    expect("a phase of no area is refused", gate_state("phase:09-none:SOURCING", A, pro)[2])
    _wv = ["W1", "W2", "W3", "TL"]
    _rows = [{"id": "X.1", "wave": "W1", "state": "open", "gate": "X.2"}, {"id": "X.2", "wave": "W2", "state": "open", "gate": ""},
             {"id": "X.3", "wave": "W3", "state": "open", "gate": "X.2 X.4"}, {"id": "X.4", "wave": "TL", "state": "open", "gate": ""},
             {"id": "X.5", "wave": "W1", "state": "open", "gate": "X.6"}, {"id": "X.6", "wave": "W3", "state": "done", "gate": ""}]
    expect("a row waiting on a later wave is refused, and only that one",
           [x[0] for x in wave_order_problems(_rows, _wv)] == ["X.1"])
    _fl = [{"id": "PR.P01", "wave": "W1", "owner": "agent", "state": "open", "gate": "", "seq": "1", "item": "Prepare W1"},
           {"id": "X.1", "wave": "W1", "owner": "camden", "state": "open", "gate": "PR.P01", "seq": "2", "item": "a"},
           {"id": "X.2", "wave": "W1", "owner": "camden", "state": "open", "gate": "X.1", "seq": "3", "item": "b"},
           {"id": "PR.AB1", "wave": "W1", "owner": "agent", "state": "open", "gate": "X.2", "seq": "4", "item": "Fold W1"},
           {"id": "PR.P02", "wave": "W2", "owner": "agent", "state": "open", "gate": "PR.AB1", "seq": "5", "item": "Prepare W2"},
           {"id": "X.3", "wave": "W2", "owner": "camden", "state": "open", "gate": "PR.P02", "seq": "6", "item": "c"}]
    expect("a Process that flows - prepared, folded, in order - has no flow problem", flow_problems(_fl, _wv) == [])
    _bad = [dict(r) for r in _fl]
    _bad[2]["seq"] = "0.5"; _bad[5]["gate"] = ""; _bad[3]["gate"] = "X.1"; _bad[4]["gate"] = ""
    _msgs = flow_problems(_bad, _wv)
    expect("a row ahead of its gate in the working order is refused", any(m.startswith("X.2: seq") for m in _msgs))
    expect("his row not behind its wave's preparation is refused", any(m.startswith("X.3: his row") for m in _msgs))
    expect("a fold not waiting on its wave's rows is refused", any(m.startswith("PR.AB1: the fold") for m in _msgs))
    expect("a preparation not waiting on the fold before it is refused", any(m.startswith("PR.P02: the preparation") for m in _msgs))

    ok = mk([("A1", "A2", "open"), ("A2", "", "done")])
    expect("an empty gate is met", gate_state("", A, ok)[0])
    expect("a done work row opens its gate", gate_state("A2", A, ok)[0])
    expect("an open work row holds its gate shut", gate_state("A1", A, ok)[0], want=False)
    expect("a standing decision opens its gate", gate_state("D-900", A, ok)[0])
    expect("a superseded decision does not", gate_state("D-901", A, ok)[0], want=False)
    expect("a block that became a decision opens its gate", gate_state("00.91", A, ok)[0])
    expect("an open block does not", gate_state("00.90", A, ok)[0], want=False)
    expect("a block that never existed is refused", gate_state("00.94", A, ok)[2])

    many, why = rows_from_file("id|item\nSP-1|a\n\n// a note\nSP-2|b|c\n", "|", {})
    expect("add --rows refuses a row with the wrong number of fields", why and not many)
    many, why = rows_from_file("id|item\nSP-1| a \n\nSP-2|b\n", "|", {"source": "S-1"})
    expect("add --rows reads every row and puts the command line's pairs on each",
           not why and many == [{"source": "S-1", "id": "SP-1", "item": "a"},
                                {"source": "S-1", "id": "SP-2", "item": "b"}])
    expect("add --rows refuses a file with no rows", rows_from_file("id|item\n", "|", {})[1])
    expect("the phase reached opens its gate", gate_state("phase:PLANNING", A, ok)[0])
    expect("a later phase does not", gate_state("phase:BUILDING", A, ok)[0], want=False)
    expect("several references, one unmet, stays shut", gate_state("D-900 A1", A, ok)[0], want=False)
    expect("several references, all met, opens", gate_state("D-900 A2 00.91", A, ok)[0])

    expect("a project block id is a block id", BLOCK_ID_RE.match("00.18"))
    expect("a car block id is a block id", BLOCK_ID_RE.match("CAR.01"))
    expect("a one-digit number is not a block id", BLOCK_ID_RE.match("13.8"), want=False)
    expect("an old BLK- id is not a block id", BLOCK_ID_RE.match("BLK-020"), want=False)
    expect("an old BLK- id in a gate is refused", gate_state("BLK-020", A, ok)[2])
    expect("a project's prefix is its directory number",
           block_prefix(ROOT / "02-PROJECTS" / "07-paint") == "07")
    expect("00-CAR does not share 00 with a project", block_prefix(ROOT / "00-CAR") == "CAR")
    expect("a numbered folder outside 02-PROJECTS owns no prefix",
           block_prefix(ROOT / "99-ARCHIVE" / "03-old"), want=False)

    # --- blocks: the options every answer button comes from ---
    expect("options one per line parse", parse_options("(a) one\n(b) two") == [("a", "one"), ("b", "two")])
    expect("options written as a list still parse", parse_options("- (a) one\n- (b) two") == [("a", "one"), ("b", "two")])
    expect("an option without its letter is refused", parse_options("(a) one\ntwo") is None)
    expect("the recommended option is found", recommended_letter("(b), unless it rains; (a) otherwise", "ab") == "b")
    expect("a recommendation naming no option names none", recommended_letter("Yes, if it fits", "ab") == "")

    # --- his answers: written exactly, one file each, never merged ---
    words = 'Line one, with "quotes", commas; and a → arrow\n\nLine three — ñ 12 µF\n'
    iid, body = inbox_entry("00.29", "phone", "block", "a", words, "points", "2026-09-24T21:05:00-06:00")
    hdr, rows = read_csv_text(body)
    expect("an answer's id is its target and device", iid == "00.29~phone")
    expect("an answer's words survive the file byte for byte", rows and dict(zip(hdr, rows[0]))["text"] == words)
    expect("an answer file holds exactly one row under the inbox header",
           len(rows) == 1 and tuple(hdr) == INBOX_COLUMNS)
    for bad, label in ((("", "phone", "block", "a"), "an empty target is refused"),
                       (("00.29", "laptop", "block", "a"), "an unknown device is refused"),
                       (("00.29", "phone", "block", "", "  "), "an answer with no choice and no words is refused"),
                       (("../x", "phone", "block", "a"), "a target that is a path is refused")):
        try:
            inbox_entry(*bad)
            expect(label, False)
        except ValueError:
            expect(label, True)
    expect("a pick is answered yes, no or question", check_choice("pick", {}, "maybe"))
    expect("a choice row takes one of its choices", check_choice("work", {"reply": "choice", "choices": "a|b"}, "c"))
    expect("a value row takes any value", check_choice("work", {"reply": "value"}, "55.2") is None)

    expect("col+= adds to a cell after ' · ' and keeps what it had", appended({"note": "first"}, {"note": "second"}) == {"note": "first · second"})
    expect("col+= on an empty cell is just the new text", appended({"note": ""}, {"note": "only"}) == {"note": "only"})

    import tempfile
    with tempfile.TemporaryDirectory() as td:
        area = Path(td) / "02-PROJECTS" / "07-test"
        (area / "data").mkdir(parents=True)
        hdr = list(INBOX_COLUMNS)
        r1 = dict(zip(hdr, read_csv_text(body)[1][0]))
        r2 = dict(r1, id="00.30~desktop", target="00.30", device="desktop")
        write_table(area, "inbox", hdr, [r1, r2])
        back = {r["id"]: r for r in read_table(area, "inbox")[1]}
        expect("a folder table writes one file per row", len(folder_files(area, "inbox")) == 2)
        expect("a folder table reads back exactly", back.get("00.29~phone", {}).get("text") == words)
        write_table(area, "inbox", hdr, [r2])
        expect("deleting a row removes only its file",
               [f.name for f in folder_files(area, "inbox")] == ["00.30~desktop.csv"])

    # --- the Manual (D-417): what is held back, what is due, where the odometer stands ---
    # --- his rows carry a brief and steps (D-533) ---
    _w = [{"id": "E1", "owner": "camden", "state": "open"}, {"id": "E2", "owner": "camden", "state": "open"},
          {"id": "E3", "owner": "camden", "state": "done"}, {"id": "Y1", "owner": "agent", "state": "open"},
          {"id": "E4", "owner": "camden", "state": "open"}]
    expect("an open row of his without a brief or steps is named; done rows and the agent's are not",
           briefs_missing(_w, [{"id": "E1"}, {"id": "E4"}], [{"work": "E1"}]) == [("E2", "a brief and steps"), ("E4", "steps")])
    expect("a spec for this car is shown", manual_hold("specs", {"item": "Gap", "confidence": "primary"}) == "shown")
    expect("a value marked confirm is held", manual_hold("parts", {"name": "Pump", "note": "draw 5 A - confirm"}) == "confirm")
    expect("'confirmed' is not the confirm marker", manual_hold("issues", {"issue": "Blower", "status": "Confirmed dead"}) == "shown")
    expect("confirm in a column the Manual never shows holds nothing",
           manual_hold("issues", {"issue": "Blower", "status": "dead", "impact": "confirm later"}) == "shown")
    expect("an unverified spec is held", manual_hold("specs", {"item": "Offset", "confidence": "unverified"}) == "unverified")
    expect("another year's figure is held", manual_hold("specs", {"item": "x", "applies": "other-car"}) == "other-car")
    expect("a replaced part's spec is gone, not held", manual_hold("specs", {"item": "Choke", "applies": "replaced"}) == "gone")
    expect("a part's terminals are listed in label order with their checked day",
           [(r["terminal"], r["checked"]) for r in manual_terminals(
               [{"part": "P1", "terminal": "B", "function": "out", "checked": "2026-10-01"}, {"part": "P2", "terminal": "A"},
                {"part": "P1", "terminal": "A"}], "P1")] == [("A", ""), ("B", "2026-10-01")])
    svc = [{"id": "SV1", "date": "2026-07", "mileage": "150000", "items": "oil brake_fluid"},
           {"id": "SV0", "date": "2025-09", "mileage": "", "items": "oil"}]
    odo = odometer_now([{"id": "odo-1", "date": "2026-09-20", "odometer": "157200", "kind": "set"}], svc, [])
    expect("the odometer is the newest reading", odo["miles"] == 157200 and odo["source"] == "set")
    expect("with no drives the odometer is the newest service reading",
           odometer_now([], svc, [{"key": "mileage", "value": "1"}])["miles"] == 150000)
    expect("with no reading at all it falls back to vehicle.mileage",
           odometer_now([], [], [{"key": "mileage", "value": "153000"}])["source"] == "vehicle")
    today_d = datetime.date(2026, 9, 24)
    oil = {"id": "oil", "every_miles": "7500", "every_months": "7.5"}
    expect("an interval is due from the newest visit that did it",
           interval_due(oil, svc, {"miles": 150100}, today_d)["last"]["service"] == "SV1")
    expect("under 1000 miles left is soon", interval_due(oil, svc, {"miles": 156800}, today_d)["status"] == "soon")
    expect("past the miles is overdue", interval_due(oil, svc, {"miles": 157600}, today_d)["status"] == "overdue")
    expect("past the months is overdue, whatever the miles",
           interval_due(oil, svc, {"miles": 150100}, datetime.date(2027, 3, 1))["status"] == "overdue")
    expect("an interval no visit has done is never",
           interval_due({"id": "atf", "every_miles": "30000"}, svc, {"miles": 1}, today_d)["status"] == "never")
    expect("an interval with no period is each", interval_due({"id": "premix"}, svc, {"miles": 1}, today_d)["status"] == "each")
    expect("a drive target is recognised", DRIVE_TARGET_RE.match("odo-20260924T221500"))
    expect("a drive with no reading is refused", check_choice("drive", {}, ""))
    expect("a reading that is not whole miles is refused", check_choice("drive", {}, "157,200"))
    expect("a whole-mile reading is taken", check_choice("drive", {}, "157200") is None)
    words = 'He said "this torque looks wrong", then µ ✓\nsecond line'
    nid, body = inbox_entry("note-20260925T120000", "desktop", "note", "", words,
                            "where: #/manual/specs\nselected: Wheel nut torque")
    back = list(csv.DictReader(io.StringIO(body)))[0]
    expect("a note keeps his words byte for byte", back["text"] == words and back["kind"] == "note")
    expect("a note's target is recognised", NOTE_TARGET_RE.match(nid.split("~")[0]))
    expect("a note is never waiting to be applied",
           waiting([{"kind": "note"}, {"kind": "block"}]) == [{"kind": "block"}])
    try:
        inbox_entry("note-20260925T120000", "phone", "note", "", "   ")
        expect("an empty note is refused", False)
    except ValueError:
        expect("an empty note is refused", True)

    expect("an ISO date parses", days_since("2026-09-01") is not None)
    expect("a non-date does not", days_since("soon") is None)
    expect("a date and time is a datetime", not bad_value("datetime", "2026-09-24T21:05:00-06:00"))
    # a saved place (D-520, Y29): six numbers, the car's frame
    expect("a place of six numbers is taken", not bad_value("place", "-310.5 1200 640 90 0 -5"))
    expect("a place of three numbers is refused", bad_value("place", "-310.5 1200 640"))
    expect("a place with a word in it is refused", bad_value("place", "-310 1200 640 90 0 left"))
    expect("a place that is not finite is refused", bad_value("place", "nan 1200 640 90 0 0"))
    expect("a place answer checks its numbers", check_choice("place", {}, "1 2 3"))
    expect("a good place answer is taken", check_choice("place", {}, "1 2 3 0 0 90") is None)

    # --- the checker itself, on a scratch tree (plan P23): one refusal per class ---
    # Until now every gate test used a hand-built index and check_area had no test at all,
    # so a regression that stopped `check` refusing (or made it refuse a clean record and
    # block every commit) was invisible until the live record hit it (R7).
    def csvtext(hdr, rows):
        return csv_text(hdr, [dict(zip(hdr, r)) for r in rows])

    def fixture(td):
        root = Path(td)
        (root / "99-ARCHIVE").mkdir()
        for name in ("00-CAR", "02-PROJECTS/01-one", "02-PROJECTS/02-two"):
            d = root / name / "data"
            d.mkdir(parents=True)
            (d / "inbox").mkdir()
            (d / "_project.csv").write_text(csvtext(["key", "value"], [["name", name], ["phase", "PLANNING" if "PROJECTS" in name else "PERMANENT"]]), encoding="utf-8")
            (d / "_tables.csv").write_text(csvtext(["table", "purpose"], [[t, t] for t in ("work", "blocks", "decisions", "inbox", "retired", "log")]), encoding="utf-8")
            sch = [["work", "id", "key", "yes", "", ""], ["work", "item", "text", "no", "", ""], ["work", "owner", "enum(agent|camden)", "no", "", ""],
                   ["work", "state", "enum(blocked|done|dropped|open)", "no", "", ""], ["work", "gate", "str", "no", "", ""], ["work", "note", "text", "no", "", ""],
                   ["work", "reply", "enum(check|choice|value)", "no", "", ""], ["work", "choices", "str", "no", "", ""], ["work", "unit", "str", "no", "", ""],
                   ["work", "due", "date", "no", "", ""], ["work", "part", "str", "no", "00-CAR:parts", ""],
                   ["work", "later", "date", "no", "", ""], ["work", "seq", "int", "no", "", ""]]
            sch += [["blocks", c, "text" if c not in ("id", "opened") else ("key" if c == "id" else "date"), "yes", "", ""] for c in TOOL_COLUMNS["blocks"]]
            sch += [["decisions", c, "key" if c == "id" else "enum(inherited|standing|superseded|withdrawn)" if c == "status" else "text", "yes" if c == "id" else "no", "", ""] for c in TOOL_COLUMNS["decisions"]]
            sch += [["inbox", c, "key" if c == "id" else "enum(" + "|".join(sorted(INBOX_KIND)) + ")" if c == "kind" else "enum(desktop|phone)" if c == "device" else "text", "yes" if c in ("id", "target", "kind", "device", "at") else "no", "", ""] for c in TOOL_COLUMNS["inbox"]]
            sch += [["retired", "term", "key", "yes", "", ""], ["retired", "retired_by", "str", "no", "", ""], ["retired", "note", "str", "no", "", ""],
                    ["log", "id", "key", "yes", "", ""], ["log", "date", "date", "no", "", ""], ["log", "workflow", VOCAB[("log", "workflow")], "no", "", ""], ["log", "ids", "str", "no", "", ""], ["log", "summary", "text", "no", "", ""]]
            if name == "00-CAR":
                (d / "_tables.csv").write_text(csvtext(["table", "purpose"], [[t, t] for t in ("work", "blocks", "decisions", "inbox", "retired", "log", "parts")]), encoding="utf-8")
                sch += [["parts", "id", "key", "yes", "", ""], ["parts", "name", "str", "no", "", ""]]
                (d / "parts.csv").write_text(csvtext(["id", "name"], [["PT001", "Pump"]]), encoding="utf-8")
            (d / "_schema.csv").write_text(csvtext(["table", "column", "type", "required", "ref", "note"], sch), encoding="utf-8")
            (d / "work.csv").write_text(csvtext(["id", "item", "owner", "state", "gate", "note", "reply", "choices", "unit", "due", "part", "later", "seq"],
                                                 [["A1", "first", "agent", "done", "", "", "", "", "", "", "", "", ""], ["A2", "second", "agent", "open", "A1", "", "", "", "", "", "PT001", "", ""]]), encoding="utf-8")
            (d / "blocks.csv").write_text(csvtext(list(TOOL_COLUMNS["blocks"]), []), encoding="utf-8")
            (d / "decisions.csv").write_text(csvtext(list(TOOL_COLUMNS["decisions"]),
                                                      [["D-001", "s", "one", "2026-09-01", "standing", "", "", "", "", "**Decision.** one"]]), encoding="utf-8")
            (d / "retired.csv").write_text(csvtext(["term", "retired_by", "note"], []), encoding="utf-8")
            (d / "log.csv").write_text(csvtext(["id", "date", "workflow", "ids", "summary"], []), encoding="utf-8")
        return root

    def refusals(_unused, mutate=None):
        # A fresh fixture per case, so one case's damage never leaks into the next.
        with tempfile.TemporaryDirectory() as td2:
            root = fixture(td2)
            old = _use_tree(root)
            try:
                if mutate:
                    mutate(root)
                return run_check()
            finally:
                _use_tree(old)

    def names(problems, *words):
        return [x for x in problems if all(w in x for w in words)]

    def edit(rel_path, fn):
        def m(root):
            p = root / rel_path
            p.write_text(fn(p.read_text(encoding="utf-8")), encoding="utf-8")
        return m

    with tempfile.TemporaryDirectory() as td:
        root = fixture(td)
        expect("a clean fixture record is valid", refusals(root) == [])
        one = "02-PROJECTS/01-one/data/"
        expect("an undeclared table is refused",
               names(refusals(root, lambda r: (r / one / "stray.csv").write_text("id\nx\n")), "not declared"))
        expect("a missing declared column is refused",
               names(refusals(root, edit(one + "work.csv", lambda s: s.replace("id,item,", "id,thing,"))), "missing declared column"))
        expect("a bad enum value is refused",
               names(refusals(root, edit(one + "work.csv", lambda s: s.replace("agent,done", "robot,done"))), "owner="))
        expect("a bad date is refused",
               names(refusals(root, edit(one + "work.csv", lambda s: s.replace("A1,first,agent,done,,,,,,,", "A1,first,agent,done,,,,,,2026-13-45,"))), "due="))
        expect("a duplicate key is refused",
               names(refusals(root, edit(one + "work.csv", lambda s: s + "A1,again,agent,open,,,,,,,\n")), "duplicate key"))
        expect("an empty key is refused",
               names(refusals(root, edit(one + "work.csv", lambda s: s + ",noid,agent,open,,,,,,,\n")), "key column"))
        expect("a dangling cross-area ref is refused",
               names(refusals(root, edit(one + "work.csv", lambda s: s.replace(",PT001", ",PT999"))), "not a key in 00-CAR:parts"))
        expect("a gate to nothing is refused",
               names(refusals(root, edit(one + "work.csv", lambda s: s.replace("open,A1,", "open,A9,"))), "gate"))
        expect("a dependency ring is refused",
               names(refusals(root, edit(one + "work.csv", lambda s: s.replace("agent,done,,", "agent,open,A2,"))), "ring"))
        expect("extra cells beyond the header are refused",
               names(refusals(root, edit(one + "work.csv", lambda s: s + "A3,x,agent,open,,,,,,,,,,EXTRA\n")), "cells under"))
        expect("a table with no purpose is refused",
               names(refusals(root, edit(one + "_tables.csv", lambda s: s.replace("work,work", "work,"))), "no purpose"))
        expect("a value row with no unit is refused",
               names(refusals(root, edit(one + "work.csv", lambda s: s.replace("A2,second,agent,open,A1,,,,", "A2,second,agent,open,A1,,value,,"))), "unit is empty"))
        expect("a work table without later and seq is refused",
               names(refusals(root, edit(one + "_schema.csv", lambda s: s.replace("work,later,date,no,,\n", ""))), "must declare 'later'"))
        expect("a log workflow outside the tool's vocabulary is refused",
               names(refusals(root, edit(one + "_schema.csv", lambda s: s.replace(VOCAB[("log", "workflow")], "str"))), "log.workflow"))
        expect("a standing decision with a stub body is refused",
               names(refusals(root, edit(one + "decisions.csv", lambda s: s.replace("**Decision.** one", DECISION_STUB.replace("\n", " ")))), "stub"))
        expect("a closes token that is prose is refused",
               names(refusals(root, edit(one + "decisions.csv", lambda s: s.replace("standing,,,,,**Decision", "standing,,,the block,,**Decision"))), "closes has"))
        expect("a block closed by a standing decision but still present is refused",
               names(refusals(root, lambda r: ((r / one / "blocks.csv").write_text(csvtext(list(TOOL_COLUMNS["blocks"]), [["01.01", "t", "2026-09-01", "ask?", "why", "(a) x\n(b) y", "(a), unless", "stops"]])),
                                              (r / one / "decisions.csv").write_text(csvtext(list(TOOL_COLUMNS["decisions"]), [["D-001", "s", "one", "2026-09-01", "standing", "", "", "01.01", "", "**Decision.** one"]])))), "delete the block"))
        expect("a block whose recommend names no option is refused",
               names(refusals(root, lambda r: (r / one / "blocks.csv").write_text(csvtext(list(TOOL_COLUMNS["blocks"]), [["01.02", "t", "2026-09-01", "ask?", "why", "(a) x\n(b) y", "yes if it fits", "stops"]]))), "recommend must name"))
        expect("an inbox file whose id is not target~device is refused",
               names(refusals(root, lambda r: (r / one / "inbox" / "A2~phone.csv").write_text(csvtext(list(INBOX_COLUMNS), [["A2~desktop", "A2", "work", "done", "", "", "desktop", "2026-09-01T10:00"]]))), "inbox"))
        expect("a duplicate _project key is refused",
               names(refusals(root, edit(one + "_project.csv", lambda s: s + "phase,BUILDING\n")), "_project", "duplicate"))
        expect("a ref to a non-key column is refused",
               names(refusals(root, edit(one + "_schema.csv", lambda s: s.replace("00-CAR:parts,", "00-CAR:parts.name,"))), "only the key column"))
        expect("an unknown declared type is refused once, not per row",
               len(names(refusals(root, edit(one + "_schema.csv", lambda s: s.replace("work,item,text,", "work,item,words,"))), "unknown type")) == 1)
        expect("an inherited decision nobody owns is refused",
               names(refusals(root, edit(one + "decisions.csv", lambda s: s + 'D-777,s,ghost,2026-09-01,inherited,,,,,\n')), "inherited", "no area"))
        # ids derive from everywhere they were ever used
        old = _use_tree(root)
        try:
            (root / one / "decisions.csv").write_text(csvtext(list(TOOL_COLUMNS["decisions"]), [["D-001", "s", "one", "2026-09-01", "standing", "", "", "01.03", "", "**Decision.** one"]]), encoding="utf-8")
            (root / one / "retired.csv").write_text(csvtext(["term", "retired_by", "note"], [["01.05", "01.06", "x"]]), encoding="utf-8")
            (root / "99-ARCHIVE" / "old").mkdir()
            (root / "99-ARCHIVE" / "old" / "DECISIONS.md").write_text("# Decisions\n\n**D-120 — old ruling**\n", encoding="utf-8")
            _use_tree(root)
            expect("the next block id is one past every closes and retired id", next_block_id("01") == "01.06")
            rp = retired_pattern("01.11")
            # Y158: a live row citing a dropped part refuses; history and rows not yet taken do not
            dt = {"parts": (["id", "item", "status"], [["P001", "a", "dropped"], ["P002", "b", "cart"]]),
                  "cables": (["id", "note"], [["C1", "fed by P001 here"], ["C2", "was P001 before"],
                                              ["C3", "on P001, dropped since"], ["C4", "P002 only"], ["C5", "P0012"]]),
                  "briefs": (["id", "know"], [["E1", "needs P001"], ["R1", "needs P001"], ["X1", "needs P001"]]),
                  "work": (["id", "item", "note"], [["E1", "remove P001", "P001"]]),
                  "picks": (["id", "part", "verdict"], [["PK1", "P001", "withdrawn"], ["PK2", "P001", "accepted"]])}
            dref, dlist = dropped_part_cites(dt, closed={"X1"}, ready={"R1"})
            dkeys = {(t, k) for t, _, k, _ in dref}
            expect("a live row citing a dropped part is refused", ("cables", "C1") in dkeys)
            expect("an accepted pick of a dropped part is refused", ("picks", "PK2") in dkeys)
            expect("a READY row's brief citing a dropped part is refused", ("briefs", "R1") in dkeys)
            expect("history ('was', ', dropped') and other ids are not refused",
                   not dkeys & {("cables", "C2"), ("cables", "C3"), ("cables", "C4"), ("cables", "C5")})
            expect("a closed row's brief, a withdrawn pick and work's item / note are not refused",
                   not dkeys & {("briefs", "X1"), ("picks", "PK1"), ("work", "E1")})
            expect("a brief of a row not yet READY is listed, not refused",
                   [(t, k) for t, _, k, _ in dlist] == [("briefs", "E1")])
            expect("a retired term that ends a sentence is caught", bool(rp.search("see block 01.11.")) and bool(rp.search("(see 01.11.) x")) and bool(rp.search("closed by 01.11. Next")))
            expect("a retired term inside a longer dotted number or word stays silent",
                   not any(rp.search(x) for x in ("01.11.3", "01.110", "201.11", "x.01.11", "01.11x")))
            expect("a retired term in plain prose is still caught", all(rp.search(x) for x in ("block 01.11", "block 01.11, ok", "(01.11)", "01.11")))
            expect("the next decision id is one past the tree and the archive's pages", next_decision_id() == "D-121")
            expect("a v2 DECISIONS.md page resolves a cite", "D-120" in archived_decision_ids())
            # a project merged into another (D-570): its blocks' closing decisions move with it
            (root / one / "decisions.csv").write_text(csvtext(list(TOOL_COLUMNS["decisions"]), [["D-001", "s", "one", "2026-10-14", "standing", "", "", "07.02", "", "**Decision.** one"]]), encoding="utf-8")
            expect("a block of another prefix, closed here, does not open a gate here",
                   not gate_ref_state("07.02", "01-one", tree_index(fresh=True))[0])
            (root / one / "_project.csv").write_text(csvtext(["key", "value"], [["name", "01-one"], ["phase", "PLANNING"], ["inherits_blocks", "07"]]), encoding="utf-8")
            expect("a merged project's block, closed by the project it merged into, opens the gate (D-570)",
                   gate_ref_state("07.02", "01-one", tree_index(fresh=True))[0] and prefix_areas().get("07", Path()).name == "01-one")
            (root / one / "_project.csv").write_text(csvtext(["key", "value"], [["name", "01-one"], ["phase", "PLANNING"], ["inherits_blocks", "07 02"]]), encoding="utf-8")
            expect("an inherited prefix never takes the block ids of the area that owns it now (D-572)",
                   prefix_areas().get("02", Path()).name == "02-two" and prefix_areas().get("07", Path()).name == "01-one")
            (root / one / "work.csv").write_text(csvtext(["id", "item", "owner", "state", "gate", "note", "reply", "choices", "unit", "due", "part"],
                                                          [["A10", "ten", "agent", "open", "", "", "", "", "", "", ""], ["A2", "two", "agent", "open", "", "", "", "", "", "", ""]]), encoding="utf-8")
            tree_index(fresh=True)
            expect("READY is in natural order (A2 before A10)", [w for w, _, _ in ready_report("01-one")[0]] == ["A2", "A10"])
            # his words: newline kinds survive the file
            iid, body = inbox_entry("A2", "phone", "work", "", "one\r\ntwo\rthree\n", "", "2026-09-24T21:05:00-06:00")
            f = root / one / "inbox" / f"{iid}.csv"
            write_atomic(f, body)
            back = dict(zip(*[read_csv_rows(f)[0], read_csv_rows(f)[1][0]]))
            expect("\\r and \\r\\n in his words survive the file byte for byte", back["text"] == "one\r\ntwo\rthree\n")
            bad = root / one / "inbox" / "A2~desktop.csv"
            bad.write_bytes(b"id,target,kind,choice,text,context,device,at\nA2~desktop,A2,work,done,caf\xe9,,desktop,2026-09-01T10:00\n")
            try:
                read_table(root / "02-PROJECTS" / "01-one", "inbox")
                expect("a byte that is not UTF-8 is a refusal naming the file", False)
            except RecordFileError as e:
                expect("a byte that is not UTF-8 is a refusal naming the file", "A2~desktop" in str(e))
            bad.unlink()
            chain = [[f"C{i}", "c", "agent", "open", f"C{i+1}" if i < 1500 else "", "", "", "", "", "", ""] for i in range(1501)]
            (root / one / "work.csv").write_text(csvtext(["id", "item", "owner", "state", "gate", "note", "reply", "choices", "unit", "due", "part"], chain), encoding="utf-8")
            expect("a 1,500-row gate chain does not overflow the cycle walk", gate_cycles(tree_index(fresh=True)) == [])
        finally:
            _use_tree(old)

    # --- the electrical checks (Y1, R7): a tiny harness in memory, one planted fault per check ---
    def harness(**over):
        rows = {
            "awg": [{"awg": "16", "ohm_per_kft": "4.016", "amp_air": "22", "amp_bundle": "13"},
                    {"awg": "14", "ohm_per_kft": "2.525", "amp_air": "32", "amp_bundle": "19"},
                    {"awg": "12", "ohm_per_kft": "1.588", "amp_air": "41", "amp_bundle": "25"},
                    {"awg": "10", "ohm_per_kft": "0.9989", "amp_air": "55", "amp_bundle": "33"}],
            "params": [{"key": "vdrop_max_v", "value": "0.5"}, {"key": "pmu_total_a", "value": "170"}],
            "pins": [{"ch": "O1", "type": "output", "state": "LIVE", "awg": "12", "est_a": "9", "enable_a": "25",
                      "hw_max_a": "25", "peak_a": "120", "inrush_x": "7"},
                     {"ch": "O6", "type": "output", "state": "LIVE", "awg": "14", "est_a": "4", "enable_a": "7.5",
                      "hw_max_a": "15", "peak_a": "120", "inrush_x": "10"}],
            "fuses": [{"id": "Class-T", "rating": "150 A", "state": "LIVE"}, {"id": "F12", "rating": "5 A", "state": "LIVE"}],
            "relays": [{"id": "K1", "state": "LIVE", "c86": "O1", "c85": "L3-S1 10", "c30": "O1 splice (12 AWG)", "c87": "L2-P 3"}],
            "housings": [{"code": "L2-P", "leg": "L2 Front", "leg_side": "DTP06-4S", "box_side": "DTP04-4P", "where": "Dash post"},
                         {"code": "L2-M", "leg": "L2 Front", "leg_side": "DT06-8S", "box_side": "DT04-8P", "where": "Dash post"},
                         {"code": "DP-ICU-A", "leg": "Drop", "leg_side": "DT06-6S", "box_side": "DT13-06PA", "where": "ICU wall"}],
            "series": [{"id": "DTP", "wire": "10–14 AWG seal", "rated": "25 A"}, {"id": "DT", "wire": "14–20 AWG seal", "rated": "13 A"}],
            "routes": [{"id": "RT07", "ft": "", "model_ft": "15"}],
            "devices": [{"id": "DV10", "terminals": "RL → L2-P 1 splice", "route": "RT07"},
                        {"id": "DV11", "terminals": "WR → L2-P 3", "route": "RT07"},
                        {"id": "DV19", "terminals": "common → F12 → L2-M 7", "route": ""}],
            "grounds": [{"id": "G05", "zone": "L2", "kind": "stud", "awg": "10"}],
            "loads": [{"id": "LD01", "ch": "O1"}],
            "backbone": [], "cables": [],
            "colours": [{"id": "RED", "gauges": "12 · 14 · 16"}, {"id": "ORN", "gauges": "14"}],
            "cavities": [{"id": "L2-P 1", "housing": "L2-P", "src": "O1", "awg": "12", "colour": "RED", "state": "LIVE", "route": ""},
                         {"id": "L2-P 3", "housing": "L2-P", "src": "K1 87", "awg": "12", "colour": "RED", "state": "LIVE", "route": ""},
                         {"id": "L2-M 7", "housing": "L2-M", "src": "O6", "awg": "16", "colour": "RED", "state": "LIVE", "route": "RT07"},
                         {"id": "DP-ICU-A 1", "housing": "DP-ICU-A", "src": "O6", "awg": "16", "colour": "RED", "state": "LIVE", "route": ""}],
            "node_conductors": [{"id": "N08", "src": "PMU pin 38 (O1)", "dst": "Receptacle L2-P 1", "awg": "12", "colour": "RED"},
                                {"id": "N54", "src": "PMU pin 11 (O6)", "dst": "Receptacle L2-M 7", "awg": "14", "colour": "ORN"}],
        }
        for t, extra in over.items():
            rows[t] = extra(rows[t]) if callable(extra) else extra
        return rows

    def cav(rows_fn):
        return lambda c: [rows_fn(x) for x in c]

    earea = ROOT / "02-PROJECTS" / "02-electrical"

    def efind(rows, needle):
        probs, waits = check_electrical(earea, rows=rows)
        return [x for x in probs if needle in x], [x for x in waits if needle in x]

    expect("a sound harness raises nothing", check_electrical(earea, rows=harness()) == ([], []))
    expect("a wire thinner than its protection is refused",
           efind(harness(cavities=cav(lambda x: dict(x, awg="16") if x["id"] == "L2-P 1" else x)), "L2-P 1")[0])
    expect("a relay contact's feed is followed back to the soft fuse",
           efind(harness(cavities=cav(lambda x: dict(x, awg="16") if x["id"] == "L2-P 3" else x)), "L2-P 3")[0])
    pr, wt = efind(harness(cavities=cav(lambda x: dict(x, awg="16", hold="01.23") if x["id"] == "L2-P 1" else x)), "L2-P 1")
    expect("a held finding waits instead of refusing", not pr and wt)
    # E11 (Y165): a heavy cable against the fuse that protects it
    expect("a cable within its fuse raises nothing",
           not efind(harness(cables=[{"id": "C03", "awg": "10", "fuse": "F12"}]), "C03")[0])
    expect("a cable thinner than its fuse is refused",
           efind(harness(cables=[{"id": "C03", "awg": "10", "fuse": "Class-T"}]), "C03")[0])
    expect("a cable's own rated ampacity outranks the awg table",
           not efind(harness(cables=[{"id": "C03", "awg": "10", "fuse": "Class-T", "ampacity": "160"}]), "C03")[0])
    expect("a soft fuse above the pin's hardware maximum is refused",
           efind(harness(pins=lambda p: [dict(x, enable_a="30") if x["ch"] == "O1" else x for x in p]), "pins:O1")[0])
    expect("inrush past the pin's peak is refused",
           efind(harness(pins=lambda p: [dict(x, inrush_x="20") if x["ch"] == "O1" else x for x in p]), "inrush")[0])
    expect("a voltage drop past the ceiling is refused",
           efind(harness(routes=[{"id": "RT07", "ft": "60", "model_ft": ""}]), "V drop")[0])
    expect("a star stud too thin for its leg is refused",
           efind(harness(grounds=[{"id": "G05", "zone": "L2", "kind": "stud", "awg": "16"}],
                         pins=lambda p: [dict(x, est_a="20", inrush_x="1") if x["ch"] == "O1" else x for x in p]), "grounds:G05")[0])
    expect("a contact behind more than its series rating is refused",
           efind(harness(cavities=cav(lambda x: dict(x, src="O1", awg="14") if x["id"] == "L2-M 7" else x), node_conductors=[]), "DT size-16")[0])
    # a mixed-contact circular (D-612): each cavity is rated by its own contact size
    hd = dict(housings=lambda h: h + [{"code": "L2-F1", "leg": "L2 Front", "series": "HD", "where": "PMU box"}],
              series=lambda s: s + [{"id": "HD12", "wire": "10–14 AWG seal", "rated": "25 A"},
                                    {"id": "HD20", "wire": "16–20 AWG seal", "rated": "7.5 A"}])
    expect("a size-12 cavity of a circular carries its 25 A",
           efind(harness(**hd, cavities=cav(lambda x: dict(x, housing="L2-F1", contact="12") if x["id"] == "L2-P 1" else x)), "HD12")[0] == [])
    expect("a size-20 cavity of the same circular behind 25 A is refused",
           efind(harness(**hd, cavities=cav(lambda x: dict(x, housing="L2-F1", contact="20") if x["id"] == "L2-P 1" else x)), "HD20 size-20")[0])
    expect("a live output nothing names is refused",
           efind(harness(pins=lambda p: p + [{"ch": "O9", "type": "output", "state": "LIVE", "awg": "14", "est_a": "1",
                                              "enable_a": "7", "hw_max_a": "15", "peak_a": "120", "inrush_x": "1"}]), "pins:O9")[0])
    expect("a live fuse nothing names is refused",
           efind(harness(devices=lambda d: [x for x in d if x["id"] != "DV19"]), "fuses:F12")[0])
    expect("a fuse named in a device's terminals is found", efind(harness(), "fuses:F12")[0] == [])
    expect("a relay with an empty contact is refused",
           efind(harness(relays=[{"id": "K1", "state": "LIVE", "c86": "O1", "c85": "", "c30": "O1 splice", "c87": "L2-P 3"}]), "relays:K1")[0])
    expect("a load on a channel that is not a pin is refused", efind(harness(loads=[{"id": "LD01", "ch": "O99"}]), "loads:LD01")[0])
    expect("a post cavity with no run is refused",
           efind(harness(cavities=cav(lambda x: dict(x, route="") if x["id"] == "L2-M 7" else x),
                         devices=lambda d: [x for x in d if x["id"] != "DV19"]), "no run")[0])
    expect("a cavity whose src disagrees with its node conductor is refused",
           efind(harness(cavities=cav(lambda x: dict(x, src="O6") if x["id"] == "L2-P 1" else x)), "node feeds it")[0])
    expect("a wire outside the contact's seal range is refused",
           efind(harness(node_conductors=lambda n: [dict(x, awg="16") if x["id"] == "N08" else x for x in n]), "seal")[0])
    expect("a colour the gauge is not allowed is refused",
           efind(harness(node_conductors=lambda n: [dict(x, colour="ORN") if x["id"] == "N08" else x for x in n]), "colour")[0])

    # The reference's tables are 00-CAR's (D-519): the Manual reads a part's Mazda number from
    # 00-CAR catalogue, and the sources and circuits from 00-CAR; a circuit's file is read from
    # CIRCUITS_DIR, and one whose file is missing is left out.
    with tempfile.TemporaryDirectory() as td:
        root = fixture(td)
        d = root / "00-CAR" / "data"
        (d / "parts.csv").write_text(csvtext(["id", "name", "catalogue", "oem_no"],
                                             [["PT001", "Pump", "EC-1-1 EC-1-2", ""], ["PT002", "Valve", "EC-1-1", "N3A1-99"]]), encoding="utf-8")
        (d / "catalogue.csv").write_text(csvtext(["id", "part_no"], [["EC-1-1", ""], ["EC-1-2", "8851-13-350"]]), encoding="utf-8")
        (d / "sources.csv").write_text(csvtext(["id", "title", "url", "local_path"], [["S-001", "Wiring", "", ""]]), encoding="utf-8")
        (d / "circuits.csv").write_text(csvtext(["file", "title", "systems", "source", "note", "applies"],
                                                [["a.md", "Lamps", "SY-LAMP", "S-001", "", ""], ["gone.md", "Gone", "SY-LAMP", "", "", ""],
                                                 ["horn.md", "Horn", "SY-LAMP", "S-001", "", ""],
                                                 ["y83.md", "1983 differences", "SY-LAMP", "S-041", "", "other-car"]]), encoding="utf-8")
        (d / "circuit_paths.csv").write_text(csvtext(["id", "circuit", "n", "section", "kind", "ref", "what", "wire", "from", "to", "note"],
                                                     [["horn.002", "horn.md", "2", "Wires", "wire", "", "", "GW", "X-04", "F-16", ""],
                                                      ["horn.001", "horn.md", "1", "Devices", "device", "F-16", "Horn relay", "", "", "", ""],
                                                      ["y83.001", "y83.md", "1", "", "text", "", "", "", "", "", "differs"]]), encoding="utf-8")
        (root / CIRCUITS_DIR).mkdir(parents=True)
        (root / CIRCUITS_DIR / "a.md").write_text("# Lamps\n", encoding="utf-8")
        old = _use_tree(root)
        try:
            mv = manual_view("2026-10-13")
        finally:
            _use_tree(old)
        oem = {x["id"]: x.get("oem_no") for x in mv.get("parts", [])}
        expect("a part's Mazda number is read from 00-CAR catalogue, skipping a blank row",
               oem.get("PT001") == "8851-13-350")
        expect("a typed Mazda number is kept over the catalogue's", oem.get("PT002") == "N3A1-99")
        expect("the Manual's sources are 00-CAR's", list(mv.get("sources", {})) == ["S-001"])
        hb = next((c["body"] for c in mv.get("circuits", []) if c["file"] == "horn.md"), "")
        expect("a circuit with circuit_paths rows and no file is built from them, in order, empty columns left out (D-522)",
               hb.index("## Devices") < hb.index("## Wires") and "| F-16 | Horn relay |" in hb and "| GW | X-04 | F-16 |" in hb)
        expect("a circuit is read from 00-CAR with its file's text, a missing file left out",
               [(c["file"], c["body"]) for c in mv.get("circuits", []) if c["file"] != "horn.md"] == [("a.md", "# Lamps\n")])
        expect("another year's circuit (applies other-car) is held back from the Manual, not shown (06-intake P66)",
               "y83.md" not in [c["file"] for c in mv.get("circuits", [])]
               and any(h["table"] == "circuits" and h["key"] == "y83.md" and h["reason"] == "other-car" for h in mv.get("held", [])))
        expect("a procedure with no Markdown file gets its body from its steps, in order",
               procedure_body([{"do": "Block the wheels", "page": "p.G-2"},
                               {"do": "Jack", "how": "at the crossmember", "caution": "stands"}])
               == "1. **Block the wheels** (p.G-2)\n2. **Jack**\n   at the crossmember\n   **Caution:** stands")

    # --- one fact, one spec row (00-library L3): check refuses a spec held twice ---
    _sp = [{"id": "SP-1", "item": "Plug gap", "value": "1.0", "part": "PT1"}, {"id": "SP-2", "item": "plug  GAP", "value": "1.0", "part": "PT1"},
           {"id": "SP-3", "item": "Plug gap", "value": "1.0", "part": "PT2"}, {"id": "SP-4", "item": "Plug gap", "value": "1.0", "part": "PT1", "applies": "other-car"}]
    expect("a spec held twice (item, value, part, applies alike) is found; another part or another car is not",
           dup_specs(_sp) == [["SP-1", "SP-2"]])

    # --- Later, Bring back, Not worth it (D-659): his answers that put a row off or drop it ---
    with tempfile.TemporaryDirectory() as td:
        root = fixture(td)
        a1 = root / "02-PROJECTS" / "01-one"
        d = a1 / "data"
        hdr_, rows_ = read_table(a1, "work")
        rows_.append({"id": "Z9", "item": "x", "owner": "camden", "state": "open", "note": "old"})
        rows_.append({"id": "Z8", "item": "y", "owner": "camden", "state": "open", "gate": "Z9"})
        write_table(a1, "work", hdr_, rows_)
        old = _use_tree(root)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                apply_work(a1, {"id": "Z9", "state": "open"}, {"choice": "later", "text": "after the move"}, "2026-10-18T10:00")
            z = {r["id"]: r for r in read_table(a1, "work")[1]}
            expect("Later stamps the day and keeps his reason in the note, the row still open",
                   z["Z9"]["later"] == "2026-10-18" and z["Z9"]["state"] == "open" and z["Z9"]["note"].endswith("Put off in the app 2026-10-18: after the move"))
            with contextlib.redirect_stdout(io.StringIO()):
                apply_work(a1, {"id": "Z9", "state": "open"}, {"choice": "resume"}, "2026-10-19T10:00")
                apply_work(a1, {"id": "Z9", "state": "open"}, {"choice": "skip", "text": "not worth it"}, "2026-10-20T10:00")
            z = {r["id"]: r for r in read_table(a1, "work")[1]}
            expect("Bring back clears the day; Not worth it drops the row with his words",
                   z["Z9"]["later"] == "" and z["Z9"]["state"] == "dropped" and "not worth it" in z["Z9"]["note"])
            expect("Later and Not worth it answer any row of his, whatever its reply",
                   check_choice("work", {"reply": "value"}, "skip") is None and check_choice("work", {"reply": "check"}, "later") is None)
        finally:
            _use_tree(old)

    # --- the library's many writers (D-574): next keys, the queue's claim and finish, the lock ---
    expect("next keys follow the commonest numbered pattern, padded", next_keys({"Q-0098", "Q-0099", "X"}, 2) == ["Q-0100", "Q-0101"])
    expect("an empty table's first next key comes from its key column's note", next_keys({"F-000000"}, 1) == ["F-000001"])
    expect("next keys keep a wider old number's width", next_keys({"SP-099", "SP-1826"}, 1) == ["SP-1827"])
    with tempfile.TemporaryDirectory() as td:
        root = fixture(td)
        d = root / "02-PROJECTS" / "01-one" / "data"
        (d / "_tables.csv").write_text((d / "_tables.csv").read_text(encoding="utf-8") + "queue,queue\n", encoding="utf-8")
        qcols = [["queue", "id", "key", "yes", "", ""], ["queue", "priority", "int", "no", "", ""], ["queue", "kind", "str", "no", "", ""],
                 ["queue", "doc", "str", "no", "", ""], ["queue", "pages", "str", "no", "", ""], ["queue", "section", "str", "no", "", ""],
                 ["queue", "brief", "text", "no", "", ""], ["queue", "after", "str", "no", "", ""],
                 ["queue", "state", "enum(open|claimed|done|skipped|failed)", "yes", "", ""], ["queue", "agent", "str", "no", "", ""],
                 ["queue", "claimed", "str", "no", "", ""], ["queue", "finished", "str", "no", "", ""], ["queue", "result", "text", "no", "", ""],
                 ["queue", "rows", "text", "no", "", ""]]
        (d / "_schema.csv").write_text((d / "_schema.csv").read_text(encoding="utf-8") + csvtext(["table", "column", "type", "required", "ref", "note"], qcols).split("\n", 1)[1], encoding="utf-8")
        qh = [c[1] for c in qcols]
        blank = lambda **k: [k.get(c, "") for c in qh]
        (d / "queue.csv").write_text(csvtext(qh, [blank(id="Q-001", priority="10", state="open"), blank(id="Q-002", priority="90", state="open", after="Q-001"),
                                                  blank(id="Q-003", priority="50", state="open"), blank(id="Q-004", priority="99", state="done", finished="x")]), encoding="utf-8")
        old = _use_tree(root)
        try:
            ns = lambda **k: argparse.Namespace(area="02-PROJECTS/01-one", agent=k.get("agent"), kind=None, model=k.get("model"), stale=90, key=k.get("key"), pairs=k.get("pairs", []))
            with contextlib.redirect_stdout(io.StringIO()):
                cmd_claim(ns(agent="a1")); cmd_claim(ns(agent="a2"))
            q = {r["id"]: r for r in read_table(root / "02-PROJECTS" / "01-one", "queue")[1]}
            expect("claim takes the highest priority open item whose after-items are done, then the next",
                   q["Q-003"]["agent"] == "a1" and q["Q-001"]["agent"] == "a2" and q["Q-002"]["state"] == "open")
            with contextlib.redirect_stdout(io.StringIO()):
                rc = cmd_claim(ns(agent="a3"))
            expect("claim waits (rc 2) while the only open item waits on an unfinished one", rc == RC_WAITING)
            with contextlib.redirect_stdout(io.StringIO()):
                cmd_finish(ns(key="Q-001", pairs=["result=ok"])); cmd_claim(ns(agent="a3"))
            q = {r["id"]: r for r in read_table(root / "02-PROJECTS" / "01-one", "queue")[1]}
            expect("finish marks done with a time, and frees what waited on it",
                   q["Q-001"]["state"] == "done" and q["Q-001"]["finished"] and q["Q-002"]["agent"] == "a3")
            expect("a claim with no agent is refused by check",
                   names(refusals(root, lambda r: (r / "02-PROJECTS/01-one/data/queue.csv").write_text(csvtext(qh, [blank(id="Q-9", state="claimed")]), encoding="utf-8")), "claimed, but"))
        finally:
            _use_tree(old)
        def lib(r, pages, file="on-disk", path=""):
            c = r / "00-CAR" / "data"
            (c / "docs.csv").write_text(csvtext(["id", "path", "file"], [["DOC-001", path, file]]), encoding="utf-8")
            (c / "pages.csv").write_text(csvtext(["id", "doc", "n", "status", "rows"], pages), encoding="utf-8")
        expect("a page naming a row that does not exist is refused",
               names(refusals(root, lambda r: lib(r, [["DOC-001.001", "DOC-001", "1", "parsed", "parts:PT999"]])), "names no row"))
        expect("a page naming a row that exists passes",
               not names(refusals(root, lambda r: lib(r, [["DOC-001.001", "DOC-001", "1", "parsed", "parts:PT001"]])), "DOC-001"))
        expect("a page whose id is not <doc>.<nnn> is refused",
               names(refusals(root, lambda r: lib(r, [["DOC-001.1", "DOC-001", "1", "parsed", ""]])), "is not <doc>.<nnn>"))
        expect("a doc marked gone with an unfinished page is refused",
               names(refusals(root, lambda r: lib(r, [["DOC-001.001", "DOC-001", "1", "open", ""]], file="gone")), "not finished"))
        expect("a doc marked gone whose file is still on disk is refused",
               names(refusals(root, lambda r: lib(r, [["DOC-001.001", "DOC-001", "1", "parsed", ""]], file="gone", path="00-CAR/data/parts.csv")), "still on disk"))
        # The lock, for real: eight processes add id=next to one table at once; all eight land.
        (root / "tools").mkdir(exist_ok=True)
        (root / "tools" / "rx7.py").write_text(Path(__file__).read_text(encoding="utf-8"), encoding="utf-8")
        procs = [subprocess.Popen([sys.executable, str(root / "tools" / "rx7.py"), "add", "02-PROJECTS/01-one", "work", "id=next", "item=x", "owner=agent", "state=open"],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for _ in range(8)]
        rcs = [pr.wait() for pr in procs]
        ids = [l.split(",")[0] for l in (d / "work.csv").read_text(encoding="utf-8").splitlines()[1:]]
        expect("eight agents adding at once under the lock: every row lands, no id twice",
               rcs == [0] * 8 and len(ids) == 10 and len(set(ids)) == 10 and "A10" in ids)

    # --- the deep scan of 2026-10-18 (tidy.md §4): status shows the CAD queue, get reads the
    # archive's decisions, paths lists what names no file ---
    cq = [{"id": "CX02", "seq": "2", "state": "partial", "job": "b"}, {"id": "CX01", "seq": "1", "state": "done", "job": "a"},
          {"id": "CX03", "seq": "3", "state": "ready", "job": "c"}, {"id": "CX04", "seq": "4", "state": "blocked", "job": "d"}]
    counts, nxt = cad_queue(cq)
    expect("the CAD queue counts every state and names the lowest ready or partial job",
           counts == {"partial": 1, "done": 1, "ready": 1, "blocked": 1} and nxt["id"] == "CX02")
    expect("an empty CAD queue names no next job", cad_queue([]) == ({}, None))
    with tempfile.TemporaryDirectory() as td:
        root = fixture(td)
        ad = root / "99-ARCHIVE" / "2026-01-01_gone" / "data"
        ad.mkdir(parents=True)
        (ad / "decisions.csv").write_text(csvtext(["id", "title", "status", "body"], [["D-777", "Gone", "standing", "**x**"]]), encoding="utf-8")
        d = root / "00-CAR" / "data"
        (d / "sources.csv").write_text(csvtext(["id", "title", "local_path"], [["S-1", "a", "00-CAR/data/parts.csv"], ["S-2", "b", "nope/x.pdf"], ["S-3", "c", ""]]), encoding="utf-8")
        old = _use_tree(root)
        try:
            hit = archived_decision_row("D-777")
            expect("get reads an archived area's decision by id", bool(hit) and hit[1]["title"] == "Gone" and hit[0].name == "2026-01-01_gone")
            expect("an id nobody has is not in the archive either", archived_decision_row("D-778") is None)
            expect("paths lists the cell that names no file on this machine and nothing else",
                   [(w, v) for w, _, v in dangling_paths()] == [("00-CAR:sources:S-2", "nope/x.pdf")])
        finally:
            _use_tree(old)

    n = len(passes) + len(fails)
    print(f"\n{len(fails)} failure(s) of {n}" if fails else f"\nselftest: all {n} pass")
    return RC_INVALID if fails else RC_OK


def cmd_log(args):
    a = resolve_area(args.area)
    if "log" not in schema(a)[1]:
        die(f"'log' is not a declared table in {rel(a)} (nothing was written)")
    hdr, rows = read_table(a, "log")
    hdr = hdr or ["id", "date", "workflow", "ids", "summary"]
    # KIND is the log's `workflow` column, and its vocabulary is the area's declared enum.
    shdr, srows = read_table(a, "_schema")
    typ = next(((r.get("type") or "") for r in srows
                if r.get("table") == "log" and r.get("column") == "workflow"), "")
    if typ.startswith("enum(") and args.kind not in typ[5:-1].split("|"):
        die(f"log KIND must be one of {typ[5:-1].replace('|', '/')} - got {args.kind!r} (nothing was written)")
    nums = [int(m.group(1)) for m in (re.match(r"L-?(\d+)$", (r.get("id") or "")) for r in rows) if m]
    nid = f"L-{max(nums, default=0) + 1:04d}"
    rows.append({"id": nid, "date": today(), "workflow": args.kind,
                 "ids": " ".join(args.refs or []), "summary": args.what})
    write_table(a, "log", hdr, rows)
    print(f"{nid} logged")
    return RC_OK


# ------------------------------------------------------------------------- main

def main(argv=None):
    class _Parser(argparse.ArgumentParser):
        def error(self, message):  # argparse's own exit 2 would read as "nothing to do"
            self.print_usage(sys.stderr)
            print(f"rx7: {message}", file=sys.stderr)
            sys.exit(RC_USAGE)

    ap = _Parser(prog="rx7", description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("check", help="validate the whole record (rc 1 if it contradicts itself)")
    p.add_argument("-p", "--area")
    p.set_defaults(fn=cmd_check)

    p = sub.add_parser("status", help="one screen: the verdict, each area, every READY agent row, blocks, inbox")
    p.add_argument("-p", "--area"); p.add_argument("--all", action="store_true", help="his rows and what blocks each row too")
    p.set_defaults(fn=cmd_status)

    p = sub.add_parser("tables", help="every declared table in an area, with row counts")
    p.add_argument("area")
    p.set_defaults(fn=cmd_tables)

    p = sub.add_parser("get", help="one row (AREA may be - for a D- or block id; COLS picks columns)")
    p.add_argument("area"); p.add_argument("table"); p.add_argument("key"); p.add_argument("cols", nargs="*")
    p.set_defaults(fn=cmd_get)

    p = sub.add_parser("set", help="change columns on an existing row (col=@file reads a file, col=- reads stdin; col+=text adds to the cell after ' · '); refuses a bad value")
    p.add_argument("area"); p.add_argument("table"); p.add_argument("key", nargs="?")
    p.add_argument("pairs", nargs="*")
    p.add_argument("--amend", action="store_true", help="finish a decision body that was already written (R4 otherwise refuses)")
    p.add_argument("--rows", metavar="FILE", help="many rows at once: the first column the key, the others the columns to set (col+ adds)")
    p.add_argument("--sep", default="|", help="what separates the fields of a --rows line (default |)")
    p.set_defaults(fn=cmd_set)

    p = sub.add_parser("add", help="add a row (col=@file reads a file), or many rows from --rows FILE; refuses a bad value")
    p.add_argument("area"); p.add_argument("table"); p.add_argument("pairs", nargs="*")
    p.add_argument("--rows", nargs="+", metavar="FILE", help="a file of rows: the first line names the columns, each later line is one row; the col=value pairs go on every row; all are checked before any is written")
    p.add_argument("--sep", default="|", help="what separates the fields of a --rows line (default |)")
    p.set_defaults(fn=cmd_add)

    p = sub.add_parser("del", help="delete a row (a block only once a decision closes it or --replaced-by; an answer only once its words are saved)")
    p.add_argument("area"); p.add_argument("table"); p.add_argument("key")
    p.add_argument("--replaced-by", dest="replaced_by", help="the plainer block that replaced this one (retires the id)")
    p.add_argument("--force", action="store_true", help="delete an inbox row whose words you have saved in a form the tool cannot see")
    p.set_defaults(fn=cmd_del)

    p = sub.add_parser("sql", help="read-only query over one area's tables, or every area's with AREA -")
    p.add_argument("area"); p.add_argument("query")
    p.set_defaults(fn=cmd_sql)

    p = sub.add_parser("find", help="search every cell of every table with a snippet per hit")
    p.add_argument("text"); p.add_argument("-p", "--area")
    p.add_argument("--word", action="store_true", help="whole words only")
    p.add_argument("--limit", type=int, help="show at most N hits")
    p.set_defaults(fn=cmd_find)

    p = sub.add_parser("new", help="reserve the next D- (body=@file writes its text at once)")
    p.add_argument("area"); p.add_argument("title"); p.add_argument("pairs", nargs="*")
    p.set_defaults(fn=cmd_new)

    p = sub.add_parser("export", help="everything the app shows, as JSON, to --out FILE or --stdout (rc 1 if the record is invalid)")
    p.add_argument("--out"); p.add_argument("--stdout", action="store_true"); p.add_argument("--pretty", action="store_true")
    p.set_defaults(fn=cmd_export)

    p = sub.add_parser("answer", help="save one of his answers into an area's inbox (--replace to answer a target again; the earlier words are kept)")
    p.add_argument("area"); p.add_argument("target")
    p.add_argument("--device", required=True, choices=INBOX_DEVICE)
    p.add_argument("--kind", choices=INBOX_KIND)
    p.add_argument("--choice"); p.add_argument("--text"); p.add_argument("--text-file")
    p.add_argument("--context-file"); p.add_argument("--at")
    p.add_argument("--replace", action="store_true")
    p.set_defaults(fn=cmd_answer)

    p = sub.add_parser("inbox", help="his answers waiting to be applied, with his words (rc 2 if any)")
    p.add_argument("-p", "--area")
    p.set_defaults(fn=cmd_inbox)

    p = sub.add_parser("apply", help="apply his answers that have one right answer (wordless work ticks, values, choices; drives); name the rest (rc 2)")
    p.add_argument("-p", "--area")
    p.set_defaults(fn=cmd_apply)

    for name, hlp in (("playbook", "print one playbook (plan, apply, source, build, review, complete, service, new, parts, session, parse, merge, overhaul, cad)"),
                      ("doc", "print one description (record, work, blocks, ids, machine, library)")):
        p = sub.add_parser(name, help=hlp)
        p.add_argument("name", nargs="?")
        p.set_defaults(fn=cmd_doc)

    p = sub.add_parser("picks", help="where every parts pick stands")
    p.add_argument("-p", "--area")
    p.set_defaults(fn=cmd_picks)

    p = sub.add_parser("diagrams", help="regenerate each harness leg's pin ladder (A) and route map (B)")
    p.set_defaults(fn=cmd_diagrams)

    p = sub.add_parser("cites", help="advisory: prose cites that no longer resolve, grouped (never refuses)")
    p.add_argument("--table", help="list one table's lines in full")
    p.set_defaults(fn=cmd_cites)

    p = sub.add_parser("block", help="raise a block: ask= why= options= recommend= stops= [title=]")
    p.add_argument("-p", "--area", required=True); p.add_argument("pairs", nargs="+")
    p.set_defaults(fn=cmd_block)

    p = sub.add_parser("blocks", help="list open blocks (--answered: those with an answer waiting)")
    p.add_argument("--answered", action="store_true")
    p.set_defaults(fn=cmd_blocks)

    p = sub.add_parser("selftest", help="the tool's own tests (never touches the record); -v prints every pass")
    p.add_argument("-v", "--verbose", action="store_true")
    p.set_defaults(fn=cmd_selftest)

    p = sub.add_parser("claim", help="take the next item of an area's queue and mark it claimed (D-574; rc 2 when none is left)")
    p.add_argument("area"); p.add_argument("--agent"); p.add_argument("--kind"); p.add_argument("--model")
    p.add_argument("--owner", help="only items of documents this area owns (00-CAR docs.owner), e.g. 01-engine")
    p.add_argument("--stale", type=int, default=90, help="minutes after which a claim counts as abandoned")
    p.set_defaults(fn=cmd_claim)
    p = sub.add_parser("finish", help="close a claimed queue item: state (default done), finished, result=, rows=")
    p.add_argument("area"); p.add_argument("key"); p.add_argument("pairs", nargs="*")
    p.set_defaults(fn=cmd_finish)
    p = sub.add_parser("dups", help="advisory: specs that hold the same fact twice (rc 2 if any)")
    p.set_defaults(fn=cmd_dups)
    p = sub.add_parser("paths", help="advisory: 00-CAR path cells (sources, cad, docs, photos, parts.photo) naming no file on this machine (rc 2 if any)")
    p.set_defaults(fn=cmd_paths)
    p = sub.add_parser("log", help="append a log row (several refs allowed)")
    p.add_argument("area"); p.add_argument("kind"); p.add_argument("what"); p.add_argument("refs", nargs="*")
    p.set_defaults(fn=cmd_log)

    args = ap.parse_args(argv)
    if args.cmd in WRITE_CMDS:
        take_write_lock()
    try:
        return args.fn(args) or RC_OK
    except RecordFileError as e:
        # A file the tool cannot read is a contradiction in the record (rc 1), named, so the
        # hook refuses the commit instead of letting a crash wave it through (plan P19).
        print(e)
        print("1 problem(s) - the record contradicts itself. Fix the file named above.")
        return RC_INVALID


if __name__ == "__main__":
    if os.name == "nt":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
        except Exception:
            pass
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception:
        import traceback
        traceback.print_exc()
        print("rx7: crashed - that is a bug in the tool, not a verdict on the record (rc 3)")
        sys.exit(RC_USAGE)
