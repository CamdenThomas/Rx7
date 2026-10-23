"""The scene at version 3 (02-electrical D-672, work rows Y77, Y91, Y92, Y93): the harness wire by
wire. export_glb.py's assemble() builds the units and their boards (version 1); this adds the
boxes (the FRB, the Power Box, the jump box) and the PMU-24 and EMU Black behind the glovebox, places every housing's two halves, the devices (the BP's on
its envelope), the legs as taped bundles, and then traces every conductor - each LIVE and CAPPED
cavity, and the doors' reserved ones - from its cavity, along its leg's trunk and breakout, to the
part it lands on; and inside each box, each node_conductors row from its terminal to its terminal.

Owns no fact. Reads, through export_glb.read_record (rx7.py export): 02-electrical housings,
cavities, routes, devices, boxes, node_conductors; 01-engine bp_devices; 00-CAR zones. Reads the
builders' manifests (connectors, devices, boxes). Every place and path is a judgement (TOP_BOX,
TRUNKS, SPOTS, BP_SPOTS below and export_glb.py's), confirm until the car is measured (R11); a
conductor's far end is read from its cavity's `lands_on` words (resolve(), the rules in its
docstring) and, where the words name no part, it ends at its leg's far point and says so.

The scene's new fields (00-design README §13, version 3):
  boxes   [{id, part, name, holds, joins, where, items: [part ids], ports: [codes]}]
  wires   [{id, circuit, housing, cav, awg, colour, state, leg, parent, path, radius_mm,
            from, to, lands_on, src, resolved, kind}]  - `parent` null: the path is in the car's
            frame; a box's id: in that box's frame (its own wiring)
"""
import json
import math
import os
import re

import export_glb as G

# ------------------------------------------------------------------- the boxes in the car ---
# Each box's floor centre in the car's frame and its turn about z (degrees): judgement inside its
# 00-CAR zone and boxes.where, one line each (D-603, D-608, D-609). confirm (R11).
TOP_BOX = {
    "FRB": ((420.0, -790.0, 760.0), 0.0,
            "the top of the passenger dash, mounted first with the dash over it, its face up, its long "
            "side across the car and its plug on a pigtail inboard (boxes FRB where, D-767, D-768 - "
            "nothing measured)"),
    "PWR": ((450.0, -2560.0, 430.0), 0.0,
            "the passenger-side cargo bin, one box round the battery and the amplifier (boxes PWR, D-729)"),
    "JMP": ((330.0, -638.0, 640.0), 0.0,
            "the passenger side of the firewall's bay face (00-CAR PT756's upright part at y -640), over the "
            "engine leg's hole, its plate's normal forward (boxes JMP, D-795 - the spot a look at the car, Y156)", -90.0),
}
UNIT_BOX = {"CU": "control-unit", "DU": "display-unit", "CUR": "cur"}

# The heavy cables (02-electrical cables): each from its part to its part, by way of points along
# the underbody (judgement, R11). ("box id", "item") a part inside a box; ("dev", key) a device;
# ("part", id) a scene part; ("at", (x, y, z)) a point. Inside one box: drawn in its frame.
CABLE_OD = {"1/0": 12.5, "2": 9.0, "4": 7.5, "6": 6.0, "10": 3.6}
CABLE_ENDS = {
    # C12, C13, C14 and C05 (the body bond through its floor, D-801): inside the Power Box, drawn by its own script; C01 gone (D-796)
    "C03": (("JMP", "CABIN-POS"), ("FRB", "POST-C03"), []),   # the jump box's 150 A MRBF branch through the firewall (D-796)
    "C04": (("PWR", "POST-C04"), ("JMP", "CABIN-POS"),
            [(660, -2400, 185), (660, -900, 160), (360, -720, 480)]),                        # the passenger side, not the tunnel (D-792); in through the firewall (D-795)
    "C06": (("at", (-110.0, -150.0, 300.0)), ("at", (-300.0, -300.0, 250.0)), []),
    "C07": (("dev", "01-engine:DV16"), ("JMP", "POST-C07"), []),
    "C09": (("FRB", "DRB-PLUG"), ("dev", "01-engine:DV17"), []),  # K9 in the FRB, out on DP-FRB 48 (D-731); C08 went with it
    "C10": (("JMP", "CABIN-POS"), ("part", "pmu"), []),   # from the jump box's 150 A MRBF beside C03 (D-798)
    "C11": (("PWR", "POST-C11"), ("JMP", "CABIN-NEG"),
            [(645, -2400, 170), (645, -900, 145), (320, -720, 470)]),
    "C15": (("JMP", "POST-C15"), ("dev", "01-engine:DV17"), []),
    "C17": (("JMP", "POST-C17"), ("at", (160.0, -420.0, 330.0)), []),   # the block's boss by the starter (D-795) - a judgement
    "C16": (("FRB", "POST-C16"), ("JMP", "CABIN-NEG"), []),   # the FRB's ground to the jump box's - post (D-796)
}

# The BP's devices on its envelope: the engine frame (01-engine swap_scene.py: the bellhousing
# face at y 0, the crank on the axis, the intake on +x) and the envelope's place in the car
# (fit_study position A: the bell face at y -485, the crank at z 370.6). One spot per instance,
# from bp_devices.where; judgement on the envelope's bodies, confirm.
BP_AT = (0.0, -485.0, 370.6)
BP_SPOTS = {
    "DV01": [(95, 68, 250), (95, 160, 250), (95, 252, 250), (95, 344, 250)],
    "DV02": [(0, 30, 395)], "DV03": [(60, -5, 320)], "DV04": [(-60, 440, -60)],
    "DV05": [(180, 505, 330)], "DV06": [(200, 600, 330)], "DV07": [(0, 0, 0)],
    "DV08": [(-60, 430, 300)], "DV09": [(150, 300, 230)], "DV10": [(180, 200, 400)],
    "DV11": [(-220, 200, 200)], "DV12": [(-100, -300, -150)], "DV13": [(150, 150, 395)],
    "DV14": [(110, 250, -30)], "DV15": [(0, 300, -240)], "DV16": [(-150, 382, 110)],
    "DV17": [(120, -60, -60)], "DV18": [(60, -300, -100)], "DV19": [(-60, -320, -100)],
    "DV20": [(60, -650, -70)], "DV21": [(130, 420, -120)], "DV22": [(-200, 300, 390)],
    "DV23": [(220, 560, 250)], "DV24": [(-180, 50, 60)],
}
# The 12A's and the automatic's own devices: out with them (01-engine D-671); the BP's take their
# place (01-engine bp_devices, D-629). Not drawn.
RETIRED = {"DV01": "the 12A's coils and igniters", "DV02": "the 12A's starter",
           "DV04": "the 12A's alternator", "DV05": "the automatic's inhibitor switch",
           "DV06": "the 12A's water temperature sender", "DV07": "the 12A's oil pressure sender",
           "DV50": "the automatic's kick-down switch", "DV51": "the automatic's kick-down solenoid"}
# devices manifest entries drawn inside a box now (harness_boxes.py), not at a node
IN_BOX = {"DV03": "FRB", "P051": "PWR", "P049": "PWR", "00-CAR:P-002": "PWR", "DV60": "PWR",
          "DV66": "PWR"}

# ------------------------------------------------------------------- the trunks (judgement) ---
# As export_glb.py's TRUNKS (D-583), redrawn from the boxes (D-672): each leg's trunk starts at
# its plugs (or its gland) on its box; a sub leaves an earlier trunk at (trunk, index), the index
# counting the start as 0 on the main trunk (as version 2's). Car frame,
# mm; nothing measured.
TRUNKS = {
    "L1": {"main": [(-330, -700, 560), (-330, -610, 560), (-330, -600, 780), (0, -600, 800),
                    (250, -600, 800)],
           "subs": [(("main", 4), [(200, -420, 820), (200, 60, 800), (200, 300, 700)]),
                    (("main", 3), [(-450, -320, 720), (-450, 300, 650)]),
                    (("main", 2), [(-150, -610, 260), (-150, -1250, 230)])]},
    "L2": {"main": [(-250, -700, 560), (-250, -620, 560), (-250, -600, 760), (-520, -580, 760),
                    (-520, 450, 720), (-520, 590, 600), (0, 590, 600), (520, 590, 600)],
           "subs": [(("main", 3), [(-330, -650, 820)]),
                    (("main", 7), [(0, 860, 360)])]},
    "L3": {"main": [(0, -800, 690), (-370, -800, 690), (-640, -800, 690)],
           "subs": [(("main", 1), [(330, -800, 690), (640, -800, 690)]),
                    (("main", 1), [(0, -880, 430), (0, -1120, 430), (-145, -1150, 235),
                                   (-145, -1750, 235)]),
                    ((1, 2), [(145, -1150, 235), (145, -1750, 235)])]},
    "L4": {"main": [(-60, -760, 420), (-190, -1100, 240), (-190, -2050, 240), (-190, -2220, 470),
                    (0, -2540, 520), (0, -3030, 560)],
           "subs": [(("main", 6), [(-560, -3030, 600)]),
                    (("main", 6), [(560, -3030, 600)]),
                    (("main", 5), [(-650, -2540, 600), (-680, -2300, 1000), (-350, -2240, 1140),
                                   (0, -2600, 1060), (0, -2900, 1020)]),
                    (("main", 0), [(-300, -760, 400), (-640, -800, 300), (-700, -1100, 300)]),
                    ((3, 3), [(-760, -800, 430), (-770, -1080, 516)]),
                    ((3, 3), [(-600, -1150, 220), (600, -1150, 220), (760, -800, 430),
                              (770, -1080, 516)])]},
    "Audio": {"main": [(200, -2330, 480), (150, -2250, 470), (150, -2050, 230), (150, -1150, 230),
                       (150, -1000, 430), (0, -1000, 640)],
              "subs": [(("main", 2), [(-500, -2300, 480), (-500, -2450, 480)]),
                       (("main", 4), [(660, -1150, 230)]),
                       (("main", 4), [(-660, -1150, 230)]),
                       (("main", 2), [(600, -2250, 600), (700, -2700, 650)]),
                       (("main", 2), [(-600, -2250, 600), (-700, -2700, 650)])]},
}
LEG_NAMES = {"L1": "L1 Engine", "L2": "L2 Front", "L3": "L3 Dash", "L4": "L4 Rear", "Audio": "Audio"}
# each leg's root and the plugs at it; the old panel's leg plugs went at Y161 (D-803) - the legs run
# unbroken from the FRB's DRB and the PMU-24's lead, the engine leg's three until the jump box's connector
LEG_ROOT = {"L1": ("FRB", ["DP-FRB"]), "L2": ("FRB", ["DP-FRB"]),
            "L3": ("FRB", ["DP-FRB"]), "L4": ("FRB", ["DP-FRB"]), "Audio": ("PWR", ["L4-AMP"])}
HOUSING_LEG = {"L1 Engine": "L1", "L2 Front": "L2", "L3 Dash": "L3", "L4 Rear": "L4",
               "L4 Rear (sill)": "L4", "Drop": "L3"}
ROUTE_LEG = {"L1 Engine": "L1", "L2 Front": "L2", "L3 Dash": "L3", "L4 Rear": "L4", "Sill": "L4",
             "Audio": "Audio"}
AWG_OD = dict(G.AWG_OD, **{"8": 4.4, "6": 5.6, "4": 7.0, "2": 8.6})
WIRED = ("LIVE", "CAPPED")
# a wire's colour on screen (the record's colour word -> RGB); the record's word is shown beside it
COLOUR_HEX = {"RED": "#c62828", "BLK": "#1c1c1c", "GRY": "#8a8f96", "ORN": "#ef6c00",
              "BLU": "#1e63c8", "YEL": "#e8c21c", "GRN": "#2e8b3a", "WHT": "#e8e8e8",
              "BRN": "#7a4b2a", "VIO": "#7b46b4", "PNK": "#e07aa8", "TAN": "#c9a66b",
              "bare": "#b87333", "shielded": "#5a5f66"}


# ---------------------------------------------------------------------------- small helpers ---
def _v(p):
    return [p["x"], p["y"], p["z"]]


def _sub(a, b):
    return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]


def _add(a, b):
    return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]


def _mul(a, k):
    return [a[0] * k, a[1] * k, a[2] * k]


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _norm(a):
    ln = math.sqrt(_dot(a, a))
    return [a[0] / ln, a[1] / ln, a[2] / ln] if ln > 1e-9 else [0.0, 0.0, 1.0]


def _dist(a, b):
    return math.sqrt(_dot(_sub(a, b), _sub(a, b)))


def awg_od(a):
    w = (a or "").split()
    return AWG_OD.get(w[0] if w else "16", AWG_OD["16"])


def colour_hex(word):
    w = (word or "").strip()
    if w in COLOUR_HEX:
        return COLOUR_HEX[w]
    first = re.split(r"[/ ]", w.upper())[0] if w else ""
    return COLOUR_HEX.get(first, "#9aa4ad")


def dedupe(pts):
    out = []
    for q in pts:
        if not out or _dist(q, out[-1]) > 0.5:
            out.append(list(q))
    return out


def ortho(a, b):
    """a -> b along the car's axes: down first then along, or along then up last (D-583)."""
    a, b = list(a), list(b)
    if b[2] < a[2]:
        pts = [a, [a[0], a[1], b[2]], [a[0], b[1], b[2]], b]
    else:
        pts = [a, [a[0], b[1], a[2]], [b[0], b[1], a[2]], b]
    return dedupe(pts)


def fillet(pts, r=25.0):
    if len(pts) < 3:
        return [list(p) for p in pts]
    out = [list(pts[0])]
    for k in range(1, len(pts) - 1):
        a, v, b = pts[k - 1], pts[k], pts[k + 1]
        da, db = _sub(a, v), _sub(b, v)
        la, lb = math.sqrt(_dot(da, da)), math.sqrt(_dot(db, db))
        if not la or not lb or _dot(da, db) / (la * lb) < -0.999:
            out.append(list(v))
            continue
        rr = min(r, 0.45 * la, 0.45 * lb)
        p1 = _add(v, _mul(da, rr / la))
        p2 = _add(v, _mul(db, rr / lb))
        for s in (0.0, 0.25, 0.5, 0.75, 1.0):
            out.append([(1 - s) ** 2 * p1[j] + 2 * (1 - s) * s * v[j] + s * s * p2[j] for j in range(3)])
    out.append(list(pts[-1]))
    return dedupe(out)


def offset_path(pts, slot, trunk_end, fade=60.0):
    """Shift a centreline by `slot` (two offsets across it, mm) along rotation-minimising frames;
    slot = (group offset (gx, gy), own offset (sx, sy)): the group offset holds while the path is
    in the trunk (to vertex `trunk_end`) and fades over `fade` mm into the breakout."""
    if len(pts) < 2:
        return pts
    (gx, gy), (sx, sy) = slot
    t0 = _norm(_sub(pts[1], pts[0]))
    ref = [0.0, 0.0, 1.0] if abs(t0[2]) < 0.9 else [1.0, 0.0, 0.0]
    u = _norm(_cross(t0, ref))
    out, run, tprev = [], 0.0, t0
    for i, p in enumerate(pts):
        if i == 0:
            t = t0
        elif i == len(pts) - 1:
            t = _norm(_sub(pts[i], pts[i - 1]))
        else:
            t = _norm(_add(_norm(_sub(pts[i], pts[i - 1])), _norm(_sub(pts[i + 1], pts[i]))))
        # carry u over to the new tangent (project, renormalise)
        u = _norm(_sub(u, _mul(t, _dot(u, t))))
        if abs(_dot(u, u)) < 1e-6:
            u = _norm(_cross(t, ref))
        v = _cross(t, u)
        if i > 0:
            run += _dist(pts[i], pts[i - 1]) if i > trunk_end else 0.0
        f = 1.0 if i <= trunk_end else max(0.0, 1.0 - run / fade)
        ox, oy = gx * f + sx, gy * f + sy
        out.append(_add(p, _add(_mul(u, ox), _mul(v, oy))))
        tprev = t
    return out


def slot_at(j, n, radius):
    """A point j of n spread over a disc of `radius` (a sunflower: even, never on a line)."""
    if n <= 1:
        return (0.0, 0.0)
    r = radius * math.sqrt((j + 0.5) / n)
    a = j * 2.39996323
    return (r * math.cos(a), r * math.sin(a))


def bundle_r(awgs, k=1.2, rmin=3.0):
    if not awgs:
        return rmin
    return round(max(rmin, k * math.sqrt(sum(awg_od(a) ** 2 for a in awgs)) / 2.0), 1)


def _num(v):
    m = re.search(r"\d+(?:\.\d+)?", str(v or ""))
    return float(m.group(0)) if m else None


def _gauge_txt(a):
    """'12 / 16' -> '12', '16 tw' -> '16': the run's first gauge."""
    m = re.search(r"(1/0|\d{1,2})", a or "")
    return m.group(1) if m else "16"


def _p(v):
    return {"x": round(v[0], 1), "y": round(v[1], 1), "z": round(v[2], 1)}


# ============================================================================== the scene ===
def harness_v3(rec, scene, metas, out):
    cman = G._manifest(out, "connectors")
    dman = G._manifest(out, "devices")
    bman = json.load(open(os.path.join(out, "boxes", "manifest.json")))
    notes, missing = scene["notes"], scene["missing"]
    parts = {p["id"]: p for p in scene["parts"] if p["id"] != "pmu" and p.get("kind") != "node"}
    scene["missing"] = [m for m in missing if m.get("part") != "pmu"]
    notes[:] = [n for n in notes if "dash post" not in n and "PMU stands for the dash node" not in n
                and "A link is a straight line" not in n]
    housings = rec[("02-electrical", "housings")]
    by_code = {h["code"]: h for h in housings}
    cav_by = {}
    for cv in rec[("02-electrical", "cavities")]:
        cav_by.setdefault(cv["housing"], []).append(cv)
    for k in cav_by:
        cav_by[k].sort(key=lambda r: int(r.get("cav") or 0))
    devrows = {d["id"]: d for d in rec[("02-electrical", "devices")]}
    bprows = {d["id"]: d for d in rec[("01-engine", "bp_devices")]}
    routes = {r["id"]: r for r in rec[("02-electrical", "routes")]}
    new = []

    def world(pid, local=(0.0, 0.0, 0.0)):
        p = parts[pid]
        v = G._rot(list(local), p["place"])
        v = _add(v, _v(p["place"]))
        return world(p["parent"], v) if p.get("parent") else v

    # ---- the boxes: the enclosure, its insides, its ports
    boxes_out = []
    for bid, spec in TOP_BOX.items():
        at, rz, why = spec[:3]
        rx = spec[3] if len(spec) > 3 else 0.0     # a box stood up off the floor (the jump box on the firewall)
        bm = bman[bid]
        pid = bid.lower()
        parts[pid] = {
            "id": pid, "name": bm["name"], "kind": "unit", "box": bid, "glb": bm["glb"],
            "bytes": bm["bytes"], "parent": None, "place": G._place(*at, rx=rx, rz=rz),
            "place_from": "provisional", "confirm": True,
            "place_note": "a judgement: %s" % why, "size_mm": bm["size_mm"], "origin": bm["origin"],
            "connectors": [], "children": [], "source": bm["source"], "nodes": bm["nodes"],
            "holds": bm["holds"], "joins": bm["joins"]}
        items = []
        for it in bm["items"]:
            iid = "%s-%s" % (pid, G._slug(it["id"]))
            parts[iid] = {
                "id": iid, "name": it["name"], "kind": "module", "ref": it["ref"], "glb": it["glb"],
                "bytes": os.path.getsize(os.path.join(out, it["glb"])), "parent": pid,
                "place": G._place(*it["place"]), "place_from": "harness_boxes.py layout",
                "confirm": True, "place_note": "laid out on the box's floor - a judgement until the "
                "box's CAD pass", "size_mm": dict(zip("xyz", it["size_mm"])), "origin": it["source"],
                "connectors": [], "children": [], "source": it["why"], "box_item": it["id"]}
            parts[pid]["children"].append(iid)
            items.append(iid)
        ports = []
        for po in bm["ports"]:
            if po["kind"] == "drawn":
                # a housing the box's drawing carries as its own parts, from the vendor's models (Y131: the
                # FRB's DRB pair): those two items become the housing's connectors, their cavities the record's
                code = po["code"]
                h = by_code[code]
                cavs = G._cavity_rows(cav_by.get(code, []))
                ids = {}
                for half, item, variant in (("receptacle", po["parts"][0], po["variant"]),
                                            ("plug", po["parts"][1], po["plug"])):
                    iid = "%s-%s" % (pid, G._slug(item))
                    q = parts.pop(iid)
                    parts[pid]["children"].remove(iid)
                    items.remove(iid)
                    cid = "%s:%s" % (code, half)
                    q.update({"id": cid, "kind": "connector", "family": variant, "half": half, "housing": code,
                              "leg": h.get("leg", ""), "mate": "%s:%s" % (code, "plug" if half == "receptacle" else "receptacle"),
                              "cavities": cavs, "drawn_by": "boxes %s (%s)" % (bid, bm.get("drawn", {}).get("script", "")),
                              "place_note": "drawn on its bracket by the box's CAD pass, from the vendor's model"})
                    ids[half] = cid
                    new.append(q)
                ports.append(code)
                continue
            pl = G._place(*po["place"])
            if po["kind"] == "gland":
                gid = "%s-%s" % (pid, G._slug(po["code"]))
                parts[gid] = {
                    "id": gid, "name": "Gland - %s" % (po["code"] if po["housing"] else po.get("carries", "")),
                    "kind": "module", "glb": po["glb"],
                    "bytes": os.path.getsize(os.path.join(out, po["glb"])), "parent": pid,
                    "place": pl, "place_from": "harness_boxes.py layout", "confirm": True,
                    "place_note": "on the box's plug wall", "size_mm": {"x": 32, "y": 18, "z": 32},
                    "origin": "the gland's centre, the bundle out along +y",
                    "connectors": [{"code": po["code"], "at": {"x": 0, "y": 12, "z": 0},
                                    "face": "+y", "note": po.get("carries", "")}],
                    "children": [], "source": "boxes %s joins" % bid, "gland": po["code"]}
                parts[pid]["children"].append(gid)
                ports.append(po["code"])
                continue
            code = po["code"]
            cavs = G._cavity_rows(cav_by.get(code, []))
            h = by_code[code]
            r = G._conn_part(code, "receptacle", po["variant"], cman, pl, pid, "harness_boxes.py layout",
                             h.get("leg", ""), cavs, "on %s's plug wall (a judgement)" % bm["name"])
            p = G._conn_part(code, "plug", po["plug"], cman, G._mated(pl), pid, "harness_boxes.py layout",
                             h.get("leg", ""), cavs, "mated to its receptacle on %s" % bm["name"])
            new += [r, p]
            ports.append(code)
        boxes_out.append({"id": bid, "part": pid, "name": bm["name"], "holds": bm["holds"],
                          "joins": bm["joins"], "where": bm["where"], "items": items, "ports": ports})
    # the units are boxes too (CU, DU, CUR)
    box_rows = {b["id"]: b for b in rec[("02-electrical", "boxes")]}
    for bid, uid in UNIT_BOX.items():
        if uid not in parts:
            continue
        parts[uid]["box"] = bid
        u = box_rows.get(bid, {})
        boxes_out.append({"id": bid, "part": uid, "name": parts[uid]["name"], "holds": u.get("holds", ""),
                          "joins": u.get("joins", ""), "where": u.get("where", ""),
                          "items": [c for c in parts[uid]["children"] if c in parts],
                          "ports": [h["code"] for h in housings if h.get("box") == bid]})
        conns = {c["code"]: c for c in metas[uid].get("connectors", [])}
        for h in housings:
            if h.get("box") != bid:
                continue
            code = h["code"]
            c = conns.get(code) or conns.get("DP-DCU" if code == "DP-DCU-P" else code)
            # a housing the mock-up has no connector for stands beside the others, 70 mm on per housing
            k = sum(1 for p in new if p.get("parent") == uid and p["id"].endswith(":receptacle"))
            if c is None and not any(h2["code"] in conns for h2 in housings if h2.get("box") == bid):
                c0 = next(iter(conns.values()), None)
                if c0 is not None:
                    y = c0.get("tip_y") if c0.get("tip_y") is not None else c0["at"][1]
                    pl = G._place(c0["at"][0] + 70.0 * k, y, c0["at"][2])
            if c is not None:
                y = c.get("tip_y") if c.get("tip_y") is not None else c["at"][1]
                x = c["at"][0] + (95.0 if code == "DP-DCU-P" else 0.0)
                pl = G._place(x, y, c["at"][2], rx=c.get("rx", 0.0), rz=c.get("rz", 0.0))
            elif not conns or any(h2["code"] in conns for h2 in housings if h2.get("box") == bid):
                # no connector on the mock-up: an in-line housing on the unit's pigtail, about
                # 150 mm behind it (housings.where, D-615) - a judgement
                fw, fh = metas[uid].get("face", [40.0, 30.0])
                pl = G._place(fw / 2.0 + 70.0 * k, metas[uid]["bbox"][1][1] + 150.0, fh / 2.0)   # side by side
            cavs = G._cavity_rows(cav_by.get(code, []))
            new.append(G._conn_part(code, "receptacle", h["box_side"], cman, pl, uid, "mock-up report",
                                    h.get("leg", ""), cavs, "the unit's rear face (%s)" % (c or {}).get("note", "on its pigtail")))
            new.append(G._conn_part(code, "plug", h["leg_side"], cman, G._mated(pl), uid, "mock-up report",
                                    h.get("leg", ""), cavs, "mated at the unit's rear face"))
    for p in new:
        parts[p["id"]] = p
    new = []

    # ---- the PMU-24 and the EMU Black behind the glovebox, near the FRB, on their own mounts
    #      (D-727, D-731): a judgement in the dash zone until Y163 draws their mounts
    lo, hi = metas["pmu"]["bbox"]
    gb = G._in_zone(rec, "dash", (0.75, 0.6, 0.35))
    pmu_place = G._place(gb[0] - (lo[0] + hi[0]) / 2.0, gb[1] - (lo[1] + hi[1]) / 2.0, gb[2] - lo[2], rz=0.0)
    pmu_note = "behind the glovebox on its own mount, near the FRB (D-731) - a judgement until the harness is drawn"
    pmu_from = "provisional"
    parts["pmu"] = {
        "id": "pmu", "name": "ECUMaster PMU-24 DL - behind the glovebox (D-731)", "kind": "module",
        "glb": "pmu.glb", "bytes": metas["pmu"]["bytes"], "parent": None,
        "place": pmu_place, "place_from": pmu_from, "confirm": True, "place_note": pmu_note,
        "size_mm": G._size(metas["pmu"]), "origin": "the vendor STEP's own origin (ECUMaster's frame)",
        "connectors": [], "children": [], "source": metas["pmu"]["source"], "nodes": metas["pmu"].get("nodes", {})}
    eg = "boxes/parts/emu-black.glb"
    ecu_place = G._place(gb[0] - 120.0, gb[1], gb[2], rz=90.0)
    ecu_note = "behind the glovebox on its own mount beside the PMU-24 (D-731) - a judgement until the harness is drawn"
    ecu_from = "provisional"
    parts["emu-black"] = {
        "id": "emu-black", "name": "ECUMaster EMU Black (01-engine EC01) - behind the glovebox (D-731)",
        "kind": "module", "glb": eg, "bytes": os.path.getsize(os.path.join(out, eg)), "parent": None,
        "place": ecu_place, "place_from": ecu_from, "confirm": True, "place_note": ecu_note,
        "size_mm": {"x": 91, "y": 150, "z": 32}, "origin": "the case's base centre; its plugs at +x",
        "connectors": [], "children": [], "source": "harness_boxes.py GENERIC emu-black (its vendor IGES's size, 00-CAR cad)"}

    # ---- the far ends: nodes, devices (SPOTS; the BP's on its envelope), far housings
    for key, (nid, zone, f, label) in G.WHERE.items():
        if nid in parts:
            continue
        at = G._in_zone(rec, zone, f)
        parts[nid] = {"id": nid, "name": label, "kind": "node", "glb": None, "bytes": 0, "parent": None,
                      "place": G._place(*at), "place_from": "provisional", "confirm": True,
                      "place_note": "inside 00-CAR zones %s" % zone, "size_mm": {"x": 0, "y": 0, "z": 0},
                      "origin": "the place itself", "connectors": [], "children": [],
                      "source": "02-electrical housings.where / leg"}
    for nid, (zone, bx, f, name, why) in G.NODES_EXTRA.items():
        if nid in parts:
            continue
        at = G._in_zone(rec, zone, f, bx)
        parts[nid] = {"id": nid, "name": name, "kind": "node", "glb": None, "bytes": 0, "parent": None,
                      "place": G._place(*at), "place_from": "provisional", "confirm": True,
                      "place_note": "inside 00-CAR zones %s: %s" % (zone, why),
                      "size_mm": {"x": 0, "y": 0, "z": 0}, "origin": "the place itself",
                      "connectors": [], "children": [], "source": "export_glb.py NODES_EXTRA"}
    unplaced, dev_parts = [], {}
    models = dman.get("_meta", {}).get("models", {})
    shelf_items = {}
    for key in sorted(k for k in dman if not k.startswith("_")):
        e = dman[key]
        if key in IN_BOX:
            unplaced.append({"device": key, "why": "drawn inside the %s (harness_boxes.py)" % IN_BOX[key]})
            continue
        if key in RETIRED:
            unplaced.append({"device": key, "why": "%s: out with the 12A and the automatic (01-engine "
                                                    "D-671); the BP's own take its place" % RETIRED[key]})
            continue
        spots = [(e.get("node"), e.get("count", 1))] + [(a.get("node"), a.get("count", 1))
                                                        for a in e.get("also", [])]
        total = sum(c for _, c in spots if c)
        if not total:
            unplaced.append({"device": key, "why": "count 0: %s" % (e.get("node_note") or "drawn by another entry")})
            continue
        box = (models.get(e.get("model"), {}) or {}).get("bbox")
        i = 0
        for nid, count in spots:
            for _ in range(count or 0):
                i += 1
                pid = "dev-%s%s" % (G._slug(key), "-%d" % i if total > 1 else "")
                if nid not in parts or parts[nid]["kind"] in ("pcb", "unit"):
                    unplaced.append({"device": key, "why": "inside %s: that part's glb draws it" % nid})
                    continue
                if key.startswith("01-engine:"):
                    s = BP_SPOTS.get(key[10:], [])
                    spot = _add(list(s[i - 1]), list(BP_AT)) if i <= len(s) else None
                    note = "on the BP's envelope (01-engine bp_devices %s: %s) - a judgement" % (
                        key[10:], bprows.get(key[10:], {}).get("where", ""))
                else:
                    s = G.SPOTS.get(key, [])
                    spot = list(s[i - 1]) if i <= len(s) else None
                    note = "where it is fitted, a judgement (SPOTS, D-583)"
                dev_parts[pid] = (key, e, nid, i, total, spot, box, note)
                if spot is None:
                    shelf_items.setdefault(nid, []).append(("dev:" + pid, box, G.DEVICE_GAP))
    # far housings: beside the device that names it (devices.plug), else on their node's shelf
    codes = sorted((h["code"] for h in housings), key=len, reverse=True)
    code_re = re.compile(r"(?<![\w-])(%s)(?![\w-])" % "|".join(re.escape(c) for c in codes))
    far = [h for h in housings if not h.get("box")]
    beside = {}
    for pid, (key, e, nid, i, total, spot, box, note) in dev_parts.items():
        d = devrows.get(key)
        if d is None or spot is None:
            continue
        for k, c in enumerate(dict.fromkeys(code_re.findall(d.get("plug") or ""))):
            if c in beside or not any(h["code"] == c for h in far):
                continue
            w = (box[1][0] - box[0][0]) / 2.0 + 45.0
            side = -1.0 if spot[0] > 0 else 1.0
            beside[c] = ([spot[0] + side * w, spot[1] - 55.0 * k, spot[2] + 15.0], pid)
    where_node = {k: v[0] for k, v in G.WHERE.items()}
    for h in far:
        if h["code"] in beside:
            continue
        nid = where_node.get((h.get("where") or "").strip())
        if nid is None:
            raise G.Fail("housing %s: where %r has no node in the scene" % (h["code"], h.get("where")))
        bx = G._box_union(G._box_rot(cman[h["box_side"]]["bbox_mm"], G._place()),
                          G._box_rot(cman[h["leg_side"]]["bbox_mm"], G._place(rz=180)))
        shelf_items.setdefault(nid, []).append(("conn:" + h["code"], bx, G.NODE_GAP))
    cb = G._zone_box(rec, "cabin")
    shelf = {}
    for nid, its in shelf_items.items():
        n = parts[nid]["place"]
        shelf.update(G._pack(its, [n["x"], n["y"], n["z"]], within=(cb[0], cb[1])))
    for h in far:
        if h["code"] in beside:
            pl = G._place(*beside[h["code"]][0])
            note = "beside the device that takes it (devices.plug), a judgement"
        else:
            pl = G._place(*shelf["conn:" + h["code"]])
            note = "at its far end, beside the others there (a judgement)"
        cavs = G._cavity_rows(cav_by.get(h["code"], []))
        new.append(G._conn_part(h["code"], "receptacle", h["box_side"], cman, pl, None, "provisional",
                                h.get("leg", ""), cavs, note))
        new.append(G._conn_part(h["code"], "plug", h["leg_side"], cman, G._mated(pl), None, "provisional",
                                h.get("leg", ""), cavs, note))
    for pid, (key, e, nid, i, total, spot, box, note) in dev_parts.items():
        t = spot if spot is not None else shelf["dev:" + pid]
        new.append({
            "id": pid, "name": e["name"] + ("" if total == 1 else " (%d of %d)" % (i, total)),
            "kind": "module", "device": key, "node": nid, "glb": e["glb"], "bytes": e["bytes"],
            "parent": None, "place": G._place(*t), "place_from": "provisional", "confirm": True,
            "place_note": note if spot is not None else "at node %s, on a shelf (a judgement)" % nid,
            "size_mm": e["size_mm"], "origin": e.get("origin", ""), "connectors": [], "children": [],
            "standin": e.get("standin"), "cad": e.get("cad"),
            "source": "devices/manifest.json %s (%s)" % (key, e.get("source", ""))})
    for p in new:
        parts[p["id"]] = p

    # ---- the wires: each conductor's two ends
    def plug_cav(code, cav, rear=True):
        """A cavity's point on a plug: at its rear (where the wire leaves) or on its face."""
        p = parts["%s:plug" % code]
        e = cman[p["family"]]
        lay = e.get("cavities") or []
        x, z = (lay[cav - 1] if 0 < cav <= len(lay) else (0.0, 0.0))
        y = e["bbox_mm"][0][1] - 6.0 if rear else -1.0
        return world(p["id"], (x, y, z)), world(p["id"], (x, -1.0, z))

    def gland_pt(gid, k=0, n=1):
        p = parts[gid]
        a, b = slot_at(k, n, 8.0)
        return world(gid, (a, 14.0, b)), world(gid, (a, 0.0, b))

    def dev_point(pid):
        p = parts[pid]
        sz = p.get("size_mm") or {}
        base = world(pid) if p.get("parent") else _v(p["place"])
        return _add(base, [0.0, 0.0, min(40.0, 0.5 * (sz.get("z") or 30.0))])

    dev_by_key = {}
    for pid, (key, *_r) in dev_parts.items():
        dev_by_key.setdefault(key, []).append(pid)
    # a device drawn by another entry (the column's stalks by DV19's) answers through it
    for key, e in dman.items():
        m = re.search(r"drawn by (DV\d+)", (e.get("node_note") or "") if isinstance(e, dict) else "")
        if m and key not in dev_by_key and m.group(1) in dev_by_key:
            dev_by_key[key] = dev_by_key[m.group(1)]
    # each drawn device's name, as words a cavity's circuit or lands_on may use ("Headlight LOW")
    names = []
    for key in dev_by_key:
        d = devrows.get(key)
        if not d:
            continue
        n = re.sub(r"\([^)]*\)", "", (d.get("device") or "").split(" - ")[0]).strip().lower()
        for ph in {n, n.rstrip("s"), re.sub(r"es$", "", n)}:
            if len(ph) >= 4:
                names.append((ph, key))
    names.sort(key=lambda t: -len(t[0]))
    # factory connector codes -> (device, instance) from devices.ident and devices.plug
    fcode = {}
    for d in rec[("02-electrical", "devices")]:
        seen = []
        for c in re.findall(r"\b([A-HX]-\d{2})\b", (d.get("ident") or "") + " " + (d.get("plug") or "")):
            if c not in seen:
                seen.append(c)
        for k, c in enumerate(seen):
            fcode.setdefault(c, (d["id"], k + 1))
    box_item = {}
    for b in boxes_out:
        for iid in b["items"]:
            bi = parts[iid].get("box_item")
            if bi:
                box_item.setdefault(bi, iid)

    def resolve(h, cv):
        """The parts a conductor lands on, from its cavity's words: (targets, how). In order:
        a drop's tail ends at the FRB (hard-wired until the harness is drawn whole); an engine leg's DVnn is the BP's
        (01-engine bp_devices); 'bp_devices DVnn' anywhere is the BP's; DVnn is 02-electrical's
        device; a factory code (E-03) is the device whose ident or plug names it (its instance by
        the order named); K9, F17 ... a box's inside; a housing code, that housing's plug. None
        found: the route's one device, else nothing (the wire ends at its leg's far point)."""
        text = " ".join([cv.get("lands_on") or "", cv.get("circuit") or ""])
        if (h.get("leg") or "") == "Drop" and h.get("box"):
            return ["frb-frb-drops"], "a drop's tail, hard-wired at the FRB until the harness is drawn whole (boxes FRB joins, D-727)"
        out = []
        engine = (h.get("leg") or "").startswith("L1")
        for m in re.finditer(r"(bp_devices\s+)?\bDV(\d+)\b", text):
            k = "DV%s" % m.group(2)
            key = "01-engine:%s" % k if (m.group(1) or engine) else k
            for pid in dev_by_key.get(key, [])[:1]:
                out.append(pid)
        for c in re.findall(r"\b([A-HX]-\d{2})\b", cv.get("lands_on") or ""):
            if c in fcode:
                did, inst = fcode[c]
                pids = dev_by_key.get(did, [])
                if pids:
                    out.append(pids[min(inst, len(pids)) - 1])
        for k in re.findall(r"\b(K\d+|F\d+)\b", cv.get("lands_on") or ""):
            if k in box_item:
                out.append(box_item[k])
        low = (cv.get("lands_on") or "").lower()
        for ph, iid in (("jump post", "JUMP-POST"), ("ground post", "GND-POST"), ("negative bus", "NEG-BUS"),
                        ("feed stud", "FEED-STUD"), ("ground bar", "GND-BAR")):   # the drawn boxes' studs and bars
            if ph in low and iid in box_item:
                out.append(box_item[iid])
        for c in code_re.findall(cv.get("lands_on") or ""):
            if c != h["code"] and "%s:plug" % c in parts and by_code[c].get("box") not in ("FRB", "PWR", "JMP"):
                out.append("%s:plug" % c)
        out = list(dict.fromkeys(out))
        if out:
            return out, "read from the cavity's lands_on"
        words = " %s " % text.lower()
        for ph, key in names:
            if re.search(r"(?<![a-z])%s" % re.escape(ph), words):
                return list(dev_by_key[key]), "by the device's name in its circuit or lands_on (%s)" % key
        rt = (cv.get("route") or "").strip()
        cands = [pid for pid, (key, *_r) in dev_parts.items()
                 if devrows.get(key, {}).get("route") == rt] if rt else []
        if len(cands) == 1:
            return cands, "the one device on its route %s" % rt
        return [], "its lands_on names no part the scene draws"

    def run_targets(cv):
        """A harness run's far ends (D-804): resolve() on its words, and failing that the unit it feeds -
        the PMU-24 for its own inputs and outputs, the EMU Black for its pins - else none (its leg's far point)."""
        t, how = resolve({"code": "", "leg": ""}, cv)
        if t:
            return t, how
        words = " ".join([cv.get("lands_on") or "", cv.get("circuit") or "", cv.get("src") or ""])
        for ph, pid in (("the CU's Teensy", "control-unit"), ("the DU's Teensy", "display-unit"), ("the DU's", "display-unit"),
                        ("the CUR's", "cur"), ("the CU grounds", "control-unit"), ("the CU's", "control-unit")):
            if ph.lower() in words.lower() and pid in parts:
                return [pid], "the unit named in its words (%s)" % ph
        if re.search(r"EMU Black|\bECU\b", words) and "emu-black" in parts:
            return ["emu-black"], "the EMU Black, named in its words"
        if re.search(r"PMU|\bO\d+ in\b|\bA\d+ out\b|CAN1|WAKE RAIL", words) and "pmu" in parts:
            return ["pmu"], "the PMU-24, named in its words"
        return [], how

    def leg_for(targets, cv):
        """The leg a run follows: its first device's route's leg, else its own route's, else the dash's."""
        for t in targets:
            key = (dev_parts.get(t) or [None])[0]
            rt = (devrows.get(key or "", {}).get("route") or "").strip()
            lg = ROUTE_LEG.get((routes.get(rt, {}).get("leg") or "").strip())
            if lg:
                return lg
            if t.endswith(":plug") and t[:-5] in by_code:
                lg = leg_of(by_code[t[:-5]])
                if lg:
                    return lg
        lg = ROUTE_LEG.get((routes.get((cv.get("route") or "").strip(), {}).get("leg") or "").strip())
        return lg or "L3"

    def leg_of(h):
        for c in cav_by.get(h["code"], []):
            lg = ROUTE_LEG.get((routes.get((c.get("route") or "").strip(), {}).get("leg") or "").strip())
            if lg:
                return lg
        return HOUSING_LEG.get((h.get("leg") or "").strip())

    drops_gland = "frb-frb-drops"
    raw = []          # (wire dict, start points [cav face, rear], leg, target part or None, end pts)
    for h in housings:
        code = h["code"]
        if h.get("box") and h.get("box_side") != "hard-wired" and "%s:plug" % code not in parts:
            continue                  # a box's plug its drawing does not carry yet
        drb = bool(parts.get("%s:plug" % code, {}).get("drawn_by"))   # the FRB's DRB, drawn by the box: the
        #                                     harness drawn whole starts here (D-804, Y178)
        for cv in cav_by.get(code, []):
            st = (cv.get("state") or "").strip()
            door = h.get("class") == "Door" and st == "RESERVED"
            if not (st in WIRED or door) or not (cv.get("circuit") or "").strip():
                continue
            cav = int(cv.get("cav") or 0)
            w = {"id": "%s-%d" % (code, cav), "circuit": cv["circuit"], "housing": code, "cav": cav,
                 "awg": cv.get("awg") or "", "colour": cv.get("colour") or "", "state": st,
                 "lands_on": cv.get("lands_on") or "", "src": cv.get("src") or "",
                 "hex": colour_hex(cv.get("colour")), "radius_mm": round(awg_od(cv.get("awg")) / 2.0, 2),
                 "parent": None, "kind": "harness"}
            if drb:
                p0 = world("%s:plug" % code, (0.0, 0.0, 0.0))
                w["from"] = {"part": "%s:plug" % code, "label": "%s cavity %d" % (code, cav)}
                targets, how = run_targets(cv)
                w["resolved"] = how
                raw.append((w, [p0, p0], leg_for(targets, cv), targets, None, None))
                continue
            if h.get("box") and h.get("box_side") == "hard-wired":
                gid = "frb-%s" % G._slug(code)
                if gid not in parts:                # the old panel's glands: none on the FRB (D-764, D-767)
                    continue
                n = len([c for c in cav_by[code] if (c.get("state") or "") in WIRED])
                a, f = gland_pt(gid, cav - 1, n)
                start = [f, a]
                w["from"] = {"part": gid, "label": "%s %d (hard-wired at the FRB)" % (code, cav)}
            elif h.get("box"):
                a, f = plug_cav(code, cav)
                start = [f, a]
                w["from"] = {"part": "%s:plug" % code, "label": "%s cavity %d" % (code, cav)}
            else:
                # a far housing: its conductor starts at the box that feeds it
                lg = leg_of(h)
                root = drops_gland if drops_gland in parts and lg in ("L3", "L4") and \
                    code in parts[drops_gland]["connectors"][0]["note"] else None
                a, f = plug_cav(code, cav)
                w["from"] = {"part": "%s:plug" % code, "label": "%s cavity %d" % (code, cav)}
                raw.append((w, None, lg, "%s:plug" % code, [a, f], root))
                continue
            lg = leg_of(h) if h.get("leg") != "Drop" else "L3"
            if h.get("leg") == "Drop":
                if drops_gland not in parts:        # the FRB has no drops' gland (D-764): drawn with the harness
                    continue
                # a drop: from its unit's plug to the FRB
                w["to"] = {"part": drops_gland, "label": "the FRB (hard-wired until the harness is drawn whole, boxes FRB joins)"}
                w["resolved"] = "a drop's tail (boxes FRB joins)"
                raw.append((w, None, "L3", "%s:plug" % code, [start[1], start[0]], drops_gland))
                continue
            targets, how = resolve(h, cv)
            w["resolved"] = how
            raw.append((w, start, lg, targets, None, None))

    # ---- the PMU-24's own lead (D-804): each node_conductors row of box PMU-LEAD or HARNESS, and each pin
    #      whose run is its goes_to_fixed, from the PMU's connector to what it reaches
    if "pmu" in parts:
        p0 = world("pmu", (0.0, 0.0, 0.0))
        leads = [(n["id"], n.get("src") or "", n.get("dst") or "", n.get("awg") or "", (n.get("colour") or "").split(" ")[0])
                 for n in rec[("02-electrical", "node_conductors")] if (n.get("box") or "") in ("PMU-LEAD", "HARNESS")]
        leads += [("PMU-%s" % p["pin"], "PMU pin %s (%s)" % (p["pin"], p.get("ch")), p.get("goes_to_fixed") or "",
                   p.get("awg") or "", p.get("colour") or "")
                  for p in rec[("02-electrical", "pins")] if re.search(r"\(was ", p.get("goes_to_fixed") or "")]
        for nid, src, dst, awg, col in leads:
            cv = {"lands_on": dst, "circuit": src, "src": src, "route": (re.search(r"\broute (RT\d+)", dst) or [None, ""])[1]}
            targets, how = run_targets(cv)
            targets = [t for t in targets if t != "pmu"]
            if not targets and "Spare" not in src:
                continue
            w = {"id": nid, "circuit": src, "housing": "", "cav": 0, "awg": _gauge_txt(awg), "colour": col,
                 "state": "CAPPED" if "Spare" in src else "LIVE", "lands_on": dst, "src": src,
                 "hex": colour_hex(col), "radius_mm": round(awg_od(_gauge_txt(awg)) / 2.0, 2), "parent": None,
                 "kind": "harness", "resolved": how, "from": {"part": "pmu", "label": "%s on the PMU-24's lead" % nid}}
            raw.append((w, [p0, p0], leg_for(targets, cv), targets, None, None))

    # ---- the legs' trunks from their roots, and each target an item on them
    def root_point(lid):
        bid, ports = LEG_ROOT[lid]
        pts = []
        for code in ports:
            if "%s:plug" % code in parts:
                p = parts["%s:plug" % code]
                lo = cman[p["family"]]["bbox_mm"][0] if p.get("family") in cman else [0.0, 0.0, 0.0]
                pts.append(world(p["id"], (0.0, lo[1] - 8.0, 0.0)))
            else:
                gid = "%s-%s" % (bid.lower(), G._slug(code))
                if gid in parts:
                    pts.append(world(gid, (0.0, 30.0, 0.0)))
        return [sum(q[k] for q in pts) / len(pts) for k in range(3)] if pts else None

    items = {lid: {} for lid in TRUNKS}       # target id -> {"pt", "awgs"}

    def target_pt(t):
        if t.endswith(":plug"):
            p = parts[t]
            lo = cman[p["family"]]["bbox_mm"][0]
            return world(t, (0.0, lo[1] - 8.0, 0.0))
        if t in parts and parts[t].get("gland"):
            return world(t, (0.0, 30.0, 0.0))
        return dev_point(t)

    far_point = {}
    for lid, tr in TRUNKS.items():
        q = tr["main"][-1]
        far_point[lid] = list(q)
    for w, start, lg, targets, ends, root in raw:
        if lg not in TRUNKS:
            lg = "L3"
        tl = targets if isinstance(targets, list) else [targets]
        if not tl:
            tl = ["far:%s" % lg]
        for t in tl:
            it = items[lg].setdefault(t, {"pt": far_point[lg] if t.startswith("far:") else target_pt(t),
                                          "awgs": []})
            it["awgs"].append(w["awg"])

    legs, centre = [], {}       # centre[(lid, target)] = (centreline points, index where the trunk ends)
    for lid, tr in TRUNKS.items():
        start = root_point(lid)
        if start is None:
            continue
        polys = [[start] + [list(q) for q in tr["main"]]]
        parent = [None]
        for (frm, at), pts in tr["subs"]:
            k = 0 if frm == "main" else int(frm) + 1
            polys.append([list(polys[k][at])] + [list(q) for q in pts])
            parent.append((k, at))
        # square each run off along the car's axes; keep where each original point went
        sq, smap = [], []
        for poly in polys:
            o, m = [list(poly[0])], {0: 0}
            for j in range(1, len(poly)):
                o += ortho(poly[j - 1], poly[j])[1:]
                m[j] = len(o) - 1
            sq.append(o)
            smap.append(m)
        parent = [None] + [(pk, smap[pk][pat]) for (pk, pat) in parent[1:]]
        # each item attaches at the nearest point of any trunk
        att = {}
        for t, it in items[lid].items():
            best = None
            for k, poly in enumerate(sq):
                for j in range(len(poly) - 1):
                    a, b = poly[j], poly[j + 1]
                    d = _sub(b, a)
                    dd = _dot(d, d)
                    u = 0.0 if dd == 0 else max(0.0, min(1.0, _dot(_sub(it["pt"], a), d) / dd))
                    q = _add(a, _mul(d, u))
                    c = sum(abs(it["pt"][x] - q[x]) for x in range(3))
                    if best is None or c < best[0] - 1e-6:
                        best = (c, k, j, u, q)
            att[t] = best
        # insert the attach points into their trunks
        ins = {}
        for t, (c, k, j, u, q) in att.items():
            ins.setdefault((k, j), []).append((u, t, q))
        new_polys, vmap, at_ix = [], [], {}
        for k, poly in enumerate(sq):
            o, m = [], {}
            for j, v in enumerate(poly):
                m[j] = len(o)
                o.append(v)
                for u, t, q in sorted(ins.get((k, j), [])):
                    if u <= 1e-6:
                        at_ix[t] = (k, len(o) - 1)
                    elif u >= 1 - 1e-6 and j + 1 < len(poly):
                        at_ix[t] = (k, ("next", j + 1))
                    else:
                        at_ix[t] = (k, len(o))
                        o.append(q)
            new_polys.append(o)
            vmap.append(m)
        for t, (k, ix) in list(at_ix.items()):
            if isinstance(ix, tuple):
                at_ix[t] = (k, vmap[k][ix[1]])
        sub_at = [None] + [(pk, vmap[pk][pat]) for (pk, pat) in parent[1:]]

        def path_to(k, ix):
            """The trunk's points from the root to point ix of trunk k."""
            if k == 0:
                return new_polys[0][:ix + 1]
            pk, pix = sub_at[k]
            return path_to(pk, pix) + new_polys[k][1:ix + 1]
        # what each trunk point carries: the awgs of every item past it
        carried = []
        for k in range(len(new_polys)):
            carried.append([[] for _ in new_polys[k]])
        for t, (k, ix) in at_ix.items():
            aw = items[lid][t]["awgs"]
            kk, ii = k, ix
            while True:
                for j in range(0, ii + 1):
                    carried[kk][j] = carried[kk][j] + aw
                if kk == 0:
                    break
                kk, ii = sub_at[kk]
        runs, branches = [], []
        for k, poly in enumerate(new_polys):
            if k:                               # a sub-trunk, listed so a breakout may leave it
                branches.append({"to": "", "kind": "trunk", "path": [_p(q) for q in poly],
                                 "radius_mm": bundle_r(carried[k][0]), "conductors": len(carried[k][0])})
            for j in range(len(poly) - 1):
                aw = carried[k][j + 1]          # a run carries every item attached beyond it
                if not aw:
                    continue
                runs.append({"path": [_p(poly[j]), _p(poly[j + 1])], "radius_mm": bundle_r(aw),
                             "conductors": len(aw)})
        for t, (k, ix) in at_ix.items():
            trunk = path_to(k, ix)
            bpath = fillet(ortho(trunk[-1], items[lid][t]["pt"]))
            cl = dedupe(fillet(trunk) + bpath[1:])
            centre[(lid, t)] = (cl, len(dedupe(fillet(trunk))) - 1)
            if not t.startswith("far:"):
                branches.append({"to": t, "kind": "breakout",
                                 "housing": t[:-5] if t.endswith(":plug") else "",
                                 "path": [_p(q) for q in bpath], "radius_mm": bundle_r(items[lid][t]["awgs"]),
                                 "conductors": len(items[lid][t]["awgs"])})
        root_aw = carried[0][0] if carried and carried[0] else []
        legs.append({
            "id": lid, "name": LEG_NAMES[lid], "path": [_p(q) for q in new_polys[0]],
            "branches": branches, "runs": runs, "radius_mm": bundle_r(root_aw),
            "conductors": len(root_aw),
            "housings": sorted({t[:-5] for t in items[lid] if t.endswith(":plug")} |
                               set(p for p in LEG_ROOT[lid][1] if "%s:plug" % p in parts)),
            "routes": [r for r, row in routes.items() if ROUTE_LEG.get((row.get("leg") or "").strip()) == lid],
            "wrap": G.TAPE, "place_from": "provisional", "confirm": True, "root": LEG_ROOT[lid][0],
            "note": "the trunk is a judgement along the body from its box (TRUNKS in harness_v3.py); each "
                    "breakout a run along the car's axes to its part; thickness from the conductors in it "
                    "(AWG_OD, confirm)"})

    # ---- each wire along its item's centreline, at its own place in the bundle
    groups = {}
    for w, start, lg, targets, ends, root in raw:
        lg = lg if lg in TRUNKS else "L3"
        tl = targets if isinstance(targets, list) else [targets]
        groups.setdefault((lg, tl[0] if tl else "far:%s" % lg), []).append(w["id"])
    per_leg = {}
    for (lg, t) in groups:
        per_leg.setdefault(lg, []).append(t)
    wires = []
    for w, start, lg, targets, ends, root in raw:
        lg = lg if lg in TRUNKS else "L3"
        tl = targets if isinstance(targets, list) else [targets]
        if not tl:
            tl = ["far:%s" % lg]
        main = tl[0]
        cl, tend = centre.get((lg, main), ([], 0))
        if not cl:
            continue
        g = per_leg[lg].index(main)
        trunk_r = max(3.0, next((l["radius_mm"] for l in legs if l["id"] == lg), 6.0) - 2.0)
        grp = slot_at(g, len(per_leg[lg]), trunk_r * 0.75)
        members = groups[(lg, main)]
        own = slot_at(members.index(w["id"]), len(members), max(0.0, bundle_r([w["awg"]] * len(members)) - w["radius_mm"]))
        body = offset_path(cl, (grp, own), tend)
        if start is not None:                # from a box: cavity face, its rear, then into the trunk
            path = [start[0], start[1]] + ortho(start[1], body[0])[1:-1] + body
        elif root is not None:               # a far housing or a drop fed from the drops gland
            gstart = world(root, (0.0, 14.0, 0.0))
            path = [gstart] + ortho(gstart, body[0])[1:-1] + body
        else:
            path = body
        if ends is not None:                 # into a far plug's cavity
            path = path + [ends[0], ends[1]]
        if start is None and root is not None and ends is not None and w["from"]["part"] == "%s:plug" % w["housing"] \
                and parts[w["housing"] + ":plug"].get("parent") is None:
            # a far housing's conductor: its own cavity is its far end; the box end is the gland
            w["to"], w["from"] = w["from"], {"part": root, "label": "the FRB (hard-wired)"}
        elif "to" not in w:
            w["to"] = {"part": main if not main.startswith("far:") else None,
                       "label": (parts[main]["name"] if main in parts else
                                 "where its lands_on says (no part drawn): %s" % (w["lands_on"][:120] or "-"))}
        if start is None and root is None and ends is not None:
            w["to"] = {"part": w["from"]["part"], "label": w["from"]["label"]}
            w["from"] = {"part": None, "label": "its leg's root (%s)" % LEG_ROOT[lg][0]}
        w["leg"] = lg
        w["path"] = [_p(q) for q in dedupe(path)]
        # a splice: each further target its own branch from where the bundle reaches the first
        wires.append(w)
        for k, t in enumerate(tl[1:], 2):
            cl2, tend2 = centre.get((lg, t), ([], 0))
            if not cl2:
                continue
            b = dict(w, id="%s-%d" % (w["id"], k), kind="splice",
                     to={"part": t, "label": parts[t]["name"] if t in parts else t},
                     path=[_p(q) for q in dedupe(offset_path(cl2, (grp, own), tend2))])
            wires.append(b)

    # ---- inside the boxes: node_conductors, terminal to terminal (Y93)
    def inside_point(bid, words):
        """The box item a node_conductors end names, and the point on it (box frame)."""
        pid = bid.lower()
        b = bman[bid]
        m = re.search(r"[Rr]eceptacles? ([A-Z0-9-]+) (\d+)", words)
        if m and "%s:receptacle" % m.group(1) in parts and parts["%s:receptacle" % m.group(1)].get("parent") == pid:
            r = parts["%s:receptacle" % m.group(1)]
            e = cman[r["family"]]
            lay = e.get("cavities") or []
            c = int(m.group(2))
            x, z = lay[c - 1] if 0 < c <= len(lay) else (0.0, 0.0)
            v = G._rot([x, e["bbox_mm"][0][1] - 2.0, z], r["place"])
            return _add(v, _v(r["place"])), r["id"]
        for code in re.findall(r"\b([A-Z][A-Z0-9]*-[A-Z0-9-]+)\b", words):
            gid = "%s-%s" % (pid, G._slug(code))
            if gid in parts:
                return _add(_v(parts[gid]["place"]), [0.0, -14.0, 0.0]), gid
        order = []
        for k in re.findall(r"\b(K\d+|F\d+)\b", words):
            order.append(k)
        if re.search(r"PMU pin|\bO\d+\b|PMU stud", words):
            order.append("PMU-24")
        if "GND" in words or "ground" in words.lower() or "star" in words or "bar" in words.lower():
            order += ["GND-BAR", "GND-STAR"]
        if "feed stud" in words or "always-hot bus" in words or "big-fuse bank" in words:
            order.append("FEED-STUD")
        if "mini-blade bank" in words or "bank's" in words:
            order += [f["id"] for f in rec[("02-electrical", "fuses")] if f.get("box") == bid][:1]
        if "wake" in words.lower() or "pull-up" in words or "TVS" in words or "diode" in words.lower() or "board" in words.lower():
            order += ["BOARD", "WAKE"]
        for k in order:
            if k == "PMU-24":                # outside the box since D-674: its lead's gland
                gp = next((q for q in b["ports"] if q["code"] == "PMU-LEAD"), None)
                if gp:
                    return [gp["place"][0] + 25.0, gp["place"][1], gp["place"][2]], "%s-pmu-lead" % pid
            for it in b["items"]:
                if it["id"] == k:
                    return [it["place"][0] + it["size_mm"][0] * 0.0, it["place"][1], it["top"]], \
                        "%s-%s" % (pid, G._slug(k))
            # a fuse or relay inside a drawn block (the RTMR blocks name what they hold)
            for it in b["items"]:
                if re.search(r"\b%s\b" % re.escape(k), it["name"] or "") and it["id"] != k:
                    return [it["place"][0], it["place"][1], it["top"]], "%s-%s" % (pid, G._slug(it["id"]))
        return None, None

    for nc in rec[("02-electrical", "node_conductors")]:
        # the FRB's inside connections are its board's copper (Y127, Y130) - drawn by the board, not as loose wires;
        # the rest are runs set aside for the harness (D-727, D-764)
        continue
        a, pa = inside_point("FRB", nc.get("src") or "")
        b, pb = inside_point("FRB", nc.get("dst") or "")
        if a is None or b is None:
            continue
        lift = 8.0 + (int(re.sub(r"\D", "", nc["id"]) or 0) % 7) * 3.0
        a2, b2 = [a[0], a[1], max(a[2], 30.0) + lift], [b[0], b[1], max(b[2], 30.0) + lift]
        path = fillet(dedupe([a, a2] + ortho(a2, b2)[1:-1] + [b2, b]), 6.0)
        aw = (nc.get("awg") or "16").split("/")[0].strip()
        wires.append({"id": nc["id"], "kind": "inside", "parent": "frb", "circuit": "%s -> %s" % (
            nc.get("src") or "", nc.get("dst") or ""), "housing": "", "cav": 0, "awg": nc.get("awg") or "",
            "colour": nc.get("colour") or "", "state": "LIVE", "lands_on": nc.get("dst") or "",
            "src": nc.get("src") or "", "hex": colour_hex(nc.get("colour")),
            "radius_mm": round(awg_od(aw) / 2.0, 2), "leg": "", "resolved": "node_conductors %s" % nc["id"],
            "from": {"part": pa, "label": nc.get("src") or ""}, "to": {"part": pb, "label": nc.get("dst") or ""},
            "path": [_p(q) for q in path]})

    # ---- the PMU's and the ECU's leads into the box (D-674): each pin its own conductor
    def lead(unit_pt, gid, rows, prefix, label):
        if gid not in parts:                        # no leads into the FRB: the modules stand apart (D-731)
            return
        g = world(gid, (0.0, 0.0, 0.0))
        n = len(rows)
        for k, r in enumerate(rows):
            a, b = slot_at(k, n, 9.0)
            s0 = _add(unit_pt, [0.0, a, b])
            path = fillet(dedupe([s0] + ortho(s0, g)[1:-1] + [_add(g, [0.0, a * 0.5, b * 0.5])]), 10.0)
            wires.append({"id": "%s-%s" % (prefix, r["pin"]), "kind": "lead", "parent": None,
                          "circuit": r["circuit"], "housing": prefix, "cav": 0, "awg": r["awg"],
                          "colour": r["colour"], "state": "LIVE", "lands_on": r["to"], "src": label,
                          "hex": colour_hex(r["colour"]), "radius_mm": round(awg_od(r["awg"]) / 2.0, 2),
                          "leg": "", "resolved": "%s's own lead, hard-wired inside the box (D-674)" % label,
                          "from": {"part": unit_pt and r["unit"], "label": "%s pin %s" % (label, r["pin"])},
                          "to": {"part": gid, "label": "to the harness: %s" % (r["to"] or "-")},
                          "path": [_p(q) for q in path]})
    cb = metas["pmu"].get("connector_box") or [lo, hi]
    pmu_face = world("pmu", (cb[0][0] - 6.0, (cb[0][1] + cb[1][1]) / 2.0, (cb[0][2] + cb[1][2]) / 2.0))
    prow = [{"pin": r["pin"], "circuit": ("%s %s" % (r.get("name") or "", r.get("circuit") or "")).strip(),
             "awg": r.get("awg") or "16", "colour": r.get("colour") or "", "to": r.get("goes_to_fixed") or "",
             "unit": "pmu"} for r in rec[("02-electrical", "pins")]
            if (r.get("state") or "") == "LIVE" and (r.get("pin") or "").isdigit()]
    lead(pmu_face, "frb-pmu-lead", prow, "PMU", "PMU-24")
    ep = world("emu-black", (54.0, 0.0, 16.0))         # the generic case's plug face (+x), 91 x 150 x 32
    erow = [{"pin": "%s%s" % ("B" if r["connector"].startswith("black") else "G", r["pin"]),
             "circuit": "%s - %s" % (r.get("function") or "", r.get("use") or ""), "awg": "20", "colour": "GRY",
             "to": r.get("device") or "", "unit": "emu-black"} for r in rec[("01-engine", "ecu_pins")]
            if (r.get("use") or "").strip() and (r.get("wave") or "") in ("W1", "W2")]
    lead(ep, "frb-ecu-lead", erow, "ECU", "EMU Black")

    # ---- the heavy cables (02-electrical cables): bolted end to bolted end
    box_pid = {b["id"]: b["part"] for b in boxes_out}

    def cable_end(e):
        kind, ref = e
        if kind == "at":
            return list(ref), None, None
        if kind == "dev":
            pid = (dev_by_key.get(ref) or [None])[0]
            return (dev_point(pid), pid, None) if pid else (None, None, None)
        if kind == "part":
            return (dev_point(ref), ref, None) if ref in parts else (None, None, None)
        bpid = box_pid[kind]
        iid = "%s-%s" % (bpid, G._slug(ref))
        if iid not in parts:
            return None, None, None
        sz = parts[iid]["size_mm"]
        local = _add(_v(parts[iid]["place"]), [0.0, 0.0, 0.8 * (sz.get("z") or 20.0)])
        return world(iid, (0.0, 0.0, 0.8 * (sz.get("z") or 20.0))), iid, (bpid, local)

    for cr in rec[("02-electrical", "cables")]:
        ends = CABLE_ENDS.get(cr["id"])
        if not ends:
            continue
        a, pa, la = cable_end(ends[0])
        b, pb2, lb = cable_end(ends[1])
        if a is None or b is None:
            continue
        od = CABLE_OD.get((cr.get("awg") or "").strip(), 8.0)
        inside = la and lb and la[0] == lb[0]
        if inside:                          # within one box: in its frame, lifted over its parts
            A, B = la[1], lb[1]
            top = max(A[2], B[2]) + 15.0
            pts = [A, [A[0], A[1], top], [B[0], B[1], top], B]
            parent = la[0]
        else:
            pts = [a] + [list(v) for v in ends[2]] + [b]
            parent = None
        path = [pts[0]]
        for q in pts[1:]:
            path += ortho(path[-1], q)[1:]
        wires.append({"id": cr["id"], "kind": "cable", "parent": parent, "circuit": cr.get("run") or "",
                      "housing": "", "cav": 0, "awg": cr.get("awg") or "", "colour": cr.get("colour") or "",
                      "state": "LIVE", "lands_on": "", "src": "02-electrical cables %s" % cr["id"],
                      "hex": colour_hex(cr.get("colour")), "radius_mm": od / 2.0, "leg": "",
                      "resolved": "the cable's run (cables %s); its length %s ft is the record's, confirm" % (
                          cr["id"], cr.get("ft") or "not set"),
                      "from": {"part": pa, "label": (cr.get("run") or "").split("->")[0].strip()},
                      "to": {"part": pb2, "label": (cr.get("run") or "").split("->")[-1].strip()},
                      "path": [_p(q) for q in fillet(dedupe(path), 30.0)]})

    # ---- each wire's drawn length (Y178): a car-frame path is the run as drawn; the heavy cables' against
    #      cables.ft, the difference said until the routes are measured (R11)
    cab_ft = {cr["id"]: cr.get("ft") for cr in rec[("02-electrical", "cables")]}
    off = []
    for w in wires:
        pts = [[q["x"], q["y"], q["z"]] for q in w.get("path") or []]
        w["length_mm"] = round(sum(_dist(pts[j], pts[j + 1]) for j in range(len(pts) - 1)), 1)
        if w["kind"] == "cable" and not w.get("parent"):
            ft = _num(cab_ft.get(w["id"]))
            if ft and w["length_mm"]:
                drawn = w["length_mm"] / 304.8
                if abs(drawn - ft) > 0.25 * ft:
                    off.append("%s %.1f ft drawn, %.1f ft in cables" % (w["id"], drawn, ft))
    if off:
        notes.append("The heavy cables drawn longer or shorter than cables.ft by over a quarter (both judgement "
                     "until the routes are measured, R11): " + "; ".join(off) + ".")

    order = [p["id"] for p in scene["parts"] if p["id"] in parts]
    rest = [k for k in parts if k not in order]
    scene["parts"] = [parts[k] for k in order + rest]
    scene["links"] = []
    scene["version"] = 3
    scene["legs"] = legs
    scene["wires"] = wires
    scene["boxes"] = boxes_out
    scene["unplaced"] = unplaced
    scene["manifests"] = {"connectors": "connectors/manifest.json", "devices": "devices/manifest.json",
                          "boxes": "boxes/manifest.json"}
    ends = sum(1 for w in wires if w["kind"] == "harness" and not (w.get("to") or {}).get("part"))
    notes += [
        "Version 3 (D-672): every conductor drawn - each LIVE and CAPPED cavity and the doors' reserved "
        "ones - from its cavity along its leg to the part its lands_on names, in its colour and at its "
        "gauge; %d of them name no part the scene draws and end at their leg's far point, said so on "
        "the wire." % ends,
        "The boxes - the FRB, the Power Box and the jump box - are each drawn by its CAD pass "
        "(box_cad.py, the box's script): every fuse, relay, post and module the record puts in it, "
        "on its makers' figures where they were read. Their places in the car are judgement until "
        "the fits against his measurements (Y176) - confirm.",
        "The engine leg reaches the BP's devices (01-engine bp_devices) on its envelope at the fit "
        "study's place; the 12A's and the automatic's own are not drawn (01-engine D-671).",
        "Nothing here is measured (R11): every place, trunk and breakout is a judgement, and a wire's "
        "path is where it is meant to run, not its measured length.",
    ]
