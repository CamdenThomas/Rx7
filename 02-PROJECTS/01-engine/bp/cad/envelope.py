"""envelope.py - CX01: the BP's envelope as simple solids, from 01-engine `dims` (03-cad cad_plan CX01, 01-engine CD02).

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/01-engine/bp/cad/envelope.py

Reads 01-engine dims DM01 (bellhousing face to the pulley's back, the block), DM03 (to the pulley's
front), DM04 (pan bottom to cam cover top), DM07 (bore), DM09 (bore pitch), DM10 (deck length),
DM11 (to the front of the drive), DM12 (width across the manifolds), DM14 (crank axis to the deck,
Mazda's 221.5) through rx7.py, and 00-CAR specs
SP-1871 to SP-1912 only as the notes below say. Writes bp_envelope.step beside itself: one body per
block, head, cam cover, pan, intake, exhaust manifold, timing end, crank pulley, alternator.

The engine's frame: origin on the crank axis at the bellhousing face; y forward (to the pulley), x to
the engine's right, z up. The photos (00-CAR S-631) put the intake on the right and the exhaust on
the left. Figures no row gives are ESTIMATES named here (head 134 from Mazda's 133.8-134.0, the
widths): the envelope errs outward and every clearance against it carries 15 mm (D-651).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "02-PROJECTS", "03-cad", "model"))
import frame  # noqa: E402
import partlib as L  # noqa: E402

HEAD_H = 134.0        # deck to the cam carrier top: Mazda 133.8-134.0 (S-615 TD p.1110)
COVER_H = 32.0        # the cam cover above the head - estimate from photo 10
BLOCK_W, HEAD_W, PAN_W = 210.0, 215.0, 250.0     # estimates


def dims():
    rows = frame.sql("02-PROJECTS/01-engine", "select id, value_mm from dims where zone in ('bp','trans')")
    return {r["id"]: float(r["value_mm"]) for r in rows if r["value_mm"]}


def build(D):
    DECK_Z = D["DM14"]                          # crank axis to the deck, Mazda's
    block_len, pulley_front, overall = D["DM01"], D["DM03"], D["DM11"]
    deck = D["DM10"]
    top = DECK_Z + HEAD_H + COVER_H
    pan_z = top - D["DM04"]
    half_w = D["DM12"] / 2
    y0 = (block_len - deck) / 2 - 8             # the deck starts a little ahead of the bell face
    out = []
    out.append(("block", L.beam((0, 0, -100), (0, block_len - 20, -100), BLOCK_W, 2 * 100).fuse(
        L.beam((0, y0, 60), (0, y0 + deck, 60), BLOCK_W, DECK_Z - 60 + 1, up=(0, 0, 1)))))
    out.append(("head", L.beam((0, y0, DECK_Z + HEAD_H / 2), (0, y0 + deck, DECK_Z + HEAD_H / 2), HEAD_W, HEAD_H)))
    out.append(("cam cover", L.beam((0, y0 + 10, DECK_Z + HEAD_H + COVER_H / 2), (0, y0 + deck + 15, DECK_Z + HEAD_H + COVER_H / 2),
                                    HEAD_W - 25, COVER_H)))
    out.append(("pan", L.beam((0, 25, (pan_z - 100) / 2), (0, block_len - 30, (pan_z - 100) / 2), PAN_W, -100 - pan_z)))
    # the timing end: belt cover over the front, full height; the crank pulley ahead of it
    out.append(("timing end", L.beam((0, block_len - 20, (DECK_Z + HEAD_H) / 2 - 40), (0, block_len + 12, (DECK_Z + HEAD_H) / 2 - 40),
                                     HEAD_W - 20, DECK_Z + HEAD_H + 60)))
    out.append(("crank pulley", L.rod((0, block_len, 0), (0, pulley_front, 0), 70)))
    # the intake (right): runners out of the head's side and the plenum along them, the throttle body forward
    out.append(("intake", L.beam((HEAD_W / 2 + (half_w - HEAD_W / 2) / 2, y0 + 30, DECK_Z + 90),
                                 (HEAD_W / 2 + (half_w - HEAD_W / 2) / 2, overall - 30, DECK_Z + 90), half_w - HEAD_W / 2, 150)))
    # the exhaust manifold and its heat shield (left)
    out.append(("exhaust manifold", L.beam((-HEAD_W / 2 - (half_w - HEAD_W / 2) / 2, y0 + 40, DECK_Z + 40),
                                           (-HEAD_W / 2 - (half_w - HEAD_W / 2) / 2, y0 + deck - 40, DECK_Z + 40), half_w - HEAD_W / 2, 170)))
    # the alternator, low and forward on the left - placed from the photos, guess
    out.append(("alternator", L.rod((-150, block_len - 110, 40), (-150, block_len + 10, 40), 62)))
    return out


def main():
    D = dims()
    need = ["DM01", "DM03", "DM04", "DM09", "DM10", "DM11", "DM12", "DM14"]
    missing = [k for k in need if k not in D]
    if missing:
        print("dims rows missing: %s" % missing, file=sys.stderr)
        return 1
    shapes = build(D)
    L.write_step(os.path.join(HERE, "bp_envelope.step"), shapes)
    lo = [min(s.BoundBox.XMin for _, s in shapes), min(s.BoundBox.YMin for _, s in shapes), min(s.BoundBox.ZMin for _, s in shapes)]
    hi = [max(s.BoundBox.XMax for _, s in shapes), max(s.BoundBox.YMax for _, s in shapes), max(s.BoundBox.ZMax for _, s in shapes)]
    print("bp_envelope.step: %d bodies; box x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f" % (len(shapes), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    return 0


rc = main()
sys.stdout.flush()
os._exit(rc)
