"""Load the engine TODO manual (D-659) into 01-engine work, briefs and steps, then run check.

    python3 02-PROJECTS/01-engine/tools/steps/load.py [--dry]

Reads the stage files in order (s01 ... s13), numbers every row they place (work.seq, in tens so a row
can be slotted between two later), writes the rows they declare whole, re-places the rows they keep,
closes the rows they end, and replaces briefs and steps for every row written whole. A work row the
stage files do not name keeps its state and moves to stage 00 if it is closed (the history, shown
only under Closed). Prints every open row whose gate names a row this load closed - a gate that
would be met too early.

Owns (R6): 01-engine work (its rows' item, stage, stage_title, owner, track, zone, wave, gate,
reply, unit, choices, note, seq), briefs and steps.
"""
import importlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))
import rx7  # noqa: E402
import common  # noqa: E402

AREA = ROOT / "02-PROJECTS" / "01-engine"
FILES = sorted(p.stem for p in HERE.glob("s[0-9][0-9]_*.py"))
BH = ["id", "goal", "where", "time", "tools", "parts", "before", "know", "done_when", "if_not", "record", "why", "if_skipped"]
SH = ["id", "work", "n", "do", "how", "expect", "caution"]
HISTORY = ("00", "Done or dropped before the step-by-step rewrite (D-659)")


def main(dry):
    for f in FILES:
        importlib.import_module(f)
    hdr, rows = rx7.read_table(AREA, "work")
    by = {r["id"]: r for r in rows}
    parts = {r["id"] for r in rx7.read_table(AREA, "parts")[1]}
    seen, closed, briefs, steps, problems = set(), set(), [], [], []
    seq = 0
    for x in common.ROWS:
        wid = x["id"]
        if wid in seen:
            problems.append(f"{wid} declared twice")
        seen.add(wid)
        if x["kind"] == "close":
            r = by.get(wid)
            if not r:
                problems.append(f"close {wid}: no such row")
                continue
            r["state"] = x["state"]
            if x["why"] not in (r.get("note") or ""):
                r["note"] = rx7.appended(r, {"note": x["why"]})["note"]
            r["seq"] = ""
            r["stage"], r["stage_title"] = HISTORY[0], ""
            closed.add(wid)
            continue
        seq += 10
        if x["kind"] == "keep":
            r = by.get(wid)
            if not r:
                problems.append(f"keep {wid}: no such row")
                continue
            r["stage"], r["seq"] = x["stage"], str(seq)
            if x["gate"] is not None:
                r["gate"] = x["gate"]
            for k in ("item", "owner", "track"):
                if x[k]:
                    r[k] = x[k]
            if x["note_add"] and x["note_add"] not in (r.get("note") or ""):
                r["note"] = rx7.appended(r, {"note": x["note_add"]})["note"]
            continue
        r = by.get(wid)
        if r is None:
            r = {h: "" for h in hdr}
            r["id"] = wid
            rows.append(r)
            by[wid] = r
        for k in ("item", "stage", "owner", "track", "zone", "wave", "gate", "reply", "unit", "choices"):
            r[k] = x[k]
        if r["reply"] == "check":
            r["reply"] = ""
        if x["note"]:
            r["note"] = x["note"]
        if (r.get("state") or "") not in ("done", "dropped"):
            r["state"] = "open"
        r["seq"] = str(seq)
        if x["owner"] == "camden":
            b = x["brief"]
            if not b or not x["steps"]:
                problems.append(f"{wid}: his row needs a brief and steps")
                continue
            for p in b["parts"].split():
                if p not in parts:
                    problems.append(f"{wid}: brief names part {p}, which 01-engine parts does not hold")
            briefs.append(dict({"id": wid}, **b))
            for n, (do, how, expect, caution) in enumerate(x["steps"], 1):
                steps.append({"id": f"{wid}.{n:02d}", "work": wid, "n": str(n), "do": do, "how": how, "expect": expect, "caution": caution})
    # one stage title per stage, on its first row in order; rows nobody placed that are closed go to the history
    placed = {x["id"] for x in common.ROWS if x["kind"] != "close"}
    for r in rows:
        if r["id"] not in placed and r["id"] not in closed:
            if (r.get("state") or "") in ("done", "dropped"):
                r["stage"], r["seq"] = HISTORY[0], ""
            else:
                problems.append(f"{r['id']} is open but no stage file places it")
        r["stage_title"] = ""
    first = {}
    for r in sorted((r for r in rows if r.get("seq")), key=lambda r: int(r["seq"])):
        first.setdefault(r["stage"], r)
    for code, r in first.items():
        r["stage_title"] = common.STAGES.get(code, "")
    hist = next((r for r in sorted(rows, key=lambda r: r["id"]) if r["stage"] == HISTORY[0]), None)
    if hist:
        hist["stage_title"] = HISTORY[1]
    # a gate on a row this load closed is met too early
    for r in rows:
        if (r.get("state") or "") in ("open", "blocked"):
            for g in rx7.parse_gate(r.get("gate", "")):
                if g in closed:
                    problems.append(f"{r['id']} gates on {g}, which this load closed")
    if problems:
        print("\n".join(problems))
        return 1
    print(f"{len(placed)} rows placed, {len(closed)} closed, {len(briefs)} briefs, {len(steps)} steps")
    if dry:
        return 0
    rows.sort(key=lambda r: (r.get("seq") == "", int(r["seq"]) if r.get("seq") else 0, r["id"]))
    rx7.write_table(AREA, "work", hdr, rows)
    keep_b = [b for b in rx7.read_table(AREA, "briefs")[1] if b["id"] not in {x["id"] for x in briefs}]
    keep_s = [s for s in rx7.read_table(AREA, "steps")[1] if s["work"] not in {x["id"] for x in briefs}]
    rx7.write_table(AREA, "briefs", BH, keep_b + briefs)
    rx7.write_table(AREA, "steps", SH, keep_s + steps)
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "rx7.py"), "check"], capture_output=True, text=True, cwd=ROOT)
    print(r.stdout.strip()[-2500:])
    return r.returncode


if __name__ == "__main__":
    sys.exit(main("--dry" in sys.argv))
