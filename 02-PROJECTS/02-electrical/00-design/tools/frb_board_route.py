#!/usr/bin/env python3
"""frb_board_route.py - the FRB board's copper (work row Y130; D-764, D-775). Run by frb_board_pcb.py after the placement.

Owns no fact. Each net's current comes from the record through frb_board_parts.py (FUSES, RELAYS and the fuses'
ratings): a fuse's output carries its rating; a source no fuse on the board protects (a PMU output, the feed) the sum
of the fuses it feeds, the feed capped at 60 A; a relay's contacts the largest current on any of them; GND the windows' returns through their 87a (K5-K8).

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
ROUTE_MAX = 8.0            # the widest track the router is asked for (mm)
POWER_CLEAR = 0.3          # a power pour's clearance (12 V, 2 oz)
POWER_GROW = 0.5          # how far a power pour reaches past its net's own track (mm): the tracks are routed at full
                          # width, so the pour only mirrors them, never taking a neighbour's layer under it
COPPER = (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu)
UNDER = {pcbnew.F_Cu: pcbnew.In1_Cu, pcbnew.B_Cu: pcbnew.In2_Cu}     # the inner layer a power track's pour lies on
OZ = {pcbnew.F_Cu: 2.0, pcbnew.In1_Cu: 1.0, pcbnew.In2_Cu: 1.0, pcbnew.B_Cu: 2.0}     # D-775
TRACK_CLEAR = 0.2          # every class's track clearance: freerouting holds one clearance between classes, and 0.2 is
                           # ample at 12 V (IPC-2221 B2: 0.1 to 30 V) and the least a 2 oz fab holds


POWER_LAYERS = ("F.Cu", "B.Cu")                # the power's tracks: the 2 oz outer layers (In1 is its pours')
SIGNAL_LAYERS = ("F.Cu", "In2.Cu", "B.Cu")      # the electronics': every layer but In1, the power's pours under its
                                                # tracks - the power is routed first and locked, so they go round it


def drop_nets(dsn, names):
    """The router's DSN without these nets in its network: their pads stay as obstacles, nothing routes them."""
    for n in names:
        dsn = re.sub(r'\n\s*\(net "?/%s"?\s*\(pins[^)]*\)\s*\)' % re.escape(n), "", dsn)
    return dsn


def dsn_classes(dsn, table, of, clearance=TRACK_CLEAR):
    """The router's DSN with its net classes written from `table` / `of` (classes()), whatever the board's project
    held: KiCad's exporter takes the classes from the project it has loaded, and a board loaded twice in one process
    may come back with none. Each class: its nets, the power's via or the signals', its route width and the clearance
    (um)."""
    nets = re.findall(r'\(net ("[^"]+"|\S+)', dsn[dsn.index("(network"):dsn.index("(wiring")])
    groups = {}
    for n in nets:
        bare = n.strip('"').lstrip("/")
        groups.setdefault(of.get(bare, "SIG") if bare != "GND" else "SIG", []).append(n)
    width = {name: r for name, _a, r, _f in table}
    vias = sorted(re.findall(r'\(padstack "(Via\[[^"]*_(\d+):\d+_um)"', dsn), key=lambda v: int(v[1]))
    small, large = (vias[0][0], vias[-1][0]) if vias else ("Via[0-3]_400:200_um",) * 2   # only what the library has
    out = []
    for name, members in groups.items():
        via = small if name == "SIG" else large
        out.append("    (class %s %s\n      (circuit\n        (use_via \"%s\")\n      )\n      (rule\n"
                   "        (width %d)\n        (clearance %d)\n      )\n    )\n"
                   % ("kicad_default" if name == "SIG" else name, " ".join(members), via,
                      round(width[name] * 1000), round(clearance * 1000)))
    i = dsn.index("    (class ")
    j = dsn.rindex("  )\n  (wiring")
    return dsn[:i] + "".join(out) + dsn[j:]


def class_layers(dsn):
    """The router's DSN with each net class held to its layers: the power classes to POWER_LAYERS, so the power's
    tracks are all on 2 oz copper, the rest to SIGNAL_LAYERS, which leave In1 to the power's pours."""
    def put(m):
        name = m.group(1)
        layers = POWER_LAYERS if re.match(r"P\d+$", name) else SIGNAL_LAYERS
        return m.group(0) + "\n        (use_layer %s)" % " ".join(layers)
    return re.sub(r"\(class (\S+).*?\(circuit", put, dsn, flags=re.S)       # a net's name may hold brackets


def ipc_width(amps, oz=2.0, rise=20.0, outer=True):
    """IPC-2221's track width (mm) for a current: I = k dT^0.44 A^0.725, A in square mils."""
    k = 0.048 if outer else 0.024
    area = (amps / (k * rise ** 0.44)) ** (1 / 0.725)
    return area / (1.37 * oz) * 0.0254


def ipc_amps(width, oz=2.0, rise=20.0, outer=True):
    """The inverse: the current (A) a copper width (mm) carries at the rise."""
    area = width / 0.0254 * 1.37 * oz
    return (0.048 if outer else 0.024) * rise ** 0.44 * area ** 0.725


NECK = 1.5                 # how far from a through-hole pin's edge a track may neck into it (mm)


def copper_run(ps, x, y, nx, ny):
    """The run of copper (mm) in the polygon set along the normal (nx, ny) through (x, y): each side walked out in
    0.05 mm steps, the last step bisected to 0.001, so a 0.5 mm track measures 0.5 - stepping alone read it 0.45
    (2.99 A), and a routed 3 A net came out "short" at a 0.5 track it carried (route 13, Y188)."""
    def at(d, sg):
        return pcbnew.VECTOR2I(MM(x + sg * nx * d), MM(y + sg * ny * d))
    if not ps.Contains(at(0.0, 1)):
        return 0.0
    w = 0.0
    for sg in (1, -1):
        lo, hi = 0.0, 0.05
        while hi < 30 and ps.Contains(at(hi, sg)):
            lo, hi = hi, hi + 0.05
        while hi - lo > 0.001:
            mid = (lo + hi) / 2
            if ps.Contains(at(mid, sg)):
                lo = mid
            else:
                hi = mid
        w += lo
    return w


def capacity(board, cur, least=3.0, step=1.0):
    """{net: (amps, the weakest section's amps, layer widths there, (x, y))} for every net of `least` A or more whose
    copper somewhere carries less than its current. A section is taken across each of the net's tracks every `step` mm:
    on every layer, the run of the net's own copper (tracks, pads, pours) along the normal through that point, each
    layer's width turned to amps by IPC-2221 at a 20 C rise for its weight (D-775), the layers summed - they are tied
    at every through-hole pin. Within NECK of a through-hole pin of its own net a section is not taken: a neck that short
    into a pin fed on every layer is the pin's. GND is left out: it is the pour everywhere else."""
    copper = {}

    def cu(code, layer):
        if (code, layer) not in copper:
            ps = pcbnew.SHAPE_POLY_SET()
            for t in board.GetTracks():
                if t.GetNetCode() == code and t.GetClass() == "PCB_TRACK" and t.GetLayer() == layer:
                    t.TransformShapeToPolygon(ps, layer, 0, MM(0.01), pcbnew.ERROR_INSIDE)
            for fp in board.GetFootprints():
                for p in fp.Pads():
                    if p.GetNetCode() == code and p.IsOnLayer(layer):
                        p.TransformShapeToPolygon(ps, layer, 0, MM(0.01), pcbnew.ERROR_INSIDE)
            for z in board.Zones():
                if z.GetNetCode() == code and z.IsOnLayer(layer):
                    ps.BooleanAdd(z.GetFilledPolysList(layer))
            ps.Simplify()
            copper[(code, layer)] = ps
        return copper[(code, layer)]

    run = copper_run
    pins = {}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                q = p.GetPosition()
                pins.setdefault(p.GetNetCode(), []).append((TOMM(q.x), TOMM(q.y), TOMM(max(p.GetSize().x, p.GetSize().y)) / 2))
    short = {}
    for t in board.GetTracks():
        n = t.GetNetname().lstrip("/")
        a = cur.get(n, 0.0)
        if t.GetClass() != "PCB_TRACK" or n == "GND" or a < least:
            continue
        x0, y0, x1, y1 = (TOMM(v) for v in (t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y))
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 0.2:
            continue
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        s = min(0.6, L / 2)
        while s <= L - min(0.6, L / 2) + 1e-9:
            x, y = x0 + ux * s, y0 + uy * s
            if any(math.hypot(x - px, y - py) < pr + NECK for px, py, pr in pins.get(t.GetNetCode(), ())):
                s += step                            # a neck into a through-hole pin: short, and fed on every layer
                continue
            ws = [run(cu(t.GetNetCode(), layer), x, y, -uy, ux) for layer in COPPER]
            amps = sum(ipc_amps(w, OZ[layer], outer=layer in (pcbnew.F_Cu, pcbnew.B_Cu))
                       for w, layer in zip(ws, COPPER) if w > 0)
            if amps < a and (n not in short or amps < short[n][1]):
                short[n] = (a, round(amps, 1), [round(w, 1) for w in ws], (round(x, 1), round(y, 1)))
            s += step
    return short


def net_currents(m):
    """{net: amps} from frb_board_parts (m): its FUSES, RELAYS and the record's ratings (m.FUSE)."""
    rating = {}
    for f in m.FUSES:
        s = re.sub(r"[^0-9.]", "", m.FUSE[f]["rating"] or "")
        rating[f] = float(s) if s else 0.0
    cur, fed = {}, {}
    for f, (a, b, _k) in m.FUSES.items():           # a fuse's output carries what that fuse lets through
        cur[b] = max(cur.get(b, 0.0), rating[f])
        fed[a] = fed.get(a, 0.0) + rating[f]
    for n, amps in fed.items():                      # a source no fuse here protects: the sum of the fuses it feeds
        cur.setdefault(n, amps)
    cur["FEED"] = min(cur.get("FEED", 0.0), 60.0)    # the feed: the battery's own fuse upstream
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


def pair_width(amps):
    """The width (mm) at which a power track on F (2 oz) and its pour under it on In1 (1 oz) carry `amps` at a 20 C
    rise between them (IPC-2221): the power's tracks are routed on F and B and each is poured on every layer under its
    own path (pours()), In1 first."""
    lo, hi = 0.05, 40.0
    for _ in range(60):
        w = (lo + hi) / 2
        if ipc_amps(w) + ipc_amps(w, 1.0, outer=False) >= amps:
            hi = w
        else:
            lo = w
    return hi


def classes(cur):
    """[(class, amps, route width, full width)] and {net: class} - SIG for the electronics' lines. A power class to
    10 A is routed at the width one 2 oz outer layer carries it at (ipc_width()), a heavier one at its pair_width();
    at least 0.5 (3.23 A on 2 oz; a 0.6 floor cost two links in the minis' row, route 14, Y188)."""
    out, of = [], {}
    for amps, name in CLASSES:                       # to 10 A on one outer layer alone; above, with its pour under it
        full = 0.25 if name == "SIG" else max(0.5, ipc_width(amps) if amps <= 10.0 else pair_width(amps))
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
    base["track_width"] = 0.2                          # the signals: off the USB4115's 0.2 pads on 0.5, the 2 oz fab's least
    base["via_diameter"], base["via_drill"] = 0.4, 0.2   # small enough to fan out of the USB4115's rows (a 4-layer fab's)
    keep = [base]
    for name, amps, route_w, _full in table:
        if name == "SIG":
            continue
        c = dict(base)
        c.update(name=name, clearance=TRACK_CLEAR, track_width=round(route_w, 2), via_diameter=1.0, via_drill=0.5,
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
    rules["min_via_diameter"] = 0.4
    rules["min_through_hole_diameter"] = 0.2
    rules["min_resolved_spokes"] = 1                   # a power pin's pour on one spoke is enough: its own track feeds it
    rules["min_copper_edge_clearance"] = 0.45          # the USB4115's own pegs sit 0.47 from its shield's pads (KiCad's
                                                       # footprint); a board edge keeps 0.6 by the router's band
    json.dump(pro, open(pro_path, "w", encoding="utf-8"), indent=2)


# J7's escape, drawn before the router (GCT's USB4115, two rows of 0.3 x 0.85 pads at 0.5, the A row forward): each
# signal pad (pad, how far out its stub runs, whether a via ends it); every stub 0.2 wide and parallel at 0.5, the vias
# 0.4 and staggered where two stand 0.5 apart; CC1 / CC2 run on to R24 / R25 on the top; each ground pad to its shield pin
J7_ESC = (("A4", 3.0, True), ("A5", 3.6, False), ("A6", 3.0, True), ("A7", 3.8, True), ("A9", 3.0, True),
          ("B9", 3.0, True), ("B7", 3.0, True), ("B6", 3.8, True), ("B5", 3.6, False), ("B4", 3.0, True))


def escape_j7(board, width=0.2, via_d=0.4, via_drill=0.2):
    """J7's stubs, vias and ground joins (J7_ESC), locked so the router keeps them. Returns how many items it drew."""
    MMv = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))
    fp = board.FindFootprintByReference("J7")
    if fp is None:
        return 0
    c = fp.GetPosition()
    cx, cy = TOMM(c.x), TOMM(c.y)
    pads = {p.GetNumber(): p for p in fp.Pads()}
    n = 0
    for num, reach, via in J7_ESC:
        p = pads[num]
        q = p.GetPosition()
        x, y = TOMM(q.x), TOMM(q.y)
        sign = -1 if y < cy else 1
        end = (x, cy + sign * reach)
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(q); t.SetEnd(MMv(*end)); t.SetWidth(MM(width)); t.SetLayer(pcbnew.F_Cu); t.SetNet(p.GetNet())
        t.SetLocked(True); board.Add(t); n += 1
        if via:
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(MMv(*end)); v.SetWidth(MM(via_d)); v.SetDrill(MM(via_drill)); v.SetNet(p.GetNet())
            v.SetLocked(True); board.Add(v); n += 1
    for num, ref in (("A5", "R24"), ("B5", "R25")):   # CC1 / CC2 on to their pull-downs on the top, square
        p = pads[num]
        r = board.FindFootprintByReference(ref)
        if r is None or r.IsFlipped():
            continue
        x, y = TOMM(p.GetPosition().x), TOMM(p.GetPosition().y)
        cc = [rp for rp in r.Pads() if rp.GetNetCode() == p.GetNetCode()][0]
        r.Move(MMv(x - TOMM(cc.GetPosition().x), 0))  # the resistor slid so its CC pad stands in line with the stub
        q = cc.GetPosition()
        reach = [e for e in J7_ESC if e[0] == num][0][1]
        a = MMv(x, cy + (-1 if y < cy else 1) * reach)
        b = MMv(x, TOMM(q.y))
        for s0, s1 in ((a, b), (b, q)):
            if s0 == s1:
                continue
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(s0); t.SetEnd(s1); t.SetWidth(MM(width)); t.SetLayer(pcbnew.F_Cu); t.SetNet(p.GetNet())
            t.SetLocked(True); board.Add(t); n += 1
    shields = [p for p in fp.Pads() if p.GetNumber() == "SH"]
    for num in ("A1", "A12", "B1", "B12"):
        p = pads[num]
        q = p.GetPosition()
        sh = min(shields, key=lambda s_: (s_.GetPosition().x - q.x) ** 2 + (s_.GetPosition().y - q.y) ** 2)
        x, y = TOMM(q.x), TOMM(q.y)
        bend = MMv(x, cy + (-1 if y < cy else 1) * 1.75)  # straight out past its neighbours' ends, then to its shield pin
        for a, b in ((q, bend), (bend, sh.GetPosition())):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(a); t.SetEnd(b); t.SetWidth(MM(0.25)); t.SetLayer(pcbnew.F_Cu); t.SetNet(p.GetNet())
            t.SetLocked(True); board.Add(t); n += 1
    return n


def prewire_minis(board, L, width=1.2, clear=0.25):
    """Each lap pad under the minis' block straight to the nearest pin of its own net on a mini (its fuse's output, or the
    input a PMU feed serves), on B.Cu, where nothing of another net lies within the clearance: a short wide link the
    router cannot thread between the minis' pins. Returns how many it drew."""
    MMv = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))
    minis = {ref for ref, (k, *_r) in L.FACE.items() if k == "mini"}
    pads_all = [(p, fp.GetReference()) for fp in board.GetFootprints() for p in fp.Pads()]
    n = 0
    for fp in board.GetFootprints():
        if fp.GetReference() not in ("J1", "J2", "J3"):
            continue
        for lp in fp.Pads():
            if not lp.GetNetname() or not lp.IsOnLayer(pcbnew.B_Cu):
                continue
            a = lp.GetPosition()
            ax, ay = TOMM(a.x), TOMM(a.y)
            if ax > L.bands()["M1"][3] + 1.0:          # only the minis' block's bands
                continue
            cand = [(q, ref) for (q, ref) in pads_all if ref in minis and q.GetNetCode() == lp.GetNetCode()]
            if not cand:
                continue
            cand.sort(key=lambda t: (TOMM(t[0].GetPosition().x) - ax) ** 2 + (TOMM(t[0].GetPosition().y) - ay) ** 2)
            pick = None
            for w in (width, 0.8, 0.5):                # the widest link that clears, to the nearer pin of its pair first
                for (q, _ref) in cand[:2]:
                    bx, by = TOMM(q.GetPosition().x), TOMM(q.GetPosition().y)
                    if ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5 > 8.0:
                        continue
                    dx, dy = bx - ax, by - ay
                    clear_all = True
                    for (o, _r) in pads_all:           # every other net's pad clear of the link by the clearance
                        if o.GetNetCode() == lp.GetNetCode() or not o.IsOnLayer(pcbnew.B_Cu):
                            continue
                        ox, oy = TOMM(o.GetPosition().x), TOMM(o.GetPosition().y)
                        r = max(TOMM(o.GetBoundingBox().GetWidth()), TOMM(o.GetBoundingBox().GetHeight())) / 2
                        tt = max(0.0, min(1.0, ((ox - ax) * dx + (oy - ay) * dy) / (dx * dx + dy * dy or 1)))
                        if ((ax + tt * dx - ox) ** 2 + (ay + tt * dy - oy) ** 2) ** 0.5 < r + w / 2 + clear:
                            clear_all = False
                            break
                    if clear_all:
                        pick = (q, w)
                        break
                if pick:
                    break
            if pick is None:
                continue
            q, width_used = pick
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(a); t.SetEnd(q.GetPosition()); t.SetWidth(MM(width_used)); t.SetLayer(pcbnew.B_Cu)
            t.SetNet(lp.GetNet()); t.SetLocked(True); board.Add(t); n += 1
    return n


SPOKE = 1.5               # a pour's spokes into a through-hole pin (mm): the factory's soldering takes the heat (D-783)
SPOKE_GAP = 0.5


def zone_on(board, net, layer, poly, priority, solid=True, clearance=POWER_CLEAR, min_w=0.3, conn="thermal"):
    """A pour of `poly` on one layer - one zone for each of its outlines (with their holes): a zone takes the first
    outline of a set only, so a net's corridor of several pieces, or its merged regions, would pour in part."""
    zs = []
    for i in range(poly.OutlineCount()):
        sub = pcbnew.SHAPE_POLY_SET()
        sub.AddOutline(poly.COutline(i))
        for h in range(poly.HoleCount(i)):
            sub.AddHole(poly.CHole(i, h))
        zs.append(_zone(board, net, layer, sub, priority, solid, clearance, min_w, conn))
    return zs


def _zone(board, net, layer, poly, priority, solid, clearance, min_w, conn):
    z = pcbnew.ZONE(board)
    z.SetNet(net)
    z.SetLayer(layer)
    z.SetAssignedPriority(priority)
    z.SetLocalClearance(MM(clearance))
    z.SetMinThickness(MM(min_w))
    # a through-hole pin on spokes, so the factory's soldering takes it on 2 oz copper; a surface pad joined whole
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if conn == "full" else
                       pcbnew.ZONE_CONNECTION_THT_THERMAL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefSpokeWidth(MM(SPOKE))
    z.SetThermalReliefGap(MM(SPOKE_GAP))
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


def hug(board, net, grow):
    """A polygon over a net's own copper on every layer - tracks, vias and pads, as one outline - grown by `grow` on
    either side: the corridor its pours take on all four layers, joined at every through-hole pin."""
    ps = pcbnew.SHAPE_POLY_SET()
    for t in board.GetTracks():
        if t.GetNetCode() == net.GetNetCode():
            t.TransformShapeToPolygon(ps, t.GetLayer() if t.GetClass() == "PCB_TRACK" else pcbnew.F_Cu, MM(grow),
                                      MM(0.01), pcbnew.ERROR_INSIDE)
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetCode() == net.GetNetCode():
                layer = pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
                p.TransformShapeToPolygon(ps, layer, MM(min(grow, 1.0)), MM(0.01), pcbnew.ERROR_INSIDE)
    if ps.OutlineCount() == 0:
        return None
    ps.Simplify()
    return ps


def pours(board, cur, table, of, regions):
    """The pours after routing. Each power net's corridor (hug()) on every layer, on its own tracks' layers first and
    the larger current first; the feed's and the always-hot bus's regions (`regions`: (net, rect, layers, priority) -
    the links' pads to their pins above all, their planes below the power); GND everywhere else."""
    full = {name: f for name, _a, _r, f in table}
    route = {name: r for name, _a, r, _f in table}
    nets = {board.GetNetInfo().GetNetItem(i).GetNetname().lstrip("/"): board.GetNetInfo().GetNetItem(i)
            for i in range(1, board.GetNetCount())}
    made = 0
    rank = {name: i for i, (_a, name) in enumerate(CLASSES)}
    for n, cls in of.items():
        if n not in nets or n in ("GND", "FEED", "BUS_AH") or cls in ("SIG",):
            continue
        ps = hug(board, nets[n], POWER_GROW)
        if ps is None:
            continue
        own = {t.GetLayer() for t in board.GetTracks() if t.GetNetCode() == nets[n].GetNetCode()
               and t.GetClass() == "PCB_TRACK"}
        near = {UNDER[ly] for ly in own if ly in UNDER}
        for layer in COPPER:                         # the same corridor on every layer: its own tracks' layers first,
            pri = 30 if layer in own else 22 if layer in near else 10   # then the inner layer right under them (the
            zone_on(board, nets[n], layer, ps, pri + rank[cls])          # one its width counts on), the far ones last
            made += 1
    merged = {}                                      # a net's regions on one layer as one zone, never two overlapping
    for n, (x0, y0, x1, y1), layers, pri in regions:
        for layer in layers:
            ps = merged.setdefault((n, layer, pri), pcbnew.SHAPE_POLY_SET())
            ps.BooleanAdd(rect_poly(x0, y0, x1, y1))
    for (n, layer, pri), ps in merged.items():
        if n in nets:
            ps.Simplify()
            zone_on(board, nets[n], layer, ps, pri, conn="full")    # 40-60 A: whole to every pin
            made += 1
    gnd = nets.get("GND")
    if gnd is not None:
        bb = board.GetBoardEdgesBoundingBox()
        w, h = TOMM(bb.GetWidth()), TOMM(bb.GetHeight())
        for layer in COPPER:
            zone_on(board, gnd, layer, rect_poly(0.0, 0.0, w, h), 1, solid=True, clearance=POWER_CLEAR)
            made += 1
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    if gnd is not None and stitch_gnd(board, gnd):     # the ground's layers tied together, then poured again round them
        filler.Fill(board.Zones())
    return made


STITCH = 1.0              # the ground's stitching search grid (mm)
STITCH_GAP = 2.5          # the least between two of its vias (mm)
STITCH_VIA = (0.6, 0.3)   # its vias: diameter, drill


def drop_isolated(board, drc_json):
    """Take up every pour the last DRC found isolated (its net, its layer, its outline round the place reported):
    a power net's copy on a layer, cut off from its pins there, carries nothing. Never GND's, nor a region's (40).
    Returns how many."""
    import json
    rep = json.load(open(drc_json, encoding="utf-8"))
    gone = 0
    for v in rep.get("violations", []):
        if v.get("type") != "isolated_copper":
            continue
        for it in v["items"]:
            m = re.match(r"Zone \[(.+?)\] on (\S+), priority (\d+)", it["description"])
            if not m or m.group(1) == "GND" or int(m.group(3)) >= 40:
                continue
            at = pcbnew.VECTOR2I(MM(it["pos"]["x"]), MM(it["pos"]["y"]))
            for z in list(board.Zones()):
                if z.GetNetname() == m.group(1) and board.GetLayerName(z.GetLayer()) == m.group(2) \
                        and z.GetAssignedPriority() == int(m.group(3)) and z.Outline().Collide(at, MM(0.5)):
                    board.RemoveNative(z)
                    gone += 1
                    break
    return gone


def stitch_gnd(board, gnd, pitch=STITCH):
    """A via on every point of a `pitch` grid (no two nearer than STITCH_GAP) where at least two layers are the ground's
    pour round it, every layer is some net's pour, and no other net's track or pad comes within its clearance (a pour
    clears round the via): the ground's islands joined layer to layer. No two vias of any kind nearer than STITCH_GAP,
    those already there counted. Returns how many."""
    by_layer, any_fill = {}, {}
    for z in board.Zones():
        for ly in COPPER:
            if z.IsOnLayer(ly) and not z.GetIsRuleArea():
                any_fill.setdefault(ly, pcbnew.SHAPE_POLY_SET()).BooleanAdd(z.GetFilledPolysList(ly))
                if z.GetNetCode() == gnd.GetNetCode():
                    by_layer.setdefault(ly, pcbnew.SHAPE_POLY_SET()).BooleanAdd(z.GetFilledPolysList(ly))
    if len(by_layer) < 2:
        return 0
    bb = board.GetBoardEdgesBoundingBox()
    w, h = TOMM(bb.GetWidth()), TOMM(bb.GetHeight())
    r = STITCH_VIA[0] / 2 + 0.25                      # the via and a margin all round it inside every layer's ground
    ring = [(0, 0)] + [(r * math.cos(a * math.pi / 4), r * math.sin(a * math.pi / 4)) for a in range(8)]
    placed = [(TOMM(t.GetPosition().x), TOMM(t.GetPosition().y)) for t in board.GetTracks()   # vias already there
              if t.GetClass() == "PCB_VIA"]
    keep = {}                                         # every other net's tracks and pads, by layer, with their clearance
    gap = STITCH_VIA[0] / 2 + POWER_CLEAR
    for t in board.GetTracks():
        if t.GetNetCode() != gnd.GetNetCode():
            for ly in COPPER:
                if t.IsOnLayer(ly):
                    t.TransformShapeToPolygon(keep.setdefault(ly, pcbnew.SHAPE_POLY_SET()), ly, MM(gap), MM(0.01),
                                              pcbnew.ERROR_OUTSIDE)
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetCode() != gnd.GetNetCode():
                for ly in COPPER:
                    if p.IsOnLayer(ly) or p.HasHole():
                        p.TransformShapeToPolygon(keep.setdefault(ly, pcbnew.SHAPE_POLY_SET()), ly, MM(gap + 0.1),
                                                  MM(0.01), pcbnew.ERROR_OUTSIDE)
    n = 0
    y = pitch
    while y < h - pitch / 2:
        x = pitch
        while x < w - pitch / 2:
            inside = lambda ps: all(ps.Contains(pcbnew.VECTOR2I(MM(x + dx), MM(y + dy))) for dx, dy in ring)
            if all((x - px) ** 2 + (y - py) ** 2 >= STITCH_GAP ** 2 for px, py in placed) and \
                    all(ly in any_fill and inside(any_fill[ly]) for ly in COPPER) and \
                    not any(ly in keep and keep[ly].Contains(pcbnew.VECTOR2I(MM(x), MM(y))) for ly in COPPER) and \
                    sum(1 for ly in COPPER if ly in by_layer and inside(by_layer[ly])) >= 2:
                placed.append((x, y))
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
                v.SetWidth(MM(STITCH_VIA[0]))
                v.SetDrill(MM(STITCH_VIA[1]))
                v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                v.SetNet(gnd)
                board.Add(v)
                n += 1
            x += pitch
        y += pitch
    return n


def cut_amps(board, net, line, step=0.05):
    """What a net's copper carries across a line ((x0, y0, x1, y1), mm) at a 20 C rise: on each layer the length of the
    line inside its copper (tracks, pads, pours), as one width by IPC-2221 for the layer's weight, the layers summed."""
    x0, y0, x1, y1 = line
    L = math.hypot(x1 - x0, y1 - y0)
    code = None
    for i in range(1, board.GetNetCount()):
        if board.GetNetInfo().GetNetItem(i).GetNetname().lstrip("/") == net:
            code = i
    total, widths = 0.0, []
    for layer in COPPER:
        ps = pcbnew.SHAPE_POLY_SET()
        for t in board.GetTracks():
            if t.GetNetCode() == code and t.IsOnLayer(layer):
                t.TransformShapeToPolygon(ps, layer, 0, MM(0.01), pcbnew.ERROR_INSIDE)
        for fp in board.GetFootprints():
            for p in fp.Pads():
                if p.GetNetCode() == code and p.IsOnLayer(layer):
                    p.TransformShapeToPolygon(ps, layer, 0, MM(0.01), pcbnew.ERROR_INSIDE)
        for z in board.Zones():
            if z.GetNetCode() == code and z.IsOnLayer(layer) and not z.GetIsRuleArea():
                ps.BooleanAdd(z.GetFilledPolysList(layer))
        n = max(int(L / step), 1)
        w = sum(step for k in range(n) if ps.Contains(pcbnew.VECTOR2I(MM(x0 + (x1 - x0) * (k + 0.5) / n),
                                                                        MM(y0 + (y1 - y0) * (k + 0.5) / n))))
        widths.append(round(w, 1))
        if w > 0:
            total += ipc_amps(w, OZ[layer], outer=layer in (pcbnew.F_Cu, pcbnew.B_Cu))
    return total, widths
