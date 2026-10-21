#!/usr/bin/env python3
"""frb_board_route.py - the FRB board's copper (work row Y130; D-764, D-775). Run by frb_board_pcb.py after the placement.

Owns no fact. Each net's current comes from the record through frb_board_parts.py (FUSES, RELAYS and the fuses'
ratings): a fuse's output carries its rating; a bus the sum of the fuses it feeds, capped by the fuse or the feed above
it; a relay's contacts the largest current on any of them; GND the windows' returns through their 87a (K5-K8).

The copper is 2 oz outer and 1 oz inner (D-775). A track's width is IPC-2221's for its current at a 20 C rise on a 2 oz
outer layer. freerouting 1.9 routes every connection at that width up to ROUTE_MAX; then every net wider than that is
widened by a pour hugging its own tracks and pads on the layer they run on, as far as the other nets' clearances allow.
The feed and the always-hot bus are poured on In1 in their own regions (the service block; the strip over the minis'
inputs). GND is In2 whole, and the outer layers' free copper is poured with it.
"""
import math
import re

import pcbnew

MM = pcbnew.FromMM
TOMM = pcbnew.ToMM
ROUTE_MAX = 3.0            # the widest track the router is asked for (mm)
POWER_CLEAR = 0.3          # a power net's clearance (12 V, 2 oz)


def ipc_width(amps, oz=2.0, rise=20.0, outer=True):
    """IPC-2221's track width (mm) for a current: I = k dT^0.44 A^0.725, A in square mils."""
    k = 0.048 if outer else 0.024
    area = (amps / (k * rise ** 0.44)) ** (1 / 0.725)
    return area / (1.37 * oz) * 0.0254


def net_currents(m):
    """{net: amps} from frb_board_parts (m): its FUSES, RELAYS and the record's ratings (m.FUSE)."""
    rating = {}
    for f in m.FUSES:
        s = re.sub(r"[^0-9.]", "", m.FUSE[f]["rating"] or "")
        rating[f] = float(s) if s else 0.0
    cur = {}
    for f, (a, b, _k) in m.FUSES.items():
        cur[b] = max(cur.get(b, 0.0), rating[f])
        cur[a] = cur.get(a, 0.0) + rating[f]
    for n, cap in (("FEED", 60.0), ("BUS_AH", rating["F30"])):
        cur[n] = min(cur.get(n, 0.0), cap)
    for _ in range(3):                                # a relay's contacts carry what any of them does
        for (c30, _c85, _c86, c87, c87a) in m.RELAYS.values():
            nets = [n for n in (c30, c87, c87a) if n and n != "GND"]
            a = max([cur.get(n, 0.0) for n in nets] + [0.0]) or 15.0    # a PMU-fed contact: the relay's own 15 A class
            for n in nets:
                cur[n] = max(cur.get(n, 0.0), a)
    win = sum(cur.get(m.RELAYS[k][0], 0.0) for k in ("K5", "K7"))       # the two windows' returns, one motor each
    cur["GND"] = max(cur.get("GND", 0.0), win)
    return cur


CLASSES = [(1.0, "SIG"), (3.0, "P3"), (7.5, "P7"), (10.0, "P10"), (15.0, "P15"), (20.0, "P20"), (30.0, "P30"),
           (60.0, "P60")]


def classes(cur):
    """[(class, amps, route width, full width)] and {net: class} - SIG for the electronics' lines."""
    out, of = [], {}
    for amps, name in CLASSES:
        full = 0.25 if name == "SIG" else max(0.5, ipc_width(amps))
        out.append((name, amps, min(full, ROUTE_MAX), full))
    for n, a in cur.items():
        for amps, name in CLASSES:
            if a <= amps:
                of[n] = name
                break
        else:
            of[n] = "P60"
    return out, of


def write_classes(pro_path, table, of):
    """The project's net classes: one per current band, each net named in a pattern (D-775)."""
    import json
    pro = json.load(open(pro_path, encoding="utf-8"))
    ns = pro["net_settings"]
    base = dict(ns["classes"][0])
    base["clearance"] = 0.2                            # 2 oz outer: 0.2 the least a fab holds
    base["track_width"] = 0.25
    keep = [base]
    for name, amps, route_w, _full in table:
        if name == "SIG":
            continue
        c = dict(base)
        c.update(name=name, clearance=POWER_CLEAR, track_width=round(route_w, 2), via_diameter=1.0, via_drill=0.5,
                 priority=len(keep))
        keep.append(c)
    ns["classes"] = keep
    pats = []
    for n, cls in sorted(of.items()):
        if cls != "SIG":
            pats.append({"netclass": cls, "pattern": "/" + re.escape(n)})
    ns["netclass_patterns"] = pats
    rules = pro["board"]["design_settings"]["rules"]
    rules["min_clearance"] = 0.2
    rules["min_track_width"] = 0.2
    json.dump(pro, open(pro_path, "w", encoding="utf-8"), indent=2)


def zone_on(board, net, layer, poly, priority, solid=True, clearance=POWER_CLEAR, min_w=0.3):
    z = pcbnew.ZONE(board)
    z.SetNet(net)
    z.SetLayer(layer)
    z.SetAssignedPriority(priority)
    z.SetLocalClearance(MM(clearance))
    z.SetMinThickness(MM(min_w))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.Outline().RemoveAllContours()
    z.Outline().Append(poly)
    board.Add(z)
    return z


def rect_poly(x0, y0, x1, y1):
    ps = pcbnew.SHAPE_POLY_SET()
    ps.NewOutline()
    for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        ps.Append(MM(x), MM(y))
    return ps


def hug(board, net, layer, grow):
    """A polygon over a net's own tracks and pads on one layer, each grown by `grow` on either side."""
    ps = pcbnew.SHAPE_POLY_SET()
    for t in board.GetTracks():
        if t.GetNetCode() == net.GetNetCode() and t.GetLayer() == layer and t.GetClass() == "PCB_TRACK":
            t.TransformShapeToPolygon(ps, layer, MM(grow), MM(0.01), pcbnew.ERROR_INSIDE)
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetCode() == net.GetNetCode() and p.IsOnLayer(layer):
                p.TransformShapeToPolygon(ps, layer, MM(min(grow, 1.0)), MM(0.01), pcbnew.ERROR_INSIDE)
    if ps.OutlineCount() == 0:
        return None
    ps.Simplify()
    return ps


def pours(board, cur, table, of, regions):
    """The pours after routing: the wide nets hugged on their own layers, the feed and bus on In1, GND everywhere else."""
    full = {name: f for name, _a, _r, f in table}
    route = {name: r for name, _a, r, _f in table}
    nets = {board.GetNetInfo().GetNetItem(i).GetNetname().lstrip("/"): board.GetNetInfo().GetNetItem(i)
            for i in range(1, board.GetNetCount())}
    made = 0
    for n, cls in of.items():
        if n not in nets or n == "GND" or full[cls] <= route[cls] + 0.05:
            continue
        grow = (full[cls] - route[cls]) / 2
        for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
            ps = hug(board, nets[n], layer, grow)
            if ps is not None:
                zone_on(board, nets[n], layer, ps, 20)
                made += 1
    for n, (x0, y0, x1, y1) in regions:              # the feed's and the bus's own In1 regions
        if n in nets:
            zone_on(board, nets[n], pcbnew.In1_Cu, rect_poly(x0, y0, x1, y1), 30)
            made += 1
    gnd = nets.get("GND")
    if gnd is not None:
        bb = board.GetBoardEdgesBoundingBox()
        w, h = TOMM(bb.GetWidth()), TOMM(bb.GetHeight())
        for layer, pri in ((pcbnew.In2_Cu, 1), (pcbnew.In1_Cu, 1), (pcbnew.F_Cu, 1), (pcbnew.B_Cu, 1)):
            zone_on(board, gnd, layer, rect_poly(0.0, 0.0, w, h), pri, solid=False, clearance=POWER_CLEAR)
            made += 1
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    return made
