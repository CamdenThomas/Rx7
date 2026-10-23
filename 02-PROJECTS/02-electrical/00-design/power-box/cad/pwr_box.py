"""pwr_box.py - the Power Box packed as tight as its parts allow (PWR plan 6 of 9, Y138; D-729, D-787, D-788).

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/power-box/cad/pwr_box.py [--out DIR]

One sealed box in the passenger-side cargo bin round the battery and everything that serves it (D-729), drawn from its
parameter table (../data/pwr_box_params.py - its docstring says how it is packed): the Ionic battery in the middle with
its hold-down bar; the JL VX800/8i (luxury PK045, proposed) standing on its connection edge as the +y wall, its shell
the box's outside there, sealed round; the fuse bay at +x - the 9003e disconnect hanging from the lid with its knob
through it, the 2151 block on its output stud with the starter's MRBF and the amplifier's F34, the Class-T and the
negative bus on the floor, the four quick plugs (red C03, C04; black C11, C05) in the +x wall with their plugs mated;
the signal end at -x - the upmix board, F38 and L4-AMP's receptacle in the -x wall, apart from every heavy conductor
(D-787). Inside: the battery's two leads (C12 and C05's), C01, the Class-T's and the MRBF's outputs to their plugs, the
amplifier's feed and return (C13, C14), the bus's leads to the black plugs; the line-level and speaker leads at the
signal end. The lid lifts on two quarter-turn fasteners.

Writes through tools/box_cad.py: pwr_box.step beside this file, ../data/pwr_box-manifest.json and -report.json, and
the app's boxes/PWR.glb with a glb per part (harness_boxes.py's DRAWN takes it over its mock-up). L4-AMP is the box's
port: the scene puts its two halves on the -x wall (harness_v3.py). Frame: box_cad's - the floor plate's centre at the
origin, z up from its underside. Owns no fact; nothing measured (R11).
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
from cad_shapes import (hex_prism, nut, soften, sweep, text_solid, washer)  # noqa: E402

import Part  # noqa: E402
from FreeCAD import Vector as V  # noqa: E402

PART_DIR = os.path.join(DESIGN, "power-box")


def params():
    spec = importlib.util.spec_from_file_location("pwr_box_params", os.path.join(PART_DIR, "data", "pwr_box_params.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def record():
    bx = frame.sql("02-PROJECTS/02-electrical", "select id, name, holds, joins, \"where\" from boxes where id='PWR'")[0]
    hs = frame.sql("02-PROJECTS/02-electrical", "select code, box_side, leg_side from housings where code='L4-AMP'")[0]
    return bx, hs


def main():
    m = params()
    P = m.values()
    rows = [(n, v, u, w, c) for n, v, u, w, c in m.TABLE]
    bx, hs = record()
    box = B.Box("PWR", bx["name"], PART_DIR, "pwr_box", P, rows, holds=bx["holds"], joins=bx["joins"], where=bx["where"],
                origin_note="the floor's centre; x along the battery toward the fuse bay, +y the amplifier's wall, z up")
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

    W, D = ox1 - ox0, oy1 - oy0
    box.plate(W, D, ft, colour="face", name="case:floor")
    i_f = [c[0] for c in box.case].index("case:floor")
    rt, rh = P["RIM_T"], P["RIM_H"]                   # the rim round the battery's base, moulded in the floor
    rim = cub(-rt, 0.0, 0.0, BW, 0.0, rh).fuse(cub(BL, BL + rt, 0.0, BW, 0.0, rh))
    box.case[i_f] = ("case:floor", box.case[i_f][1].fuse(rim).removeSplitter(), "face")

    # ---- the walls, open where the amplifier is the wall; the lid with the knob's hole and two quarter-turn heads
    amp_x0, amp_x1 = 0.0, P["AMP_L"]                 # the amplifier from the battery's -x end to past its +x end, into the bay
    aw = P["AMP_W"]
    st = P["SPINE_T"]                                 # the amplifier stands on the spine's foot
    walls = [cub(ox0, ox1, oy0, 0.0, 0.0, HI), cub(ox0, x0, 0.0, oy1, 0.0, HI), cub(x1, ox1, 0.0, oy1, 0.0, HI),
             cub(x0, amp_x0, y1 - wt, y1, 0.0, HI), cub(amp_x1, x1, y1 - wt, y1, 0.0, HI),
             cub(amp_x0, amp_x1, y1 - wt, y1, st + aw + P["SEAL_T"], HI)]
    shell = walls[0]
    for w_ in walls[1:]:
        shell = shell.fuse(w_)
    disc_c = (BL + P["BAY"] / 2.0, 50.0)              # the disconnect under the lid, by the + post, clear of the clamp bar's end
    qp_z = 76.0
    qps = [("QP-C03", "red", 34.0, "C03 2 AWG - the FRB's feed"), ("QP-C04", "red", 74.0, "C04 1/0 - the starter feed"),
           ("QP-C11", "black", 114.0, "C11 1/0 - the cranking return"), ("QP-C05", "black", 154.0, "C05 1/0 - the chassis bond")]
    for _id, _c, y, _w in qps:                        # the receptacles' holes in the +x wall
        shell = shell.cut(cyl(P["QP_BODY_R"] + 0.5, x1 - 1.0, y, qp_z, wt + 2.0, (1, 0, 0)))
    hdp_c = (x1, y1 - wt - 24.0, 185.0)               # L4-AMP in the +x wall's top corner on the amplifier's side (D-792)
    shell = shell.cut(cyl(P["HDP_BODY_R"] + 0.6, x1 - 1.0, hdp_c[1], hdp_c[2], wt + 2.0, (1, 0, 0)))
    box.case.append(("case:walls", shell.removeSplitter(), "face"))
    lid = soften(cub(ox0, ox1, oy0, oy1, HI, HI + lt), 3.0, 1.0)
    lid = lid.cut(cyl(P["DISC_R"] * 0.62, disc_c[0], disc_c[1], HI - 1.0, lt + 2.0))
    box.case.append(("case:lid", lid.removeSplitter(), "face"))
    gasket = cub(amp_x0 - 1.5, amp_x1 + 1.5, y1 - wt, y1, st - 0.5, st + aw + P["SEAL_T"]).cut(
        cub(amp_x0 + 1.5, amp_x1 - 1.5, y1 - wt - 1.0, y1 + 1.0, st + 1.5, st + aw))
    box.add("SEAL", "the gasket round the amplifier's shell where it is the box's wall (D-729)", gasket, "seal",
            what="the seal between the shell and the box", source="a choice (SEAL_T)", on="beside")

    # ---- the battery: the Ionic S9H, its posts along the -y edge, + at the bay's end; the hold-down bar end to end
    batt = soften(cub(0.0, BL, 0.0, BW, 0.0, BH), 6.0, 2.0)
    batt = batt.cut(cub(8.0, BL - 8.0, 8.0, BW - 8.0, BH - 2.0, BH + 1.0)).fuse(cub(10.0, BL - 10.0, 10.0, BW - 10.0, BH - 2.0, BH - 1.0))
    label = cub(30.0, BL - 30.0, -0.2, 0.2, 40.0, 150.0)
    ins = P["POST_INSET"]
    posts = {"+": (BL - ins, ins), "-": (ins, ins)}
    post_sh = []
    for k, (px, py) in posts.items():
        post_sh.append(Part.makeCone(P["POST_R"] + 0.9, P["POST_R"], P["POST_H"], V(*q(px, py, BH - 2.0))))
    ptxt = [t for t in (text_solid("+", posts["+"][0], posts["+"][1] + 22.0, 0, 9.0, 0.6),
                        text_solid("-", posts["-"][0], posts["-"][1] + 22.0, 0, 9.0, 0.6)) if t is not None]
    marks = []
    for t in ptxt:
        t.translate(V(-cxo, -cyo, BH - 2.0 + ft))
        marks.append(t)
    box.add("BATTERY", "Ionic IC-12V40-S9H LiFePO4 battery (00-CAR planned P-002)", None, None,
            layers=[(batt, "black"), (label, "blue"), (Part.makeCompound(post_sh), "tin"), (Part.makeCompound(marks), "white")],
            what="the car's one battery, its posts along the -y edge (+ at the bay's end - confirm)",
            source="00-CAR SP-8264 (229 x 173 x 188)", on="plate")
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
        hw.append(cyl(bd / 2, bxh, byh, zb - 6.0, BH + P["HOLD_T"] - zb + 16.0))                 # the bolt, its head under the plate
        n_ = nut("M8")
        n_.translate(V(*q(bxh, byh, BH + P["HOLD_T"] + 2.0)))
        hw.append(n_)
        w_ = washer("M8")
        w_.translate(V(*q(bxh, byh, BH + P["HOLD_T"])))
        hw.append(w_)
        hd = hex_prism(13.0, 5.3)
        hd.translate(V(*q(bxh, byh, zb - 5.3)))
        hw.append(hd)
    box.add("HOLD-DOWN", "the battery's clamp: a steel bar across its top on two M8 grade-8 bolts up from the backing plate (D-063, P057)",
            None, None, layers=[(bar, "steel"), (Part.makeCompound(hw), "zinc")],
            what="holds the battery to the car, not to the box: a crash load goes into the plate under the floor",
            source="D-063, P057 (M8 grade 8, nyloc, fender washers); the bar a choice (HOLD_*)", on="BATTERY")
    sp_y0 = BW + 1.0                                  # the spine: 1 mm off the battery, the amplifier screwed to it
    spine = cub(-2.0, P["AMP_L"] + 2.0, sp_y0, sp_y0 + st, 0.0, P["SPINE_H"])
    spine = spine.fuse(cub(-2.0, P["AMP_L"] + 30.0, sp_y0, y1 - wt - 0.5, 0.0, st))
    amp_holes = [(amp_x0 + (P["AMP_L"] - P["AMP_HOLES"][0]) / 2 + i * P["AMP_HOLES"][0],
                  st + (aw - P["AMP_HOLES"][1]) / 2 + j * P["AMP_HOLES"][1]) for i in (0, 1) for j in (0, 1)]
    fb = [(40.0, (sp_y0 + y1) / 2.0, "csk"), (P["AMP_L"] + 18.0, (sp_y0 + y1) / 2.0, "hex"), (x0 + 9.0, 12.0, "hex")]
    for (fx_, fy_, _k) in fb[:2]:
        spine = spine.cut(cyl(bd / 2 + 0.3, fx_, fy_, -1.0, st + 2.0))
    box.add("SPINE", "the spine: 3 mm aluminium between the battery and the amplifier, its foot under the amplifier and bolted down",
            spine, "alu", what="the amplifier's four corner screws go into it; the battery's +y side rests on it",
            source="P092's 3 mm stock; a choice", on="plate")
    fw = []
    for (fx_, fy_, kind) in fb:                       # the floor's three bolts, nyloc under the plate
        top = st if fy_ > BW else 0.0
        fw.append(cyl(bd / 2, fx_, fy_, zb - 10.0, top - zb + 10.0 - (0.0 if kind == "csk" else 0.0)))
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
    box.add("FLOOR-BOLTS", "the box's three M8 grade-8 floor bolts into the backing plate, and the amplifier's four M5 corner screws",
            Part.makeCompound(fw), "zinc", what="the box held to the car: two through the spine's foot, one in the signal end's corner",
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
    plugs = []
    pz = st + aw
    pw = P["AMP_PLUG_H"]
    xp = amp_x1 - P["AMP_POWER_X"]
    plugs.append(cub(xp - 25.0, xp + 25.0, ya + 8.0, y1 - 8.0, pz, pz + pw))                    # the power plug
    xd = amp_x1 - P["AMP_DSUB_X"]
    plugs.append(cub(xd - 28.0, xd + 28.0, ya + 12.0, y1 - 12.0, pz, pz + pw - 6.0))           # the 25-pin harness head
    xs = amp_x1 - P["AMP_SPK_X"]
    plugs.append(cub(xs - 30.0, xs + 30.0, ya + 10.0, y1 - 10.0, pz, pz + pw - 4.0))           # the speaker harnesses
    box.add("AMP", "JL Audio VX800/8i 8-channel DSP amplifier (DV60, luxury LP57 - PK045 proposed), its shell the +y wall",
            None, None, layers=[(shellA, "plastic"), (logo, "alu"), (Part.makeCompound(plugs), "black")],
            what="standing on its connection edge, every plug reachable from the lid; its shell's outer face in the bin's air",
            source="JL's connection guide VX800/8i_MAN_041118 (287 x 168 x 54)", on="SPINE")

    # ---- the fuse bay: the disconnect hangs from the lid, the 2151 on its output stud, Class-T and the bus on the floor
    dcx, dcy = disc_c
    fl = P["DISC_FLANGE"]
    body = cyl(P["DISC_R"], dcx, dcy, HI - P["DISC_H"], P["DISC_H"] - 4.0)
    body = body.fuse(cub(dcx - fl / 2 + 1, dcx + fl / 2 - 1, dcy - fl / 2 + 1, dcy + fl / 2 - 1, HI - 4.0, HI))
    sp = P["DISC_STUD_PITCH"]
    s_in, s_out = (dcx, dcy - sp / 2.0), (dcx, dcy + sp / 2.0)
    zst = HI - P["DISC_H"] - P["DISC_STUD_H"]
    studs = [cyl(P["DISC_STUD_R"], s[0], s[1], zst, P["DISC_STUD_H"]) for s in (s_in, s_out)]
    knob = cyl(P["KNOB_R"], dcx, dcy, HI + lt, 4.0).fuse(cub(dcx - 8.0, dcx + 8.0, dcy - P["KNOB_R"], dcy + P["KNOB_R"],
                                                             HI + lt + 4.0, HI + lt + P["KNOB_H"]))
    box.add("DISCONNECT", "Blue Sea 9003e master disconnect (P049), its red knob through the lid (D-319)", None, None,
            layers=[(body, "black"), (Part.makeCompound(studs), "tin"), (knob, "red")],
            what="the one switch that kills the car, on the + side; the 2151 on its output stud",
            source="Blue Sea's 3/8-16 studs; the body an estimate (its drawing refuses the fetch) - confirm", on="beside")
    mw, md, mh = P["MRBF_W"], P["MRBF_D"], P["MRBF_H"]
    mz1 = zst + 4.0
    m_y0 = s_out[1] - 14.0
    blk = soften(cub(dcx - mw / 2, dcx + mw / 2, m_y0, m_y0 + md, mz1 - mh, mz1), 3.0)
    box.add("MRBF-HOLDER", "Blue Sea 2151 dual MRBF block (P051) on the disconnect's output stud (D-560)", blk, "black",
            what="the starter's 250 A and the amplifier's F34, straight off the disconnect", source="a retailer's 6.4 x 8.9 cm - confirm",
            on="DISCONNECT")
    for fid, fy, col in (("MRBF", m_y0 + md * 0.32, "amber"), ("F34", m_y0 + md * 0.74, "amber")):
        fz = cub(dcx - 9.0, dcx + 9.0, fy - 11.0, fy + 11.0, mz1 - mh - 2.0, mz1 - mh + 2.0)
        box.add(fid, "%s - MRBF fuse in the 2151 (%s)" % (fid, "the starter's 250 A" if fid == "MRBF" else "the amplifier's, 80 A by JL"),
                fz, col, what="a terminal fuse in its window", source="fuses %s" % fid, on="MRBF-HOLDER")
    ct_x0 = BL + 14.0                                 # past the clamp's bay bolt
    ct = soften(cub(ct_x0, ct_x0 + P["CLASST_W"], 8.0, 8.0 + P["CLASST_L"], 0.0, P["CLASST_H"] - 14.0), 3.0)
    ct_cover = soften(cub(ct_x0 + 2.0, ct_x0 + P["CLASST_W"] - 2.0, 30.0, 8.0 + P["CLASST_L"] - 22.0, P["CLASST_H"] - 14.0, P["CLASST_H"]), 3.0)
    ct_in, ct_out = (ct_x0 + P["CLASST_W"] / 2, 18.0), (ct_x0 + P["CLASST_W"] / 2, 8.0 + P["CLASST_L"] - 10.0)
    ct_studs = [cyl(4.0, s[0], s[1], P["CLASST_H"] - 14.0, 16.0) for s in (ct_in, ct_out)]
    box.add("Class-T", "Blue Sea 5007100 Class-T 150 A block with cover (P047) - the PMU system's main fuse", None, None,
            layers=[(ct, "black"), (ct_cover, "clear"), (Part.makeCompound(ct_studs), "tin")],
            what="C01 in from the disconnect, C03 out to its red plug", source="harness_devices' stand-in figures - confirm",
            on="plate")
    nb_x0 = ct_x0 + P["CLASST_W"] + 4.0
    nb = cub(nb_x0, nb_x0 + P["NEGBUS_W"], 8.0, 8.0 + P["NEGBUS_L"], 0.0, P["NEGBUS_H"])
    nb_studs, nb_pts = [], []
    for k in range(4):
        sy = 8.0 + 12.0 + k * (P["NEGBUS_L"] - 24.0) / 3.0
        nb_studs.append(cyl(4.76, nb_x0 + P["NEGBUS_W"] / 2, sy, P["NEGBUS_H"], 22.0))
        nb_pts.append((nb_x0 + P["NEGBUS_W"] / 2, sy))
    box.add("NEG-BUS", "the negative bus - the box's star: the battery's -, C14, the bond and return plugs (D-274)", None, None,
            layers=[(nb, "black"), (cub(nb_x0 + 2, nb_x0 + P["NEGBUS_W"] - 2, 9.0, 7.0 + P["NEGBUS_L"], P["NEGBUS_H"] - 4, P["NEGBUS_H"]), "tin"),
                    (Part.makeCompound(nb_studs), "tin")],
            what="four 3/8 studs on a tinned bar", source="estimate", on="plate")

    # ---- the quick plugs in the +x wall, their plugs mated outside, each its colour (D-729)
    qp_in = {}
    for qid, col, y, what in qps:
        f = P["QP_FLANGE"]
        rec = cub(x1 + wt, x1 + wt + 3.0, y - f / 2, y + f / 2, qp_z - f / 2, qp_z + f / 2)
        rec = rec.fuse(cyl(P["QP_BODY_R"], x1 + wt, y, qp_z, P["QP_DEPTH"] + wt, (-1, 0, 0)))
        ring = cyl(P["QP_BODY_R"] + 2.0, x1 + wt + 3.0, y, qp_z, 6.0, (1, 0, 0)).cut(cyl(P["QP_BODY_R"] - 3.0, x1 + wt + 2.0, y, qp_z, 9.0, (1, 0, 0)))
        plug = cyl(P["QP_BODY_R"] + 1.0, x1 + wt + 9.0, y, qp_z, 20.0, (1, 0, 0))
        plug = plug.fuse(cyl(P["QP_BODY_R"] + 1.0, x1 + wt + 29.0, y, qp_z - 50.0, 50.0 + P["QP_BODY_R"]))
        sh = "shrink-red" if col == "red" else "shrink"
        box.add(qid, "Quick plug, %s: %s (SurLok Plus class, Y134)" % (col, what), None, None,
                layers=[(rec, "black"), (ring, sh), (plug, sh)],
                what="the panel receptacle and its mated right-angle plug, keyed by colour", source="estimate (QP_*) - Y134 picks it",
                on="beside")
        qp_in[qid] = q(x1 - P["QP_DEPTH"], y, qp_z)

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

    # ---- the conductors inside: heavy at the bay, the signal at its own end (D-787)
    def stud_top(pt, z):
        return q(pt[0], pt[1], z)
    heavy, heavy_k = [], []
    plus_top = stud_top(posts["+"], BH - 2.0 + P["POST_H"] + 2.0)
    minus_top = stud_top(posts["-"], BH - 2.0 + P["POST_H"] + 2.0)
    r10, r2, r4 = 6.2, 4.6, 3.8                      # 1/0, 2 AWG, 4 AWG outsides / 2
    c12 = sweep([plus_top, q(posts["+"][0], posts["+"][1], BH + 22.0), q(s_in[0] - 26.0, s_in[1], BH + 22.0),
               q(s_in[0] - 26.0, s_in[1], zst + 6.0), q(s_in[0] - 4.0, s_in[1], zst + 6.0)], r10, bend=14.0)
    heavy.append((c12, "wire-red"))
    c05 = sweep([minus_top, q(posts["-"][0], posts["-"][1], BH + 22.0), q(BL + 4.0, 12.0, BH + 22.0),
                 q(BL + 4.0, 12.0, 60.0), q(nb_pts[0][0] - 10.0, nb_pts[0][1], P["NEGBUS_H"] + 10.0),
                 q(nb_pts[0][0], nb_pts[0][1], P["NEGBUS_H"] + 4.0)], r10, bend=16.0)
    heavy.append((c05, "wire-black"))
    c01 = sweep([q(s_out[0] + 8.0, s_out[1], zst + 2.0), q(s_out[0] + 30.0, s_out[1] - 20.0, zst - 10.0),
                 q(ct_in[0], ct_in[1], P["CLASST_H"] + 16.0), q(ct_in[0], ct_in[1], P["CLASST_H"] + 2.0)], r2, bend=12.0)
    heavy.append((c01, "wire-red"))
    ctout = sweep([q(ct_out[0], ct_out[1], P["CLASST_H"] + 2.0), q(ct_out[0], ct_out[1], qp_z + 30.0),
                   q(x1 - P["QP_DEPTH"] - 14.0, 34.0, qp_z + 30.0), q(x1 - P["QP_DEPTH"] - 14.0, 34.0, qp_z),
                   q(x1 - P["QP_DEPTH"], 34.0, qp_z)], r2, bend=12.0)
    heavy.append((ctout, "wire-red"))
    mrbf_out = q(dcx + mw / 2 - 6.0, m_y0 + md * 0.32, mz1 - mh)
    starter = sweep([mrbf_out, (mrbf_out[0], mrbf_out[1], q(0, 0, qp_z + 18.0)[2]), q(x1 - P["QP_DEPTH"] - 10.0, 74.0, qp_z + 18.0),
                     q(x1 - P["QP_DEPTH"] - 10.0, 74.0, qp_z), q(x1 - P["QP_DEPTH"], 74.0, qp_z)], r10, bend=14.0)
    heavy.append((starter, "wire-red"))
    f34_out = q(dcx - mw / 2 + 6.0, m_y0 + md * 0.74, mz1 - mh)
    amp_pw = q(xp - 12.0, (ya + y1) / 2.0, st + aw + pw)
    c13 = sweep([f34_out, (f34_out[0], f34_out[1], f34_out[2] - 8.0), q(xp - 12.0, ya - 30.0, mz1 - mh - 8.0),
                 q(xp - 12.0, ya - 30.0, st + aw + pw + 6.0), (amp_pw[0], amp_pw[1], amp_pw[2] + 6.0), amp_pw], r4, bend=12.0)
    heavy.append((c13, "wire-red"))
    amp_gd = q(xp + 4.0, (ya + y1) / 2.0, st + aw + pw)
    c14 = sweep([amp_gd, (amp_gd[0], amp_gd[1], amp_gd[2] + 8.0), q(xp + 4.0, ya - 40.0, st + aw + pw + 8.0),
                 q(nb_pts[3][0] + 14.0, nb_pts[3][1] + 20.0, 60.0), q(nb_pts[3][0], nb_pts[3][1], P["NEGBUS_H"] + 4.0)], r4, bend=12.0)
    heavy.append((c14, "wire-black"))
    for qid, k in (("QP-C11", 1), ("QP-C05", 2)):
        tip = qp_in[qid]
        lead = sweep([q(nb_pts[k][0], nb_pts[k][1], P["NEGBUS_H"] + 4.0), q(nb_pts[k][0], nb_pts[k][1], qp_z - 26.0),
                      (tip[0] - 12.0, tip[1], q(0, 0, qp_z - 26.0)[2]), (tip[0] - 12.0, tip[1], tip[2]), tip], r10, bend=10.0)
        heavy.append((lead, "wire-black"))
    reds = [s for s, c in heavy if c == "wire-red"]
    blacks = [s for s, c in heavy if c == "wire-black"]
    box.add("CONDUCTORS", "the heavy conductors inside: C12 and the battery's -, C01, the Class-T and MRBF outputs to their plugs, "
            "C13 and C14 to the amplifier, the bus to the black plugs (D-729)", None, None,
            layers=[(Part.makeCompound(reds), "wire-red"), (Part.makeCompound(blacks), "wire-black")],
            what="1/0, 2 and 4 AWG, the shortest the packing allows; C12 the one unprotected length (D-062)",
            source="the packing - lengths confirm at the build", on="beside")
    sig = []
    hdp_in = q(x1 - P["HDP_DEPTH"] + 4.0, hdp_c[1], hdp_c[2])
    ytrk = ya + 3.0                                   # the leads' track: along the amplifier's inner side, under its plugs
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
    box.add("SIGNAL", "the signal end's leads: L4-AMP to the upmix, the upmix's six channels to the amplifier's harness, the "
            "speaker harnesses to L4-AMP, F38's feed (D-787, D-788)", Part.makeCompound(sig), "shrink",
            what="the line-level pair and the six channels shielded, at the far end from the heavy currents",
            source="the packing", on="beside")

    # ---- the lid's two quarter-turn fasteners
    qt = []
    for qx, qy in ((x0 + 10.0, y1 - 30.0), (x1 - 18.0, 120.0)):   # diagonal corners, clear of the knob, its flange and L4-AMP
        h_ = cyl(P["QT_R"], qx, qy, HI + lt, 1.6)
        h_ = h_.cut(cub(qx - 4.5, qx + 4.5, qy - 0.6, qy + 0.6, HI + lt + 0.8, HI + lt + 2.0))
        qt.append(h_.fuse(cyl(3.0, qx, qy, HI - 12.0, 12.0)))
    box.add("QUARTER-TURNS", "the lid's two flush quarter-turn fasteners (D-729)", Part.makeCompound(qt), "steel",
            what="the lid lifts off with a coin's quarter turn each", source="estimate (QT_R) - Y134 picks them", on="beside")

    # ---- what may touch: the leads are routed by judgement among the parts; the rest only where it bears on another
    ids = [p_["id"] for p_ in box.parts]
    for a_ in ("CONDUCTORS", "SIGNAL"):
        for b_ in ids:
            if a_ != b_:
                box.allow_touch(a_, b_)
    for a_, b_ in (("MRBF-HOLDER", "DISCONNECT"), ("F34", "MRBF-HOLDER"), ("MRBF", "MRBF-HOLDER"), ("SEAL", "AMP"),
                   ("SEAL", "SPINE"), ("FLOOR-BOLTS", "SPINE"), ("FLOOR-BOLTS", "AMP"), ("FLOOR-BOLTS", "BACKING-PLATE"),
                   ("HOLD-DOWN", "BACKING-PLATE"), ("HOLD-DOWN", "BATTERY"), ("AMP", "SPINE")):
        box.allow_touch(a_, b_)
    vol = W * D * (HI + ft + lt) / 1e6
    box.note("the box %.0f x %.0f x %.0f mm outside (%.1f L), the knob %.0f above the lid; packed round the battery (%.0f x %.0f x %.0f) "
             "and the amplifier (%.0f x %.0f x %.0f) as the +y wall (Y138, D-787)"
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
