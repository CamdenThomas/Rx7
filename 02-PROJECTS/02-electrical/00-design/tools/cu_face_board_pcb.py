#!/usr/bin/env python3
"""cu_face_board_pcb.py - lays out the CU face board (work row Y102; D-705, D-706, D-713, D-714, D-718).

Run with KiCad's own Python:
    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 cu_face_board_pcb.py

Owns no fact. The board is 170 x 19.4 (cu_assembly_params PANEL_W / PANEL_H), centred behind the 171 x 22 face
and held to it by the three encoders' bushing nuts (PANEL_FIX "bushings"). Every control stands on its hole: the
face's controls are cu_assembly_params.CONTROLS (the concept page's geo(22): x from the face's centre line, z down
from its top edge), so on the board x = 85 + face x and y = face z - 1.3. The lights around the knobs follow the
concept page: the ring 1.2 wide round the centre knob, the six level dots at 35, 55 and 75 degrees each side of a
seat knob's top at 8.5 from its shaft - the ring's side lights at 9.5, clear of the encoder's tabs, the 75-degree
dots turned upright beside them; printed light pipes carry each to its mark on the face (Y103). The rest of the
parts are placed behind (B.Cu) by board_gen.py near what they connect to, then routed, poured and DRC-checked.
"""
import importlib.util
import math
import os
import shutil
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import board_gen as BG  # noqa: E402

DESIGN = os.path.dirname(TOOLS)
CAD = os.path.join(DESIGN, "control-unit", "cad", "cu-face-board")
SCRATCH = os.environ.get("RX7_SCRATCH", "/private/tmp/rx7-board")
PARAMS = os.path.join(DESIGN, "control-unit", "data", "cu_assembly_params.py")
W, H = 170.0, 19.4
OFF_X, OFF_Y = 85.0, 1.3            # the face's centre line and its top edge, in board millimetres


def controls():
    spec = importlib.util.spec_from_file_location("cu_assembly_params", PARAMS)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return {name: (x + OFF_X, z - OFF_Y) for name, _kind, x, z, _size in m.CONTROLS}


POCKET_X = 6.2            # a USB-C pocket's axis on the board (the face's -78.8 / +78.8, cu_assembly_params CONTROLS)
POCKET_GLOW_Y = 15.5      # below the strip's shadow on the board (its lower edge about 13.6) and inside the pocket (to 16.7)


def placement():
    c = controls()
    wl, sl, scr, keys, ck, sr, wr = (c["window switch left"], c["seat knob left"], c["screen"], c["key grid"],
                                     c["centre knob"], c["seat knob right"], c["window switch right"])
    cy = keys[1]
    up, dn = cy - 4.7, cy + 4.7                     # a rocker's ends and the key grid's rows (the 8 x 9 caps, D-707)
    half = 3.55                                     # the two switches under a rocker end, side by side,
    out = 0.2                                       # the pair 0.2 toward the pocket: the 75-degree dot beside it
    kx0, kx1 = keys[0] - 4.2, keys[0] + 4.2
    P = [
        # D-714 tag 4: fan mode and recirculate on top, rear defog and mirror defog below
        ("SW2", kx0, up, 0, "F"), ("SW3", kx1, up, 0, "F"), ("SW1", kx0, dn, 0, "F"), ("SW4", kx1, dn, 0, "F"),
        # a rocker end's two switches side by side, turned a quarter so their pins run up and down
        ("SW5", wl[0] - out - half, up, 90, "F"), ("SW6", wl[0] - out + half, up, 90, "F"),      # driver up
        ("SW7", wl[0] - out - half, dn, 90, "F"), ("SW8", wl[0] - out + half, dn, 90, "F"),      # driver down
        ("SW9", wr[0] + out - half, up, 90, "F"), ("SW10", wr[0] + out + half, up, 90, "F"),     # passenger up
        ("SW11", wr[0] + out - half, dn, 90, "F"), ("SW12", wr[0] + out + half, dn, 90, "F"),    # passenger down
        ("SW13", ck[0], ck[1], 0, "F"),
        ("SW14", sl[0], sl[1], 0, "F"), ("SW15", sr[0], sr[1], 0, "F"),
        # the ring's four on the diagonals at 9.5 (panel_lights OUT10-13): the encoder's pins stand above and
        # below its shaft and its tabs at its sides
        ("LED1", ck[0] + 6.72, ck[1] - 6.72, 45, "F"), ("LED2", ck[0] + 6.72, ck[1] + 6.72, 135, "F"),
        ("LED3", ck[0] - 6.72, ck[1] + 6.72, 45, "F"), ("LED4", ck[0] - 6.72, ck[1] - 6.72, 135, "F"),
        # the screen's flex, folded back under the panel's right end (SP-8276: 21 beyond the glass)
        ("J2", scr[0] + 15.3, scr[1], 90, "F"),
        # the pockets' ends (D-738, D-740): the strip's six wires on a column of pads at the very end of the front,
        # beside the strip (which stands in front of the board, 2 mm off it); the soldered lead's pads behind; the glow
        # LED on the front under the pocket's mouth, below the strip
        ("J3", 1.45, cy, 0, "F"), ("J4", W - 1.45, cy, 0, "F"),
        ("J5", 3.2, cy, 0, "B"), ("J6", W - 3.2, cy, 0, "B"),
        ("LED17", POCKET_X, POCKET_GLOW_Y, 0, "F"), ("LED18", W - POCKET_X, POCKET_GLOW_Y, 0, "F"),
    ]
    for base, (sx, sy) in ((5, sl), (11, sr)):      # the level dots: cool 3, 2, 1, heat 1, 2, 3 (OUT24-35)
        for i, a in enumerate((-75, -55, -38, 38, 55, 75)):    # the concept's 35 eased to 38: clear of the LED pins
            r = 8.8 if abs(a) == 75 else 8.5         # the outermost two clear of the tabs' slots
            x, y = sx + r * math.sin(math.radians(a)), sy - r * math.cos(math.radians(a))
            P.append(("LED%d" % (base + i), x, y, 90 if abs(a) == 75 else 0, "F"))
    return P


def rules():
    """The face board's rules, written into its own .kicad_pro (Y102): a 0.5 mm-pitch FFC and a TQFP on a
    19.4 mm board want a fine standard process - 0.15 mm track and space, 0.45 / 0.25 vias (the CUR board's,
    cur_board_sch.gen_pro, inside JLCPCB's 0.127 / 0.3 / 0.15); the lights' +5V_PNL keeps 0.3."""
    import json
    p = os.path.join(CAD, "cu-face-board.kicad_pro")
    pro = json.load(open(p, encoding="utf-8"))
    for c in pro["net_settings"]["classes"]:
        if c["name"] == "Default":
            c.update({"clearance": 0.15, "track_width": 0.15, "via_diameter": 0.45, "via_drill": 0.25})
        else:
            c.update({"clearance": 0.15, "via_diameter": 0.6, "via_drill": 0.3})
    pro["board"]["design_settings"]["rules"].update({"min_clearance": 0.15, "min_track_width": 0.15, "min_via_diameter": 0.45,
                                                      "min_through_hole_diameter": 0.25, "min_hole_clearance": 0.2,
                                                      "min_hole_to_hole": 0.25, "min_copper_edge_clearance": 0.5})
    with open(p, "w", encoding="utf-8") as f:
        json.dump(pro, f, indent=2)
        f.write("\n")


def cfg():
    return dict(name="cu-face-board", cad=CAD, work=os.path.join(SCRATCH, "cu-face-board"), w=W, h=H, corner=1.0, layers=4,
                planes={}, fixed=placement(), auto_side={}, auto_default="B",
                default_target=(W / 2, H / 2), holes=[], keepouts=[],
                texts=[("CU face rev 1.10", 64.0, 17.6, "B", 0.8)],
                title="CU face board - the controls, lights and screen behind the face (Y102, Y143)", rev="1.10", date="2026-10-19",
                comments=["170 x 19.4 behind the 171 x 22 face, held by the encoders' nuts (D-705, D-706)",
                          "Drawn by tools/cu_face_board_pcb.py from the sheet; placeholders confirm (R11)"],
                passes="12", timeout=1800)


def main():
    rules()
    c = cfg()
    out, left, problems, _board = BG.build(c)
    if problems.get("unplaced"):
        print("could not place:", problems["unplaced"])
        return 1
    rep = BG.drc(c, out)
    s = BG.summary(rep)
    print("routed, %s connection(s) left by the router; DRC: %s" % (left, s))
    if "--keep" in sys.argv or (s["violations"] == 0 and s["unconnected"] == 0 and s["parity"] == 0):
        for f in (c["name"] + ".kicad_pcb", c["name"] + ".kicad_pro", c["name"] + ".kicad_prl"):
            src = os.path.join(c["work"], f)
            if os.path.exists(src):
                shutil.copy(src, os.path.join(CAD, f))
        print("copied into", CAD)
    return 0 if (s["violations"] == 0 and s["unconnected"] == 0 and s["parity"] == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
