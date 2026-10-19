"""The four boxes in 3D for the app - each from its CAD pass's drawing where one exists (DRAWN below:
tools/box_cad.py writes the same manifest entry and glbs), else a mock-up layout from the record (02-electrical D-672, work rows Y69, Y73, Y74,
Y75 at their first, mock-up level): the PMU box, the bin box, the bay junction and the amplifier
dock, each an enclosure with its lid, everything the record puts inside it laid out on its floor,
and its plugs and glands on one wall. One command, from the tree's root:

    python3 02-PROJECTS/02-electrical/00-design/tools/harness_boxes.py [--out DIR]

It writes, into DIR (default 02-APP/app/public/design/02-electrical):

  boxes/<BOX>.glb        the enclosure: nodes case:walls and case:lid (the part page's Case toggle)
  boxes/parts/<m>.glb    the generic insides no other builder draws: a mini-blade and a big fuse in
                         their holders, a smart switch and an H-bridge on their carriers, a stud, a
                         bus bar, a gland, a terminal strip, and each box's board
  boxes/manifest.json    {box: {glb, size_mm, bbox_mm, nodes, items: [...], ports: [...]}} - each
                         item its record id, name, model (a glb under the design folder), place in
                         the box's frame and size; each port a housing (its receptacle on the wall)
                         or a gland (a hard-wired bundle's way out), its place and which way it faces

Owns no fact. What is inside each box is the record's: 02-electrical fuses and relays (their `box`),
boxes.holds and boxes.joins (the rest, named in BOX_EXTRAS below, one line each with its words),
housings (which plugs are on the box). Every size is an estimate or a vendor's, said so per model;
every place is a judgement - a layout on the floor, not a design - and stays confirm until the CAD
pass designs the box (R11). The models under devices/ (harness_devices.py) are reused where one
exists (the battery, the disconnect, the Class-T, the MRBF, the MIDI, the relays, the amplifier).

The frame: mm, z up, x across the box, y toward its plug wall (+y), the floor's centre at the
origin. A receptacle's place puts its mating face out of the plug wall along +y; its plug mates it.

Exit 0 built - 1 the record is inconsistent (a box with no row, a fuse in a box the table lacks) -
3 a usage error or a crash.
"""
import argparse
import array
import datetime
import json
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(DESIGN, "..", "..", ".."))
OUT_DEFAULT = os.path.join(ROOT, "02-APP", "app", "public", "design", "02-electrical")
sys.path.insert(0, HERE)
import export_glb as G  # noqa: E402

EST = "estimate (harness_boxes.py) - no drawing read; confirm at the box's CAD pass"
PLATE = ("BAY-JCT",)                     # Y74: the bay junction is one plate, no enclosure
THROUGH_LID = {"DISCONNECT": 22.0}       # its knob's height above the lid (D-319): it stands on a riser
BOXES = ("DIST", "BIN-BOX", "BAY-JCT", "AMP-DOCK")
# a box the CAD pass has drawn (tools/box_cad.py): its script under the part's cad/ and the manifest
# entry it writes beside its parameter table; when the entry exists it replaces the layout below
DRAWN = {"DIST": ("distribution-panel", "panel"), "BIN-BOX": ("bin-box", "bin_box"),
         "BAY-JCT": ("bay-junction", "plate"), "AMP-DOCK": ("amp-dock", "dock")}
FREECADCMD = os.environ.get("FREECADCMD") or "/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd"
WALL, FLOOR, LID, MARGIN, GAP, HEADROOM = 3.0, 3.0, 4.0, 14.0, 10.0, 18.0

# rgba, metallic, roughness - display colours
MATS = [("wall", (0.20, 0.22, 0.25, 0.32), 0.1, 0.5), ("lid", (0.16, 0.17, 0.19, 0.55), 0.1, 0.5),
        ("floor", (0.12, 0.13, 0.15, 1.0), 0.1, 0.6), ("black", (0.07, 0.07, 0.08, 1.0), 0.0, 0.6),
        ("metal", (0.70, 0.70, 0.72, 1.0), 0.7, 0.35), ("copper", (0.72, 0.45, 0.22, 1.0), 0.7, 0.35),
        ("pcb", (0.08, 0.35, 0.18, 1.0), 0.0, 0.6), ("red", (0.75, 0.12, 0.10, 1.0), 0.0, 0.5),
        ("amber", (0.90, 0.60, 0.10, 1.0), 0.0, 0.5), ("blue", (0.15, 0.35, 0.80, 1.0), 0.0, 0.5),
        ("green", (0.15, 0.65, 0.25, 1.0), 0.0, 0.5), ("tan", (0.80, 0.70, 0.45, 1.0), 0.0, 0.6),
        ("violet", (0.55, 0.30, 0.75, 1.0), 0.0, 0.5), ("grey", (0.55, 0.56, 0.58, 1.0), 0.0, 0.6)]
MI = {m[0]: i for i, m in enumerate(MATS)}
# a blade fuse's colour by its rating (the ISO 8820-3 code): display only
BLADE = {"2": "grey", "3": "violet", "5": "tan", "7.5": "tan", "10": "red", "15": "blue",
         "20": "amber", "25": "grey", "30": "green", "40": "amber"}


# ================================================================================ geometry ==
def _quad(pos, nrm, idx, a, b, c, d, n):
    base = len(pos) // 3
    for p in (a, b, c, d):
        pos.extend(p)
        nrm.extend(n)
    idx.extend([base, base + 1, base + 2, base, base + 2, base + 3])


def box(mat, x0, x1, y0, y1, z0, z1):
    """A box as one primitive, each face flat."""
    pos, nrm, idx = array.array("f"), array.array("f"), []
    P = lambda x, y, z: (x, y, z)  # noqa: E731
    _quad(pos, nrm, idx, P(x0, y0, z0), P(x0, y1, z0), P(x1, y1, z0), P(x1, y0, z0), (0, 0, -1))
    _quad(pos, nrm, idx, P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1), (0, 0, 1))
    _quad(pos, nrm, idx, P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1), (0, -1, 0))
    _quad(pos, nrm, idx, P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1), P(x1, y1, z0), (0, 1, 0))
    _quad(pos, nrm, idx, P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1), P(x0, y1, z0), (-1, 0, 0))
    _quad(pos, nrm, idx, P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1), (1, 0, 0))
    return (MI[mat], pos, nrm, idx)


def cyl(mat, r, x, y, z0, z1, n=20, axis="z"):
    """A closed cylinder of radius r along z (or y) from z0 to z1, centred at (x, y)."""
    pos, nrm, idx = array.array("f"), array.array("f"), []

    def P(a, b, h):
        return (x + a, y + b, h) if axis == "z" else (x + a, h, y + b)

    def N(a, b, h):
        return (a, b, h) if axis == "z" else (a, h, b)
    for k in range(n):
        t0, t1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        c0, s0, c1, s1 = math.cos(t0), math.sin(t0), math.cos(t1), math.sin(t1)
        _quad(pos, nrm, idx, P(r * c0, r * s0, z0), P(r * c1, r * s1, z0), P(r * c1, r * s1, z1),
              P(r * c0, r * s0, z1), N((c0 + c1) / 2, (s0 + s1) / 2, 0))
        for h, sgn in ((z0, -1), (z1, 1)):
            base = len(pos) // 3
            for p in (P(0, 0, h), P(r * c0, r * s0, h), P(r * c1, r * s1, h)):
                pos.extend(p)
                nrm.extend(N(0, 0, sgn))
            idx.extend([base, base + 1, base + 2] if sgn > 0 else [base, base + 2, base + 1])
    return (MI[mat], pos, nrm, idx)


def write(path, nodes, name, extras):
    mats = [G.material(m[0], m[1], m[2], m[3]) for m in MATS]
    return G.write_glb(path, nodes, mats, name, extras=extras)


# ======================================================================== the generic insides ==
def _blade(colour):
    # a mini-blade (ATM) fuse standing in its holder cell: the cell 13 x 7 x 14, the fuse on top
    return [{"name": "holder", "prims": [box("black", -6.5, 6.5, -3.5, 3.5, 0, 14)]},
            {"name": "fuse", "prims": [box(colour, -5.45, 5.45, -1.9, 1.9, 14, 22.5)]}]


def _maxi(colour):
    # a MAXI fuse in its holder: the holder 34 x 14 x 20, the fuse 29.2 x 8.5 x 34 standing in it
    return [{"name": "holder", "prims": [box("black", -17, 17, -7, 7, 0, 20)]},
            {"name": "fuse", "prims": [box(colour, -14.6, 14.6, -4.25, 4.25, 20, 34)]}]


GENERIC = {
    # name: (what, nodes builder, source)
    "blade-fuse-tan": ("Mini-blade fuse (ATM) in its bank cell", lambda: _blade("tan"),
                       "ISO 8820-3 mini blade 10.9 x 3.8 x 16.3 (a fuse maker's sheet); the cell " + EST),
    "blade-fuse-red": ("Mini-blade fuse (ATM) in its bank cell", lambda: _blade("red"), "as blade-fuse-tan"),
    "blade-fuse-blue": ("Mini-blade fuse (ATM) in its bank cell", lambda: _blade("blue"), "as blade-fuse-tan"),
    "blade-fuse-amber": ("Mini-blade fuse (ATM) in its bank cell", lambda: _blade("amber"), "as blade-fuse-tan"),
    "blade-fuse-violet": ("Mini-blade fuse (ATM) in its bank cell", lambda: _blade("violet"), "as blade-fuse-tan"),
    "blade-fuse-grey": ("Mini-blade fuse (ATM) in its bank cell", lambda: _blade("grey"), "as blade-fuse-tan"),
    "blade-fuse-green": ("Mini-blade fuse (ATM) in its bank cell", lambda: _blade("green"), "as blade-fuse-tan"),
    "maxi-fuse-amber": ("MAXI fuse in its holder (the big-fuse bank)", lambda: _maxi("amber"),
                        "MAXI fuse 29.2 x 8.5 x 34 (ISO 8820-3); the holder " + EST),
    "maxi-fuse-grey": ("MAXI fuse in its holder (the big-fuse bank)", lambda: _maxi("grey"), "as maxi-fuse-amber"),
    "smart-switch": ("Smart high-side switch, PROFET class, on its carrier", lambda: [
        {"name": "carrier", "prims": [box("pcb", -9, 9, -7, 7, 0, 1.6)]},
        {"name": "chip", "prims": [box("black", -5, 5, -3, 3, 1.6, 4.0)]},
        {"name": "tab", "prims": [box("metal", -4, 4, 3, 6, 1.6, 2.2)]}],
        "a TO-263 class package on a 18 x 14 carrier - " + EST),
    "h-bridge": ("Half H-bridge, BTN8982 class, on its carrier", lambda: [
        {"name": "carrier", "prims": [box("pcb", -10, 10, -8, 8, 0, 1.6)]},
        {"name": "chip", "prims": [box("black", -5.2, 5.2, -5, 5, 1.6, 6.0)]}],
        "a TO-263-7 class package (BTN8982TA, 10.2 x 9.9) on a 20 x 16 carrier - " + EST),
    "stud": ("Bolted stud on an insulated base", lambda: [
        {"name": "base", "prims": [cyl("black", 11, 0, 0, 0, 10)]},
        {"name": "stud", "prims": [cyl("metal", 4, 0, 0, 10, 32, 12)]},
        {"name": "nut", "prims": [cyl("metal", 7, 0, 0, 24, 30, 6)]}],
        "an M8 class stud on a 22 mm base - " + EST),
    "jump-post": ("Covered positive jump post", lambda: [
        {"name": "base", "prims": [cyl("black", 16, 0, 0, 0, 12)]},
        {"name": "stud", "prims": [cyl("copper", 5, 0, 0, 12, 34, 12)]},
        {"name": "cover", "prims": [cyl("red", 14, 0, 0, 22, 46)]}],
        "a remote jump post with a red cover - " + EST),
    "gnd-bus": ("Ground bus bar", lambda: [
        {"name": "bar", "prims": [box("copper", -40, 40, -6, 6, 6, 9)]},
        {"name": "base", "prims": [box("black", -44, 44, -8, 8, 0, 6)]}] +
        [{"name": "screw %d" % (k + 1), "prims": [cyl("metal", 2.5, -32 + 16 * k, 0, 9, 13, 8)]}
         for k in range(5)],
        "a 5-way ground bus - " + EST),
    "gland": ("Cable gland: a hard-wired bundle's way out of the box", lambda: [
        {"name": "body", "prims": [cyl("black", 13, 0, 0, -6, 8, 24, axis="y")]},
        {"name": "nut", "prims": [cyl("black", 16, 0, 0, -10, -6, 6, axis="y")]}],
        "an M25 class gland - " + EST),
    "emu-black": ("ECUMaster EMU Black (01-engine parts EC01) - beside the distribution panel (D-674)", lambda: [
        {"name": "case", "prims": [box("black", -45.5, 45.5, -75, 75, 0, 30)]},
        {"name": "lid", "prims": [box("grey", -42, 42, -71, 71, 30, 32)]},
        {"name": "black 39-way", "prims": [box("black", 46, 54, -60, -8, 6, 26)]},
        {"name": "grey 24-way", "prims": [box("grey", 46, 54, 8, 50, 6, 26)]}],
        "a 91 x 150 x 32 case (its vendor IGES's size, 00-CAR cad ecumaster-emu-black-cad-ecumaster) with its two plugs on one end - the plugs' places " + EST),
    "battery-tray": ("Battery tray with its hold-down lip", lambda: [
        {"name": "tray", "prims": [box("black", -122, 122, -92, 92, 0, 4),
                                   box("black", -122, 122, -92, -88, 4, 24), box("black", -122, 122, 88, 92, 4, 24),
                                   box("black", -122, -118, -88, 88, 4, 24), box("black", 118, 122, -88, 88, 4, 24)]}],
        "a tray 4 mm round the Ionic S9's 230 x 170 base - " + EST),
    "strip": ("Terminal strip (the wake circuit and the pull-ups)", lambda: [
        {"name": "strip", "prims": [box("black", -30, 30, -8, 8, 0, 14)]}] +
        [{"name": "screw %d" % (k + 1), "prims": [cyl("metal", 2, -25 + 10 * k, 0, 14, 16, 8)]}
         for k in range(6)],
        "a 6-way strip - " + EST),
}


def board_nodes(w, d):
    return [{"name": "board", "prims": [box("pcb", -w / 2, w / 2, -d / 2, d / 2, 0, 1.6)]}]


def _bbox(nodes):
    lo, hi = [math.inf] * 3, [-math.inf] * 3
    for n in nodes:
        for (_, pos, _, _) in n["prims"]:
            for k in range(3):
                vals = pos[k::3]
                lo[k], hi[k] = min(lo[k], min(vals)), max(hi[k], max(vals))
    return [lo, hi]


# =============================================================================== the record ==
def read_record():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "r.json")
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "rx7.py"), "export",
                            "--out", path], cwd=ROOT, capture_output=True, text=True)
        if r.returncode not in (0, 2) or not os.path.exists(path):
            raise SystemExit("rx7.py export failed: %s" % r.stderr[-300:])
        data = json.load(open(path))
    out = {}
    for t in data["tables"]:
        if t["area"] == "02-electrical" and t["table"] in ("boxes", "fuses", "relays", "housings"):
            out[t["table"]] = [dict(zip(t["columns"], row)) for row in t["rows"]]
    return out


# What else each box holds, from boxes.holds / boxes.joins (the words quoted), that no table
# lists row by row: (id, name, model, why). A model is a GENERIC name, or devices/<name> (the
# devices builder's).
BOX_EXTRAS = {
    "DIST": [
        ("BOARD", "The distribution panel's small board (P244): the A8 wake stage, the bias and series resistors, the diodes, the TVS", "board", "boxes.holds: one small board (P244) - D-689"),
        ("FEED-STUD", "The 2 AWG feed stud (C03 in from the bin box, C10 to the PMU's stud)", "stud", "boxes.holds: the feed stud"),
        ("GND-BAR", "The ground bar (N57, N58 out on 4 AWG, D-677)", "gnd-bus", "boxes.holds: the ground bar"),
        ("K11-SOCKET", "K11's panel socket (P006)", "devices/socket-micro-iso-panel", "boxes.holds: three single sockets (P006) - K11, K13, K16"),
        ("K13-SOCKET", "K13's panel socket (P006)", "devices/socket-micro-iso-panel", "boxes.holds: three single sockets (P006) - K11, K13, K16"),
        ("K16-SOCKET", "K16's panel socket (P006)", "devices/socket-micro-iso-panel", "boxes.holds: three single sockets (P006) - K11, K13, K16"),
        ("TVS", "The main-feed TVS (P136), on the small board", "strip", "boxes.holds: the main-feed TVS (P136)"),
    ],
    "BIN-BOX": [
        ("BATTERY-TRAY", "The battery's tray and hold-down", "battery-tray", "Y73: a mock-up round the Ionic S9 and its tray"),
        ("BATTERY", "Ionic S9 LiFePO4 battery (00-CAR planned P-002)", "devices/battery-ionic-s9", "boxes.joins: two booted battery leads tightened onto the battery's brass terminals"),
        ("DISCONNECT", "Master disconnect (P049), its knob through the lid", "devices/disconnect", "boxes.holds: the master disconnect, its knob through the lid"),
        ("NEG-BUS", "The negative bus", "gnd-bus", "boxes.holds: a negative bus"),
        ("STUD-C03", "Stud: the 2 AWG PMU feed (C03)", "stud", "boxes.joins: four bolted studs under the lid"),
        ("STUD-C04", "Stud: the 1/0 starter feed (C04)", "stud", "boxes.joins"),
        ("STUD-C11", "Stud: the 1/0 cranking return (C11)", "stud", "boxes.joins"),
        ("STUD-C05", "Stud: the chassis bond to the rear ground stud (C05)", "stud", "boxes.joins"),
    ],
    "BAY-JCT": [
        ("JUMP-POST", "The covered positive jump post", "jump-post", "boxes.holds: the covered positive jump post"),
        ("GND-POST", "The ground post, bonded to the engine block", "stud", "boxes.holds: the ground post beside it"),
        ("K9-SOCKET", "K9's weatherproof socket (P005)", "devices/socket-mini-weatherproof", "boxes.holds: the start relay K9"),
    ],
    "AMP-DOCK": [
        ("AMP", "DSP amplifier (DV60, luxury LP57 - not picked; the largest class)", "devices/amplifier", "boxes.holds: the DSP amplifier"),
        ("UPMIX", "Upmix board (DV66, luxury LP56) - the dock's connector board", "devices/upmix-box", "boxes.holds: the home-built upmix (LP56) built as its connector board"),
    ],
}
# a fuse's or relay's model from its row's words
FUSE_MODEL = (("mini-blade", "blade"), ("big-fuse", "maxi"), ("MIDI", "devices/midi-block"),
              ("Class-T", "devices/class-t-block"), ("MRBF", "devices/mrbf-holder"),
              ("inline", "devices/inline-atc-sealed"))


def fuse_model(f):
    loc = f.get("location") or ""
    for key, m in FUSE_MODEL:
        if key in loc or key == f["id"]:
            if m == "blade":
                amps = (f.get("rating") or "").split(" ")[0]
                return "blade-fuse-%s" % BLADE.get(amps, "tan")
            if m == "maxi":
                return "maxi-fuse-%s" % ("amber" if (f.get("rating") or "").startswith("40") else "grey")
            return m
    return "devices/inline-atc-sealed"


def relay_model(r):
    t = r.get("type") or ""
    if "H-bridge" in t:
        return "h-bridge"
    if "Smart high-side" in t:
        return "smart-switch"
    if "mini ISO" in t:
        return "devices/relay-mini-iso-sealed"
    return "devices/relay-micro-iso"


# ================================================================================= building ==
def _pack(items, width):
    """Lay items (key, w, d) in rows along x wrapping at `width`; returns {key: (cx, cy)} with
    the block centred on the origin, and the block's (w, d)."""
    rows, row, x = [], [], 0.0
    for it in items:
        if row and x + it[1] > width:
            rows.append(row)
            row, x = [], 0.0
        row.append(it)
        x += it[1] + GAP
    if row:
        rows.append(row)
    out, y, wmax = {}, 0.0, 0.0
    for row in rows:
        x, depth = 0.0, max(it[2] for it in row)
        for key, w, d in row:
            out[key] = [x + w / 2.0, y + depth / 2.0]
            x += w + GAP
        wmax = max(wmax, x - GAP)
        y += depth + GAP
    dmax = y - GAP
    return {k: (v[0] - wmax / 2.0, v[1] - dmax / 2.0) for k, v in out.items()}, (wmax, dmax)


def drawn_entry(bid, out_dir, draw=False):
    """The CAD pass's manifest entry for a box, or None. With `draw`, its script is run first
    (freecadcmd) so the entry and the glbs are fresh."""
    part, name = DRAWN[bid]
    script = os.path.join(DESIGN, part, "cad", name + ".py")
    mpath = os.path.join(DESIGN, part, "data", name + "-manifest.json")
    if not os.path.exists(script):
        return None
    if draw:
        if not os.path.exists(FREECADCMD):
            raise SystemExit("--draw needs freecadcmd at %s (or FREECADCMD)" % FREECADCMD)
        r = subprocess.run([FREECADCMD, script, "--out", out_dir], cwd=ROOT, capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit("%s refused (rc %d):\n%s" % (os.path.relpath(script, ROOT), r.returncode, (r.stdout + r.stderr)[-1200:]))
    if not os.path.exists(mpath):
        return None
    entry = json.load(open(mpath))
    missing = [f for f in [entry["glb"]] + [it["glb"] for it in entry["items"]] if not os.path.exists(os.path.join(out_dir, f))]
    if missing:
        print("  %s: drawn, but %d of its glbs are not under %s (run with --draw): the layout below stands in" % (bid, len(missing), out_dir))
        return None
    return entry


def build(out_dir, draw=False):
    rec = read_record()
    cman = json.load(open(os.path.join(out_dir, "connectors", "manifest.json")))
    dman = json.load(open(os.path.join(out_dir, "devices", "manifest.json")))
    dmodels = dman["_meta"]["models"]
    pmu_path = os.path.join(out_dir, "pmu.glb")
    bdir, pdir = os.path.join(out_dir, "boxes"), os.path.join(out_dir, "boxes", "parts")
    os.makedirs(pdir, exist_ok=True)
    boxes = {b["id"]: b for b in rec["boxes"]}
    built = {}
    for name, (what, make, src) in GENERIC.items():
        nodes = make()
        info = write(os.path.join(pdir, name + ".glb"), nodes, name,
                     {"source": src, "what": what, "confirm": True})
        built[name] = {"glb": "boxes/parts/%s.glb" % name, "bbox": info["bbox"],
                       "bytes": info["bytes"], "what": what, "source": src}

    def model_info(m):
        if m.startswith("devices/"):
            k = m[8:]
            if k not in dmodels:
                raise SystemExit("devices/manifest.json has no model %s" % k)
            return {"glb": "devices/%s.glb" % k, "bbox": dmodels[k]["bbox"],
                    "what": k, "source": "devices/manifest.json %s (harness_devices.py)" % k}
        if m == "pmu":
            lo, hi = G.glb_bbox(pmu_path)
            return {"glb": "pmu.glb", "bbox": [lo, hi], "what": "PMU-24",
                    "source": "ECUMaster's PMU-24 STEP (pmu.glb, export_glb.py)"}
        return built[m]

    manifest = {}
    for bid in BOXES:
        if bid not in boxes:
            raise SystemExit("02-electrical boxes has no row %s" % bid)
        entry = drawn_entry(bid, out_dir, draw)
        if entry is not None:
            entry["holds"], entry["joins"], entry["where"] = boxes[bid]["holds"], boxes[bid]["joins"], boxes[bid]["where"]
            manifest[bid] = entry
            continue
        items = []
        for f in sorted((f for f in rec["fuses"] if f.get("box") == bid),
                        key=lambda f: (fuse_model(f), int("".join(c for c in f["id"] if c.isdigit()) or 0))):
            items.append({"ref": "fuses %s" % f["id"], "id": f["id"],
                          "name": "%s %s - %s" % (f["id"], f.get("rating") or "no fuse",
                                                  G._short(f.get("feeds") or f.get("location") or "")[:60]),
                          "model": fuse_model(f), "why": "02-electrical fuses %s (box %s)" % (f["id"], bid)})
        for r in rec["relays"]:
            if r.get("box") != bid:
                continue
            items.append({"ref": "relays %s" % r["id"], "id": r["id"],
                          "name": "%s - %s" % (r["id"], G._short(r.get("function") or "")[:70]),
                          "model": relay_model(r), "why": "02-electrical relays %s (box %s)" % (r["id"], bid)})
        for (iid, name, m, why) in BOX_EXTRAS[bid]:
            items.append({"ref": "boxes %s" % bid, "id": iid, "name": name, "model": m, "why": why})
        # the board stands under the switches, a relay in its socket; the other items on the floor
        on_board = [it for it in items if it["model"] in ("smart-switch", "h-bridge")]
        socketed = {it["id"] for it in items if any(o["id"] == it["id"] + "-SOCKET" for o in items)}
        socketed |= {it["id"] for it in items if it["id"].endswith("-TRAY")}   # under what it holds
        floor = [it for it in items if it not in on_board and it["model"] != "board"
                 and it["id"] not in socketed]
        board_item = next((it for it in items if it["model"] == "board"), None)
        if board_item is not None:
            pos, (bw, bd) = _pack([(it["id"], 22.0, 18.0) for it in on_board], 130.0)
            bw, bd = bw + 16.0, bd + 16.0
            bname = "%s-board" % bid.lower()
            info = write(os.path.join(pdir, bname + ".glb"), board_nodes(bw, bd), bname,
                         {"source": EST, "confirm": True})
            built[bname] = {"glb": "boxes/parts/%s.glb" % bname, "bbox": info["bbox"],
                            "bytes": info["bytes"], "what": "the box's board", "source": EST}
            board_item["model"] = bname
            floor.insert(0, board_item)
            for it in on_board:
                it["on_board"] = pos[it["id"]]
        items.sort(key=lambda it: 0 if it["id"].endswith("-SOCKET") else 1)
        tray = {it["id"][:-5]: it for it in items if it["id"].endswith("-TRAY")}
        sizes = {}
        for it in floor:
            lo, hi = model_info(it["model"])["bbox"]
            sizes[it["id"]] = (hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
            if it["id"] in tray:                 # its tray's footprint and its own height above it
                tl, th = model_info(tray[it["id"]]["model"])["bbox"]
                sizes[it["id"]] = (th[0] - tl[0], th[1] - tl[1], hi[2] - lo[2] + 4.0)
            if it["id"] in THROUGH_LID:          # only what stands below the lid counts
                sizes[it["id"]] = (sizes[it["id"]][0], sizes[it["id"]][1], 0.0)
        area = sum(s[0] * s[1] for s in sizes.values())
        width = max(max(s[0] for s in sizes.values()), math.sqrt(area) * 1.5)
        pos, (fw, fd) = _pack([(it["id"], sizes[it["id"]][0], sizes[it["id"]][1]) for it in floor], width)
        # the plug wall: the box's housings (receptacles) and its glands
        ports = []
        for h in rec["housings"]:
            if h.get("box") != bid or bid in ("CU", "DU", "CUR"):
                continue
            if h.get("box_side") == "hard-wired":
                ports.append({"code": h["code"], "kind": "gland", "model": "gland", "housing": h["code"]})
            else:
                ports.append({"code": h["code"], "kind": "receptacle", "variant": h["box_side"],
                              "plug": h["leg_side"], "housing": h["code"]})
        if bid == "DIST":
            # the hard-wired links that leave with a plug only at their far end (boxes.joins)
            ports.append({"code": "DIST-DROPS", "kind": "gland", "model": "gland", "housing": "",
                          "carries": "the links to DP-ICU, DP-DCU, DP-DCU-P, DP-CUR, L3-SD, L3-SP, D1, "
                                     "D2, DP-DIAG, L3-BLW, L3-MOD (boxes.joins)"})
            # the PMU-24's and the ECU's own leads, from outside the box (D-674)
            ports.append({"code": "PMU-LEAD", "kind": "gland", "model": "gland", "housing": "",
                          "carries": "the PMU-24's 39-way lead (D-674)", "wall": "-x"})
            ports.append({"code": "ECU-LEAD", "kind": "gland", "model": "gland", "housing": "",
                          "carries": "the EMU Black's two leads (D-674)", "wall": "-y"})
        if bid in ("BIN-BOX", "BAY-JCT"):
            ports.append({"code": "%s-CABLES" % bid, "kind": "gland", "model": "gland", "housing": "",
                          "carries": "the heavy cables (boxes.joins)"})

        def port_w(p):
            if p.get("wall"):
                return -GAP                     # on another wall: takes no room on this one
            if p["kind"] == "gland":
                return 34.0
            b = cman[p["variant"]]["bbox_mm"]
            return b[1][0] - b[0][0]
        pw = sum(port_w(p) for p in ports) + GAP * max(0, len(ports) - 1)
        W = max(fw, pw) + 2 * MARGIN + 2 * WALL
        D = fd + 2 * MARGIN + 2 * WALL
        tall = max(max(s[2] for s in sizes.values()), max(
            (cman[p["variant"]]["bbox_mm"][1][2] - cman[p["variant"]]["bbox_mm"][0][2])
            for p in ports if p["kind"] == "receptacle") if any(p["kind"] == "receptacle" for p in ports) else 0)
        H = tall + HEADROOM + FLOOR
        plate = bid in PLATE          # Y74: one plate, its parts covered on it, no enclosure
        x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2
        wh = 10.0 if plate else H          # a plate's lip, an enclosure's walls
        walls = [box("floor", x0, x1, y0, y1, 0, FLOOR),
                 box("wall", x0, x1, y0, y0 + WALL, FLOOR, wh), box("wall", x0, x1, y1 - WALL, y1, FLOOR, wh),
                 box("wall", x0, x0 + WALL, y0 + WALL, y1 - WALL, FLOOR, wh),
                 box("wall", x1 - WALL, x1, y0 + WALL, y1 - WALL, FLOOR, wh)]
        lid = [] if plate else [box("lid", x0 - 1, x1 + 1, y0 - 1, y1 + 1, H, H + LID)]
        info = write(os.path.join(bdir, "%s.glb" % bid),
                     [{"name": "case:walls", "prims": walls}] + ([{"name": "case:lid", "prims": lid}] if lid else []),
                     bid, {"source": "harness_boxes.py from 02-electrical boxes %s" % bid, "confirm": True})
        placed = []
        tops = {}
        for it in items:
            mi = model_info(it["model"])
            lo, hi = mi["bbox"]
            if "on_board" in it:
                bx, by = pos[board_item["id"]]
                cx, cy = it["on_board"]
                at = [bx + cx - (lo[0] + hi[0]) / 2, by + cy - (lo[1] + hi[1]) / 2, FLOOR + 1.6 - lo[2]]
            elif it["id"].endswith("-TRAY") and it["id"][:-5] in pos:
                cx, cy = pos[it["id"][:-5]]
                at = [cx - (lo[0] + hi[0]) / 2, cy - (lo[1] + hi[1]) / 2, FLOOR - lo[2]]
            elif it["id"] + "-SOCKET" in pos:      # a relay sits in its socket
                cx, cy = pos[it["id"] + "-SOCKET"]
                at = [cx - (lo[0] + hi[0]) / 2, cy - (lo[1] + hi[1]) / 2, None]
            else:
                cx, cy = pos[it["id"]]
                at = [cx - (lo[0] + hi[0]) / 2, cy - (lo[1] + hi[1]) / 2, FLOOR - lo[2]]
                if it["id"] == "BATTERY":            # the battery stands in its tray
                    at[2] += 4.0
                if it["id"] in THROUGH_LID:          # its knob through the lid (D-319): on a riser
                    at[2] = H + LID + THROUGH_LID[it["id"]] - hi[2]
            if at[2] is None:
                sock = next(o for o in placed if o["id"] == it["id"] + "-SOCKET")
                at[2] = sock["top"] - lo[2] - 4.0 if lo[2] >= 0 else sock["top"] - 2.0
            placed.append({"id": it["id"], "ref": it["ref"], "name": it["name"], "glb": mi["glb"],
                           "place": [round(v, 2) for v in at],
                           "size_mm": [round(hi[k] - lo[k], 2) for k in range(3)],
                           "top": round(at[2] + hi[2], 2),
                           "what": mi["what"], "source": mi["source"], "why": it["why"]})
        # the ports along the plug wall (+y), mid-height
        x = -pw / 2.0
        zc = FLOOR + (min(wh, H) - FLOOR) / 2.0 if not plate else FLOOR + 20.0
        port_out = []
        for p in ports:
            w = port_w(p)
            q = dict(p)
            if p["kind"] == "gland":
                q["glb"] = built["gland"]["glb"]
            if p.get("wall") == "-x":             # a lead from a unit beside the box
                q["place"] = [round(x0, 2), 0.0, round(zc, 2)]
                q["face"] = "-x"
                port_out.append(q)
                continue
            if p.get("wall") == "-y":
                q["place"] = [round(x0 + 60.0, 2), round(y0, 2), round(zc, 2)]
                q["face"] = "-y"
                port_out.append(q)
                continue
            q["place"] = [round(x + w / 2.0, 2), round(y1, 2), round(zc, 2)]
            q["face"] = "+y"
            if p["kind"] == "gland":
                q["glb"] = built["gland"]["glb"]
            port_out.append(q)
            x += w + GAP
        manifest[bid] = {"glb": "boxes/%s.glb" % bid, "bytes": info["bytes"], "bbox_mm": info["bbox"],
                         "size_mm": {"x": round(W, 1), "y": round(D, 1), "z": round(H + LID, 1)},
                         "nodes": {"case": ["case:walls", "case:lid"], "inside": []},
                         "name": boxes[bid]["name"], "holds": boxes[bid]["holds"], "joins": boxes[bid]["joins"],
                         "where": boxes[bid]["where"], "items": placed, "ports": port_out,
                         "origin": "the floor's centre; x across, +y the plug wall, z up",
                         "confirm": True,
                         "source": "harness_boxes.py: a mock-up from 02-electrical boxes, fuses, relays "
                                   "and housings - the layout a judgement, every size an estimate or a "
                                   "vendor's (confirm until the box's CAD pass)"}
    manifest["_meta"] = {"built": datetime.datetime.now().astimezone().replace(microsecond=0).isoformat(),
                         "work": "Y69 Y73 Y74 Y75 - drawn boxes from their CAD pass (box_cad.py), the rest at mock-up level (D-672)",
                         "drawn": [b for b in BOXES if manifest[b].get("drawn")],
                         "parts": {k: {"glb": v["glb"], "what": v["what"], "source": v["source"]}
                                   for k, v in built.items()}}
    with open(os.path.join(bdir, "manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    return manifest


def selftest(man):
    """[problems]: every item inside its box's floor, no two floor items overlapping, every port on
    a wall, every glb on disk."""
    probs = []
    for bid in BOXES:
        m = man[bid]
        if m.get("drawn"):
            continue                        # its own script checked it (box_cad.py)
        sx, sy = m["size_mm"]["x"] / 2.0, m["size_mm"]["y"] / 2.0
        boxes = []
        for it in m["items"]:
            x, y = it["place"][0], it["place"][1]
            w, d = it["size_mm"][0] / 2.0, it["size_mm"][1] / 2.0
            if abs(x) > sx + 1 or abs(y) > sy + 1:
                probs.append("%s: %s stands outside the box" % (bid, it["id"]))
            boxes.append((it["id"], x, y, it["size_mm"], it["place"][2]))
        for i, a in enumerate(boxes):
            for b in boxes[i + 1:]:
                if a[4] > 3.5 or b[4] > 3.5 or "-SOCKET" in a[0] + b[0] or "-TRAY" in a[0] + b[0]:
                    continue                    # on a board, a socket, a tray or a riser
                if abs(a[1] - b[1]) * 2 < (a[3][0] + b[3][0]) - 0.5 and abs(a[2] - b[2]) * 2 < (a[3][1] + b[3][1]) - 0.5:
                    probs.append("%s: %s and %s overlap" % (bid, a[0], b[0]))
        for p in m["ports"]:
            x, y = p["place"][0], p["place"][1]
            if not (abs(abs(y) - sy) < 1.5 or abs(abs(x) - sx) < 1.5):
                probs.append("%s: port %s is on no wall" % (bid, p["code"]))
    return probs


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=OUT_DEFAULT)
    ap.add_argument("--check", action="store_true", help="0 when built here, 2 when not")
    ap.add_argument("--selftest", action="store_true", help="hold the layout to its contract")
    ap.add_argument("--draw", action="store_true", help="run each drawn box's CAD script first (freecadcmd)")
    a = ap.parse_args(argv)
    if a.check:
        return 0 if os.path.exists(os.path.join(a.out, "boxes", "manifest.json")) else 2
    if a.selftest:
        probs = selftest(json.load(open(os.path.join(a.out, "boxes", "manifest.json"))))
        for p in probs:
            print("  " + p)
        print("selftest: %s" % ("%d problem(s)" % len(probs) if probs else "passed"))
        return 1 if probs else 0
    man = build(os.path.abspath(a.out), draw=a.draw)
    probs = selftest(man)
    for p in probs:
        print("  problem: " + p)
    for bid in BOXES:
        m = man[bid]
        s = m["size_mm"]
        print("%-9s %5.0f x %5.0f x %5.0f mm  %2d inside, %d on its wall%s" % (
            bid, s["x"], s["y"], s["z"], len(m["items"]), len(m["ports"]),
            "  (drawn: %s)" % m["drawn"]["script"] if m.get("drawn") else "  (mock-up layout)"))
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
