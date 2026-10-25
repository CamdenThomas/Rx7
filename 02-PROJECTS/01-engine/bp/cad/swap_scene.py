"""swap_scene.py - the swap as the app's Design page shows it for 01-engine: a plain FB with the hood off, the bay
empty and the underbody bare, as ONE body nothing on it selectable, and the swap's parts added to it a step at a time
(01-engine CD02 / CD03; 03-cad cad_plan CX20, CX21's preview).

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/01-engine/bp/cad/swap_scene.py [--add bp,m15m]

The body is 03-cad's model merged into one glb (fb-bare.glb): the unibody's panels (the bay's aprons, towers,
firewall and core support; the floor, tunnel and rails underneath), the skin and glass without the hood (PT744),
and the four road wheels and tyres - no suspension, no radiator, no lines, no tank, nothing of the 12A. With no
--add that is the whole page; --add names the swap's units drawn into it (bp the engine's envelope, m15m the
5-speed's), one more as each is mocked up, each its own part.

Reads 02-APP/app/public/design/00-CAR/scene.json and the glbs it names (the car as 03-cad last built it), and
bp_envelope.step (beside it) and ../../trans/cad/m15m_envelope.step for --add. Writes fb-bare.glb, one glb per
swap body and scene.json into 02-APP/app/public/design/01-engine/ (the glbs git-ignored, as the car's are). An
added unit stands at fit_study's position A (the bellhousing face where the 12A's drive plate is, the crank at
370.6) - a preview, not a ruling: CD09 and J4 set the real place, CX07 the mounts' tilt (which this leaves level).
Owns no fact about the car: every shape and place is 03-cad's.
"""
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "02-PROJECTS", "03-cad", "model"))
import array  # noqa: E402
import math  # noqa: E402
import partlib as L  # noqa: E402
import export_glb as G  # noqa: E402  (beside partlib on its path: read_glb, write_glb, material)

APP = os.path.join(ROOT, "02-APP", "app", "public", "design")
OUT = os.path.join(APP, "01-engine")
BELL_Y, CRANK_Z = -485.0, 370.6            # fit_study's position A
BODY = "FB"                                # the one part the bare car is


# the unibody's panels in the bay and underneath; the rest of the shell is the skin's to show
BAY_AND_UNDER = {"PT778", "PT779", "PT781", "PT755", "PT780", "PT782", "PT783", "PT754", "PT756", "PT757",
                 "PT762", "PT753", "PT761", "PT777", "PT766"}
# the found model's floor tub (surface_8, the length of the car at the sills) and its bay and footwell shell
# (surface_19): solid dark sheets that would fill the bay and hide the tunnel and rails underneath
TUB = {"surface_8", "surface_19"}


def in_body(p):
    """The car's parts merged into the bare body: the shell's bay and underbody panels, the skin less the hood,
    the wheels and tyres."""
    a = p.get("assembly")
    if not p.get("glb"):
        return False
    if a == "unibody":
        return p.get("record") in BAY_AND_UNDER
    if a == "skin":
        return p.get("record") != "PT744"      # the hood is off
    return a == "corner" and p.get("record") in ("PT525", "PT530")


def _euler(w):
    """three.js Euler XYZ (degrees) and a translation as a 4x4 row-major matrix."""
    a, b, c = (math.radians(w[k]) for k in ("rx", "ry", "rz"))
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    r = [[cb * cc, -cb * sc, sb],
         [ca * sc + sa * sb * cc, ca * cc - sa * sb * sc, -sa * cb],
         [sa * sc - ca * sb * cc, sa * cc + ca * sb * sc, ca * cb]]
    return [r[0] + [w["x"]], r[1] + [w["y"]], r[2] + [w["z"]], [0, 0, 0, 1]]


def merge_body(car, path):
    """Every in_body part's glb in the car's frame, one primitive set per material, into one glb."""
    mats, prims = {}, []
    for p in car["parts"]:
        if not in_body(p):
            continue
        js, bin_ = G.read_glb(os.path.join(APP, "00-CAR", p["glb"]))
        W = _euler(p["world"])

        def visit(i, m, top, js=js, bin_=bin_, W=W):
            n = js["nodes"][i]
            if "mesh" not in n:
                return
            M = G._mat_mul(W, m)
            for pr in js["meshes"][n["mesh"]]["primitives"]:
                mj = js["materials"][pr["material"]] if "material" in pr else {"name": "steel"}
                pbr = mj.get("pbrMetallicRoughness", {})
                key = mj.get("name", "steel")
                if key in TUB:
                    continue
                if key not in mats:
                    mats[key] = (len(mats), G.material(key, pbr.get("baseColorFactor", [0.6, 0.6, 0.6, 1]),
                                                       pbr.get("metallicFactor", 0.3), pbr.get("roughnessFactor", 0.6)))
                src = G._accessor(js, bin_, pr["attributes"]["POSITION"])
                nsrc = G._accessor(js, bin_, pr["attributes"]["NORMAL"]) if "NORMAL" in pr["attributes"] else None
                idx = list(G._accessor(js, bin_, pr["indices"])) if "indices" in pr else list(range(len(src) // 3))
                pos, nrm = array.array("f"), array.array("f")
                for k in range(0, len(src), 3):
                    x, y, z = src[k], src[k + 1], src[k + 2]
                    pos.extend([M[r][0] * x + M[r][1] * y + M[r][2] * z + M[r][3] for r in range(3)])
                    if nsrc is not None:
                        a, b, c = nsrc[k], nsrc[k + 1], nsrc[k + 2]
                        v = [M[r][0] * a + M[r][1] * b + M[r][2] * c for r in range(3)]
                        ln = math.sqrt(sum(q * q for q in v)) or 1.0
                        nrm.extend([q / ln for q in v])
                if nsrc is None:
                    nrm = G.face_normals(pos, idx)
                prims.append((mats[key][0], pos, nrm, idx))
        G._walk(js, visit)
    materials = [m for _, m in sorted(mats.values(), key=lambda t: t[0])]
    return G.write_glb(path, [{"name": "part:" + BODY, "prims": prims}], materials, BODY)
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
    car = json.load(open(os.path.join(APP, "00-CAR", "scene.json"), encoding="utf-8"))
    info = merge_body(car, os.path.join(OUT, "fb-bare.glb"))
    lo, hi = info["bbox"]
    zero = {"x": 0.0, "y": 0.0, "z": 0.0, "rx": 0.0, "ry": 0.0, "rz": 0.0}
    parts = [{
        "id": BODY, "name": "The FB - hood off, bay empty, underbody bare", "kind": "body", "system": "body", "zone": "",
        "glb": "fb-bare.glb", "bytes": info["bytes"], "parent": None, "place": dict(zero), "world": dict(zero),
        "place_from": "the car's frame (03-cad DT01)", "confirm": True,
        "size_mm": {"x": round(hi[0] - lo[0], 1), "y": round(hi[1] - lo[1], 1), "z": round(hi[2] - lo[2], 1)},
        "origin": "the car's origin: front axle, centreline, ground", "made_from": "guess", "state": "rough",
        "mate": None, "children": [], "source": "03-cad's model (unibody, skin, corner), merged by swap_scene.py",
        "record": None, "record_name": None, "side": None, "nodes": ["part:" + BODY], "assembly": "body",
        "dims": [], "note": "one plain body: the panels and skin are 03-cad's, none measured on the car (R11)"}]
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
        "project": "01-engine", "car": True, "frame": car["frame"],
        "systems": [x for x in car["systems"] if x["id"] in ("body", "engine", "transmission")], "parts": parts,
        "links": [], "legs": [], "added": add,
        "missing": [{"what": "the swap's new parts (mounts, gearbox crossmember, driveshaft, fans, lines, the exhaust stub)",
                     "why": "their CAD jobs (03-cad cad_plan CX04-CX09) wait on 01-engine M03's measurements"},
                    {"what": "the real place and tilt of the engine", "why": "a preview at fit_study's position A, level; CD09, J4 and CX07 set them"}],
        "notes": (["The bare car: the hood off and nothing in the bay - the swap's parts are added a step at a time."] if not add else
                  ["The BP and the 5-speed are envelopes, not the parts: every size is a 01-engine dims row, most of them estimates."]) + [
                  "The car is one plain body from 03-cad's model: its panels, its skin without the hood, its wheels.",
                  "Nothing here is measured on the car (R11)."],
    }
    with open(os.path.join(OUT, "scene.json"), "w", encoding="utf-8") as fh:
        json.dump(scene, fh, indent=1)
    print("01-engine scene: the bare FB (%d triangles) and %d swap bodies (%s) -> %s"
          % (info["triangles"], len(engine), ",".join(add) or "none", os.path.relpath(OUT, ROOT)))
    return 0


rc = main()
sys.stdout.flush()
os._exit(rc)
