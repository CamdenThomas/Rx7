"""bhd_box.py - the Engine Bulkhead drawn whole: the engine leg's one Deutsch DRB 102-way pair through its own hole in the
passenger firewall, beside the jump box (box BHD, housing DP-BHD; D-824 - until then it stood in the jump box's wall, D-808).

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/engine-bulkhead/cad/bhd_box.py [--out DIR]

Every figure is ../data/bhd_params.py's, which says where each came from:
  - TE's DRBF-1A flange on the firewall's bay face over the 121 x 71 cutout (SP-8315 / SP-8316), a closed-cell gasket under
    it; its four 10-14 thread-forming screws from the cabin through a 3 mm aluminium backing ring and the firewall into the
    flange's bosses - the ring spreads them over the thin steel (P318);
  - the DRB12-102PAE-L018 receptacle mated into the sleeve from the cabin, the cabin harness crimped into its back; the
    DRB16-102SAE-L018 plug mated from the bay on its jackscrew, the engine leg's (TE's models, as the FRB's pair);
  - each half's boot and its bundle drawn on a little: the cabin harness down behind the kick panel, the engine leg forward
    and down into the bay (the harness's, not the box's, D-812).
No wire crosses the firewall: each half comes from its own side and they meet in the one hole.

Writes through tools/box_cad.py: bhd_box.step beside this file, ../data/bhd_box-manifest.json and -report.json, and the app's
boxes/BHD.glb with a glb per part (harness_boxes.py's DRAWN); its port DP-BHD's two halves become the scene's connectors
(harness_v3.py). Frame: the flange's panel face at z 0, its centre at the origin, z into the engine bay, +x outboard, +y down
the firewall; the scene turns it onto the firewall (harness_v3.py's TOP_BOX). Owns no fact; nothing measured (R11).
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.abspath(os.path.join(DESIGN, "..", "..", ".."))
sys.path.insert(0, os.path.join(DESIGN, "tools"))
sys.path.insert(0, os.path.join(ROOT, "02-PROJECTS", "03-cad", "model"))
import box_cad as B  # noqa: E402
import frame  # noqa: E402
from cad_shapes import boot, matrix, soften, sweep, vendor  # noqa: E402

import Part  # noqa: E402
from FreeCAD import Vector as V  # noqa: E402

AREA = "02-PROJECTS/02-electrical"
PART_DIR = os.path.join(DESIGN, "engine-bulkhead")
LIB = os.path.join(ROOT, "02-PROJECTS", "03-cad", "model", "library", "electrical")


def params():
    spec = importlib.util.spec_from_file_location("bhd_params", os.path.join(PART_DIR, "data", "bhd_params.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def record():
    bx = frame.sql(AREA, "select id, name, holds, joins, \"where\" from boxes where id='BHD'")[0]
    hs = frame.sql(AREA, "select code, box_side, leg_side from housings where code='DP-BHD'")
    return bx, (hs[0] if hs else {"code": "DP-BHD", "box_side": "DRB12-102PAE-L018", "leg_side": "DRB16-102SAE-L018"})


def cub(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, at, h, d=(0, 0, 1)):
    return Part.makeCylinder(r, h, V(*at), V(*d))


def rrect_z(w, h, r, z0, z1):
    """A rounded rectangle w (x) by h (y) about the z axis, from z0 to z1 - a cutout or an outline."""
    s = cub(-w / 2.0 + r, w / 2.0 - r, -h / 2.0, h / 2.0, z0, z1).fuse(cub(-w / 2.0, w / 2.0, -h / 2.0 + r, h / 2.0 - r, z0, z1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            s = s.fuse(cyl(r, (sx * (w / 2.0 - r), sy * (h / 2.0 - r), z0), z1 - z0))
    return s.removeSplitter()


def main():
    m = params()
    P = m.values()
    rows = [(n, v, u, w, c) for n, v, u, w, c in m.TABLE]
    bx, hs = record()
    box = B.Box("BHD", bx["name"], PART_DIR, "bhd_box", P, rows, holds=bx["holds"], joins=bx["joins"], where=bx["where"],
                origin_note="the flange's panel face on the firewall, its centre; z into the engine bay, +x outboard (toward the "
                            "jump box), +y down the firewall")
    FL, FW = P["FLANGE_L"], P["FLANGE_W"]
    cw, ch, cr = P["CUTOUT"]
    sa, sb, sd = P["FLANGE_SCREWS"]
    gt, ft, rt = P["GASKET_T"], P["FIREWALL_T"], P["RING_T"]
    z_fw = -gt                                         # the firewall's bay face
    z_cab = -gt - ft                                   # its cabin face
    z_ring = z_cab - rt                                # the ring's cabin face
    zp_ = P["DRBF_PANEL_Z"]
    screws = [(sx * sa / 2.0, sy * sb / 2.0) for sx in (-1, 1) for sy in (-1, 1)]

    # ---- the backing ring (the box's plate): the flange's outline on the cabin face, the cutout through it, the screws' holes
    mg = P["RING_MARGIN"]
    ring = rrect_z(FL + 2 * mg, FW + 2 * mg, 6.0, z_ring, z_cab).cut(rrect_z(cw, ch, cr, z_ring - 1.0, z_cab + 1.0))
    ring = ring.cut(Part.makeCompound([cyl(sd / 2.0, (x, y, z_ring - 1.0), rt + 2.0) for (x, y) in screws]))
    box.plate(FL + 2 * mg, FW + 2 * mg, rt, colour="alu-brushed", name="case:ring")
    box.case[-1] = ("case:ring", ring, "alu-brushed")
    box.size = [FL, FW, 0.0]

    # ---- the gasket on the firewall's bay face, under the flange
    gk = rrect_z(FL, FW, 6.0, z_fw, 0.0).cut(rrect_z(cw, ch, cr, z_fw - 1.0, 1.0))
    gk = gk.cut(Part.makeCompound([cyl(sd / 2.0, (x, y, z_fw - 1.0), gt + 2.0) for (x, y) in screws]))
    box.add("GASKET", "the closed-cell gasket between the flange and the firewall's bay face (D-824, P318)", gk, "seal",
            what="seals the cutout round the flange's sleeve; the screws through it", source="a choice (GASKET_T)", on="beside")

    # ---- TE's DRBF-1A flange: its panel face at z 0, its sleeve back through the cutout into the cabin
    F = [[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, zp_]]
    drbf = B.vendor_shape(os.path.join(LIB, "deutsch-drbf-1a-te", "c-drbf-1a-99-3d.stp"))
    fl = drbf if drbf is not None else B.cuboid(0, 0, -P["FLANGE_T"], FL, FW, P["FLANGE_T"]).cut(
        B.cuboid(0, 0, -P["FLANGE_T"] - 1.0, cw - 6.0, ch - 6.0, P["FLANGE_T"] + 2.0))
    box.add("DRB-FLANGE", "the DRBF-1A flange on the firewall's bay face - the sleeve the receptacle and the plug mate in (D-824, P316)",
            matrix(F, fl), "drb", what="148 x 99 on the gasket, its sleeve through the firewall's 121 x 71 cutout into the cabin",
            source="TE's DRBF-1A model (03-cad deutsch-drbf-1a-te); SP-8315 / SP-8316", on="beside")

    # ---- the pair: the receptacle into the sleeve's back end from the cabin, the plug into its front end from the bay
    rec = vendor(os.path.join(LIB, "deutsch-drb12-102pae-l018-te", "c-drb12-102pae-l018-99-3d.stp"))
    plug = vendor(os.path.join(LIB, "deutsch-drb16-102sae-l018-te", "c-drb16-102sae-l018-99-3d.stp"))
    if rec is not None:
        rec = matrix([[-1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, P["RECEPT_COLLAR"] + zp_]], rec)
    if plug is not None:
        plug = matrix([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, P["PLUG_FRONT"] + zp_]], plug)
    rec_back = rec.BoundBox.ZMin if rec is not None else z_ring - 44.0
    plug_back = plug.BoundBox.ZMax if plug is not None else 72.0
    box.add("DRB-RECEPTACLE", "DP-BHD - the %s receptacle mated into the sleeve from the cabin, the cabin harness crimped into its "
            "back (P316, D-824)" % hs["box_side"], rec, "drb",
            what="the cabin harness's half of the engine leg's one joint", source="TE's model (03-cad deutsch-drb12-102pae-l018-te)",
            on="beside")
    box.add("DRB-PLUG", "DP-BHD - the %s plug on the engine harness, mated from the bay on its jackscrew (P316, D-824)" % hs["leg_side"],
            plug, "drb", what="the engine harness's half; 01-engine builds its side onto it",
            source="TE's model (03-cad deutsch-drb16-102sae-l018-te)", on="beside")
    box.port("DP-BHD", "drawn", [0.0, 0.0, (rec_back + plug_back) / 2.0], "+z",
             housing="DP-BHD", variant=hs["box_side"], plug=hs["leg_side"], parts=("DRB-RECEPTACLE", "DRB-PLUG"))

    # ---- the screws: from the cabin, through the ring, the firewall and the gasket into the flange's bosses
    hd, hh = P["SCREW_HEAD"]
    fx = []
    for (x, y) in screws:
        fx.append(soften(cyl(hd / 2.0, (x, y, z_ring - hh), hh), 0.0, 1.0))
        fx.append(cyl(sd / 2.0 - 0.9, (x, y, z_ring), P["SCREW_L"]))
    box.add("FIXINGS", "the flange's four 10-14 thread-forming screws from the cabin through the ring, the firewall and the gasket "
            "(2.26 N-m, SP-8315)", Part.makeCompound(fx), "zinc",
            what="the bulkhead held to the firewall; the ring spreads them over the thin steel (D-824)",
            source="TE's screws; their length SCREW_L estimate", on="beside")

    # ---- the boots and the bundles past them - the harness's, drawn on a little (D-812)
    bw, bh, br = P["BOOT_RECT"]
    rl = P["LEG_D"] / 2.0
    bl = P["BOOT_L"]
    rboot = boot((0.0, 0.0, rec_back + 1.0), (0, 0, -1), (1, 0, 0), bw, bh, br, (0.0, 0.0, rec_back - bl), rl + 1.0)
    pboot = boot((0.0, 0.0, plug_back - 1.0), (0, 0, 1), (1, 0, 0), bw, bh, br, (0.0, 0.0, plug_back + bl), rl + 1.0)
    st = P["STUB"]
    cabin = [(0.0, 0.0, rec_back - bl + 1.0), (0.0, 0.0, rec_back - bl - 20.0), (0.0, 30.0, rec_back - bl - 40.0),
             (0.0, st, rec_back - bl - 45.0)]
    bay = [(0.0, 0.0, plug_back + bl - 1.0), (0.0, 0.0, plug_back + bl + 25.0), (0.0, 30.0, plug_back + bl + 50.0),
           (0.0, st, plug_back + bl + 60.0)]
    box.add("BOOT-CABIN", "the receptacle's boot over its wire seal, the cabin harness out of it (D-824)", rboot, "shrink",
            what="the cabin harness's; it comes away with the receptacle", source="a choice (BOOT_*)", on="DRB-RECEPTACLE")
    box.add("BOOT-BAY", "the plug's boot over its wire seal, the engine leg out of it (D-824)", pboot, "shrink",
            what="the engine leg's", source="a choice (BOOT_*)", on="DRB-PLUG")
    box.add("LEG-OUT", "the harness past the bulkhead: the cabin harness down behind the kick panel, the engine leg forward and down "
            "into the bay, each drawn on %d mm (D-812)" % st, None, None,
            layers=[(Part.makeCompound([sweep(cabin, rl, bend=16.0), sweep(bay, rl, bend=16.0)]), "braid")],
            what="the harness's, not the box's", source="LEG_D estimate - L1's count (Y162)", on="beside", scene=False)

    # ---- what may touch: the pair in its sleeve, the gasket and the screws through what they hold
    for a_, b_ in (("DRB-RECEPTACLE", "DRB-PLUG"), ("DRB-RECEPTACLE", "DRB-FLANGE"), ("DRB-PLUG", "DRB-FLANGE"),
                   ("GASKET", "DRB-FLANGE"), ("FIXINGS", "DRB-FLANGE"), ("FIXINGS", "GASKET"), ("BOOT-CABIN", "DRB-RECEPTACLE"),
                   ("BOOT-BAY", "DRB-PLUG"), ("LEG-OUT", "BOOT-CABIN"), ("LEG-OUT", "BOOT-BAY"), ("LEG-OUT", "DRB-RECEPTACLE"),
                   ("LEG-OUT", "DRB-PLUG")):
        box.allow_touch(a_, b_)
    box.note("the flange %.0f x %.0f on the firewall's bay face over a %.0f x %.0f cutout; the receptacle %.0f mm into the cabin, the "
             "plug %.0f mm into the bay; the backing ring %.0f mm on the cabin face (D-824)"
             % (FL, FW, cw, ch, -rec_back, plug_back, rt))
    return B.run(box, B.out_dir_from_argv())


try:                                                  # freecadcmd runs this file as a script, not as __main__
    rc = main()
except SystemExit as e:
    rc = e.code if isinstance(e.code, int) else 1
except Exception:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    rc = 3
sys.stdout.flush()
os._exit(rc)
