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
import re
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import board_gen as BG  # noqa: E402
import frb_board_sch as G  # noqa: E402
import frb_board_route as R  # noqa: E402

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
    for ref in ("J1", "J2", "J3", "J8"):              # the lap pads' and the links' footprints: the board's origin,
                                                     # flipped under it
        out.append((ref, 0.0, 0.0, 0, "B"))
    for ref, (x, y) in L.terminals().items():        # the REDCUBEs under the board (D-775)
        out.append((ref, x, y, 0, "B"))
    out.append(("D1",) + d1_spot() + (180, "B"))     # the load-dump backstop over J4 / J5 (d1_spot())
    return out


def plan_rects():
    """[((x0, y0, x1, y1), "F" / "FB")] - the power's plan (frb_board_layout.power_plan()) as the rectangles its
    segments cover, each with its clearance: what placement keeps other parts' pads off, and what the router is kept
    off while the plan is taken up (freerouting reads wide fixed copper slowly)."""
    out = []
    for _net, pts, w, layers in layout().power_plan()["tracks"]:
        h = w / 2 + 0.3
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            out.append(((min(x0, x1) - h, min(y0, y1) - h, max(x0, x1) + h, max(y0, y1) + h), layers))
    return out


def plan_nets():
    return {"/" + net for net, _p, _w, _l in layout().power_plan()["tracks"]}


def keepouts():
    """The underside's reserved places: the shell's posts under the fixings, the REDCUBEs' 3 mm (SP-8344)."""
    L = layout()
    ko = []
    for (x, y, _d) in L.holes():                     # the face plate's standoff on top, the screw's head under
        ko.append((x - 3.2, y - 3.2, x + 3.2, y + 3.2, "FB"))
    jx, jy = L.board(L.FACE["J7"][1], L.FACE["J7"][2])
    ko.append((jx - 2.0, jy - 4.3, jx + 2.0, jy - 2.5, "B"))   # J7's escape vias (frb_board_route.J7_ESC), both rows
    ko.append((jx - 2.0, jy + 2.5, jx + 2.0, jy + 4.3, "B"))
    for rect, layers in plan_rects():                 # the power's plan (D-783): no part's pads on its copper
        ko.append(rect + (layers,))
    import pcbnew
    for _n, rect, layers, _p, _k in regions():        # the feed's and the bus's pours: no part under the board in them
        if pcbnew.B_Cu in layers:
            ko.append(tuple(rect) + ("B",))
    for (x, y) in L.posts():                          # the cover's posts under the minis' block
        k = L.POST_KEEP
        ko.append((x - k, y - k, x + k, y + k, "B"))
    # a REDCUBE's 3 mm is for the press's support plate, on the face side; under the board its body alone needs room
    k = L.P["REDCUBE_PINS"] / 2 + L.P["REDCUBE_HOLE"] / 2 + L.P["REDCUBE_CLEAR"]
    kb = L.P["REDCUBE"] / 2 + 0.6
    for (x, y) in L.terminals().values():
        ko.append((x - k, y - k, x + k, y + k, "F"))
        ko.append((x - kb, y - kb, x + kb, y + kb, "B"))
    return ko


def cfg():
    L = layout()
    table, of = R.classes(R.net_currents(G.load_parts()))
    t = L.terminals()
    j7 = L.board(L.FACE["J7"][1], L.FACE["J7"][2])
    near = {"U2": L.service_spot(),                       # the R-78E's pins through the patch beside J5
            "R24": (j7[0], j7[1] - 5.5),                  # J7's CC pull-downs on the top beside it, no via in the way:
            "R25": (j7[0], j7[1] + 5.5),                  # CC1 is its A row's (up), CC2 its B row's (down)
            "U3": (j7[0], j7[1]),                         # its ESD clamp under it
            "J6": (L.board(L.BOX.slot_x(), 0)[0], 3.0),    # DP-DIAG's lead under the board by the grommet (D-777)
            "J9": (L.board(L.BOX.slot_x(), 0)[0] + 12.0, 3.0)}   # the fourth port's lead beside it (D-819)
    return dict(name=G.NAME, cad=G.HERE, work=os.path.join(SCRATCH, G.NAME), w=L.W, h=L.H, corner=1.0, layers=4,
                planes={}, fixed=placement(), auto_side={"R24": "F", "R25": "F"}, auto_default="B", near=near,
                default_target=L.ELECTRONICS, holes=L.holes(), keepouts=keepouts(), cutouts=L.cutouts(),
                texts=[("FRB rev %s" % G.REV, L.W - 14.0, L.H - 1.6, "F", 1.0)],   # the free strip under the blade fuses
                title="FRB board - fuses, relays, wake strip, service hub (Y130)", rev=G.REV, date=G.DATE,
                comments=["%.0f x %.0f under the FRB's face plate, 4 layers, 2 oz outer and 1 oz inner (D-775, D-778)" % (L.W, L.H),
                          "F.Cu faces the face. Drawn by tools/frb_board_pcb.py from the sheet and frb_board_layout.py"],
                fallback=[], regions={}, group_of={}, ignore_nets=["FEED", "BUS_AH"], passes="60", timeout=3000,
                necks=True, rescue=False, strip_silk=False, dsn_margin=20,
                dsn_edit=lambda t: R.class_layers(R.dsn_classes(t, table, of, R.TRACK_CLEAR + 0.02)),
                route_keepouts=[r + (ls,) for _n, r, ls, _p, keep in regions() if keep],
                default_clearance=0.22)                    # the grid router's clearance: the DRC's 0.2 and the margin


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
    # every pad inside the board's edge - the pad-only parts (J1-J3, J6, J8) too, whose footprints frb_board_sch.py writes
    # from the layout: a footprint left from an older, larger board shows here (Y188)
    e = board.GetBoardEdgesBoundingBox()
    for fp in board.GetFootprints():
        for p in fp.Pads():
            q = p.GetPosition()
            if not (e.GetLeft() <= q.x <= e.GetRight() and e.GetTop() <= q.y <= e.GetBottom()):
                bad.append("%s pad %s at (%.2f, %.2f) is off the board (%.2f x %.2f): regenerate the footprints (frb_board_sch.py sch)"
                           % (fp.GetReference(), p.GetNumber(), pcbnew.ToMM(q.x), pcbnew.ToMM(q.y),
                              pcbnew.ToMM(e.GetWidth()), pcbnew.ToMM(e.GetHeight())))
                break
    return bad


def regions():
    """[(net, rect, layers, priority, keep)] - the feed's and the always-hot bus's copper, which the router leaves to
    the pours (D-782; board frame, pcbnew's layer ids), priority 40 and kept clear of every other net's track and via
    while routing (keep). The feed: its link's pad under F30 up to F30's input (b), the strip under the blade fuses and up to each one's feed pin (c), J4 to that strip under J4 / J5 (e), and
    J4 up to D1's cathode over its body (d). The bus: F30's output to its links' pad (f), the second row's bus pins
    joined between the first two rows and its pad inside that row up to them (g), and the pad inside the first row to
    that row's inputs (r)."""
    import pcbnew
    L = layout()
    A = (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu)
    b = L.bands()
    lk = L.links()
    t = L.terminals()
    fx, fy = L.board(L.FACE["F30"][1], L.FACE["F30"][2])
    mr = sorted(set(L.board(0, v[2])[1] for v in L.FACE.values() if v[0] == "mini"))
    mx1 = L.board(L.D["mb_x0"] + L.P["MINI_COLS"] * L.P["MINI_PITCH"], 0)[0]
    jk = 1.5 * 2.54 + 0.8 + 0.4                              # a REDCUBE's pins' reach
    jb = L.P["REDCUBE"] / 2 + 0.6                            # its body under the board
    out = []

    def pad(n, m=0.4):
        x, y, w, l = lk[n][:4]
        return (x - w / 2 - m, y - l / 2 - m, x + w / 2 + m, y + l / 2 + m)

    pf, pbf, pbm, pbr = pad("feed_f30"), pad("bus_f30"), pad("bus_row2"), pad("bus_row1")
    c1 = fx + L.PINS["maxi"]["1"][0]
    out.append(("FEED", (c1 - 5.8, min(pf[1], fy - 2.2), c1 + 5.8, max(pf[3], fy + 2.2)), A, 40, True))      # b
    ya = L.board(0, L.FACE["F39"][2])[1]                     # the blade fuses' row (F17 left with D-815)
    out.append(("FEED", (b["AU"][2], b["AU"][0], L.W - 0.5, L.H - 0.5), A, 40, True))                           # c
    for f in L.BOX.ATOS:
        px = L.board(L.FACE[f][1], 0)[0] - L.PINS["ato"]["1"][0]
        out.append(("FEED", (px - 2.0, ya - 3.2, px + 2.0, b["AU"][0] + 0.1), A, 40, True))
    out.append(("FEED", (t["J4"][0] - jk, t["J4"][1] + jk + 0.4, b["AU"][2] + 1.0, L.H - 0.5), A[:3], 40, True))  # e
    out.append(("FEED", (t["J4"][0] - jk, t["J5"][1] + jb + 0.2, b["AU"][2] + 1.0, L.H - 0.5), (pcbnew.B_Cu,), 40, True))
    out.append(("FEED", (t["J4"][0] - jk, t["J4"][1] - jk, t["J4"][0] + jk, L.H - 0.5), A, 40, True))
    dx, dy = d1_spot()
    out.append(("FEED", (t["J4"][0] - jk, dy - D1_PAD[1] / 2 - 0.4, dx - D1_PITCH / 2 + D1_PAD[0] / 2 + 0.4,
                         t["J4"][1] - 1.5 * 2.54 + 1.2), (pcbnew.In2_Cu, pcbnew.B_Cu), 40, True))                  # d
    c2 = fx + L.PINS["maxi"]["2"][0]
    out.append(("BUS_AH", (min(c2 - 5.8, pbf[0]), fy - 2.2, max(c2 + 5.8, pbf[2]), b["MB"][1]), A, 40, True))  # f
    m = G.load_parts()
    g1 = max(L.board(L.FACE[f][1], 0)[0] for f in L.BOX.GRID[1] if f in m.FUSES and m.FUSES[f][0] == "BUS_AH") \
        + 2.0 + 1.6                                          # the second row's last bus pin, its pad's edge
    y2 = mr[1] - 4.96                                        # the second row's inputs
    out.append(("BUS_AH", (0.5, b["M1"][0] - 0.2, g1, y2 + 1.6), A[:3], 40, True))                             # g
    out.append(("BUS_AH", (pbm[0], y2 - 1.6, pbm[2], pbm[3]), (pcbnew.B_Cu,), 40, True))   # up to its row's inputs
    y1o = mr[0] + 4.96 - 1.5 - 0.3                           # the first row's outputs, which the bus keeps clear of
    out.append(("BUS_AH", (0.5, 0.5, mx1, min(pbr[3], y1o)), A, 40, True))                                     # r
    return out


D1_PITCH, D1_PAD = 6.85, (2.5, 3.3)                         # KiCad's D_SMC: its pads' pitch and size (along, across)


def d1_spot():
    """(x, y) - D1, the load-dump backstop (D-764), under the board over J4 / J5 between its feed and ground: its body
    just over theirs, its cathode toward J4, its anode toward J5 (D-783)."""
    L = layout()
    t = L.terminals()
    return ((t["J4"][0] + t["J5"][0]) / 2 + 1.5, t["J4"][1] - L.P["REDCUBE"] / 2 - 0.5 - 4.0)   # clear of K16's 30


def cuts():
    """[(what, amps, [(net, line)])] - the feed's and the bus's copper held to their currents across the lines a
    current must cross (frb_board_route.cut_amps, the lines' layers summed): the bus up through the gaps between the
    minis' first row's pins, that row's fuses' sum; the strip under the blade fuses either side of the link's pad, with
    the strip from J4 under J5 on the inboard side, the sums of the fuses beyond each."""
    L = layout()
    m = G.load_parts()
    amps = lambda refs: sum(float(re.sub(r"[^0-9.]", "", m.FUSE[f]["rating"] or "") or 0) for f in refs)
    mr = sorted(set(L.board(0, v[2])[1] for v in L.FACE.values() if v[0] == "mini"))
    mx1 = L.board(L.D["mb_x0"] + L.P["MINI_COLS"] * L.P["MINI_PITCH"], 0)[0]
    b = L.bands()
    x6, _y6, w6 = L.links()["feed_strip"][:3]
    t = L.terminals()
    y14 = mr[0] + 4.96
    au = lambda x: (x, b["AU"][0], x, L.H - 0.5)
    inboard = [f for f in L.BOX.ATOS if L.board(L.FACE[f][1], 0)[0] < x6]
    outboard = [f for f in L.BOX.ATOS if f not in inboard]
    xe = (t["J5"][0] + b["AU"][2]) / 2
    bus = lambda row: [f for f in row if f in m.FUSES and m.FUSES[f][0] == "BUS_AH"]
    lk = L.links()
    xr1 = lk["bus_row1"][0] + lk["bus_row1"][2] / 2 + 1.0
    xr2 = lk["bus_row2"][0] + lk["bus_row2"][2] / 2 + 1.0
    first = lambda row: [f for f in bus(row) if L.board(L.FACE[f][1], 0)[0] > xr1]   # beyond the pad's own column
    y2 = mr[1] - 4.96
    return [("the bus along the first row from its pad", amps(first(L.BOX.GRID[0])),
             [("BUS_AH", (xr1, 0.5, xr1, mr[0] + 4.96 - 1.8))]),
            ("the bus along the second row's inputs from its pad", amps(first(L.BOX.GRID[1])),
             [("BUS_AH", (xr2, b["M1"][0], xr2, y2 + 1.6))]),
            ("the feed's strip inboard of its link, and from J4", amps(inboard),
             [("FEED", au(x6 - w6 / 2 - 1.0)), ("FEED", (xe, t["J5"][1] + 4.6, xe, L.H - 0.5))]),
            ("the feed's strip outboard of its link", amps(outboard), [("FEED", au(x6 + w6 / 2 + 1.0))])]


PLACEMENT = os.path.join(G.layout.data_dir("frb"), "frb_board_placement.json")


def export_placement(board, path=PLACEMENT):
    """Every footprint's place for the 3D model (fuse-relay-box/cad/frb_box.py): its side, centre and turn in the board's
    frame, its courtyard, and its KiCad 3D model with the model's own offset and turn. Derived from the board, never
    edited; rewritten by every run."""
    import json
    import pcbnew
    env = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/3dmodels"
    out = []
    for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
        pos = fp.GetPosition()
        b = BG.fp_box(fp)
        models = []
        for mdl in fp.Models():
            f = mdl.m_Filename.replace("${KICAD10_3DMODEL_DIR}", env).replace("${KICAD9_3DMODEL_DIR}", env)
            if f.endswith(".wrl"):
                f = f[:-4] + ".step"
            models.append(dict(file=f, offset=[mdl.m_Offset.x, mdl.m_Offset.y, mdl.m_Offset.z],
                               rotate=[mdl.m_Rotation.x, mdl.m_Rotation.y, mdl.m_Rotation.z],
                               scale=[mdl.m_Scale.x, mdl.m_Scale.y, mdl.m_Scale.z], show=mdl.m_Show))
        out.append(dict(ref=fp.GetReference(), value=fp.GetValue(), fp=str(fp.GetFPID().GetUniStringLibId()),
                        side="B" if fp.IsFlipped() else "F", x=round(pcbnew.ToMM(pos.x), 4), y=round(pcbnew.ToMM(pos.y), 4),
                        rot=round(fp.GetOrientationDegrees(), 3), box=[round(v, 3) for v in b], models=models,
                        pads=[dict(n=p.GetNumber(), x=round(pcbnew.ToMM(p.GetPosition().x), 3),
                                   y=round(pcbnew.ToMM(p.GetPosition().y), 3), w=round(pcbnew.ToMM(p.GetSize().x), 3),
                                   h=round(pcbnew.ToMM(p.GetSize().y), 3), hole=round(pcbnew.ToMM(p.GetDrillSize().x), 3),
                                   b=p.IsOnLayer(pcbnew.B_Cu) and not p.IsOnLayer(pcbnew.F_Cu))
                              for p in fp.Pads()] if fp.GetReference()[:2] in ("J1", "J2", "J3", "J6", "J8", "J9") else []))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dict(generator="tools/frb_board_pcb.py", board=[round(layout().W, 3), round(layout().H, 3)],
                       holes=[list(h) for h in layout().holes()], parts=out), f, indent=1)
        f.write("\n")
    return path


def finish_links(c, out, cur, table, of):
    """The links freerouting left, by board_gen's grid router at the board's clearance with the pours lifted; a via it
    drops on a through-hole pin of its own net taken up (the pin joins every layer); then re-poured. Returns DRC's
    summary."""
    import pcbnew
    import frb_board_route as R
    board = pcbnew.LoadBoard(out)
    for z in list(board.Zones()):
        board.RemoveNative(z)
    pcbnew.SaveBoard(out, board)
    rep = BG.drc(c, out)
    route_w = {name: r for name, _a, r, _f in table}
    # with the pours lifted the pour-only nets (the feed, the bus, every net wider than ROUTE_MAX) read as open pad to
    # pad: the grid router must not draw them as tracks - they come back with the pours (Y188)
    pour = {n for n, _r, _l, _p, _k in regions()} | {n for n, cls in of.items() if route_w[cls] > R.ROUTE_MAX}
    rep = dict(rep, unconnected_items=[u for u in rep.get("unconnected_items", [])
                                        if not any("[/%s]" % n in i.get("description", "") for n in pour for i in u.get("items", []))])
    done, failed = BG.finish(c, out, rep, {"/" + n: min(route_w[cls], 1.0) for n, cls in of.items()})
    board = pcbnew.LoadBoard(out)
    thru = [(p.GetPosition(), p.GetNetCode()) for fp in board.GetFootprints() for p in fp.Pads() if p.HasHole()]
    for v in [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]:
        vp = v.GetPosition()
        if any(nc == v.GetNetCode() and ((q.x - vp.x) ** 2 + (q.y - vp.y) ** 2) ** 0.5 < pcbnew.FromMM(0.05)
               for q, nc in thru):
            board.RemoveNative(v)
    # a track that ends on a surface pad of the other side: a via 1 mm back along it, the pad's side joined by a stub
    smd = [p for fp in board.GetFootprints() for p in fp.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
    for t in [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]:
        for which in ("start", "end"):
            e = t.GetStart() if which == "start" else t.GetEnd()
            o = t.GetEnd() if which == "start" else t.GetStart()
            for p in smd:
                if p.GetNetCode() != t.GetNetCode() or p.IsOnLayer(t.GetLayer()) or not p.HitTest(e):
                    continue
                L = ((o.x - e.x) ** 2 + (o.y - e.y) ** 2) ** 0.5
                if L < pcbnew.FromMM(1.2):
                    continue
                k = pcbnew.FromMM(1.0) / L
                via_at = pcbnew.VECTOR2I(int(e.x + (o.x - e.x) * k), int(e.y + (o.y - e.y) * k))
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(via_at); v.SetWidth(pcbnew.FromMM(0.4)); v.SetDrill(pcbnew.FromMM(0.2)); v.SetNet(t.GetNet())
                board.Add(v)
                stub = pcbnew.PCB_TRACK(board)
                stub.SetStart(p.GetPosition()); stub.SetEnd(via_at); stub.SetWidth(t.GetWidth())
                stub.SetLayer(pcbnew.B_Cu if p.IsOnLayer(pcbnew.B_Cu) else pcbnew.F_Cu); stub.SetNet(t.GetNet())
                board.Add(stub)
                if which == "start":
                    t.SetStart(via_at)
                else:
                    t.SetEnd(via_at)
                break
    R.pours(board, cur, table, of, [r[:4] for r in regions()])
    pcbnew.SaveBoard(out, board)
    rep = BG.drc(c, out)
    s = BG.summary(rep)
    print("grid router: %d, not %s; DRC: %s" % (done, failed, s))
    return s



def route(board, c, passes, timeout):
    """freerouting with the power's plan taken up and its nets left out of the DSN, its copper a keep-out on its layers
    instead (fixed copper this wide takes freerouting minutes to read); the plan drawn back after. A session's import
    takes up every track anyway. Returns what freerouting left."""
    import pcbnew
    nets = plan_nets()
    for t in list(board.GetTracks()):                # the plan joins its nets whole: all their copper up, vias too
        if t.GetNetname() in nets:
            board.RemoveNative(t)
    lid = {"F": (pcbnew.F_Cu, pcbnew.In1_Cu), "B": (pcbnew.B_Cu, pcbnew.In2_Cu)}   # a track and its pour under it
    keep = [r + (tuple(li for ch in ls for li in lid[ch]),) for r, ls in plan_rects()]
    edit = c["dsn_edit"]
    cc = dict(c, route_keepouts=c["route_keepouts"] + keep,
              route_keepout_polys=under_power(board, nets) + c.get("extra_keepouts", []),
              dsn_edit=lambda t: edit(R.drop_nets(t, [n.lstrip("/") for n in nets])))
    left = BG.freeroute(board, cc, passes, timeout)
    for t in list(board.GetTracks()):                # whatever the session laid on them, then the plan back
        if t.GetNetname() in nets:
            board.RemoveNative(t)
    draw_plan(board)
    return left


def under_power(board, skip):
    """[(outline, layers)] - every routed power track's own shape on the inner layer next to it (In1 under F, In2 under
    B), where its pour lies (frb_board_route.pours()): kept clear of the signals' tracks and vias while they route."""
    import pcbnew
    under = {pcbnew.F_Cu: pcbnew.In1_Cu, pcbnew.B_Cu: pcbnew.In2_Cu}
    out = []
    for t in board.GetTracks():
        if t.GetClass() == "PCB_TRACK" and t.IsLocked() and t.GetNetname() not in skip and t.GetLayer() in under \
                and pcbnew.ToMM(t.GetWidth()) > 0.6:
            ps = pcbnew.SHAPE_POLY_SET()
            t.TransformShapeToPolygon(ps, t.GetLayer(), pcbnew.FromMM(0.3), pcbnew.FromMM(0.02), pcbnew.ERROR_OUTSIDE)
            out.append((ps, (under[t.GetLayer()],)))
    return out


def draw_plan(board):
    """The power's plan (frb_board_layout.power_plan(), D-783) laid as locked tracks on its layers before anything is
    routed. Returns how many."""
    import pcbnew
    n = 0
    for net, pts, w, layers in layout().power_plan()["tracks"]:
        code = board.FindNet("/" + net)
        for li in [pcbnew.F_Cu if ch == "F" else pcbnew.B_Cu for ch in layers]:
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x0), pcbnew.FromMM(y0)))
                t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x1), pcbnew.FromMM(y1)))
                t.SetWidth(pcbnew.FromMM(w))
                t.SetLayer(li)
                t.SetNet(code)
                t.SetLocked(True)
                board.Add(t)
                n += 1
    return n


def hand_link_paths(board):
    """[(net, [(x, y) mm], width)] - each of frb_board_layout.HAND_LINKS under the board: a U below both its pads, or
    an L up the lane between two other pads' facing edges (the layout file says which form)."""
    import pcbnew

    def pad(ref, num):
        return next(p for p in board.FindFootprintByReference(ref).Pads() if p.GetNumber() == num)

    out = []
    for net, (ra, pa), (rb, pb), path, w in layout().HAND_LINKS:
        A, B = pad(ra, pa).GetPosition(), pad(rb, pb).GetPosition()
        ax, ay, bx, by = (pcbnew.ToMM(v) for v in (A.x, A.y, B.x, B.y))
        if isinstance(path, tuple) and path[0] == "lane":
            L, Rt = (pad(*path[1]).GetBoundingBox(), pad(*path[2]).GetBoundingBox())
            xl = (pcbnew.ToMM(L.GetRight()) + pcbnew.ToMM(Rt.GetLeft())) / 2
            out.append((net, [(ax, ay), (xl, ay), (xl, by), (bx, by)], w))
        else:
            yb = max(ay, by) + path
            out.append((net, [(ax, ay), (ax, yb), (bx, yb), (bx, by)], w))
    return out


def hand_link_keepouts(board, clear=R.TRACK_CLEAR + 0.3):
    """[(outline, layers)] - each hand link's corridor on its layer, kept clear of the power pass: the power is routed on
    a copy with every track taken up, so without this it runs where the link is laid after (route 9 to 11: O1 across
    WAKE_SUP's U, Y188)."""
    import pcbnew
    out = []
    for _net, pts, w in hand_link_paths(board):
        ps = pcbnew.SHAPE_POLY_SET()
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)                  # a shape only - never added to the board
            t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x0), pcbnew.FromMM(y0)))
            t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x1), pcbnew.FromMM(y1)))
            t.SetWidth(pcbnew.FromMM(w))
            t.SetLayer(pcbnew.B_Cu)
            t.TransformShapeToPolygon(ps, pcbnew.B_Cu, pcbnew.FromMM(clear), pcbnew.FromMM(0.02), pcbnew.ERROR_OUTSIDE)
        ps.Simplify()
        out.append((ps, (pcbnew.B_Cu,)))
    return out


def hand_links(board):
    """The links the router never closes (frb_board_layout.HAND_LINKS), each a locked U under the board below both
    pads - laid after the power pass, which kept their corridors clear (hand_link_keepouts). Returns how many."""
    import pcbnew
    n = 0
    for net, pts, w in hand_link_paths(board):
        code = board.FindNet("/" + net)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x0), pcbnew.FromMM(y0)))
            t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x1), pcbnew.FromMM(y1)))
            t.SetWidth(pcbnew.FromMM(w))
            t.SetLayer(pcbnew.B_Cu)
            t.SetNet(code)
            t.SetLocked(True)
            board.Add(t)
            n += 1
    return n


def power_first(board, c, of, table):
    """The power routed first and alone (D-783): a copy of the board with every pad off a power net (a class above P3,
    not the feed's or the bus's, which are pours) cut loose and every track taken up, routed by freerouting on the
    power's layers at each class's width; its copper then laid into `board` locked, so the signals route round it.
    Returns the connections the router left."""
    import shutil
    import pcbnew
    power = {"/" + n for n, cls in of.items() if cls not in ("SIG", "P3", "P60") and n != "GND"}
    name = c["name"] + "-power"
    path = os.path.join(c["work"], name + ".kicad_pcb")
    pcbnew.SaveBoard(path, board)                    # a save writes the project too: the classes written after it
    R.write_classes(os.path.join(c["work"], name + ".kicad_pro"), table, of)
    tmp = pcbnew.LoadBoard(path)
    planned = plan_nets()
    for t in list(tmp.GetTracks()):                  # every track up; the plan's nets cut loose too (route() keeps
        tmp.RemoveNative(t)                          # the router off their copper)
    for fp in tmp.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() not in power or p.GetNetname() in planned:
                p.SetNetCode(0)
    left = route(tmp, dict(c, name=name, extra_keepouts=hand_link_keepouts(tmp)), c["passes"], c["timeout"])
    BG.prune_stubs(tmp)
    laid = 0
    for t in tmp.GetTracks():
        if t.GetNetname() in planned or not t.GetNetname():   # the plan's, already on the board
            continue
        net = board.FindNet(t.GetNetname())
        if t.GetClass() == "PCB_VIA":
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(t.GetPosition())
            v.SetWidth(t.GetWidth(pcbnew.F_Cu))
            v.SetDrill(t.GetDrillValue())
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            new = v
        else:
            new = pcbnew.PCB_TRACK(board)
            new.SetStart(t.GetStart())
            new.SetEnd(t.GetEnd())
            new.SetWidth(t.GetWidth())
            new.SetLayer(t.GetLayer())
        new.SetNet(net)
        new.SetLocked(True)
        board.Add(new)
        laid += 1
    print("power first: %d items laid, %s connection(s) left" % (laid, left))
    return left


def report(c, out, s, cur):
    """The finished board: a router's slivers taken up until none, the copper held to each net's current
    (frb_board_route.capacity), and copied into cad/ when DRC, parity and the capacity are clean (or --keep)."""
    import pcbnew
    import frb_board_route as R
    if s["by_type"].get("isolated_copper"):          # a pour's copy cut off from its net carries nothing: taken up
        board = pcbnew.LoadBoard(out)
        print("isolated pours taken up: %d" % R.drop_isolated(board, os.path.join(c["work"], c["name"] + "-drc.json")))
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        pcbnew.SaveBoard(out, board)
        s = BG.summary(BG.drc(c, out))
        print("DRC: %s" % s)
    for _ in range(5):                               # a router's sliver alone: taken up, nothing rerouted, until none
        if not (s["unconnected"] == 0 and s["violations"] and set(s["by_type"]) <= {"track_dangling", "via_dangling"}):
            break
        import shutil
        shutil.copy(out, out + ".before")
        board = pcbnew.LoadBoard(out)
        BG.prune_dangling(board, os.path.join(c["work"], c["name"] + "-drc.json"), types=("track_dangling", "via_dangling"))
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        pcbnew.SaveBoard(out, board)
        rep = BG.drc(c, out)
        was, s = s, BG.summary(rep)
        if s["unconnected"] > was["unconnected"]:    # a sliver that carried a link after all: put back, stop there
            shutil.copy(out + ".before", out)
            s = was
            print("a sliver carried a link: put back; DRC: %s" % s)
            break
        print("slivers taken up; DRC: %s" % s)
    brd = pcbnew.LoadBoard(out)
    short = R.capacity(brd, cur)
    for n, (a, got, ws, at) in sorted(short.items(), key=lambda kv: kv[1][1] - kv[1][0]):
        print("short of copper: %s needs %.0f A, carries %.1f A at %s (F, In1, In2, B: %s mm)" % (n, a, got, at, ws))
    for what, need, lines in cuts():                 # the feed's and the bus's pours, across their cuts
        got = [R.cut_amps(brd, n, line) for n, line in lines]
        total = sum(a for a, _w in got)
        print("%s %s: needs %.0f A, carries %.1f A (F, In1, In2, B: %s mm)"
              % ("short of copper:" if total < need else "copper ok:", what, need, total, [w for _a, w in got]))
        if total < need:
            short[what] = (need, total, [w for _a, w in got], None)
    print("capacity: %d net(s) short" % len(short))
    clean = s["violations"] == 0 and s["unconnected"] == 0 and s["parity"] == 0 and not short
    if clean or "--keep" in sys.argv:
        import shutil
        for f in (c["name"] + ".kicad_pcb", c["name"] + ".kicad_pro"):
            shutil.copy(os.path.join(c["work"], f), os.path.join(c["cad"], f))
        print("copied into", c["cad"])
    return 0 if clean else 1


def main():
    import pcbnew
    import frb_board_route as R
    c = cfg()
    if "--pour" in sys.argv:                         # the routed board poured afresh: its pours, DRC, capacity
        import shutil
        out = os.path.join(c["work"], c["name"] + ".kicad_pcb")
        os.makedirs(c["work"], exist_ok=True)
        best = os.path.join(c["work"], c["name"] + "-best.kicad_pcb")   # the last route's best board, else cad/'s
        if os.path.exists(best):
            shutil.copy(best, out)
        else:
            for f in (c["name"] + ".kicad_pcb", c["name"] + ".kicad_pro"):
                shutil.copy(os.path.join(c["cad"], f), os.path.join(c["work"], f))
        cur = R.net_currents(G.load_parts())
        table, of = R.classes(cur)
        board = pcbnew.LoadBoard(out)
        for z in list(board.Zones()):
            board.RemoveNative(z)
        print("%d pours" % R.pours(board, cur, table, of, [r[:4] for r in regions()]))
        pcbnew.SaveBoard(out, board)
        s = BG.summary(BG.drc(c, out))
        print("DRC: %s" % s)
        return report(c, out, s, cur)
    if "--finish" in sys.argv:                       # the best board's last links by the grid router, then re-poured
        import shutil
        out = os.path.join(c["work"], c["name"] + ".kicad_pcb")
        best_path = os.path.join(c["work"], c["name"] + "-best.kicad_pcb")
        if os.path.exists(best_path):
            shutil.copy(best_path, out)
        cur = R.net_currents(G.load_parts())
        table, of = R.classes(cur)
        s = finish_links(c, out, cur, table, of)
        clean = s["violations"] == 0 and s["unconnected"] == 0 and s["parity"] == 0
        if clean or "--keep" in sys.argv:
            for f in (c["name"] + ".kicad_pcb", c["name"] + ".kicad_pro"):
                shutil.copy(os.path.join(c["work"], f), os.path.join(c["cad"], f))
            print("copied into", c["cad"])
        return 0 if clean else 1
    c["place_only"] = True
    out, _left, problems, board = BG.build(c)
    if problems.get("unplaced"):
        print("could not place:", problems["unplaced"])
        return 1
    bad = check_placement(board)
    for b in bad:
        print(b)
    print("placement for the model:", export_placement(board))
    if bad or "--place" in sys.argv:
        print("placed:", out)
        return 1 if bad else 0
    # the copper: net classes by current (frb_board_route), routed, the wide nets poured, GND everywhere else
    m = G.load_parts()
    cur = R.net_currents(m)
    table, of = R.classes(cur)
    pro = os.path.join(c["work"], c["name"] + ".kicad_pro")
    pcbnew.SaveBoard(out, board)                     # a save writes the project too: the classes written after it
    R.write_classes(pro, table, of)
    import re
    import shutil
    placed = os.path.join(c["work"], c["name"] + "-placed.kicad_pcb")
    best_path = os.path.join(c["work"], c["name"] + "-best.kicad_pcb")
    shutil.copy(out, placed)
    best = None

    TIDY = {"track_dangling", "via_dangling", "isolated_copper"}   # what report() takes up itself

    def keep_best(s):                                # the board with the fewest open links, then faults, kept
        nonlocal best
        score = (s["unconnected"] + s["parity"], s["violations"])
        if best is None or score < best:
            best = score
            shutil.copy(out, best_path)
        return score == (0, 0)

    for attempt in range(3):                         # freerouting's outcome varies: a fresh route when one falls short
        shutil.copy(placed, out)
        board = pcbnew.LoadBoard(out)
        board.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(1.6))
        print("attempt %d - J7's escape: %d items; the power's plan: %d tracks"
              % (attempt + 1, R.escape_j7(board), draw_plan(board)))
        power_first(board, c, of, table)
        print("hand links: %d" % hand_links(board))
        route_w = {name: r for name, _a, r, _f in table}
        print("fan-out stubs: %d" % BG.fanout(board, {"/" + n: route_w[cls] for n, cls in of.items()}))
        left = route(board, c, c["passes"], c["timeout"])
        print("routed, %s connection(s) left by the router" % left)
        if left:                                     # a second pass carries on from the first, before any pour
            left = route(board, c, "20", c["timeout"])
            print("second pass, %s left" % left)
        BG.prune_stubs(board)
        made = R.pours(board, cur, table, of, [r[:4] for r in regions()])
        print("%d pours" % made)
        pcbnew.SaveBoard(out, board)
        rep = BG.drc(c, out)
        s = BG.summary(rep)
        print("DRC: %s" % s)
        if keep_best(s):
            break
        if s["unconnected"] + s["parity"] == 0 and set(s["by_type"]) <= TIDY:
            break                                    # nothing a reroute would mend: report() tidies it
        for rnd in range(2):                         # what DRC flagged taken up, the pours lifted, the router on again
            board = pcbnew.LoadBoard(out)
            BG.prune_dangling(board, os.path.join(c["work"], c["name"] + "-drc.json"))
            open_nets = {m for u in rep.get("unconnected_items", []) for i in u.get("items", [])
                         for m in re.findall(r"\[(.+?)\]", i.get("description", ""))}
            for t in list(board.GetTracks()):          # every open net's own tracks taken up, routed fresh
                if t.GetNetname() in open_nets and not t.IsLocked():
                    board.RemoveNative(t)
            for z in list(board.Zones()):
                board.RemoveNative(z)
            left = route(board, c, "30", c["timeout"])
            BG.prune_stubs(board)
            R.pours(board, cur, table, of, [r[:4] for r in regions()])
            pcbnew.SaveBoard(out, board)
            rep = BG.drc(c, out)
            s = BG.summary(rep)
            print("repair %d: %s left by the router; DRC: %s" % (rnd + 1, left, s))
            if keep_best(s):
                break
        if best == (0, 0) or (best[0] == 0 and set(s["by_type"]) <= TIDY):
            break
    shutil.copy(best_path, out)
    rep = BG.drc(c, out)
    s = BG.summary(rep)
    print("best: %s" % s)
    return report(c, out, s, cur)


if __name__ == "__main__":
    sys.exit(main())
