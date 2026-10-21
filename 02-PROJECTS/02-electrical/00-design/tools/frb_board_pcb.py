#!/usr/bin/env python3
"""frb_board_pcb.py - lays out the FRB board (work row Y130; D-727, D-764 to D-776).

Run with KiCad's own Python:
    <kicad python> frb_board_pcb.py --place     place only (fixed parts from the face, the rest by board_gen.py)
    <kicad python> frb_board_pcb.py             place, then the copper (frb_board_route.py), DRC with parity

Owns no fact. The board is frb_board_layout.W x H (207 x 73), its frame x from the inboard edge, y from the forward edge,
F.Cu toward the face. Every holder and socket stands under its opening in the face (frb_box_params.face_layout(), D-767
to D-774) and the laptop's USB-C in the circle (D-777); the pigtail's lap pads (J1-J3) and the REDCUBE terminals (J4 /
J5, D-775) where frb_board_layout.py puts them; six M3 fixings onto the shell's posts. The electronics, and DP-DIAG's lap
pads by the grommet (J6, D-777), go on the underside (B.Cu), placed by board_gen.py near what they connect to, clear of
the bands, the terminals' 3 mm and the posts.
"""
import importlib.util
import math
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import board_gen as BG  # noqa: E402
import frb_board_sch as G  # noqa: E402

SCRATCH = os.environ.get("RX7_SCRATCH", "/private/tmp/rx7-board")


def layout():
    return G.frb_layout()


def origin(kind, cx, cy, turn):
    """A fixed part's footprint position from where its body's centre must stand: KiCad turns the footprint about its
    origin, counter-clockwise on the screen with y down."""
    L = layout()
    ox, oy = L.CENTRE.get(kind, (0.0, 0.0))
    t = math.radians(turn)
    rx, ry = ox * math.cos(t) + oy * math.sin(t), -ox * math.sin(t) + oy * math.cos(t)
    return cx - rx, cy - ry


def placement():
    L = layout()
    out = []
    for ref, kind, x, y, turn in L.placement():
        if kind in ("mini", "ato", "maxi", "relay", "usb"):
            px, py = origin(kind, x, y, turn)
            out.append((ref, px, py, turn, "F"))
    for ref in ("J1", "J2", "J3"):                    # the lap pads' footprints have the board's origin (frb_board_sch)
        out.append((ref, 0.0, 0.0, 0, "F"))
    for ref, (x, y) in L.terminals().items():        # the REDCUBEs under the board (D-775)
        out.append((ref, x, y, 0, "B"))
    return out


def keepouts():
    """The underside's reserved places: the shell's posts under the fixings, the REDCUBEs' 3 mm (SP-8344)."""
    L = layout()
    ko = []
    for (x, y, _d) in L.holes():
        k = L.POST_KEEP
        ko.append((x - k, y - k, x + k, y + k, "B"))
    k = L.P["REDCUBE_PINS"] / 2 + L.P["REDCUBE_HOLE"] / 2 + L.P["REDCUBE_CLEAR"]
    for (x, y) in L.terminals().values():
        ko.append((x - k, y - k, x + k, y + k, "FB"))
    return ko


def cfg():
    L = layout()
    t = L.terminals()
    near = {"D1": (t["J4"][0] + 9.0, t["J4"][1] - 9.0),   # the load-dump backstop between the feed and ground terminals
            "J6": (18.0, 3.5)}                          # DP-DIAG's lead under the board by the grommet (D-777)
    return dict(name=G.NAME, cad=G.HERE, work=os.path.join(SCRATCH, G.NAME), w=L.W, h=L.H, corner=1.0, layers=4,
                planes={}, fixed=placement(), auto_side={}, auto_default="B", near=near,
                default_target=(30.0, 45.0), holes=L.holes(), keepouts=keepouts(), cutouts=L.cutouts(),
                texts=[("FRB rev %s" % G.REV, L.W - 14.0, L.H - 1.5, "B", 1.0)],
                title="FRB board - fuses, relays, wake strip, service hub (Y130)", rev=G.REV, date=G.DATE,
                comments=["207 x 73 under the FRB's face plate, 4 layers, 2 oz outer and 1 oz inner (D-767, D-775)",
                          "F.Cu faces the face. Drawn by tools/frb_board_pcb.py from the sheet and frb_board_layout.py"],
                fallback=[], regions={}, group_of={}, ignore_nets=["FEED", "BUS_AH"], passes="20", timeout=1800,
                necks=False, rescue=False, strip_silk=True)


def check_placement(board):
    """Each fixed holder and socket's pads centred where the face wants its body (to 0.05 mm)."""
    import pcbnew
    L = layout()
    bad = []
    for ref, kind, x, y, _turn in L.placement():
        if kind not in ("mini", "ato", "maxi"):
            continue
        fp = board.FindFootprintByReference(ref)
        ps = [p.GetPosition() for p in fp.Pads()]
        mx = sum(pcbnew.ToMM(p.x) for p in ps) / len(ps)
        my = sum(pcbnew.ToMM(p.y) for p in ps) / len(ps)
        if abs(mx - x) > 0.05 or abs(my - y) > 0.05:
            bad.append("%s pads centred at (%.2f, %.2f), the face wants (%.2f, %.2f)" % (ref, mx, my, x, y))
    return bad


def regions():
    """The feed's and the always-hot bus's In1 regions (board frame): the service block, and the strip over the
    always-hot minis' inputs from the gap between F41 and F1 to the last of them (frb_board_parts MINIS order)."""
    L = layout()
    x_rows = L.board(L.D["rows_x0"], 0)[0]
    last = max(L.board(L.FACE[f][1], 0)[0] for f, (a, _b, k) in G.load_parts().FUSES.items() if a == "BUS_AH")
    y_in = L.board(0, sum(L.D["rows"]["minis"]) / 2)[1] - 4.96 + 1.39 + 1.0     # below the minis' input pins
    return [("FEED", (0.0, 0.0, x_rows - 4.0, L.H)), ("BUS_AH", (x_rows - 3.6, 0.0, last + 3.4, y_in))]


def main():
    import pcbnew
    import frb_board_route as R
    c = cfg()
    c["place_only"] = True
    out, _left, problems, board = BG.build(c)
    if problems.get("unplaced"):
        print("could not place:", problems["unplaced"])
        return 1
    bad = check_placement(board)
    for b in bad:
        print(b)
    if bad or "--place" in sys.argv:
        print("placed:", out)
        return 1 if bad else 0
    # the copper: net classes by current (frb_board_route), routed, the wide nets poured, GND everywhere else
    m = G.load_parts()
    cur = R.net_currents(m)
    table, of = R.classes(cur)
    pro = os.path.join(c["work"], c["name"] + ".kicad_pro")
    R.write_classes(pro, table, of)
    pcbnew.SaveBoard(out, board)
    board = pcbnew.LoadBoard(out)
    board.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(1.6))
    left = BG.freeroute(board, c, c["passes"], c["timeout"])
    print("routed, %s connection(s) left by the router" % left)
    BG.prune_stubs(board)
    made = R.pours(board, cur, table, of, regions())
    print("%d pours" % made)
    pcbnew.SaveBoard(out, board)
    rep = BG.drc(c, out)
    s = BG.summary(rep)
    print("DRC: %s" % s)
    clean = s["violations"] == 0 and s["unconnected"] == 0 and s["parity"] == 0
    if clean or "--keep" in sys.argv:
        import shutil
        for f in (c["name"] + ".kicad_pcb", c["name"] + ".kicad_pro"):
            shutil.copy(os.path.join(c["work"], f), os.path.join(c["cad"], f))
        print("copied into", c["cad"])
    return 0 if clean else 1


if __name__ == "__main__":
    sys.exit(main())
