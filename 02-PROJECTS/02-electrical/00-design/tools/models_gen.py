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
  apem-tll62-led     APEM TLL62 lit 6 x 6 tact, the white-LED A spec: the CUR's release keys (P199, D-752)
  eswitch-tl2230     E-Switch TL2230 DPDT pushbutton in its colours: the CUR's winks and hazard (P204, P226)
  alps-skrhabe010    ALPS SKRHABE010 4-way with push in its colours: the CUR's mirror control (P156)
  alps-ec09e1524417  ALPS EC09E1524417 9 mm vertical encoder with push, its shaft cut to EC09E_CUT: the CUR's screen knob (P219, D-759, D-761)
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


STEM = (0.93, 0.93, 0.90)         # a lit key's translucent stem, its white LED inside
STEEL = (0.62, 0.63, 0.65)        # a tact switch's cover, an encoder's frame and bushing


def tll62_led():
    """APEM TLL62 (00-CAR SP-8273, S-649 - TLL-6 A, the white-LED spec): a 6.1 square black base 3.5 tall under a steel
    cover to 4.8, the 2.9 x 4.04 stem to 7.0 with the LED in it; the switch's four legs bent down at (+-3.25, +-2.25),
    the LED's two leads at (0, +-2.5), 3.5 below the board. Origin = the stem's axis on the board's top."""
    base = box(-3.05, -3.05, 0.0, 3.05, 3.05, 3.5)
    cover = box(-3.05, -3.05, 3.5, 3.05, 3.05, 4.8).cut(box(-1.6, -2.15, 3.4, 1.6, 2.15, 4.9))
    stem = box(-1.45, -2.02, 3.5, 1.45, 2.02, 7.0)
    legs = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            legs.append(box(sx * 3.05 - (0.2 if sx > 0 else 0), sy * 2.25 - 0.35, 0.3, sx * 3.45 + (0.2 if sx < 0 else 0) * 0, sy * 2.25 + 0.35, 0.6)
                        if sx > 0 else box(-3.45, sy * 2.25 - 0.35, 0.3, -3.05, sy * 2.25 + 0.35, 0.6))
            legs.append(box(sx * 3.25 - 0.15, sy * 2.25 - 0.35, -3.5, sx * 3.25 + 0.15, sy * 2.25 + 0.35, 0.6))
    leads = [Part.makeCylinder(0.25, 3.5, V(0, y, -3.5)) for y in (-2.5, 2.5)]
    return [(base, NYLON), (cover, STEEL), (stem, STEM), (Part.makeCompound(legs + leads), TIN)]


WHITE = (0.94, 0.94, 0.92)        # the TL2230's upper housing and plunger (white nylon, E-Switch's photograph)


def tl2230():
    """E-Switch TL2230 (00-CAR SP-8284, S-663; the maker's photograph for its colours): a black base on four 0.75 feet,
    the white upper housing to 7.0, the white boss with its spring to 9.0, the 3.0 x 2.0 plunger with its 2.6 x 1.6 neck
    to 12.5; six pins on 2.0 in two rows 5.0 apart (along x, as the footprint), 3.5 below the board."""
    feet = [box(x0, y0, 0.0, x0 + 0.8, y0 + 0.8, 0.75) for x0 in (-3.5, 2.7) for y0 in (-3.5, 2.7)]
    base = box(-3.5, -3.5, 0.75, 3.5, 3.5, 3.6)
    for f in feet:
        base = base.fuse(f)
    upper = box(-3.5, -3.5, 3.6, 3.5, 3.5, 7.0).fuse(box(-2.0, -1.5, 7.0, 2.0, 1.5, 9.0))
    plunger = box(-1.5, -1.0, 9.0, 1.5, 1.0, 10.0).fuse(box(-1.3, -0.8, 10.0, 1.3, 0.8, 11.0)).fuse(box(-1.5, -1.0, 11.0, 1.5, 1.0, 12.5))
    pins = [box(x - 0.25, y - 0.15, -3.5, x + 0.25, y + 0.15, 0.75) for x in (-2.0, 0.0, 2.0) for y in (-2.5, 2.5)]
    return [(base, NYLON), (upper.fuse(plunger), WHITE), (Part.makeCompound(pins), TIN)]


def skrh():
    """ALPS SKRHABE010 (00-CAR SP-8285, the maker's STEP for its terminals): a black base under the steel cover to 1.8,
    the black stem - a 3.0 collar, then 2.15 square - to 5.0; three terminals each side on 1.425 out to 4.25, the
    frame's two tabs, the guide bosses (0.65 at +y, 0.95 at -y in the model, y up)."""
    base = box(-3.675, -3.75, 0.0, 3.675, 3.75, 1.2)
    base = base.fuse(Part.makeCylinder(0.325, 0.3, V(0, 1.9, -0.3))).fuse(Part.makeCylinder(0.475, 0.3, V(0, -1.9, -0.3)))
    cover = box(-3.675, -3.75, 1.2, 3.675, 3.75, 1.8).cut(Part.makeCylinder(1.7, 1.0, V(0, 0, 1.0)))
    stem = Part.makeCylinder(1.5, 1.05, V(0, 0, 1.8)).fuse(box(-1.075, -1.075, 2.85, 1.075, 1.075, 5.0))
    metal = [box(min(sx * 3.0, sx * 4.25), y - 0.35, 0.0, max(sx * 3.0, sx * 4.25), y + 0.35, 0.2)
             for sx in (-1, 1) for y in (-1.425, 0.0, 1.425)]
    metal += [box(-0.5, 3.58, 0.0, 0.5, 4.08, 1.8), box(-0.5, -4.08, 0.0, 0.5, -3.58, 1.8)]
    return [(base, NYLON), (cover, STEEL), (stem, NYLON), (Part.makeCompound(metal), TIN)]


EC09E_CUT = 22.3    # cur_assembly_params ENC_SHAFT_CUT: the CUR's shaft cut 1 mm inside its 10 x 5.5 knob (D-739, D-761)


def ec09e():
    """ALPS EC09E1524417 (00-CAR SP-8293, Drawing No.2): the black resin body 9.5 round to 3.0, the steel frame 10.5 across
    to 4.5 (its four tabs down through the board), the 7 mm bushing to 11.5, the 6 mm shaft to 24.5 with its 4.5 flat over
    the last 10; five terminals 3.5 below. Model frame: x right, y up (the drawing's, seen from the mounting side)."""
    body = Part.makeCylinder(4.75, 3.0, V(0, 0, 0))
    frame = box(-5.25, -5.25, 3.0, 5.25, 5.25, 4.5)
    for cx, cy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):          # its corners cut off: an octagon 10.5 across
        frame = frame.cut(box(cx * 5.25 - 1.6, cy * 5.25 - 1.6, 2.9, cx * 5.25 + 1.6, cy * 5.25 + 1.6, 4.6)
                          .rotate(V(cx * 5.25, cy * 5.25, 0), V(0, 0, 1), 45))
    bushing = Part.makeCylinder(3.5, 7.0, V(0, 0, 4.5))
    top = EC09E_CUT                                              # the shaft as cut for the CUR's knob, not the catalogue's 24.5
    shaft = Part.makeCylinder(3.0, top - 11.5, V(0, 0, 11.5)).cut(box(-3.1, 1.5, 14.5, 3.1, 3.1, top + 0.1))
    tabs = [box(x - 0.5, y - 0.3, -2.5, x + 0.5, y + 0.3, 3.0) if abs(x) < 1 else box(x - 0.3, y - 0.5, -2.5, x + 0.3, y + 0.5, 3.0)
            for x, y in ((-0.85, 5.1), (5.1, 0.85), (0.85, -5.1), (-5.1, -0.85))]
    pins = [box(x - 0.3, y - 0.15, -3.5, x + 0.3, y + 0.15, 0.5)
            for x, y in ((-4.4, -3.3), (3.9, 3.9), (3.9, -3.9), (-3.9, 3.9), (-2.4, -4.95))]
    return [(body, NYLON), (Part.makeCompound([frame] + tabs), STEEL), (bushing.fuse(shaft), STEEL), (Part.makeCompound(pins), TIN)]


MODELS = {
    "molex-43045-1212": lambda: microfit_vertical(6),
    "molex-43045-0212": lambda: microfit_vertical(1),
    "ti-rnx-vqfn14": vqfn14,
    "ti-tqfp64-pap": tqfp64,
    "lp-socket-1x24": lambda: lp_socket(24),
    "lp-socket-1x7": lambda: lp_socket(7),
    "lp-socket-1x6": lambda: lp_socket(6),
    "lp-socket-1x5": lambda: lp_socket(5),
    "apem-tll62-led": tll62_led,
    "eswitch-tl2230": tl2230,
    "alps-skrhabe010": skrh,
    "alps-ec09e1524417": ec09e,
}

for name, make in MODELS.items():
    write(name, make())
