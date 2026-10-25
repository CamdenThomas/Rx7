"""swap_scene.py - the swap as the app's Design page shows it for 01-engine: the FB's bay and underbody as they
stand with the 12A, its automatic, its exhaust, its factory wiring and every part the swap rules out taken away, and
the swap's parts added to it a step at a time (01-engine CD02 / CD03; 03-cad cad_plan CX20, CX21's preview).

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/01-engine/bp/cad/swap_scene.py [--add bp,m15m]

With no --add it is the bare bay: the car's parts and nothing of the swap. --add names the units drawn into it
(bp the engine's envelope, m15m the 5-speed's), one more as each is mocked up. A car part leaves the scene when
01-engine fb_items rules it out (read through rx7.py), or it is in DROP_IDS.

Reads bp_envelope.step (beside it) and ../../trans/cad/m15m_envelope.step (the envelopes, labelled by body), and
02-APP/app/public/design/00-CAR/scene.json (the car as 03-cad last built it). Writes one glb per engine body
and scene.json into 02-APP/app/public/design/01-engine/ (the glbs git-ignored, as the car's are). The car's
parts are not copied: their entries point at the car's own glbs ("../00-CAR/..."). The place is fit_study's
position A (the bellhousing face where the 12A's drive plate is, the crank at 370.6) - a preview, not a ruling:
CD09 and J4 set the real place, CX07 the mounts' tilt (which this leaves level).
"""
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "02-PROJECTS", "03-cad", "model"))
import partlib as L  # noqa: E402
from frame import sql  # noqa: E402

APP = os.path.join(ROOT, "02-APP", "app", "public", "design")
OUT = os.path.join(APP, "01-engine")
BELL_Y, CRANK_Z = -485.0, 370.6            # fit_study's position A
KEEP = ("unibody", "skin", "corner", "chassis", "bay", "fuel", "cabin", "lighting", "trim", "fittings", "hardware", "lines")
DROP_IDS = {"PT192", "PT184", "PT422",     # the 12A's engine-driven fan, its shroud and its propeller shaft: the swap has its own
            "PT024"}                       # the battery: it moves to the Power Box in the cargo bin (02-electrical D-729)
UNITS = {"bp": ("bp_envelope.step", "BP 1.8 envelope - "),
         "m15m": (os.path.join("..", "..", "trans", "cad", "m15m_envelope.step"), "Miata 5-speed envelope - ")}
COLOUR = {"block": "hub", "head": "hub", "cam cover": "steel", "pan": "rail", "timing end": "hub", "crank pulley": "nut",
          "intake": "steel", "exhaust manifold": "steel", "alternator": "steel", "bellhousing": "hub", "main case": "hub",
          "extension": "hub", "output": "nut", "shift tower": "hub", "lever stub": "nut"}


def load(path, name):
    import FreeCAD
    import Import
    doc = FreeCAD.newDocument(name)
    Import.insert(path, name)
    out = []
    for o in doc.Objects:
        if o.TypeId.startswith("App::") or not hasattr(o, "Shape") or not o.Shape.Solids:
            continue                              # the STEP's container ("asm") holds every body again
        out.append((o.Label, o.Shape.copy()))
    return out


def main():
    add = []
    if "--add" in sys.argv:
        add = [u for u in sys.argv[sys.argv.index("--add") + 1].split(",") if u]
    bad = [u for u in add if u not in UNITS]
    if bad:
        print("swap_scene: unknown unit(s) %s; known: %s" % (",".join(bad), ",".join(UNITS)))
        return 3
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):                      # the last build's engine bodies; the scene below names what stays
        if f.endswith(".glb"):
            os.remove(os.path.join(OUT, f))
    out_ids = {r["part"] for r in sql("02-PROJECTS/01-engine", "select part from fb_items where fate = 'out'")}
    car = json.load(open(os.path.join(APP, "00-CAR", "scene.json"), encoding="utf-8"))
    kept = {p["id"]: p for p in car["parts"] if p.get("assembly") in KEEP and p["id"] not in DROP_IDS
            and (p.get("record") or p["id"]) not in out_ids}
    parts = []
    for p in kept.values():
        q = dict(p)
        if q.get("glb"):
            q["glb"] = "../00-CAR/" + q["glb"]
        if q.get("parent") and q["parent"] not in kept:
            q["parent"] = None
            q["place"] = dict(q["world"])
        q["children"] = [c for c in q.get("children", []) if c in kept]
        parts.append(q)
    engine = [(u, b) for u in add for b in load(os.path.join(HERE, UNITS[u][0]), u)]
    for unit, (label, shape) in engine:
        pid = "%s-%s" % (unit.upper(), label.replace(" ", "-"))
        fname = pid + ".glb"
        info = L.write_part_glb(os.path.join(OUT, fname), pid, [("part:" + pid, shape, COLOUR.get(label, "hub"))], 1.5)
        lo, hi = info["bbox"]
        parts.append({
            "id": pid, "name": UNITS[unit][1] + label,
            "kind": "part", "system": "engine" if unit == "bp" else "transmission", "zone": "engine_bay" if unit == "bp" else "underbody",
            "glb": fname, "bytes": info["bytes"], "parent": None,
            "place": {"x": 0.0, "y": BELL_Y, "z": CRANK_Z, "rx": 0.0, "ry": 0.0, "rz": 0.0},
            "world": {"x": 0.0, "y": BELL_Y, "z": CRANK_Z, "rx": 0.0, "ry": 0.0, "rz": 0.0},
            "place_from": "fit_study's position A (01-engine bp zone): the bellhousing face where the 12A's drive plate is, the crank at 370.6",
            "confirm": True, "size_mm": {"x": round(hi[0] - lo[0], 1), "y": round(hi[1] - lo[1], 1), "z": round(hi[2] - lo[2], 1)},
            "origin": "the crank's axis at the bellhousing face; y forward", "made_from": "guess", "state": "rough",
            "mate": None, "children": [], "source": "02-PROJECTS/01-engine (%s envelope, 01-engine dims)" % ("bp" if unit == "bp" else "trans"),
            "record": None, "record_name": None, "side": None, "nodes": ["part:" + pid], "assembly": "swap",
            "dims": [], "note": "an envelope (01-engine CD02 / CD03): its sizes are dims rows, its place a preview"})
    scene = {
        "version": 2, "built": datetime.datetime.now().replace(microsecond=0).isoformat(),
        "project": "01-engine", "car": True, "frame": car["frame"], "systems": car["systems"], "parts": parts,
        "links": [], "legs": [], "added": add,
        "missing": [{"what": "the swap's new parts (mounts, gearbox crossmember, driveshaft, fans, lines, the exhaust stub)",
                     "why": "their CAD jobs (03-cad cad_plan CX04-CX09) wait on 01-engine M03's measurements"},
                    {"what": "the real place and tilt of the engine", "why": "a preview at fit_study's position A, level; CD09, J4 and CX07 set them"}],
        "notes": (["The bare bay: nothing of the swap is drawn yet."] if not add else
                  ["The BP and the 5-speed are envelopes, not the parts: every size is a 01-engine dims row, most of them estimates."]) + [
                  "The car's parts are 03-cad's (the 00-CAR scene's glbs), without the 12A, the automatic, the exhaust, the factory wiring and every part 01-engine fb_items rules out.",
                  "Nothing here is measured on the car (R11)."],
    }
    with open(os.path.join(OUT, "scene.json"), "w", encoding="utf-8") as fh:
        json.dump(scene, fh, indent=1)
    print("01-engine scene: %d parts (%d swap bodies: %s) -> %s" % (len(parts), len(engine), ",".join(add) or "bare bay", os.path.relpath(OUT, ROOT)))
    return 0


rc = main()
sys.stdout.flush()
os._exit(rc)
