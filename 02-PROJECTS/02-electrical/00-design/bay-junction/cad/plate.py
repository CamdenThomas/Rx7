"""plate.py - the bay junction drawn (work row Y74; D-609, D-676, D-681; 03-cad cad_plan CX19): one
plate with a 10 mm lip on the engine bay's body where the starter feed arrives - the covered
positive jump post, the ground post beside it (also the EMU Black's three power grounds' landing,
G43), F17 and F18 in their MIDI blocks, K9 in its weatherproof socket, and the Sterling APD12 clamp
across the post and the ground post.

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/bay-junction/cad/plate.py [--out DIR]

Reads: ../data/bay_junction_params.py (every number); 02-electrical boxes BAY-JCT (its words), fuses
F17 / F18 and relays K9 through rx7.py sql. Writes (tools/box_cad.py): plate.step beside this file,
../data/plate-manifest.json and plate-report.json, the app's boxes/BAY-JCT.glb with one glb per
part. Owns no fact. Its place on the car waits on the photo of the bay's lower left (01-engine
M03); C15's length waits on that place.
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

PART_DIR = os.path.join(DESIGN, "bay-junction")


def main():
    P, rows, _ = B.load_params(os.path.join(PART_DIR, "data", "bay_junction_params.py"))
    bx = frame.sql("02-PROJECTS/02-electrical", "select id, name, holds, joins, \"where\" from boxes where id='BAY-JCT'")
    fs = {r["id"]: r for r in frame.sql("02-PROJECTS/02-electrical", "select id, rating, label from fuses where id in ('F17','F18')")}
    if not bx:
        raise SystemExit("02-electrical boxes has no row BAY-JCT")
    bx = bx[0]
    box = B.Box("BAY-JCT", bx["name"], PART_DIR, "plate", P, rows, holds=bx["holds"], joins=bx["joins"], where=bx["where"],
                origin_note="the plate's centre; x across, +y the edge the heavy cables arrive at, z up (out of the plate)")
    W, D, T, M, G = P["PLATE_W"], P["PLATE_D"], P["PLATE_T"], P["MARGIN"], P["GAP"]
    box.plate(W, D, T, lip=P["LIP"], lip_t=P["LIP_T"])
    hx = W / 2.0
    cy = 0.0
    x = -hx + P["LIP_T"] + M

    # the APD12 clamp at -x, its two light leads to the posts beside it
    cx = x + P["APD_W"] / 2.0
    box.add("APD12", "Sterling APD12 alternator protection device (P260, DV72): + lead to the jump post, - lead to the ground post; carries no main current (D-676)",
            B.rounded_box(cx, cy, T, P["APD_W"], P["APD_D"], P["APD_H"], 4.0), "blue", what="a 12 V load-dump clamp, 90 x 90 x 60",
            source="Sterling's listing (00-CAR SP-8262) - confirm on the datasheet", why="boxes.holds (D-676): the clamp across the post and the ground post", ref="parts P260; devices DV72")
    x = cx + P["APD_W"] / 2.0 + G

    # the covered positive jump post
    cx = x + P["POST_BASE_W"] / 2.0
    base = B.cuboid(cx, cy, T, P["POST_BASE_W"], P["POST_BASE_D"], P["POST_BASE_H"])
    st = B.cylinder(cx, cy, T + P["POST_BASE_H"], P["POST_STUD_R"], P["POST_STUD_H"])
    cover = B.cuboid(cx, cy, T + P["POST_BASE_H"], P["POST_BASE_W"] - 10.0, P["POST_BASE_D"] - 6.0, P["POST_COVER_H"])
    cover = cover.cut(B.cuboid(cx, cy, T + P["POST_BASE_H"] - 1.0, P["POST_BASE_W"] - 16.0, P["POST_BASE_D"] - 12.0, P["POST_COVER_H"] - 2.0))
    box.add("JUMP-POST", "The covered positive jump post (P050, Blue Sea 2003 PowerPost): C04 in from the bin box, C15 on to the starter's B+ stud, F18's lead, the clamp's + lead",
            B.fuse([base, st, cover]), "red", what="an insulated 3/8-16 stud on a bolt-down base under a hinged cover",
            source="Blue Sea's drawing (00-CAR S-633): base 83.8 x 45, stud 3/8-16 x 7/8; the base's and cover's heights estimates", why="boxes.holds: the covered positive jump post", ref="parts P050; cables C04, C15")
    x = cx + P["POST_BASE_W"] / 2.0 + G

    # the ground post beside it
    cx = x + P["GND_BASE"] / 2.0
    gbase, gst = B.stud(cx, cy, T, P["GND_BASE"], P["GND_BASE"], P["GND_BASE_H"], P["GND_STUD_R"], P["GND_STUD_H"])
    box.add("GND-POST", "The ground post (P058): C11's cranking return, the block bond, the EMU Black's three power grounds (L1-E1 14-16, G43), the clamp's - lead, K9's 85",
            gbase.fuse(gst), "metal", what="a 3/8 in stainless stud on bare metal, the plate bonded to the engine block",
            source="estimate (bay_junction_params GND_*)", why="boxes.holds: the ground post beside it; grounds G43 (D-681)", ref="parts P058; grounds G43")
    x = cx + P["GND_BASE"] / 2.0 + G

    # F17 and F18, two MIDI blocks side by side along y
    cx = x + P["MIDI_W"] / 2.0
    for k, fid in enumerate(("F17", "F18")):
        f = fs.get(fid, {"rating": "", "label": fid})
        cyk = cy + (-(P["MIDI_D"] / 2.0 + G / 2.0) if k == 0 else (P["MIDI_D"] / 2.0 + G / 2.0))
        body = B.cuboid(cx, cyk, T, P["MIDI_W"], P["MIDI_D"], P["MIDI_H"] - 8.0)
        cap = B.rounded_box(cx, cyk, T + P["MIDI_H"] - 8.0, P["MIDI_W"] - 6.0, P["MIDI_D"] - 4.0, 8.0, 3.0)
        box.add(fid, "%s %s %s - a Blue Sea 7720 MIDI block (P053)" % (fid, f["rating"], f["label"]), body.fuse(cap), "black",
                what="a sealed bolt-down MIDI / AMI fuse block, M8 studs", source="a retailer's 125 x 38; Blue Sea's drawing not read - confirm",
                why="02-electrical fuses %s (box BAY-JCT)" % fid, ref="fuses %s" % fid)
    x = cx + P["MIDI_W"] / 2.0 + G

    # K9's weatherproof socket and the relay in it
    cx = x + P["SOCKET_W"] / 2.0
    box.add("K9-SOCKET", "K9's weatherproof 5-pin mini relay socket (P005, Chief 75340): 30 from F17, 87 to the starter's S, 86 from L1-E1 5, 85 to the ground post",
            B.cuboid(cx, cy, T, P["SOCKET_W"], P["SOCKET_D"], P["SOCKET_H"]), "grey", what="a sealed mini ISO relay socket",
            source="harness_devices.py's stand-in; Chief's drawing not read - confirm", why="boxes.holds: the start relay K9", ref="parts P005")
    box.add("K9", "K9 START-RLY - sealed mini ISO relay (P004) in its socket", B.rounded_box(cx, cy, T + P["SOCKET_H"] - 6.0, P["RELAY_W"], P["RELAY_W"], P["RELAY_H"], 2.0), "black",
            what="Picker PC792E sealed mini ISO relay", source="harness_devices.py's stand-in", why="02-electrical relays K9 (box BAY-JCT)", ref="relays K9", on="K9-SOCKET")
    x = cx + P["SOCKET_W"] / 2.0 + M + P["LIP_T"]
    if x > hx + 0.5:
        box.note("the parts need %.0f mm across; PLATE_W is %.0f" % (x + hx, W))

    # the heavy cables through the +y lip
    for code, cxp, carries in (("C04", -hx + P["LIP_T"] + M + P["APD_W"] + G + P["POST_BASE_W"] / 2.0 - 20.0, "C04, the 1/0 starter feed in from the bin box"),
                               ("C15", -hx + P["LIP_T"] + M + P["APD_W"] + G + P["POST_BASE_W"] / 2.0 + 20.0, "C15, 1/0 on to the starter's B+ stud"),
                               ("C11", -hx + P["LIP_T"] + M + P["APD_W"] + G + P["POST_BASE_W"] + G + P["GND_BASE"] / 2.0, "C11, the 1/0 cranking return to the ground post, and the block bond"),
                               ("C07", -hx + P["LIP_T"] + M + P["APD_W"] + G + P["POST_BASE_W"] + G + P["GND_BASE"] + G + P["MIDI_W"] / 2.0, "C07, the alternator's 6 AWG through F18; C08 / C09, K9's 10 AWG to F17 and the starter's S")):
        box.port(code, "gland", [cxp, D / 2.0, T + P["LIP"] / 2.0], "+y", carries=carries, glb="boxes/parts/gland.glb")
    box.note("the plate's place on the body and C15's length wait on the photo of the bay's lower left (01-engine M03)")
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
