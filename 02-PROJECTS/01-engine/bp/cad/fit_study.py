"""fit_study.py - a provisional fit of the BP and the 5-speed in the FB as 03-cad models it: the gap from each
envelope body to the car parts each clearances row names (01-engine clearances; 03-cad cad_plan CX20's first pass).

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/01-engine/bp/cad/fit_study.py

Reads the BP envelope (bp_envelope.step beside it, built by envelope.py from 01-engine dims), the 5-speed's
(../../trans/cad/m15m_envelope.step) and the car's assemblies as 03-cad's last build wrote them
(02-PROJECTS/03-cad/model/out/<assembly>.step, every solid labelled by its part id). Places the engine frame
(origin on the crank at the bellhousing face, y forward) in the car's at x 0, the crank at CRANK_Z - the
height that puts the pan's bottom at the car's lowest point (03-cad DT07, 145) - and the bellhousing face at
each of BELL_Y. Prints, per clearances row and position, the smallest gap (negative: the bodies overlap, the
depth of the overlap along its smallest side). Writes nothing to the record: the run that reads it does.
The car's engine bay is guessed until 01-engine M03 is measured, so every gap carries that uncertainty.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(ROOT, "02-PROJECTS", "03-cad", "model", "out")

CRANK_Z = 145.0 + 225.6            # DT07's lowest point plus the envelope's crank-to-pan depth (bp_envelope z min -225.6)
BELL_Y = {"A (bell face where the 12A's drive plate is)": -485.0, "B (set back: the lever under the selector's opening)": -606.0}

# clearances row -> (engine bodies, car parts by label prefix)
ROWS = {
    "CI01": (["pan"], ["PT517"]),
    "CI02": (["pan"], ["PT488", "PT491"]),
    "CI03": (["exhaust manifold"], ["PT053", "PT484", "PT988"]),
    "CI05": (["crank pulley", "timing end", "alternator"], ["PT192", "PT020", "PT184"]),
    "CI06": (["alternator", "crank pulley", "timing end"], ["PT521", "PT755"]),
    "CI07": (["main case", "extension", "bellhousing"], ["PT778"]),
    "CI11": (["intake"], ["PT754", "PT052", "PT051"]),
    "CI12": (["alternator"], ["PT755", "PT988"]),
    "CI14": (["intake", "exhaust manifold"], ["PT754", "PT761"]),
}


def load(path, doc_name):
    import FreeCAD
    import Import
    doc = FreeCAD.newDocument(doc_name)
    Import.insert(path, doc_name)
    out = {}
    for o in doc.Objects:
        if o.TypeId.startswith("App::") or not hasattr(o, "Shape") or not o.Shape.Solids:
            continue                              # the STEP's container holds every body again
        out.setdefault(o.Label, []).append(o.Shape)
    return out


def _box_gap(a, b):
    """The distance between two boxes (0 if they meet)."""
    d = [max(a.XMin - b.XMax, b.XMin - a.XMax, 0.0), max(a.YMin - b.YMax, b.YMin - a.YMax, 0.0), max(a.ZMin - b.ZMax, b.ZMin - a.ZMax, 0.0)]
    return (d[0] ** 2 + d[1] ** 2 + d[2] ** 2) ** 0.5


def gap(a, b):
    """The smallest distance between two shapes, solid by solid; if they overlap, minus the overlap's smallest side.
    distToShape can answer 0 for a fused compound that is nowhere near: the boxes' gap is a floor it may not undercut."""
    best = None
    for sa in (a.Solids or [a]):
        for sb in (b.Solids or [b]):
            floor = _box_gap(sa.BoundBox, sb.BoundBox)
            d = sa.distToShape(sb)[0]
            if floor > 0:
                d = max(d, floor)
            elif d <= 1e-6:
                common = sa.common(sb)
                if common.Volume >= 1.0:
                    bb = common.BoundBox
                    d = -min(bb.XLength, bb.YLength, bb.ZLength)
                else:
                    d = 0.0
            best = d if best is None else min(best, d)
    return best


def main():
    import FreeCAD
    eng = load(os.path.join(HERE, "bp_envelope.step"), "bp")
    eng.update(load(os.path.join(ROOT, "02-PROJECTS", "01-engine", "trans", "cad", "m15m_envelope.step"), "m15m"))
    car = {}
    for asm in ("chassis", "bay", "unibody", "cabin"):
        p = os.path.join(OUT, asm + ".step")
        if os.path.exists(p):
            car.update(load(p, asm))
    print("crank height %.1f; car parts loaded: %d labels" % (CRANK_Z, len(car)))
    for pos, by in BELL_Y.items():
        print("\nposition %s: bell face y %.0f" % (pos, by))
        for row, (bodies, prefixes) in ROWS.items():
            best = None
            for bname in bodies:
                for sh in eng.get(bname, []):
                    s = sh.copy()
                    s.translate(FreeCAD.Vector(0, by, CRANK_Z))
                    for lab, shapes in car.items():
                        if not any(lab == pf or lab.startswith(pf + "-") for pf in prefixes):
                            continue
                        for cs in shapes:
                            g = gap(s, cs)
                            if best is None or g < best[0]:
                                best = (g, bname, lab, s.BoundBox, cs.BoundBox)
            if best:
                a, b = best[3], best[4]
                print("  %s  %7.1f  %s against %s   (engine y %.0f..%.0f z %.0f..%.0f; car y %.0f..%.0f z %.0f..%.0f)" % (
                    row, best[0], best[1], best[2], a.YMin, a.YMax, a.ZMin, a.ZMax, b.YMin, b.YMax, b.ZMin, b.ZMax))
            else:
                print("  %s  (nothing to measure)" % row)
    return 0


rc = main()
sys.stdout.flush()
os._exit(rc)
