"""envelope.py - CX02: the Miata 5-speed's envelope as simple solids, from 01-engine `dims` (03-cad cad_plan CX02, 01-engine CD03).

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/01-engine/trans/cad/envelope.py

Reads 01-engine dims DM05 (clutch disc 215), DM06 (bellhousing face to the gear lever) and DM13
(bellhousing face to the output seal) through rx7.py. Writes m15m_envelope.step beside itself: the
bellhousing, the main case, the extension, the shift tower and its lever stub, the output flange.

Frame: the BP's (bp/cad/envelope.py) - origin on the crank axis at the bellhousing face, y forward,
so the box runs to -y. Its diameters are ESTIMATES from photos 14 and 15 (00-CAR S-631) against its
own length; no published case drawing was found (searched 2026-10-17). Clearances against it carry
15 mm (D-651).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "02-PROJECTS", "03-cad", "model"))
import frame  # noqa: E402
import partlib as L  # noqa: E402


def dims():
    rows = frame.sql("02-PROJECTS/01-engine", "select id, value_mm from dims where zone='trans'")
    return {r["id"]: float(r["value_mm"]) for r in rows if r["value_mm"]}


def build(D):
    ln, lever = D["DM13"], D["DM06"]
    bell_d = D["DM05"] + 115          # the disc, the flywheel's rim and the casting round it - estimate
    bell = L.revolve_xr([(0, 0), (0, bell_d / 2), (-0.25 * ln, 0.62 * bell_d / 2), (-0.25 * ln, 0)])
    case = L.revolve_xr([(-0.25 * ln, 0), (-0.25 * ln, 95), (-0.55 * ln, 82), (-0.55 * ln, 0)])
    ext = L.revolve_xr([(-0.55 * ln, 0), (-0.55 * ln, 60), (-0.97 * ln, 42), (-0.97 * ln, 0)])
    flange = L.revolve_xr([(-0.97 * ln, 0), (-0.97 * ln, 40), (-ln, 40), (-ln, 0)])
    # revolve_xr turns about x; the box's axis is y: turn each a quarter about z
    out = []
    for nm, s in (("bellhousing", bell), ("main case", case), ("extension", ext), ("output", flange)):
        s.rotate(L.V(0, 0, 0), L.V(0, 0, 1), 90)
        out.append((nm, s))
    out.append(("shift tower", L.beam((0, -lever + 45, 70), (0, -lever - 45, 70), 70, 80)))
    out.append(("lever stub", L.rod((0, -lever, 100), (0, -lever, 250), 9)))
    return out


def main():
    D = dims()
    missing = [k for k in ("DM05", "DM06", "DM13") if k not in D]
    if missing:
        print("dims rows missing: %s" % missing, file=sys.stderr)
        return 1
    shapes = build(D)
    L.write_step(os.path.join(HERE, "m15m_envelope.step"), shapes)
    bb = [s.BoundBox for _, s in shapes]
    print("m15m_envelope.step: %d bodies; box x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f" % (
        len(shapes), min(b.XMin for b in bb), max(b.XMax for b in bb), min(b.YMin for b in bb),
        max(b.YMax for b in bb), min(b.ZMin for b in bb), max(b.ZMax for b in bb)))
    return 0


rc = main()
sys.stdout.flush()
os._exit(rc)
