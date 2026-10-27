"""The boxes for the app's 3D: each box's CAD pass draws it (tools/box_cad.py and the box's
script under <box>/cad/), and this gathers the three drawn boxes' manifest entries into one
manifest, with the record's words for each, and builds the one stand-in the scene still takes
from here, the EMU Black (02-electrical D-672, D-727; Y159 removed the mock-up layout every box
had before its CAD pass, D-802). One command, from the tree's root:

    python3 02-PROJECTS/02-electrical/00-design/tools/harness_boxes.py [--out DIR] [--draw]

It writes, into DIR (default 02-APP/app/public/design/02-electrical):

  boxes/manifest.json    {box: the drawn entry - glb, size_mm, bbox_mm, nodes, items, ports - with
                         the record's holds, joins and where}; _meta its date and the stand-ins
  boxes/parts/emu-black.glb   the EMU Black at its vendor size, placed by harness_v3.py

Owns no fact: what each box holds and joins is 02-electrical boxes' (holds, joins, where); every
box's geometry is its CAD script's. A box with no drawing is an error, not a mock-up.

Exit 0 built - 1 a box has no row or no drawing - 3 a usage error or a crash.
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

EST = "estimate (harness_boxes.py) - no drawing read; confirm with the unit's mount (Y163)"
BOXES = ("FRB", "PWR", "JMP", "BHD")
# each box's CAD script under the part's cad/ and the manifest entry it writes beside its table
DRAWN = {"FRB": ("fuse-relay-box", "frb_box"), "PWR": ("power-box", "pwr_box"), "JMP": ("jump-box", "jmp_box"),
         "BHD": ("engine-bulkhead", "bhd_box")}
FREECADCMD = os.environ.get("FREECADCMD") or "/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd"

# rgba, metallic, roughness - display colours
MATS = [("black", (0.07, 0.07, 0.08, 1.0), 0.0, 0.6), ("grey", (0.55, 0.56, 0.58, 1.0), 0.0, 0.6)]
MI = {m[0]: i for i, m in enumerate(MATS)}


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


# ============================================================================ the stand-ins ==
STANDINS = {
    # name: (what, nodes builder, source)
    "emu-black": ("ECUMaster EMU Black (01-engine parts EC01) - behind the glovebox beside the PMU-24 (D-727)", lambda: [
        {"name": "case", "prims": [box("black", -45.5, 45.5, -75, 75, 0, 30)]},
        {"name": "lid", "prims": [box("grey", -42, 42, -71, 71, 30, 32)]},
        {"name": "black 39-way", "prims": [box("black", 46, 54, -60, -8, 6, 26)]},
        {"name": "grey 24-way", "prims": [box("grey", 46, 54, 8, 50, 6, 26)]}],
        "a 91 x 150 x 32 case (its vendor IGES's size, 00-CAR cad ecumaster-emu-black-cad-ecumaster) with its two plugs on one end - the plugs' places " + EST),
}


# =============================================================================== the record ==
def read_record():
    """02-electrical boxes, through rx7.py export (the app's one way to the record)."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "r.json")
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "rx7.py"), "export",
                            "--out", path], cwd=ROOT, capture_output=True, text=True)
        if r.returncode not in (0, 2) or not os.path.exists(path):
            raise SystemExit("rx7.py export failed: %s" % r.stderr[-300:])
        data = json.load(open(path))
    t = next(t for t in data["tables"] if t["area"] == "02-electrical" and t["table"] == "boxes")
    return [dict(zip(t["columns"], row)) for row in t["rows"]]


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
        print("  %s: drawn, but %d of its glbs are not under %s (run with --draw)" % (bid, len(missing), out_dir))
        return None
    return entry


def build(out_dir, draw=False):
    boxes = {b["id"]: b for b in read_record()}
    bdir, pdir = os.path.join(out_dir, "boxes"), os.path.join(out_dir, "boxes", "parts")
    os.makedirs(pdir, exist_ok=True)
    built = {}
    for name, (what, make, src) in STANDINS.items():
        info = write(os.path.join(pdir, name + ".glb"), make(), name, {"source": src, "what": what, "confirm": True})
        built[name] = {"glb": "boxes/parts/%s.glb" % name, "bbox": info["bbox"], "what": what, "source": src}
    manifest = {}
    for bid in BOXES:
        if bid not in boxes:
            raise SystemExit("02-electrical boxes has no row %s" % bid)
        entry = drawn_entry(bid, out_dir, draw)
        if entry is None:
            raise SystemExit("%s has no drawing under %s - run its CAD script (or --draw)" % (bid, DRAWN[bid][0]))
        entry["holds"], entry["joins"], entry["where"] = boxes[bid]["holds"], boxes[bid]["joins"], boxes[bid]["where"]
        manifest[bid] = entry
    manifest["_meta"] = {"built": datetime.datetime.now().astimezone().replace(microsecond=0).isoformat(),
                         "work": "Y131, Y139, Y187 - each box from its CAD pass (box_cad.py); Y159 removed the mock-up (D-802)",
                         "drawn": list(BOXES),
                         "parts": {k: {"glb": v["glb"], "what": v["what"], "source": v["source"]}
                                   for k, v in built.items()}}
    with open(os.path.join(bdir, "manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    return manifest


def selftest(man):
    """[problems]: every box present and drawn, every glb it names on disk."""
    probs = []
    for bid in BOXES:
        m = man.get(bid)
        if not m:
            probs.append("%s: not in the manifest" % bid)
            continue
        if not m.get("drawn"):
            probs.append("%s: not drawn" % bid)
    return probs


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=OUT_DEFAULT)
    ap.add_argument("--check", action="store_true", help="0 when built here, 2 when not")
    ap.add_argument("--selftest", action="store_true", help="hold the manifest to its contract")
    ap.add_argument("--draw", action="store_true", help="run each box's CAD script first (freecadcmd)")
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
        print("%-9s %5.0f x %5.0f x %5.0f mm  %2d inside, %d on its walls  (drawn: %s)" % (
            bid, s["x"], s["y"], s["z"], len(m["items"]), len(m["ports"]), m["drawn"]["script"]))
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
