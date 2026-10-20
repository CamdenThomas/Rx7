#!/usr/bin/env python3
"""cur_board_sch.py - draws the CUR board's KiCad project (Y71; rev 2.00 at Y109: D-721, D-722, D-752, D-753).

Owns (R6) nothing in the record. The circuit is control-unit-remote/data/cur_board_parts.py, which reads the record's
  cur_io      U1's light channels and U2's inputs, row for row (D-753)
  cavities    DP-CUR 1-9 - J1, the pigtail's pads: pad n is cavity n (1-4 the CU's I2C link, 5-9 the winks' and the
              hazard's lines to the distribution panel)
and the parts P156, P198, P199, P204, P219, P226, P249, P250, P274 (devices DV21, DV24, DV62). check.py --board cur-board
holds the sheet to them (check_cur_link, check_winks, check_cur_io).

This module also keeps the face's geometry (D-602): cur-face-concept.html geo(32), the screen knob over the mirror
control on the steering-wheel side, then the hazard across the top and the winks and releases in a 2 x 2 grid, one
1.6 mm gap everywhere. The board is the face's control area, 38.11 x 27.0 mm, its top-left corner at the face's
(2.0, 2.0) since D-759 (39.11 x 28.0, 0.2 clear of the shell's wall): every switch sits on its cap's centre. cur_board_pcb.py and cur_assembly.py read it from here.

The footprints are drawn here from the makers' drawings (00-CAR SP-8273, SP-8284, SP-8285): the TL2230 (winks and
hazard), the TLL62 (keys), the SKRH (mirror control); each carries its cap or well on F.Fab (dashed), which the
mock-up reads. The screen knob's (the ALPS EC09E1524417, D-759) from ALPS's drawing (SP-8293).

Run with KiCad's own Python (pcbnew), from anywhere:
    <kicad python> cur_board_sch.py sch      writes the symbols, the sheet, the footprints, the lib tables
    <kicad python> cur_board_sch.py pcb      reads the netlist kicad-cli exports, places, routes, pours
    <kicad python> cur_board_sch.py pro      (re)writes cur-board.kicad_pro from the face board's rules
"""
import json
import os
import re
import sys
import uuid as uuidlib

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
from check import parse_sexpr, kid, val  # noqa: E402
import parts as layout  # noqa: E402  (the module; parts() below is the part list)

NAME = "cur-board"
HERE = layout.cad_dir(NAME)          # the KiCad project's folder: everything this writes goes there
KICAD_SYMS = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/"
KICAD_FPS = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/"
PANEL_SYM = layout.board_file("cu-face-board", "kicad_sym")
ROOT_UUID = "6c1e7a52-3f0d-4b8e-9a2c-1d5e0f7b2a21"     # fixed so re-runs keep the footprint links
REV = "2.00"
DATE = "2026-10-20"


def uid(seed):
    return str(uuidlib.uuid5(uuidlib.NAMESPACE_URL, "rx7/left-plate/" + seed))


# ============================================================================================
# The geometry, from the face (D-602): cur-face-concept.html geo(32). Face millimetres from its
# top-left seen from the driver; the board's origin is the face's (BOARD_IN, BOARD_IN), x toward the
# centre stack, y down. F.Cu faces the driver.
# ============================================================================================
FACE_H = 32.0
EDGE, GAP, KEY_RATIO = 2.5, 1.6, 1.4
INNER = FACE_H - 2 * EDGE
KEY_H = (INNER - 2 * GAP) / 3                    # 7.933
KEY_W = KEY_H * KEY_RATIO                        # 11.107
HAZ_W = 2 * KEY_W + GAP                          # 23.813
KNOB_D = (INNER - GAP) / 2                       # 12.7, the screen knob and the mirror control's well
FACE_W = 2 * EDGE + KNOB_D + GAP + HAZ_W         # 43.113
BOARD_IN = 2.0                                   # the board's edge inside the face's: 0.2 clear of the shell's inner wall (D-759)
W, H = FACE_W - 2 * BOARD_IN, FACE_H - 2 * BOARD_IN   # the board: 39.113 x 28.0


def at_face(x, y):
    """Face millimetres -> board millimetres."""
    return (x - BOARD_IN, y - BOARD_IN)


_col = EDGE + KNOB_D / 2
_x0 = EDGE + KNOB_D + GAP
KNOB = at_face(_col, EDGE + KNOB_D / 2)                          # (6.85, 6.85)
STICK = at_face(_col, EDGE + KNOB_D + GAP + KNOB_D / 2)          # (6.85, 21.15)
_r0 = EDGE + KEY_H / 2
_r1 = _r0 + KEY_H + GAP
_r2 = _r1 + KEY_H + GAP
K1 = _x0 + KEY_W / 2 - BOARD_IN                  # left key column (20.353)
K2 = _x0 + KEY_W + GAP + KEY_W / 2 - BOARD_IN    # right key column (33.060)
HAZ = (_x0 + HAZ_W / 2 - BOARD_IN, _r0 - BOARD_IN)   # (26.707, 4.467)
WINK_Y, KEY_Y = _r1 - BOARD_IN, _r2 - BOARD_IN   # 14.0, 23.533
WELL_R = KNOB_D / 2
CORNER_R = 1.0
CAP_LED_DX = 4.6                                 # a wink's arrow LED inside its cap, clear of the TL2230's 7.0 body (Y112)
HAZ_LED_DX = 6.5                                 # the hazard's LED, inside its wide cap
J1_AT = (12.8, 18.3)                             # the pigtail's pad 1, on the row between the winks and the keys
J1_PITCH = 2.54

# The parts' bodies from the makers' drawings (00-CAR), drawn on F.Fab
WINK_BODY = (7.0, 7.0)       # P204 / P226: E-Switch TL2230, 7.0 square, 7.0 tall, the plunger's top 12.5 up (SP-8284)
HAZ_BODY = WINK_BODY
KEY_BODY = (6.1, 6.1)        # P199: APEM TLL62AW, 6.1 square, 7.0 tall with its stem (SP-8273)
STICK_BODY = (7.35, 7.5)     # P156: ALPS SKRHABE010, 7.35 x 7.5 x 1.8, its stem's top 5.0 up (SP-8285)
ENC_BODY = (11.5, 11.5)      # P219: ALPS EC09E1524417, 11.5 over its frame tabs, 4.5 tall (D-759, SP-8293)


# ============================================================================================
# Symbols
# ============================================================================================
def block(text, start):
    """The balanced s-expression starting at text[start] == '('."""
    depth, i, n, instr = 0, start, len(text), False
    while i < n:
        c = text[i]
        if instr:
            if c == "\\":
                i += 2
                continue
            if c == '"':
                instr = False
        elif c == '"':
            instr = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
        i += 1
    raise ValueError("unbalanced")


def lib_symbol(path, name):
    text = open(path, encoding="utf-8").read()
    m = re.search(r'\(symbol "%s"\s' % re.escape(name), text)
    if not m:
        raise KeyError(name)
    t = block(text, m.start())
    e = re.search(r'\(extends "([^"]+)"\)', t)
    if e:                                    # a derived symbol: the parent's body under this name
        base = lib_symbol(path, e.group(1))
        base = base.replace('(symbol "%s"' % e.group(1), '(symbol "%s"' % name, 1)
        base = base.replace('(symbol "%s_' % e.group(1), '(symbol "%s_' % name)
        base = re.sub(r'\(property "Value" "[^"]*"', '(property "Value" "%s"' % name, base, count=1)
        return base
    return t


SW_SKRH = '''(symbol "SW_SKRH"
		(pin_names (offset 1.016))
		(exclude_from_sim no) (in_bom yes) (on_board yes)
		(property "Reference" "SW" (at 0 8.89 0) (effects (font (size 1.27 1.27))))
		(property "Value" "SW_SKRH" (at 0 -8.89 0) (effects (font (size 1.27 1.27))))
		(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(property "Description" "ALPS SKRH 4-direction switch with centre push (00-CAR SP-8285): 1 A, 2 centre, 3 C, 4 B, 5 common, 6 D, each closing to the common; named by the direction each serves with the part turned 45 degrees clockwise seen from the front" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(symbol "SW_SKRH_0_1"
			(rectangle (start -7.62 6.35) (end 7.62 -6.35) (stroke (width 0.254) (type default)) (fill (type background)))
		)
		(symbol "SW_SKRH_1_1"
			(pin passive line (at -10.16 2.54 0) (length 2.54) (name "A_UP" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
			(pin passive line (at -10.16 0 0) (length 2.54) (name "PUSH" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
			(pin passive line (at -10.16 -2.54 0) (length 2.54) (name "C_LEFT" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
			(pin passive line (at 10.16 2.54 180) (length 2.54) (name "B_RIGHT" (effects (font (size 1.27 1.27)))) (number "4" (effects (font (size 1.27 1.27)))))
			(pin passive line (at 10.16 0 180) (length 2.54) (name "COM" (effects (font (size 1.27 1.27)))) (number "5" (effects (font (size 1.27 1.27)))))
			(pin passive line (at 10.16 -2.54 180) (length 2.54) (name "D_DOWN" (effects (font (size 1.27 1.27)))) (number "6" (effects (font (size 1.27 1.27)))))
		)
	)'''


def symbols():
    """name -> library text (unprefixed), every symbol the sheet uses."""
    import cu_face_board_sch as F          # its custom() draws the ESD clamp and the PEC11R encoder the same way
    out = {}
    for n in ("GND", "+3V3", "PWR_FLAG", "LED", "R", "C"):
        out[n] = lib_symbol(PANEL_SYM, n)
    out["Conn_01x09"] = lib_symbol(KICAD_SYMS + "Connector_Generic.kicad_sym", "Conn_01x09")
    out["SW_Push_DPDT"] = lib_symbol(KICAD_SYMS + "Switch.kicad_sym", "SW_Push_DPDT")   # 1 / 4 A (NC), 2 / 5 B, 3 / 6 C (NO)
    out["SW_Push_LED"] = lib_symbol(KICAD_SYMS + "Switch.kicad_sym", "SW_Push_LED")     # 1 / 2 the switch, 3 K, 4 A
    out["IS31FL3218-QF"] = lib_symbol(KICAD_SYMS + "Driver_LED.kicad_sym", "IS31FL3218-QF")
    out["PCA9555PW"] = lib_symbol(KICAD_SYMS + "Interface_Expansion.kicad_sym", "PCA9555PW")
    out["AP2112K-3.3"] = lib_symbol(KICAD_SYMS + "Regulator_Linear.kicad_sym", "AP2112K-3.3")
    out["SW_SKRH"] = SW_SKRH
    out["TPD2E2U06"] = F.custom("TPD2E2U06", "U", "TI TPD2E2U06 two-channel ESD clamp, SC-70 (DCK): 1 IO1, 2 IO2, 3 GND (00-CAR S-657)",
                                5.08, 2.54, [(-7.62, 1.27, 0, "IO1", "1"), (-7.62, -1.27, 0, "IO2", "2"), (7.62, 0, 180, "GND", "3")])
    out["RotaryEncoder_Switch"] = lib_symbol(KICAD_SYMS + "Device.kicad_sym", "RotaryEncoder_Switch")   # A, B, C, S1, S2
    return out


def pins_of(symtext):
    """[(number, name, x, y, angle)] in library coordinates (y up)."""
    tree = parse_sexpr(symtext)
    out = []

    def walk(node):
        for k in node[1:]:
            if not isinstance(k, list) or not k:
                continue
            if k[0] == "pin":
                at = kid(k, "at")
                out.append((val(k, "number"), val(k, "name"), float(at[1]), float(at[2]), int(float(at[3]))))
            elif k[0] == "symbol":
                walk(k)
    walk(tree)
    return out




def fmt(v):
    s = ("%.4f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s




# ============================================================================================
# Footprints drawn here from the makers' drawings, the body on F.Fab (solid), its cap or well on F.Fab
# (dashed) - the mock-up (tools/cur_assembly.py) reads the face from those
# ============================================================================================
def _fp(name, gen, descr, tags, attr, body_wh, cap_wh=None, well_r=None, pads="", extra="", note="", model=None):
    bw, bh = body_wh[0] / 2, body_wh[1] / 2
    u = lambda k: uid("%s.%s" % (name, k))
    g = []
    g.append('\t(fp_rect (start -%s -%s) (end %s %s) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab") (uuid "%s"))' % (fmt(bw), fmt(bh), fmt(bw), fmt(bh), u("body")))
    if cap_wh:
        cw, ch = cap_wh[0] / 2, cap_wh[1] / 2
        g.append('\t(fp_rect (start -%s -%s) (end %s %s) (stroke (width 0.1) (type dash)) (fill no) (layer "F.Fab") (uuid "%s"))' % (fmt(cw), fmt(ch), fmt(cw), fmt(ch), u("cap")))
    if well_r:
        g.append('\t(fp_circle (center 0 0) (end %s 0) (stroke (width 0.1) (type dash)) (fill no) (layer "F.Fab") (uuid "%s"))' % (fmt(well_r), u("well")))
    # no silk outline: the makers' pins cross their bodies' outlines, and the face covers the board (Y112)
    if model:                    # (the path under ${RX7_MODELS}, its lift in z, its turn about z)
        pads += '\n\t(model "${RX7_MODELS}/%s" (offset (xyz 0 0 %s)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 %s)))' % (
            model[0], fmt(model[1]), fmt(model[2]))
    return '''(footprint "%s"
	(version 20260206)
	(generator "%s")
	(layer "F.Cu")
	(descr "%s")
	(tags "%s")
	(property "Reference" "REF**" (at 0 -%s 0) (layer "F.Fab") (uuid "%s") (effects (font (size 0.8 0.8) (thickness 0.12))))
	(property "Value" "%s" (at 0 %s 0) (layer "F.Fab") (hide yes) (uuid "%s") (effects (font (size 0.8 0.8) (thickness 0.12))))
	(property "Datasheet" "" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "%s") (effects (font (size 1 1) (thickness 0.15))))
	(property "Description" "%s" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "%s") (effects (font (size 1 1) (thickness 0.15))))
	(attr %s)
%s
%s
%s
)
''' % (name, gen, descr, tags, fmt(bh + 1.0), u("r"), name, fmt(bh + 1.0), u("v"), u("d"), note, u("ds"), attr,
       "\n".join(g), extra, pads)


def _crtyd(name, x0, y0, x1, y1):
    return '\t(fp_rect (start %s %s) (end %s %s) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid "%s"))' % (
        fmt(x0), fmt(y0), fmt(x1), fmt(y1), uid(name + ".crtyd"))


def _crtyd_poly(name, pts):
    """A courtyard that follows a cross-shaped part (the SKRH: its pads out to the sides, its tabs up and down)."""
    xy = " ".join("(xy %s %s)" % (fmt(x), fmt(y)) for x, y in pts)
    return '\t(fp_poly (pts %s) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid "%s"))' % (xy, uid(name + ".crtyd"))


def _tht(name, num, x, y, size, drill, rect=False):
    return '\t(pad "%s" thru_hole %s (at %s %s) (size %s %s) (drill %s) (layers "*.Cu" "*.Mask") (remove_unused_layers no) (uuid "%s"))' % (
        num, "rect" if rect else "circle", fmt(x), fmt(y), fmt(size), fmt(size), fmt(drill), uid("%s.pad%s.%s.%s" % (name, num, x, y)))


def _smd(name, num, x, y, w, h):
    return '\t(pad "%s" smd roundrect (at %s %s) (size %s %s) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.25) (uuid "%s"))' % (
        num, fmt(x), fmt(y), fmt(w), fmt(h), uid("%s.pad%s.%s.%s" % (name, num, x, y)))



def _npth(name, x, y, d):
    return '\t(pad "" np_thru_hole circle (at %s %s) (size %s %s) (drill %s) (layers "*.Cu" "*.Mask") (uuid "%s"))' % (
        fmt(x), fmt(y), fmt(d), fmt(d), fmt(d), uid("%s.npth.%s.%s" % (name, x, y)))


def tl2230_fp(n, cap_wh, what):
    """E-Switch TL2230 (00-CAR SP-8284): six 0.80 holes, 1-2-3 then 4-5-6 on 2.0, the rows 5.0 apart; 7.0 square body."""
    pads = "\n".join(_tht(n, str(k), (k - 1) % 3 * 2.0 - 2.0, -2.5 if k <= 3 else 2.5, 1.4, 0.8, rect=(k == 1)) for k in range(1, 7))
    return _fp(n, "rx7-y109", "E-Switch TL2230 DPDT subminiature pushbutton (00-CAR SP-8284, S-663), %s: six 0.80 mm holes on 2.0 mm, "
               "rows 5.0 apart - 1 NC, 2 common, 3 NO and 4-6 the second pole; 7.0 x 7.0 body, the 3.0 x 2.0 plunger on the origin, "
               "its top 12.5 above the board. The cap on F.Fab (dashed). 3D: 03-cad eswitch-tl2230-eswitch" % what,
               "pushbutton DPDT TL2230 E-Switch", "through_hole", WINK_BODY, cap_wh=cap_wh, pads=pads,
               extra=_crtyd(n, -3.75, -3.75, 3.75, 3.75), note="maker's drawing, E-Switch TL2230",
               model=("rx7-drawn/eswitch-tl2230.step", 0, 0))   # drawn in its colours (the maker's STEP is in 03-cad, colourless)


def encoder_fp():
    """ALPS EC09E1524417 (00-CAR SP-8293): its holes seen from the mounting side, y turned to KiCad's (down)."""
    n = "RotaryEncoder_Alps_EC09E-Switch_Vertical"
    pads = [_tht(n, k, x, y, 1.6, 1.0, rect=(k == "A")) for k, x, y in
            (("A", -4.4, 3.3), ("B", 3.9, -3.9), ("C", 3.9, 3.9), ("S1", -3.9, -3.9), ("S2", -2.4, 4.95))]
    pads += [_tht(n, "MP", x, y, 2.0, 1.2) for x, y in ((-0.85, -5.1), (5.1, -0.85), (0.85, 5.1), (-5.1, 0.85))]
    pads.append(_npth(n, 0.0, 0.0, 2.0))
    return _fp(n, "rx7-y112", "ALPS EC09E1524417 9 mm vertical encoder with push (00-CAR SP-8293, S-672, Drawing No.2): terminals 1.0 - A, B, "
               "C the common, S1 = D and S2 = E the push - four 1.2 frame tabs soldered on a 10.2 square (pinwheel) and the 2.0 hole "
               "for its boss on the shaft's axis (the origin). Body 9.5 round, 11.5 over the tabs, 4.5 tall; the 6 mm shaft to 24.5. "
               "The knob's %s mm on F.Fab (dashed)" % fmt(KNOB_D),
               "encoder EC09E ALPS vertical push", "through_hole", ENC_BODY, well_r=KNOB_D / 2, pads="\n".join(pads),
               extra=_crtyd(n, -6.2, -6.2, 6.2, 6.2), note="maker's drawing, ALPS EC09E",
               model=("rx7-drawn/alps-ec09e1524417.step", 0, 0))


def key_fp():
    n = "SW_APEM_TLL62_LED"
    pads = [_tht(n, "1", -3.25, -2.25, 1.7, 1.0, rect=True), _tht(n, "1", 3.25, -2.25, 1.7, 1.0),
            _tht(n, "2", -3.25, 2.25, 1.7, 1.0), _tht(n, "2", 3.25, 2.25, 1.7, 1.0),
            _tht(n, "3", 0.0, 2.5, 1.3, 0.8), _tht(n, "4", 0.0, -2.5, 1.3, 0.8)]
    return _fp(n, "rx7-y109", "APEM TLL62 lit 6 x 6 tact, LED spec A (white: TLL62AW; 00-CAR SP-8273, S-649): the switch's four 1.0 mm "
               "holes on 6.5 x 4.5 (1 the pair at -y, 2 at +y), the LED's two 0.80 mm holes on the centre line 5.0 apart (3 K at +y, "
               "4 A at -y - the cathode's red mark confirm on the part). Origin = the stem's axis. The cap on F.Fab (dashed)",
               "tact switch LED TLL62 APEM", "through_hole", KEY_BODY, cap_wh=(KEY_W, KEY_H), pads="\n".join(pads),
               extra=_crtyd(n, -4.35, -3.4, 4.35, 3.4), note="maker's drawing, APEM TL(L)-6",
               model=("rx7-drawn/apem-tll62-led.step", 0, 0))


def stick_fp():
    n = "SW_ALPS_SKRHABE010"
    pads = [_smd(n, k, x, y, 1.35, 0.9) for k, x, y in (("1", -3.575, -1.425), ("2", -3.575, 0.0), ("3", -3.575, 1.425),
                                                         ("4", 3.575, -1.425), ("5", 3.575, 0.0), ("6", 3.575, 1.425))]
    pads += [_smd(n, "", 0.0, -4.05, 2.0, 1.8), _smd(n, "", 0.0, 4.05, 2.0, 1.8),
             _npth(n, 0.0, -1.9, 0.75), _npth(n, 0.0, 1.9, 1.05)]
    return _fp(n, "rx7-y109", "ALPS SKRHABE010 4-direction switch with centre push (00-CAR SP-8285, S-664): pads 1 A, 2 centre, 3 C down the "
               "left, 4 B, 5 common, 6 D down the right on 1.425 (the terminals' places read off ALPS's STEP), the frame's two tabs, "
               "the guide bosses' 0.75 and 1.05 holes 3.8 apart. Its directions lie on its diagonals: placed at -45 degrees, A is up. "
               "The face's %s mm well on F.Fab (dashed). 3D: 03-cad alps-skrhabe010-alps" % fmt(KNOB_D),
               "4-way switch push SKRH ALPS", "smd", STICK_BODY, well_r=WELL_R, pads="\n".join(pads),
               extra=_crtyd_poly(n, [(-1.2, -5.2), (1.2, -5.2), (1.2, -4.0), (3.9, -4.0), (3.9, -2.1), (4.5, -2.1), (4.5, 2.1),
                                     (3.9, 2.1), (3.9, 4.0), (1.2, 4.0), (1.2, 5.2), (-1.2, 5.2), (-1.2, 4.0), (-3.9, 4.0),
                                     (-3.9, 2.1), (-4.5, 2.1), (-4.5, -2.1), (-3.9, -2.1), (-3.9, -4.0), (-1.2, -4.0)]),
               note="maker's drawing and STEP, ALPS SKRH", model=("rx7-drawn/alps-skrhabe010.step", 0, 0))


def pigtail_fp():
    n = "Pigtail_SolderPads_1x09_P2.54mm"
    pads = [_tht(n, str(i + 1), i * J1_PITCH, 0, 1.7, 1.1, rect=(i == 0)) for i in range(9)]
    w = 8 * J1_PITCH
    return '''(footprint "%s"
	(version 20260206)
	(generator "rx7-y71")
	(layer "F.Cu")
	(descr "The CUR's pigtail (P200, D-615): nine 20 AWG conductors soldered into 1.1 mm plated holes on 2.54 mm, entered from the back, pad n = DP-CUR n; strain relief by the rear grommet and potting - confirm. Origin = pad 1")
	(tags "pigtail solder wire pads")
	(property "Reference" "REF**" (at %s -2.2 0) (layer "F.Fab") (uuid "%s") (effects (font (size 0.8 0.8) (thickness 0.12))))
	(property "Value" "%s" (at %s 2.2 0) (layer "F.Fab") (hide yes) (uuid "%s") (effects (font (size 0.8 0.8) (thickness 0.12))))
	(property "Datasheet" "" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "%s") (effects (font (size 1 1) (thickness 0.15))))
	(property "Description" "" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "%s") (effects (font (size 1 1) (thickness 0.15))))
	(attr through_hole)
	(fp_rect (start -1.1 -1.1) (end %s 1.1) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid "%s"))
	(fp_rect (start -1.0 -1.0) (end %s 1.0) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab") (uuid "%s"))
%s
)
''' % (n, fmt(w / 2), uid(n + "r"), n, fmt(w / 2), uid(n + "v"), uid(n + "d"), uid(n + "ds"),
       fmt(w + 1.1), uid(n + "cy"), fmt(w + 1.0), uid(n + "fab"), "\n".join(pads))


def write(path, text):
    with open(os.path.join(HERE, path), "w", encoding="utf-8") as f:
        f.write(text)


def by_number(syms, parts):
    """A part list may key a pin by its name (U1: 'OUT5'): every pin of that name takes the net."""
    for ref, p in parts.items():
        plist = pins_of(syms[p["sym"]])
        nums = {num for num, *_r in plist}
        out = {}
        for k, net in p["nets"].items():
            if k in nums:
                out[k] = net
            else:
                hits = [num for num, name, *_r in plist if name == k]
                if not hits:
                    raise KeyError("%s: no pin numbered or named %s" % (ref, k))
                for num in hits:
                    out[num] = net
        p["nets"] = out


OLD_FPS = ("RotaryEncoder_Bourns_Vertical_PEC11R-4xxxF-Sxxxx", "WinkSwitch_P204_SPDT_Placeholder", "HazardSwitch_P226_Latching_Placeholder", "SW_PUSH_TL3342_Placeholder",
           "Thumbstick_SKRH_4Way_Push_Placeholder", "ScreenKnob_Encoder9mm_Placeholder")
GROUPS = [
    ("1 Pigtail", "J1 - the pigtail's nine pads, DP-CUR 1-9 (D-604, D-721)", [
        "1-4 the CU's I2C link and +5V_PNL, clamped by U4 / U5 at the pads (about a metre of harness); 5-9 the winks' and",
        "the hazard's own lines to the distribution panel - they wake the car while the CU sleeps."]),
    ("2 Winks and hazard", "The winks and the hazard - E-Switch TL2230s on the distribution panel's ground (D-499, D-586, D-722)", [
        "Each wink's NC pole to K1 / K2's input, its NO through 18 k / 33 k onto A8; the hazard latches through 4.7 k with",
        "its 47 k baseline. Their commons are DP-CUR 8, never this board's GND; the second poles are open (D-753)."]),
    ("3 Keys and controls", "The keys, the mirror control and the screen knob - read by U2 (cur_io)", [
        "Each closes its expander line to GND. The keys' white LEDs on U1 OUT3 / OUT4. The screen knob's encoder is",
        "the ALPS EC09E1524417 (D-759), on its shaft through the face."]),
    ("4 Lights", "U1 IS31FL3218 at 0x54 - the CUR's lights (cur_io U1)", [
        "Anodes on +5V_PNL, 7.6 mA a channel: the wink arrows OUT1 / 2, the hazard OUT6, the mirror OUT13, the knob OUT14."]),
    ("5 Expander", "U2 PCA9555PW at 0x20 on its own 3.3 V (cur_io U2)", [
        "VDD 3.3 V from U3 so its inputs read the CU's 3.3 V bus; INT open - the CU polls it."]),
]


def gen_sch():
    import importlib.util
    import sheet_gen as S
    path = os.path.join(os.path.dirname(HERE), "..", "data", "cur_board_parts.py")
    spec = importlib.util.spec_from_file_location("cur_board_parts", os.path.normpath(path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    parts = m.PARTS
    syms = symbols()
    by_number(syms, parts)
    write(NAME + ".kicad_sym", S.sym_lib_text(syms))
    for fp_name in OLD_FPS:                     # Y71's placeholders, replaced by the makers' parts (Y109)
        p = os.path.join(HERE, "cur-board.pretty", fp_name + ".kicad_mod")
        if os.path.exists(p):
            os.remove(p)
    write("cur-board.pretty/SW_E-Switch_TL2230_DPDT.kicad_mod", tl2230_fp("SW_E-Switch_TL2230_DPDT", (KEY_W, KEY_H), "the winks"))
    write("cur-board.pretty/SW_E-Switch_TL2230_DPDT_Hazard.kicad_mod",
          tl2230_fp("SW_E-Switch_TL2230_DPDT_Hazard", (HAZ_W, KEY_H), "the hazard, under the wide cap"))
    write("cur-board.pretty/SW_APEM_TLL62_LED.kicad_mod", key_fp())
    write("cur-board.pretty/SW_ALPS_SKRHABE010.kicad_mod", stick_fp())
    write("cur-board.pretty/Pigtail_SolderPads_1x09_P2.54mm.kicad_mod", pigtail_fp())
    write("cur-board.pretty/RotaryEncoder_Alps_EC09E-Switch_Vertical.kicad_mod", encoder_fp())
    sh = S.Sheet(NAME, ROOT_UUID, "A2", "CUR board - the Control Unit Remote's controls and lights (Y109)", REV, DATE, [
        "Drawn by tools/cur_board_sch.py from control-unit-remote/data/cur_board_parts.py - edit the list, never this sheet.",
        "The record wins: DP-CUR 1-9 (J1), cur_io (U1, U2), DV21 / DV24 / DV62; check.py --board cur-board.",
        "The makers' parts: D-722, D-752 (00-CAR SP-8273, SP-8284 to SP-8292); the screen knob the ALPS EC09E1524417 (D-759).",
        "Rev %s: Y71's placeholders replaced by the makers' parts (Y109)." % REV],
        syms, ("GND", "+3V3"), NAME)
    sh.layout(parts, GROUPS, ("GND", "+5V_PNL"))           # +3V3 is U3's output
    write(NAME + ".kicad_sch", sh.text_out())
    write("sym-lib-table", '(sym_lib_table\n\t(version 7)\n\t(lib (name "%s")(type "KiCad")(uri "${KIPRJMOD}/%s.kicad_sym")(options "")(descr "Every symbol this schematic uses, kept with the project"))\n)\n' % (NAME, NAME))
    write("fp-lib-table", '(fp_lib_table\n\t(version 7)\n\t(lib (name "%s")(type "KiCad")(uri "${KIPRJMOD}/%s.pretty")(options "")(descr "Footprints drawn for the CUR from the makers drawings, and the pigtail pads"))\n)\n' % (NAME, NAME))
    print("wrote %s.kicad_sch: %d parts" % (NAME, len(parts)))


def gen_pro():
    """The face board's project file, its rules kept, renamed, one net class (Default, 0.25 mm, 0.6 / 0.3 vias)."""
    pro = json.load(open(layout.board_file("cu-face-board", "kicad_pro"), encoding="utf-8"))
    pro["meta"]["filename"] = NAME + ".kicad_pro"
    pro["net_settings"]["classes"] = [c for c in pro["net_settings"]["classes"] if c["name"] == "Default"]
    # the CUR's board is 38 x 27, both sides populated: finer rules than the face board's, inside a standard
    # two-layer process (JLCPCB: 0.127 mm track and space, 0.3 / 0.15 mm vias) - Y71
    for c in pro["net_settings"]["classes"]:
        c.update({"clearance": 0.15, "track_width": 0.2, "via_diameter": 0.5, "via_drill": 0.25})
    rules = pro["board"]["design_settings"]["rules"]
    rules.update({"min_clearance": 0.15, "min_track_width": 0.15, "min_via_diameter": 0.45, "min_through_hole_diameter": 0.25,
                  "min_hole_clearance": 0.2, "min_hole_to_hole": 0.25})
    pro["net_settings"]["netclass_patterns"] = []
    pro["schematic"]["top_level_sheets"] = [{"filename": NAME + ".kicad_sch", "name": NAME, "uuid": ROOT_UUID}]
    pro["schematic"]["used_designators"] = ""
    pro["sheets"] = [[ROOT_UUID, NAME]]
    pro["board"]["design_settings"]["drc_exclusions"] = []
    with open(os.path.join(HERE, NAME + ".kicad_pro"), "w", encoding="utf-8") as f:
        json.dump(pro, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "sch"
    if what == "sch":
        gen_sch()
    elif what == "pro":
        gen_pro()
    elif what == "pcb":
        import cur_board_pcb  # noqa: F401  (the board half, below)
        cur_board_pcb.main()
    else:
        print(__doc__)
        sys.exit(3)
