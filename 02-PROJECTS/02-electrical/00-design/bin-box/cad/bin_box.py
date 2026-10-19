"""bin_box.py - the bin box drawn (work row Y73; D-608, D-609, D-319, D-560; 03-cad cad_plan CX18):
the enclosure beside the Ionic S9 in the cargo bin's battery tray - the master disconnect hanging
from the lid with its knob through it, the 2151 dual MRBF block bolted onto its output stud, the
Class-T block, F38's holder and the negative bus on the floor, the four heavy-cable studs under the
lid along the cable wall - packed as his words ask (I-010): snug, no empty space.

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/bin-box/cad/bin_box.py [--out DIR]

Reads: ../data/bin_box_params.py (every number); 02-electrical boxes BIN-BOX (its words) through
rx7.py sql. Writes (tools/box_cad.py): bin_box.step beside this file, ../data/bin_box-manifest.json
and bin_box-report.json, the app's boxes/BIN-BOX.glb with one glb per part. Owns no fact.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.abspath(os.path.join(DESIGN, "..", "..", ".."))
sys.path.insert(0, os.path.join(DESIGN, "tools"))
sys.path.insert(0, os.path.join(ROOT, "02-PROJECTS", "03-cad", "model"))
import box_cad as B  # noqa: E402
import frame  # noqa: E402

PART_DIR = os.path.join(DESIGN, "bin-box")


def main():
    P, rows, _ = B.load_params(os.path.join(PART_DIR, "data", "bin_box_params.py"))
    bx = frame.sql("02-PROJECTS/02-electrical", "select id, name, holds, joins, \"where\" from boxes where id='BIN-BOX'")
    if not bx:
        raise SystemExit("02-electrical boxes has no row BIN-BOX")
    bx = bx[0]
    box = B.Box("BIN-BOX", bx["name"], PART_DIR, "bin_box", P, rows, holds=bx["holds"], joins=bx["joins"], where=bx["where"])
    M, G, T, WT = P["MARGIN"], P["GAP"], P["FLOOR_T"], P["WALL_T"]

    # ---- the inside, packed: row 1 (-y) the disconnect with the MRBF block under it and the
    #      Class-T beside; row 2 (+y, the cable wall) the four studs, the negative bus and F38
    disc_w, disc_d = P["DISC_W"], P["DISC_D"]
    mrbf_overhang = max(0.0, P["MRBF_D"] / 2.0 + P["DISC_STUD_PITCH"] / 2.0 - disc_d / 2.0)
    row1_d = disc_d + mrbf_overhang
    row2_d = max(P["STUD_BASE"], P["NEGBUS_D"], P["F38_D"])
    inner_w = max(disc_w + G + P["CLASST_W"], 4 * P["STUD_BASE"] + 3 * G + G + P["NEGBUS_W"]) + 2 * M
    inner_d = row1_d + G + row2_d + 2 * M
    floor_tall = max(P["CLASST_H"], P["NEGBUS_H"], P["STUD_BASE_H"] + P["STUD_H"])
    hang = P["DISC_H"] + P["DISC_STUD_H"] + P["MRBF_H"]
    inner_h = max(floor_tall + P["HEADROOM"] + hang, floor_tall + P["HEADROOM"])
    W, D = inner_w + 2 * WT, inner_d + 2 * WT
    H = T + inner_h
    box.plate(W, D, T, colour="wall")
    box.walls(W, D, T, inner_h, WT)
    box.lid(W + 2, D + 2, H, P["LID_T"])
    hx, hy = inner_w / 2.0, inner_d / 2.0

    # row 1: the disconnect hanging from the lid, its studs down, the MRBF block on the output stud
    cx_disc = -hx + M + disc_w / 2.0
    cy_disc = -hy + M + disc_d / 2.0
    z_lid = H
    body = B.rounded_box(cx_disc, cy_disc, z_lid - P["DISC_H"], disc_w, disc_d, P["DISC_H"], 8.0)
    knob = B.cylinder(cx_disc, cy_disc, z_lid + P["LID_T"], P["KNOB_R"], P["KNOB_H"])
    stem = B.cylinder(cx_disc, cy_disc, z_lid, 12.0, P["LID_T"])
    studs = []
    for k, dy in enumerate((-P["DISC_STUD_PITCH"] / 2.0, P["DISC_STUD_PITCH"] / 2.0)):
        studs.append(B.cylinder(cx_disc, cy_disc + dy, z_lid - P["DISC_H"] - P["DISC_STUD_H"], P["DISC_STUD_R"], P["DISC_STUD_H"]))
    disc = B.fuse([body, knob, stem] + studs)
    box.add("DISCONNECT", "Master disconnect (P049, Blue Sea 9003e): hanging from the lid, its knob through it (D-319); the input stud (-y) takes C12 from the + post, the output stud (+y) the MRBF block and C01",
            disc, "red", what="the e-Series on/off switch, rear-stud type, mounted on the lid's underside",
            source="estimate (bin_box_params DISC_*); Blue Sea's drawing not read - confirm", why="boxes.holds: the master disconnect, its knob through the lid", ref="parts P049", on="lid")
    z_mrbf_top = z_lid - P["DISC_H"] - P["DISC_STUD_H"] + 6.0
    mrbf = B.cuboid(cx_disc, cy_disc + P["DISC_STUD_PITCH"] / 2.0 + P["MRBF_D"] / 2.0 - 18.0, z_mrbf_top - P["MRBF_H"], P["MRBF_W"], P["MRBF_D"], P["MRBF_H"])
    box.add("MRBF", "Blue Sea 2151 dual MRBF block (P051) on the disconnect's output stud (D-560): the starter's 250 A (C04) and the amplifier's F34 (C13)",
            mrbf, "black", what="a two-position terminal fuse block that bolts onto a 3/8 stud", source="a retailer's 64 x 89; Blue Sea's drawing not read - confirm",
            why="boxes.holds: the 2151 dual MRBF block with the starter's 250 A and the amplifier's F34", ref="parts P051", on="DISCONNECT")
    cx_ct = cx_disc + disc_w / 2.0 + G + P["CLASST_W"] / 2.0
    cy_ct = -hy + M + P["CLASST_D"] / 2.0
    box.add("CLASS-T", "Class-T fuse block with cover, 150 A (P047, P048): C01 in from the disconnect's output stud, C03 out to the panel's feed stud",
            B.cuboid(cx_ct, cy_ct, T, P["CLASST_W"], P["CLASST_D"], P["CLASST_H"]), "black",
            what="Blue Sea 5007100", source="harness_devices.py's stand-in 125 x 42 x 46; the drawing not read - confirm", why="boxes.holds: the Class-T 150 A", ref="parts P047")
    cy_f38 = cy_ct + P["CLASST_D"] / 2.0 + G + P["F38_D"] / 2.0
    box.add("F38", "F38 3 A UPMIX - the sealed inline holder (P002) at a tap of C13, the upmix board's feed",
            B.cuboid(cx_ct, cy_f38, T, P["F38_W"], P["F38_D"], P["F38_H"]), "tan", what="a sealed inline ATC holder",
            source="estimate (bin_box_params F38_*)", why="02-electrical fuses F38 (box BIN-BOX)", ref="fuses F38")

    # row 2, along the cable wall (+y): the four studs, then the negative bus
    cy2 = hy - M - row2_d / 2.0
    x = -hx + M + P["STUD_BASE"] / 2.0
    for k, (sid, what) in enumerate((("STUD-C03", "the 2 AWG PMU feed (C03) to the panel's feed stud"),
                                     ("STUD-C04", "the 1/0 starter feed (C04) from the MRBF to the bay junction's jump post"),
                                     ("STUD-C11", "the 1/0 cranking return (C11) from the negative bus to the bay junction's ground post"),
                                     ("STUD-C05", "the 1/0 chassis bond (C05) from the negative bus to the rear ground stud"))):
        cx = x + k * (P["STUD_BASE"] + G)
        base, st = B.stud(cx, cy2, T, P["STUD_BASE"], P["STUD_BASE"], P["STUD_BASE_H"], P["STUD_R"], P["STUD_H"])
        box.add(sid, "Stud under the lid: %s" % what, base.fuse(st), "metal" if "C0" in sid else "metal",
                what="an insulated 3/8 in stud base on the floor at the cable wall", source="estimate (bin_box_params STUD_*)", why="boxes.joins: four bolted studs under the lid", ref="cables %s" % sid[5:])
        box.port(sid[5:], "gland", [cx, D / 2.0, T + P["STUD_BASE_H"] + 6.0], "+y", carries="%s through a grommet in the cable wall" % sid[5:], glb="boxes/parts/gland.glb")
    cx_nb = x + 3 * (P["STUD_BASE"] + G) + P["STUD_BASE"] / 2.0 + G + P["NEGBUS_W"] / 2.0
    nb = B.cuboid(cx_nb, cy2, T, P["NEGBUS_W"], P["NEGBUS_D"], P["NEGBUS_H"])
    for dx in (-37.5, -12.5, 12.5, 37.5):
        nb = nb.fuse(B.cylinder(cx_nb + dx, cy2, T + P["NEGBUS_H"], P["STUD_R"], 18.0))
    box.add("NEG-BUS", "The negative bus: C05 from the - post, the cranking return C11, the chassis bond C05 on, the amplifier's return C14",
            nb, "copper", what="a four-stud copper bus on insulators", source="estimate (bin_box_params NEGBUS_*)", why="boxes.holds: a negative bus", ref="cables C05, C11, C14")
    # the battery leads through the -x wall, the amplifier's two leads through +x
    box.port("C12", "gland", [-W / 2.0, cy_disc - P["DISC_STUD_PITCH"] / 2.0, T + 40.0], "-x", carries="C12, the + post to the disconnect's input stud (1/0, inches long)", glb="boxes/parts/gland.glb")
    box.port("C05-POST", "gland", [-W / 2.0, cy2, T + 20.0], "-x", carries="C05, the - post to the negative bus (1/0)", glb="boxes/parts/gland.glb")
    box.port("C13", "gland", [W / 2.0, cy_disc + P["DISC_STUD_PITCH"] / 2.0 + 20.0, T + 30.0], "+x", carries="C13, the amplifier's 4 AWG feed from F34 on the MRBF block", glb="boxes/parts/gland.glb")
    box.port("C14", "gland", [W / 2.0, cy2, T + 20.0], "+x", carries="C14, the amplifier's 4 AWG return to the negative bus", glb="boxes/parts/gland.glb")

    # ---- the battery beside the box at -x, in the tray (D-608) ------------------------------
    cx_bat = -W / 2.0 - P["BATTERY_GAP"] - P["BATTERY_L"] / 2.0
    bat = B.rounded_box(cx_bat, 0.0, 0.0, P["BATTERY_L"], P["BATTERY_W"], P["BATTERY_H"], 6.0)
    for k, dy in enumerate((-P["BATTERY_W"] / 2.0 + 30.0, P["BATTERY_W"] / 2.0 - 30.0)):
        r = P["POST_R"] if k == 0 else P["POST_R"] - 0.75
        bat = bat.fuse(B.cylinder(cx_bat + P["BATTERY_L"] / 2.0 - P["POST_INSET"], dy, P["BATTERY_H"], r, P["POST_H"]))
    box.add("BATTERY", "Ionic IC-12V40-S9H heated LiFePO4 (00-CAR planned P-002), in the tray beside the box, its car posts toward the box",
            bat, "grey", what="the rear battery, drawn at its listed size with two SAE car posts", source="LithiumHub's listing (00-CAR SP-8264, 229 x 173 x 188) - measure it (M03 14)",
            why="boxes.where: in the battery tray beside the battery, held down as the battery is (D-608)", ref="00-CAR parts PT024", on="beside")
    box.note("the box is %.0f x %.0f x %.0f outside (the knob %.0f above the lid); the battery beside it is %.0f tall - the tray's width for both is M03 13's" % (
        W, D, H + P["LID_T"], P["KNOB_H"], P["BATTERY_H"]))
    box.note("the hanging stack: lid, the disconnect's body %.0f, its studs %.0f, the MRBF block %.0f - %.0f mm of headroom over the Class-T" % (
        P["DISC_H"], P["DISC_STUD_H"], P["MRBF_H"], inner_h - hang - floor_tall))
    return B.run(box, B.out_dir_from_argv())


try:
    rc = main()
except SystemExit as e:
    rc = e.code if isinstance(e.code, int) else 3
    if rc not in (0, 1):
        print(e)
        rc = 3
except Exception:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    rc = 3
sys.stdout.flush()
os._exit(rc)
