#!/usr/bin/env python3
"""cu_pocket_pcb.py - lays out the CU's USB-C pocket strip (work row Y143; D-738, D-740; P279).

Run with KiCad's own Python. Owns no fact. The strip stands between the face and the face board, tilted 30 degrees
behind its 7.4 x 14 pocket (cu_assembly_params POCKET_STRIP_W / _L, CONTROLS), outboard of the window rocker: 12 along
the socket's long side, 7 across, 1.00 thick as GCT asks for the USB4120 (00-CAR SP-8274). The USB4120 stands on its
front on the pocket's axis; six wire pads on its back, three each side of the socket's tabs, take the wires to the face
board's end, where the protection, the glow and the soldered lead are (D-738, D-740). The socket's shell tabs come within
0.33 of the long edges, so this board's copper-to-edge rule is 0.3 (JLCPCB's routed edge allows it).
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
W, H = 12.0, 7.0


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
                                                      "min_hole_to_hole": 0.25, "min_copper_edge_clearance": 0.3})
    with open(p, "w", encoding="utf-8") as f:
        json.dump(pro, f, indent=2)
        f.write("\n")


def cfg():
    return dict(name="cu-pocket-board", cad=CAD, work=os.path.join(SCRATCH, "cu-pocket-board"), w=W, h=H, corner=0.5,
                layers=2, planes={},
                fixed=[("J1", W / 2, H / 2, 0, "F"),                     # the pocket's socket, on its axis
                       ("J2", W / 2, H / 2, 0, "B")],                    # the six wire pads behind it
                auto_side={}, auto_default="B", default_target=(W / 2, H / 2), holes=[], keepouts=[], texts=[],
                title="CU USB-C pocket strip - one design, built twice (Y143)", rev="2.00", date="2026-10-19",
                comments=["12 x 7 x 1.0, tilted 30 degrees behind each USB-C pocket (D-738)",
                          "six wires to the face board's end (D-740); USB4120 land pattern a placeholder - confirm (R11)"],
                passes="25", timeout=900)


def main():
    rules()
    with open(os.path.join(CAD, "cu-pocket-board.kicad_dru"), "w", encoding="utf-8") as f:
        f.write("(version 1)\n# Y143: the strip has no rule of its own beyond its .kicad_pro (the USB4105 left it, D-740)\n")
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
        for f in (c["name"] + ".kicad_pcb", c["name"] + ".kicad_pro", c["name"] + ".kicad_prl", c["name"] + ".kicad_dru"):
            src = os.path.join(c["work"], f)
            if os.path.exists(src):
                shutil.copy(src, os.path.join(CAD, f))
        print("copied into", CAD)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
