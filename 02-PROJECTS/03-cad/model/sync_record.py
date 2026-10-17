#!/usr/bin/env python3
"""sync_record.py - write what the model builds into 03-cad's record, through rx7.py (03-cad B01).

    python3 02-PROJECTS/03-cad/model/sync_record.py ASSEMBLY [ASSEMBLY ...] [--dry]

For every part the named assemblies declare (params.py, and the last build's meta in model/out),
it brings three 03-cad tables into line with the build:
  model_parts   a row per solid: file, made_from, source, state rough, parent, confirm, note; a new
                solid's `part` and `side` from its declaration and its `order` from the planned row
                of the same 00-CAR part (the row whose id is the bare parts id), if there is one
  model_dims    a row per (solid, dimension) the solid's params govern: value, how, source, note -
                matched on part and dim; a dimension the params no longer name is deleted
  model_mates   a row per mated solid, matched on part
The rows come from export_scene.write_drafts, the same drafts `build.py --drafts` writes. Run the
build first (build.py --only ASSEMBLY). Nothing outside these tables, and nothing for a part
another assembly declares, is touched. A solid the assembly built before but no longer declares
(its model_parts source names "<assembly>/params.py") is retired: its dims and mates deleted, its
row set back to planned if it is the bare 00-CAR id, deleted if it is a variant (-L, -skin ...). Exit 0 in line (or written); 1 rx7.py refused a row; 3 a
usage error.
"""
import argparse
import csv
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import export_scene  # noqa: E402
import frame  # noqa: E402

AREA = "02-PROJECTS/03-cad"
FIELDS = {"model_parts": ["file", "made_from", "source", "state", "parent", "confirm", "note"],
          "model_dims": ["value_mm", "how", "source", "note"],
          "model_mates": ["to", "kind", "fasteners", "offset_mm", "note"]}


def rx7(*args, dry=False):
    if dry:
        print("  rx7", " ".join(a if len(a) < 60 else a[:57] + "..." for a in args))
        return 0
    env = dict(os.environ, DEVELOPER_DIR=os.environ.get("DEVELOPER_DIR", "/Library/Developer/CommandLineTools"))
    r = subprocess.run([frame.PYTHON, frame.RX7] + list(args), capture_output=True, text=True, cwd=frame.ROOT, env=env)
    if r.returncode not in (0, 2):
        print((r.stderr or r.stdout).strip()[-600:], file=sys.stderr)
    return r.returncode


def table(name):
    with open(os.path.join(frame.ROOT, AREA, "data", name + ".csv"), encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def add_rows(name, cols, rows, dry):
    if not rows:
        return 0
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
        fh.write("\t".join(cols) + "\n")
        for r in rows:
            fh.write("\t".join(str(r.get(c, "")).replace("\t", " ").replace("\n", " ") for c in cols) + "\n")
        path = fh.name
    rc = rx7("add", AREA, name, "--rows", path, "--sep", "\t", dry=dry)
    os.unlink(path)
    return rc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("assemblies", nargs="+")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    for asm in a.assemblies:
        if asm not in export_scene.ASSEMBLIES:
            print("%s is not an assembly (%s)" % (asm, ", ".join(export_scene.ASSEMBLIES)), file=sys.stderr)
            return 3
    rows = frame.sql("03-cad", "select * from datums")
    d, got, world = export_scene.assemble(rows)
    got_sel = [g for g in got if g[0] in a.assemblies]
    mine = {p["id"]: p for _, _, ps, _ in got_sel for p in ps if p["kind"] != "node"}
    with tempfile.TemporaryDirectory() as tmp:
        export_scene.write_drafts(tmp, got, world)
        drafts = {n: list(csv.DictReader(open(os.path.join(tmp, n + ".csv"), encoding="utf-8")))
                  for n in FIELDS}
    bad = 0
    # ---- retire solids this assembly built before and no longer declares
    gone = [r for r in table("model_parts") if r["id"] not in mine
            and any("%s/params.py" % asm in (r.get("source") or "") for asm in a.assemblies)]
    gone_ids = {r["id"] for r in gone}
    for r in table("model_mates"):
        if r["part"] in gone_ids or r["to"] in gone_ids:
            bad |= rx7("del", AREA, "model_mates", r["id"], dry=a.dry) == 1
    for r in table("model_dims"):
        if r["part"] in gone_ids:
            bad |= rx7("del", AREA, "model_dims", r["id"], dry=a.dry) == 1
    for r in gone:
        if r["id"] == r["part"]:
            bad |= rx7("set", AREA, "model_parts", r["id"], "file=", "source=", "state=planned", "confirm=all", dry=a.dry) == 1
        else:
            bad |= rx7("del", AREA, "model_parts", r["id"], dry=a.dry) == 1
    if gone:
        print("retired: %s" % ", ".join(sorted(gone_ids)))
    # ---- model_parts: new solids first, in rounds (rx7.py checks a parent against the rows already
    # written, so a solid goes in only after its parent), then the changed ones
    have = {r["id"]: r for r in table("model_parts")}
    new, sets = [], []
    for r in drafts["model_parts"]:
        pid = r["id"]
        if pid not in mine:
            continue
        if pid in have:
            ch = [f"{c}={r[c]}" for c in FIELDS["model_parts"] if (have[pid].get(c) or "").strip() != (r[c] or "").strip()]
            if ch:
                sets.append((pid, ch))
        else:
            p = mine[pid]
            plan = have.get(p["record"], {})
            new.append(dict(r, part=p["record"], side=p.get("side") or "", order=plan.get("order", ""),
                            needs=plan.get("needs", "")))
    cols = ["id", "part", "side"] + FIELDS["model_parts"] + ["order", "needs"]
    known = set(have)
    while new:
        ready = [r for r in new if not r["parent"] or r["parent"] in known]
        if not ready:                             # a parent no assembly declares: let rx7.py say so
            ready = new
        bad |= add_rows("model_parts", cols, ready, a.dry) == 1
        known |= {r["id"] for r in ready}
        new = [r for r in new if r not in ready]
    for pid, ch in sets:
        bad |= rx7("set", AREA, "model_parts", pid, *ch, dry=a.dry) == 1
    # ---- model_dims, matched on (part, dim)
    have = {(r["part"], r["dim"]): r for r in table("model_dims") if r["part"] in mine}
    want = {(r["part"], r["dim"]): r for r in drafts["model_dims"] if r["part"] in mine}
    new = []
    for k, r in want.items():
        if k in have:
            ch = [f"{c}={r[c]}" for c in FIELDS["model_dims"] if (have[k].get(c) or "").strip() != (r[c] or "").strip()]
            if ch:
                bad |= rx7("set", AREA, "model_dims", have[k]["id"], *ch, dry=a.dry) == 1
        else:
            new.append(dict(r, id="next"))
    for k, r in have.items():
        if k not in want:
            bad |= rx7("del", AREA, "model_dims", r["id"], dry=a.dry) == 1
    bad |= add_rows("model_dims", ["id", "part", "dim", "value_mm", "how", "source", "note"], new, a.dry) == 1
    # ---- model_mates, matched on part
    have = {r["part"]: r for r in table("model_mates") if r["part"] in mine}
    want = {r["part"]: r for r in drafts["model_mates"] if r["part"] in mine}
    new = []
    for k, r in want.items():
        if k in have:
            ch = [f"{c}={r[c]}" for c in FIELDS["model_mates"] if (have[k].get(c) or "").strip() != (r[c] or "").strip()]
            if ch:
                bad |= rx7("set", AREA, "model_mates", have[k]["id"], *ch, dry=a.dry) == 1
        else:
            new.append(dict(r, id="next"))
    for k, r in have.items():
        if k not in want:
            bad |= rx7("del", AREA, "model_mates", r["id"], dry=a.dry) == 1
    bad |= add_rows("model_mates", ["id", "part", "to", "kind", "fasteners", "offset_mm", "note"], new, a.dry) == 1
    print("synced %s: %d solids" % (", ".join(a.assemblies), len(mine)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
