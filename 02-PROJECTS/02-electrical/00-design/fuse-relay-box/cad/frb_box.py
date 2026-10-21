"""frb_box.py - the Fuse & Relay Box drawn (Y131's first pass, from Y129's envelope and Y130's face layout; D-727,
D-764 to D-779).

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/fuse-relay-box/cad/frb_box.py [--out DIR]

The box as it mounts under the dash (D-767), its long side across the car (D-768), its face packed (D-778, D-779). The
face plate and its four walls are one print, open below: the board hangs from four standoffs under the plate, screwed
from below, and a cover closes the bottom on four corner bosses, its posts holding up the minis' block; a tab on each end
wall fixes the box to the dash's frame. On the face, through fitted openings: the minis' block (21 minis, F30's MAXI and
the laptop's USB-C), the relays turned in two rows of seven, the blade fuses under them; every fuse's top 5 mm proud
(D-771), every code and rating moulded under its part and filled white. On the board, every other part from its KiCad
model where tools/frb_board_pcb.py placed it (data/frb_board_placement.json); under it the pigtail's lap pads (D-768),
the REDCUBE terminals with the feed and ground lugs (D-775), and the wires gathered to one flat sealed grommet in the
forward wall (D-776). On the pigtail, on a bracket inboard of the box: the DRBM-3A flange with the DRB plug and
receptacle (TE's models) and the M8 / M10 power studs (D-765, D-768).

Reads ../data/frb_box_params.py (every size, and face_layout()) and, through rx7.py sql, the fuses' ratings and the
relays' labels with box FRB. Writes through tools/box_cad.py: frb_box.step beside this file, ../data/frb_box-manifest.json
and -report.json, and the app's boxes/FRB.glb with a glb per part. Frame: box_cad's - the board's centre at the
origin, its top at z = BOARD_T, x along the box outboard (-x the inboard end, toward the car's centre), +y forward.
Owns no fact: nothing measured (R11).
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


def stadium(cx, cy, z0, length, width, h, along_y=False):
    """A slot with fully round ends - a USB-C mouth - `length` along x (or y), standing h from z0."""
    r, s = width / 2, length - width
    w, d = (width, s) if along_y else (s, width)
    out = B.cuboid(cx, cy, z0, w, d, h)
    for k in (-1, 1):
        ex, ey = (0, k * s / 2) if along_y else (k * s / 2, 0)
        out = out.fuse(Part.makeCylinder(r, h, V(cx + ex, cy + ey, z0)))
    return out.removeSplitter()


def layout():
    spec = importlib.util.spec_from_file_location("frb_board_layout", os.path.join(PART_DIR, "data", "frb_board_layout.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def placement():
    """The board's placement file (tools/frb_board_pcb.py), or None before the board is placed."""
    import json
    path = os.path.join(PART_DIR, "data", "frb_board_placement.json")
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None


MODELS = {}


def board_part(e, bc, T):
    """A board part from its KiCad 3D model, placed as KiCad places it: the model's own offset and turn, then the
    footprint's turn, a bottom part flipped under the board. The turn that best fits the footprint's courtyard is taken,
    so a model's convention cannot set it astray; without a model, its courtyard 1 mm tall."""
    x0, y0, x1, y1 = e["box"]
    (ax, ay), (bx_, by_) = bc(x0, y0), bc(x1, y1)
    cw, ch = abs(bx_ - ax), abs(by_ - ay)
    ccx, ccy = (ax + bx_) / 2, (ay + by_) / 2
    side_b = e["side"] == "B"
    raw = None
    for mdl in e.get("models", []):
        f = mdl["file"]
        if not mdl.get("show", True) or not os.path.exists(f):
            continue
        if f not in MODELS:
            MODELS[f] = B.vendor_shape(f)
        if MODELS[f] is None:
            continue
        s0 = MODELS[f].copy()
        for axis, ang in ((V(1, 0, 0), mdl["rotate"][0]), (V(0, 1, 0), mdl["rotate"][1]), (V(0, 0, 1), mdl["rotate"][2])):
            if ang:
                s0.rotate(V(0, 0, 0), axis, -ang)
        s0.translate(V(*mdl["offset"]))
        raw = s0 if raw is None else raw.fuse(s0)
    px, py = bc(e["x"], e["y"])
    if raw is None:
        return B.cuboid(ccx, ccy, -1.0 if side_b else T, cw, ch, 1.0)
    best = None
    for turn in (e["rot"], -e["rot"], 180 + e["rot"], 180 - e["rot"]):
        s = raw.copy()
        if side_b:
            s.rotate(V(0, 0, 0), V(0, 1, 0), 180)
        s.rotate(V(0, 0, 0), V(0, 0, 1), turn)
        s.translate(V(px, py, 0.0 if side_b else T))
        bb = s.BoundBox
        score = abs((bb.XMin + bb.XMax) / 2 - ccx) + abs((bb.YMin + bb.YMax) / 2 - ccy) + \
            0.5 * (abs(bb.XLength - cw) + abs(bb.YLength - ch))
        if best is None or score < best[0]:
            best = (score, s)
    return best[1]


def tube(a, b, r):
    """A round bundle from point a to point b."""
    d = V(*b) - V(*a)
    return Part.makeCylinder(r, d.Length, V(*a), d)


def main():
    m = params()
    P, d, face = m.P, m.derive(), m.face_layout()
    bx, fuses, relays = record()
    rows = [(k, v, "mm", "frb_box_params.py", "") for k, v in P.items()]
    box = B.Box("FRB", bx["name"], PART_DIR, "frb_box", P, rows, holds=bx["holds"], joins=bx["joins"], where=bx["where"],
                origin_note="the board's centre; x along the box outboard (-x the inboard end), +y forward, z up")
    W, D, T = d["board_x"], d["board_y"], P["BOARD_T"]
    BX, BY = d["box_x"], d["box_y"]
    box.plate(W, D, T, colour="pcb", name="case:board")
    face_top = T - d["board_top"]                    # the face plate's top (the board's top is T, d["board_top"] < 0)
    face_bot = face_top - P["PLATE_T"]
    bottom = face_top - d["box_z"]

    def at(x, y):                                    # face_layout's frame (from the inboard end, from the forward edge) -> box_cad's
        return x - BX / 2, BY / 2 - y


    L = layout()

    def bc(x, y):                                    # the board's frame (from its inboard and forward edges) -> box_cad's
        return x + L.EDGE - BX / 2, BY / 2 - (y + L.EDGE)

    # ---- the shell (Y131): the face plate and its four walls are one print, open below; the board hangs from the plate's
    #      standoffs, screwed from below; a cover closes the bottom on four corner bosses and holds up the minis' block on
    #      its posts; a tab on each end wall fixes the box to the dash's frame
    wt = P["WALL"]
    outer = B.cuboid(0, 0, bottom + wt, BX, BY, face_bot - bottom - wt)
    inner = B.cuboid(0, 0, bottom, BX - 2 * wt, BY - 2 * wt, face_bot - bottom + 1)
    shell = outer.cut(inner)
    slot_z0 = face_top + d["slot_z"][0]
    sx = at(m.slot_x(), 0)[0]                        # the slot in the forward wall (+y), in line with J4 / J5 (D-776, D-778)
    shell = shell.cut(B.cuboid(sx, BY / 2, slot_z0, P["SLOT_W"], 3 * wt, P["SLOT_H"]))
    boss, boss_h = 7.0, -1.0 - (bottom + wt)         # the corner bosses, up from the cover to 1 mm under the board
    corners = [(kx * (BX / 2 - wt - boss / 2), ky * (BY / 2 - wt - boss / 2)) for kx in (-1, 1) for ky in (-1, 1)]
    for (cx_, cy_) in corners:
        shell = shell.fuse(B.cuboid(cx_, cy_, bottom + wt, boss, boss, boss_h).cut(
            Part.makeCylinder(1.25, boss_h + 1, V(cx_, cy_, bottom + wt - 0.5))))   # an M3 thread-forming screw's hole
    tab_w, tab_l, tab_t = 30.0, 14.0, 3.0
    for k in (-1, 1):                                # the tabs at the face's level, an M5 hole each
        tx = k * (BX / 2 + tab_l / 2)
        tab = B.cuboid(tx, 0, face_bot - tab_t, tab_l, tab_w, tab_t)
        tab = tab.cut(Part.makeCylinder(2.75, tab_t + 2, V(tx + k * 1.5, 0, face_bot - tab_t - 1)))
        shell = shell.fuse(tab.fuse(B.cuboid(k * (BX / 2 + 2.0), 0, face_bot - tab_t - 6.0, 4.0, tab_w, 6.0)))
    box.case.append(("case:walls", shell.removeSplitter(), "face"))
    cover = B.cuboid(0, 0, bottom, BX, BY, wt)
    for (cx_, cy_) in corners:
        cover = cover.cut(Part.makeCylinder(1.7, wt + 2, V(cx_, cy_, bottom - 1)))
    for (px, py) in L.posts():                       # the cover's posts up to the board's underside
        qx, qy = bc(px, py)
        cover = cover.fuse(Part.makeCylinder(L.POST_KEEP - 0.5, -bottom - wt, V(qx, qy, bottom + wt)))
    box.case.append(("case:floor", cover.removeSplitter(), "face"))
    # the board: its fixing holes
    i_b = [c[0] for c in box.case].index("case:board")
    nm_b, sh_b, col_b = box.case[i_b]
    for (hx, hy, hd) in L.holes():
        qx, qy = bc(hx, hy)
        sh_b = sh_b.cut(Part.makeCylinder(hd / 2, T + 2, V(qx, qy, -1)))
    box.case[i_b] = (nm_b, sh_b, col_b)

    # ---- the face plate: openings for every fuse and relay and the service parts, a code and rating behind each
    plate = B.cuboid(0, 0, face_bot, BX, BY, P["PLATE_T"])
    labels = []
    lab_h, lab_d = 1.8, 0.4
    for ref, (kind, x, y, rot) in face.items():     # every opening, its label strip on the seat's side of it (D-778)
        o = m.opening(kind, rot)
        if o is None:
            continue
        ow, od = o
        cx, cy = at(x, y)
        if kind == "usb":                            # the plug's overmold, round-ended (D-777)
            plate = plate.cut(stadium(cx, cy, face_bot - 1, max(ow, od), min(ow, od), P["PLATE_T"] + 2, along_y=od > ow))
        else:
            plate = plate.cut(B.cuboid(cx, cy, face_bot - 1, ow, od, P["PLATE_T"] + 2))
        if kind == "relay":
            lines = [ref, relays[ref]["label"]]
        elif kind == "usb":
            lines = ["USB-C"]
        else:
            rating = (fuses[ref]["rating"] or "").replace(" A", "").strip()
            lines = [ref, "%sA" % rating if rating else "-"]
        ly = y + od / 2 + P["LABEL"] / 2
        for i, t in enumerate(lines):
            labels.append((t, cx, at(0, ly + (i - (len(lines) - 1) / 2) * 1.9)[1]))
    inlay = []
    for s, cx, cy in labels:
        t = text_solid(s, cx, cy, face_top + 0.01, lab_h, lab_d)
        if t is not None:
            inlay.append(t)
    lab_solid = Part.makeCompound(inlay)
    plate = plate.cut(lab_solid)
    for (hx, hy, _hd) in L.holes():                 # the standoffs the board screws to from below (M3 heat-set inserts)
        qx, qy = bc(hx, hy)
        so = Part.makeCylinder(3.0, face_bot - T, V(qx, qy, T)).cut(Part.makeCylinder(2.0, 5.0, V(qx, qy, T - 0.5)))
        plate = plate.fuse(so)
    box.case.append(("case:lid", plate.removeSplitter(), "face"))
    box.add("FACE-LABELS", "the face's codes and ratings, filled white (D-767)", lab_solid, "white",
            what="every position's code and rating moulded in the face plate and filled white", source="fuses, relays (box FRB)",
            on="beside")

    # ---- the fuses, the relays and their holders on the board
    leads = {}                                       # the feed and ground cables' starts, from the lugs
    mini_holder = vendor(os.path.join(KICAD_3D, "Fuse.3dshapes", "Fuseholder_Blade_Mini_Keystone_3568.step"))
    for ref, (kind, x, y, rot) in face.items():
        cx, cy = at(x, y)
        if kind == "relay":
            sw, sd = (P["SOCKET_D"], P["SOCKET_W"]) if rot == 90 else (P["SOCKET_W"], P["SOCKET_D"])
            sock = B.cuboid(cx, cy, T, sw, sd, P["SOCKET_H"])
            box.add("%s-SOCKET" % ref, "%s's socket - Durakool DZ82AB-5-PCB (P292)" % ref, sock, "black",
                    what="the relay's PCB socket", source="00-CAR SP-8318, SP-8319")
            rw, rd = (P["RELAY_D"], P["RELAY_W"]) if rot == 90 else (P["RELAY_W"], P["RELAY_D"])
            body = B.rounded_box(cx, cy, T + P["SOCKET_H"], rw, rd, P["RELAY_H"], 1.0)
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
            top = face_top + P["FUSE_PROUD"] if kind != "maxi" else T + hh + P["MAXI_H"] - 8.0
            z0 = T + hh
            fw, fd = (t, w) if rot == 90 else (w, t)
            fz = B.cuboid(cx, cy, z0, fw, fd, top - z0)
            box.add(ref, "%s %s A - %s" % (ref, rating, fuses[ref]["label"]), fz, FUSE_COLOUR.get(rating, "white"),
                    what="the fuse, its top %s" % ("5 mm proud of the face, for the fingers" if kind != "maxi" else "standing up out of it"),
                    source="00-CAR S-689 (the MINI's 10.9 x 3.8 x 8.8); the ATO and MAXI class figures", on="%s-HOLDER" % ref)
        elif kind == "lug":
            # a Würth 7461097 REDCUBE pressed into the board's underside, the pigtail's lug and an M6 bolt under it (D-775)
            rc, rh = P["REDCUBE"], P["REDCUBE_H"]
            term = B.cuboid(cx, cy, -rh, rc, rc, rh).cut(Part.makeCylinder(3.0, rh + 1, V(cx, cy, -rh - 0.5)))
            box.add("%s-REDCUBE" % ref, "%s - Würth 7461097 REDCUBE M6 press-fit terminal (P303)" % ref, term, "metal",
                    what="the board's %s terminal, hanging under it" % ("feed" if ref == "J4" else "ground"),
                    source="00-CAR SP-8344 (10 x 10, 10.5 tall)", on="plate")
            # the lug's palm under the terminal, its barrel pointing forward (+y) at the grommet (D-776)
            awg_d = P["AWG2_OD"] if ref == "J4" else P["AWG4_OD"]
            pr, zl = P["LUG_PALM_R"], -rh - 2.5
            palm = Part.makeCylinder(pr, 2.5, V(cx, cy, zl)).cut(Part.makeCylinder(3.25, 3, V(cx, cy, zl - 0.5)))
            palm = palm.fuse(B.cuboid(cx, cy + 6.5, zl, 9.0, 13.0, 2.5))
            zc = zl - awg_d / 2 + 1.5
            palm = palm.fuse(Part.makeCylinder(awg_d / 2, 18.0, V(cx, cy + 12.0, zc), V(0, 1, 0)))
            bolt = Part.makeCylinder(5.0, 4.0, V(cx, cy, zl - 4.0)).fuse(Part.makeCylinder(3.0, 9.0, V(cx, cy, zl)))
            box.add("%s-LUG" % ref, "%s - the pigtail's %s, its M6 lug and bolt (P304)" % (ref, "2 AWG feed" if ref == "J4" else "4 AWG ground"),
                    palm.fuse(bolt), "metal", what="the lug bolted on from below, its barrel toward the forward wall's grommet",
                    source="P304 - the lug a class figure", on="%s-REDCUBE" % ref)
            leads[ref] = (cx, cy + 30.0, zc, awg_d / 2)      # where its cable leaves the barrel
        elif kind == "usb":
            # GCT's USB4115 standing on the board, its mouth 1.9 under the face's top (00-CAR SP-8345; D-777)
            ay = rot == 90
            bl, bw = P["USBC_BODY"]
            ml, mw = P["USBC_MOUTH"]
            sock = stadium(cx, cy, T, bl, bw, P["USBC_H"], ay).cut(stadium(cx, cy, T + P["USBC_H"] - 6.6, ml, mw, 7.0, ay))
            sock = sock.fuse(B.cuboid(cx, cy, T + P["USBC_H"] - 6.4, 0.7 if ay else 6.6, 6.6 if ay else 0.7, 5.6))
            box.add("J7", "J7 - the laptop's USB-C, GCT USB4115-03-C on the board (D-777)", sock, "metal",
                    what="the service socket, its mouth up under the face's circle", source="00-CAR SP-8345 (8.94 x 3.16, 9.30 tall)")

    # ---- the board's other parts, each from its KiCad 3D model where frb_board_pcb.py placed it (its placement file),
    #      the lap pads under the board, and the pigtail's wires gathered from each band of pads to the grommet
    drawn = set(face) | {"J1", "J2", "J3", "J4", "J5", "J6", "J8"}
    pl = placement()
    under = []
    for e in (pl or {}).get("parts", []):
        ref = e["ref"]
        if ref in drawn or ref.startswith("H"):
            continue
        shape = board_part(e, bc, T)
        if shape is None:
            continue
        colour = {"R": "black", "C": "tan", "D": "black", "Q": "black", "U": "black", "Y": "metal", "F": "amber",
                  "J": "metal"}.get(ref[0], "grey")
        if ref == "J7":
            for p_ in [p_ for p_ in box.parts if p_["id"] == "J7"]:
                box.parts.remove(p_)                 # the USB4115's own model over the drawn one
        box.add(ref, "%s - %s" % (ref, e["value"]), shape, colour, what="on the board's %s" % ("top" if e["side"] == "F" else "underside"),
                source="KiCad's model (%s)" % os.path.basename(e["models"][0]["file"]) if e["models"] else "its courtyard",
                on="plate")
        if e["side"] == "B":
            under.append(ref)
    pads = []
    for e in (pl or {}).get("parts", []):
        for pd in e.get("pads", []):
            if pd["b"]:
                qx, qy = bc(pd["x"], pd["y"])
                rot = abs(e["rot"]) % 180 == 90
                w, h = (pd["h"], pd["w"]) if rot else (pd["w"], pd["h"])
                pads.append(B.cuboid(qx, qy, -0.07, w, h, 0.07))
    if pads:
        box.add("LAP-PADS", "the pigtail's lap pads under the board, pad n = DP-FRB n (D-764, D-768)", Part.makeCompound(pads),
                "copper", what="each wire lap-soldered to its pad", source="frb_board_layout.lap_pads()", on="plate")
    # the wires: from each band of pads, along the band to the grommet's line, then forward to the grommet, near the cover
    area = {"16": 2.9, "12": 5.3, "8": 11.0}                # a wire's outside, mm2: TXL 16 / 12 / 8 AWG, 1.9 / 2.6 / 3.7 OD
    bands = {}
    for c, (x, y, w, l, size, band) in L.lap_pads().items():   # a pad the plan sets apart (band None) is its own bundle
        bands.setdefault(band if band else ("pad", c), []).append((x, y, size))
    zf = bottom + wt
    trunk = []
    for band, items in bands.items():
        r = max(1.5, (sum(area[s_] for _x, _y, s_ in items) / 3.1416 / 0.75) ** 0.5)   # a bundle packs to about 75 %
        z = zf + r + 0.3
        xs = [x for x, _y, _s in items]
        by = items[0][1]
        far = min(xs) if abs(min(xs) - L.board(m.slot_x(), 0)[0]) > abs(max(xs) - L.board(m.slot_x(), 0)[0]) else max(xs)
        p1, p2 = (*bc(far, by), z), (sx, bc(0, by)[1], z)
        p3 = (sx, BY / 2 - wt - 1.0, slot_z0 + P["SLOT_H"] / 2)
        seg = tube(p1, p2, r).fuse(Part.makeSphere(r, V(*p2))).fuse(tube(p2, p3, r))
        trunk.append(seg)
    if trunk:
        inside = trunk[0]
        for t_ in trunk[1:]:
            inside = inside.fuse(t_)
        box.add("PIGTAIL-INSIDE", "the pigtail's wires inside, from each band of lap pads to the grommet (D-768, D-776)",
                inside, "black", what="the wires gathered under the board", source="a judgement - frb_board_layout.lap_pads()",
                on="beside")

    # ---- the soldered links under the board (D-782): the bus's two from F30's output to each row's pad, the feed's from
    #      J4's stud to F30's input and to the blade fuses' strip, each a 10 AWG wire (two for the strip) near the board
    lk = L.links()
    j4 = bc(*L.terminals()["J4"])
    r10 = 3.4 / 2                                           # a 10 AWG GXL's outside
    zl = bottom + wt + 8.0                                  # clear of the pigtail's bundles, under the board
    runs = [(lk["bus_f30"], lk["bus_row2"]), (lk["bus_f30"], lk["bus_row1"])]
    ends = [bc(lk["feed_f30"][0], lk["feed_f30"][1]), bc(lk["feed_strip"][0], lk["feed_strip"][1])]
    wires = []
    for a_, b_ in runs:
        wires.append(tube((*bc(a_[0], a_[1]), zl), (*bc(b_[0], b_[1]), zl), r10))
    for e_ in ends:
        wires.append(tube((*j4, zl), (*e_, zl), r10))
    links = wires[0]
    for w_ in wires[1:]:
        links = links.fuse(w_)
    box.add("LINKS", "the soldered links under the board: the always-hot bus to each row of minis, the feed from J4 to F30 and "
            "to the blade fuses' strip (D-782)", links, "red", what="10 AWG GXL (P018), lap-soldered; the feed's on J4's stud",
            source="frb_board_layout.links()", on="beside")

    # ---- the pigtail's grommet in the forward wall by the inboard corner, flat, under the board (D-776)
    xe = -BX / 2
    yw = BY / 2
    grom = B.cuboid(sx, yw - wt / 2, slot_z0, P["SLOT_W"], wt + 2.0, P["SLOT_H"])
    grom = grom.fuse(B.cuboid(sx, yw + 1.5, slot_z0 - 3.0, P["SLOT_W"] + 6.0, 3.0, P["SLOT_H"] + 6.0))
    box.add("PIGTAIL-GROMMET", "the pigtail's flat sealed grommet in the forward wall (D-768, D-776)", grom, "black",
            what="the wires' one way out of the box, sealed", source="a choice - frb_box_params.py SLOT_W x SLOT_H", on="beside")

    # ---- the bracket inboard of the box (D-768): the DRBM-3A (drawn from SP-8327 / SP-8330), TE's receptacle and plug,
    #      the studs; the flange's long side along y, its top level with the face, the plug mated from the inboard side
    xf = xe - P["PIGTAIL_LEN"]                       # the flange's outer face
    fl_mid = face_top - P["FLANGE_H"] / 2 - 2.0
    open_cy = P["FLANGE_L"] / 2 - (P["FLANGE_L"] - P["FLANGE_SCREW_X"]) / 2 - 65.0   # the DRB opening's centre (SP-8330)
    stud_y = open_cy - P["STUD_X"]
    fl = B.cuboid(xf + 3.0, 0, fl_mid - P["FLANGE_H"] / 2, 6.0, P["FLANGE_L"], P["FLANGE_H"])
    box.add("DRBM-3A", "the DRBM-3A interface flange with its two 125 A studs, on the bracket (D-765, D-768)", fl, "black",
            what="the flange on its bracket", source="00-CAR SP-8327 to SP-8330 (TE DRBM-3X)", on="beside")
    xb = xf + 6.0
    brk = B.cuboid(xb + P["BRACKET_T"] / 2, 0, fl_mid - P["FLANGE_H"] / 2 - 5.0, P["BRACKET_T"], P["FLANGE_L"] + 10.0,
                   P["FLANGE_H"] + 5.0 + 2.0)
    brk = brk.cut(B.cuboid(xb + P["BRACKET_T"] / 2, open_cy, fl_mid - 71.17 / 2, 3 * P["BRACKET_T"], 121.03, 71.17))
    for dz in (-P["STUD_PITCH"] / 2, P["STUD_PITCH"] / 2):     # the studs one above the other, across the flange's short side
        brk = brk.cut(Part.makeCylinder(22.99 / 2, 3 * P["BRACKET_T"], V(xb - P["BRACKET_T"], stud_y, fl_mid + dz), V(1, 0, 0)))
    brk = brk.fuse(B.cuboid(xb + 20.0, 0, face_top - 2.0 - P["BRACKET_T"], 40.0, P["FLANGE_L"] + 10.0, P["BRACKET_T"]))
    box.add("DRB-BRACKET", "the plug's bracket, fixed to the dash frame inboard of the box (D-768)", brk, "metal",
            what="3 mm aluminium angle carrying the DRBM-3A", source="a choice - its place confirm with the dash (R11)",
            on="beside")
    xr = xb + P["BRACKET_T"]
    rec = vendor(os.path.join(LIB, "deutsch-drb12-102pae-l018-te", "c-drb12-102pae-l018-99-3d.stp"), rot_x=90, rot_z=90)
    rec_back = xr + P["RECEPT_IN"]
    if rec is not None:
        rec = to_bbox(rec, x0=xr, cy=open_cy, cz=fl_mid)
        rec_back = rec.BoundBox.XMax
        box.add("DRB-RECEPTACLE", "DP-FRB - the DRB12-102PAE-L018 receptacle, on the pigtail's end (P286)",
                rec, "black", what="the plug's receptacle", source="TE's model (03-cad deutsch-drb12-102pae-l018-te)", on="beside")
    plug = vendor(os.path.join(LIB, "deutsch-drb16-102sae-l018-te", "c-drb16-102sae-l018-99-3d.stp"), rot_x=-90, rot_z=90)
    if plug is not None:
        plug = to_bbox(plug, x1=xf, cy=open_cy, cz=fl_mid)
        box.add("DRB-PLUG", "DP-FRB - the DRB16-102SAE-L018 plug on the harness (P286)", plug, "black",
                what="the harness's plug", source="TE's model (03-cad deutsch-drb16-102sae-l018-te)", on="beside")
    studs = {}
    for sid, dz, r, nm in (("FEED-STUD", P["STUD_PITCH"] / 2, 4.0, "the M8 feed stud - C03's 2 AWG, C10 on to the PMU-24"),
                           ("GND-BAR", -P["STUD_PITCH"] / 2, 5.0, "the M10 ground stud - C16 to the chassis")):
        sz = fl_mid + dz
        st = Part.makeCylinder(r, P["STUD_IN"] + P["STUD_OUT"], V(xb - P["STUD_OUT"], stud_y, sz), V(1, 0, 0))
        st = st.fuse(Part.makeCylinder(r + 3.5, 6.0, V(xf - 6.0, stud_y, sz), V(1, 0, 0)))
        box.add(sid, nm + " (D-765)", st, "metal", what="a 125 A power stud through the flange",
                source="00-CAR SP-8328", on="beside")
        studs[sid] = (xb + P["STUD_IN"], stud_y, sz)

    # ---- the pigtail: the bundle from the grommet to the receptacle's back, the feed and ground leads to the studs' inner ends
    #      (D-776): out of the forward wall, a turn, then inboard to the bracket; the feed and ground from their lugs
    zs = slot_z0 + P["SLOT_H"] / 2
    a = (sx, yw + 3.0, zs)
    bend = (sx, yw + 30.0, zs)
    r = P["PIGTAIL_D"] / 2
    run = (xe - 40.0, yw + 30.0, zs)                 # along the box's forward face, then on to the bracket
    pig = tube(a, bend, r).fuse(Part.makeSphere(r, V(*bend))).fuse(tube(bend, run, r)).fuse(Part.makeSphere(r, V(*run)))
    pig = pig.fuse(tube(run, (rec_back, open_cy, fl_mid), r))
    box.add("FRB-PIGTAIL", "the FRB's pigtail - about 100 conductors in its sleeve (D-768, D-776)",
            pig, "black", what="the box's wires out to the plug", source="a choice - its length confirm (R11)",
            on="PIGTAIL-GROMMET")
    outside = ["FRB-PIGTAIL", "PIGTAIL-GROMMET", "DRB-RECEPTACLE", "DRB-PLUG", "DRBM-3A", "DRB-BRACKET", "FEED-STUD", "GND-BAR"]
    for ref, sid, what in (("J4", "FEED-STUD", "2 AWG feed"), ("J5", "GND-BAR", "4 AWG ground")):
        lx, ly, lz, lr = leads[ref]
        p1, p2 = (lx, yw + 3.0, lz), (lx, yw + 30.0, lz)
        p3 = (xe - 40.0, yw + 30.0, lz)
        lead = tube((lx, ly, lz), p1, lr).fuse(tube(p1, p2, lr)).fuse(Part.makeSphere(lr, V(*p2))).fuse(tube(p2, p3, lr))
        lead = lead.fuse(Part.makeSphere(lr, V(*p3))).fuse(tube(p3, studs[sid], lr))
        box.add("%s-CABLE" % ref, "the pigtail's %s, %s's lug to the %s stud (D-775, D-776)" % (what, ref, sid.split("-")[0].lower()),
                lead, "black", what="under the board to the grommet, then with the pigtail to the bracket",
                source="a choice - its route confirm (R11)", on="beside")
        outside.append("%s-CABLE" % ref)
    for i, a_ in enumerate(outside):                 # all of these meet or run together beyond the box: their boxes overlap
        for b_ in outside[i + 1:]:
            box.allow_touch(a_, b_)
    # inside, the two cables pass each other's terminal and lug by CABLE_CLEAR (face_layout()): their bounding boxes overlap
    for a_, b_ in (("J5-CABLE", "J4-REDCUBE"), ("J5-CABLE", "J4-LUG"), ("J5-LUG", "J4-REDCUBE"), ("J5-LUG", "J4-LUG"),
                   ("J4-CABLE", "J5-LUG"), ("J5-LUG", "J4-CABLE")):
        box.allow_touch(a_, b_)
    for p_ in box.parts:                             # the wires inside lie among the parts under the board
        if p_["id"] != "PIGTAIL-INSIDE" and p_["shape"].BoundBox.ZMin < 0:
            box.allow_touch("PIGTAIL-INSIDE", p_["id"])
    for a_ in ("J4-LUG", "J4-CABLE", "J4-REDCUBE", "J5-LUG", "J5-CABLE", "PIGTAIL-INSIDE"):   # the feed's links start on
        box.allow_touch("LINKS", a_)                 # J4's stud and lie with the cables and the bundles under the board
    # no port: the DRB pair is drawn as parts from TE's models; DP-FRB's scene link is export_glb's (D-764)
    box.note("the box %.0f x %.0f x %.0f mm, the relays %.1f mm proud of the face; the plug's bracket %.0f mm inboard (Y129, D-768)"
             % (BX, BY, d["box_z"], d["relay_top"], P["PIGTAIL_LEN"]))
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
