"""box_cad.py - the CAD pass's boxes: one builder that the FRB (frb_box.py), the Power Box
(pwr_box.py) and the jump box (jmp_box.py) share. Run by each box's own script under FreeCAD's headless
interpreter, never on its own:

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd <box>/cad/<script>.py [--out DIR]

A box script declares its parts from its parameter table (<box>/data/<name>_params.py - the one
place a number lives, each row (NAME, value, unit, what, confirm)) and calls build(). Every size is
the vendor's, a datasheet's or an estimate, said so per row; nothing here has been measured (R11),
so the whole box stays `confirm` until it is.

Frame: harness_boxes.py's, so the app's box pages need nothing new - mm, z up, x across the box,
+y the plug wall (where the legs' receptacles stand), the plate's centre at the origin, the plate
from z 0 up to its thickness and everything standing on it.

Writes:
  <box>/cad/<name>.step            every part a labelled body (the record id first), in the frame above
  <box>/data/<name>-report.json    the parts with their sizes, places and sources; the problems
  <box>/data/<name>-manifest.json  the box's entry in harness_boxes.py's contract (items with a glb
                                   each, ports on their walls), which harness_boxes.py takes over
                                   its own synthetic layout when this file is there
  DIR/boxes/<BOX>.glb              the case: case:walls (plate, walls, lip) and case:lid (the cover)
  DIR/boxes/parts/<BOX>-<id>.glb   one glb per item, its origin at its footprint's centre on the
                                   plate (so `place` is the centre), for the app's part page

Checks, before anything is written: no two parts' boxes overlap (except pairs the script allows -
a relay in its socket, a block on its stud); every part stands on the plate or on a part the
script names; every port is on a wall. A failure is one sentence naming the parts and which way
to move them; the exit code is 1 and the old outputs are left alone.

Exit 0 built and clear; 1 a check failed; 3 a crash.
"""
import datetime
import importlib.util
import json
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(DESIGN, "..", "..", ".."))
MODEL = os.path.join(ROOT, "02-PROJECTS", "03-cad", "model")
OUT_DEFAULT = os.path.join(ROOT, "02-APP", "app", "public", "design", "02-electrical")
for p in (HERE, MODEL):
    if p not in sys.path:
        sys.path.insert(0, p)
import export_glb as G  # noqa: E402  (write_glb, material, glb_bbox)
import partlib as L  # noqa: E402  (beam, rod, write_step)

# display colours: name -> (rgba, metallic, roughness)
COLOURS = {
    "plate": ((0.70, 0.71, 0.73, 1.0), 0.6, 0.4), "wall": ((0.20, 0.22, 0.25, 0.32), 0.1, 0.5),
    "lid": ((0.16, 0.17, 0.19, 0.55), 0.1, 0.5), "black": ((0.07, 0.07, 0.08, 1.0), 0.0, 0.6),
    "metal": ((0.70, 0.70, 0.72, 1.0), 0.7, 0.35), "copper": ((0.72, 0.45, 0.22, 1.0), 0.7, 0.35),
    "pcb": ((0.08, 0.35, 0.18, 1.0), 0.0, 0.6), "red": ((0.75, 0.12, 0.10, 1.0), 0.0, 0.5),
    "amber": ((0.90, 0.60, 0.10, 1.0), 0.0, 0.5), "blue": ((0.15, 0.35, 0.80, 1.0), 0.0, 0.5),
    "green": ((0.15, 0.65, 0.25, 1.0), 0.0, 0.5), "tan": ((0.80, 0.70, 0.45, 1.0), 0.0, 0.6),
    "grey": ((0.55, 0.56, 0.58, 1.0), 0.0, 0.6), "white": ((0.90, 0.90, 0.88, 1.0), 0.0, 0.5),
    "violet": ((0.55, 0.30, 0.75, 1.0), 0.0, 0.5),
    # the FRB's face and its fuses' colour code (Littelfuse, 00-CAR S-689)
    "face": ((0.022, 0.022, 0.025, 1.0), 0.0, 0.7), "relay": ((0.012, 0.012, 0.014, 1.0), 0.0, 0.5),   # linear: black plastic
    "pink": ((0.95, 0.55, 0.70, 0.92), 0.0, 0.35), "brown": ((0.45, 0.28, 0.15, 0.92), 0.0, 0.35),
    "yellow": ((0.95, 0.85, 0.15, 0.92), 0.0, 0.35), "natural": ((0.92, 0.90, 0.84, 0.92), 0.0, 0.35),
    # the FRB drawn whole (Y131): the metals, the seals, the wires' and the fuses' clear bodies
    "brass": ((0.78, 0.62, 0.30, 1.0), 0.85, 0.3), "tin": ((0.80, 0.81, 0.82, 1.0), 0.8, 0.25),
    "nickel": ((0.74, 0.74, 0.72, 1.0), 0.9, 0.2), "steel": ((0.45, 0.46, 0.48, 1.0), 0.8, 0.35),
    "zinc": ((0.62, 0.64, 0.60, 1.0), 0.75, 0.35), "alu": ((0.80, 0.81, 0.83, 1.0), 0.6, 0.45),
    "solder": ((0.83, 0.84, 0.86, 1.0), 0.9, 0.15), "seal": ((0.30, 0.32, 0.36, 1.0), 0.0, 0.8),
    "shrink-red": ((0.70, 0.06, 0.05, 1.0), 0.0, 0.55), "shrink": ((0.03, 0.03, 0.035, 1.0), 0.0, 0.55),
    "wire-red": ((0.62, 0.05, 0.04, 1.0), 0.0, 0.45), "wire-black": ((0.04, 0.04, 0.045, 1.0), 0.0, 0.45),
    "wire-orange": ((0.90, 0.40, 0.05, 1.0), 0.0, 0.45), "wire-grey": ((0.50, 0.51, 0.53, 1.0), 0.0, 0.45),
    "wire-blue": ((0.08, 0.25, 0.70, 1.0), 0.0, 0.45), "wire-pink": ((0.92, 0.50, 0.65, 1.0), 0.0, 0.45),
    "wire-yellow": ((0.92, 0.80, 0.10, 1.0), 0.0, 0.45), "wire-green": ((0.10, 0.55, 0.20, 1.0), 0.0, 0.45),
    "wire": ((0.86, 0.86, 0.84, 1.0), 0.0, 0.5), "sleeve": ((0.05, 0.05, 0.06, 1.0), 0.0, 0.9),
    "plastic": ((0.10, 0.10, 0.11, 1.0), 0.0, 0.55), "drb": ((0.16, 0.17, 0.18, 1.0), 0.0, 0.55),
    "maxi-green": ((0.15, 0.62, 0.25, 0.85), 0.0, 0.3), "amber-clear": ((0.95, 0.62, 0.10, 0.85), 0.0, 0.3),
    "clear": ((0.92, 0.92, 0.92, 0.45), 0.0, 0.15),
    # the Power Box drawn whole (D-794): its printed ASA's layer lines, brushed aluminium, the braided sleeve's weave, the
    # amplifier's anodised shell, the Ionic's label, the posts' boots' red and black - a 4th element is a texture (textures.py)
    "asa": ((0.035, 0.035, 0.04, 1.0), 0.0, 0.75, {"name": "layers", "mm": 3.0, "strength": 0.6}),
    "alu-brushed": ((0.80, 0.81, 0.83, 1.0), 0.75, 0.35, {"name": "brushed", "mm": 24.0}),
    "braid": ((0.03, 0.03, 0.035, 1.0), 0.0, 0.8, {"name": "braid", "mm": 6.0, "strength": 1.2}),
    "anodised": ((0.05, 0.05, 0.055, 1.0), 0.5, 0.45),
    "ionic-blue": ((0.02, 0.22, 0.62, 1.0), 0.0, 0.5), "plug-red": ((0.72, 0.05, 0.04, 1.0), 0.0, 0.45),
    "plug-black": ((0.05, 0.05, 0.055, 1.0), 0.0, 0.45), "knob-red": ((0.78, 0.07, 0.05, 1.0), 0.0, 0.4),
    "label": ((0.95, 0.95, 0.93, 1.0), 0.0, 0.6),
}
LINEAR = 0.6          # tessellation deflection, mm
CONTACT = 0.05        # an overlap thinner than this is two faces touching


# ================================================================================ parameters ==
def load_params(path):
    """The box's parameter table -> (values {NAME: value}, rows [(NAME, value, unit, what, confirm)])."""
    spec = importlib.util.spec_from_file_location("box_params", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    rows = list(mod.TABLE)
    vals = {}
    for name, value, unit, what, confirm in rows:
        if name in vals:
            raise SystemExit("%s: %s twice in TABLE" % (path, name))
        vals[name] = value
    return vals, rows, mod


# ================================================================================== solids ==
def _fc():
    import FreeCAD  # noqa: F401
    import Part
    return Part


def cuboid(cx, cy, z0, w, d, h):
    """A box w across x, d along y, h tall, its footprint centred at (cx, cy) on z0."""
    Part = _fc()
    return Part.makeBox(w, d, h, L.V(cx - w / 2.0, cy - d / 2.0, z0))


def cylinder(cx, cy, z0, r, h):
    Part = _fc()
    return Part.makeCylinder(r, h, L.V(cx, cy, z0))


def rounded_box(cx, cy, z0, w, d, h, r):
    """A box with vertical edges rounded by r (a relay or a block body)."""
    Part = _fc()
    b = Part.makeBox(w, d, h, L.V(cx - w / 2.0, cy - d / 2.0, z0))
    try:
        edges = [e for e in b.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.99]
        return b.makeFillet(min(r, w / 2.0 - 0.1, d / 2.0 - 0.1), edges)
    except Exception:
        return b


def fuse(shapes):
    out = None
    for s in shapes:
        out = s if out is None else out.fuse(s)
    return out.removeSplitter() if out is not None and hasattr(out, "removeSplitter") else out


def solids_meet(a, b, tol=1.0):
    """Whether two parts' solids share more than `tol` mm3 - asked only when their bounding boxes overlap, so a cable
    that bends round a part, or a part beside a long diagonal one, is not called a clash. A boolean that fails says yes."""
    try:
        return a.common(b).Volume > tol
    except Exception:  # noqa: BLE001
        return True


def bbox(shape):
    b = shape.BoundBox
    return [round(b.XMin, 3), round(b.YMin, 3), round(b.ZMin, 3)], [round(b.XMax, 3), round(b.YMax, 3), round(b.ZMax, 3)]


# ================================================================================= the box ==
class Box:
    """One box under construction: its plate and case pieces, its parts and its ports."""

    def __init__(self, bid, name, part_dir, script_name, params, rows, *, holds="", joins="", where="",
                 origin_note="the plate's centre; x across, +y the plug wall, z up (out of the plate)"):
        self.bid, self.name, self.part_dir, self.script = bid, name, part_dir, script_name
        self.P, self.rows = params, rows
        self.holds, self.joins, self.where, self.origin_note = holds, joins, where, origin_note
        self.case = []          # (node name, shape, colour)
        self.parts = []         # dicts: id, name, shape, colour, what, source, why, on, ref
        self.ports = []
        self.allow = set()      # frozenset pairs of ids that may touch or overlap
        self.size = None        # (x, y, z) of the assembly's envelope, set by plate()
        self.problems = []
        self.notes = []
        self.extra = []         # items drawn by another tool: dicts id, name, src (a glb), place, size, what, source, on
        self.glb_skip = set()   # case nodes kept in the STEP but left out of the case glb (an item draws them)
        self.lid_top = None     # (z, x0, x1, y0, y1, ids allowed through): nothing else inside the box may rise above its lid

    # --- declaring ---------------------------------------------------------------------------
    def plate(self, w, d, t, colour="plate", lip=0.0, lip_t=3.0, name="case:walls"):
        """The mounting plate, its centre at the origin, from z 0 to t; `lip` a rim standing up
        from its edges (the bay junction's 10 mm)."""
        shapes = [cuboid(0, 0, 0, w, d, t)]
        if lip:
            x0, x1, y0, y1 = -w / 2.0, w / 2.0, -d / 2.0, d / 2.0
            shapes += [cuboid(0, y0 + lip_t / 2.0, t, w, lip_t, lip), cuboid(0, y1 - lip_t / 2.0, t, w, lip_t, lip),
                       cuboid(x0 + lip_t / 2.0, 0, t, lip_t, d - 2 * lip_t, lip), cuboid(x1 - lip_t / 2.0, 0, t, lip_t, d - 2 * lip_t, lip)]
        self.plate_w, self.plate_d, self.plate_t = w, d, t
        self.case.append((name, fuse(shapes), colour))
        self.size = [w, d, t + lip]
        return t

    def walls(self, w, d, z0, h, t, colour="wall", name="case:walls-up", skip=()):
        """An enclosure's four walls standing on the plate (skip: faces left open, '+y' ...)."""
        x0, x1, y0, y1 = -w / 2.0, w / 2.0, -d / 2.0, d / 2.0
        shapes = []
        if "-y" not in skip:
            shapes.append(cuboid(0, y0 + t / 2.0, z0, w, t, h))
        if "+y" not in skip:
            shapes.append(cuboid(0, y1 - t / 2.0, z0, w, t, h))
        if "-x" not in skip:
            shapes.append(cuboid(x0 + t / 2.0, 0, z0, t, d - 2 * t, h))
        if "+x" not in skip:
            shapes.append(cuboid(x1 - t / 2.0, 0, z0, t, d - 2 * t, h))
        self.case.append((name, fuse(shapes), colour))
        self.size[2] = max(self.size[2], z0 + h)

    def lid(self, w, d, z0, t, colour="lid", name="case:lid", cx=0.0, cy=0.0):
        self.case.append((name, cuboid(cx, cy, z0, w, d, t), colour))
        self.size[2] = max(self.size[2], z0 + t)

    def cover(self, cx, cy, w, d, z0, h, t, colour="lid", name="case:lid", glands=()):
        """A removable cover: four walls and a top over a zone (the panel's front zone), open at the
        bottom; `glands` cut nothing, they are drawn as parts by the script."""
        outer = cuboid(cx, cy, z0, w, d, h)
        inner = cuboid(cx, cy, z0 - 1.0, w - 2 * t, d - 2 * t, h - t + 1.0)
        self.case.append((name, outer.cut(inner), colour))
        self.size[2] = max(self.size[2], z0 + h)

    def add(self, pid, name, shape, colour, *, what, source, why="", ref="", on="plate", kind="part", scene=True,
            layers=None):
        """A part in the box frame. `on`: 'plate', or the id of the part it stands on (then its
        overlap with that part is allowed). `scene` False keeps the part in the STEP and the report
        but gives it no glb and no item: a module the scene already draws from its own file.
        `layers` [(shape, colour)]: a part of several materials (a fuse's clear body and its blades),
        one glb node each; `shape` and `colour` may then be None - the shape is their compound."""
        if layers:
            layers = [(s_, c_) for s_, c_ in layers if s_ is not None]
            if shape is None:
                shape = _fc().makeCompound([s_ for s_, _ in layers])
            colour = colour or layers[0][1]
        self.parts.append({"id": pid, "name": name, "shape": shape, "colour": colour, "what": what,
                           "source": source, "why": why, "ref": ref, "on": on, "kind": kind, "scene": scene,
                           "layers": layers})
        if on != "plate":
            self.allow.add(frozenset((pid, on)))
        return shape

    def glb_item(self, pid, name, src, lo, hi, *, what, source, why="", ref="", on="plate"):
        """An item another tool drew (kicad-cli's board): `src` a glb already in the item frame (its footprint
        centred on the origin, its lowest point at z 0), `lo` / `hi` its box in the box frame. Not checked for
        clashes and not in the STEP: what it stands for is there in its own shape."""
        self.extra.append({"id": pid, "name": name, "src": src, "lo": list(lo), "hi": list(hi), "what": what,
                           "source": source, "why": why, "ref": ref, "on": on})

    def ceiling(self, z, x0, x1, y0, y1, through=()):
        """The lid's top at z over the footprint x0..x1, y0..y1: a part inside it that rises above z is a problem unless
        `through` names it (a knob, a fastener's head, a print on the lid)."""
        self.lid_top = (z, x0, x1, y0, y1, set(through))

    def allow_touch(self, a, b):
        self.allow.add(frozenset((a, b)))

    def port(self, code, kind, place, face, *, housing="", variant="", plug="", carries="", glb="", parts=()):
        """A receptacle or a gland on a wall: `place` where its glb's origin goes, `face` which way
        it looks out ('+y', '-x' ...). Kind 'drawn': a housing whose two halves the script draws as its
        own parts from the vendor's models (`parts`: the receptacle's id, then the plug's) - the scene
        makes those two items its connectors (harness_v3.py)."""
        self.ports.append({"code": code, "kind": kind, "housing": housing, "variant": variant, "plug": plug,
                           "carries": carries, "glb": glb, "place": [round(v, 2) for v in place], "face": face,
                           "parts": list(parts)})

    def note(self, text):
        self.notes.append(text)

    # --- checking ---------------------------------------------------------------------------
    def check(self):
        probs = []
        bb = {p["id"]: bbox(p["shape"]) for p in self.parts}
        shape_of = {p["id"]: p["shape"] for p in self.parts}
        ids = [p["id"] for p in self.parts]
        for i, a in enumerate(ids):
            for b in ids[i + 1:]:
                if frozenset((a, b)) in self.allow:
                    continue
                (ax0, ay0, az0), (ax1, ay1, az1) = bb[a]
                (bx0, by0, bz0), (bx1, by1, bz1) = bb[b]
                ox = min(ax1, bx1) - max(ax0, bx0)
                oy = min(ay1, by1) - max(ay0, by0)
                oz = min(az1, bz1) - max(az0, bz0)
                if ox > CONTACT and oy > CONTACT and oz > CONTACT and solids_meet(shape_of[a], shape_of[b]):
                    probs.append("%s and %s overlap by %.1f x %.1f x %.1f mm: move one of them apart" % (a, b, ox, oy, oz))
        if self.size:
            hx, hy = self.plate_w / 2.0, self.plate_d / 2.0
            on_of = {p["id"]: p["on"] for p in self.parts}

            def beside(pid):
                seen = set()
                while pid in on_of and pid not in seen:
                    seen.add(pid)
                    if on_of[pid] == "beside":
                        return True
                    pid = on_of[pid]
                return False
            for p in self.parts:
                if p["kind"] != "part" or beside(p["id"]):
                    continue
                (x0, y0, z0), (x1, y1, z1) = bb[p["id"]]
                if x0 < -hx - CONTACT or x1 > hx + CONTACT or y0 < -hy - CONTACT or y1 > hy + CONTACT:
                    probs.append("%s runs off the plate (x %.0f..%.0f, y %.0f..%.0f against %.0f x %.0f): make the plate bigger or move it in"
                                 % (p["id"], x0, x1, y0, y1, self.plate_w, self.plate_d))
                if p["on"] == "plate" and abs(z0 - self.plate_t) > CONTACT and z0 > self.plate_t:
                    probs.append("%s floats %.1f mm above the plate: put it on something" % (p["id"], z0 - self.plate_t))
        if self.lid_top:
            z, lx0, lx1, ly0, ly1, through = self.lid_top
            for p in self.parts:
                (a0, b0, _), (a1, b1, c1) = bb[p["id"]]
                inside = a0 > lx0 - CONTACT and a1 < lx1 + CONTACT and b0 > ly0 - CONTACT and b1 < ly1 + CONTACT
                if inside and c1 > z + CONTACT and p["id"] not in through:
                    probs.append("%s rises %.1f mm above the lid: lower it or route it under" % (p["id"], c1 - z))
        self.problems = probs
        return probs

    # --- writing ----------------------------------------------------------------------------
    def envelope(self):
        lo = [1e9, 1e9, 1e9]
        hi = [-1e9, -1e9, -1e9]
        for _, s, _ in self.case:
            a, b = bbox(s)
            lo = [min(lo[k], a[k]) for k in range(3)]
            hi = [max(hi[k], b[k]) for k in range(3)]
        for p in self.parts:
            a, b = bbox(p["shape"])
            lo = [min(lo[k], a[k]) for k in range(3)]
            hi = [max(hi[k], b[k]) for k in range(3)]
        return lo, hi

    def _glb(self, path, nodes, name, extras):
        names = sorted({c for _, _, c in nodes})
        mats = [G.material(n, *COLOURS[n]) for n in names]
        ix = {n: i for i, n in enumerate(names)}
        gn = [{"name": nm, "prims": L.mesh(sh, ix[c], LINEAR)} for nm, sh, c in nodes]
        return G.write_glb(path, gn, mats, name, extras=extras)

    def write(self, out_dir):
        """The STEP, the glbs, the manifest and the report. Returns the manifest entry."""
        cad = os.path.join(self.part_dir, "cad")
        data = os.path.join(self.part_dir, "data")
        bdir, pdir = os.path.join(out_dir, "boxes"), os.path.join(out_dir, "boxes", "parts")
        for d in (cad, data, pdir):
            os.makedirs(d, exist_ok=True)
        # the STEP: every body labelled
        named = [(n, s) for n, s, _ in self.case] + [("%s - %s" % (p["id"], p["name"]), p["shape"]) for p in self.parts]
        step = os.path.join(cad, self.script + ".step")
        L.write_step(step, named)
        # the case glb
        info = self._glb(os.path.join(bdir, "%s.glb" % self.bid), [c for c in self.case if c[0] not in self.glb_skip], self.bid,
                         {"source": "%s (box_cad.py) - the CAD pass's drawing, every size confirm" % self.script, "confirm": True})
        items, beside = [], []
        for p in self.parts:
            lo, hi = bbox(p["shape"])
            cx, cy = (lo[0] + hi[0]) / 2.0, (lo[1] + hi[1]) / 2.0
            if not p["scene"]:
                beside.append({"id": p["id"], "name": p["name"], "place": [round(cx, 2), round(cy, 2), round(lo[2], 2)],
                               "size_mm": [round(hi[k] - lo[k], 2) for k in range(3)], "what": p["what"], "source": p["source"], "why": p["why"]})
                continue
            gname = "%s-%s" % (self.bid, p["id"])
            nodes = []
            for k, (sh, col) in enumerate(p["layers"] or [(p["shape"], p["colour"])]):
                local = sh.copy()
                local.translate(L.V(-cx, -cy, -lo[2]))
                nodes.append(("part:%s" % p["id"] + (":%s" % col if k else ""), local, col))
            gi = self._glb(os.path.join(pdir, gname + ".glb"), nodes, gname,
                           {"source": p["source"], "what": p["what"], "confirm": True})
            items.append({"id": p["id"], "ref": p["ref"] or ("boxes %s" % self.bid), "name": p["name"],
                          "glb": "boxes/parts/%s.glb" % gname, "place": [round(cx, 2), round(cy, 2), round(lo[2], 2)],
                          "size_mm": [round(hi[k] - lo[k], 2) for k in range(3)], "top": round(hi[2], 2),
                          "what": p["what"], "source": p["source"], "why": p["why"], "on": p["on"],
                          "bytes": gi["bytes"]})
        for e in self.extra:
            gname = "%s-%s" % (self.bid, e["id"])
            shutil.copyfile(e["src"], os.path.join(pdir, gname + ".glb"))
            lo_, hi_ = e["lo"], e["hi"]
            items.append({"id": e["id"], "ref": e["ref"] or ("boxes %s" % self.bid), "name": e["name"],
                          "glb": "boxes/parts/%s.glb" % gname,
                          "place": [round((lo_[0] + hi_[0]) / 2.0, 2), round((lo_[1] + hi_[1]) / 2.0, 2), round(lo_[2], 2)],
                          "size_mm": [round(hi_[k] - lo_[k], 2) for k in range(3)], "top": round(hi_[2], 2),
                          "what": e["what"], "source": e["source"], "why": e["why"], "on": e["on"],
                          "bytes": os.path.getsize(os.path.join(pdir, gname + ".glb"))})
        # a part this drawing no longer has leaves no glb behind for the app to ship (the quick plugs, the old studs)
        written = {os.path.basename(it["glb"]) for it in items}
        for f in os.listdir(pdir):
            if f.startswith(self.bid + "-") and f.endswith(".glb") and f not in written:
                os.remove(os.path.join(pdir, f))
        lo, hi = self.envelope()
        entry = {"glb": "boxes/%s.glb" % self.bid, "bytes": info["bytes"], "bbox_mm": [lo, hi],
                 "size_mm": {"x": round(hi[0] - lo[0], 1), "y": round(hi[1] - lo[1], 1), "z": round(hi[2] - lo[2], 1)},
                 "plate_mm": {"x": self.plate_w, "y": self.plate_d, "t": self.plate_t},
                 "nodes": {"case": [n for n, _, _ in self.case if n not in self.glb_skip], "inside": []},
                 "name": self.name, "holds": self.holds, "joins": self.joins, "where": self.where,
                 "items": items, "ports": self.ports, "beside": beside, "origin": self.origin_note, "confirm": True,
                 "drawn": {"script": self.script, "step": os.path.relpath(step, ROOT),
                           "built": datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()},
                 "notes": self.notes,
                 "source": "%s (box_cad.py): the CAD pass's drawing from its parameter table - every size a vendor's, "
                           "a datasheet's or an estimate as the table says; nothing measured (R11)" % self.script}
        with open(os.path.join(data, self.script + "-manifest.json"), "w") as fh:
            json.dump(entry, fh, indent=1, ensure_ascii=False)
            fh.write("\n")
        report = {"box": self.bid, "script": self.script, "built": entry["drawn"]["built"], "step": entry["drawn"]["step"],
                  "size_mm": entry["size_mm"], "plate_mm": entry["plate_mm"], "problems": self.problems, "notes": self.notes,
                  "params": [{"name": n, "value": v, "unit": u, "what": w, "confirm": c} for n, v, u, w, c in self.rows],
                  "parts": [{k: it[k] for k in ("id", "name", "place", "size_mm", "on", "source")} for it in items] + beside,
                  "ports": self.ports}
        with open(os.path.join(data, self.script + "-report.json"), "w") as fh:
            json.dump(report, fh, indent=1, ensure_ascii=False)
            fh.write("\n")
        return entry

    def print_report(self, entry):
        s = entry["size_mm"]
        print("%s (%s): %d parts, %d ports; envelope %.0f x %.0f x %.0f mm, plate %.0f x %.0f x %.0f" % (
            self.bid, self.name, len(entry["items"]), len(entry["ports"]), s["x"], s["y"], s["z"],
            self.plate_w, self.plate_d, self.plate_t))
        for it in entry["items"]:
            print("  %-14s %6.1f x %6.1f x %6.1f at (%7.1f, %7.1f, %5.1f)  %s" % (
                it["id"], it["size_mm"][0], it["size_mm"][1], it["size_mm"][2], it["place"][0], it["place"][1], it["place"][2], it["name"][:60]))
        for p in entry["ports"]:
            print("  port %-12s %-10s %s at (%s) facing %s" % (p["code"], p["kind"], p["variant"] or p["carries"][:40], ", ".join("%.0f" % v for v in p["place"]), p["face"]))
        for n in self.notes:
            print("  note: " + n)
        confirm = sum(1 for r in self.rows if r[4])
        print("  parameters: %d, of which %d confirm (estimates or vendor figures nobody has measured)" % (len(self.rows), confirm))
        print("  wrote %s, the manifest and the report in data/, the glbs under boxes/" % entry["drawn"]["step"])


def run(box, out_dir):
    """Check, then write; the exit code."""
    probs = box.check()
    if probs:
        print("%s: NOT built - %d problem(s):" % (box.bid, len(probs)))
        for p in probs:
            print("  " + p)
        return 1
    entry = box.write(out_dir)
    box.print_report(entry)
    return 0


def out_dir_from_argv():
    for i, a in enumerate(sys.argv):
        if a == "--out" and i + 1 < len(sys.argv):
            return os.path.abspath(sys.argv[i + 1])
    return OUT_DEFAULT


def vendor_shape(path):
    """A vendor STEP or IGES as one shape in its own frame, or None when it cannot be read."""
    Part = _fc()
    try:
        return Part.read(path)
    except Exception as e:  # noqa: BLE001
        print("vendor model %s not read: %s" % (os.path.basename(path), e))
        return None


def placed(shape, dx, dy, dz, rz=0.0):
    """A copy of a shape moved by (dx, dy, dz) after a turn of rz degrees about z through its origin."""
    s = shape.copy()
    if rz:
        s.rotate(L.V(0, 0, 0), L.V(0, 0, 1), rz)
    s.translate(L.V(dx, dy, dz))
    return s


def standin_hdp_receptacle(cx, y_wall, zc, wall_t, flange=50.8, r=21.4, depth=39.3, flange_t=2.54):
    """An HDP24 24-shell threaded receptacle in a wall at y_wall (its plug side +y): the round
    flange on the wall's outside, the threaded body through a D hole and on behind the wall, the
    jam nut on the inside (TE HDP24-24-XXP/SX, 00-CAR SP-8270)."""
    Part = _fc()
    fl = Part.makeCylinder(flange / 2.0, flange_t, L.V(cx, y_wall + wall_t, zc), L.V(0, 1, 0))
    body = Part.makeCylinder(r, depth + wall_t, L.V(cx, y_wall + wall_t - depth - wall_t, zc), L.V(0, 1, 0))
    nut = Part.makeCylinder(r + 5.0, 5.0, L.V(cx, y_wall - 5.0, zc), L.V(0, 1, 0))
    return fl.fuse(body).fuse(nut)


def standin_gland(cx, cy, z0, r=11.0, h=18.0, axis="z"):
    Part = _fc()
    if axis == "z":
        return Part.makeCylinder(r, h, L.V(cx, cy, z0))
    if axis == "y":
        return Part.makeCylinder(r, h, L.V(cx, cy, z0), L.V(0, 1, 0))
    return Part.makeCylinder(r, h, L.V(cx, cy, z0), L.V(1, 0, 0))


def stud(cx, cy, z0, base_w, base_d, base_h, r, h, base_colour="black"):
    """An insulated base with a threaded stud standing out of it: (base shape, stud shape)."""
    return cuboid(cx, cy, z0, base_w, base_d, base_h), cylinder(cx, cy, z0 + base_h, r, h)
