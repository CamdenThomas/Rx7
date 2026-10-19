#!/usr/bin/env python3
"""cu_pocket_pcb.py - lays out the CU's USB-C pocket board (work row Y102; D-719; P279).

Run with KiCad's own Python. Owns no fact. The board stands between the face and the face board, tilted 30 degrees
behind its 7.4 x 14 pocket (cu_assembly_params CONTROLS, PANEL_GAP 10.5), outboard of the window rocker - so it is
12 wide and 20 tall (20 cos 30 = 17.3 of the face's 22, 20 sin 30 = 10 of the 10.5 gap), 1.00 thick as GCT asks for the USB4120 (00-CAR SP-8274). The USB4120 stands on the front on the
pocket's axis; the USB4105 lies on the back at the bottom edge, its opening facing down for the cable; the glow LED on
the front beside the socket; the rest behind.
"""
import os
import shutil
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import board_gen as BG  # noqa: E402

DESIGN = os.path.dirname(TOOLS)
CAD = os.path.join(DESIGN, "control-unit", "cad", "cu-pocket-board")
SCRATCH = os.environ.get("RX7_SCRATCH", "/private/tmp/rx7-board")
W, H = 12.0, 20.0
USB4105_EDGE = 3.675            # its footprint's "PCB Edge" line, from its origin (KiCad's footprint)


def rules():
    """This board's rules in its own .kicad_pro (Y102): the USB-C sockets' 0.30 pads on 0.50 want the fine standard
    process - 0.15 mm track and space, 0.45 / 0.25 vias, as the face board."""
    import json
    p = os.path.join(CAD, "cu-pocket-board.kicad_pro")
    pro = json.load(open(p, encoding="utf-8"))
    for c in pro["net_settings"]["classes"]:
        c.update({"clearance": 0.15, "track_width": 0.15, "via_diameter": 0.45, "via_drill": 0.25})
    pro["board"]["design_settings"]["rules"].update({"min_clearance": 0.15, "min_track_width": 0.15, "min_via_diameter": 0.45,
                                                      "min_through_hole_diameter": 0.25, "min_hole_clearance": 0.2,
                                                      "min_hole_to_hole": 0.25, "min_copper_edge_clearance": 0.5})
    with open(p, "w", encoding="utf-8") as f:
        json.dump(pro, f, indent=2)
        f.write("\n")


def cfg():
    return dict(name="cu-pocket-board", cad=CAD, work=os.path.join(SCRATCH, "cu-pocket-board"), w=W, h=H, corner=0.5,
                layers=2, planes={},
                fixed=[("J1", W / 2, 5.0, 0, "F"),                       # the pocket's socket, on its axis
                       ("J2", W / 2, H - USB4105_EDGE, 0, "B"),          # the cable's, opening down at the bottom edge
                       ("LED1", W / 2, 9.4, 0, "F")],                    # the glow, just below the socket's mouth
                auto_side={"U1": "F", "C1": "F", "D1": "F"}, auto_default="B", default_target=(W / 2, 6.0), holes=[], keepouts=[], texts=[],
                title="CU USB-C pocket board - one design, built twice (Y102)", rev="1.00", date="2026-10-19",
                comments=["12 x 20 x 1.0, tilted 30 degrees behind each USB-C pocket (D-719)",
                          "USB4120 land pattern a placeholder - confirm on GCT's layout (R11)"],
                passes="25", timeout=900)


def main():
    rules()
    c = cfg()
    out, left, problems, board = BG.build(c)
    if problems.get("unplaced"):
        print("could not place:", problems["unplaced"])
        return 1
    import pcbnew
    b = pcbnew.LoadBoard(out)
    b.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(1.0))     # GCT's 1.00 mm for the USB4120
    pcbnew.SaveBoard(out, b)
    rep = BG.drc(c, out)
    s = BG.summary(rep)
    print("routed, %s connection(s) left by the router; DRC: %s" % (left, s))
    ok = s["violations"] == 0 and s["unconnected"] == 0 and s["parity"] == 0
    if ok or "--keep" in sys.argv:
        for f in (c["name"] + ".kicad_pcb", c["name"] + ".kicad_pro", c["name"] + ".kicad_prl"):
            src = os.path.join(c["work"], f)
            if os.path.exists(src):
                shutil.copy(src, os.path.join(CAD, f))
        print("copied into", CAD)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
