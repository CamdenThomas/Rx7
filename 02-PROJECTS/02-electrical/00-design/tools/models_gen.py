#!/usr/bin/env python3
"""models_gen.py - the 3D models this machine's KiCad library lacks, drawn here from the makers' drawings and written
as coloured STEPs into 03-cad's library (RX7_MODELS/rx7-drawn, out of git like the rest of it): rerun on any clone.

    RX7_MODELS_GEN=1 /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd tools/models_gen.py

Each model sits in its KiCad footprint's frame (x right, y up = KiCad's -y, z up from the board's top; origin as the
footprint's): the boards' STEPs and glbs pick them up through du_carrier_pcb.py's MODEL_OF. FreeCAD's console writes
STEP without colour, so each solid's colour is written into the file afterwards as the STYLED_ITEMs KiCad reads.

  molex-43045-1212   Micro-Fit 3.0 vertical header, 2 x 6 (Molex SD-43045-xx12): the DU's J1 / J3 (D-743)
  molex-43045-0212   the same, 2 x 1: the DU's J2 (D-744)
  ti-rnx-vqfn14      TI's RNX0012C VQFN-14 2 x 3: the LMR36015 (U1 on the DU and the CU)
  ti-tqfp64-pap      TI's PAP TQFP-64 10 x 10 with its exposed pad: the TFP410 on the HDMI bridge
  lp-socket-1xN      a 3.5 mm low-profile 0.1 in female socket strip, N = 24, 7, 6, 5: the DU's modules (D-746, P277's kind)
Owns no fact of the record.
"""
import os
import re
import sys

import FreeCAD
import Part

V = FreeCAD.Vector
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(ROOT, "02-PROJECTS", "03-cad", "model", "library", "electrical", "rx7-drawn")

NYLON = (0.06, 0.06, 0.07)          # Micro-Fit's black glass-filled nylon
GOLD = (0.83, 0.68, 0.31)           # the contacts' gold flash
TIN = (0.80, 0.80, 0.78)            # the tails and leads, tin
MOLD = (0.10, 0.10, 0.11)           # an IC's epoxy
PAD = (0.75, 0.75, 0.73)            # an exposed pad


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def microfit_vertical(cols):
    """Molex 43045-xx12, vertical, two rows at 3.0 (pin 1 at the origin, the second row at KiCad y + 3 = model -3),
    cols columns at 3.0 along x: the housing 3.3 longer than the pins' span, 9.6 across, 9.4 tall; twelve square
    cavities open at the top with the D-shaped polarising corners on alternate ones; the latch ramp on the second
    row's side; the two plastic pegs into the board's NPTH (x -3 and the last column + 3, y -3.94)."""
    span = (cols - 1) * 3.0
    x0, x1 = -3.15, span + 3.15
    y0, y1 = -3.0 - 3.3, 0.0 + 3.0                  # 9.3 across, the latch side at y0
    h = 9.4
    housing = box(x0, y0, 0.0, x1, y1, h)
    housing = housing.cut(box(x0 + 1.0, y0 + 1.0, -0.1, x1 - 1.0, y1 - 1.0, 0.6))     # its standoff relief underneath
    pins = []
    for c in range(cols):
        for r in range(2):
            x, y = c * 3.0, -3.0 * r
            cav = box(x - 1.3, y - 1.3, 2.4, x + 1.3, y + 1.3, h + 0.1)
            if (c + r) % 2:                         # the polarising chamfered corners (the cavity's D shape)
                cav = cav.fuse(box(x - 1.3, y + 0.6, 2.4, x - 0.6, y + 1.3, h + 0.1))
            else:
                cav = cav.fuse(box(x - 1.3, y - 1.3, 2.4, x - 0.6, y - 0.6, h + 0.1).fuse(
                      box(x + 0.6, y - 1.3, 2.4, x + 1.3, y - 0.6, h + 0.1)))
            housing = housing.cut(cav)
            pins.append(box(x - 0.32, y - 0.32, 2.4, x + 0.32, y + 0.32, 7.2))        # the contact in its cavity
            pins.append(box(x - 0.32, y - 0.32, -3.0, x + 0.32, y + 0.32, 2.4))       # its tail through the board
    xm = span / 2.0
    ramp = Part.makePolygon([V(xm - 1.6, y0, 4.6), V(xm - 1.6, y0 - 1.2, 7.4), V(xm - 1.6, y0, 8.4), V(xm - 1.6, y0, 4.6)])
    ramp = Part.Face(ramp).extrude(V(3.2, 0, 0))
    housing = housing.fuse(ramp)
    for px in (-3.0, span + 3.0):
        housing = housing.fuse(Part.makeCylinder(1.1, 3.0, V(px, -3.94, -2.9), V(0, 0, 1)))
    gold = Part.makeCompound([p for i, p in enumerate(pins) if i % 2 == 0])
    tin = Part.makeCompound([p for i, p in enumerate(pins) if i % 2 == 1])
    return [(housing, NYLON), (gold, GOLD), (tin, TIN)]


def vqfn14():
    """TI RNX0012C: 2.0 x 3.0 x 0.9, its terminals along the long sides, the exposed pads underneath (centred)."""
    body = box(-1.0, -1.5, 0.02, 1.0, 1.5, 0.9)
    leads = []
    for i in range(6):
        y = -1.25 + i * 0.5
        for side in (-1, 1):
            leads.append(box(side * 1.0 - (0.2 if side > 0 else 0.0), y - 0.12, 0.0, side * 1.0 + (0.0 if side > 0 else 0.2), y + 0.12, 0.2))
    leads.append(box(-0.12, -0.9, 0.0, 0.12, 0.9, 0.02))
    return [(body, MOLD), (Part.makeCompound(leads), PAD)]


def write(name, parts):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".step")
    comp = Part.makeCompound([s for s, _c in parts])
    comp.exportStep(path)
    colour_step(path, [(s, c) for s, c in parts])
    print("wrote", os.path.relpath(path, ROOT))


def colour_step(path, parts):
    """Write a STYLED_ITEM per MANIFOLD_SOLID_BREP into the STEP, in the order the solids were written (each part's
    solids in turn), and one presentation representation that holds them - the AP214 colours KiCad reads."""
    txt = open(path, encoding="utf-8", errors="replace").read()
    solids = [int(m.group(1)) for m in re.finditer(r"#(\d+)\s*=\s*MANIFOLD_SOLID_BREP", txt)]
    ctx = re.search(r"#(\d+)\s*=\s*\(\s*GEOMETRIC_REPRESENTATION_CONTEXT", txt)
    ctx = int(ctx.group(1)) if ctx else int(re.search(r"#(\d+)\s*=\s*\(.*?GEOMETRIC_REPRESENTATION_CONTEXT", txt, re.S).group(1))
    colours = []
    for s, c in parts:
        colours += [c] * len(s.Solids)
    if len(colours) != len(solids):
        raise SystemExit("%s: %d solids written, %d coloured" % (path, len(solids), len(colours)))
    n = max(int(x) for x in re.findall(r"#(\d+)\s*=", txt)) + 1
    ents, styled = [], []
    cache = {}
    for sid, c in zip(solids, colours):
        if c not in cache:
            a, b, d, e, f, g, h = range(n, n + 7)
            n += 7
            ents += ["#%d = COLOUR_RGB('',%.4f,%.4f,%.4f);" % ((a,) + c), "#%d = FILL_AREA_STYLE_COLOUR('',#%d);" % (b, a),
                     "#%d = FILL_AREA_STYLE('',(#%d));" % (d, b), "#%d = SURFACE_STYLE_FILL_AREA(#%d);" % (e, d),
                     "#%d = SURFACE_SIDE_STYLE('',(#%d));" % (f, e), "#%d = SURFACE_STYLE_USAGE(.BOTH.,#%d);" % (g, f),
                     "#%d = PRESENTATION_STYLE_ASSIGNMENT((#%d));" % (h, g)]
            cache[c] = h
        ents.append("#%d = STYLED_ITEM('color',(#%d),#%d);" % (n, cache[c], sid))
        styled.append(n)
        n += 1
    ents.append("#%d = MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',(%s),#%d);"
                % (n, ",".join("#%d" % s for s in styled), ctx))
    i = txt.rindex("ENDSEC;", 0, txt.index("END-ISO-10303-21"))
    open(path, "w", encoding="utf-8").write(txt[:i] + "\n".join(ents) + "\n" + txt[i:])


def tqfp64():
    """TI PAP: a 10 x 10 x 1.0 body standing 0.1 off the board, sixteen gull-wing leads a side at 0.5 (0.22 wide,
    12.0 tip to tip), the exposed pad under it - centred on the origin, as KiCad's footprint."""
    body = box(-5.0, -5.0, 0.1, 5.0, 5.0, 1.1)
    leads = []

    for i in range(16):
        u = -3.75 + i * 0.5
        for sgn in (-1, 1):
            # along x: the foot from 5.4 to 6.0 out, the riser at 5.25-5.4, the shoulder 5.0-5.4 at the body's middle
            for (a0, a1, z0, z1) in ((5.4, 6.0, 0.0, 0.15), (5.25, 5.4, 0.0, 0.6), (5.0, 5.4, 0.45, 0.6)):
                lo, hi = sorted((sgn * a0, sgn * a1))
                leads.append(box(lo, u - 0.11, z0, hi, u + 0.11, z1))   # the left / right sides
                leads.append(box(u - 0.11, lo, z0, u + 0.11, hi, z1))   # the top / bottom sides
    leads.append(box(-4.0, -4.0, 0.0, 4.0, 4.0, 0.1))                    # the exposed pad
    return [(body, MOLD), (Part.makeCompound(leads), TIN)]


def lp_socket(n):
    """A low-profile female strip, 3.5 tall, its pins along KiCad's +y (model -y) at 2.54 from pin 1 at the origin:
    the black body with a square entry over each pin, the gold contact inside, the tin tail through the board."""
    y0, y1 = -(n - 1) * 2.54 - 1.27, 1.27
    body = box(-1.27, y0, 0.0, 1.27, y1, 3.5)
    gold, tin = [], []
    for i in range(n):
        y = -i * 2.54
        body = body.cut(box(-0.5, y - 0.5, 1.0, 0.5, y + 0.5, 3.6))
        gold.append(box(-0.35, y - 0.35, 1.0, 0.35, y + 0.35, 1.6))
        tin.append(box(-0.3, y - 0.3, -3.0, 0.3, y + 0.3, 1.0))
    return [(body, NYLON), (Part.makeCompound(gold), GOLD), (Part.makeCompound(tin), TIN)]


MODELS = {
    "molex-43045-1212": lambda: microfit_vertical(6),
    "molex-43045-0212": lambda: microfit_vertical(1),
    "ti-rnx-vqfn14": vqfn14,
    "ti-tqfp64-pap": tqfp64,
    "lp-socket-1x24": lambda: lp_socket(24),
    "lp-socket-1x7": lambda: lp_socket(7),
    "lp-socket-1x6": lambda: lp_socket(6),
    "lp-socket-1x5": lambda: lp_socket(5),
}

for name, make in MODELS.items():
    write(name, make())
