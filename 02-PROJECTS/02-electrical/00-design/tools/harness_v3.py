"""The scene at version 3 (02-electrical D-672, work rows Y77, Y91, Y92, Y93): the harness wire by
wire. export_glb.py's assemble() builds the units and their boards (version 1); this adds the
boxes (the FRB, the Power Box, the jump box, the Engine Bulkhead) and the PMU-24 and EMU Black behind the glovebox, places every housing's two halves, the devices (the BP's on
its envelope), the legs as taped bundles, and then traces every conductor - each LIVE and CAPPED
cavity, and the doors' reserved ones - from its cavity, along its leg's trunk and breakout, to the
part it lands on; and inside each box, each node_conductors row from its terminal to its terminal.

Owns no fact. Reads, through export_glb.read_record (rx7.py export): 02-electrical housings,
cavities, routes, devices, boxes, node_conductors; 01-engine bp_devices; 00-CAR zones. Reads the
builders' manifests (connectors, devices, boxes). Every place and path is a judgement (TOP_BOX,
TREE, ENGINE, SPOTS, BP_SPOTS below and export_glb.py's), confirm until the car is measured (R11); a
conductor's far end is read from its cavity's `lands_on` words (resolve(), the rules in its
docstring) and, where the words name no part, it ends at the trunk's tail and says so. Since D-812
the harness is one wrap with a connector pair at every end: each conductor's path runs through the
wrap, and only its `tails` - the loose stretch at each end into its connector's harness half - are
drawn as wire.

The scene's new fields (00-design README §13, version 3):
  boxes   [{id, part, name, holds, joins, where, items: [part ids], ports: [codes]}]
  wires   [{id, circuit, housing, cav, awg, colour, state, leg, parent, path, tails, radius_mm,
            from, to, lands_on, src, resolved, kind, route}]  - `parent` null: the path is in the car's
            frame; a box's id: in that box's frame (its own wiring); `route` the routes id the
            conductor's row carries, blank where none (its drawn length is held to the route's
            figure in the scene's notes, Y178)
"""
import json
import math
import os
import re
import sys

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
    "JMP": ((370.0, -638.0, 640.0), 0.0,
            "the passenger side of the firewall's bay face (00-CAR PT756's upright part at y -640), its two studs "
            "through it, its doubler's normal forward (boxes JMP, D-824 - the spot a look at the car, Y156)", -90.0),
    "BHD": ((190.0, -638.0, 640.0), 0.0,
            "the firewall's bay face inboard of the jump box, clear of it: the engine leg's DRB flange over its own "
            "cutout, its plug forward into the bay (boxes BHD, D-824 - the spot a look at the car, Y156)", -90.0),
}
UNIT_BOX = {"CU": "control-unit", "DU": "display-unit", "CUR": "cur"}

# The heavy cables (02-electrical cables): each from its part to its part, by way of points along
# the underbody (judgement, R11). ("box id", "item") a part inside a box; ("dev", key) a device;
# ("part", id) a scene part; ("at", (x, y, z)) a point. Inside one box: drawn in its frame.
CABLE_OD = {"1/0": 12.5, "2": 9.0, "4": 7.5, "6": 6.0, "10": 3.6}
CABLE_ENDS = {
    # C12, C13, C14 and C05 (the body bond through its floor, D-801): inside the Power Box, drawn by its own script; C01 gone (D-796)
    "C03": (("JMP", "CABIN-POS"), ("FRB", "POST-C03"), []),   # the 2151's 80 A branch on the + stud's cabin end (D-796, D-824)
    "C04": (("PWR", "POST-C04"), ("JMP", "CABIN-POS"),
            [(660, -2400, 185), (660, -900, 160), (360, -720, 480)]),                        # the passenger side, not the tunnel (D-792); onto the + stud's cabin end (D-824)
    "C06": (("at", (-110.0, -150.0, 300.0)), ("at", (-300.0, -300.0, 250.0)), []),
    "C07": (("dev", "01-engine:DV16"), ("JMP", "F18"), []),   # onto F18's 5191 on the + stud's bay end (D-824)
    "C09": (("BHD", "DRB-PLUG"), ("dev", "01-engine:DV17"), []),  # O15's S wire on DP-BHD 48, the bay side (D-815, D-824)
    "C10": (("JMP", "CABIN-POS"), ("part", "pmu"), []),   # the 2151's 150 A branch beside C03 (D-798)
    "C11": (("PWR", "POST-C11"), ("JMP", "CABIN-NEG"),
            [(645, -2400, 170), (645, -900, 145), (320, -720, 470)]),
    "C15": (("JMP", "BAY-POS"), ("dev", "01-engine:DV17"), []),
    "C17": (("JMP", "BAY-NEG"), ("at", (160.0, -420.0, 330.0)), []),   # the block's boss by the starter (D-795) - a judgement
    "C16": (("FRB", "POST-C16"), ("JMP", "CABIN-NEG"), []),   # the FRB's ground to the jump box's - stud (D-796, D-824)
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

# ------------------------------------------------------------- the one harness (D-812, judgement) ---
# ONE wrap in one colour: a trunk down the passenger side (+x) from the nose to the tail, and the
# crossings toward the driver's side - across the nose behind the bumper, behind the dash, under the floor
# carpet, behind the seats and across the tail - each a sub that leaves the trunk (or an earlier sub) at
# (poly, vertex). The front runs inside the passenger front fender above the wheel, never through the bay;
# only the engine leg enters the bay, from the Engine Bulkhead (D-824): ENGINE is its own wrap past that
# pair. Car frame, mm (+x the passenger side, +y the nose, z up); nothing measured (R11).
TREE = {
    "main": [(600, 880, 430),      # 0 the nose, the passenger corner behind the bumper
             (720, 560, 720),      # 1 up behind the headlight into the fender, above the wheel
             (720, -560, 720),     # 2 the fender's rear, at the cowl side
             (720, -740, 720),     # 3 through the passenger kick panel's top into the cabin
             (720, -780, 300),     # 4 down the kick panel to the sill
             (700, -1150, 260),    # 5 along the passenger sill under its trim
             (700, -1750, 260),    # 6
             (700, -2150, 260),    # 7 the sill's end
             (700, -2250, 480),    # 8 up into the passenger cargo bin, past the Power Box
             (700, -2950, 520),    # 9
             (650, -3150, 600)],   # 10 the tail, the passenger corner
    "subs": [((0, 0), [(-600, 880, 430)]),                                   # 1 across the nose, hidden
             ((0, 3), [(420, -880, 700), (-640, -880, 700)]),                # 2 behind the dash rail
             ((2, 2), [(-720, -800, 560), (-780, -880, 520)]),               # 3 the driver's door boot
             ((0, 4), [(790, -860, 520)]),                                   # 4 the passenger door boot
             ((0, 5), [(-640, -1150, 220)]),                                 # 5 under the carpet, the seats and the tunnel
             ((0, 7), [(0, -2150, 230), (0, -2700, 260)]),                   # 6 under the carpet to the tank
             ((0, 8), [(-650, -2250, 480)]),                                 # 7 behind the seats, the driver's cargo bin
             ((0, 10), [(-650, -3150, 600)]),                                # 8 across the tail panel
             ((0, 8), [(720, -2300, 1000), (350, -2240, 1140), (0, -2600, 1060), (0, -2900, 1020)])],   # 9 up the C-pillar, the roof rail, the hatch
}
ENGINE = {
    "main": [(330, -560, 700), (250, -560, 800), (0, -560, 800), (-330, -560, 780)],
    "subs": [((0, 1), [(200, -420, 820), (200, 60, 800), (200, 300, 700)]),     # the intake side to the front
             ((0, 3), [(-450, -320, 720), (-450, 300, 650)]),                    # the exhaust side
             ((0, 2), [(-150, -560, 260), (-150, -1250, 230)])],                 # down behind the block to the gearbox
}
TAIL = 100.0            # mm of loose coloured wire from the wrap's end into each harness-owned half (D-812)
HARNESS = ("H", "The harness - one wrap (D-812)")
# what a box's own items answer to: the box's port, the half the harness owns there
BOX_PORT = {"frb": "DP-FRB:plug", "pwr": "L4-AMP:plug", "bhd": "DP-BHD:receptacle"}   # the jump box has no port: its studs are ends
UNIT_PORT = {"control-unit": ["DP-DCU-A:plug", "DP-DCU-B:plug"], "display-unit": ["DP-ICU-B:plug", "DP-ICU-C:plug"],
             "cur": ["DP-CUR:plug"], "pmu": ["PMU-H:plug"], "emu-black": ["ECU-H:plug"]}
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

    def harness_half(q):
        """A plug is the harness's half, not its box's or unit's (D-813): out of their family, in the car's frame -
        where nothing above it is turned (else it stays in its parent's frame)."""
        chain, pp = [], q.get("parent")
        while pp:
            if pp not in parts:
                return q
            chain.append(parts[pp])
            pp = parts[pp].get("parent")
        if any(any(c["place"].get(k) for k in ("rx", "ry", "rz")) for c in chain):
            return q
        pl = dict(q["place"])
        for c in chain:
            for k in ("x", "y", "z"):
                pl[k] = round(pl[k] + c["place"][k], 2)
        q["place"], q["parent"] = pl, None
        q["place_note"] = q.get("place_note", "") + " - the harness's half (D-813)"
        return q

    # ---- the boxes: the enclosure, its insides, its ports
    boxes_out = []
    for bid, spec in TOP_BOX.items():
        at, rz, why = spec[:3]
        rx = spec[3] if len(spec) > 3 else 0.0     # a box stood up off the floor (the jump box and the Engine Bulkhead on the firewall)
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
                    if half == "plug" and not any(parts[pid]["place"][k] for k in ("rx", "ry", "rz")):
                        # the plug is the harness's half, not the box's (D-812): out of the box, in the car's frame
                        pl0 = parts[pid]["place"]
                        q["place"] = dict(q["place"], x=round(q["place"]["x"] + pl0["x"], 2),
                                          y=round(q["place"]["y"] + pl0["y"], 2), z=round(q["place"]["z"] + pl0["z"], 2))
                        q["parent"] = None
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
            new += [r, harness_half(p)]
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
            new.append(harness_half(G._conn_part(code, "plug", h["leg_side"], cman, G._mated(pl), uid, "mock-up report",
                                                 h.get("leg", ""), cavs, "mated at the unit's rear face")))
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
            if c != h["code"] and "%s:plug" % c in parts and by_code[c].get("box") not in ("FRB", "PWR", "JMP", "BHD"):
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

    # ---- the PMU-24's and the EMU Black's own plugs: the harness's halves at their faces (D-812) - their
    #      makers' connectors, drawn as stand-ins of 24 ways until they are read
    def face_pair(code, at, turn, note):
        r = G._place(*at, rz=turn)
        new_p = [G._conn_part(code, "receptacle", "DRC14-24PA", cman, r, None, "provisional", "", [],
                              "the unit's own receptacle - %s (a stand-in of its maker's)" % note),
                 G._conn_part(code, "plug", "DRC16-24SA", cman, G._mated(r), None, "provisional", "", [],
                              "the harness's half, mated - %s (a stand-in)" % note)]
        for q in new_p:
            parts[q["id"]] = q

    def facing(d):
        """The turn about z that points a plug's wire side (its local -y) along d (x, y)."""
        return math.degrees(math.atan2(-d[0], d[1])) + 180.0

    cbx = metas["pmu"].get("connector_box") or [lo, hi]
    face_pair("PMU-H", world("pmu", (cbx[0][0] - 30.0, (cbx[0][1] + cbx[1][1]) / 2.0, (cbx[0][2] + cbx[1][2]) / 2.0)),
              facing((-1.0, 0.0)) - 180.0, "the PMU-24's connectors")
    face_pair("ECU-H", world("emu-black", (80.0, 0.0, 16.0)), facing((1.0, 0.0)) - 180.0, "the EMU Black's connectors")

    # ---- every conductor's two ends (D-812): where it starts - the harness's half at a box, a unit or a
    #      connector pair - and the parts it reaches, each through the harness's half at that part
    def src_port(words):
        """The harness's half a run starts at, from its source's words."""
        w = words or ""
        if re.search(r"\bEMU\b|\bECU\b", w):
            return "ECU-H:plug"
        if re.search(r"PMU|\b[OA]\d+\b|WAKE", w):
            return "PMU-H:plug"
        if re.search(r"amplifier|upmix|\bamp\b", w, re.I):
            return "L4-AMP:plug"
        return "DP-FRB:plug"

    # the engine leg's DRB through the firewall, the Engine Bulkhead (D-824): its receptacle the cabin harness's
    # half, its plug the engine leg's
    JMP_CAB, JMP_BAY = "DP-BHD:receptacle", "DP-BHD:plug"
    BOX_PORT["bhd"] = JMP_CAB
    # words a run uses for a device without naming it: the beams are the headlamps' (DV10)
    SAYS = [(re.compile(r"high beam|low beam|HEAD_(?:LOW|HIGH)|lamp plug, terminal R[LY]", re.I), "DV10")]

    def said(*words):
        text = " ".join(x or "" for x in words)
        return [pid for rx_, key in SAYS if rx_.search(text) for pid in dev_by_key.get(key, [])]

    jobs = []          # {"w", "src" (part id), "cav", "targets": [part ids]}
    covered = set()
    for h in housings:
        code = h["code"]
        drb = bool(parts.get("%s:plug" % code, {}).get("drawn_by")) or (code == "DP-BHD" and JMP_BAY in parts)
        start = JMP_BAY if code == "DP-BHD" else "%s:plug" % code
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
            if drb:                       # a box's DRB: the run starts at the harness's half there
                targets, how = resolve(h, cv) if code == "DP-BHD" else run_targets(cv)
                targets = list(dict.fromkeys(targets + said(cv.get("lands_on"), cv.get("circuit"))))
                if code != "DP-BHD" and "DP-BHD" in (cv.get("lands_on") or ""):
                    targets = [JMP_CAB]
                    how = "to the engine leg's DRB, the Engine Bulkhead (D-824)"
                w["resolved"] = how
                w["from"] = {"part": start, "label": "%s cavity %d" % (code, cav)}
                jobs.append({"w": w, "src": start, "cav": cav, "targets": targets, "cv": cv})
                continue
            if h.get("box") or h.get("leg") == "Drop":
                continue                  # a unit's own plug: reached by the runs that end at it
            # a far housing: its run starts at the harness's half its source names
            w["resolved"] = "a far housing's run, from %s (its src)" % (cv.get("src") or "the FRB")
            w["from"] = {"part": src_port(cv.get("src")), "label": cv.get("src") or "the FRB"}
            jobs.append({"w": w, "src": src_port(cv.get("src")), "cav": cav, "targets": ["%s:plug" % code],
                         "far_housing": code})

    if "pmu" in parts:
        # the units' own leads (node_conductors PMU-LEAD, HARNESS; ECU-LEAD since D-818 / Y178 part 8): each from the
        # harness's half at its unit's plug to what its words name
        PMU_P, ECU_P = "PMU-H:plug", "ECU-H:plug"
        leads = [(n["id"], n.get("src") or "", n.get("dst") or "", n.get("awg") or "", (n.get("colour") or "").split(" ")[0],
                  PMU_P, "the PMU-24's plug", "pmu")
                 for n in rec[("02-electrical", "node_conductors")] if (n.get("box") or "") in ("PMU-LEAD", "HARNESS")]
        leads += [("PMU-%s" % p["pin"], "PMU pin %s (%s)" % (p["pin"], p.get("ch")), p.get("goes_to_fixed") or "",
                   p.get("awg") or "", p.get("colour") or "", PMU_P, "the PMU-24's plug", "pmu")
                  for p in rec[("02-electrical", "pins")] if re.search(r"\(was ", p.get("goes_to_fixed") or "")]
        if ECU_P in parts:
            leads += [(n["id"], n.get("src") or "", n.get("dst") or "", n.get("awg") or "", (n.get("colour") or "").split(" ")[0],
                       ECU_P, "the EMU Black's plug", "emu-black")
                      for n in rec[("02-electrical", "node_conductors")] if (n.get("box") or "") == "ECU-LEAD"]
        own_words = {"emu-black": re.compile(r"(?:the )?EMU Black(?:'s)?|\bECU(?:'s)?\b")}   # a lead's own unit, named in its words, is never its far end
        for k, (nid, src, dst, awg, col, port, plabel, own) in enumerate(leads):
            rx_own = own_words.get(own)
            cv = {"lands_on": rx_own.sub("", dst) if rx_own else dst, "circuit": rx_own.sub("", src) if rx_own else src,
                  "src": rx_own.sub("", src) if rx_own else src, "route": (re.search(r"\broute (RT\d+)", dst) or [None, ""])[1]}
            targets, how = run_targets(cv)
            targets = [t for t in targets if t != own] + said(dst, src)
            if re.search(r"jump box'?s? (?:-|negative|minus) (?:bar|post|stud)", dst) and "CABIN-NEG" in box_item:
                targets, how = [box_item["CABIN-NEG"]], "the jump box's - stud, named in its words"   # the EMU's power grounds (N133)
            elif "DP-BHD" in dst or "DP-BHD" in src:
                targets, how = [JMP_CAB], "to the engine leg's DRB, the Engine Bulkhead (D-824)"
            if os.environ.get("H3_DEBUG"):
                print("lead %s: targets %s - %s" % (nid, targets, how), file=sys.stderr)
            if not targets and "Spare" not in src:
                continue
            w = {"id": nid, "circuit": src, "housing": "", "cav": 0, "awg": _gauge_txt(awg), "colour": col,
                 "state": "CAPPED" if "Spare" in src else "LIVE", "lands_on": dst, "src": src,
                 "hex": colour_hex(col), "radius_mm": round(awg_od(_gauge_txt(awg)) / 2.0, 2), "parent": None,
                 "kind": "harness", "resolved": how, "from": {"part": port, "label": "%s on %s" % (nid, plabel)}}
            jobs.append({"w": w, "src": port, "cav": k + 1, "targets": targets, "cv": cv})

    # a far housing's own cavities duplicate a run that already ends at it: drawn once
    reach = set()
    for j in jobs:
        if "far_housing" not in j:
            reach.update(j["targets"])
    jobs = [j for j in jobs if "far_housing" not in j or "%s:plug" % j["far_housing"] not in reach]

    # what each target answers to: a box's item -> the box's port; a unit -> its plug; a device that has a
    # housing beside it -> that housing's plug; any other device -> its own pair, made below
    dev_housing = {pid: code for code, (_pt, pid) in beside.items()}

    def answer(t, src):
        if t in parts and parts[t].get("parent") in BOX_PORT and parts[t].get("kind") == "module":
            t = BOX_PORT[parts[t]["parent"]]
        if t in UNIT_PORT:
            t = next((u for u in UNIT_PORT[t] if u in parts), None)
        if t in dev_housing and "%s:plug" % dev_housing[t] in parts:
            t = "%s:plug" % dev_housing[t]
        if t is None or t == src or t not in parts and not t.startswith("dev-"):
            return None
        return t

    def by_words(cv, src):
        """A run whose named parts all fold back into its own box: the device its words name, else the unit,
        else - from the cabin - the engine leg's DRB for an engine part."""
        text = " %s %s " % (cv.get("lands_on") or "", cv.get("circuit") or "")
        low = text.lower()
        for ph, key in names:
            if re.search(r"(?<![a-z])%s" % re.escape(ph), low) and dev_by_key.get(key):
                return list(dev_by_key[key])
        for ph, pid in (("the CU's", "control-unit"), ("the DU's", "display-unit"), ("the CUR's", "cur")):
            if ph.lower() in low and pid in parts:
                return [pid]
        if src != JMP_BAY and re.search(r"\bBP\b|bp_devices|5-speed|starter|alternator|in the bay|engine leg", text):
            return [JMP_CAB]
        if re.search(r"PMU-24|\bPMU\b", text) and src != "PMU-H:plug":
            return ["pmu"]
        return []

    for j in jobs:
        got = [a for a in dict.fromkeys(answer(t, j["src"]) for t in j["targets"]) if a]
        if not got and j.get("cv"):
            got = [a for a in dict.fromkeys(answer(t, j["src"]) for t in by_words(j["cv"], j["src"])) if a]
            if got:
                j["w"]["resolved"] = "by the words of its run (its named parts fold into its own box)"
        j["targets"] = got

    # ---- the trees: the cabin's one wrap (TREE) and the engine leg's past the DRB (ENGINE)
    def squared(spec):
        polys = [[list(q) for q in spec["main"]]]
        parent = [None]
        for (pk, at), pts in spec["subs"]:
            polys.append([list(polys[pk][at])] + [list(q) for q in pts])
            parent.append((pk, at))
        sq, smap = [], []
        for poly in polys:
            o, m = [list(poly[0])], {0: 0}
            for j in range(1, len(poly)):
                o += ortho(poly[j - 1], poly[j])[1:]
                m[j] = len(o) - 1
            sq.append(o)
            smap.append(m)
        return sq, [None] + [(pk, smap[pk][pat]) for (pk, pat) in parent[1:]]

    trees = {"cab": squared(TREE), "eng": squared(ENGINE)}

    def engine_dev(pid):
        """A device in the bay: the BP's own, or one on an engine-leg route (the brake-fluid switch, RT26)."""
        key = dev_parts.get(pid, [""])[0]
        rt = (devrows.get(key, {}).get("route") or "").strip()
        return key.startswith("01-engine:") or (routes.get(rt, {}).get("leg") or "").startswith("L1")

    def side_of(t):
        """Which tree a part is reached on: the engine leg's for the BP's devices and the DRB's bay half."""
        if t == JMP_BAY:
            return "eng"
        if t.startswith("dev-"):
            return "eng" if engine_dev(t) else "cab"
        if t.startswith("FP-") and t.endswith(":plug"):
            return pair_side.get(t[:-5], "cab")
        return "cab"

    def nearest(tree, pt):
        sq = trees[tree][0]
        best = None
        for k, poly in enumerate(sq):
            for j in range(len(poly) - 1):
                a, b = poly[j], poly[j + 1]
                d = _sub(b, a)
                dd = _dot(d, d)
                u = 0.0 if dd == 0 else max(0.0, min(1.0, _dot(_sub(pt, a), d) / dd))
                q = _add(a, _mul(d, u))
                c = sum(abs(pt[x] - q[x]) for x in range(3))
                if best is None or c < best[0] - 1e-6:
                    best = (c, k, j, u, q)
        return best

    # a device's own pair: the part's half on it, the harness's half mated, its ways from the conductors
    # that reach it - a retained factory part's plug reused from the old harness (D-812), drawn as a
    # stand-in of its ways
    WAYS = [2, 4, 6, 8, 12]
    need = {}
    for j in jobs:
        for t in j["targets"]:
            if t.startswith("dev-"):
                need[t] = need.get(t, 0) + 1
    pair_side = {}
    for pid, n in need.items():
        ways = next((x for x in WAYS if x >= n), 12)
        code = "FP-%s" % pid[4:]
        d0 = dev_point(pid)
        tree = "eng" if engine_dev(pid) else "cab"
        org = parts[pid].get("origin") or ""
        sz = parts[pid].get("size_mm") or {}
        back = None                    # a lamp or a gauge plugs in at its back, never at its lens (D-812)
        if "lens at +y" in org:
            back = (0.0, -(sz.get("y") or 40.0) / 2.0 - 25.0, (sz.get("z") or 40.0) / 2.0)
        elif re.search(r"z=0 the (back|can's back)", org):
            back = (0.0, 0.0, -25.0)
        if back is not None:
            at = world(pid, back)
            mid = world(pid, (0.0, 0.0, (sz.get("z") or 40.0) / 2.0) if "lens at +y" in org else (0.0, 0.0, 30.0))
            dxy = _sub(at, mid)
            if math.hypot(dxy[0], dxy[1]) < 1.0:          # straight down or up: away toward the harness instead
                dxy = _sub(nearest(tree, at)[4], at)
        else:
            q = nearest(tree, d0)[4]
            dxy = _sub(q, d0)
        ln = math.hypot(dxy[0], dxy[1]) or 1.0
        if back is None:
            at = _add(d0, [dxy[0] / ln * 45.0, dxy[1] / ln * 45.0, 0.0])
        r = G._place(*at, rz=facing((dxy[0] / ln, dxy[1] / ln)) - 180.0)
        name = parts[pid]["name"]
        for qp in (G._conn_part(code, "receptacle", "DT04-%dP" % ways, cman, r, None, "provisional", "", [],
                                "%s's own plug (a stand-in of %d ways)" % (name, ways)),
                   G._conn_part(code, "plug", "DT06-%dS" % ways, cman, G._mated(r), None, "provisional", "", [],
                                "the harness's half for %s - the factory mating plug reused from the old harness, "
                                "or the part's own pick (D-812); a stand-in of %d ways" % (name, ways))):
            parts[qp["id"]] = qp
        pair_side[code] = tree
    for j in jobs:
        j["targets"] = [("FP-%s:plug" % t[4:]) if t.startswith("dev-") else t for t in j["targets"]]

    # each end's point: the rear of its cavity on the harness's half
    def end_pt(t, k):
        p = parts.get(t)
        if p is None:
            return None
        e = cman.get(p.get("family") or "")
        if e is None:                         # a box's drawn DRB: its cavities spread over its face
            a, b = slot_at(k, 102, 22.0)
            return world(t, (a, -20.0, b))
        lay = e.get("cavities") or []
        x, z = lay[(k - 1) % len(lay)] if lay else (0.0, 0.0)
        y = e["bbox_mm"][0][1] - 6.0 if p.get("half") == "plug" else e["bbox_mm"][0][1] - 6.0
        return world(t, (x, y, z))

    def mouth(t):
        """Where the wires leave a harness's half: behind its rear, along its wire side."""
        p = parts[t]
        e = cman.get(p.get("family") or "")
        y0 = e["bbox_mm"][0][1] if e else -20.0
        return world(t, (0.0, y0 - 10.0, 0.0))

    # every end on its tree, as a vertex
    ends = {}
    for j in jobs:
        for t in [j["src"]] + j["targets"]:
            if t in parts and t not in ends:
                ends[t] = side_of(t)
    if JMP_CAB in parts:
        ends.setdefault(JMP_CAB, "cab")
    graph = {}
    for tree, (sq, sub_at) in trees.items():
        att = {t: nearest(tree, mouth(t)) for t, s in ends.items() if s == tree}
        ins = {}
        for t, (c, k, j, u, q) in att.items():
            ins.setdefault((k, j), []).append((u, t, q))
        polys, vmap, at_v = [], [], {}
        for k, poly in enumerate(sq):
            o, m = [], {}
            for j, v in enumerate(poly):
                m[j] = len(o)
                o.append(v)
                for u, t, q in sorted(ins.get((k, j), []), key=lambda r: r[0]):
                    if u <= 1e-6:
                        at_v[t] = (k, len(o) - 1)
                    elif u >= 1 - 1e-6 and j + 1 < len(poly):
                        at_v[t] = (k, ("next", j + 1))
                    else:
                        at_v[t] = (k, len(o))
                        o.append(q)
            polys.append(o)
            vmap.append(m)
        for t, (k, ix) in list(at_v.items()):
            if isinstance(ix, tuple):
                at_v[t] = (k, vmap[k][ix[1]])
        adj = {}

        def link(a, b):
            adj.setdefault(a, set()).add(b)
            adj.setdefault(b, set()).add(a)
        for k, o in enumerate(polys):
            for j in range(len(o) - 1):
                link((k, j), (k, j + 1))
            if k:
                pk, pat = sub_at[k]
                link((k, 0), (pk, vmap[pk][pat]))
        graph[tree] = {"polys": polys, "adj": adj, "at": at_v}

    def tree_path(tree, a, b):
        """The vertices from end a's attach to end b's, along the wrap (a tree: one path)."""
        g = graph[tree]
        s, e = g["at"][a], g["at"][b]
        prev, seen, todo = {s: None}, {s}, [s]
        while todo:
            v = todo.pop(0)
            if v == e:
                break
            for n in g["adj"].get(v, ()):
                if n not in seen:
                    seen.add(n)
                    prev[n] = v
                    todo.append(n)
        out, v = [], e
        while v is not None:
            out.append(v)
            v = prev.get(v)
        return out[::-1]

    def breakout(tree, t):
        """From the trunk to the harness's half: (the wrap's part, the loose part), along the car's axes."""
        g = graph[tree]
        k, ix = g["at"][t]
        a = g["polys"][k][ix]
        full = fillet(ortho(a, mouth(t)), 15.0) + [end_pt(t, 1)]
        return split_at(full, TAIL)

    def split_at(pts, tail):
        """A path cut `tail` mm before its end: (to the cut, from the cut)."""
        run, j = 0.0, len(pts) - 1
        while j > 0:
            seg = _dist(pts[j], pts[j - 1])
            if run + seg >= tail:
                f = (tail - run) / seg if seg else 0.0
                cut = _add(pts[j], _mul(_sub(pts[j - 1], pts[j]), f))
                return pts[:j] + [cut], [cut] + pts[j:]
            run += seg
            j -= 1
        return pts[:1], pts

    # ---- each conductor's path: its harness half, the loose stretch, the wrap, the loose stretch, its far half
    use = {tree: {} for tree in trees}        # edge -> awgs
    at_end = {}                                # end -> awgs (its breakout's thickness)
    wires = []
    tail_end = {"cab": graph["cab"]["polys"][0][-1], "eng": graph["eng"]["polys"][0][-1]}
    for j in jobs:
        w, src = j["w"], j["src"]
        if src not in parts:
            continue
        tree = ends.get(src, "cab")
        # a cabin run that names an engine part reaches it through the Engine Bulkhead (D-824); the engine
        # leg's own runs stay in the bay
        tl = [t if ends.get(t) == tree else (JMP_CAB if tree == "cab" else None) for t in j["targets"]]
        tl = [t for t in dict.fromkeys(tl) if t and t in ends] or [None]
        # a conductor whose words say "on to" is one line through its ends, each further branch leaving the
        # splice at the end before it (D-818: the CAN2 pair through the DU's plug to the CU); every other
        # spliced conductor is a star from its source
        chain = bool(re.search(r"\bon to\b", w.get("lands_on") or ""))
        for n, t in enumerate(tl):
            s = tl[n - 1] if (chain and n and tl[n - 1]) else src
            ww = dict(w) if n == 0 else dict(w, id="%s-%d" % (w["id"], n + 1), kind="splice")
            # the run's route (Y178's check): its row's, else its far device's (devices.route), else the far
            # housing's cavities' - blank where none of them says
            rt_id = ((j.get("cv") or {}).get("route") or "").strip()           # a far housing's job carries no row
            if not rt_id and t:
                if t.startswith("FP-") and t.endswith(":plug"):
                    key = (dev_parts.get("dev-" + t[3:-5]) or (None,))[0]
                    rt_id = ((devrows.get(key) or {}).get("route") or "").strip()
                elif t.endswith(":plug") and t[:-5] in cav_by:
                    rt_id = next((c.get("route") for c in cav_by[t[:-5]] if (c.get("route") or "").strip()), "") or ""
            ww["route"] = rt_id.strip()
            vs = tree_path(tree, s, t) if t else tree_path(tree, s, s)
            for a, b in zip(vs, vs[1:]):
                use[tree].setdefault(tuple(sorted((a, b))), []).append(w["awg"])
            for e in (s, t):
                if e:
                    at_end.setdefault(e, []).append(w["awg"])
            s_wrap, s_loose = breakout(tree, s)
            if s == src:
                spt = end_pt(src, j["cav"])
            else:
                ks = sum(1 for x in jobs if s in x["targets"] and jobs.index(x) <= jobs.index(j))
                spt = end_pt(s, ks)
                ww["from"] = {"part": s, "label": "the splice in the loom at %s, one line on (D-818)" % parts[s]["name"]}
            s_loose = s_loose[:-1] + [spt]
            mid = [graph[tree]["polys"][k][ix] for (k, ix) in vs]
            if t:
                t_wrap, t_loose = breakout(tree, t)
                k2 = sum(1 for x in jobs if t in x["targets"] and jobs.index(x) <= jobs.index(j))
                t_loose = t_loose[:-1] + [end_pt(t, k2)]
                path = s_loose[::-1] + s_wrap[::-1][1:] + mid[1:] + t_wrap[1:] + t_loose[1:]
                ww["tails"] = [[_p(q) for q in s_loose], [_p(q) for q in t_loose]]
                ww["to"] = {"part": t, "label": parts[t]["name"]}
            else:
                path = s_loose[::-1] + s_wrap[::-1][1:] + mid[1:] + [tail_end[tree]]
                ww["tails"] = [[_p(q) for q in s_loose]]
                ww["to"] = {"part": None, "label": "where its lands_on says (no part drawn): %s" % (w["lands_on"][:120] or "-")}
            if n:
                ww["tails"] = ww["tails"][1:]
            ww["leg"] = HARNESS[0] if tree == "cab" else "E"
            ww["path"] = [_p(q) for q in dedupe(path)]
            wires.append(ww)

    # ---- the wrap: the trees' runs a conductor uses, at their thickness, and each end's breakout - the cabin's
    #      one wrap and the engine leg's past the DRB, one tape and one colour (D-812)
    legs = []
    for tree, (lid, lname, root) in (("cab", (HARNESS[0], HARNESS[1], "the passenger-side trunk")),
                                     ("eng", ("E", "The engine leg - the same wrap, past the Engine Bulkhead (D-824)",
                                              "the Engine Bulkhead, bay side"))):
        g = graph[tree]
        runs, branches = [], []
        for k, o in enumerate(g["polys"]):
            for jx in range(len(o) - 1):
                aw = use[tree].get(tuple(sorted(((k, jx), (k, jx + 1)))))
                if aw:
                    runs.append({"path": [_p(o[jx]), _p(o[jx + 1])], "radius_mm": bundle_r(aw), "conductors": len(aw)})
            if k:
                branches.append({"to": "", "kind": "trunk", "path": [_p(q) for q in o], "radius_mm": 3.0, "conductors": 0})
        for t2, aw in at_end.items():
            if ends.get(t2) != tree:
                continue
            wrap, _loose = breakout(tree, t2)
            if len(wrap) >= 2:
                branches.append({"to": t2, "kind": "breakout", "housing": parts[t2].get("housing", ""),
                                 "path": [_p(q) for q in dedupe(wrap)], "radius_mm": bundle_r(aw),
                                 "conductors": len(aw)})
        every = [a2 for v in use[tree].values() for a2 in v]
        legs.append({
            "id": lid, "name": lname, "path": [_p(q) for q in g["polys"][0]],
            "branches": branches, "runs": runs, "radius_mm": bundle_r(every) if every else 6.0,
            "conductors": sum(1 for w in wires if w["leg"] == lid),
            "housings": sorted({parts[e].get("housing", "") for e, s in ends.items()
                                if s == tree and parts.get(e, {}).get("housing")}),
            "routes": sorted(r for r, row in routes.items() if (tree == "eng") == (row.get("leg") or "").startswith("L1")),
            "wrap": "one wrap in one colour (D-812)", "tint": "#1f1f22", "place_from": "provisional", "confirm": True,
            "root": root,
            "note": "ONE wrap (D-812): the trunk down the passenger side nose to tail (TREE in harness_v3.py), the "
                    "crossings toward the driver's side, the engine leg past the Engine Bulkhead (ENGINE); each breakout "
                    "ends %d mm short of its connector's harness half, the loose coloured wires the rest; thickness "
                    "from the conductors in it (AWG_OD, confirm)" % TAIL})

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
    # ---- the runs against routes (Y178): every wire that carries a route id, its drawn length against the route's
    #      measured ft (M-2) or, until then, the 3D body's model_ft; the difference said per route
    rt = {r["id"]: r for r in rec[("02-electrical", "routes")]}

    def chain(rid):
        """The routes a run on `rid` passes from its root: rid and, while its from_node is some other route's
        to_node (RT07's 'Nose splice' is RT06's), that route before it - the figure to hold a drawn run to is
        the chain's sum; None where any link has none yet."""
        out, seen = [rid], {rid}
        while True:
            frm = ((rt.get(out[0]) or {}).get("from_node") or "").strip().lower()
            prev = next((k for k, r in rt.items() if k not in seen and frm and frm in (r.get("to_node") or "").lower()
                         and (r.get("leg") or "") not in ("Backbone", "Drop")), None)   # the harness roots at its boxes: never through the battery's run or the units' leads
            if not prev:
                return out
            out.insert(0, prev)
            seen.add(prev)

    by_route = {}
    for w in wires:
        if (w.get("route") and w["kind"] in ("harness", "splice") and w.get("length_mm") and (w.get("to") or {}).get("part")
                and "Spare" not in (w.get("circuit") or "")):
            by_route.setdefault(w["route"], []).append(w["length_mm"] / 304.8)
    said_rt = []
    for rid in sorted(by_route):
        links = chain(rid)
        figs = [(_num((rt.get(k) or {}).get("ft")), _num((rt.get(k) or {}).get("model_ft"))) for k in links]
        fig = sum((ft or mft or 0.0) for ft, mft in figs) if all(ft or mft for ft, mft in figs) else None
        measured = all(ft for ft, _m in figs)
        lens = sorted(by_route[rid])
        mid = lens[len(lens) // 2]
        via = "+".join(links)
        if fig:
            tag = "measured" if measured else "the 3D body's model_ft"
            flag = " - OFF by over a quarter" if abs(mid - fig) > 0.25 * fig else ""
            said_rt.append("%s (%s): %d wires drawn %.1f-%.1f ft (median %.1f) against %.1f ft %s%s" % (
                rid, via, len(lens), lens[0], lens[-1], mid, fig, tag, flag))
        else:
            said_rt.append("%s (%s): %d wires drawn %.1f-%.1f ft, no figure for every link yet" % (rid, via, len(lens), lens[0], lens[-1]))
    if said_rt:
        notes.append("The runs against routes (Y178): each drawn run from its box to its far part against the sum of the "
                     "routes it passes - a route's ft is M-2's measurement, until then the 3D body's model_ft (R11); the "
                     "drawn length includes each end's loose tail; the spares and the runs that end at no part are left "
                     "out: " + "; ".join(said_rt) + ".")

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
        "One harness (D-812): one wrap in one colour - the trunk down the passenger side nose to tail, the crossings "
        "toward the driver's side, the engine leg past the Engine Bulkhead - and a connector pair at every end, the "
        "harness owning one half; each conductor drawn only where it leaves the wrap, %d mm into its connector's "
        "harness half at each end. %d of them name no part the scene draws and end at the trunk's tail, said so on "
        "the wire. A retained factory part's plug and the PMU-24's and the EMU Black's are drawn as stand-ins of "
        "their ways." % (int(TAIL), ends),
        "The boxes - the FRB, the Power Box, the jump box and the Engine Bulkhead - are each drawn by its CAD pass "
        "(box_cad.py, the box's script): every fuse, relay, post and module the record puts in it, "
        "on its makers' figures where they were read. Their places in the car are judgement until "
        "the fits against his measurements (Y176) - confirm.",
        "The engine leg reaches the BP's devices (01-engine bp_devices) on its envelope at the fit "
        "study's place; the 12A's and the automatic's own are not drawn (01-engine D-671).",
        "Nothing here is measured (R11): every place, trunk and breakout is a judgement, and a wire's "
        "path is where it is meant to run, not its measured length.",
    ]
