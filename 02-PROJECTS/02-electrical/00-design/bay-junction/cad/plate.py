"""plate.py - CX19: the bay junction as a plate and its four parts (03-cad cad_plan CX19, 02-electrical Y74, box BAY-JCT).

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/bay-junction/cad/plate.py

Reads 02-electrical boxes BAY-JCT (what it holds) and parts P050 (the PowerPost), P053 (the MIDI
block), P005 / P006 (the relay socket), P058 (the ground stud) through rx7.py, to name the bodies.
Writes bay_junction.step beside itself, in the plate's own frame: origin at the plate's centre on its
back face, x along it, y out of it (away from the body panel), z up.

Sizes: the PowerPost's base 83.8 x 45 and its 3/8-16 x 7/8 in stud are Blue Sea's (00-CAR S-633);
every other size is an ESTIMATE written here - the MIDI block's body (S-634 gives no footprint), the
relay socket, the plate, the posts' heights. Its place on the car waits on the photo of the bay's lower
left (01-engine M03); C15's length waits on that place.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "02-PROJECTS", "03-cad", "model"))
import frame  # noqa: E402
import partlib as L  # noqa: E402

PLATE = (300.0, 4.0, 120.0)          # length, thickness, height - estimate (aluminium)
POST_BASE = (83.8, 45.0)             # S-633
POST_H = 38.0                        # estimate: the insulated base's height
STUD = (9.5, 22.2)                   # 3/8 in x 7/8 in (S-633)
MIDI = (80.0, 45.0, 48.0)            # estimate: the 7720's body with its cover
SOCKET = (32.0, 32.0, 40.0)          # estimate: an ISO micro relay socket


def names():
    rows = frame.sql("02-PROJECTS/02-electrical", "select id, item from parts where id in ('P050','P053','P006','P058')")
    return {r["id"]: r["item"] for r in rows}


def build():
    pl, pt, ph = PLATE
    out = [("plate", L.beam((-pl / 2, pt / 2, 0), (pl / 2, pt / 2, 0), pt, ph, up=(0, 0, 1)))]

    def post(x, label):
        base = L.beam((x, pt, 0), (x, pt + POST_H, 0), POST_BASE[0], POST_BASE[1], up=(0, 0, 1))
        stud = L.rod((x, pt + POST_H, 0), (x, pt + POST_H + STUD[1], 0), STUD[0] / 2)
        return [(label, base), (label + " stud", stud)]
    out += post(-pl / 2 + 50, "jump post (+, covered)")
    out += [("ground post", L.beam((-pl / 2 + 50, pt, -45), (-pl / 2 + 50, pt + 20, -45), 30, 30, up=(0, 0, 1))),
            ("ground stud", L.rod((-pl / 2 + 50, pt + 20, -45), (-pl / 2 + 50, pt + 20 + STUD[1], -45), STUD[0] / 2))]
    for k, lab in enumerate(("F17 MIDI block", "F18 MIDI block")):
        x = -10 + k * (MIDI[1] + 12)
        out.append((lab, L.beam((x, pt, 10), (x, pt + MIDI[2], 10), MIDI[1], MIDI[0], up=(0, 0, 1))))
    out.append(("K9 start relay socket", L.beam((pl / 2 - 40, pt, 0), (pl / 2 - 40, pt + SOCKET[2], 0), SOCKET[0], SOCKET[1], up=(0, 0, 1))))
    return out


def main():
    try:
        nm = names()
    except RuntimeError as e:
        print(e, file=sys.stderr)
        return 3
    shapes = build()
    L.write_step(os.path.join(HERE, "bay_junction.step"), shapes)
    bb = [s.BoundBox for _, s in shapes]
    print("bay_junction.step: %d bodies (%s); box x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f" % (
        len(shapes), ", ".join(sorted(nm)), min(b.XMin for b in bb), max(b.XMax for b in bb), min(b.YMin for b in bb),
        max(b.YMax for b in bb), min(b.ZMin for b in bb), max(b.ZMax for b in bb)))
    return 0


rc = main()
sys.stdout.flush()
os._exit(rc)
