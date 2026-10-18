"""details/params.py - a placeholder solid for every 00-CAR part whose parent is drawn and which no assembly draws
itself: placed inside its parent's box from the last build, shaped by what its name says it is (03-cad B01).

Pure python: read by the build (FreeCAD) and by export_scene. Reads 00-CAR parts (name, parent) and the other
assemblies' declarations (their params.py) and last build (model/out/<assembly>.meta.json boxes). A parent's
children are spread along the parent box's longest axis, each sized from the parent's cross-section:
  ring  bearings, seals, bushings, washers, gaskets, races, spacers, grommets, cushions, insulators, seats
  rod   bolts, screws, pins, studs, rods, shafts, levers, cables, cords, wires, hoses, pipes, tubes, links
  coil  springs
  ball  bulbs, knobs, buttons, switches' caps
  disc  everything else (gears, rotors, plates, pulleys, drums, covers, caps, lenses, cases ...)
Service kits, sets of seals or gaskets, keys and labels have no single solid and are left out (a part named for
the fluid it holds - the washer fluid pump, the brake fluid reservoir's cap - is drawn). These are
PLACEHOLDERS: the part is in the model's tree where it belongs, its shape and place the generator's - every
one confirm, to be replaced by a drawn part as the work reaches it. CAR_FRAME; origins at the car's.

Three widenings (2026-10-17): a record with no solid of its own (the 12A, the automatic, the rear axle) stands
for the union of its drawn children's boxes; the generator runs level by level, so a placeholder's own
children nest in it; and a part with no drawn ancestor but a zone is spread through that zone's box, made
from unibody/params.py's figures. The wiring harness's subtree is 02-electrical's and is left out.
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from partlib import Dim, Params, part  # noqa: E402
import placing  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SKIP = re.compile(r"\b(kit|kits|repair|label|parts set|gasket set|o-ring set|seal set|seal sets|spring set|"
                  r"shim kit|wiring|harness|terminal set|key set|keys)\b", re.I)
KINDS = (("ring", r"\b(bearing|bearings|seal|seals|bushing|bushings|washer|washers|gasket|gaskets|race|races|spacer|spacers|grommet|"
                  r"grommets|cushion|cushions|insulator|insulators|collar|collars|boot|boots|weatherstrip|welt|o-ring|seat|seats)\b"),
         ("rod", r"\b(bolt|bolts|screw|screws|pin|pins|stud|studs|rod|rods|shaft|lever|levers|cable|cables|cord|wire|hose|hoses|"
                 r"pipe|pipes|tube|tubes|link|linkage|stopper|stoppers|strikers|striker|hook|plunger|jets)\b"),
         ("coil", r"\b(spring|springs)\b"),
         ("ball", r"\b(bulb|bulbs|knob|knobs|button|buzzer)\b"))
COLOUR = {"ring": "tyre", "rod": "steel", "coil": "nut", "ball": "skin", "disc": "rail"}


# Units whose insides are laid out by how such a unit is built, not spread evenly: parent record ->
# {child record: (start, end, radius) along the parent box's longest axis, as fractions of its length / half-cross}.
LAYOUT = {
    "PT025": {"PT271": (-0.12, 0.0, 0.7), "PT272": (0.0, 0.18, 1.0), "PT266": (0.12, 0.17, 0.35), "PT264": (0.25, 0.55, 1.0),
              "PT265": (0.22, 0.58, 0.72), "PT273": (0.6, 1.0, 1.0), "PT267": (0.8, 0.85, 0.3), "PT268": (0.88, 0.95, 0.8),
              "PT269": (0.9, 0.98, 0.45), "PT270": (0.84, 0.9, 0.3)},
    "PT026": {"PT279": (0.0, 0.3, 1.0), "PT282": (-0.08, 0.05, 0.45), "PT283": (0.05, 0.32, 0.4), "PT285": (0.2, 0.3, 0.5),
              "PT284": (0.32, 0.42, 0.8), "PT281": (0.42, 0.47, 1.0), "PT276": (0.47, 0.85, 1.0), "PT277": (0.48, 0.84, 0.7),
              "PT278": (0.85, 0.92, 0.8), "PT280": (0.92, 1.0, 1.0), "PT286": (0.94, 0.98, 0.3), "PT275": (0.1, 0.45, 0.55)},
    "PT014": {"PT262": (-0.15, 0.0, 0.4), "PT259": (0.15, 0.3, 0.8), "PT257": (0.35, 0.45, 0.5), "PT256": (0.35, 0.45, 0.8),
              "PT263": (0.5, 0.58, 0.6), "PT258": (0.55, 0.65, 0.9), "PT016": (0.72, 0.82, 0.55), "PT015": (0.7, 1.0, 1.0),
              "PT260": (0.3, 0.5, 0.35), "PT261": (0.2, 0.3, 0.3), "PT017": (0.95, 1.1, 0.2)},
    "PT021": {"PT190": (-0.2, -0.05, 1.05), "PT189": (-0.05, 0.05, 0.4), "PT185": (0.1, 0.4, 0.3), "PT186": (0.45, 0.5, 0.35),
              "PT188": (0.6, 0.9, 1.0), "PT187": (0.9, 0.95, 0.9), "PT191": (-0.4, -0.2, 1.4), "PT194": (0.95, 1.05, 0.5)},
    "PT136": {"PT138": (0.0, 0.15, 1.0), "PT139": (0.85, 1.0, 1.0), "PT122": (1.0, 1.05, 1.1), "PT140": (0.3, 0.5, 0.35),
              "PT141": (0.2, 0.3, 0.25), "PT142": (0.4, 0.6, 0.6), "PT143": (0.35, 0.4, 0.2), "PT144": (0.5, 0.7, 0.3),
              "PT145": (0.6, 0.75, 0.3), "PT146": (0.75, 0.85, 0.2), "PT147": (0.1, 0.25, 0.5), "PT123": (0.8, 0.85, 0.2)},
    "PT053": {"PT475": (0.05, 0.95, 1.0), "PT478": (0.1, 0.18, 0.5), "PT483": (0.4, 0.6, 1.2), "PT485": (0.0, 0.05, 0.4),
              "PT486": (0.95, 1.05, 0.5), "PT487": (0.85, 0.92, 0.4)},
    "PT079": {"PT083": (0.0, 0.04, 1.8), "PT084": (0.05, 0.08, 1.2), "PT085": (0.08, 0.11, 1.4), "PT081": (0.12, 0.14, 1.1),
              "PT082": (0.14, 0.16, 1.0), "PT080": (0.3, 0.4, 0.6), "PT087": (0.96, 1.0, 5.0)},
    "PT104": {"PT105": (0.2, 0.6, 0.8), "PT106": (0.0, 0.15, 1.0), "PT107": (0.0, 0.1, 1.3), "PT108": (0.7, 1.0, 0.6)},
    "PT614": {"PT615": (0.0, 1.0, 1.0), "PT616": (0.05, 0.1, 0.95), "PT617": (-0.02, 0.02, 1.0), "PT618": (0.0, 0.03, 0.3),
              "PT624": (0.8, 0.9, 0.3), "PT625": (0.85, 0.95, 0.3), "PT626": (0.6, 0.7, 0.2), "PT627": (0.6, 0.7, 0.15),
              "PT628": (0.7, 0.8, 0.2), "PT629": (0.7, 0.8, 0.2)},
}


def kind_of(name):
    for k, rx in KINDS:
        if re.search(rx, name, re.I):
            return k
    return "disc"


def _boxes(dt):
    """{solid id: (part dict, (lo, hi) in the car's frame)} for every other assembly's built solid."""
    import export_scene
    allparts, metas = [], {}
    for asm in export_scene.ASSEMBLIES:
        if asm == "details":
            continue
        pm = __import__(asm + ".params", fromlist=["params"])
        allparts += pm.parts(pm.params(dt))
        mp = os.path.join(HERE, "out", asm + ".meta.json")
        if os.path.exists(mp):
            metas.update(json.load(open(mp))["parts"])
    world = placing.world(allparts)
    out = {}
    for p in allparts:
        m = metas.get(p["id"])
        if p["kind"] == "node" or not m:
            continue
        lo, hi = m["bbox"]
        w = world[p["id"]]
        pts = [placing.apply(w["R"], [x, y, z]) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
        pts = [[a + b for a, b in zip(q, w["origin"])] for q in pts]
        out[p["id"]] = (p, ([min(q[i] for q in pts) for i in range(3)], [max(q[i] for q in pts) for i in range(3)]))
    return out


def sizing(box, slot, slots, kind, fill):
    """Where and how big a placeholder is inside `box`: (centre, axis index, r, t, length along the axis, cross)."""
    lo, hi = box
    size = [hi[i] - lo[i] for i in range(3)]
    ax = max(range(3), key=lambda i: size[i])
    cross = sorted(size[i] for i in range(3) if i != ax)[0]
    ln = size[ax]
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]
    c[ax] += ((slot + 1) / (slots + 1) - 0.5) * ln * fill
    r = max(2.0, 0.3 * cross)
    t = max(2.0, min(0.05 * ln, 0.3 * cross))
    return c, ax, r, t, ln, cross


def own_box(it):
    """The placeholder's own box, for its children to nest in."""
    c, ax, r, t, ln, cross = it["c"], it["ax"], it["r"], it["t"], it["ln"], it["cross"]
    half = [r, r, r]
    half[ax] = max(t, 0.12 * ln if it["kind"] == "rod" else t) / 2 + 1
    return ([c[i] - half[i] for i in range(3)], [c[i] + half[i] for i in range(3)])


def zone_boxes(dt):
    from unibody.params import params as body_params
    B = body_params(dt)
    v = B.v
    wb = v("wheelbase")
    return {"engine_bay": ([-600, v("firewall_y"), 250], [600, v("rad_y") - 80, 750]),
            "dash": ([-650, v("ws_base_y") - 380, 550], [650, v("firewall_y") - 40, v("ws_base_z") - 40]),
            "cabin": ([-650, v("kick_y"), 250], [650, v("ws_base_y") - 400, 1100]),
            "doors": ([-v("sill_out") + 10, v("door_rear_y") + 60, 320], [-v("sill_in") - 10, v("door_front_y") - 60, 850]),
            "cargo": ([-550, v("rear_panel_y") + 100, v("rear_floor_z")], [550, v("kick_y") - 100, 900]),
            "rear": ([-650, -wb - v("rear_oh") + 80, 300], [650, v("rear_panel_y"), 800]),
            "front": ([-650, v("rad_y"), 250], [650, v("front_oh") - 60, 650]),
            "underbody": ([-450, -wb + 300, 160], [450, 300, 240])}


def params(dt):
    P = Params()
    P["fill"] = Dim(0.8, "guess", "", "the share of the parent's longest side the children are spread over", [], "spread")
    boxes = _boxes(dt)
    declared = {p["record"] for p, _ in boxes.values()}
    rows = [r for r in csv.DictReader(open(os.path.join(ROOT, "00-CAR", "data", "parts.csv"), encoding="utf-8"))
            if (r.get("qty") or "").strip() != "0"]
    byid = {r["id"]: r for r in rows}
    solids_of = {}
    for sid, (p, box) in boxes.items():
        solids_of.setdefault(p["record"], []).append((sid, p.get("side"), box, p.get("zone")))

    def harness(rid):
        while rid:
            if rid == "PT027":
                return True
            rid = (byid.get(rid, {}).get("parent") or "").strip()
        return False

    # records with no solid stand for the union of their drawn children (repeat: grandparents too)
    for _ in range(4):
        for r in rows:
            rid = r["id"]
            if rid in solids_of or rid == "PT704" or harness(rid):
                continue
            kid_boxes = [bx for k in rows if (k.get("parent") or "").strip() == rid for (_, _, bx, _) in solids_of.get(k["id"], [])]
            if kid_boxes:
                lo = [min(b[0][i] for b in kid_boxes) for i in range(3)]
                hi = [max(b[1][i] for b in kid_boxes) for i in range(3)]
                solids_of[rid] = [(None, None, (lo, hi), r.get("zone"))]
    items, placed = [], set(declared)
    for level in range(6):                       # level by level: a placeholder's children nest in it
        kids = {}
        for r in rows:
            par = (r.get("parent") or "").strip()
            if not par or par == "PT704" or r["id"] in placed or par not in solids_of or SKIP.search(r["name"]) or harness(r["id"]):
                continue
            kids.setdefault(par, []).append(r)
        if not kids:
            break
        for par, rs in sorted(kids.items()):
            seen = set()
            for sid, side, box, pzone in sorted(solids_of[par], key=lambda t: t[0] or ""):
                if side in seen:
                    continue
                seen.add(side)
                for k, r in enumerate(sorted(rs, key=lambda r: r["id"])):
                    it = {"id": r["id"] + ("-" + side if side else ""), "record": r["id"], "name": r["name"] + (" (%s)" % side if side else ""),
                          "parent_solid": sid, "kind": kind_of(r["name"]), "side": side, "system": r.get("system") or "body",
                          "zone": r.get("zone") or pzone or "cabin", "where": "inside %s's box" % (sid or par + "'s drawn parts")}
                    it["c"], it["ax"], it["r"], it["t"], it["ln"], it["cross"] = sizing(box, k, len(rs), it["kind"], P.v("fill"))
                    lay = LAYOUT.get(par, {}).get(r["id"])
                    if lay:                              # a unit laid out by its construction: its slot along the axis
                        a0, a1, rf = lay
                        lo, hi = box
                        ax = it["ax"]
                        c = [(lo[i] + hi[i]) / 2 for i in range(3)]
                        c[ax] = lo[ax] + (a0 + a1) / 2 * it["ln"]
                        it["c"], it["t"] = c, max(2.0, abs(a1 - a0) * it["ln"])
                        it["r"] = max(2.0, rf * it["cross"] / 2)
                        it["kind"] = "ring" if it["kind"] == "ring" else "disc"
                        it["where"] += ", at its place in the unit's build"
                    items.append(it)
                    solids_of.setdefault(r["id"], []).append((it["id"], side, own_box(it), it["zone"]))
                placed |= {r["id"] for r in rs}
    # what is left with no drawn ancestor but a zone: spread through the zone's box
    zb = zone_boxes(dt)
    loose = {}
    for r in rows:
        if r["id"] in placed or r["id"] in solids_of or SKIP.search(r["name"]) or harness(r["id"]) or r["id"] == "PT704":
            continue
        z = (r.get("zone") or "").strip()
        if z in zb:
            loose.setdefault(z, []).append(r)
    for z, rs in sorted(loose.items()):
        for k, r in enumerate(sorted(rs, key=lambda r: r["id"])):
            it = {"id": r["id"], "record": r["id"], "name": r["name"], "parent_solid": None, "kind": kind_of(r["name"]), "side": None,
                  "system": r.get("system") or "body", "zone": z, "where": "spread through the %s zone" % z}
            it["c"], it["ax"], it["r"], it["t"], it["ln"], it["cross"] = sizing(zb[z], k, len(rs), it["kind"], 0.9)
            it["r"], it["t"] = min(it["r"], 25.0), min(it["t"], 20.0)       # a zone is big: keep the stand-in part-sized
            items.append(it)
    P._items = items
    return P


def parts(P):
    out = []
    for it in P._items:
        out.append(part(it["id"], it["record"], name=it["name"], kind="part", origin=(0.0, 0.0, 0.0), made_from="guess",
                        source="details/params.py (a placeholder)", place_from=it["where"] + " (the last build)",
                        dims=["fill"], mate={"to": it["parent_solid"] or "PT704", "kind": "fits-in", "fasteners": [], "apart": (0.0, 0.0, 40.0), "offset": ""},
                        colour=COLOUR[it["kind"]], zone=it["zone"],
                        side=it["side"] if it["side"] in ("L", "R", "FL", "FR", "RL", "RR", "front", "rear") else None,
                        system=it["system"], origin_note="the car's origin; the glb is built in the car's frame",
                        confirm_text="all: a placeholder shaped as a %s inside its parent, not the part" % it["kind"],
                        note="a placeholder - drawn by the details generator %s; replace it with the part when the work reaches it" % it["where"]))
    return out
