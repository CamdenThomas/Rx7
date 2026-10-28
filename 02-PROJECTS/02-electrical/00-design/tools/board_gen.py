#!/usr/bin/env python3
"""board_gen.py - lays out a KiCad board from its sheet (work row Y102; the CU plan, D-709 to D-735).

Run with KiCad's own Python (pcbnew). Owns no fact: the parts, values and nets are the sheet's (kicad-cli
exports its netlist, so the board keeps schematic parity); where each part goes is the caller's placement
(cu_*_pcb.py - the face's controls on their holes, the connectors on their walls), and every part the
caller does not place is placed here, on the side it asks, as near the parts it connects to as the free
board allows. Then freerouting 1.9 routes it (memory: GND routed as a signal, a band kept free inside the
edge), GND is poured on both outer layers and stitched, and kicad-cli's DRC is run until no stitching via
dangles. The project's rules are its own .kicad_pro - copied whole beside the board before any save (a board
saved without its project loses them).

    cfg = dict(name, cad (the project folder), w, h, corner, layers (2 or 4), planes {net: "In1" | "In2"},
               fixed [(ref, x, y, rot, side)], auto_side {ref: "F" | "B"}, holes [(x, y, drill)],
               keepouts [(x0, y0, x1, y1, side)], texts [(text, x, y, side, size)], title, rev, date)
    build(cfg) -> (board path, unconnected count, DRC report dict)
"""
import json
import math
import os
import shutil
import subprocess
import sys

import pcbnew

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
from check import parse_sexpr, kids, kid, val  # noqa: E402

MM = pcbnew.FromMM
TOMM = pcbnew.ToMM
KICAD_CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
KICAD_FPS = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/"
FREEROUTING = os.path.expanduser("~/.local/share/freerouting/freerouting.jar")
LAYER_OF = {"In1": pcbnew.In1_Cu, "In2": pcbnew.In2_Cu}


def V(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


def read_netlist(path):
    root = parse_sexpr(open(path, encoding="utf-8").read())
    comps = {}
    for c in kids(kid(root, "components"), "comp"):
        fields = {}
        for f in kids(kid(c, "fields") or [], "field"):
            fields[val(f, "name")] = f[2] if len(f) > 2 and isinstance(f[2], str) else ""
        props = {val(p, "name"): val(p, "value", "") for p in kids(c, "property")}
        comps[val(c, "ref")] = dict(value=val(c, "value"), footprint=val(c, "footprint"), tstamp=val(c, "tstamps"),
                                    datasheet=fields.get("Datasheet", ""), description=fields.get("Description", ""),
                                    dnp="dnp" in props, fields=fields)
    nets = {}
    for n in kids(kid(root, "nets"), "net"):
        nets[val(n, "name")] = [(val(x, "ref"), val(x, "pin")) for x in kids(n, "node")]
    return comps, nets


def lib_path(cad, lib):
    local = os.path.join(cad, lib + ".pretty")
    return local if os.path.isdir(local) else KICAD_FPS + lib + ".pretty"


# ------------------------------------------------------------------ geometry helpers
def fp_box(fp):
    """The footprint's courtyard box on the board, mm (x0, y0, x1, y1); its pads' box when it has none."""
    for layer in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
        poly = fp.GetCourtyard(layer)
        if poly.OutlineCount():
            b = poly.BBox()
            return (TOMM(b.GetLeft()), TOMM(b.GetTop()), TOMM(b.GetRight()), TOMM(b.GetBottom()))
    b = fp.GetBoundingBox(False)
    return (TOMM(b.GetLeft()), TOMM(b.GetTop()), TOMM(b.GetRight()), TOMM(b.GetBottom()))


def overlaps(a, b, gap):
    return not (a[2] + gap <= b[0] or b[2] + gap <= a[0] or a[3] + gap <= b[1] or b[3] + gap <= a[1])


def tht_boxes(fp):
    out = []
    for p in fp.Pads():
        if p.HasHole():
            b = p.GetBoundingBox()
            out.append((TOMM(b.GetLeft()), TOMM(b.GetTop()), TOMM(b.GetRight()), TOMM(b.GetBottom())))
    return out


# ------------------------------------------------------------------ the board
_K = "${KICAD10_3DMODEL_DIR}/"
_D = "${RX7_MODELS}/rx7-drawn/"
DRAWN = {   # KiCad's model a footprint names, absent from this machine's library -> the one models_gen.py draws (Y181)
    _K + "Connector_Molex.3dshapes/Molex_Micro-Fit_3.0_43045-2400_2x12_P3.00mm_Horizontal.step": _D + "molex-43045-2400.step",
    _K + "Connector_Molex.3dshapes/Molex_Mini-Fit_Jr_5569-04A1_2x02_P4.20mm_Horizontal.step": _D + "molex-5569-04a1.step",
    _K + "Package_DFN_QFN.3dshapes/Texas_RNX0012C_VQFN-14-11-1EP_2x3mm_P0.5mm_EP0.25x1.825mm.step": _D + "ti-rnx-vqfn14.step",
    _K + "Package_SO.3dshapes/HTSSOP-44-1EP_6.1x14mm_P0.635mm_EP5.2x14mm_Mask4.31x8.26mm.step": _D + "htssop44-ep.step",
    _K + "Package_QFP.3dshapes/TQFP-48-1EP_7x7mm_P0.5mm_EP4.11x4.11mm.step": _D + "ti-tqfp48-ep.step",
    _K + "Connector_USB.3dshapes/USB_C_Receptacle_GCT_USB4115-03-C.step": _D + "gct-usb4115-03-c.step",
    _K + "Fuse.3dshapes/Fuse_1812_4532Metric.step": _D + "fuse-1812.step",
    _K + "Fuse.3dshapes/Fuseholder_Keystone_3555-2.step": _D + "keystone-3555-2.step",
}


def use_models(path, mapping):
    """Point footprints whose KiCad 3D model is missing on this machine at the ones tools/models_gen.py draws
    (mapping: the model path as the footprint names it -> the drawn one)."""
    t = open(path, encoding="utf-8").read()
    for a, b in mapping.items():
        t = t.replace('"%s"' % a, '"%s"' % b)
    open(path, "w", encoding="utf-8").write(t)


def notch_box(cfg, edge=0.0):
    """The notched corner as (x0, y0, x1, y1), grown by edge, or None: cfg "notch" its side in mm, "notch_at" the
    corner - "br" (the default), "bl", "tr" or "tl", in KiCad's frame (y runs down)."""
    n = cfg.get("notch", 0.0)
    if n <= 0:
        return None
    w, h, at = cfg["w"], cfg["h"], cfg.get("notch_at", "br")
    x0, x1 = (w - n - edge, w + 1.0) if at[1] == "r" else (-1.0, n + edge)
    y0, y1 = (h - n - edge, h + 1.0) if at[0] == "b" else (-1.0, n + edge)
    return (x0, y0, x1, y1)


def in_notch(cfg, x, y, edge=0.0):
    """True inside the notched corner, or within edge of it."""
    b = notch_box(cfg, edge)
    return b is not None and b[0] < x < b[2] and b[1] < y < b[3]


def notch_pts(w, h, n, at, inset=0.0):
    """The board's outline as a polygon, the notched corner cut square (inset each side)."""
    i = inset
    pts = {"tl": (i, i), "tr": (w - i, i), "br": (w - i, h - i), "bl": (i, h - i)}
    order = ["tl", "tr", "br", "bl"]
    out = []
    for c in order:
        if c != at or n <= 0:
            out.append(pts[c])
            continue
        x, y = pts[c]
        dx = -n if c[1] == "r" else n
        dy = -n if c[0] == "b" else n
        # the corner's three points, in the clockwise walk's order
        if c == "tl":
            out += [(x, y + dy), (x + dx, y + dy), (x + dx, y)]
        elif c == "tr":
            out += [(x + dx, y), (x + dx, y + dy), (x, y + dy)]
        elif c == "br":
            out += [(x, y + dy), (x + dx, y + dy), (x + dx, y)]
        else:
            out += [(x + dx, y), (x + dx, y + dy), (x, y + dy)]
    return out


def outline(board, w, h, r, notch=0.0, at="br"):
    def seg(a, b):
        s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(*a)); s.SetEnd(V(*b)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.05)); board.Add(s)

    def arc(c, a0):
        s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_ARC)
        p = lambda ang: (c[0] + r * math.cos(math.radians(ang)), c[1] + r * math.sin(math.radians(ang)))
        s.SetArcGeometry(V(*p(a0)), V(*p(a0 + 45)), V(*p(a0 + 90)))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.05)); board.Add(s)
    if r <= 0:
        seg((0, 0), (w, 0)); seg((w, 0), (w, h)); seg((w, h), (0, h)); seg((0, h), (0, 0))
        return
    if notch > 0:                                   # one corner cut square (the DU carrier, Y116), the others plain
        pts = notch_pts(w, h, notch, at)
        for a, b in zip(pts, pts[1:] + pts[:1]):
            seg(a, b)
        return
    seg((r, 0), (w - r, 0)); seg((w, r), (w, h - r)); seg((w - r, h), (r, h)); seg((0, h - r), (0, r))
    arc((w - r, r), 270); arc((w - r, h - r), 0); arc((r, h - r), 90); arc((r, r), 180)


def zone(board, net, layer, w, h, inset=0.3, rule=False, solid=False, notch=0.0, at="br"):
    z = pcbnew.ZONE(board)
    if rule:
        z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
        z.SetDoNotAllowZoneFills(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    else:
        z.SetNet(net); z.SetLayer(layer)
    o = z.Outline(); o.NewOutline()
    pts = ((inset, inset), (w - inset, inset), (w - inset, h - inset), (inset, h - inset))
    if notch > 0:
        pts = notch_pts(w, h, notch + inset, at, inset)
    for x, y in pts:
        o.Append(MM(x), MM(y))
    if not rule:
        z.SetLocalClearance(MM(0.3)); z.SetMinThickness(MM(0.25))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)    # a sliver no via reaches is copper, not ground
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(MM(0.3)); z.SetThermalReliefSpokeWidth(MM(0.35))
    board.Add(z)
    return z


def text(board, t, x, y, side, size):
    tx = pcbnew.PCB_TEXT(board); tx.SetText(t); tx.SetPosition(V(x, y))
    tx.SetLayer(pcbnew.B_SilkS if side == "B" else pcbnew.F_SilkS)
    tx.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size))); tx.SetTextThickness(MM(size * 0.15))
    if side == "B":
        tx.SetMirrored(True)
    board.Add(tx)


# ------------------------------------------------------------------ placing what the caller did not
def auto_place(board, cfg, placed_fps, todo, pin_net, net_pads, step=0.5, gap=0.3, edge=0.8):
    """Each part in todo, biggest first, at the free spot nearest the centre of the pads it shares nets with
    (power and ground nets ignored), on its side; a spot is free when its courtyard clears every part on that
    side, every through-hole pad on either, the keepouts, and the edge."""
    w, h = cfg["w"], cfg["h"]
    side_boxes = {"F": [], "B": []}
    holes = []
    for fp in placed_fps:
        s = "B" if fp.IsFlipped() else "F"
        if not any(fp.GetCourtyard(ly).OutlineCount() for ly in (pcbnew.F_CrtYd, pcbnew.B_CrtYd)) and fp.Pads():
            for p in fp.Pads():                         # a courtyard-less pad field (the FRB's wire holes, even one alone):
                                                        # each pad on its side, never the box from its origin to it
                if p.HasHole():
                    continue
                b = p.GetBoundingBox()
                ps = "B" if p.IsOnLayer(pcbnew.B_Cu) and not p.IsOnLayer(pcbnew.F_Cu) else "F"
                side_boxes[ps].append((TOMM(b.GetLeft()), TOMM(b.GetTop()), TOMM(b.GetRight()), TOMM(b.GetBottom())))
        else:
            side_boxes[s].append(fp_box(fp))
        holes += tht_boxes(fp)
    has_tht = lambda fp: any(p.HasHole() for p in fp.Pads())
    ko = list(cfg.get("keepouts", []))
    for (x, y, r) in cfg.get("cutouts", []):
        ko.append((x - r - edge, y - r - edge, x + r + edge, y + r + edge, "FB"))
    nb = notch_box(cfg, edge)
    if nb is not None:
        ko.append(nb + ("FB",))
    for (x0, y0, x1, y1, s) in ko:
        for ss in (("F", "B") if s == "FB" else (s,)):
            side_boxes[ss].append((x0, y0, x1, y1))
    for (x, y, d) in cfg.get("holes", []):
        holes.append((x - d / 2 - 0.5, y - d / 2 - 0.5, x + d / 2 + 0.5, y + d / 2 + 0.5))
    power = set(cfg.get("ignore_nets", ())) | {"GND", "/GND", "PGND", "+3V3", "+5V"}

    def target(fp):
        pts = []
        for p in fp.Pads():
            n = pin_net.get((fp.GetReference(), p.GetNumber()))
            if not n or n in power or n.lstrip("/").startswith("+"):
                continue
            for (q, ref) in net_pads.get(n, []):
                if ref != fp.GetReference() and ref in placed_set:
                    pts.append(q)
        if not pts:
            return cfg.get("default_target", (w / 2, h / 2))
        return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))

    placed_set = {fp.GetReference() for fp in placed_fps}
    near = cfg.get("near", {})
    # the caller's aimed parts first, in the order it lists them (the closest-coupled first); then biggest first
    order = sorted(todo, key=lambda fp: ((list(near).index(fp.GetReference()) if fp.GetReference() in near else len(near)),
                                         -((fp_box(fp)[2] - fp_box(fp)[0]) * (fp_box(fp)[3] - fp_box(fp)[1]))))
    failed = []
    for fp in order:
        side = cfg["auto_side"].get(fp.GetReference(), cfg.get("auto_default", "B"))
        if side == "B" and not fp.IsFlipped():
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        tx, ty = cfg.get("near", {}).get(fp.GetReference()) or target(fp)   # a caller's own aim (a buck's decoupling)
        tht = has_tht(fp)
        region = cfg.get("regions", {}).get(cfg.get("group_of", {}).get(fp.GetReference()))
        if region:                                       # its block's region first (cfg regions), aimed inside it
            tx = min(max(tx, region[0]), region[2]); ty = min(max(ty, region[1]), region[3])
        best = None
        for attempt in ((region,) if region else ()) + (None,):
            if best is not None:
                break
            rx0, ry0, rx1, ry1 = attempt if attempt else (edge, edge, w - edge, h - edge)
            for rot in (0, 90):
                fp.SetOrientationDegrees(rot)
                fp.SetPosition(V(0, 0))
                b0 = fp_box(fp)
                pins0 = tht_boxes(fp)                       # its pins, which alone come through to the other side
                bw, bh = b0[2] - b0[0], b0[3] - b0[1]
                ys = [ry0 + i * step for i in range(int((ry1 - ry0 - bh) / step) + 1)]
                xs = [rx0 + i * step for i in range(int((rx1 - rx0 - bw) / step) + 1)]
                for y in ys:
                    for x in xs:
                        box = (x, y, x + bw, y + bh)
                        if box[0] < edge or box[1] < edge or box[2] > w - edge or box[3] > h - edge:
                            continue
                        cx, cy = (x + bw / 2), (y + bh / 2)
                        d = (cx - tx) ** 2 + (cy - ty) ** 2
                        if best is not None and d >= best[0]:
                            continue
                        if any(overlaps(box, o, gap) for o in side_boxes[side]):
                            continue
                        if tht:
                            dx, dy = x - b0[0], y - b0[1]
                            pins = [(a + dx, b + dy, c + dx, e + dy) for (a, b, c, e) in pins0]
                            if any(overlaps(pb, o, gap) for pb in pins for o in side_boxes["F" if side == "B" else "B"]):
                                continue                     # its pins come through to the other side
                        if any(overlaps(box, o, gap) for o in holes):
                            continue
                        best = (d, rot, x - b0[0], y - b0[1], box)
        if best is None and fp.GetReference() in cfg.get("fallback", ()) :
            other = "F" if side == "B" else "B"                 # a small part may take the other side
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
            side = other
            for rot in (0, 90):
                fp.SetOrientationDegrees(rot)
                fp.SetPosition(V(0, 0))
                b0 = fp_box(fp)
                bw, bh = b0[2] - b0[0], b0[3] - b0[1]
                for y in [edge + i * step for i in range(int((h - 2 * edge - bh) / step) + 1)]:
                    for x in [edge + i * step for i in range(int((w - 2 * edge - bw) / step) + 1)]:
                        box = (x, y, x + bw, y + bh)
                        d = (x + bw / 2 - tx) ** 2 + (y + bh / 2 - ty) ** 2
                        if best is not None and d >= best[0]:
                            continue
                        if any(overlaps(box, o, gap) for o in side_boxes[side]) or any(overlaps(box, o, gap) for o in holes):
                            continue
                        best = (d, rot, x - b0[0], y - b0[1], box)
        if best is None:
            failed.append(fp.GetReference())
            continue
        _d, rot, px, py, box = best
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(V(px, py))
        side_boxes[side].append(fp_box(fp))
        holes += tht_boxes(fp)
        placed_set.add(fp.GetReference())
        for p in fp.Pads():
            n = pin_net.get((fp.GetReference(), p.GetNumber()))
            if n:
                q = p.GetPosition()
                net_pads.setdefault(n, []).append(((TOMM(q.x), TOMM(q.y)), fp.GetReference()))
    return failed


# ------------------------------------------------------------------ routing
def tidy_tracks(board, tol=0.005):
    """A net's track ends within `tol` mm of each other on one layer made one point, then the tracks of no length and
    the exact duplicates taken up: the debris a session's snapping leaves, which the router cannot normalise (its log's
    "The normalization of net ... failed") and keeps as it is. Returns how many tracks went."""
    t_ = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]
    ends = {}
    for t in t_:
        for get, put in ((t.GetStart, t.SetStart), (t.GetEnd, t.SetEnd)):
            q = get()
            key = (t.GetNetCode(), t.GetLayer())
            for a in ends.setdefault(key, []):
                if a != q and abs(a.x - q.x) <= MM(tol) and abs(a.y - q.y) <= MM(tol):
                    put(pcbnew.VECTOR2I(a.x, a.y))
                    break
            else:
                ends[key].append(pcbnew.VECTOR2I(q.x, q.y))
    seen, gone = set(), 0
    for t in t_:
        a, b = t.GetStart(), t.GetEnd()
        key = (t.GetNetCode(), t.GetLayer(), t.GetWidth()) + tuple(sorted(((a.x, a.y), (b.x, b.y))))
        if a == b or key in seen:
            board.RemoveNative(t)
            gone += 1
        else:
            seen.add(key)
    return gone


def freeroute(board, cfg, passes="10", timeout=1500):
    if not os.path.exists(FREEROUTING):
        return None
    w, h = cfg["w"], cfg["h"]
    band = []
    rects = [(0, 0, w, 0.6), (0, h - 0.6, w, h), (0, 0, 0.6, h), (w - 0.6, 0, w, h)]
    nb = notch_box(cfg, 0.6)
    if nb is not None:
        rects.append((max(nb[0], 0.0), max(nb[1], 0.0), min(nb[2], w), min(nb[3], h)))
    for (x, y, r) in cfg.get("cutouts", []):            # nor a cut-out's edge
        rects.append((x - r - 0.6, y - r - 0.6, x + r + 0.6, y + r + 0.6))
    for fp in board.GetFootprints():                    # the router reads neither the edge nor an NPTH as an edge
        for p in fp.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                b = p.GetBoundingBox()
                d = p.GetDrillSize()
                # a slot (an encoder's tab) is held to the edge rule by KiCad; a small round peg only to the hole rule
                m = 0.55 if (d.x != d.y or TOMM(max(d.x, d.y)) > 1.5) else 0.25
                rects.append((TOMM(b.GetLeft()) - m, TOMM(b.GetTop()) - m, TOMM(b.GetRight()) + m, TOMM(b.GetBottom()) + m))
    ls = pcbnew.LSET()
    for li in (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu)[:board.GetCopperLayerCount()]:
        ls.AddLayer(li)
    for (x0, y0, x1, y1, layers) in cfg.get("route_keepouts", []):   # a board's own: no track nor via on its layers
        z = pcbnew.ZONE(board)
        z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
        z.SetDoNotAllowZoneFills(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        lk = pcbnew.LSET()
        for li in layers:
            lk.AddLayer(li)
        z.SetLayerSet(lk)
        o = z.Outline(); o.NewOutline()
        for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            o.Append(MM(x), MM(y))
        board.Add(z); band.append(z)
    for poly, layers in cfg.get("route_keepout_polys", []):   # a board's own, by outline (a track's shape)
        z = pcbnew.ZONE(board)
        z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
        z.SetDoNotAllowZoneFills(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        lk = pcbnew.LSET()
        for li in layers:
            lk.AddLayer(li)
        z.SetLayerSet(lk)
        z.Outline().RemoveAllContours()
        z.Outline().Append(poly)
        board.Add(z); band.append(z)
    for (x0, y0, x1, y1) in rects:
        z = pcbnew.ZONE(board)
        z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
        z.SetDoNotAllowZoneFills(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        z.SetLayerSet(ls)
        o = z.Outline(); o.NewOutline()
        for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            o.Append(MM(x), MM(y))
        board.Add(z); band.append(z)
    dsn = os.path.join(cfg["work"], cfg["name"] + ".dsn")
    ses = os.path.join(cfg["work"], cfg["name"] + ".ses")
    tidy_tracks(board)
    pcbnew.ExportSpecctraDSN(board, dsn)
    if cfg.get("dsn_margin") or cfg.get("dsn_edit"):
        import re
        t = open(dsn, encoding="utf-8").read()
        if cfg.get("dsn_margin"):                       # the router's polygons cut a round pad's clearance by a hair:
            t = re.sub(r"\(clearance (\d+)\)",           # it is asked for a little more than the DRC holds
                       lambda m: "(clearance %d)" % (int(m.group(1)) + cfg["dsn_margin"]), t)
        if cfg.get("dsn_edit"):                         # a board's own say over the router (its classes' layers)
            t = cfg["dsn_edit"](t)
        open(dsn, "w", encoding="utf-8").write(t)
    try:
        subprocess.call(["java", "-jar", FREEROUTING, "-de", dsn, "-do", ses, "-mp", passes],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=timeout)
    except subprocess.TimeoutExpired:
        subprocess.call(["pkill", "-f", "freerouting.jar"])
    ok = os.path.exists(ses) and pcbnew.ImportSpecctraSES(board, ses)
    for z in band:
        board.RemoveNative(z)
    if not ok:
        return None
    tol = MM(0.01)
    tracks = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]
    anchors = [(p.GetPosition(), p.GetNetCode()) for fp in board.GetFootprints() for p in fp.Pads()]
    anchors += [(t.GetPosition(), t.GetNetCode()) for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
    for t in tracks:
        for get, put in ((t.GetStart, t.SetStart), (t.GetEnd, t.SetEnd)):
            q = get()
            for a, net in anchors:
                if net == t.GetNetCode() and a != q and abs(a.x - q.x) <= tol and abs(a.y - q.y) <= tol:
                    put(pcbnew.VECTOR2I(a.x, a.y))
                    break
    for t in [t for t in tracks if t.GetStart() == t.GetEnd()]:
        board.RemoveNative(t)
    board.BuildConnectivity()
    return board.GetConnectivity().GetUnconnectedCount(False)


def obstacles(board, cfg, net, pads_too=True):
    """Every piece of copper not on `net` (its vias all), as circles, segments and pad boxes in mm."""
    obst = []
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition(); obst.append(("c", TOMM(p.x), TOMM(p.y), TOMM(t.GetWidth(pcbnew.F_Cu)) / 2))
        elif t.GetNetCode() != net.GetNetCode():
            a, b = t.GetStart(), t.GetEnd(); obst.append(("s", TOMM(a.x), TOMM(a.y), TOMM(b.x), TOMM(b.y), TOMM(t.GetWidth()) / 2))
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pads_too or pad.GetNetCode() != net.GetNetCode():
                bb = pad.GetBoundingBox()
                obst.append(("r", TOMM(bb.GetLeft()), TOMM(bb.GetTop()), TOMM(bb.GetRight()), TOMM(bb.GetBottom())))
    for (x, y, d) in cfg.get("holes", []):
        obst.append(("c", x, y, d / 2 + 0.3))
    return obst


def dist(o, x, y):
    if o[0] == "c":
        return math.hypot(x - o[1], y - o[2]) - o[3]
    if o[0] == "r":
        dx = max(o[1] - x, 0, x - o[3]); dy = max(o[2] - y, 0, y - o[4]); return math.hypot(dx, dy)
    _, x1, y1, x2, y2, r = o
    vx, vy = x2 - x1, y2 - y1; L = vx * vx + vy * vy
    t = 0 if L == 0 else max(0, min(1, ((x - x1) * vx + (y - y1) * vy) / L))
    return math.hypot(x - (x1 + t * vx), y - (y1 + t * vy)) - r


def necks(board, width=0.25, reach=1.4):
    """Before routing: a fine-pitch part's neighbouring pads on one net (a PROFET's three OUT pins, a bridge's two
    supply pins) joined pad centre to pad centre by a narrow track, so the router's wide track may land on any one of
    them - freerouting never necks a track down to a pad narrower than its class. Only pads in one row, only when no
    pad of another net lies between."""
    n = 0
    for fp in board.GetFootprints():
        pads = [p for p in fp.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and p.GetNetCode() > 0]
        for i, a in enumerate(pads):
            for b in pads[i + 1:]:
                if a.GetNetCode() != b.GetNetCode() or a.GetLayer() != b.GetLayer():
                    continue
                pa, pb = a.GetPosition(), b.GetPosition()
                d = TOMM(math.hypot(pa.x - pb.x, pa.y - pb.y))
                if d > reach or (abs(pa.x - pb.x) > MM(0.01) and abs(pa.y - pb.y) > MM(0.01)):
                    continue
                seg = ("s", TOMM(pa.x), TOMM(pa.y), TOMM(pb.x), TOMM(pb.y), width / 2 + 0.1)
                if any(p.GetNetCode() != a.GetNetCode() and dist(seg, TOMM(p.GetPosition().x), TOMM(p.GetPosition().y)) <= 0
                       for p in fp.Pads()):
                    continue
                w = min(width, 0.8 * min(TOMM(a.GetSize(pcbnew.F_Cu).x), TOMM(a.GetSize(pcbnew.F_Cu).y)))
                t = pcbnew.PCB_TRACK(board); t.SetStart(pa); t.SetEnd(pb); t.SetWidth(MM(w))
                t.SetLayer(a.GetLayer()); t.SetNet(a.GetNet()); board.Add(t); n += 1
    return n


cfg_clear = {}
STUBS = []                  # the fan-out stubs' tips, to take up the ones the router left unused


def prune_stubs(board):
    """A fan-out stub the router never reached is a dangling track: take it up."""
    tips = set(STUBS)
    ends = {}
    for t in board.GetTracks():
        for q in ((t.GetStart(), t.GetEnd()) if t.GetClass() == "PCB_TRACK" else (t.GetPosition(),)):
            k = (round(TOMM(q.x), 3), round(TOMM(q.y), 3))
            ends[k] = ends.get(k, 0) + 1
    gone = 0
    for t in [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]:
        e = (round(TOMM(t.GetEnd().x), 3), round(TOMM(t.GetEnd().y), 3))
        if e in tips and ends.get(e, 0) == 1:
            board.RemoveNative(t); gone += 1
    return gone


def prune_dangling(board, drc_json, types=("track_dangling", "via_dangling", "clearance")):
    """Take up what the last DRC flagged so a resumed router can route it again: a dangling track (net and length
    match, an end or its middle at the place reported), and in a clearance fault the via, or else the track, of the
    pair (never a pad or a pour)."""
    import re
    rep = json.load(open(drc_json, encoding="utf-8"))
    gone = 0
    for v in rep.get("violations", []):
        if v.get("type") not in types:
            continue
        items = v["items"] if v["type"] == "track_dangling" else \
            ([i for i in v["items"] if i["description"].startswith("Via")] or
             [i for i in v["items"] if i["description"].startswith("Track")])[:1]
        for it in items:
            px, py = it["pos"]["x"], it["pos"]["y"]
            m = re.match(r"(Track|Via) \[(.+?)\]", it["description"])
            if not m:
                continue
            L = re.search(r"length ([0-9.]+) mm", it["description"])
            for t in board.GetTracks():
                if t.GetNetname() != m.group(2):
                    continue
                if m.group(1) == "Via":
                    if t.GetClass() == "PCB_VIA" and math.hypot(TOMM(t.GetPosition().x) - px, TOMM(t.GetPosition().y) - py) < 0.05:
                        board.RemoveNative(t); gone += 1
                        break
                    continue
                if t.GetClass() != "PCB_TRACK":
                    continue
                a, b = t.GetStart(), t.GetEnd()
                same = not L or abs(TOMM(t.GetLength()) - float(L.group(1))) <= 0.01
                if not same:                            # the length DRC gave picks the track: another of the net may
                    continue                            # end at the same place (a pad's own joint) and carry a link
                pts = [(TOMM(a.x), TOMM(a.y)), (TOMM(b.x), TOMM(b.y)), (TOMM(a.x + b.x) / 2, TOMM(a.y + b.y) / 2)]
                if any(math.hypot(x - px, y - py) < 0.05 for x, y in pts):
                    board.RemoveNative(t); gone += 1
                    break
    return gone


def resume(cfg, passes="20"):
    """Route on from the last run's board (cfg['work']): its pours and loose stitching taken up, freerouting run over
    the wiring already there, then stitched and poured as build() does. Nothing new is added before the router."""
    out = os.path.join(cfg["work"], cfg["name"] + ".kicad_pcb")
    board = pcbnew.LoadBoard(out)
    for z in list(board.Zones()):
        if not z.GetIsRuleArea():
            board.RemoveNative(z)
    ends = set()
    for t in board.GetTracks():
        if t.GetClass() == "PCB_TRACK":
            ends.add((t.GetStart().x, t.GetStart().y)); ends.add((t.GetEnd().x, t.GetEnd().y))
    gnd = board.FindNet("GND")
    for v in [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]:
        if v.GetNetCode() == gnd.GetNetCode() and (v.GetPosition().x, v.GetPosition().y) not in ends:
            board.RemoveNative(v)
    left = freeroute(board, cfg, passes, cfg.get("timeout", 1500))
    stitch(board, cfg, gnd)
    layers = [pcbnew.F_Cu, pcbnew.B_Cu] + ([pcbnew.In1_Cu, pcbnew.In2_Cu] if cfg.get("layers", 4) == 4 and not cfg.get("planes") else [])
    for layer in layers:
        zone(board, gnd, layer, cfg["w"], cfg["h"], solid=True, notch=cfg.get("notch", 0.0), at=cfg.get("notch_at", "br"))
    pcbnew.SaveBoard(out, board)
    return out, left


def fanout(board, wide, extra=1.0):
    """Before (or between) routing passes: a pad narrower than its net's track (a 0.5 mm-pitch connector's ground, a
    driver's supply pin) gets a stub as wide as the pad, straight out from its part's centre to `extra` past the pad's
    end, so the router's wide track can land on the stub's tip clear of the neighbouring pads. `wide` is {net name:
    track width}. Returns how many stubs were added."""
    n = 0
    for fp in board.GetFootprints():
        c = fp.GetPosition()
        for pad in fp.Pads():
            w = wide.get(pad.GetNetname())
            if w is None or pad.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
                continue
            sz = pad.GetSize(pcbnew.F_Cu)
            bb = pad.GetBoundingBox()
            pw, ph = TOMM(bb.GetWidth()), TOMM(bb.GetHeight())
            short = min(pw, ph)
            if short >= w:
                continue
            q = pad.GetPosition()
            if pw < ph:                                   # the pad's long side upright: out along y
                d = (0, 1 if q.y > c.y else -1); half = ph / 2
            else:
                d = (1 if q.x > c.x else -1, 0); half = pw / 2
            sw = max(0.15, min(short, 0.3))
            x0, y0 = TOMM(q.x), TOMM(q.y)
            # clear of every other net's copper by the clearance, and its tip by the wide track's half and the
            # clearance; a longer stub where a short one's tip is crowded
            obst = [o for o in obstacles(board, cfg_clear, pad.GetNet(), pads_too=False)]
            for L in (half + extra, half + 2 * extra, half + 3 * extra):
                x1, y1 = x0 + d[0] * L, y0 + d[1] * L
                steps = max(2, int(L / 0.1))
                if not (any(dist(o, x0 + (x1 - x0) * k / steps, y0 + (y1 - y0) * k / steps) < sw / 2 + 0.2
                            for k in range(1, steps + 1) for o in obst) or any(dist(o, x1, y1) < w / 2 + 0.2 for o in obst)):
                    break
            else:
                continue
            t = pcbnew.PCB_TRACK(board); t.SetStart(q); t.SetEnd(V(x1, y1))
            t.SetWidth(MM(sw)); t.SetLayer(pad.GetLayer()); t.SetNet(pad.GetNet())
            board.Add(t); n += 1
            STUBS.append((round(x1, 3), round(y1, 3)))
    return n


def rescue(cfg, out, rep, via_d=0.45, drill=0.25, clr=0.2, tw=0.2):
    """After the pours: a ground pad the pour could not reach (a fine-pitch connector's, a pad boxed in by tracks)
    gets its own via a short track away, down to the ground pours under it. Returns how many were added."""
    want = set()
    for u in rep.get("unconnected_items", []):
        for it in u.get("items", []):
            dsc = it.get("description", "")
            if dsc.startswith("Pad ") and "GND]" in dsc:
                want.add((dsc.split(" of ")[1].split(" ")[0], dsc.split(" ")[1]))
    if not want:
        return 0
    b = pcbnew.LoadBoard(out)
    n = 0
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            if (fp.GetReference(), pad.GetNumber()) not in want:
                continue
            net = pad.GetNet()
            obst = obstacles(b, cfg, net, pads_too=False)
            q = pad.GetPosition(); x0, y0 = TOMM(q.x), TOMM(q.y)
            done = False
            for r in (0.9, 1.2, 1.5, 1.9, 2.4, 3.0):
                for k in range(24):
                    a = 2 * math.pi * k / 24
                    x, y = x0 + r * math.cos(a), y0 + r * math.sin(a)
                    if min(x, y, cfg["w"] - x, cfg["h"] - y) < 1.0:
                        continue
                    if any(dist(o, x, y) < via_d / 2 + clr for o in obst):
                        continue
                    steps = max(2, int(r / 0.1))
                    if any(dist(o, x0 + (x - x0) * s / steps, y0 + (y - y0) * s / steps) < tw / 2 + clr
                           for s in range(steps + 1) for o in obst):
                        continue
                    v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetDrill(MM(drill)); v.SetWidth(MM(via_d))
                    v.SetNet(net); b.Add(v)
                    t = pcbnew.PCB_TRACK(b); t.SetStart(q); t.SetEnd(V(x, y)); t.SetWidth(MM(tw))
                    t.SetLayer(pad.GetLayer() if pad.GetAttribute() == pcbnew.PAD_ATTRIB_SMD else pcbnew.F_Cu)
                    t.SetNet(net); b.Add(t)
                    n += 1; done = True
                    break
                if done:
                    break
    pcbnew.SaveBoard(out, b)
    return n


def stitch(board, cfg, gnd, pitch=4.0, via_d=0.6, drill=0.3, clr=0.4):
    w, h = cfg["w"], cfg["h"]
    obst = obstacles(board, cfg, gnd)
    need = via_d / 2 + clr
    n = 0
    y = pitch / 2
    while y < h - 1.0:
        x = pitch / 2
        while x < w - 1.0:
            if min(x, y, w - x, h - y) >= 1.0 and not in_notch(cfg, x, y, 1.0) and all(dist(o, x, y) > need for o in obst):
                v = pcbnew.PCB_VIA(board); v.SetPosition(V(x, y)); v.SetDrill(MM(drill)); v.SetWidth(MM(via_d))
                v.SetNet(gnd); board.Add(v); obst.append(("c", x, y, via_d / 2)); n += 1
            x += pitch
        y += pitch
    return n


# ------------------------------------------------------------------ the whole board
def build(cfg):
    cad = cfg["cad"]
    name = cfg["name"]
    work = cfg["work"]                                  # a scratch copy of the WHOLE project folder (memory)
    if os.path.isdir(work):
        shutil.rmtree(work)
    shutil.copytree(cad, work)
    netf = os.path.join(work, name + ".net")
    subprocess.check_call([KICAD_CLI, "sch", "export", "netlist", "--format", "kicadsexpr", "-o", netf,
                           os.path.join(work, name + ".kicad_sch")], stdout=subprocess.DEVNULL)
    comps, nets = read_netlist(netf)
    os.remove(netf)
    out = os.path.join(work, name + ".kicad_pcb")
    board = pcbnew.NewBoard(out)
    board.SetCopperLayerCount(cfg.get("layers", 4))
    for layer in cfg.get("planes", {}).values():
        board.SetLayerType(LAYER_OF[layer], pcbnew.LT_POWER)
    tb = board.GetTitleBlock()
    tb.SetTitle(cfg["title"]); tb.SetRevision(cfg["rev"]); tb.SetDate(cfg["date"]); tb.SetCompany("RX-7 FB electrical build")
    for i, c in enumerate(cfg.get("comments", [])):
        tb.SetComment(i, c)
    netobj = {}
    for nm in nets:
        n = pcbnew.NETINFO_ITEM(board, nm); board.Add(n); netobj[nm] = n
    pin_net = {}
    for nm, nodes in nets.items():
        for ref, pin in nodes:
            pin_net[(ref, pin)] = nm
    fixed = {f[0]: f[1:] for f in cfg["fixed"]}
    fps = {}
    for ref, c in sorted(comps.items()):
        lib, fpname = c["footprint"].split(":", 1)
        fp = pcbnew.FootprintLoad(lib_path(work, lib), fpname)
        if fp is None:
            raise SystemExit("no footprint %s for %s" % (c["footprint"], ref))
        fp.SetFPIDAsString(c["footprint"]); fp.SetReference(ref); fp.SetValue(c["value"])
        fp.SetPath(pcbnew.KIID_PATH("/" + c["tstamp"]))
        for m in fp.Models():                               # a model this machine lacks -> the drawn one (DRAWN)
            m.m_Filename = DRAWN.get(m.m_Filename, m.m_Filename)
        for f in fp.GetFields():
            if f.GetName() == "Datasheet":
                f.SetText(c["datasheet"])
            elif f.GetName() == "Description":
                f.SetText(c["description"])
        for fname, ftext in c["fields"].items():          # the sheet's own fields (Note), for parity
            if fname in ("Footprint", "Datasheet", "Description") or fname in [f.GetName() for f in fp.GetFields()]:
                continue
            f = pcbnew.PCB_FIELD(fp, fp.GetNextFieldOrdinal(), fname)
            f.SetText(ftext); f.SetVisible(False); f.SetLayer(pcbnew.F_Fab)
            fp.Add(f)
        if cfg.get("strip_silk", False):                    # outlines on Fab only: packed parts' silk lands on copper
            for item in fp.GraphicalItems():               # moved, not removed (memory: Remove frees the item)
                if item.GetLayer() == pcbnew.F_SilkS:
                    item.SetLayer(pcbnew.F_Fab)
                elif item.GetLayer() == pcbnew.B_SilkS:
                    item.SetLayer(pcbnew.B_Fab)
        if c["dnp"]:
            fp.SetDNP(True)
        board.Add(fp)
        for pad in fp.Pads():
            n = pin_net.get((ref, pad.GetNumber()))
            if n:
                pad.SetNet(netobj[n])
        fps[ref] = fp
    placed, todo = [], []
    for ref, fp in fps.items():
        if ref in fixed:
            x, y, rot, side = fixed[ref]
            fp.SetPosition(V(x, y)); fp.SetOrientationDegrees(rot)
            if side == "B":
                fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
            placed.append(fp)
        else:
            todo.append(fp)
    net_pads = {}
    for fp in placed:
        for p in fp.Pads():
            n = pin_net.get((fp.GetReference(), p.GetNumber()))
            if n:
                q = p.GetPosition(); net_pads.setdefault(n, []).append(((TOMM(q.x), TOMM(q.y)), fp.GetReference()))
    failed_place = auto_place(board, cfg, placed, todo, pin_net, net_pads)
    for fp in fps.values():
        fp.Reference().SetLayer(pcbnew.B_Fab if fp.IsFlipped() else pcbnew.F_Fab)
    for (x, y, d) in cfg.get("holes", []):
        fp = pcbnew.FootprintLoad(KICAD_FPS + "MountingHole.pretty", "MountingHole_%.1fmm" % d if d != 3.2 else "MountingHole_3.2mm_M3")
        fp.SetReference("H%d" % (len([1 for f in board.GetFootprints() if f.GetReference().startswith("H")]) + 1))
        fp.SetBoardOnly(True); board.Add(fp); fp.SetPosition(V(x, y))
        fp.Reference().SetLayer(pcbnew.F_Fab)             # a hole's name on the silk would sit on the board's edge
    outline(board, cfg["w"], cfg["h"], cfg.get("corner", 1.0), cfg.get("notch", 0.0), cfg.get("notch_at", "br"))
    for (x, y, r) in cfg.get("cutouts", []):            # round cut-outs through the board (the FRB's DP-DIAG body)
        c = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_CIRCLE)
        c.SetCenter(V(x, y)); c.SetEnd(V(x + r, y)); c.SetLayer(pcbnew.Edge_Cuts); c.SetWidth(MM(0.1))
        board.Add(c)
    for (t, x, y, side, size) in cfg.get("texts", []):
        text(board, t, x, y, side, size)
    if failed_place:
        return out, None, {"unplaced": failed_place}, board
    if cfg.get("place_only"):
        pcbnew.SaveBoard(out, board)
        return out, None, {}, board
    for (x, y, d, drill, nm) in cfg.get("vias", []):       # the caller's own vias (a QFN's or a TQFP's thermal pad)
        v = pcbnew.PCB_VIA(board); v.SetPosition(V(x, y)); v.SetWidth(MM(d)); v.SetDrill(MM(drill))
        v.SetNet(netobj[nm]); board.Add(v)
    for nm, layer in cfg.get("planes", {}).items():
        zone(board, netobj[nm], LAYER_OF[layer], cfg["w"], cfg["h"], notch=cfg.get("notch", 0.0), at=cfg.get("notch_at", "br"))
    if cfg.get("necks"):
        necks(board)
    if cfg.get("fanout"):
        cfg["fanned"] = fanout(board, cfg["fanout"])
    left = freeroute(board, cfg, cfg.get("passes", "10"), cfg.get("timeout", 1500))
    if STUBS:
        cfg["pruned"] = prune_stubs(board)
    gnd = netobj.get("GND") or netobj.get("/GND")
    if gnd is not None:
        stitch(board, cfg, gnd)
        layers = [pcbnew.F_Cu, pcbnew.B_Cu]
        if cfg.get("layers", 4) == 4 and not cfg.get("planes"):
            layers += [pcbnew.In1_Cu, pcbnew.In2_Cu]       # every layer's free copper a ground
        for layer in layers:
            zone(board, gnd, layer, cfg["w"], cfg["h"], solid=True, notch=cfg.get("notch", 0.0), at=cfg.get("notch_at", "br"))
    pcbnew.SaveBoard(out, board)
    return out, left, {}, board


def drc(cfg, out):
    """kicad-cli DRC with refilled zones until no GND stitching via dangles; returns the report."""
    rpt = os.path.join(cfg["work"], cfg["name"] + "-drc.json")
    rep = {}
    for _ in range(4):
        subprocess.call([KICAD_CLI, "pcb", "drc", "--refill-zones", "--save-board", "--schematic-parity", "--format", "json",
                         "--severity-all", "-o", rpt, out], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        rep = json.load(open(rpt, encoding="utf-8"))
        dead = set()
        for v in rep.get("violations", []) + rep.get("unconnected_items", []):
            if v.get("type") in ("via_dangling", "isolated_copper", "unconnected_items"):
                for it in v.get("items", []):
                    if it.get("description", "").startswith("Via") and "GND" in it.get("description", ""):
                        p = it["pos"]; dead.add((round(p["x"], 3), round(p["y"], 3)))
        if not dead:
            if cfg.get("rescue") and rescue(cfg, out, rep):
                continue
            break
        b2 = pcbnew.LoadBoard(out)
        for t in list(b2.GetTracks()):
            if t.GetClass() == "PCB_VIA":
                q = t.GetPosition()
                if (round(TOMM(q.x), 3), round(TOMM(q.y), 3)) in dead:
                    b2.RemoveNative(t)       # not Remove(): a via freed through Python leaves later boards bare
        pcbnew.SaveBoard(out, b2)
    return rep


def summary(rep):
    kinds = {}
    for v in rep.get("violations", []):
        kinds[v.get("type")] = kinds.get(v.get("type"), 0) + 1
    return {"violations": sum(kinds.values()), "by_type": kinds,
            "unconnected": len(rep.get("unconnected_items", [])), "parity": len(rep.get("schematic_parity", []))}


# ------------------------------------------------------------------ the last few connections
GRID_LAST = {}             # the last grid_route's grid, for a look when one fails


def grid_route(board, cfg, net, a, b, width, clr=0.2, via_d=0.5, via_drill=0.25, pitch=0.1, margin=8.0, clear=None):
    """A* on a `pitch` grid over every copper layer, from a = (x, y, [layers]) to b = (x, y, [layers]) for `net`:
    every other net's copper (tracks on their layer, pads on theirs, vias and holes on all) kept `clr` plus the
    track's half off, the edge 0.5 off; a via where every layer is clear for it. Returns the tracks and vias added
    (as a count), or 0 when no way exists. For the few connections freerouting leaves (cu_carrier_pcb.py --finish)."""
    import heapq
    layers = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu][:board.GetCopperLayerCount()]
    if board.GetCopperLayerCount() == 2:
        layers = [pcbnew.F_Cu, pcbnew.B_Cu]
    x0 = max(0.0, min(a[0], b[0]) - margin); x1 = min(cfg["w"], max(a[0], b[0]) + margin)
    y0 = max(0.0, min(a[1], b[1]) - margin); y1 = min(cfg["h"], max(a[1], b[1]) + margin)
    nx, ny = int((x1 - x0) / pitch) + 1, int((y1 - y0) / pitch) + 1
    L = len(layers)
    blocked = [bytearray(nx * ny) for _ in layers]
    viablk = bytearray(nx * ny)
    tr = width / 2 + clr
    vr = via_d / 2 + clr

    def mark(li, kind, geo, pad_r, via_r):
        # geo in mm; pad_r = a track's keep-off, via_r a via's (the wider); li None = every layer
        reach = max(pad_r, via_r)
        if kind == "s":
            ax, ay, bx, by, r = geo
            gx0, gx1 = min(ax, bx) - r - reach, max(ax, bx) + r + reach
            gy0, gy1 = min(ay, by) - r - reach, max(ay, by) + r + reach
        elif kind == "c":
            cx, cy, r = geo
            gx0, gx1, gy0, gy1 = cx - r - reach, cx + r + reach, cy - r - reach, cy + r + reach
        else:
            rx0, ry0, rx1, ry1 = geo
            gx0, gx1, gy0, gy1 = rx0 - reach, rx1 + reach, ry0 - reach, ry1 + reach
        i0, i1 = max(0, int((gx0 - x0) / pitch)), min(nx - 1, int((gx1 - x0) / pitch) + 1)
        j0, j1 = max(0, int((gy0 - y0) / pitch)), min(ny - 1, int((gy1 - y0) / pitch) + 1)
        if i0 > i1 or j0 > j1:
            return
        for j in range(j0, j1 + 1):
            y = y0 + j * pitch
            for i in range(i0, i1 + 1):
                x = x0 + i * pitch
                if kind == "s":
                    d = dist(("s",) + geo, x, y)
                elif kind == "c":
                    d = math.hypot(x - geo[0], y - geo[1]) - geo[2]
                else:
                    dx = max(geo[0] - x, 0, x - geo[2]); dy = max(geo[1] - y, 0, y - geo[3]); d = math.hypot(dx, dy)
                if d < pad_r:
                    k = j * nx + i
                    if li is None:
                        for bl in blocked:
                            bl[k] = 1
                    elif li >= 0:
                        blocked[li][k] = 1
                    if d < via_r:
                        viablk[k] = 1
                elif d < via_r:
                    viablk[j * nx + i] = 1
    code = net.GetNetCode()
    clear = clear or {}

    def keep(other):                                   # the wider of the two classes' clearances, as KiCad holds it
        c = max(clr, clear.get(other, cfg.get("default_clearance", 0.15)) + 0.01)
        return width / 2 + c, via_d / 2 + c
    for t in board.GetTracks():
        if t.GetNetCode() == code:
            if t.GetClass() == "PCB_VIA":                 # its own net's vias: only the hole-to-hole rule
                p = t.GetPosition()
                mark(-1, "c", (TOMM(p.x), TOMM(p.y), TOMM(t.GetDrillValue()) / 2), 0.0, via_drill / 2 + 0.27)
            continue
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            mark(None, "c", (TOMM(p.x), TOMM(p.y), TOMM(t.GetWidth(pcbnew.F_Cu)) / 2), *keep(t.GetNetname()))
        else:
            s_, e_ = t.GetStart(), t.GetEnd()
            li = layers.index(t.GetLayer()) if t.GetLayer() in layers else -1
            mark(li, "s", (TOMM(s_.x), TOMM(s_.y), TOMM(e_.x), TOMM(e_.y), TOMM(t.GetWidth()) / 2), *keep(t.GetNetname()))
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetCode() == code and p.GetNetCode() != 0:
                continue
            bb = p.GetBoundingBox()
            g = (TOMM(bb.GetLeft()), TOMM(bb.GetTop()), TOMM(bb.GetRight()), TOMM(bb.GetBottom()))
            if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
                mark(None, "r", g, *keep(p.GetNetname()))
            else:
                for li, lay in enumerate(layers):
                    if p.IsOnLayer(lay):
                        mark(li, "r", g, *keep(p.GetNetname()))
    for (hx, hy, hd) in cfg.get("holes", []):
        mark(None, "c", (hx, hy, hd / 2 + 0.3), tr, vr)
    edge = 0.5 + width / 2
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + i * pitch, y0 + j * pitch
            if min(x, y, cfg["w"] - x, cfg["h"] - y) < edge or in_notch(cfg, x, y, edge):
                for bl in blocked:
                    bl[j * nx + i] = 1
                viablk[j * nx + i] = 1

    GRID_LAST.update(blocked=blocked, viablk=viablk, nx=nx, ny=ny, x0=x0, y0=y0, pitch=pitch)

    def cell(x, y):
        return min(nx - 1, max(0, int(round((x - x0) / pitch)))), min(ny - 1, max(0, int(round((y - y0) / pitch))))
    sa, sb = cell(a[0], a[1]), cell(b[0], b[1])
    la = [layers.index(l) for l in a[2] if l in layers]
    lb = {layers.index(l) for l in b[2] if l in layers}
    # an end may sit in a neighbour's keep-off (a fine-pitch pin): free only the cells on its own copper - inside
    # its pad (a[3], the pad's box less the track's half) or on the end point itself
    for end_, (ci, cj), ls in ((a, sa, la), (b, sb, list(lb))):
        box_ = end_[3] if len(end_) > 3 and end_[3] else (end_[0], end_[1], end_[0], end_[1])
        bx0, by0, bx1, by1 = box_[0] + width / 2, box_[1] + width / 2, box_[2] - width / 2, box_[3] - width / 2
        if bx0 > bx1:
            bx0 = bx1 = (box_[0] + box_[2]) / 2
        if by0 > by1:
            by0 = by1 = (box_[1] + box_[3]) / 2
        for j in range(max(0, int((by0 - y0) / pitch) - 1), min(ny, int((by1 - y0) / pitch) + 2)):
            for i in range(max(0, int((bx0 - x0) / pitch) - 1), min(nx, int((bx1 - x0) / pitch) + 2)):
                x, y = x0 + i * pitch, y0 + j * pitch
                if (bx0 - 0.5 * pitch <= x <= bx1 + 0.5 * pitch and by0 - 0.5 * pitch <= y <= by1 + 0.5 * pitch) or (i, j) == (ci, cj):
                    for li in ls:
                        blocked[li][j * nx + i] = 0
    moves = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
             (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
    via_cost = 15.0
    start = [(sa[0], sa[1], li) for li in la]
    openq, came, g = [], {}, {}
    for s_ in start:
        g[s_] = 0.0
        heapq.heappush(openq, (math.hypot(sa[0] - sb[0], sa[1] - sb[1]), s_))
    goal = None
    seen = set()
    while openq:
        _, cur = heapq.heappop(openq)
        if cur in seen:
            continue
        seen.add(cur)
        i, j, li = cur
        if (i, j) == sb and li in lb:
            goal = cur
            break
        for di, dj, c in moves:
            ni, nj = i + di, j + dj
            if not (0 <= ni < nx and 0 <= nj < ny) or blocked[li][nj * nx + ni]:
                continue
            nxt = (ni, nj, li)
            ng = g[cur] + c + (0.3 if li != 0 else 0.0)
            if ng < g.get(nxt, 1e18):
                g[nxt] = ng; came[nxt] = cur
                heapq.heappush(openq, (ng + math.hypot(ni - sb[0], nj - sb[1]), nxt))
        if not viablk[j * nx + i]:
            for lj in range(L):
                if lj != li and not blocked[lj][j * nx + i]:
                    nxt = (i, j, lj)
                    ng = g[cur] + via_cost
                    if ng < g.get(nxt, 1e18):
                        g[nxt] = ng; came[nxt] = cur
                        heapq.heappush(openq, (ng + math.hypot(i - sb[0], j - sb[1]), nxt))
    if goal is None:
        return 0
    path = [goal]
    while path[-1] in came:
        path.append(came[path[-1]])
    path.reverse()
    # straight runs to tracks, layer changes to vias; the ends pulled to the exact points
    pts = [(x0 + i * pitch, y0 + j * pitch, li) for (i, j, li) in path]
    pts[0] = (a[0], a[1], pts[0][2]); pts[-1] = (b[0], b[1], pts[-1][2])
    n = 0
    k = 0
    while k < len(pts) - 1:
        if pts[k + 1][2] != pts[k][2]:
            v = pcbnew.PCB_VIA(board); v.SetPosition(V(pts[k][0], pts[k][1])); v.SetDrill(MM(via_drill))
            v.SetWidth(MM(via_d)); v.SetNet(net); board.Add(v); n += 1
            k += 1
            continue
        m = k + 1
        dx, dy = pts[m][0] - pts[k][0], pts[m][1] - pts[k][1]
        while m + 1 < len(pts) and pts[m + 1][2] == pts[k][2] and \
                abs((pts[m + 1][0] - pts[m][0]) - dx) < 1e-6 and abs((pts[m + 1][1] - pts[m][1]) - dy) < 1e-6:
            m += 1
        t = pcbnew.PCB_TRACK(board); t.SetStart(V(pts[k][0], pts[k][1])); t.SetEnd(V(pts[m][0], pts[m][1]))
        t.SetWidth(MM(width)); t.SetLayer(layers[pts[k][2]]); t.SetNet(net); board.Add(t); n += 1
        k = m
    return n


def finish(cfg, out, rep, wide, clear=None):
    """Each connection the DRC still calls unconnected (and that is not a pour's), routed by grid_route at its net's
    width - or narrower, to land on the narrowest pad at either end. Returns (routed, failed names)."""
    import re
    board = pcbnew.LoadBoard(out)
    prune_dangling(board, os.path.join(cfg["work"], cfg["name"] + "-drc.json"))
    allcu = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]

    def end(it, other):
        d = it["description"]
        m = re.match(r"(?:PTH |SMD )?[Pp]ad (\S+) \[(.+?)\] of (\S+)", d)
        if m:
            fp = board.FindFootprintByReference(m.group(3))
            for p in fp.Pads():
                if p.GetNumber() == m.group(1):
                    q = p.GetPosition()
                    bb = p.GetBoundingBox()
                    smd = p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD
                    return (TOMM(q.x), TOMM(q.y), [p.GetLayer()] if smd else allcu,
                            (TOMM(bb.GetLeft()), TOMM(bb.GetTop()), TOMM(bb.GetRight()), TOMM(bb.GetBottom()))), \
                        (min(TOMM(bb.GetWidth()), TOMM(bb.GetHeight())) if smd else None), p.GetNet()
        m = re.match(r"Track \[(.+?)\] on .*, length ([0-9.]+) mm", d)
        if m:
            px, py = it["pos"]["x"], it["pos"]["y"]
            best = None
            for t in board.GetTracks():
                if t.GetClass() != "PCB_TRACK" or t.GetNetname() != m.group(1):
                    continue
                a, b = t.GetStart(), t.GetEnd()
                same = abs(TOMM(t.GetLength()) - float(m.group(2))) <= 0.01
                pts = [(TOMM(a.x), TOMM(a.y)), (TOMM(b.x), TOMM(b.y))] + ([(TOMM(a.x + b.x) / 2, TOMM(a.y + b.y) / 2)] if same else [])
                if any(math.hypot(x - px, y - py) < 0.05 for x, y in pts):
                    q = min(pts[:2], key=lambda e: math.hypot(e[0] - other[0], e[1] - other[1]))
                    best = ((q[0], q[1], [t.GetLayer()]), TOMM(t.GetWidth()), t.GetNet())
                    break
            return best or (None, None, None)
        m = re.match(r"Via \[(.+?)\]", d)
        if m:
            for t in board.GetTracks():
                if t.GetClass() == "PCB_VIA" and t.GetNetname() == m.group(1) and \
                        math.hypot(TOMM(t.GetPosition().x) - it["pos"]["x"], TOMM(t.GetPosition().y) - it["pos"]["y"]) < 0.05:
                    return (it["pos"]["x"], it["pos"]["y"], allcu), None, t.GetNet()
        return None, None, None

    done, failed = 0, []
    for u in rep.get("unconnected_items", []):
        its = u.get("items", [])
        if len(its) != 2 or any(i["description"].startswith("Zone") for i in its):
            continue
        pa, pb = (its[0]["pos"]["x"], its[0]["pos"]["y"]), (its[1]["pos"]["x"], its[1]["pos"]["y"])
        a, wa, net = end(its[0], pb)
        b, wb, _ = end(its[1], pa)
        if a is None or b is None:
            failed.append(its[0]["description"][:50]); continue
        w = wide.get(net.GetNetname(), 0.2)
        for lim in (wa, wb):
            if lim:
                w = min(w, max(0.15, lim))
        c = (clear or {}).get(net.GetNetname(), cfg.get("default_clearance", 0.15)) + 0.01
        ok = any(grid_route(board, cfg, net, a, b, w, clr=c, via_d=0.45, pitch=pt, clear=clear) for pt in (0.1, 0.05))
        if not ok:
            # walled in: take up the other nets' tracks within 1.2 of either end (never a via or a pad), route this
            # one, and leave the taken-up nets to the next round - or put them back when even that fails
            took = []
            for t in [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK" and t.GetNetCode() != net.GetNetCode()]:
                s_, e_ = t.GetStart(), t.GetEnd()
                seg = ("s", TOMM(s_.x), TOMM(s_.y), TOMM(e_.x), TOMM(e_.y), TOMM(t.GetWidth()) / 2)
                # only a pad's own layer, only what hugs it: the track that walls it in
                if any(len(p_[2]) == 1 and t.GetLayer() == p_[2][0] and dist(seg, p_[0], p_[1]) < 1.4 for p_ in (a, b)):
                    took.append((s_, e_, t.GetWidth(), t.GetLayer(), t.GetNet()))
                    board.RemoveNative(t)
            ok = took and any(grid_route(board, cfg, net, a, b, w, clr=c, via_d=0.45, pitch=pt, clear=clear) for pt in (0.1, 0.05))
            if not ok:
                for (s_, e_, wd, ly, nt) in took:
                    t = pcbnew.PCB_TRACK(board); t.SetStart(s_); t.SetEnd(e_); t.SetWidth(wd); t.SetLayer(ly); t.SetNet(nt)
                    board.Add(t)
        if ok:
            done += 1
        else:
            failed.append("%s %s" % (net.GetNetname(), its[0]["description"][:40]))
    for z in list(board.Zones()):                     # the pours refilled by the DRC that follows
        z.UnFill() if hasattr(z, "UnFill") else None
    pcbnew.SaveBoard(out, board)
    return done, failed
