"""pwr_box.py - the Power Box drawn whole, inside and out (PWR plan 6 and 7 of 9, Y138 / Y139; D-729, D-787, D-788, D-791 to D-794).

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/power-box/cad/pwr_box.py [--out DIR]

One sealed box in the passenger-side cargo bin round the battery and everything that serves it (D-729), every part to its
maker's dimensioned drawing where one was found (../data/pwr_box_params.py says which, per figure):
  - the Ionic battery in the middle, its posts' clamps and boots, its label; the steel clamp bar on two M8 bolts up from
    the backing plate under the bin's floor (D-063, D-791), a rim in the floor at its base;
  - the JL VX800/8i (luxury LP57) standing on its connection edge as the +y wall, its anodised shell the outside, sealed
    round, screwed through its corner holes into the aluminium spine whose foot is bolted down;
  - the fuse bay at +x: the Blue Sea 9003e rear-mounted through the lid with its knob above, the 2151 on its output stud
    with the starter's MRBF and the amplifier's F34, the 5007100 Class-T along the far wall, the negative bus;
  - every connector on the +x wall, the one facing the passenger side (D-792): the four SurLok Plus receptacles with their
    right-angle plugs mated (red C03, C04; black C11, C05), L4-AMP in the top corner above the upmix board and F38;
  - every heavy conductor on its lugs, washers and nuts; the line-level and speaker leads along the amplifier's inner
    side, under its plugs; outside, each heavy run drawn on in black braided sleeve with its colour's heat-shrink and a
    label band (D-794), then left to the backbone;
  - the printed ASA box (D-794) with its layer lines, the lid on two quarter-turns, a warning printed on its top and the
    legend - every fuse and plug from the record - on its underside.

Writes through tools/box_cad.py: pwr_box.step beside this file, ../data/pwr_box-manifest.json and -report.json, and
the app's boxes/PWR.glb with a glb per part (harness_boxes.py's DRAWN). L4-AMP is the box's port: the scene puts its
two halves on the +x wall (harness_v3.py). Frame: box_cad's - the floor plate's centre at the origin, z up from its
underside. Owns no fact; nothing measured (R11).
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.abspath(os.path.join(DESIGN, "..", "..", ".."))
sys.path.insert(0, os.path.join(DESIGN, "tools"))
sys.path.insert(0, os.path.join(ROOT, "02-PROJECTS", "03-cad", "model"))
import box_cad as B  # noqa: E402
import frame  # noqa: E402
from cad_shapes import (NUT, WASHER, hex_prism, nut, orient, ring_lug, soften, sweep, text_solid, washer)  # noqa: E402

import Part  # noqa: E402
from FreeCAD import Vector as V  # noqa: E402

PART_DIR = os.path.join(DESIGN, "power-box")
# a heavy conductor by its gauge: its outside, its ring lug's palm and barrel, its stud's thread (the lug's hole)
GAUGE = {"1/0": {"od": 12.5, "palm": 9.0, "barrel": 13.5, "blen": 20.0},
         "2": {"od": 10.0, "palm": 7.5, "barrel": 10.5, "blen": 18.0},
         "4": {"od": 8.0, "palm": 6.5, "barrel": 8.5, "blen": 16.0}}
THREAD = {"M10": 5.0, "M8": 4.2, "M6": 3.3}         # a ring lug's hole radius on 3/8, 5/16 and 1/4 studs


def params():
    spec = importlib.util.spec_from_file_location("pwr_box_params", os.path.join(PART_DIR, "data", "pwr_box_params.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def record():
    bx = frame.sql("02-PROJECTS/02-electrical", "select id, name, holds, joins, \"where\" from boxes where id='PWR'")[0]
    hs = frame.sql("02-PROJECTS/02-electrical", "select code, box_side, leg_side from housings where code='L4-AMP'")[0]
    fs = frame.sql("02-PROJECTS/02-electrical", "select id, rating, label from fuses where box='PWR'")
    return bx, hs, fs


def main():
    m = params()
    P = m.values()
    rows = [(n, v, u, w, c) for n, v, u, w, c in m.TABLE]
    bx, hs, fuses = record()
    box = B.Box("PWR", bx["name"], PART_DIR, "pwr_box", P, rows, holds=bx["holds"], joins=bx["joins"], where=bx["where"],
                origin_note="the floor's centre; x along the battery toward the fuse bay (+x faces the passenger side), "
                            "+y the amplifier's wall, z up")
    BL, BW, BH = P["BATTERY_L"], P["BATTERY_W"], P["BATTERY_H"]
    wt, ft, lt = P["WALL_T"], P["FLOOR_T"], P["LID_T"]
    HI = BH + P["TOP_CLEAR"]                          # the interior's height
    x0, x1 = -P["SIGNAL"], BL + P["BAY"]              # the interior along x
    ya = BW + P["AMP_GAP"]                            # the amplifier's inner face
    y1 = ya + P["AMP_T"]                              # its outer face: the box's +y outside
    ox0, ox1, oy0, oy1 = x0 - wt, x1 + wt, -wt, y1
    cxo, cyo = (ox0 + ox1) / 2.0, (oy0 + oy1) / 2.0

    def q(x, y, z):                                   # the packing's frame -> box_cad's
        return (x - cxo, y - cyo, z + ft)

    def cub(x0_, x1_, y0_, y1_, z0_, z1_):
        a, b = q(x0_, y0_, z0_), q(x1_, y1_, z1_)
        return Part.makeBox(b[0] - a[0], b[1] - a[1], b[2] - a[2], V(*a))

    def cyl(r, x, y, z, h, d=(0, 0, 1)):
        return Part.makeCylinder(r, h, V(*q(x, y, z)), V(*d))

    def print_on(text, at, normal, right, h, depth=0.05):
        """White print standing `depth` proud of a face: centred at `at` (packing frame), reading along `right`."""
        t = text_solid(text, 0.0, 0.0, depth, h, depth + 0.05)
        return orient(t, q(*at), normal, right) if t is not None else None

    def stack(stud, z_face, up, lugs, size, nut_after=True):
        """Ring lugs on a stud from its face at z_face, `up` +1 (the stud points up) or -1, then a washer and a nut:
        lugs [(gauge, barrel direction (dx, dy))] -> (lugs' shapes, shrinks, hardware, each lug's barrel tip)."""
        z = z_face
        L, Sh, Hw, tips = [], [], [], []
        for gauge, bdir in lugs:
            g = GAUGE[gauge]
            t = 2.4 if gauge == "1/0" else 2.0
            lug, shrink, tip = ring_lug(THREAD[size], g["palm"], t, g["barrel"], g["blen"])
            org = q(stud[0], stud[1], z + up * t)
            zdir = (0, 0, -up)
            L.append(orient(lug, org, zdir, (bdir[0], bdir[1], 0)))
            Sh.append(orient(shrink, org, zdir, (bdir[0], bdir[1], 0)))
            n = math.hypot(*bdir)
            ux, uy = bdir[0] / n, bdir[1] / n
            tips.append((org[0] + ux * tip[0], org[1] + uy * tip[0], org[2] - up * tip[2]))
            z += up * t
        if nut_after:
            w_ = washer(size)
            w_.translate(V(*q(stud[0], stud[1], z if up > 0 else z - WASHER[size][2])))
            z += up * WASHER[size][2]
            n_ = nut(size)
            n_.translate(V(*q(stud[0], stud[1], z if up > 0 else z - NUT[size][1])))
            Hw += [w_, n_]
        return L, Sh, Hw, tips

    W, D = ox1 - ox0, oy1 - oy0
    box.plate(W, D, ft, colour="asa", name="case:floor")
    i_f = [c[0] for c in box.case].index("case:floor")
    rt, rh = P["RIM_T"], P["RIM_H"]                   # the rim round the battery's base, moulded in the floor
    rim = cub(-rt, 0.0, 0.0, BW, 0.0, rh).fuse(cub(BL, BL + rt, 0.0, BW, 0.0, rh))
    box.case[i_f] = ("case:floor", box.case[i_f][1].fuse(rim).removeSplitter(), "asa")

    # ---- the walls, open where the amplifier is the wall; the lid with the switch's hole, two quarter-turns, its prints
    amp_x0, amp_x1 = 0.0, P["AMP_L"]                 # the amplifier from the battery's -x end to past its +x end, into the bay
    aw = P["AMP_W"]
    st = P["SPINE_T"]                                 # the amplifier stands on the spine's foot
    walls = [cub(ox0, ox1, oy0, 0.0, 0.0, HI), cub(ox0, x0, 0.0, oy1, 0.0, HI), cub(x1, ox1, 0.0, oy1, 0.0, HI),
             cub(x0, amp_x0, y1 - wt, y1, 0.0, HI), cub(amp_x1, x1, y1 - wt, y1, 0.0, HI),
             cub(amp_x0, amp_x1, y1 - wt, y1, st + aw + P["SEAL_T"], HI)]
    shell = walls[0]
    for w_ in walls[1:]:
        shell = shell.fuse(w_)
    disc_c = (BL + 52.0, 50.0)                        # the switch by the + post, clear of the clamp bar's end
    qp_z = P["QP_Z"]
    QPS = [("QP-C03", "red", "C03", "2", "the FRB's feed"), ("QP-C04", "red", "C04", "1/0", "the starter feed"),
           ("QP-C11", "black", "C11", "1/0", "the cranking return"), ("QP-C05", "black", "C05", "1/0", "the chassis bond")]
    for _id, _c, cid, _g, _w in QPS:                  # the receptacles' holes in the +x wall
        sz = P["QP_SIZE"][cid]
        shell = shell.cut(cyl(P["QP_BODY_D"][sz] / 2 + 0.5, x1 - 1.0, P["QP_Y"][cid], qp_z, wt + 2.0, (1, 0, 0)))
    hdp_c = (x1, y1 - wt - 24.0, 185.0)               # L4-AMP in the +x wall's top corner on the amplifier's side (D-792)
    shell = shell.cut(cyl(P["HDP_BODY_R"] + 0.6, x1 - 1.0, hdp_c[1], hdp_c[2], wt + 2.0, (1, 0, 0)))
    box.case.append(("case:walls", shell.removeSplitter(), "asa"))
    lid = soften(cub(ox0, ox1, oy0, oy1, HI, HI + lt), 3.0, 1.0)
    lid = lid.cut(cyl(P["LID_HOLE"] / 2, disc_c[0], disc_c[1], HI - 1.0, lt + 2.0))
    QT = ((x0 + 10.0, y1 - 30.0), (x1 - 18.0, 120.0))  # diagonal corners, clear of the knob, its flange and L4-AMP
    for qx, qy in QT:
        lid = lid.cut(cyl(P["QT_R"] + 0.3, qx, qy, HI + lt - 1.6, 2.0))
    box.case.append(("case:lid", lid.removeSplitter(), "asa"))
    # the lid's prints: a warning on top by the plugs, the legend underneath from the record (D-729)
    top_print = [print_on("POWER BOX  PWR", (x1 - 60.0, 150.0, HI + lt), (0, 0, 1), (0, 1, 0), 6.0),
                 print_on("SWITCH OFF BEFORE ANY PLUG", (x1 - 40.0, 150.0, HI + lt), (0, 0, 1), (0, 1, 0), 3.2)]
    fz = {f["id"]: f for f in fuses}
    legend = ["POWER BOX - PWR"]
    for fid, what in (("Class-T", "C03 to the FRB"), ("MRBF", "C04 to the starter"), ("F34", "C13 to the amplifier"),
                      ("F38", "the upmix board")):
        if fid in fz:
            legend.append("%s  %s  %s" % (fid, (fz[fid]["rating"] or "").replace(" ", ""), what))
    legend += ["PLUGS: C03 FEED  C04 STARTER  C11 RETURN  C05 BOND", "L4-AMP: SPEAKERS, LINE-LEVEL, REMOTE",
               "SWITCH OFF BEFORE ANY PLUG IS PULLED"]
    under = []
    for i, line in enumerate(legend):                 # read from below: the text mirrored, facing down
        t = print_on(line, (BL / 2.0 + 20.0, 125.0 - i * 8.0, HI), (0, 0, -1), (-1, 0, 0), 4.2 if i else 6.0)
        if t is not None:
            under.append(t)
    box.add("LID-PRINT", "the lid's prints: the warning on top, the legend underneath from the record (D-729, D-793)", None, None,
            layers=[(Part.makeCompound([t for t in top_print if t is not None] + under), "white")],
            what="printed white on the satin black: every fuse and plug by its id", source="fuses (box PWR), D-793",
            on="beside")
    gasket = cub(amp_x0 - 1.5, amp_x1 + 1.5, y1 - wt, y1, st - 0.5, st + aw + P["SEAL_T"]).cut(
        cub(amp_x0 + 1.5, amp_x1 - 1.5, y1 - wt - 1.0, y1 + 1.0, st + 1.5, st + aw))
    box.add("SEAL", "the gasket round the amplifier's shell where it is the box's wall (D-729)", gasket, "seal",
            what="the seal between the shell and the box", source="a choice (SEAL_T)", on="beside")

    # ---- the battery: the Ionic S9H, its posts along the -y edge, + at the bay's end; its label; the clamps and boots
    batt = soften(cub(0.0, BL, 0.0, BW, 0.0, BH), 6.0, 2.0)
    batt = batt.cut(cub(8.0, BL - 8.0, 8.0, BW - 8.0, BH - 2.0, BH + 1.0)).fuse(cub(10.0, BL - 10.0, 10.0, BW - 10.0, BH - 2.0, BH - 1.0))
    label = cub(26.0, BL - 26.0, -0.3, 0.0, 34.0, 156.0)
    ins = P["POST_INSET"]
    posts = {"+": (BL - ins, ins), "-": (ins, ins)}
    post_sh = [Part.makeCone(P["POST_R"] + 0.9, P["POST_R"], P["POST_H"], V(*q(px, py, BH - 2.0))) for px, py in posts.values()]
    prints = [print_on("IONIC", (BL / 2.0, -0.3, 118.0), (0, -1, 0), (1, 0, 0), 20.0),
              print_on("LITHIUM  12V  40Ah", (BL / 2.0, -0.3, 92.0), (0, -1, 0), (1, 0, 0), 8.0),
              print_on("LiFePO4  -  BLUETOOTH MONITORED", (BL / 2.0, -0.3, 74.0), (0, -1, 0), (1, 0, 0), 5.0),
              print_on("+", (posts["+"][0], posts["+"][1] + 24.0, BH - 1.0), (0, 0, 1), (1, 0, 0), 10.0),
              print_on("-", (posts["-"][0], posts["-"][1] + 24.0, BH - 1.0), (0, 0, 1), (1, 0, 0), 10.0)]
    box.add("BATTERY", "Ionic IC-12V40-S9H LiFePO4 battery (00-CAR planned P-002)", None, None,
            layers=[(batt, "black"), (label, "ionic-blue"), (Part.makeCompound(post_sh), "tin"),
                    (Part.makeCompound([t for t in prints if t is not None]), "white")],
            what="the car's one battery, its posts along the -y edge (+ at the bay's end - confirm)",
            source="00-CAR SP-8264 (229 x 173 x 188); its look the maker's listing", on="plate")
    clamps, boots, clamp_studs = [], [], {}
    for k, (px, py) in posts.items():                 # an SAE clamp on each post with its 3/8 take-off stud (P095), booted
        ring = cyl(P["POST_R"] + 5.0, px, py, BH - 2.0 + 2.0, 12.0).cut(cyl(P["POST_R"] + 0.3, px, py, BH - 2.0, 16.0))
        dx = -1.0 if k == "+" else 1.0                # the take-off toward the battery's middle
        tongue = cub(min(px, px + dx * 26.0), max(px, px + dx * 26.0), py - 8.0, py + 8.0, BH + 2.0, BH + 6.0)
        sx_ = px + dx * 20.0
        clamp_studs[k] = (sx_, py)
        clamps.append(ring.fuse(tongue).fuse(cyl(4.76, sx_, py, BH + 6.0, 14.0)))
        boots.append((soften(cub(min(px, sx_) - 13.0, max(px, sx_) + 13.0, py - 15.0, py + 15.0, BH - 1.0, BH + 24.0), 4.0, 6.0)
                      .cut(cub(min(px, sx_) - 11.0, max(px, sx_) + 11.0, py - 13.0, py + 13.0, BH - 2.0, BH + 22.0)), k))
    box.add("POST-CLAMPS", "the battery's SAE post clamps, each with its 3/8 take-off stud (P095)", Part.makeCompound(clamps), "tin",
            what="the posts' clamps; C12 and the battery's - lead on their studs", source="P095; a class figure", on="BATTERY")
    box.add("POST-BOOTS", "the posts' red and black boots (P094) - on whenever nobody is working on a post (D-235)", None, None,
            layers=[(Part.makeCompound([b for b, k in boots if k == "+"]), "plug-red"),
                    (Part.makeCompound([b for b, k in boots if k == "-"]), "plug-black")],
            what="rubber boots over each clamp and its lug", source="P094", on="BATTERY")

    # ---- holding it all down (D-063): a steel backing plate under the bin's floor; the battery's clamp bar on two M8 bolts
    #      up from it; the box's floor on three more, two of them through the spine's foot
    bd = P["BOLT_D"]
    zb = -ft - P["BIN_SHEET"] - P["BACKING_T"]        # the backing plate's underside, in the packing's frame
    hy = BW / 2.0 + 10.0
    hb = [(-9.0, hy), (BL + 8.0, hy)]                 # the clamp's bolts: in the -x end and in the bay, clear of the rim
    bar = soften(cub(-13.0, BL + 13.0, hy - P["HOLD_W"] / 2, hy + P["HOLD_W"] / 2, BH, BH + P["HOLD_T"]), 0.0, 1.0)
    for (bxh, _) in hb:
        bar = bar.cut(cyl(bd / 2 + 0.3, bxh, hy, BH - 1.0, P["HOLD_T"] + 2.0))
    hw = []
    for (bxh, byh) in hb:
        hw.append(cyl(bd / 2, bxh, byh, zb - 6.0, BH + P["HOLD_T"] - zb + 16.0))
        w_ = washer("M8")
        w_.translate(V(*q(bxh, byh, BH + P["HOLD_T"])))
        n_ = nut("M8")
        n_.translate(V(*q(bxh, byh, BH + P["HOLD_T"] + 1.6)))
        hd = hex_prism(13.0, 5.3)
        hd.translate(V(*q(bxh, byh, zb - 5.3)))
        hw += [w_, n_, hd]
    box.add("HOLD-DOWN", "the battery's clamp: a steel bar across its top on two M8 grade-8 bolts up from the backing plate (D-063, P057)",
            None, None, layers=[(bar, "steel"), (Part.makeCompound(hw), "zinc")],
            what="holds the battery to the car, not to the box: a crash load goes into the plate under the floor",
            source="D-063, P057 (M8 grade 8, nyloc, fender washers); the bar a choice (HOLD_*)", on="BATTERY")
    sp_y0 = BW + 1.0                                  # the spine: 1 mm off the battery, the amplifier screwed to it
    spine = cub(-2.0, P["AMP_L"] + 2.0, sp_y0, sp_y0 + st, 0.0, P["SPINE_H"])
    spine = spine.fuse(cub(-2.0, P["AMP_L"] + 2.0, sp_y0, y1 - wt - 0.5, 0.0, st))
    spine = spine.fuse(cub(P["AMP_L"] + 2.0, P["AMP_L"] + 30.0, ya, y1 - wt - 0.5, 0.0, st))   # past the Class-T's end
    amp_holes = [(amp_x0 + (P["AMP_L"] - P["AMP_HOLES"][0]) / 2 + i * P["AMP_HOLES"][0],
                  st + (aw - P["AMP_HOLES"][1]) / 2 + j * P["AMP_HOLES"][1]) for i in (0, 1) for j in (0, 1)]
    fb = [(40.0, (ya + y1) / 2.0, "csk"), (P["AMP_L"] + 18.0, (ya + y1) / 2.0, "hex"), (x0 + 9.0, 12.0, "hex")]
    for (fx_, fy_, _k) in fb[:2]:
        spine = spine.cut(cyl(bd / 2 + 0.3, fx_, fy_, -1.0, st + 2.0))
    box.add("SPINE", "the spine: 3 mm aluminium between the battery and the amplifier, its foot under the amplifier and bolted down",
            spine, "alu-brushed", what="the amplifier's four corner screws go into it; the battery's +y side rests on it",
            source="P092's 3 mm stock; a choice", on="plate")
    fw = []
    for (fx_, fy_, kind) in fb:                       # the floor's three bolts, nyloc under the plate
        top = st if fy_ > BW else 0.0
        fw.append(cyl(bd / 2, fx_, fy_, zb - 10.0, top - zb + 10.0))
        if kind == "csk":
            fw.append(Part.makeCone(bd / 2, bd, min(st, 2.9), V(*q(fx_, fy_, top - min(st, 2.9)))))
        else:
            hd = hex_prism(13.0, 5.3)
            hd.translate(V(*q(fx_, fy_, top)))
            fw.append(hd)
        n_ = nut("M8")
        n_.translate(V(*q(fx_, fy_, zb - 6.5)))
        fw.append(n_)
    for (sx_, sz_) in amp_holes:                      # the amplifier's corner screws, M5 from outside into PEM nuts in the spine
        fw.append(cyl(2.5, sx_, y1 - 1.0, sz_, y1 - 1.0 - sp_y0, (0, -1, 0)))
        fw.append(cyl(4.3, sx_, y1 - 2.6, sz_, 2.6, (0, 1, 0)))
    box.add("FLOOR-BOLTS", "the box's three M8 grade-8 floor bolts into the backing plate, and the amplifier's four M5 corner screws",
            Part.makeCompound(fw), "zinc", what="the box held to the car: two through the spine's foot, one in the -x end's corner",
            source="D-063, P057", on="beside")
    bp = cub(x0, x1, 4.0, y1 - 6.0, zb, zb + P["BACKING_T"])
    for (hx_, hy_) in hb + [(f[0], f[1]) for f in fb]:
        bp = bp.cut(cyl(bd / 2 + 0.5, hx_, hy_, zb - 1.0, P["BACKING_T"] + 2.0))
    box.add("BACKING-PLATE", "the steel backing plate under the bin's floor - every bolt's load into it, never the sheet alone (D-063, P092)",
            bp, "steel", what="3 mm steel under the car's floor, the box's footprint; the bin's floor sheet between it and the box",
            source="D-063, P092 - look under the floor before drilling (E8)", on="beside")

    # ---- the amplifier: standing on its connection edge-up as the +y wall, its power end at the bay
    shellA = soften(cub(amp_x0, amp_x1, ya, y1, st, st + aw), 8.0)
    fins = []
    for k in range(13):                               # the shell's ribs on its outer face
        fx = amp_x0 + 18.0 + k * (P["AMP_L"] - 36.0) / 12.0
        fins.append(cub(fx - 1.5, fx + 1.5, y1 - 2.5, y1, st + 12.0, st + aw - 12.0))
    shellA = shellA.cut(Part.makeCompound(fins))
    logo = cyl(30.0, P["AMP_L"] / 2.0, y1 - 1.0, st + aw / 2.0, 0.8, (0, 1, 0))
    caps = [cyl(6.0, hx_, y1 - 1.2, hz_, 1.0, (0, 1, 0)) for hx_, hz_ in amp_holes]   # JL's corner caps over the screws
    amp_print = [print_on("JL AUDIO", (P["AMP_L"] / 2.0, y1 - 0.2, st + aw / 2.0 - 42.0), (0, 1, 0), (-1, 0, 0), 9.0),
                 print_on("VX800/8i", (P["AMP_L"] / 2.0 + 95.0, y1 - 0.2, st + 20.0), (0, 1, 0), (-1, 0, 0), 5.0)]
    plugs = []
    pz = st + aw
    pw = P["AMP_PLUG_H"]
    xp = amp_x1 - P["AMP_POWER_X"]
    plugs.append(cub(xp - 25.0, xp + 25.0, ya + 8.0, y1 - 8.0, pz, pz + pw))                    # the power plug
    xd = amp_x1 - P["AMP_DSUB_X"]
    plugs.append(cub(xd - 28.0, xd + 28.0, ya + 12.0, y1 - 12.0, pz, pz + pw - 6.0))           # the 25-pin harness head
    xs = amp_x1 - P["AMP_SPK_X"]
    plugs.append(cub(xs - 30.0, xs + 30.0, ya + 10.0, y1 - 10.0, pz, pz + pw - 4.0))           # the speaker harnesses
    box.add("AMP", "JL Audio VX800/8i 8-channel DSP amplifier (DV60, luxury LP57), its shell the +y wall", None, None,
            layers=[(shellA, "anodised"), (logo, "alu-brushed"), (Part.makeCompound(caps), "anodised"),
                    (Part.makeCompound(plugs), "black"), (Part.makeCompound([t for t in amp_print if t is not None]), "white")],
            what="standing on its connection edge, every plug reachable from the lid; its shell's outer face in the bin's air (D-794)",
            source="JL's connection guide VX800/8i_MAN_041118 (287 x 168 x 54; 00-CAR SP-8346)", on="SPINE")

    # ---- the switch: Blue Sea 9003e rear-mounted through the lid (its 3-5/8 hole), its body and studs hanging below
    dcx, dcy = disc_c
    lobe = P["DISC_LOBE"]
    zf = HI - P["DISC_H"]                            # the body's stud face
    body = cyl(P["DISC_R"], dcx, dcy, zf, P["DISC_H"] - 6.0)
    flange = soften(cub(dcx - lobe / 2, dcx + lobe / 2, dcy - lobe / 2, dcy + lobe / 2, HI - 6.0, HI), 10.0)
    for i in (-1, 1):
        for j in (-1, 1):
            flange = flange.cut(cyl(3.3, dcx + i * P["DISC_HOLES"] / 2, dcy + j * P["DISC_HOLES"] / 2, HI - 7.0, 8.0))
    bezel = cyl(P["DISC_R"] - 1.0, dcx, dcy, HI, lt + 2.0)
    sp = P["DISC_STUD_PITCH"]
    s_in, s_out = (dcx, dcy - sp / 2.0), (dcx, dcy + sp / 2.0)
    studs = [cyl(P["DISC_STUD_R"], s[0], s[1], zf - P["DISC_STUD_H"], P["DISC_STUD_H"]) for s in (s_in, s_out)]
    knob = cyl(P["KNOB_R"], dcx, dcy, HI + lt + 2.0, 6.0)
    knob = knob.fuse(soften(cub(dcx - 9.0, dcx + 9.0, dcy - P["KNOB_R"] + 4.0, dcy + P["KNOB_R"] - 4.0, HI + lt + 8.0,
                                HI + lt + P["KNOB_H"]), 0.0, 3.0))
    screws = [cyl(5.0, dcx + i * P["DISC_HOLES"] / 2, dcy + j * P["DISC_HOLES"] / 2, HI + lt, 2.0) for i in (-1, 1) for j in (-1, 1)]
    dprint = [print_on("OFF", (dcx - 30.0, dcy, HI + lt + 2.0), (0, 0, 1), (0, 1, 0), 4.5),
              print_on("ON", (dcx + 30.0, dcy, HI + lt + 2.0), (0, 0, 1), (0, 1, 0), 4.5),
              print_on("BLUE SEA SYSTEMS", (dcx, dcy - 38.0, HI + lt + 2.0), (0, 0, 1), (1, 0, 0), 2.6)]
    box.add("DISCONNECT", "Blue Sea 9003e master disconnect (P049), rear-mounted through the lid, its red knob above it (D-319)", None, None,
            layers=[(body.fuse(flange), "black"), (bezel, "black"), (Part.makeCompound(studs), "tin"), (knob, "knob-red"),
                    (Part.makeCompound(screws), "zinc"), (Part.makeCompound([t for t in dprint if t is not None]), "white")],
            what="the one switch that kills the car, on the + side; the 2151 on its output stud",
            source="Blue Sea 9003e instructions (00-CAR S-694): 92.08 round, 76.20 holes, 40.39 behind the panel", on="beside")
    # the 2151 on the output stud, hanging below with its two fuse studs down; the MRBF and F34 fuses on them
    ml, mw_ = P["MRBF_L"], P["MRBF_W"]
    zp1 = zf - 0.5                                    # its bus plate against the switch's stud face, the nut under it
    plate = cub(dcx - mw_ / 2, dcx + mw_ / 2, s_out[1] - 10.0, s_out[1] - 10.0 + ml, zp1 - P["MRBF_PLATE"], zp1)
    plate = plate.cut(cyl(4.9, s_out[0], s_out[1], zp1 - 4.0, 6.0))
    m_ins = soften(cub(dcx - mw_ / 2, dcx + mw_ / 2, s_out[1] + 6.0, s_out[1] - 10.0 + ml, zp1 - P["MRBF_PLATE"] - P["MRBF_INS"],
                       zp1 - P["MRBF_PLATE"]), 2.0)
    zi = zp1 - P["MRBF_PLATE"] - P["MRBF_INS"]
    fsy = [s_out[1] + 12.0, s_out[1] + 12.0 + P["MRBF_STUD_PITCH"]]
    fstuds = [cyl(P["MRBF_STUD_R"], dcx, y_, zi - P["MRBF_STUD_H"], P["MRBF_STUD_H"]) for y_ in fsy]
    box.add("MRBF-HOLDER", "Blue Sea 2151 dual MRBF block (P051) on the switch's output stud (D-560)", None, None,
            layers=[(plate, "tin"), (m_ins, "black"), (Part.makeCompound(fstuds), "tin")],
            what="the starter's MRBF and the amplifier's F34, straight off the switch",
            source="Blue Sea 2151 drawing (00-CAR S-695): 88.5 x 20, its studs 44.5 at 56.5", on="DISCONNECT")
    zfz = zi - 6.0
    for fid, y_ in (("MRBF", fsy[0]), ("F34", fsy[1])):
        body_f = soften(cub(dcx - 9.5, dcx + 9.5, y_ - 19.0, y_ + 19.0, zfz, zi), 1.5).cut(cyl(4.4, dcx, y_, zfz - 1.0, 8.0))
        window = cub(dcx - 6.0, dcx + 6.0, y_ - 14.0, y_ - 6.0, zfz - 0.2, zfz + 0.2)
        rating = (fz.get(fid, {}).get("rating") or "").replace(" ", "")
        tp = print_on(rating, (dcx, y_ + 10.0, zfz), (0, 0, -1), (-1, 0, 0), 3.5)
        box.add(fid, "%s - the %s MRBF terminal fuse on the 2151 (%s)" % (fid, rating or "-", "the starter" if fid == "MRBF" else "the amplifier"),
                None, None, layers=[(body_f, "amber-clear"), (window, "tin")] + ([(tp, "white")] if tp is not None else []),
                what="a terminal fuse on its stud, its element seen in its window", source="fuses %s; the MRBF class's size" % fid,
                on="MRBF-HOLDER")
    # the Class-T along the far wall past the spine, its studs under its cover; the negative bus beside the clamp's bolt
    ctx0, ctx1 = x1 - 2.2 - P["CLASST_W"], x1 - 2.2
    ccx = (ctx0 + ctx1) / 2.0
    cl = P["CLASST_L"]
    base = soften(cub(ctx0, ctx1, 0.0, cl, 0.0, 6.0), 6.0)
    for i in (-1, 1):
        for j in (-1, 1):
            base = base.cut(cyl(3.3, ccx + j * P["CLASST_HOLES"][1] / 2, cl / 2 + i * P["CLASST_HOLES"][0] / 2, -1.0, 8.0))
    core = cub(ctx0 + 6.0, ctx1 - 6.0, 22.0, cl - 22.0, 6.0, P["CLASST_STUD_Z"])
    ct_y = {"out": 36.0, "fa": 70.0, "fb": cl - 70.0, "in": cl - 36.0}           # its cable and fuse studs along it
    ct_studs = [cyl(3.17, ccx, y_, P["CLASST_STUD_Z"], 14.0) for y_ in ct_y.values()]
    fuse_t = cyl(13.0, ccx, ct_y["fa"] - 4.0, P["CLASST_STUD_Z"] + 4.0, ct_y["fb"] - ct_y["fa"] + 8.0, (0, 1, 0))
    cover = soften(cub(ctx0 + 1.0, ctx1 - 1.0, 12.0, cl - 12.0, P["CLASST_STUD_Z"], P["CLASST_H"]), 4.0, 6.0).cut(
        cub(ctx0 + 3.0, ctx1 - 3.0, 14.0, cl - 14.0, P["CLASST_STUD_Z"] - 1.0, P["CLASST_H"] - 2.5))
    for y_ in (ct_y["out"], ct_y["in"]):              # the cover's cable notches over the cable studs, on the bay's side
        cover = cover.cut(cub(ctx0 - 1.0, ctx0 + 6.0, y_ - 9.0, y_ + 9.0, P["CLASST_STUD_Z"], P["CLASST_STUD_Z"] + 20.0))
    cprint = [print_on("FOR CLASS T FUSE", (ccx, cl / 2 + 10.0, P["CLASST_H"]), (0, 0, 1), (0, 1, 0), 3.2),
              print_on("110A-200A", (ccx, cl / 2 - 6.0, P["CLASST_H"]), (0, 0, 1), (0, 1, 0), 3.2),
              print_on("BLUE SEA", (ccx, cl / 2 - 40.0, P["CLASST_H"]), (0, 0, 1), (0, 1, 0), 3.0)]
    box.add("Class-T", "Blue Sea 5007100 Class-T block with its cover, the 150 A fuse in it (P047) - the PMU system's main fuse",
            None, None, layers=[(base.fuse(core), "black"), (Part.makeCompound(ct_studs), "tin"), (fuse_t, "tin"), (cover, "black"),
                                (Part.makeCompound([t for t in cprint if t is not None]), "white")],
            what="C01 in from the switch at its far end, C03 out to its red plug at its near end",
            source="Blue Sea 5007100 drawing (00-CAR S-696): 177.8 x 50.8 x 58.4", on="plate")
    nb_x0 = BL + 16.0
    nbw = P["NEGBUS_W"]
    nbl, nby0 = P["NEGBUS_L"], 4.0
    nb = soften(cub(nb_x0, nb_x0 + nbw, nby0, nby0 + nbl, 0.0, 4.0), 6.0)          # its flanged base, the holes in its ends
    nb = nb.fuse(soften(cub(nb_x0 + 3.0, nb_x0 + nbw - 3.0, nby0 + 14.0, nby0 + nbl - 14.0, 4.0, P["NEGBUS_H"] - 4.0), 3.0))
    for j in (-1, 1):
        nb = nb.cut(cyl(2.6, nb_x0 + nbw / 2, nby0 + nbl / 2 + j * P["NEGBUS_HOLES"] / 2, -1.0, 6.0))
    nb_pts = [(nb_x0 + nbw / 2, nby0 + nbl / 2 + (k - 1.5) * P["NEGBUS_PITCH"]) for k in range(4)]
    nb_studs = [cyl(3.97, x_, y_, P["NEGBUS_H"], P["NEGBUS_STUD_H"]) for x_, y_ in nb_pts]
    nb_screws = [cyl(4.5, nb_x0 + nbw / 2, nby0 + nbl / 2 + j * P["NEGBUS_HOLES"] / 2, 4.0, 2.5) for j in (-1, 1)]
    box.add("NEG-BUS", "Blue Sea 2127 MaxiBus, 250 A - the negative bus, the box's star: the battery's -, C14, the bond and return plugs (D-274)",
            None, None,
            layers=[(nb, "black"), (cub(nb_x0 + 5, nb_x0 + nbw - 5, nby0 + 16.0, nby0 + nbl - 16.0, P["NEGBUS_H"] - 4, P["NEGBUS_H"]), "tin"),
                    (Part.makeCompound(nb_studs), "tin"), (Part.makeCompound(nb_screws), "zinc")],
            what="four 5/16 studs on a tinned bar in its black base, two #10 screws into the floor",
            source="Blue Sea 2127 drawing (00-CAR S-698): 149 x 38, studs at 30", on="plate")

    # ---- the quick plugs in the +x wall (SurLok Plus, Amphenol's IC-10 figures), their right-angle plugs mated outside, and
    #      each heavy run drawn on in black braid with its colour's heat-shrink and a label band (D-793, D-794)
    qp_in, stubs, sh_red, sh_blk, bands = {}, [], [], [], []
    for qid, col, cid, gauge, what in QPS:
        sz = P["QP_SIZE"][cid]
        y = P["QP_Y"][cid]
        f, bdia, blen = P["QP_FLANGE"][sz], P["QP_BODY_D"][sz], P["QP_LEN"][sz]
        sa, sl, sh_, sd = P["QP_RA"][sz]
        xo = x1 + wt                                   # the wall's outer face
        rec = soften(cub(xo, xo + 3.0, y - f / 2, y + f / 2, qp_z - f / 2, qp_z + f / 2), 3.0)
        rec = rec.fuse(cyl(bdia / 2, xo, y, qp_z, blen - 10.0, (-1, 0, 0)))
        ring = cyl(bdia / 2 + 2.5, xo + 3.0, y, qp_z, 5.0, (1, 0, 0)).cut(cyl(bdia / 2 - 2.0, xo + 2.0, y, qp_z, 8.0, (1, 0, 0)))
        sleeve = cyl(sa / 2, xo + 6.0, y, qp_z, sl - sa / 2, (1, 0, 0))
        elbow = cyl(sd / 2 + 3.0, xo + 6.0 + sl - sa / 2 - sd / 2 - 3.0, y, qp_z - sh_, sh_, (0, 0, 1))
        rc = "plug-red" if col == "red" else "plug-black"
        box.add(qid, "Quick plug, %s: %s %s AWG - %s (Amphenol SurLok Plus %s mm, D-793)" % (col, cid, gauge, what, sz), None, None,
                layers=[(rec, "black"), (ring, rc), (sleeve.fuse(elbow), rc)],
                what="the panel receptacle, crimped on its inside lead, and its keyed right-angle plug mated outside",
                source="Amphenol SurLok Plus catalogue IC-10 (00-CAR S-697): the %s mm's flange %s, body %s, plug %s long" % (sz, f, bdia, sl),
                on="beside")
        qp_in[qid] = q(xo - blen + 10.0, y, qp_z)
        g = GAUGE[gauge]
        ex = xo + 6.0 + sl - sa / 2 - sd / 2 - 3.0     # the plug's cable exit, below its elbow
        z_exit = qp_z - sh_
        run = [(ex, y, z_exit), (ex, y, z_exit - 30.0), (ex + 6.0, y, 8.0), (ex + 10.0, y + 60.0, 6.0),
               (ex + 10.0, y + P["STUB"] + 40.0, 6.0)]
        stubs.append(sweep([q(*p) for p in run], g["od"] / 2 + 0.6, bend=20.0))
        sh = sweep([q(*p) for p in run[:2]], g["od"] / 2 + 1.4, bend=4.0)
        (sh_red if col == "red" else sh_blk).append(sh)
        bands.append(cyl(g["od"] / 2 + 1.6, ex + 10.0, y + 70.0, 6.0, 22.0, (0, 1, 0)))
    hb_y = hdp_c[1]                                   # the speaker / line-level harness off L4-AMP's plug, drawn on as the others
    h_run = [(x1 + wt + 78.0, hb_y, hdp_c[2]), (x1 + wt + 100.0, hb_y, hdp_c[2]), (x1 + wt + 112.0, hb_y, 30.0),
             (x1 + wt + 112.0, hb_y + 60.0, 8.0), (x1 + wt + 112.0, hb_y + P["STUB"], 8.0)]
    stubs.append(sweep([q(*p) for p in h_run], 8.0, bend=24.0))
    box.add("HARNESS-OUT", "the runs leaving the box, drawn on %d mm: the four heavy cables in black braided sleeve with their "
            "colour's heat-shrink and label bands, and L4-AMP's harness (D-792, D-794)" % P["STUB"], None, None,
            layers=[(Part.makeCompound(stubs), "braid"), (Part.makeCompound(sh_red), "shrink-red"), (Part.makeCompound(sh_blk), "shrink"),
                    (Part.makeCompound(bands), "label")],
            what="the backbone's ends along the passenger side; their run on is RT33's", source="D-792, D-794; a choice", on="beside")

    # ---- the signal corner (D-792): the upmix board against the +x wall in the bay's corner by the amplifier, F38 beside it,
    #      L4-AMP's body above them - the line-level run a few centimetres
    ux = x1 - 1.6                                     # the board's back against the wall, its parts toward -x
    uy0 = y1 - wt - 2.0 - P["UPMIX_L"]
    uz0 = st + 20.0
    board = cub(ux, x1, uy0, uy0 + P["UPMIX_L"], uz0, uz0 + P["UPMIX_H"])
    comps = [cub(ux - 8.0, ux, uy0 + 6.0, uy0 + 28.0, uz0 + 14.0, uz0 + 36.0), cub(ux - 5.0, ux, uy0 + 30.0, uy0 + 44.0, uz0 + 10.0, uz0 + 40.0),
             cub(ux - 12.0, ux, uy0 + 8.0, uy0 + 40.0, uz0 + 60.0, uz0 + 78.0), cub(ux - P["UPMIX_T"] + 1.6, ux, uy0 + 10.0, uy0 + 38.0,
                                                                                  uz0 + 100.0, uz0 + 112.0)]
    feet = [cub(x1 - 10.0, x1, y_ - 4.0, y_ + 4.0, st, uz0) for y_ in (uy0 + 5.0, uy0 + P["UPMIX_L"] - 5.0)]
    box.add("UPMIX", "the upmix board (DV66, luxury LP56) - its six channels out to the amplifier's analog inputs (D-788)", None, None,
            layers=[(board, "pcb"), (Part.makeCompound(comps), "black"), (Part.makeCompound(feet), "plastic")],
            what="home-built, sized to the corner by L4-AMP: the head unit's pair in balanced, six channels out (D-700, D-788, D-792)",
            source="a choice (UPMIX_*) - the board is ours", on="SPINE")
    f38x = P["AMP_L"] + 1.0 + P["F38_R"]
    f38 = cyl(P["F38_R"], f38x, uy0 + 12.0, st + 30.0, P["F38_L"])
    box.add("F38", "F38 - the upmix board's 3 A sealed inline fuse (P002)", f38, "black", what="tapped off C13 at the amplifier's feed",
            source="estimate", on="beside")
    hdp = cyl(P["HDP_BODY_R"], x1, hdp_c[1], hdp_c[2], P["HDP_DEPTH"] - 4.0, (-1, 0, 0))
    box.add("L4-AMP-BODY", "L4-AMP's receptacle body and jam nut inside the +x wall (the scene draws the pair)", hdp, "black",
            what="the multi-pin plug's body behind the wall", source="00-CAR SP-8270", on="beside", scene=False)
    box.port("L4-AMP", "receptacle", [ox1 + 2.54, hdp_c[1] - cyo, hdp_c[2] + ft, 0.0, 0.0, -90.0], "+x",
             housing="L4-AMP", variant=hs["box_side"], plug=hs["leg_side"])

    # ---- the heavy conductors inside, each on its lugs, washers and nuts: C12 and the battery's - from the clamps' studs,
    #      C01 from the switch to the Class-T, the Class-T and the MRBF out to their plugs, C13 / C14, the bus to the black plugs
    lugs, shrinks_r, shrinks_b, hardw, reds, blacks = [], [], [], [], [], []

    def lead(a_tip, a_dir, b_tip, b_dir, via, gauge, colour):
        g = GAUGE[gauge]
        pts = [a_tip, (a_tip[0] + a_dir[0] * 12.0, a_tip[1] + a_dir[1] * 12.0, a_tip[2] + a_dir[2] * 12.0)] + [q(*v) for v in via] + \
              [(b_tip[0] + b_dir[0] * 12.0, b_tip[1] + b_dir[1] * 12.0, b_tip[2] + b_dir[2] * 12.0), b_tip]
        (reds if colour == "red" else blacks).append(sweep(pts, g["od"] / 2, bend=max(8.0, g["od"])))

    def put(res, colour):
        L, Sh, Hw, tips = res
        lugs.extend(L)
        (shrinks_r if colour == "red" else shrinks_b).extend(Sh)
        hardw.extend(Hw)
        return tips
    # the switch's studs point down from its face: C12 on the input; on the output the 2151's plate, then C01's lug
    t_c12 = put(stack(s_in, zf, -1, [("1/0", (-1, 0))], "M10"), "red")[0]
    t_c01 = put(stack(s_out, zp1 - P["MRBF_PLATE"] - 0.1, -1, [("2", (1, 0))], "M10", nut_after=True), "red")[0]
    # the clamps' studs point up: C12 from the + clamp, the battery's - lead from the - clamp
    t_bp = put(stack(clamp_studs["+"], BH + 6.0, 1, [("1/0", (0, 1))], "M10"), "red")[0]
    t_bm = put(stack(clamp_studs["-"], BH + 6.0, 1, [("1/0", (0, 1))], "M10"), "black")[0]
    lead(t_bp, (0, 1, 0), t_c12, (-1, 0, 0), [(clamp_studs["+"][0], 60.0, BH + 12.0), (s_in[0] - 40.0, s_in[1], zf - 14.0)],
         "1/0", "red")
    # the Class-T: C01 in on its far stud, C03 out on its near stud (studs up, their lugs toward the bay)
    t_ctin = put(stack((ccx, ct_y["in"]), P["CLASST_STUD_Z"] + 2.0, 1, [("2", (-1, 0))], "M6"), "red")[0]
    t_ctout = put(stack((ccx, ct_y["out"]), P["CLASST_STUD_Z"] + 2.0, 1, [("2", (-1, 0))], "M6"), "red")[0]
    lead(t_c01, (1, 0, 0), t_ctin, (-1, 0, 0), [(dcx + 26.0, s_out[1] + 70.0, zi - 20.0), (ctx0 - 14.0, ct_y["in"], 70.0)], "2", "red")
    t_q03 = qp_in["QP-C03"]
    lead(t_ctout, (-1, 0, 0), t_q03, (-1, 0, 0), [(ctx0 - 14.0, ct_y["out"], 64.0), (x1 - 70.0, P["QP_Y"]["C03"], qp_z)], "2", "red")
    # the 2151's studs point down: C04 (to its red plug) on the MRBF's, C13 (to the amplifier) on F34's
    t_c04 = put(stack((dcx, fsy[0]), zfz, -1, [("1/0", (1, 0))], "M8"), "red")[0]
    t_c13 = put(stack((dcx, fsy[1]), zfz, -1, [("4", (0, 1))], "M8"), "red")[0]
    lead(t_c04, (1, 0, 0), qp_in["QP-C04"], (-1, 0, 0), [(dcx + 40.0, fsy[0], zfz - 30.0), (x1 - 80.0, P["QP_Y"]["C04"], qp_z + 6.0)],
         "1/0", "red")
    amp_pw = q(xp - 12.0, ya + 8.0, st + aw + pw - 10.0)                # into the power plug's inner side, under the lid
    lead(t_c13, (0, 1, 0), amp_pw, (0, -1, 0), [(dcx, ya - 14.0, zfz - 18.0), (xp - 12.0, ya - 22.0, st + aw + pw - 10.0)], "4", "red")
    # the negative bus's studs point up: the battery's -, C14, and the leads to the black plugs
    t_nb = [put(stack(nb_pts[k], P["NEGBUS_H"], 1, [(gg, d_)], "M8"), "black")[0]
            for k, gg, d_ in ((0, "1/0", (-1, 0)), (1, "1/0", (1, 0)), (2, "1/0", (1, 0)), (3, "4", (0, 1)))]
    lead(t_bm, (0, 1, 0), t_nb[0], (-1, 0, 0), [(posts["-"][0] + 20.0, 60.0, BH + 12.0), (BL - 30.0, 60.0, BH + 12.0),
                                                 (BL + 6.0, 30.0, 120.0), (nb_pts[0][0] - 30.0, nb_pts[0][1], 60.0)], "1/0", "black")
    amp_gd = q(xp + 6.0, ya + 8.0, st + aw + pw - 10.0)
    lead(amp_gd, (0, -1, 0), t_nb[3], (0, 1, 0), [(xp + 6.0, ya - 30.0, st + aw + pw - 14.0), (nb_pts[3][0], nb_pts[3][1] + 40.0, 90.0)],
         "4", "black")
    for k, qid in ((1, "QP-C11"), (2, "QP-C05")):
        lead(t_nb[k], (1, 0, 0), qp_in[qid], (-1, 0, 0), [(nb_pts[k][0] + 22.0, nb_pts[k][1], 100.0),
                                                          (x1 - 80.0, P["QP_Y"][qid[3:]], qp_z + 4.0)],
             "1/0", "black")
    box.add("CONDUCTORS", "the heavy conductors inside on their lugs: C12 and the battery's - from the post clamps, C01 to the Class-T, "
            "C03 and C04 out to their plugs, C13 and C14 to the amplifier, the bus to the black plugs (D-729)", None, None,
            layers=[(Part.makeCompound(reds), "wire-red"), (Part.makeCompound(blacks), "wire-black"), (Part.makeCompound(lugs), "tin"),
                    (Part.makeCompound(shrinks_r), "shrink-red"), (Part.makeCompound(shrinks_b), "shrink"),
                    (Part.makeCompound(hardw), "zinc")],
            what="1/0, 2 and 4 AWG on tinned ring lugs under heat-shrink, each torqued under a washer and a nut; C12 the one unfused length",
            source="the packing; the lugs P064 / P098 class figures - lengths confirm at the build", on="beside")

    # ---- the signal leads along the amplifier's inner side, under its plugs
    sig = []
    hdp_in = q(x1 - P["HDP_DEPTH"] + 4.0, hdp_c[1], hdp_c[2])
    ytrk = ya + 3.0
    ztrk = st + aw + 11.0
    sig.append(sweep([hdp_in, (hdp_in[0] - 6.0, hdp_in[1], hdp_in[2]), q(ux - 14.0, uy0 + 30.0, uz0 + P["UPMIX_H"] - 10.0),
                      q(ux - 4.0, uy0 + 30.0, uz0 + P["UPMIX_H"] - 10.0)], 3.0, bend=6.0))          # L4-AMP's line-level pair to the board
    xd_top = q(xd, (ya + y1) / 2.0, st + aw + pw - 6.0)
    sig.append(sweep([q(ux - 4.0, uy0 + 10.0, uz0 + 90.0), q(ux - 16.0, uy0 + 10.0, uz0 + 90.0), q(ux - 16.0, ytrk, ztrk),
                      q(xd + 34.0, ytrk, ztrk), (xd_top[0] + 30.0, xd_top[1], xd_top[2] + 2.0), xd_top], 4.0, bend=8.0))   # six channels
    xs_top = q(xs, (ya + y1) / 2.0, st + aw + pw - 4.0)
    sig.append(sweep([xs_top, (xs_top[0] - 34.0, xs_top[1], xs_top[2]), q(xs - 34.0, ytrk + 2.0, ztrk + 4.0),
                      q(x1 - P["HDP_DEPTH"] - 12.0, ytrk + 2.0, ztrk + 4.0), (hdp_in[0] - 8.0, hdp_in[1], hdp_in[2] - 6.0),
                      hdp_in], 4.5, bend=10.0))                                                         # the speaker harnesses
    sig.append(sweep([q(xp - 12.0, ya - 30.0, st + aw - 10.0), q(f38x, ya - 30.0, st + aw - 10.0),
                      q(f38x, uy0 + 12.0, st + 30.0 + P["F38_L"] + 2.0)], 1.0, bend=6.0))              # F38's feed, off C13
    sig.append(sweep([q(f38x, uy0 + 12.0, st + 28.0), q(f38x, uy0 + 12.0, st + 22.0), q(ux - 2.0, uy0 + 20.0, uz0 + 8.0)], 1.0,
                     bend=4.0))                                                                          # F38 to the board
    box.add("SIGNAL", "the signal leads: L4-AMP to the upmix, the upmix's six channels to the amplifier's harness, the "
            "speaker harnesses to L4-AMP, F38's feed (D-787, D-788)", Part.makeCompound(sig), "braid",
            what="the line-level pair and the six channels shielded and sleeved, apart from the heavy runs",
            source="the packing", on="beside")

    # ---- the lid's two quarter-turn fasteners
    qt = []
    for qx, qy in QT:
        h_ = cyl(P["QT_R"], qx, qy, HI + lt - 1.6, 1.6)
        h_ = h_.cut(cub(qx - 4.5, qx + 4.5, qy - 0.6, qy + 0.6, HI + lt - 0.8, HI + lt + 1.0))
        qt.append(h_.fuse(cyl(3.0, qx, qy, HI - 12.0, 12.0)).fuse(cyl(5.0, qx, qy, HI - 14.0, 2.0)))
    box.add("QUARTER-TURNS", "the lid's two flush quarter-turn fasteners and their receptacles (D-729)", Part.makeCompound(qt), "steel",
            what="the lid lifts off with a coin's quarter turn each", source="estimate (QT_R) - Y134 picks them", on="beside")

    # ---- what may touch: the leads are routed by judgement among the parts; the rest only where it bears on another
    ids = [p_["id"] for p_ in box.parts]
    for a_ in ("CONDUCTORS", "SIGNAL", "LID-PRINT", "HARNESS-OUT"):
        for b_ in ids:
            if a_ != b_:
                box.allow_touch(a_, b_)
    for a_, b_ in (("MRBF-HOLDER", "DISCONNECT"), ("F34", "MRBF-HOLDER"), ("MRBF", "MRBF-HOLDER"), ("SEAL", "AMP"),
                   ("SEAL", "SPINE"), ("FLOOR-BOLTS", "SPINE"), ("FLOOR-BOLTS", "AMP"), ("FLOOR-BOLTS", "BACKING-PLATE"),
                   ("HOLD-DOWN", "BACKING-PLATE"), ("HOLD-DOWN", "BATTERY"), ("AMP", "SPINE"), ("POST-CLAMPS", "BATTERY"),
                   ("POST-BOOTS", "BATTERY"), ("POST-BOOTS", "POST-CLAMPS"), ("POST-BOOTS", "HOLD-DOWN"), ("POST-CLAMPS", "HOLD-DOWN")):
        box.allow_touch(a_, b_)
    lo_ = q(ox0, oy0, HI + lt)
    hi_ = q(ox1, oy1, HI + lt)
    box.ceiling(lo_[2], lo_[0], hi_[0], lo_[1], hi_[1], through=("DISCONNECT", "QUARTER-TURNS", "LID-PRINT"))
    vol = W * D * (HI + ft + lt) / 1e6
    box.note("the box %.0f x %.0f x %.0f mm outside (%.1f L), the knob %.0f above the lid; packed round the battery (%.0f x %.0f x %.0f) "
             "and the amplifier (%.0f x %.0f x %.0f) as the +y wall, the bay sized by the Class-T's 177.8 x 50.8 (Y138, D-794)"
             % (W, D, HI + ft + lt, vol, P["KNOB_H"], BL, BW, BH, P["AMP_L"], aw, P["AMP_T"]))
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
