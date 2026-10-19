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
def outline(board, w, h, r):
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
    seg((r, 0), (w - r, 0)); seg((w, r), (w, h - r)); seg((w - r, h), (r, h)); seg((0, h - r), (0, r))
    arc((w - r, r), 270); arc((w - r, h - r), 0); arc((r, h - r), 90); arc((r, r), 180)


def zone(board, net, layer, w, h, inset=0.3, rule=False, solid=False):
    z = pcbnew.ZONE(board)
    if rule:
        z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
        z.SetDoNotAllowZoneFills(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    else:
        z.SetNet(net); z.SetLayer(layer)
    o = z.Outline(); o.NewOutline()
    for x, y in ((inset, inset), (w - inset, inset), (w - inset, h - inset), (inset, h - inset)):
        o.Append(MM(x), MM(y))
    if not rule:
        z.SetLocalClearance(MM(0.3)); z.SetMinThickness(MM(0.25))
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
        side_boxes[s].append(fp_box(fp))
        holes += tht_boxes(fp)
    has_tht = lambda fp: any(p.HasHole() for p in fp.Pads())
    for (x0, y0, x1, y1, s) in cfg.get("keepouts", []):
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
    order = sorted(todo, key=lambda fp: -((fp_box(fp)[2] - fp_box(fp)[0]) * (fp_box(fp)[3] - fp_box(fp)[1])))
    failed = []
    for fp in order:
        side = cfg["auto_side"].get(fp.GetReference(), cfg.get("auto_default", "B"))
        if side == "B" and not fp.IsFlipped():
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        tx, ty = target(fp)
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
                        if tht and any(overlaps(box, o, gap) for o in side_boxes["F" if side == "B" else "B"]):
                            continue                         # its pins come through to the other side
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
        if tht:
            side_boxes["F" if side == "B" else "B"].append(fp_box(fp))
        holes += tht_boxes(fp)
        placed_set.add(fp.GetReference())
        for p in fp.Pads():
            n = pin_net.get((fp.GetReference(), p.GetNumber()))
            if n:
                q = p.GetPosition()
                net_pads.setdefault(n, []).append(((TOMM(q.x), TOMM(q.y)), fp.GetReference()))
    return failed


# ------------------------------------------------------------------ routing
def freeroute(board, cfg, passes="10", timeout=1500):
    if not os.path.exists(FREEROUTING):
        return None
    w, h = cfg["w"], cfg["h"]
    band = []
    rects = [(0, 0, w, 0.6), (0, h - 0.6, w, h), (0, 0, 0.6, h), (w - 0.6, 0, w, h)]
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
    pcbnew.ExportSpecctraDSN(board, dsn)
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


def stitch(board, cfg, gnd, pitch=4.0, via_d=0.6, drill=0.3, clr=0.4):
    w, h = cfg["w"], cfg["h"]
    obst = []
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition(); obst.append(("c", TOMM(p.x), TOMM(p.y), TOMM(t.GetWidth(pcbnew.F_Cu)) / 2))
        elif t.GetNetCode() != gnd.GetNetCode():
            a, b = t.GetStart(), t.GetEnd(); obst.append(("s", TOMM(a.x), TOMM(a.y), TOMM(b.x), TOMM(b.y), TOMM(t.GetWidth()) / 2))
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            bb = pad.GetBoundingBox()
            obst.append(("r", TOMM(bb.GetLeft()), TOMM(bb.GetTop()), TOMM(bb.GetRight()), TOMM(bb.GetBottom())))
    for (x, y, d) in cfg.get("holes", []):
        obst.append(("c", x, y, d / 2 + 0.3))

    def dist(o, x, y):
        if o[0] == "c":
            return math.hypot(x - o[1], y - o[2]) - o[3]
        if o[0] == "r":
            dx = max(o[1] - x, 0, x - o[3]); dy = max(o[2] - y, 0, y - o[4]); return math.hypot(dx, dy)
        _, x1, y1, x2, y2, r = o
        vx, vy = x2 - x1, y2 - y1; L = vx * vx + vy * vy
        t = 0 if L == 0 else max(0, min(1, ((x - x1) * vx + (y - y1) * vy) / L))
        return math.hypot(x - (x1 + t * vx), y - (y1 + t * vy)) - r
    need = via_d / 2 + clr
    n = 0
    y = pitch / 2
    while y < h - 1.0:
        x = pitch / 2
        while x < w - 1.0:
            if min(x, y, w - x, h - y) >= 1.0 and all(dist(o, x, y) > need for o in obst):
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
    outline(board, cfg["w"], cfg["h"], cfg.get("corner", 1.0))
    for (t, x, y, side, size) in cfg.get("texts", []):
        text(board, t, x, y, side, size)
    if failed_place:
        return out, None, {"unplaced": failed_place}, board
    if cfg.get("place_only"):
        pcbnew.SaveBoard(out, board)
        return out, None, {}, board
    for nm, layer in cfg.get("planes", {}).items():
        zone(board, netobj[nm], LAYER_OF[layer], cfg["w"], cfg["h"])
    left = freeroute(board, cfg, cfg.get("passes", "10"), cfg.get("timeout", 1500))
    gnd = netobj.get("GND") or netobj.get("/GND")
    if gnd is not None:
        stitch(board, cfg, gnd)
        layers = [pcbnew.F_Cu, pcbnew.B_Cu]
        if cfg.get("layers", 4) == 4 and not cfg.get("planes"):
            layers += [pcbnew.In1_Cu, pcbnew.In2_Cu]       # every layer's free copper a ground
        for layer in layers:
            zone(board, gnd, layer, cfg["w"], cfg["h"], solid=True)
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
            break
        b2 = pcbnew.LoadBoard(out)
        for t in list(b2.GetTracks()):
            if t.GetClass() == "PCB_VIA":
                q = t.GetPosition()
                if (round(TOMM(q.x), 3), round(TOMM(q.y), 3)) in dead:
                    b2.Remove(t)
        pcbnew.SaveBoard(out, b2)
    return rep


def summary(rep):
    kinds = {}
    for v in rep.get("violations", []):
        kinds[v.get("type")] = kinds.get(v.get("type"), 0) + 1
    return {"violations": sum(kinds.values()), "by_type": kinds,
            "unconnected": len(rep.get("unconnected_items", [])), "parity": len(rep.get("schematic_parity", []))}
