"""The engine TODO as one ordered manual (D-659): the helpers the stage files use to declare rows.

Each stage file (s01_measure.py ... s14_road.py) calls row() for a row it writes whole (his rows,
with their brief and steps), keep() for a row it only re-places (an agent row: its stage, order and
gate), and close() for a row this rewrite ends (split into others, or finished by its first part).
load.py imports them in order, numbers every open row (work.seq) in that order, and writes
01-engine work, briefs and steps.

A brief's `know` lines each end with their source in square brackets, as D-533 asks; a figure
nobody has measured on the parts says confirm (R11).
"""

ROWS = []      # every row declared, in working order
STAGES = {}    # stage code -> title, set by the first row of each stage


def stage(code, title):
    STAGES[code] = title
    return code


def row(id, item, *, st, owner="camden", track="design", zone="", wave="W1", gate="", reply="check", unit="",
        choices="", note="", brief=None, steps=()):
    """A row written whole. `steps` is a list of (do, how, expect, caution)."""
    ROWS.append({"kind": "row", "id": id, "item": item, "stage": st, "owner": owner, "track": track, "zone": zone,
                 "wave": wave, "gate": gate, "reply": reply, "unit": unit, "choices": choices, "note": note,
                 "brief": brief, "steps": [tuple(list(s) + [""] * (4 - len(s))) for s in steps]})


def keep(id, *, st, gate=None, note_add="", item=None, owner=None, track=None):
    """A row kept as it stands, placed in the order; its gate replaced only when given."""
    ROWS.append({"kind": "keep", "id": id, "stage": st, "gate": gate, "note_add": note_add, "item": item,
                 "owner": owner, "track": track})


def close(id, state, why):
    """A row this rewrite ends: done (its job is finished by what it already did) or dropped (split)."""
    ROWS.append({"kind": "close", "id": id, "state": state, "why": why})


def B(goal, *, where="", time="", tools=(), parts=(), before=(), know=(), why="", done_when, if_not="", record="",
      if_skipped=""):
    """A brief. List fields are written one item per line."""
    return {"goal": goal, "where": where, "time": time, "tools": "\n".join(tools), "parts": " ".join(parts),
            "before": "\n".join(before), "know": "\n".join(know), "why": why, "done_when": done_when,
            "if_not": if_not, "record": record, "if_skipped": if_skipped}


PHOTO = "Photo with the tape in frame and its numbers readable; copy the photos to the computer (Downloads or 00-CAR/photos) and give their file names in your answer's words"
TAPE = "Steel tape measure, 5 m / 16 ft, reading in millimetres"
