"""frb_box.py - the Fuse & Relay Box drawn (Y131's first pass, from Y129's envelope and Y130's face layout; D-727,
D-764 to D-767).

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/fuse-relay-box/cad/frb_box.py [--out DIR]

The box as it mounts under the dash (D-767): a printed shell hanging below a printed face plate. On the face, through
fitted openings, every fuse with its top flush and every relay standing up out of it; each position's code and rating
moulded beside its row, filled white. In the face's service row the laptop's USB-C socket and DP-DIAG. Under the face
the board (Y127's sheet) with the holders and sockets. On the inboard face (+y, toward the car's centre) the DRBM-3A
flange with the DRB plug and receptacle (TE's models) and the M8 / M10 power studs (D-765).

Reads ../data/frb_box_params.py (every size, and face_layout()) and, through rx7.py sql, the fuses' ratings and the
relays' labels with box FRB. Writes through tools/box_cad.py: frb_box.step beside this file, ../data/frb_box-manifest.json
and -report.json, and the app's boxes/FRB.glb with a glb per part. Frame: box_cad's - the board's centre at the
origin, its top at z = BOARD_T, x along the box, +y the inboard face. Owns no fact: nothing measured (R11).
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

import FreeCAD  # noqa: E402
import Part  # noqa: E402
from FreeCAD import Vector as V  # noqa: E402

PART_DIR = os.path.join(DESIGN, "fuse-relay-box")
LIB = os.path.join(ROOT, "02-PROJECTS", "03-cad", "model", "library", "electrical")
KICAD_3D = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/3dmodels"
FONT_DIR, FONT = "/System/Library/Fonts/Supplemental/", "Arial Bold.ttf"
# a fuse's body colour by its rating (Littelfuse's MINI table, 00-CAR S-689; the ATO and MAXI keep the code)
FUSE_COLOUR = {"2": "grey", "3": "violet", "4": "pink", "5": "tan", "7.5": "brown", "10": "red", "15": "blue",
               "20": "yellow", "25": "natural", "30": "green", "40": "amber"}


def params():
    spec = importlib.util.spec_from_file_location("frb_box_params", os.path.join(PART_DIR, "data", "frb_box_params.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def record():
    bx = frame.sql("02-PROJECTS/02-electrical", "select id, name, holds, joins, \"where\" from boxes where id='FRB'")[0]
    fs = {r["id"]: r for r in frame.sql("02-PROJECTS/02-electrical", "select id, rating, label from fuses where box='FRB'")}
    rs = {r["id"]: r for r in frame.sql("02-PROJECTS/02-electrical", "select id, label from relays where box='FRB'")}
    return bx, fs, rs


def text_solid(s, cx, cy, z_top, h, depth):
    """Flat text, centred on (cx, cy), its top face at z_top, `depth` down."""
    chars = Part.makeWireString(s, FONT_DIR, FONT, h, 0.0)
    faces = []
    for ch in chars:
        if not ch:
            continue
        try:
            faces.append(Part.makeFace(ch, "Part::FaceMakerBullseye"))
        except Exception:
            continue
    if not faces:
        return None
    comp = Part.makeCompound(faces)
    bb = comp.BoundBox
    comp.translate(V(cx - (bb.XMin + bb.XMax) / 2, cy - (bb.YMin + bb.YMax) / 2, z_top - depth))
    return comp.extrude(V(0, 0, depth))


def vendor(path, rot_x=0.0, rot_z=0.0):
    s = B.vendor_shape(path)
    if s is None:
        return None
    if rot_x:
        s.rotate(V(0, 0, 0), V(1, 0, 0), rot_x)
    if rot_z:
        s.rotate(V(0, 0, 0), V(0, 0, 1), rot_z)
    return s


def to_bbox(s, x0=None, x1=None, y0=None, y1=None, z0=None, z1=None, cx=None, cy=None, cz=None):
    """Move a shape so its box meets the given faces or centres."""
    b = s.BoundBox
    dx = (x0 - b.XMin) if x0 is not None else (x1 - b.XMax) if x1 is not None else (cx - (b.XMin + b.XMax) / 2 if cx is not None else 0)
    dy = (y0 - b.YMin) if y0 is not None else (y1 - b.YMax) if y1 is not None else (cy - (b.YMin + b.YMax) / 2 if cy is not None else 0)
    dz = (z0 - b.ZMin) if z0 is not None else (z1 - b.ZMax) if z1 is not None else (cz - (b.ZMin + b.ZMax) / 2 if cz is not None else 0)
    s.translate(V(dx, dy, dz))
    return s


def main():
    m = params()
    P, d, face = m.P, m.derive(), m.face_layout()
    bx, fuses, relays = record()
    rows = [(k, v, "mm", "frb_box_params.py", "") for k, v in P.items()]
    box = B.Box("FRB", bx["name"], PART_DIR, "frb_box", P, rows, holds=bx["holds"], joins=bx["joins"], where=bx["where"],
                origin_note="the board's centre; x along the box, +y the inboard face (toward the car's centre), z up")
    W, D, T = d["board_x"], d["board_y"], P["BOARD_T"]
    BX, BY = d["box_x"], d["box_y"]
    box.plate(W, D, T, colour="pcb", name="case:board")
    face_top = T - d["board_top"]                    # the face plate's top (the board's top is T, d["board_top"] < 0)
    face_bot = face_top - P["PLATE_T"]
    bottom = face_top - d["box_z"]

    def at(x, y):                                    # face_layout's frame (from the end, from the inboard face) -> box_cad's
        return x - BX / 2, BY / 2 - y

    # ---- the shell: four walls and a floor under the face plate; the inboard wall cut for the DRBM-3A
    wt = P["WALL"]
    outer = B.cuboid(0, 0, bottom, BX, BY, face_bot - bottom)
    inner = B.cuboid(0, 0, bottom + wt, BX - 2 * wt, BY - 2 * wt, face_bot - bottom)
    shell = outer.cut(inner)
    fl_mid = face_top + (d["flange_z"][0] + d["flange_z"][1]) / 2
    open_cx = -(P["FLANGE_L"] / 2 - (P["FLANGE_L"] - P["FLANGE_SCREW_X"]) / 2 - 65.0)   # the DRB opening's centre (SP-8330)
    open_cx = -open_cx                               # the flange turned so its studs sit at the -x end, by J4 / J5
    stud_x = open_cx - P["STUD_X"]
    shell = shell.cut(B.cuboid(open_cx, BY / 2, fl_mid - 71.17 / 2, 121.03, 3 * wt, 71.17))
    for dz in (-P["STUD_PITCH"] / 2, P["STUD_PITCH"] / 2):
        shell = shell.cut(Part.makeCylinder(22.99 / 2, 3 * wt, V(stud_x, BY / 2 - 2 * wt, fl_mid + dz), V(0, 1, 0)))
    box.case.append(("case:walls", shell.removeSplitter(), "face"))

    # ---- the face plate: openings for every fuse and relay and the service parts, a code and rating beside each
    plate = B.cuboid(0, 0, face_bot, BX, BY, P["PLATE_T"])
    labels = []
    lab_h, lab_d = 1.8, 0.4
    strip = {r: d["rows"][r][1] + P["LABEL"] / 2 for r in d["rows"]}   # each row's label strip, below it
    for ref, (kind, x, y, rot) in face.items():
        cx, cy = at(x, y)
        if kind == "relay":
            plate = plate.cut(B.cuboid(cx, cy, face_bot - 1, P["RELAY_W"] + 0.6, P["RELAY_D"] + 0.6, P["PLATE_T"] + 2))
            row = "relays1" if ref in m.RELAY_ROWS[0] else "relays2"
            labels.append(("%s %s" % (ref, relays[ref]["label"]), cx, at(0, strip[row])[1]))
        elif kind in ("mini", "ato", "maxi"):
            w, t = {"mini": (P["MINI_W"], P["MINI_T"]), "ato": (P["ATO_W"], P["ATO_T"]), "maxi": (P["MAXI_W"], P["MAXI_T"])}[kind]
            ow, od = (t + 1.0, w + 1.0) if rot == 90 else (w + 1.0, t + 1.0)
            plate = plate.cut(B.cuboid(cx, cy, face_bot - 1, ow, od, P["PLATE_T"] + 2))
            rating = (fuses[ref]["rating"] or "").replace(" A", "").strip() or "-"
            row = "minis" if kind == "mini" else "service"
            labels.append((ref, cx, at(0, strip[row] - 1.2)[1]))
            labels.append(("%sA" % rating if rating != "-" else "-", cx, at(0, strip[row] + 1.2)[1]))
        elif kind == "usb":
            plate = plate.cut(B.cuboid(cx, cy, face_bot - 1, 9.6, 3.8, P["PLATE_T"] + 2))
            labels.append(("USB", cx, at(0, strip["service"])[1]))
        elif kind == "diag":
            plate = plate.cut(Part.makeCylinder(8.0, P["PLATE_T"] + 2, V(cx, cy, face_bot - 1)))
            labels.append(("DIAG", cx, at(0, strip["service"])[1]))
    inlay = []
    for s, cx, cy in labels:
        t = text_solid(s, cx, cy, face_top + 0.01, lab_h, lab_d)
        if t is not None:
            inlay.append(t)
    lab_solid = Part.makeCompound(inlay)
    plate = plate.cut(lab_solid)
    box.case.append(("case:lid", plate.removeSplitter(), "face"))
    box.add("FACE-LABELS", "the face's codes and ratings, filled white (D-767)", lab_solid, "white",
            what="every position's code and rating moulded in the face plate and filled white", source="fuses, relays (box FRB)",
            on="beside")

    # ---- the fuses, the relays and their holders on the board
    mini_holder = vendor(os.path.join(KICAD_3D, "Fuse.3dshapes", "Fuseholder_Blade_Mini_Keystone_3568.step"))
    for ref, (kind, x, y, rot) in face.items():
        cx, cy = at(x, y)
        if kind == "relay":
            sock = B.cuboid(cx, cy, T, P["SOCKET_W"], P["SOCKET_D"], P["SOCKET_H"])
            box.add("%s-SOCKET" % ref, "%s's socket - Durakool DZ82AB-5-PCB (P292)" % ref, sock, "black",
                    what="the relay's PCB socket", source="00-CAR SP-8318, SP-8319")
            body = B.rounded_box(cx, cy, T + P["SOCKET_H"], P["RELAY_W"], P["RELAY_D"], P["RELAY_H"], 1.0)
            body = body.cut(text_solid(ref, cx, cy, T + P["SOCKET_H"] + P["RELAY_H"] + 0.01, 4.0, 0.3))
            box.add(ref, "%s - %s (Song Chuan 871-1C-C-D1, P003)" % (ref, relays[ref]["label"]), body, "relay",
                    what="the relay, plugged in from above", source="00-CAR S-499 (23 x 15.5 x 25.4)", on="%s-SOCKET" % ref)
        elif kind in ("mini", "ato", "maxi"):
            rating = (fuses[ref]["rating"] or "").replace(" A", "").strip()
            hh = {"mini": P["MINI_HOLDER_H"], "ato": P["ATO_HOLDER_H"], "maxi": P["MAXI_HOLDER_H"]}[kind]
            if kind == "mini" and mini_holder is not None:
                hold = to_bbox(B.placed(mini_holder, 0, 0, 0, rot), cx=cx, cy=cy, z0=T)
            else:
                hw, hd = {"mini": (16.0, 6.73), "ato": (19.8, 6.8), "maxi": (35.8, 11.0)}[kind]
                hold = B.cuboid(cx, cy, T, hd if rot == 90 else hw, hw if rot == 90 else hd, hh)
            box.add("%s-HOLDER" % ref, "%s's holder - Keystone %s" % (ref, {"mini": "3568", "ato": "3557-2", "maxi": "3555-2"}[kind]),
                    hold, "black", what="the fuse's PCB holder", source="00-CAR SP-8323 to SP-8325")
            if not rating:
                continue                              # F13: held empty this build
            w, t = {"mini": (P["MINI_W"], P["MINI_T"]), "ato": (P["ATO_W"], P["ATO_T"]), "maxi": (P["MAXI_W"], P["MAXI_T"])}[kind]
            top = face_top if kind != "maxi" else T + hh + P["MAXI_H"] - 8.0
            z0 = T + hh
            fw, fd = (t, w) if rot == 90 else (w, t)
            fz = B.cuboid(cx, cy, z0, fw, fd, top - z0)
            box.add(ref, "%s %s A - %s" % (ref, rating, fuses[ref]["label"]), fz, FUSE_COLOUR.get(rating, "white"),
                    what="the fuse, its top %s" % ("flush with the face" if kind != "maxi" else "standing up out of it"),
                    source="00-CAR S-689 (the MINI's 10.9 x 3.8 x 8.8); the ATO and MAXI class figures", on="%s-HOLDER" % ref)
        elif kind == "lug":
            lug = Part.makeCylinder(5.5, 1.0, V(cx, cy, T)).fuse(Part.makeCylinder(3.0, 9.0, V(cx, cy, T)))
            box.add("%s-LUG" % ref, "%s - the %s stud's lead, bolted to the board" % (ref, "M8 feed" if ref == "J4" else "M10 ground"),
                    lug, "metal", what="the lug pad's bolt and lug", source="KiCad MountingHole_6.4mm_M6_Pad (Y130)")
        elif kind == "usb":
            sock = B.cuboid(cx, cy, face_top - 6.0, 12.4, 6.2, 6.0).cut(B.cuboid(cx, cy, face_top - 5.0, 8.4, 2.6, 5.1))
            sock = sock.fuse(B.cuboid(cx, cy, face_top, 14.0, 9.0, 0.8).cut(B.cuboid(cx, cy, face_top - 1, 8.6, 2.8, 3)))
            box.add("SERVICE-USB", "the laptop's USB-C socket, panel-mounted in the face (P300)", sock, "metal",
                    what="the service socket, its mouth up", source="a class figure - confirm on P300", on="beside")
        elif kind == "diag":
            dt = Part.makeCylinder(8.0, 18.0, V(cx, cy, face_top - 14.0)).fuse(B.cuboid(cx, cy, face_top, 26.0, 20.0, 1.6))
            box.add("DP-DIAG", "DP-DIAG - the flanged Deutsch DT04-4P under its cap (P129)", dt, "grey",
                    what="the CAN diagnostic plug, facing up", source="a class figure - confirm on P129", on="beside")

    # ---- the plug on the inboard face: the DRBM-3A (drawn from SP-8327 / SP-8330), TE's receptacle and plug, the studs
    yw = BY / 2
    fl = B.cuboid(0, 0, 0, P["FLANGE_L"], 6.0, P["FLANGE_H"])
    fl = to_bbox(fl, cx=0, y0=yw, cz=fl_mid)
    box.add("DRBM-3A", "the DRBM-3A interface flange with its two 125 A studs (D-765)", fl, "black",
            what="the flange on the inboard face", source="00-CAR SP-8327 to SP-8330 (TE DRBM-3X)", on="beside")
    rec = vendor(os.path.join(LIB, "deutsch-drb12-102pae-l018-te", "c-drb12-102pae-l018-99-3d.stp"), rot_x=90)
    if rec is not None:
        rec = to_bbox(rec, cx=open_cx, y1=yw - wt, cz=fl_mid)
        box.add("DRB-RECEPTACLE", "DP-FRB - the DRB12-102PAE-L018 receptacle inside, its leads up to the board (P286)",
                rec, "black", what="the plug's receptacle", source="TE's model (03-cad deutsch-drb12-102pae-l018-te)", on="beside")
    plug = vendor(os.path.join(LIB, "deutsch-drb16-102sae-l018-te", "c-drb16-102sae-l018-99-3d.stp"), rot_x=-90)
    if plug is not None:
        plug = to_bbox(plug, cx=open_cx, y0=yw + 6.0, cz=fl_mid)
        box.add("DRB-PLUG", "DP-FRB - the DRB16-102SAE-L018 plug on the harness (P286)", plug, "black",
                what="the harness's plug", source="TE's model (03-cad deutsch-drb16-102sae-l018-te)", on="beside")
    for sid, dz, r, nm in (("FEED-STUD", P["STUD_PITCH"] / 2, 4.0, "the M8 feed stud - C03's 2 AWG, C10 on to the PMU-24"),
                           ("GND-BAR", -P["STUD_PITCH"] / 2, 5.0, "the M10 ground stud - C16 to the chassis")):
        st = Part.makeCylinder(r, P["STUD_IN"] + P["STUD_OUT"], V(stud_x, yw - P["STUD_IN"], fl_mid + dz), V(0, 1, 0))
        st = st.fuse(Part.makeCylinder(r + 3.5, 6.0, V(stud_x, yw + 6.0, fl_mid + dz), V(0, 1, 0)))
        box.add(sid, nm + " (D-765)", st, "metal", what="a 125 A power stud through the flange",
                source="00-CAR SP-8328", on="beside")
    box.allow_touch("DRB-RECEPTACLE", "DRBM-3A")
    box.allow_touch("DRB-PLUG", "DRBM-3A")
    box.allow_touch("FEED-STUD", "DRBM-3A")
    box.allow_touch("GND-BAR", "DRBM-3A")
    # no port: the DRB pair is drawn as parts from TE's models; DP-FRB's scene link is export_glb's (D-764)
    box.note("the box %.0f x %.0f x %.0f mm, the relays %.1f mm proud of the face (Y129)" % (BX, BY, d["box_z"], d["relay_top"]))
    for p_ in box.parts:                             # the face's inlay spans the face: its box meets every part's
        box.allow_touch("FACE-LABELS", p_["id"])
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
