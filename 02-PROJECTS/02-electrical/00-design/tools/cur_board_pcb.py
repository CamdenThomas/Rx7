#!/usr/bin/env python3
"""cur_board_pcb.py - lays out the CUR board (work row Y112; D-721, D-722, D-754, D-759).

Run with KiCad's own Python (or `cur_board_sch.py pcb`):
    <kicad python> cur_board_pcb.py            place, route (freerouting), pour, DRC; copied into the project when clean
    <kicad python> cur_board_pcb.py --finish   then: what the router left or the DRC faulted, by board_gen's grid router

Owns no fact. The board is 39.11 x 28.0 (cur_board_sch.W / H), its edge 2.0 inside the 43.11 x 32 face and 0.2 clear
of the shell's inner wall (D-759); it sits on the shell's ledge, held by the cover's posts - no fixing holes (D-721).
It is drawn as seen from the driver: F.Cu faces the face, x toward the centre stack, y down. Every control stands on
its cap's centre from the face's geometry (cur_board_sch: KNOB, STICK, HAZ, K1 / K2, WINK_Y / KEY_Y); the SKRH turned
45 degrees clockwise so its diagonal directions read up, right, down, left (D-754). The symbol LEDs sit in the caps
beside each switch, the mirror's and the knob's in the 1.6 gap between the knob column and the keys; the pigtail's
nine pads run along the gap between the winks and the keys. The chips and passives go behind (B.Cu), placed by
board_gen.py near what they connect to, then routed on all four layers, poured with GND and DRC-checked with parity.
"""
import os
import shutil
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import board_gen as BG  # noqa: E402
import cur_board_sch as G  # noqa: E402

SCRATCH = os.environ.get("RX7_SCRATCH", "/private/tmp/rx7-board")
J1_X, J1_Y = 16.6, 18.95          # pad 1 of the pigtail's row (2.54 pitch to 36.9), between the wink and key rows
GAP_X = G.KNOB[0] + G.KNOB_D / 2 + G.GAP / 2   # the middle of the gap between the knob column and the keys (13.9)


def placement():
    (kx, ky), (sx, sy), (hx, hy) = G.KNOB, G.STICK, G.HAZ
    k1, k2, wy, ry, d = G.K1, G.K2, G.WINK_Y, G.KEY_Y, G.CAP_LED_DX
    return [
        ("ENC1", kx, ky, 0, "F"),                        # the screen knob, ALPS EC09E (D-759)
        ("SW6", sx, sy, -45, "F"),                       # the mirror control, SKRH turned 45 degrees clockwise (D-754)
        ("SW5", hx, hy, 0, "F"),                         # the hazard under the wide cap
        ("SW3", k1, wy, 0, "F"),                         # wink left
        ("SW4", k2, wy, 0, "F"),                         # wink right
        ("SW2", k1, ry, 0, "F"),                         # fuel door, below wink left
        ("SW1", k2, ry, 0, "F"),                         # hatch, below wink right
        ("LED1", k1 + d, wy, 90, "F"),                   # wink left face, inside its cap
        ("LED2", k2 + d, wy, 90, "F"),                   # wink right face
        ("LED6", hx + G.HAZ_LED_DX, hy, 90, "F"),        # the hazard's red triangle
        ("LED5", GAP_X, sy, 90, "F"),                    # the mirror symbol: up a light pipe under its knob (D-762)
        ("LED7", GAP_X, ky, 90, "F"),                    # the knob's symbol: up a light pipe under the clear knob's rim
        ("J1", J1_X, J1_Y, 0, "F"),                      # the pigtail's pads, the wires soldered from the back
    ]


def cfg():
    near = {"U4": (J1_X + 1.3, J1_Y + 2.6), "U5": (J1_X + 6.4, J1_Y + 2.6), "C6": (J1_X + 9.0, J1_Y + 2.6),
            "U1": (29.0, 9.0), "C1": (25.0, 8.0), "C2": (25.0, 10.0), "R1": (32.0, 8.0), "R2": (32.0, 10.0),
            "U2": (10.0, 14.0), "C3": (13.0, 11.0), "U3": (12.0, 25.0), "C4": (9.0, 26.0), "C5": (15.0, 26.0),
            "R3": (24.0, 16.5), "R4": (30.0, 16.5), "R5": (22.0, 1.5), "R6": (31.5, 1.5)}
    return dict(name=G.NAME, cad=G.HERE, work=os.path.join(SCRATCH, G.NAME), w=G.W, h=G.H, corner=G.CORNER_R, layers=4,
                planes={}, fixed=placement(), auto_side={}, auto_default="B", near=near,
                default_target=(G.W / 2, G.H / 2), holes=[], keepouts=[],
                texts=[("CUR rev %s" % G.REV, 34.6, 27.3, "B", 0.8)],
                title="CUR board - the Control Unit Remote's controls and lights (Y112)", rev=G.REV, date=G.DATE,
                comments=["39.11 x 28.0 behind the 43.11 x 32 face, on the shell's ledge (D-721, D-759)",
                          "Seen from the driver: F.Cu faces the face. Drawn by tools/cur_board_pcb.py from the sheet"],
                fallback=[], regions={}, group_of={}, ignore_nets=[], passes="20", timeout=1800, necks=True, rescue=True)


def main():
    G.gen_pro()
    c = cfg()
    c["fanout"] = {}
    c["place_only"] = "--place" in sys.argv
    problems = {}
    if "--finish" in sys.argv:                   # the connections and faults the router left, by board_gen's grid router
        import json
        out = os.path.join(c["work"], c["name"] + ".kicad_pcb")
        rep = json.load(open(os.path.join(c["work"], c["name"] + "-drc.json"), encoding="utf-8"))
        for rnd in range(4):
            done, failed = BG.finish(c, out, rep, {})
            print("round %d: %d routed by the grid router; not: %s" % (rnd + 1, done, failed))
            rep = BG.drc(c, out)
            if not rep.get("unconnected_items") and not rep.get("violations"):
                break
        left = len(rep.get("unconnected_items", []))
    else:
        out, left, problems, _board = BG.build(c)
    if problems.get("unplaced"):
        print("could not place:", problems["unplaced"])
        return 1
    if c["place_only"]:
        print("placed only:", out)
        return 0
    import pcbnew
    b = pcbnew.LoadBoard(out)
    b.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(1.6))
    pcbnew.SaveBoard(out, b)
    rep = BG.drc(c, out)
    s = BG.summary(rep)
    print("routed, %s connection(s) left by the router; DRC: %s" % (left, s))
    if "--keep" in sys.argv or (s["violations"] == 0 and s["unconnected"] == 0 and s["parity"] == 0):
        for f in (c["name"] + ".kicad_pcb", c["name"] + ".kicad_pro", c["name"] + ".kicad_prl"):
            src = os.path.join(c["work"], f)
            if os.path.exists(src):
                shutil.copy(src, os.path.join(c["cad"], f))
        print("copied into", c["cad"])
    return 0 if (s["violations"] == 0 and s["unconnected"] == 0 and s["parity"] == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
