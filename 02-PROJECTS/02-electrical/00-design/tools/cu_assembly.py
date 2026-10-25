"""cu_assembly.py - the Control Unit's 3D model (work row Y103; D-705, D-706, D-707, D-709, D-711, D-712, D-713, D-717,
D-718, D-719, D-721, D-727, D-733). Run by mockup.py (and export_glb_fc.py for the app) through FreeCAD's headless
interpreter, never on its own:

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/tools/mockup.py --pass cu-assembly

Holds no dimension: every number is control-unit/data/cu_assembly_params.py's, and the three boards are read from their
own STEP exports (cu-carrier, cu-face-board, cu-pocket-board; Y102), the pigtail's receptacles from TE's models in
03-cad's library. What it draws, in the params' frame (X across the face from its left seen from the cabin, Y back from
the face's front, Z up from the face's bottom):

  the case       the body (floor, sides, rear wall with the boot's hole, the carrier's bosses, the side M5 inserts'
                 bosses, the lid's corner bosses), the lid (the flat top under the stereo), the printed face with its
                 lugs and the centre knob's counterbore, the vinyl wrap over it with its green stitching (D-727)
  the insides    the carrier, the face board, the two pockets' sockets, the screen, the encoders and keys the boards'
                 STEPs have no model of, the Teensy on its kit, the mated plugs, the printed knobs (D-713), key caps and
                 bezel, rockers, trim rings, light ring and dot pipes, the inserts and screws
  outside        the boot, the pigtail's trunk and two legs ending in TE's DRC14-24PA / DRC14-24PB (D-709, D-719),
                 the Teensy's USB lead (D-711)

Then it checks every inside solid against every case solid and the moving parts against each other, and writes the
model. Exit codes as mockup.py says.
"""
import json
import math
import os

import FreeCAD
import Part
from FreeCAD import Vector as V

import parts

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
LIB = os.path.join(ROOT, "02-PROJECTS", "03-cad", "model", "library", "electrical")
DRC = {"A": os.path.join(LIB, "deutsch-drc14-24pa-te", "c-drc14-24pa-f-3d.stp"),
       "B": os.path.join(LIB, "deutsch-drc14-24pb-te", "c-drc14-24pb-f-3d.stp")}
OUTPUTS = ("cu-assembly.FCStd", "cu-assembly.step", "cu-assembly-body.step", "cu-assembly-lid.step",
           "cu-assembly-face.step", "cu-assembly-wrap.step", "cu-assembly-exploded.step")
CASE_PARTS = ("body", "lid", "face", "wrap")             # the stitching, when there is any, is in cu-assembly.step
TOL = 0.5          # mm3: a common volume this small is a touch, not an interference


class NS(dict):
    def __getattr__(self, k):
        try:
            return self[k]
        except KeyError:
            raise AttributeError(k)

    def __setattr__(self, k, v):
        self[k] = v


def n(x):
    return ("%.2f" % x).rstrip("0").rstrip(".")


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl_y(x, z, r, y0, y1):
    return Part.makeCylinder(r, y1 - y0, V(x, y0, z), V(0, 1, 0))


def cyl_z(x, y, r, z0, z1):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))


def cyl_x(y, z, r, x0, x1):
    return Part.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))


def fuse(shapes):
    shapes = [s for s in shapes if s is not None]
    out = shapes[0]
    for s in shapes[1:]:
        out = out.fuse(s)
    return out.removeSplitter() if hasattr(out, "removeSplitter") else out


def placed(shape, rows):
    """A shape moved by a 3 x 4 matrix (rotation rows and the offset in the last column)."""
    m = FreeCAD.Matrix(rows[0][0], rows[0][1], rows[0][2], rows[0][3],
                       rows[1][0], rows[1][1], rows[1][2], rows[1][3],
                       rows[2][0], rows[2][1], rows[2][2], rows[2][3], 0, 0, 0, 1)
    s = shape.copy()
    s.transformShape(m, True)
    return s


def tube(pts, r):
    """A lead along a polyline: a cylinder per leg and a ball at each bend, as one compound."""
    pts = [p if isinstance(p, FreeCAD.Vector) else V(*p) for p in pts]
    segs = []
    for a, b in zip(pts, pts[1:]):
        d = b.sub(a)
        if d.Length > 1e-6:
            segs.append(Part.makeCylinder(r, d.Length, a, d))
    segs += [Part.makeSphere(r, p) for p in pts[1:-1]]
    return Part.makeCompound(segs)


def ribbon(pts, w, t=0.3):
    """A flat cable along a polyline: a w x t strip per leg, its width along X."""
    segs = []
    pts = [V(*p) for p in pts]
    for a, b in zip(pts, pts[1:]):
        d = b.sub(a)
        if d.Length < 1e-6:
            continue
        s = Part.makeBox(w, d.Length, t, V(-w / 2.0, 0, -t / 2.0))
        s.Placement = FreeCAD.Placement(a, FreeCAD.Rotation(V(0, 1, 0), d))
        segs.append(s)
    return Part.makeCompound(segs)


def fp_at(pcb, ref):
    """(x, y, rotation, 'F' or 'B') of a footprint in a .kicad_pcb, read from its text; None when it is not there."""
    try:
        txt = open(pcb, encoding="utf-8").read()
    except OSError:
        return None
    k = txt.find('(property "Reference" "%s"' % ref)
    if k < 0:
        return None
    start = txt.rfind("(footprint ", 0, k)
    block = txt[start:k]
    side = "B" if '(layer "B.Cu")' in block[:400] else "F"
    import re
    m = re.search(r"\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", block)
    return float(m.group(1)), float(m.group(2)), float(m.group(3) or 0), side


# ------------------------------------------------------------------------------------------- the sources --
def load_source(cad_dir, P):
    """The boards' STEPs and TE's receptacles, read once."""
    src = {"problems": [], "notes": [], "steps": {}}
    for b in ("cu-carrier", "cu-face-board", "cu-pocket-board"):
        p = parts.board_file(b, "step")
        if not os.path.exists(p):
            src["notes"].append("%s.step is not there: export it from the laid-out board (kicad-cli pcb export step); "
                                "a plain slab stands in" % b)
            continue
        try:
            src["steps"][b] = Part.read(p)
        except Exception as e:  # noqa: BLE001
            src["notes"].append("%s.step unreadable (%s): a slab stands in" % (b, e))
    src["drc"] = {}
    for k, p in DRC.items():
        if os.path.exists(p):
            src["drc"][k] = Part.read(p)
        else:
            src["notes"].append("TE's DRC14-24P%s model is not in 03-cad's library: a block stands in" % k)
    return src


# ------------------------------------------------------------------------------------------- the numbers --
def derive(P):
    D = NS(notes=[], problems=[])
    D.FT = P["FACE_PRINT_T"] + P["WRAP_T"]
    D.face_w, D.face_h = P["FACE_W"], P["FACE_H"]
    D.x0 = (P["FACE_W"] - P["CASE_W"]) / 2.0
    D.x1 = D.x0 + P["CASE_W"]
    D.z0 = (P["FACE_H"] - P["CASE_H"]) / 2.0
    D.z1 = D.z0 + P["CASE_H"]
    D.fb_y0 = D.FT + P["PANEL_GAP"]                       # the face board's front
    D.fb_y1 = D.fb_y0 + P["BOARD_T"]
    D.fb_x0 = (P["FACE_W"] - P["PANEL_W"]) / 2.0
    D.fb_z0 = (P["FACE_H"] - P["PANEL_H"]) / 2.0
    D.fb_z1 = D.fb_z0 + P["PANEL_H"]
    D.c_y0 = D.fb_y1 + P["CARRIER_GAP"]                   # the carrier's front edge
    D.c_y1 = D.c_y0 + P["CARRIER_D"]
    D.c_x0 = (P["FACE_W"] - P["CARRIER_W"]) / 2.0
    D.CW, D.PW = P["CARRIER_W"], P["PANEL_W"]
    D.c_zb = D.z0 + P["FLOOR"] + P["BOSS_H"]              # its underside
    D.c_zt = D.c_zb + P["BOARD_T"]
    D.y_rear_in = D.c_y1 + P["REAR_ROOM"]
    D.y_back = D.y_rear_in + P["WALL"]
    # the controls on the face (params CONTROLS: x from the face's centre line, z down from its top)
    D.ctrl = {}
    for name, kind, x, z, size in P["CONTROLS"]:
        D.ctrl[name] = NS(kind=kind, X=P["FACE_W"] / 2.0 + x, Z=P["FACE_H"] - z, size=size)
    D.lid_z0 = D.z1 - P["LID"]
    # the pigtail's two receptacles, for the app's scene (export_glb_fc.py): each one's mating face centre at its
    # leg's end, 44.2 (TE's model) past it, mating along +Y (outside() draws them so)
    D.boot_x, D.boot_z = P["BOOT_X"], D.c_zt + 6.0
    D.legs = pigtail_legs(P, D)
    D.conns = [NS(name="DP-DCU-%s" % k, X=g["face"].x, Y=g["face"].y, Z=g["face"].z, rx=g["rx"], rz=g["rz"],
                  part="DRC14-24P%s" % k, fitted=True, row="pigtail") for k, g in D.legs.items()]
    # the lid: its front edge rests on a ledge behind the face's top, its back held by two screws in the rear corners
    # (Y143: the front pair that stood between the face board and the carrier met the pockets' leads and parts)
    D.lid_pts = [(x, D.y_rear_in - 4.0) for x in (D.x0 + P["WALL"] + 3.5, D.x1 - P["WALL"] - 3.5)]
    # the pockets (block 02.32 (a)): the USB4120 (8.94 x 3.16 mouth, 6.5 tall, SP-8274) upright on its strip, tipped
    # POCKET_TILT; its mouth's centre set back as little as lets its top edge stay behind the face's front and the
    # strip's top edge behind the face's back
    t = math.radians(P["POCKET_TILT"])
    c, s = math.cos(t), math.sin(t)
    hl = P["POCKET_STRIP_L"] / 2.0
    D.pocket_y = max(0.3 + 4.47 * s, D.FT + 0.2 - (6.5 * c - hl * s))
    D.pocket_back = D.pocket_y + (6.5 + P["POCKET_T"]) * c + hl * s
    # the encoders: (part, mounting surface over the board, bushing radius, bushing length, shaft from the mount)
    D.enc = {"seat knob left": ("PEL12S-4225G", 7.0, 4.5, 12.0, 25.0), "seat knob right": ("PEL12S-4225G", 7.0, 4.5, 12.0, 25.0),
             "centre knob": ("PEC11R-4225F", 7.5, 3.5, 7.0, 25.0)}
    for name, (_pn, mh, br, bl, sl) in D.enc.items():
        mount = D.fb_y0 - mh
        D.ctrl[name].mount = mount
        D.ctrl[name].bush_front = mount - bl
        D.ctrl[name].tip = -P["KNOB_PROUD"] + P["SHAFT_TIP"]
        D.ctrl[name].cut = sl - (mount - D.ctrl[name].tip)          # what comes off the shaft
    return D


def pigtail_legs(P, D):
    """The pigtail's two legs (D-709, D-719): out of the trunk's end, each turns to face where the harness comes from
    (HARNESS_FROM), A to one side and B to the other, so the harness plug's wires leave its back straight toward the
    panel and never through a connector. {key: {"path", "end" (the receptacle's cable end), "face" (its mating face),
    "d" (its axis), "rx", "rz" (that axis as the scene's Euler angles: +Y onto d)}}."""
    xb, zb = D.boot_x, D.boot_z
    T = V(xb, D.y_back + P["TRUNK_L"], zb)
    h = V(*P["HARNESS_FROM"])
    out = {}
    for key, side, L in (("A", -1, P["LEG_A_L"]), ("B", 1, P["LEG_B_L"])):
        d0 = h.sub(T)
        d0.normalize()
        u = d0.cross(V(0, 0, 1))
        if u.Length < 1e-6:
            u = V(1, 0, 0)
        u.normalize()
        start = T.add(V(0, 12.0, 0))
        knee = start.add(u * (side * P["LEG_DX"]))
        d = h.sub(knee)
        d.normalize()
        end = knee.add(d * L)
        face = end.add(d * 44.2)
        rz = math.degrees(math.asin(max(-1.0, min(1.0, -d.x))))
        rx = math.degrees(math.atan2(d.z, d.y))
        out[key] = {"path": [V(xb, T.y - 4.0, zb), start, knee, knee.add(d * 8.0), end], "end": end, "face": face, "d": d,
                    "rx": round(rx, 2), "rz": round(rz, 2)}
    return out


def validate(P, src, U=None):
    problems = []
    for k in ("WALL", "FLOOR", "LID", "FACE_PRINT_T", "WRAP_T", "PANEL_GAP", "BOSS_H"):
        if not isinstance(P.get(k), (int, float)) or P[k] <= 0:
            problems.append("%s is %r: it must be a positive number of mm" % (k, P.get(k)))
    if problems:
        return problems, NS(notes=[]), None
    if abs(P["FACE_W"] - P["HEAD_UNIT_NOSE_W"]) > 0.01:
        problems.append("FACE_W %s is not the stereo's nose (%s): D-705 holds the face to it - set FACE_W back"
                        % (n(P["FACE_W"]), n(P["HEAD_UNIT_NOSE_W"])))
    if abs(P["CASE_W"] - P["HEAD_UNIT_CHASSIS_W"]) > 0.01:
        problems.append("CASE_W %s is not the stereo's chassis (%s): D-705 holds the case to it - set CASE_W back"
                        % (n(P["CASE_W"]), n(P["HEAD_UNIT_CHASSIS_W"])))
    D = derive(P)
    room = D.lid_z0 - D.c_zt
    if room < P["PART_MAX_H"] + 1.0:
        problems.append("the case's %s inside over the carrier is less than its tallest part (%s) and 1 of air: raise "
                        "CASE_H or lower BOSS_H" % (n(room), n(P["PART_MAX_H"])))
    # the pockets' sockets between the face and the face board: the socket (6.5) and its strip (1.0) along the tilt,
    # the strip's 7 across it (block 02.32, option (a))
    if D.pocket_back > D.fb_y0 - 0.3:
        problems.append("a pocket's socket and strip reach %s behind the face's front, past the face board's front (%s) "
                        "less 0.3: raise PANEL_GAP (the encoders' bushings then stand less proud of the face)"
                        % (n(D.pocket_back), n(D.fb_y0)))
    # the encoders' bushings through the face for their nuts (00-CAR SP-8271, SP-8272), the shafts cut to the knobs
    for name in ("seat knob left", "centre knob"):
        c = D.ctrl[name]
        if c.bush_front > P["NUT_CB_DEPTH"] - 2.0:
            problems.append("%s's bushing ends %s behind the face's front: too short for its nut in the %s counterbore"
                            % (name, n(c.bush_front), n(P["NUT_CB_DEPTH"])))
        D.notes.append("%s: bushing %s proud of the face, its nut in a %s counterbore; shaft cut by %s to end %s inside "
                       "the knob's front (block 02.33)" % (name, n(-c.bush_front), n(P["NUT_CB_DEPTH"]), n(c.cut), n(P["SHAFT_TIP"])))
    D.problems = problems
    return problems, D, None


# ------------------------------------------------------------------------------------------- the insides --
def _item(name, shape, kind="part", colour="part", **kw):
    d = {"name": name, "shape": shape, "kind": kind, "colour": colour}
    d.update(kw)
    return d


def _board(src, name, rows, slab):
    s = src["steps"].get(name)
    if s is None:
        return placed(slab, rows), True
    return placed(s, rows), False


def build_insides(P, D, src, standin=False):
    out = []
    W, H = P["FACE_W"], P["FACE_H"]
    # ---- the carrier: KiCad's x runs from the car's right, its front edge at y = 0 (cu_carrier_pcb.py)
    rows = [[-1, 0, 0, D.c_x0 + P["CARRIER_W"]], [0, -1, 0, D.c_y0], [0, 0, 1, D.c_zb]]
    slab = box(0, -P["CARRIER_D"], 0, P["CARRIER_W"], 0, P["BOARD_T"])
    sh, stand = _board({} if standin else src, "cu-carrier", rows, slab) if not standin else (placed(slab, rows), True)
    out.append(_item("carrier" + (" (slab)" if stand else ""), sh, "board", "board"))
    # the Teensy 4.1 on its low-profile kit (P277): 61 x 18, its top 10.6 over the carrier (D-719); KiCad's socket has
    # no model - the board's place is its socket's (J10 at x 26.5, y 77, a half turn: 10 to 27.8 across, 17 to 78 along)
    tx0, tx1 = D.c_x0 + P["CARRIER_W"] - 27.8, D.c_x0 + P["CARRIER_W"] - 10.0
    out.append(_item("Teensy 4.1 on its low-profile kit", box(tx0, D.c_y0 + 17.3, D.c_zt + 9.0, tx1, D.c_y0 + 78.3,
                                                                D.c_zt + 10.6), "part", "teensy"))
    # the pigtail's mated plugs on J1 / J2 (Micro-Fit 43025-2400, about 41 x 10 x 10 behind the headers) and J3
    # (name, pin 1's x on the carrier, the pins' span from pin 1 - the footprints turned a half, so toward lower x -
    # and the plug's width): Micro-Fit 12 columns at 3.0, Mini-Fit Jr 2 columns at 4.2
    for nm, xk, span, w in (("DP-DCU-A plug (Micro-Fit 43025-2400)", 67.0, 33.0, 41.2),
                            ("DP-DCU-B plug (Micro-Fit 43025-2400)", 112.0, 33.0, 41.2),
                            ("feeds plug (Mini-Fit Jr 5557-04R)", 141.0, 4.2, 9.6)):
        xc = D.c_x0 + P["CARRIER_W"] - (xk - span / 2.0)
        out.append(_item(nm, box(xc - w / 2.0, D.c_y1, D.c_zt, xc + w / 2.0, D.c_y1 + 10.0, D.c_zt + 9.0), "part", "plug"))
    # ---- the face board: KiCad's front faces the face, x from the face's left (cu_face_board_pcb.py)
    rows = [[1, 0, 0, D.fb_x0], [0, 0, -1, D.fb_y1], [0, 1, 0, D.fb_z1]]
    slab = box(0, -P["PANEL_H"], 0, P["PANEL_W"], 0, P["BOARD_T"])
    sh, stand = (placed(slab, rows), True) if standin else _board(src, "cu-face-board", rows, slab)
    out.append(_item("face board" + (" (slab)" if stand else ""), sh, "board", "board"))
    # the parts its STEP has no model of: the encoders (12.4 x 13.2 bodies; the PEL12S's mounting surface 7.0 up, the
    # PEC11R's 7.5 - confirm) with their bushings and shafts, the twelve TLL62 (6.1 square, 4.8 body, 7.0 stem)
    for name, (enc, mh, bush_r, bush_l, shaft) in sorted(D.enc.items()):
        c = D.ctrl[name]
        body = box(c.X - 6.6, c.mount, c.Z - 6.2, c.X + 6.6, D.fb_y0, c.Z + 6.2)
        bushing = cyl_y(c.X, c.Z, bush_r, c.bush_front, c.mount)
        sh = cyl_y(c.X, c.Z, 3.0, c.tip, c.mount).cut(box(c.X - 3.1, c.tip - 0.1, c.Z + 1.5, c.X + 3.1, c.tip + 10.0, c.Z + 3.1))
        out.append(_item("%s encoder (%s, its shaft cut by %s)" % (name, enc, n(c.cut)), fuse([body, bushing, sh]), "part", "encoder"))
        nut_r = (P["NUT_CB_D_CENTRE"] if name == "centre knob" else P["NUT_CB_D_SEAT"]) / 2.0 - 0.5
        nut = Part.makePolygon([V(c.X + nut_r * math.cos(math.radians(30 + 60 * k)), P["NUT_CB_DEPTH"] - 2.0,
                                  c.Z + nut_r * math.sin(math.radians(30 + 60 * k))) for k in range(7)])
        nut = Part.Face(nut).extrude(V(0, 2.0, 0)).cut(cyl_y(c.X, c.Z, bush_r, -1, P["NUT_CB_DEPTH"] + 1))
        out.append(_item("%s encoder's nut and washer" % name, nut, "part", "metal"))
    keys = D.ctrl["key grid"]
    for i, (dx, dz) in enumerate(((-4.2, 4.7), (4.2, 4.7), (-4.2, -4.7), (4.2, -4.7))):
        x, z = keys.X + dx, keys.Z + dz
        out.append(_item("key switch %d (TLL62)" % (i + 1), fuse([box(x - 3.05, D.fb_y0 - 4.8, z - 3.05, x + 3.05, D.fb_y0, z + 3.05),
                                                                    cyl_y(x, z, 1.7, D.fb_y0 - 7.0, D.fb_y0 - 4.8)]), "part", "switch"))
    for side in ("window switch left", "window switch right"):
        c = D.ctrl[side]
        off = -0.2 if side.endswith("left") else 0.2
        for dx in (-3.55, 3.55):
            for dz in (4.7, -4.7):
                x, z = c.X + off + dx, c.Z + dz
                out.append(_item("%s TLL62, %s %s" % (side, "up" if dz > 0 else "down", "right" if dx > 0 else "left"),
                                 fuse([box(x - 3.05, D.fb_y0 - 4.8, z - 3.05, x + 3.05, D.fb_y0, z + 3.05),
                                       cyl_y(x, z, 1.7, D.fb_y0 - 7.0, D.fb_y0 - 4.8)]), "part", "switch"))
    # the screen (ER-TFT1.47A1-1, 00-CAR SP-8276): its glass against the face's back in the window, its flex folded to J2
    sc = D.ctrl["screen"]
    out.append(_item("screen (ER-TFT1.47A1-1)", box(sc.X - 36.28 / 2, D.FT, sc.Z - 19.39 / 2, sc.X + 36.28 / 2, D.FT + 1.46,
                                                  sc.Z + 19.39 / 2), "part", "screen"))
    out.append(_item("screen's flex", box(sc.X + 18.14, D.FT + 0.4, sc.Z - 2.25, sc.X + 19.0, D.fb_y0 - 0.2, sc.Z + 2.25),
                     "part", "flex"))
    # ---- the pockets' sockets: block 02.32, option (a) - the USB4120 on a 12 x 7 strip, square to the 30-degree pocket
    for name in ("USB-C driver", "USB-C passenger"):
        side = "driver" if name.endswith("driver") else "passenger"
        for nm, sh, kind, col in pocket_parts(P, D, src, side, standin):
            out.append(_item(nm, sh, kind, col))
    out += printed_insides(P, D)
    out += fixings(P, D)
    if not standin:
        out += wiring(P, D, src)
        out += outside(P, D, src)
        out += brackets(P, D)
        out += references(P, D)
    else:                                   # the drawings: the same, the vendor models as blocks (projectEx)
        out += wiring(P, D, {})
        out += outside(P, D, {})
        out += brackets(P, D)
    return out


def strip_frame(P, D, side):
    """The strip's place: a function from its KiCad STEP's coordinates (x along its 12, y across its 7 - negative -,
    z up through its 1.0) to the unit's, with the socket's mouth on the pocket's axis and the strip tipped
    POCKET_TILT (D-738)."""
    c = D.ctrl["USB-C %s" % side]
    t = math.radians(P["POCKET_TILT"])
    ct, st = math.cos(t), math.sin(t)
    L, Wd = P["POCKET_STRIP_L"], P["POCKET_STRIP_W"]

    def to_unit(xs, ys, zs):
        xl, yl, zl = ys + Wd / 2.0, 6.5 + P["POCKET_T"] - zs, xs - L / 2.0      # local: across, depth, along
        return V(c.X + xl, D.pocket_y + yl * ct - zl * st, c.Z + yl * st + zl * ct)
    return to_unit


def pocket_parts(P, D, src, side, standin=False):
    """One pocket: the strip from its own STEP (or a slab), the USB4120 drawn from GCT's figures (SP-8274: 8.94 x 3.16
    mouth, 6.5 tall, a tongue), the six wires from the strip's back pads to the face board's J3 / J4 (D-738)."""
    to = strip_frame(P, D, side)
    L, Wd, T = P["POCKET_STRIP_L"], P["POCKET_STRIP_W"], P["POCKET_T"]
    rows = None
    o = to(0, 0, 0)
    ex, ey, ez = to(1, 0, 0).sub(o), to(0, 1, 0).sub(o), to(0, 0, 1).sub(o)
    rows = [[ex.x, ey.x, ez.x, o.x], [ex.y, ey.y, ez.y, o.y], [ex.z, ey.z, ez.z, o.z]]
    slab = box(0, -Wd, 0, L, 0, T)
    step = None if standin else src.get("steps", {}).get("cu-pocket-board")
    strip = placed(step if step is not None else slab, rows)
    out = [("%s pocket strip (cu-pocket-board, D-738)" % side, strip, "board", "board")]
    # the socket, in the strip's STEP frame: its long side along x, its 3.16 across y, standing 6.5 off the front
    xs0, ys0 = L / 2.0, -Wd / 2.0
    sock = box(xs0 - 4.47, ys0 - 1.58, T, xs0 + 4.47, ys0 + 1.58, T + 6.5).cut(
        box(xs0 - 4.17, ys0 - 1.28, T + 2.5, xs0 + 4.17, ys0 + 1.28, T + 6.6))
    sock = sock.fuse(box(xs0 - 3.3, ys0 - 0.35, T + 2.0, xs0 + 3.3, ys0 + 0.35, T + 6.1))      # the tongue
    for sx in (-3.75, 3.75):                                                                    # the shell's tabs
        for sy in (-2.75, 2.75):
            sock = sock.fuse(box(xs0 + sx - 0.5, ys0 + sy - 0.3, -0.8, xs0 + sx + 0.5, ys0 + sy + 0.3, T))
    out.append(("%s pocket socket (GCT USB4120, SP-8274)" % side, placed(sock, rows), "part", "usb"))
    # its six wires: strip pad (the back, its footprint mirrored) to the face board's pad of the same number
    pcb = parts.board_file("cu-face-board", "kicad_pcb")
    at = fp_at(pcb, "J3" if side == "driver" else "J4")
    pads = [(-5.1, -1.6), (-5.1, 0.0), (-5.1, 1.6), (5.1, -1.6), (5.1, 0.0), (5.1, 1.6)]
    wires = []
    for i, (px, py) in enumerate(pads):
        kx, ky = L / 2.0 - px, Wd / 2.0 + py                 # on the back: KiCad mirrors the footprint's x
        a = to(kx, -ky, -0.05)
        if at:
            bx, by = at[0], at[1] - 3.175 + 1.27 * i
            b = V(D.fb_x0 + bx, D.fb_y0 - 0.1, D.fb_z1 - by)
        else:
            b = V(a.x, D.fb_y0 - 0.1, a.z)
        mid = V((a.x + b.x) / 2.0, max(a.y, b.y - 1.0), (a.z + b.z) / 2.0)
        wires.append(tube([a, V(a.x, a.y + 0.6, a.z), mid, b], 0.32))
    out.append(("%s pocket's six wires to the face board (28 AWG, D-738)" % side, Part.makeCompound(wires), "cable", "wire"))
    return out


def plug_places(P, D):
    """The pigtail's mated plugs behind the carrier: {key: (x centre, width)} from the headers' pin 1 and span."""
    out = {}
    for key, xk, span, w in (("A", 67.0, 33.0, 41.2), ("B", 112.0, 33.0, 41.2), ("F", 141.0, 4.2, 9.6)):
        out[key] = (D.c_x0 + P["CARRIER_W"] - (xk - span / 2.0), w)
    return out


def wiring(P, D, src):
    """Every lead inside the case (Y103, D-737, D-740): the pigtail's three bundles from their plugs to the boot, the
    face ribbon, the charger's feed and its lead to the passenger's pocket end, the driver's cable from its pocket end
    to the boot - the two leads under the carrier, in the 3.5 between it and the floor."""
    out = []
    xb, zb = D.boot_x, D.boot_z
    band = D.c_y1 + 12.0
    for key, (xc, _w) in plug_places(P, D).items():
        r = P["BUNDLE_D"][key] / 2.0
        dx = {"A": 2.5, "B": -2.5, "F": 0.0}[key]
        pts = [V(xc, D.c_y1 + 9.0, D.c_zt + 4.5), V(xc, band, zb), V(xb + dx, band, zb), V(xb + dx, D.y_rear_in - 0.5, zb)]
        out.append(_item("pigtail bundle %s inside the case" % {"A": "A", "B": "B", "F": "of the feeds"}[key], tube(pts, r),
                         "cable", "cable"))
    # the Teensy's shielded USB lead from its micro-B at the Teensy's back end, over the carrier's right, behind the
    # plugs and into the boot (D-711)
    tx = D.c_x0 + P["CARRIER_W"] - 18.9
    ru_t = P["USB_LEAD_D"] / 2.0
    pts = [V(tx, D.c_y0 + 79.5, D.c_zt + 9.8), V(tx, D.c_y1 + 2.0, D.lid_z0 - ru_t - 0.4),
           V(tx, band + 1.5, D.lid_z0 - ru_t - 0.4), V(xb + 4.0, band + 1.5, D.lid_z0 - ru_t - 0.4),
           V(xb + 3.0, D.y_rear_in - 0.5, zb + 2.5)]
    out.append(_item("the Teensy's USB lead inside the case (D-711)", tube(pts, ru_t), "cable", "cable"))
    # the face ribbon: the face board's J1 (on its back) to the carrier's J4 at its front edge (D-737)
    fj = fp_at(parts.board_file("cu-face-board", "kicad_pcb"), "J1")
    cj = fp_at(parts.board_file("cu-carrier", "kicad_pcb"), "J4")
    if fj and cj:
        xf, zf = D.fb_x0 + fj[0], D.fb_z1 - fj[1]
        xcj, ycj = D.c_x0 + P["CARRIER_W"] - cj[0], D.c_y0 + cj[1]
        # from the mouth of the face board's FH12 (its 2.0 body on the back) to the mouth of the carrier's, at the
        # front of its 4.3 body
        pts = [(xf, D.fb_y1 + 2.3, zf), (xf, D.fb_y1 + 4.0, zf), ((xf + xcj) / 2.0, D.c_y0 - 2.0, D.c_zt + 2.6),
               (xcj, ycj - 5.2, D.c_zt + 1.0)]
        out.append(_item("face ribbon, 26-way 0.5 mm FFC (D-737)", ribbon(pts, P["FFC_W"]), "cable", "ffc"))
    # the PD charger standing against the rear wall at the left (P268, D-740)
    cw, cd, ch = P["CHARGER"]
    x0c, y1c, z0c = D.x1 - P["WALL"] - 7.6 - cw, D.y_rear_in - 0.3, D.z0 + P["FLOOR"]   # inboard of the right corner column
    y0c = y1c - cd
    pcb_ = box(x0c, y1c - 1.6, z0c, x0c + cw, y1c, z0c + ch)
    comps = box(x0c + 2, y0c + 1.0, z0c + 2, x0c + cw - 10, y1c - 1.6, z0c + ch - 2)
    usb = box(x0c + cw - 9.0, y0c, z0c + ch / 2 - 1.6, x0c + cw, y1c - 1.6, z0c + ch / 2 + 1.6)
    out.append(_item("PD charger module (P268, SW3518 class), standing", fuse([pcb_, comps, usb]), "part", "charger"))
    # its feed from the carrier's J5 (the charger's 2-pin lead)
    j5 = fp_at(parts.board_file("cu-carrier", "kicad_pcb"), "J5")
    if j5:
        x5, y5 = D.c_x0 + P["CARRIER_W"] - j5[0], D.c_y0 + j5[1]
        for k, dzw in enumerate((-0.8, 0.8)):
            yw = D.c_y1 + 14.5 + k * 1.6
            out.append(_item("charger feed wire", tube([V(x5 + dzw, y5 + 3.6, D.c_zt + 3.0), V(x5 + dzw, D.c_y1 + 4.0, D.c_zt + 3.0),
                                                       V(x5 + dzw, yw, 17.0 + dzw), V(x0c + 4.0, yw, 17.0 + dzw),
                                                       V(x0c + 4.0, y0c - 1.0, z0c + 12.0 + dzw), V(x0c + 4.0, y0c, z0c + 12.0 + dzw)], 0.7),
                             "cable", "wire"))
    ru = P["UNDER_CABLE_D"] / 2.0
    zu = D.z0 + P["FLOOR"] + ru + 0.1
    gap_y = (D.fb_y1 + D.c_y0) / 2.0
    # the passenger's lead: the charger's output end, down behind the carrier, under it, along the front gap to J6
    j6 = fp_at(parts.board_file("cu-face-board", "kicad_pcb"), "J6")
    x6 = D.fb_x0 + (j6[0] if j6 else P["PANEL_W"] - 3.2)
    xr = D.c_x0 + P["CARRIER_W"] - 13.0                     # inboard of the carrier's right bosses
    pts = [V(x0c + cw - 2.0, y0c - 0.2, z0c + ch / 2), V(x0c + cw - 2.0, y0c - 3.0, zu), V(xr, D.c_y1 - 2.0, zu),
           V(xr, D.c_y0 + 6.0, zu), V(x6, gap_y, zu), V(x6, gap_y, D.fb_z1 - 9.7), V(x6, D.fb_y1 + 0.2, D.fb_z1 - 9.7)]
    out.append(_item("passenger pocket lead, soldered: the charger to the face board's J6 (D-740)", tube(pts, ru), "cable", "cable"))
    # the driver's cable: J5 on the face board's back, down, under the carrier to the boot, out with the trunk
    j5f = fp_at(parts.board_file("cu-face-board", "kicad_pcb"), "J5")
    x5f = D.fb_x0 + (j5f[0] if j5f else 3.2)
    # it leaves from under the carrier between J1's and J2's tails (each header's 2 x 12 run 33 back from its pin 1,
    # turned 180), which stand 1.4 below the board and leave no room for it under them (Y181)
    cp = parts.board_file("cu-carrier", "kicad_pcb")
    j1, j2 = fp_at(cp, "J1"), fp_at(cp, "J2")
    xg = D.c_x0 + P["CARRIER_W"] - (j1[0] + j2[0] - 33.0) / 2.0 if j1 and j2 else xb - 12.0
    pts = [V(x5f, D.fb_y1 + 0.2, D.fb_z1 - 9.7), V(x5f, gap_y, D.fb_z1 - 9.7), V(x5f + 2.0, gap_y, zu),
           V(xg, D.c_y1 - 8.0, zu), V(xg, D.c_y1 + 11.5, zu), V(xb - 4.0, band + 3.5, zb - 2.5),
           V(xb - 3.0, D.y_rear_in - 0.5, zb - 2.5)]
    out.append(_item("driver pocket cable to the stereo (P267), soldered at the face board's J5 (D-740)", tube(pts, ru), "cable", "cable"))
    return out


def references(P, D):
    """Not the CU: the stereo above it, as a ghost, so the stack reads (D-705, D-712)."""
    if not P.get("HEAD_UNIT_SHOW"):
        return []
    h = P["HEAD_UNIT_CHASSIS_H"]
    chassis = box(D.x0, 0.0, D.z1, D.x1, P["HEAD_UNIT_CHASSIS_D"], D.z1 + h)
    nose = box((P["FACE_W"] - P["HEAD_UNIT_NOSE_W"]) / 2.0, -P["HEAD_UNIT_NOSE_D"], D.z1 + 1.5,
               (P["FACE_W"] + P["HEAD_UNIT_NOSE_W"]) / 2.0, 0.0, D.z1 + 1.5 + P["HEAD_UNIT_NOSE_H"])
    return [_item("the stereo above (reference: Pioneer's published 178 x 100 x 87 chassis, not part of the CU)",
                  chassis.fuse(nose), "reference", "ghost")]


def brackets(P, D):
    """The shared side brackets (D-712): bent aluminium along each side wall, the CU's two M5 inserts below and the
    stereo's side screws above (its pattern not published: drawn at the head unit's frame, confirm), a front tab bent
    outward to the dash frame."""
    out = []
    T, tab = P["BRACKET_T"], P["BRACKET_TAB"]
    top = D.z1 + P["HEAD_UNIT_CHASSIS_H"] - 10.0
    y0, y1 = D.FT + 4.0, 112.0
    for side in (-1, 1):
        xw = D.x0 - 0.2 if side < 0 else D.x1 + 0.2
        xa, xb_ = (xw - T, xw) if side < 0 else (xw, xw + T)
        plate = box(xa, y0, D.z0 + 2.0, xb_, y1, top)
        plate = plate.cut(box(xa - 1, y0 + 30.0, D.z1 + 18.0, xb_ + 1, y1 - 12.0, top - 18.0))       # lightened
        for (y, z) in P["SIDE_INSERTS"]:
            plate = plate.cut(cyl_x(y, D.z0 + z, 2.75, xa - 1, xb_ + 1))
        for y in (P["SIDE_INSERTS"][0][0], P["SIDE_INSERTS"][1][0]):        # the stereo's, on the same pitch - confirm
            for z in (D.z1 + 12.0, D.z1 + P["HEAD_UNIT_CHASSIS_H"] - 22.0):
                plate = plate.cut(cyl_x(y, z, 2.75, xa - 1, xb_ + 1))
        ta, tb = (xa - tab, xa) if side < 0 else (xb_, xb_ + tab)
        tabp = box(ta, y0, D.z0 + 2.0, tb, y0 + T, top)
        for z in (D.z0 + 12.0, top - 12.0):
            tabp = tabp.cut(Part.makeCylinder(2.75, T + 2, V((ta + tb) / 2.0 + side * 3.0, y0 - 1, z), V(0, 1, 0)))
        out.append(_item("side bracket %s (D-712, bent aluminium)" % ("left" if side < 0 else "right"),
                         plate.fuse(tabp), "part", "bracket"))
        for (y, z) in P["SIDE_INSERTS"]:
            xs0 = xa - 3.2 if side < 0 else xb_
            outer = xw + side * T                                    # the bracket's outer face
            shank = Part.makeCylinder(2.5, 8.0 + T, V(outer, y, D.z0 + z), V(-side, 0, 0))
            head = Part.makeCylinder(4.2, 3.2, V(outer + side * 3.2, y, D.z0 + z), V(-side, 0, 0))
            out.append(_item("side screw M5 x 8 (D-712)", fuse([shank, head]), "part", "metal"))
    return out


def printed_insides(P, D):
    """The printed parts (D-707, D-713, D-714): knobs, key caps and bezel, rockers, trim rings, light ring and pipes."""
    out = []
    FT = D.FT
    # knobs: 14 across, KNOB_PROUD in front of the face, a D bore for the 6 mm flatted shaft, 24 grip flutes, the
    # symbol and a ring left clear (D-713) - drawn as their grooves
    for name, mark in (("seat knob left", "seat"), ("centre knob", "index"), ("seat knob right", "seat")):
        c = D.ctrl[name]
        r = P["KNOB_D"] / 2.0
        k = cyl_y(c.X, c.Z, r, -P["KNOB_PROUD"], -0.4)
        for i in range(24):
            a = 2 * math.pi * i / 24
            g = cyl_y(c.X + r * math.cos(a), c.Z + r * math.sin(a), 0.35, -P["KNOB_PROUD"] + 1.0, -0.4)
            k = k.cut(g)
        br = D.enc[name][2] + 0.2
        k = k.cut(cyl_y(c.X, c.Z, br, c.bush_front - 0.3, -0.3))                 # over the bushing
        k = k.cut(cyl_y(c.X, c.Z, 3.05, c.tip - 0.2, -0.3).cut(box(c.X - 3.2, c.tip - 0.3, c.Z + 1.6, c.X + 3.2, 0, c.Z + 3.2)))
        ring = cyl_y(c.X, c.Z, r - 1.6, -P["KNOB_PROUD"] - 0.1, -P["KNOB_PROUD"] + 0.4).cut(
            cyl_y(c.X, c.Z, r - 2.2, -P["KNOB_PROUD"] - 0.2, -P["KNOB_PROUD"] + 0.5))
        k = k.cut(ring)
        if mark == "index":
            k = k.cut(box(c.X - 0.4, -P["KNOB_PROUD"] - 0.1, c.Z + 2.0, c.X + 0.4, -P["KNOB_PROUD"] + 0.5, c.Z + r - 2.4))
        else:                                                     # a seat's outline: back and cushion
            k = k.cut(box(c.X - 2.0, -P["KNOB_PROUD"] - 0.1, c.Z - 2.2, c.X + 1.8, -P["KNOB_PROUD"] + 0.5, c.Z - 1.6))
            k = k.cut(box(c.X - 2.0, -P["KNOB_PROUD"] - 0.1, c.Z - 2.2, c.X - 1.4, -P["KNOB_PROUD"] + 0.5, c.Z + 2.6))
        out.append(_item("%s knob (printed, D-713)" % name, k, "printed", "knob"))
    # the key grid: the bezel in the one opening, four caps on stems to the TLL62s' stems (Y 7.0 in front of the board)
    keys = D.ctrl["key grid"]
    w, h = keys.size["w"], keys.size["h"]
    bz = box(keys.X - w / 2, 0.0, keys.Z - h / 2, keys.X + w / 2, FT, keys.Z + h / 2)
    caps = []
    for i, (dx, dz) in enumerate(((-4.2, 4.7), (4.2, 4.7), (-4.2, -4.7), (4.2, -4.7))):
        x, z = keys.X + dx, keys.Z + dz
        cw, ch = 8.0 - 2 * P["KEY_CLEAR"], 9.0 - 2 * P["KEY_CLEAR"]
        bz = bz.cut(box(x - 4.0, -0.1, z - 4.5, x + 4.0, FT + 0.1, z + 4.5))
        cap = box(x - cw / 2, -P["KEY_PROUD"], z - ch / 2, x + cw / 2, FT, z + ch / 2)
        cap = cap.fuse(box(x - cw / 2 - 0.4, FT, z - ch / 2 - 0.4, x + cw / 2 + 0.4, FT + 0.8, z + ch / 2 + 0.4))   # the lip
        cap = cap.fuse(cyl_y(x, z, 1.5, FT + 0.8, D.fb_y0 - 7.0))                                                 # the stem
        cap = cap.cut(box(x - 2.0, -P["KEY_PROUD"] - 0.1, z - 0.3, x + 2.0, -P["KEY_PROUD"] + 0.4, z + 0.3))    # its symbol
        caps.append(_item("key cap %d (printed clear, painted, its symbol lit by the stem's LED)" % (i + 1), cap, "printed", "cap"))
    bz = bz.cut(box(keys.X - w / 2 + P["KEY_BEZEL_W"], -0.1, keys.Z - h / 2 + P["KEY_BEZEL_W"],
                    keys.X + w / 2 - P["KEY_BEZEL_W"], 0.5, keys.Z + h / 2 - P["KEY_BEZEL_W"]))    # recessed: the caps stand clear
    out.append(_item("key bezel (printed, D-707)", bz, "printed", "bezel"))
    out += caps
    # the rockers: a 5.6-wide paddle in the 7 x 18.8 slot on a pivot pin behind the face, its foot over the four switches
    for side in ("window switch left", "window switch right"):
        c = D.ctrl[side]
        off = -0.2 if side.endswith("left") else 0.2
        pad = box(c.X - 2.8, -P["PADDLE_PROUD"], c.Z - 8.5, c.X + 2.8, FT + 1.0, c.Z + 8.5)
        pad = pad.cut(cyl_x(-P["PADDLE_PROUD"] - 6.0, c.Z, 6.6, c.X - 3, c.X + 3))      # its face dished for a finger
        pivot = cyl_x(FT + 2.5, c.Z, 1.0, c.X - 5.0, c.X + 5.0)
        foot = box(c.X + off - 6.6, FT + 1.0, c.Z - 8.0, c.X + off + 6.6, FT + 2.0, c.Z + 8.0)
        nubs = [cyl_y(c.X + off + dx, c.Z + dz, 1.0, FT + 2.0, D.fb_y0 - 7.0) for dx in (-3.55, 3.55) for dz in (4.7, -4.7)]
        out.append(_item("%s rocker (printed, its symbol lit, D-718)" % side, fuse([pad, foot] + nubs), "printed", "rocker"))
        out.append(_item("%s rocker's pivot pin" % side, pivot, "part", "metal"))
        # its trim ring over the wrap's cut edge
        sw, sh = c.size["w"], c.size["h"]
        tr = box(c.X - sw / 2 - P["TRIM_W"], -0.4, c.Z - sh / 2 - P["TRIM_W"], c.X + sw / 2 + P["TRIM_W"], 0.6,
                 c.Z + sh / 2 + P["TRIM_W"]).cut(box(c.X - sw / 2, -0.5, c.Z - sh / 2, c.X + sw / 2, 0.7, c.Z + sh / 2))
        out.append(_item("%s trim ring (printed)" % side, tr, "printed", "trim"))
    for name in ("USB-C driver", "USB-C passenger"):
        c = D.ctrl[name]
        pw, ph = c.size["w"], c.size["h"]
        tr = box(c.X - pw / 2 - P["TRIM_W"], -0.4, c.Z - ph / 2 - P["TRIM_W"], c.X + pw / 2 + P["TRIM_W"], 0.6,
                 c.Z + ph / 2 + P["TRIM_W"]).cut(box(c.X - pw / 2, -0.5, c.Z - ph / 2, c.X + pw / 2, 0.7, c.Z + ph / 2))
        out.append(_item("%s pocket trim ring (printed)" % name, tr, "printed", "trim"))
    # the centre knob's light ring (D-714 tag 6) and its four legs down to the LEDs on the diagonals (9.5 out)
    ck = D.ctrl["centre knob"]
    ring = cyl_y(ck.X, ck.Z, P["RING_R1"], 0.0, 5.0).cut(cyl_y(ck.X, ck.Z, P["RING_R0"], -0.1, 5.1))
    legs = [cyl_y(ck.X + 9.6 * math.cos(math.radians(a)), ck.Z + 9.6 * math.sin(math.radians(a)), 0.5, 3.0, D.fb_y0 - 0.9)
            for a in (45, 135, 225, 315)]
    out.append(_item("centre knob light ring (printed clear)", fuse([ring] + legs), "printed", "light"))
    # the seat level dots' light pipes: 1.4 clear rods, face to LED (38 / 55 / 75 degrees, cu_face_board_pcb.py)
    for name in ("seat knob left", "seat knob right"):
        c = D.ctrl[name]
        for a in (-75, -55, -38, 38, 55, 75):
            r = 8.8 if abs(a) == 75 else P["DOT_R"]
            x, z = c.X + r * math.sin(math.radians(a)), c.Z + r * math.cos(math.radians(a))
            pipe = cyl_y(x, z, P["DOT_D"] / 2.0, 0.0, D.fb_y0 - 0.9)
            pipe = pipe.cut(box(c.X - 6.7, c.mount - 0.1, c.Z - 6.3, c.X + 6.7, D.fb_y0, c.Z + 6.3))   # its flat on the encoder
            mark = {-75: "cool 3", -55: "cool 2", -38: "cool 1", 38: "heat 1", 55: "heat 2", 75: "heat 3"}[a]
            out.append(_item("%s level dot pipe, %s" % (name, mark), pipe, "printed", "light"))
    return out


def fixings(P, D):
    """The inserts and screws: the carrier's four M3 into its bosses, the lid's four, the side M5 inserts (D-712)."""
    out = []
    for (xk, yk) in ((4.0, 4.0), (166.0, 4.0), (4.0, 76.0), (166.0, 76.0)):
        x, y = D.c_x0 + P["CARRIER_W"] - xk, D.c_y0 + yk
        out.append(_item("carrier screw M3 x 6", fuse([cyl_z(x, y, 1.5, D.c_zb - 4.0, D.c_zt), cyl_z(x, y, 2.75, D.c_zt, D.c_zt + 2.0)]),
                         "part", "metal"))
        out.append(_item("carrier insert M3", cyl_z(x, y, P["INSERT_D"] / 2.0, D.c_zb - P["INSERT_L"], D.c_zb).cut(
            cyl_z(x, y, 1.5, D.c_zb - P["INSERT_L"] - 0.1, D.c_zb + 0.1)), "part", "brass"))
    for (x, y) in D.lid_pts:
        out.append(_item("lid screw M3 x 6", fuse([cyl_z(x, y, 1.5, D.lid_z0 - 4.0, D.z1), cyl_z(x, y, 2.75, D.z1, D.z1 + 1.8)]),
                         "part", "metal"))
        out.append(_item("lid insert M3", cyl_z(x, y, P["INSERT_D"] / 2.0, D.lid_z0 - P["INSERT_L"], D.lid_z0).cut(
            cyl_z(x, y, 1.5, D.lid_z0 - P["INSERT_L"] - 0.1, D.lid_z0 + 0.1)), "part", "brass"))
    for side in (-1, 1):
        xw = D.x0 if side < 0 else D.x1
        for (y, z) in P["SIDE_INSERTS"]:
            x0 = xw if side < 0 else xw - P["SIDE_INSERT_L"]
            out.append(_item("side insert M5 (D-712)", Part.makeCylinder(P["SIDE_INSERT_D"] / 2.0, P["SIDE_INSERT_L"],
                             V(x0, y, z), V(1, 0, 0)).cut(Part.makeCylinder(2.5, P["SIDE_INSERT_L"] + 0.2, V(x0 - 0.1, y, z),
                                                                            V(1, 0, 0))), "part", "brass"))
    return out


def outside(P, D, src):
    """The boot, the pigtail's trunk and legs, TE's receptacles at their ends, the Teensy's USB lead."""
    out = []
    xb, zb = D.boot_x, D.boot_z                   # the boot behind the plugs, between plug A's and plug B's
    y0 = D.y_back
    hole_r = P["BOOT_HOLE_D"] / 2.0
    boot = fuse([cyl_y(xb, zb, hole_r + 1.0, D.y_rear_in - 1.5, D.y_rear_in),            # its lip inside the wall
                 cyl_y(xb, zb, hole_r - 0.1, D.y_rear_in, y0),                              # through the wall
                 Part.makeCone(hole_r + 1.5, P["TRUNK_D"] / 2.0 + 1.2, P["BOOT_L"], V(xb, y0, zb), V(0, 1, 0))])
    boot = boot.cut(cyl_y(xb, zb, P["TRUNK_D"] / 2.0, D.y_rear_in - 1.6, y0 + P["BOOT_L"] + 0.1))
    out.append(_item("pigtail boot (printed, D-719)", boot, "printed", "boot"))
    yt = y0 + P["TRUNK_L"]
    out.append(_item("pigtail trunk (sleeved, about 45 conductors)", cyl_y(xb, zb, P["TRUNK_D"] / 2.0, y0 - P["WALL"], yt), "cable", "cable"))
    for leg, g in D.legs.items():
        b, d = g["end"], g["d"]
        out.append(_item("pigtail leg %s" % leg, tube(g["path"], P["LEG_D"] / 2.0), "cable", "cable"))
        # the receptacle along its leg's axis, its cable end at the leg's end, its mating face toward the harness
        rec = src.get("drc", {}).get(leg)
        if rec is not None:
            r = rec.copy()
            r.rotate(V(0, 0, 0), V(1, 0, 0), -90)        # TE's model lies along its Z, its mating face at Z = 0
            bb = r.BoundBox
            r.translate(V(-bb.Center.x, -bb.YMin, -bb.Center.z))
            name = "DRC14-24P%s receptacle (TE's model), DP-DCU-%s" % (leg, leg)
        else:
            r = box(-28.6, 0, -16.5, 28.6, 44.3, 16.5)
            name = "DRC14-24P%s receptacle (a block: TE's model not here)" % leg
        r = r.copy()
        r.transformShape(FreeCAD.Placement(b, FreeCAD.Rotation(V(0, 1, 0), d)).toMatrix(), True)
        out.append(_item(name, r, "part", "drc", scene=rec is not None))
    # the two leads that ride in the trunk's sleeve break out just past the boot (D-711, D-740): the stereo's USB-C
    # cable up to the stereo's rear port, its plug pointing forward into it; the Teensy's USB lead toward the glovebox
    # on the passenger's side (the hub, D-725), a USB-A plug at its end - both clear of the legs and the receptacles
    ye = y0 + P["BOOT_L"] + 6.0                                  # just past the boot's end
    hu_back = P["HEAD_UNIT_CHASSIS_D"]
    rs = P["UNDER_CABLE_D"] / 2.0
    zs = D.z1 + 35.0                                             # the stereo's rear port's height - confirm (LP55)
    pts = [V(xb - 3.0, ye - 8.0, zb - 2.5), V(xb - 3.0, ye + 6.0, zb), V(xb - 10.0, ye + 10.0, D.z1 + 8.0),
           V(xb - 10.0, hu_back + 40.0, zs), V(xb - 10.0, hu_back + 22.0, zs)]
    out.append(_item("stereo's USB-C cable (P267) up to its rear port", tube(pts, rs), "cable", "cable"))
    out.append(_item("stereo's USB-C cable's plug (in the stereo's rear port)",
                     fuse([box(xb - 16.0, hu_back + 6.0, zs - 3.4, xb - 4.0, hu_back + 22.0, zs + 3.4),
                           box(xb - 14.2, hu_back, zs - 1.3, xb - 5.8, hu_back + 6.0, zs + 1.3)]), "part", "usb"))
    rt = P["USB_LEAD_D"] / 2.0
    xg = P["FACE_W"] + 70.0                                      # toward the glovebox - the lead runs on along L3
    pts = [V(xb + 3.0, ye - 8.0, zb + 2.5), V(xb + 3.0, ye + 6.0, zb), V(xb + 30.0, ye + 14.0, zb), V(xg, ye + 24.0, zb)]
    out.append(_item("Teensy USB lead (shielded, D-711) on toward the glovebox hub", tube(pts, rt), "cable", "cable"))
    out.append(_item("Teensy USB lead's plug, USB-C at the hub (D-742)",
                     fuse([box(xg, ye + 24.0 - 6.0, zb - 3.4, xg + 16.0, ye + 24.0 + 6.0, zb + 3.4),
                           box(xg + 16.0, ye + 24.0 - 4.2, zb - 1.3, xg + 22.6, ye + 24.0 + 4.2, zb + 1.3)]), "part", "usb"))
    return out


def export_boards(D):
    """Where the app's model (export_glb.py) puts the two boards' own glbs: the carrier a half turn about Z and moved
    as build_insides moves its STEP; the face board in its box behind the face (child_place)."""
    return {"carrier": {"move": [D.c_x0 + D.CW, D.c_y0, D.c_zb], "turn": 180},
            "panel": [D.fb_x0, D.fb_x0 + D.PW, D.fb_y0, D.fb_y1, D.fb_z0, D.fb_z1]}


# ------------------------------------------------------------------------------------------- the case --
def build_case(P, D):
    W, H, FT = P["FACE_W"], P["FACE_H"], D.FT
    feats = {}
    # the body: a tub open at the front and the top, its rear wall with the boot's hole and the USB lead's
    outer = box(D.x0, FT, D.z0, D.x1, D.y_back, D.lid_z0)
    inner = box(D.x0 + P["WALL"], FT - 0.1, D.z0 + P["FLOOR"], D.x1 - P["WALL"], D.y_rear_in, D.lid_z0 + 0.1)
    body = outer.cut(inner)
    xb, zb = D.boot_x, D.boot_z                         # the one hole: the pigtail's boot (D-711: the USB lead in it)
    body = body.cut(cyl_y(xb, zb, P["BOOT_HOLE_D"] / 2.0, D.y_rear_in - 0.1, D.y_back + 0.1))
    bosses = []
    for (xk, yk) in ((4.0, 4.0), (166.0, 4.0), (4.0, 76.0), (166.0, 76.0)):
        x, y = D.c_x0 + P["CARRIER_W"] - xk, D.c_y0 + yk
        b = cyl_z(x, y, P["BOSS_D"] / 2.0, D.z0 + P["FLOOR"] - 0.1, D.c_zb).cut(cyl_z(x, y, P["INSERT_D"] / 2.0, D.c_zb - P["INSERT_L"], D.c_zb + 0.1))
        bosses.append(b)
    for (x, y) in D.lid_pts:                              # a column from the floor, the insert at its top
        bosses.append(cyl_z(x, y, 3.5, D.z0 + P["FLOOR"] - 0.1, D.lid_z0).cut(
            cyl_z(x, y, P["INSERT_D"] / 2.0, D.lid_z0 - P["INSERT_L"], D.lid_z0 + 0.1)))
    for side in (-1, 1):                                   # the side M5 inserts' bosses (D-712)
        for (y, z) in P["SIDE_INSERTS"]:
            xin = D.x0 + P["WALL"] if side < 0 else D.x1 - P["WALL"]
            x0 = xin if side < 0 else xin - 2.5
            boss = Part.makeCylinder(P["SIDE_BOSS_D"] / 2.0, 2.5, V(x0, y, z), V(1, 0, 0))
            bosses.append(boss)
    body = fuse([body] + bosses)
    for side in (-1, 1):
        for (y, z) in P["SIDE_INSERTS"]:
            x0 = D.x0 - 0.1 if side < 0 else D.x1 - P["SIDE_INSERT_L"]
            body = body.cut(Part.makeCylinder(P["SIDE_INSERT_D"] / 2.0, P["SIDE_INSERT_L"] + 0.1, V(x0, y, z), V(1, 0, 0)))
    # the face's two lugs under its bottom edge, screwed from below through the floor (D-721: nothing visible)
    for x in (40.0, W - 40.0):                                 # the face's two screws up through the floor (D-721)
        body = body.cut(cyl_z(x, FT + 3.0, 1.6, D.z0 - 0.1, D.z0 + P["FLOOR"] + 0.1))
    lid = box(D.x0, FT, D.lid_z0, D.x1, D.y_back, D.z1)
    for (x, y) in D.lid_pts:
        if True:
            lid = lid.cut(cyl_z(x, y, 1.7, D.lid_z0 - 0.1, D.z1 + 0.1)).cut(cyl_z(x, y, 3.0, D.z1 - 1.8, D.z1 + 0.1))
    # the printed face: the finished face less the wrap, its holes, the centre knob's counterbore, its lugs
    pf = box(P["WRAP_T"], P["WRAP_T"], P["WRAP_T"], W - P["WRAP_T"], FT, H - P["WRAP_T"])
    wrap_outer = box(0, 0, 0, W, FT, H)
    holes = []
    for name, c in D.ctrl.items():
        if c.kind == "knob":
            d = P["CENTRE_HOLE_D"] if name == "centre knob" else P["SEAT_HOLE_D"]
            holes.append(cyl_y(c.X, c.Z, d / 2.0, -0.1, FT + 0.1))
        elif c.kind == "key":
            holes.append(box(c.X - c.size["w"] / 2, -0.1, c.Z - c.size["h"] / 2, c.X + c.size["w"] / 2, FT + 0.1, c.Z + c.size["h"] / 2))
        elif c.kind in ("slot", "window"):
            holes.append(box(c.X - c.size["w"] / 2, -0.1, c.Z - c.size["h"] / 2, c.X + c.size["w"] / 2, FT + 0.1, c.Z + c.size["h"] / 2))
        elif c.kind == "usb":
            p = box(c.X - c.size["w"] / 2, -0.1, c.Z - c.size["h"] / 2, c.X + c.size["w"] / 2, FT + 0.1, c.Z + c.size["h"] / 2)
            holes.append(p)
    ck = D.ctrl["centre knob"]
    counter = [cyl_y(D.ctrl[k].X, D.ctrl[k].Z, (P["NUT_CB_D_CENTRE"] if k == "centre knob" else P["NUT_CB_D_SEAT"]) / 2.0,
                     -0.1, P["NUT_CB_DEPTH"]) for k in D.enc]    # the nuts and washers under the knobs (SP-8271, SP-8272)
    ringcut = cyl_y(ck.X, ck.Z, P["RING_R1"], -0.1, FT + 0.1).cut(cyl_y(ck.X, ck.Z, P["RING_R0"], -0.2, FT + 0.2))
    dots = []
    for name in ("seat knob left", "seat knob right"):
        c = D.ctrl[name]
        for a in (-75, -55, -38, 38, 55, 75):
            r = 8.8 if abs(a) == 75 else P["DOT_R"]
            dots.append(cyl_y(c.X + r * math.sin(math.radians(a)), c.Z + r * math.cos(math.radians(a)), P["DOT_D"] / 2.0, -0.1, FT + 0.1))
    cutters = holes + counter + [ringcut] + dots
    face = pf
    wrap = wrap_outer.cut(box(P["WRAP_T"], P["WRAP_T"], P["WRAP_T"], W - P["WRAP_T"], FT + 0.1, H - P["WRAP_T"]))
    for c in cutters:
        face = face.cut(c)
        wrap = wrap.cut(c)
    zf = D.z0 + P["FLOOR"]
    # the lid's ledge behind the face's top (Y143): the lid's front edge rests on it, clear of the screen's glass
    face = face.fuse(box(12.0, FT - 0.1, D.lid_z0 - 0.9, W - 12.0, FT + 4.0, D.lid_z0))
    for x in (40.0, W - 40.0):                                 # the lugs on the floor, their inserts upright
        lug = box(x - 4.0, FT, zf, x + 4.0, FT + 6.0, zf + 4.0).cut(cyl_z(x, FT + 3.0, P["INSERT_D"] / 2.0, zf - 0.1, zf + 4.1))
        face = face.fuse(lug)
    for k in D.enc:                                            # the encoders' spacers, face to mounting surface
        c = D.ctrl[k]
        hr = (P["CENTRE_HOLE_D"] if k == "centre knob" else P["SEAT_HOLE_D"]) / 2.0
        face = face.fuse(cyl_y(c.X, c.Z, P["ENC_BOSS_D"] / 2.0, FT - 0.1, c.mount).cut(cyl_y(c.X, c.Z, hr, FT - 0.2, c.mount + 0.1)))
    # the stitching (D-727): green stitches along both long edges, STITCH_IN in, raised 0.2 on the wrap
    stitches = []
    if P.get("STITCH", True):                                 # none on the CU's face (D-741)
        nst = int((W - 2 * P["STITCH_IN"]) / P["STITCH_PITCH"])
        for zline in (P["STITCH_IN"], H - P["STITCH_IN"]):
            for i in range(nst):
                x = P["STITCH_IN"] + i * P["STITCH_PITCH"] + 0.5
                stitches.append(box(x, -0.15, zline - 0.25, x + P["STITCH_L"], 0.05, zline + 0.25))
    feats["stitches"] = len(stitches)
    case = {"body": body, "lid": lid, "face": face, "wrap": wrap}
    if stitches:
        case["stitching"] = fuse(stitches)
    return case, feats


# ------------------------------------------------------------------------------------------- checks and output --
MOVING = ("knob", "cap", "rocker")


def check(P, D, insides, case):
    """Every inside solid against every case solid, and the boards and printed parts against each other; a common
    volume over TOL is an interference (the fixings and the printed parts that stand in the face's holes are meant to
    touch the face's edges: they are held to the wrap and the body only)."""
    hits = []
    OUTSIDE = ("pigtail trunk", "pigtail leg", "Teensy USB lead", "stereo's USB-C cable")
    for it in insides:
        if it["kind"] == "reference" or (it["kind"] == "cable" and it["name"].startswith(OUTSIDE)):
            continue
        for cname, cs in case.items():
            if cname == "stitching":
                continue
            if it["kind"] == "printed" and cname in ("face", "wrap") and it["colour"] in ("trim", "bezel", "light", "boot", "rocker", "cap"):
                continue
            if it["colour"] in ("metal", "brass"):
                continue
            if it["colour"] == "drc":
                continue
            try:
                v = it["shape"].common(cs).Volume
            except Exception:  # noqa: BLE001
                continue
            if v > TOL:
                hits.append("%s into the %s: %s mm3" % (it["name"], cname, n(v)))
    # the leads inside are held to the boards (the carrier's underside and its pins, the face board) - they are meant
    # to touch their own plugs and pads
    for cab in [it for it in insides if it["kind"] == "cable" and not it["name"].startswith(OUTSIDE)]:
        for b in [it for it in insides if it["kind"] == "board"]:
            if not cab["shape"].BoundBox.intersect(b["shape"].BoundBox):
                continue
            try:
                v = cab["shape"].common(b["shape"]).Volume
            except Exception:  # noqa: BLE001
                continue
            if v > TOL:
                hits.append("%s into %s: %s mm3" % (cab["name"], b["name"], n(v)))
    # outside the case: the USB plugs against the receptacles and every lead and leg (they hang in the same space)
    outs = [it for it in insides if it["colour"] in ("usb", "drc") and it["name"].startswith(("stereo", "Teensy", "DRC14"))]
    for i, a in enumerate(outs):
        for b in outs[i + 1:] + [it for it in insides if it["kind"] == "cable" and it["name"].startswith(("pigtail", "stereo", "Teensy"))]:
            if a is b or not a["shape"].BoundBox.intersect(b["shape"].BoundBox):
                continue
            if b["name"].split(" ")[0] == a["name"].split(" ")[0] and b["kind"] == "cable":
                continue                                    # a plug on its own lead
            try:
                v = a["shape"].common(b["shape"]).Volume
            except Exception:  # noqa: BLE001
                continue
            if v > TOL:
                hits.append("%s into %s: %s mm3" % (a["name"], b["name"], n(v)))
    solids = [it for it in insides if it["kind"] in ("board", "part", "printed") and it["colour"] not in ("metal", "brass")]
    for i, a in enumerate(solids):
        for b in solids[i + 1:]:
            if a["shape"].BoundBox.intersect(b["shape"].BoundBox):
                # the encoders, switches and screen stand ON the face board, the plugs ON the carrier: touches are meant
                if {a["kind"], b["kind"]} == {"board", "part"} or {a["colour"], b["colour"]} & {"boot"}:
                    continue
                try:
                    v = a["shape"].common(b["shape"]).Volume
                except Exception:  # noqa: BLE001
                    continue
                if v > TOL:
                    hits.append("%s into %s: %s mm3" % (a["name"], b["name"], n(v)))
    return hits


def run(P, src, U):
    problems, D, _ = validate(P, src, U)
    res = {"rc": 0, "problems": problems, "D": D, "case": None, "insides": [], "checks": [], "notes": list(src["notes"])}
    if problems:
        res["rc"] = 1
        return res
    insides = build_insides(P, D, src)
    case, feats = build_case(P, D)
    hits = check(P, D, insides, case)
    res.update({"insides": insides, "case": case, "checks": hits, "feats": feats})
    res["notes"] += D.notes
    res["rc"] = 1 if hits else 0
    return res


def slug(name):
    out = "".join(ch if ch.isalnum() else "-" for ch in name.lower())
    while "--" in out:
        out = out.replace("--", "-")
    return out.strip("-")


def clear_outputs(outdir):
    gone = []
    pd = os.path.join(outdir, "parts")
    if os.path.isdir(pd):
        for f in os.listdir(pd):
            if f.endswith(".step"):
                os.remove(os.path.join(pd, f))
                gone.append("parts/" + f)
    for f in OUTPUTS:
        p = os.path.join(outdir, f)
        if os.path.exists(p):
            os.remove(p)
            gone.append(f)
    return gone


def write_model(outdir, insides, case):
    doc = FreeCAD.newDocument("cu_assembly")
    shapes = []
    for name, s in case.items():
        o = doc.addObject("Part::Feature", "case_" + name)
        o.Shape = s
        shapes.append(s)
    for it in insides:
        o = doc.addObject("Part::Feature", "inside")
        o.Label = it["name"]
        o.Shape = it["shape"]
        shapes.append(it["shape"])
    files = []
    p = os.path.join(outdir, "cu-assembly.FCStd")
    doc.saveAs(p)
    files.append(p)
    Part.makeCompound(shapes).exportStep(os.path.join(outdir, "cu-assembly.step"))
    files.append(os.path.join(outdir, "cu-assembly.step"))
    for name in CASE_PARTS:
        q = os.path.join(outdir, "cu-assembly-%s.step" % name)
        case[name].exportStep(q)
        files.append(q)
    # the exploded view: the lid up, the face and what stands in it forward, the boards and their parts apart
    ex = []
    for name, sh in case.items():
        ex.append(sh.translated({"lid": V(0, 0, 40), "face": V(0, -45, 0), "wrap": V(0, -70, 0),
                                 "stitching": V(0, -70, 0)}.get(name, V(0, 0, 0))))
    for it in insides:
        c, nm = it["colour"], it["name"]
        if c in ("knob", "cap", "rocker", "trim", "bezel"):
            d = V(0, -100, 0)
        elif c == "light":
            d = V(0, -25, 0)
        elif nm.startswith(("face board", "screen")) or c in ("encoder", "switch", "usb", "flex"):
            d = V(0, -15, 0)
        elif "nut" in nm:
            d = V(0, -85, 0)
        elif nm.startswith("lid "):
            d = V(0, 0, 55)
        elif nm.startswith(("carrier", "Teensy")) or c == "plug":
            d = V(0, 0, 20 if nm.startswith("carrier") else 32)
        else:
            d = V(0, 0, 0)
        ex.append(it["shape"].translated(d))
    Part.makeCompound(ex).exportStep(os.path.join(outdir, "cu-assembly-exploded.step"))
    files.append(os.path.join(outdir, "cu-assembly-exploded.step"))
    # every part on its own: parts/<name>.step, one solid each, in the unit's frame (a part's file opens where it sits)
    pd = os.path.join(outdir, "parts")
    os.makedirs(pd, exist_ok=True)
    for f in os.listdir(pd):
        if f.endswith(".step"):
            os.remove(os.path.join(pd, f))
    seen = {}
    for name, sh in [("case " + k, v) for k, v in case.items()] + [(it["name"], it["shape"]) for it in insides]:
        base = slug(name)
        seen[base] = seen.get(base, 0) + 1
        q = os.path.join(pd, base + ("" if seen[base] == 1 else "-%d" % seen[base]) + ".step")
        sh.exportStep(q)
    files.append(pd + os.sep + "(%d parts)" % sum(seen.values()))
    FreeCAD.closeDocument(doc.Name)
    return files


def _paths(shape, flip, deflection=0.05):
    out = []
    if shape is None or shape.isNull():
        return out
    for e in shape.Edges:
        try:
            pts = e.discretize(Deflection=deflection) if not isinstance(e.Curve, Part.Line) else \
                [e.valueAt(e.FirstParameter), e.valueAt(e.LastParameter)]
        except Exception:  # noqa: BLE001
            continue
        if len(pts) > 1:
            out.append("M" + " L".join("%.2f %.2f" % (p.x, flip - p.y) for p in pts))
    return out


VIEWS = ("front", "back", "side", "top", "face")


def write_views(P, outdir, drawn, case, D):
    """The CU's line drawings by hidden-line projection (TechDraw.projectEx), one SVG each into the part's diagrams/:
    front (from the cabin), back (as it is plugged), side (from the right), top (the lid off: the insides from above)
    and face (the face and what stands in it, at twice the scale). Visible edges black, hidden grey dashes; the
    boards drawn as their outlines (their STEPs make the projection too slow), the vendor models as blocks."""
    import TechDraw
    M = FreeCAD.Matrix
    looks = {"front": M(1, 0, 0, 0, 0, 0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1),
             "back": M(-1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 1),
             "side": M(0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 1),
             "top": M(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1),
             "face": M(1, 0, 0, 0, 0, 0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1)}
    said = {"front": "from the cabin", "back": "from behind, as it is plugged", "side": "from the right, the face to the left",
            "top": "from above, the lid off", "face": "the face from the cabin, twice full size"}
    FACE_KINDS = ("knob", "cap", "bezel", "rocker", "trim", "light")
    # the pigtail beyond the boot is drawn by the harness's own drawings: here only the unit and its boot
    LONG = ("pigtail trunk", "pigtail leg", "DRC14-24P", "Teensy USB lead", "stereo's USB-C cable")   # and their plugs
    drawn = [it for it in drawn if not it["name"].startswith(LONG)]
    files = []
    for view in VIEWS:
        if view == "face":
            shapes = [case[k] for k in ("face", "wrap", "stitching") if k in case] + [it["shape"] for it in drawn if it["colour"] in FACE_KINDS]
        elif view == "top":
            shapes = [case["body"]] + [it["shape"] for it in drawn if it["kind"] != "reference"]
        else:
            shapes = list(case.values()) + [it["shape"] for it in drawn if it["kind"] != "reference"]
        a = Part.makeCompound(shapes)
        a.transformShape(looks[view])
        try:
            pa = TechDraw.projectEx(a, V(0, 0, 1))
        except Exception as e:  # noqa: BLE001
            files.append("(%s view failed: %s)" % (view, e))
            continue
        bb = a.BoundBox
        k = 2.0 if view == "face" else 1.0
        m = 8.0
        flip = bb.YMax + bb.YMin
        w, h = (bb.XLength + 2 * m), (bb.YLength + 4 * m)
        svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%.1fmm" height="%.1fmm" viewBox="%.2f %.2f %.2f %.2f">'
               % (w * k, h * k, bb.XMin - m, bb.YMin - m, w, h),
               "<title>Control Unit - %s</title>" % view,
               '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="white"/>' % (bb.XMin - m, bb.YMin - m, w, h),
               '<g fill="none" stroke="#9a9a9a" stroke-width="0.12" stroke-dasharray="0.6 0.6">']
        svg += ['<path d="%s"/>' % d for i in (5, 8) for d in _paths(pa[i], flip)]
        svg += ["</g>", '<g fill="none" stroke="black" stroke-width="0.22" stroke-linecap="round">']
        svg += ['<path d="%s"/>' % d for i in (0, 3) for d in _paths(pa[i], flip)]
        svg.append("</g>")
        lines = ["Control Unit (D-709): %s - %s, %.1f x %.1f mm" % (view, said[view], bb.XLength, bb.YLength),
                 "Y103 / Y143, drawn by tools/cu_assembly.py from cu_assembly_params.py; the makers' figures, not the parts in "
                 "hand (R11) - confirm"]
        for i, line in enumerate(lines):
            svg.append('<text x="%.2f" y="%.2f" font-family="sans-serif" font-size="%.2f">%s</text>'
                       % (bb.XMin, bb.YMax + (1.4 + 0.8 * i) * m, 2.6 / k, line))
        svg.append("</svg>")
        path = os.path.join(outdir, "cu-assembly-view-%s.svg" % view)
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(svg) + "\n")
        files.append(path)
    return files


def report_json(path, P, U, res, files, views):
    D = res["D"]
    out = {"rc": res["rc"], "problems": res["problems"], "checks": res["checks"], "notes": res["notes"],
           "files": [os.path.relpath(f, ROOT) for f in files],
           "size": None if res["case"] is None else {"W": P["CASE_W"], "H": P["CASE_H"], "D": round(D.y_back, 2),
                                                     "with_boot": round(D.y_back + P["BOOT_L"], 2)},
           "insides": [it["name"] for it in res["insides"]]}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
        f.write("\n")


def print_report(P, U, res, files, views, gone):
    D = res["D"]
    if res["problems"]:
        print("REFUSED - nothing built:")
        for p in res["problems"]:
            print("  " + p)
        return
    print("CU 3D model (Y103): case %s x %s x %s (%s with the boot), %d insides, %d stitches" % (
        n(P["CASE_W"]), n(P["CASE_H"]), n(D.y_back), n(D.y_back + P["BOOT_L"]), len(res["insides"]),
        res.get("feats", {}).get("stitches", 0)))
    for x in res["notes"]:
        print("  note: " + x)
    if res["checks"]:
        print("INTERFERENCES:")
        for h in res["checks"]:
            print("  " + h)
    else:
        print("  every solid clear")
    for f in files:
        print("  wrote " + os.path.relpath(f, ROOT))


def selftest(U, src):
    bad = 0
    for label, P, want in U.SELFTEST:
        problems, D, _ = validate(P, src, U)
        if problems:
            got = "refused"
        else:
            got = "clear"
        if want == "fails":
            want = "clear"            # the interference pass is the full build's, not the self-test's
        ok = got == want
        bad += not ok
        print("%s %-60s %s%s" % ("ok  " if ok else "FAIL", label, got, "" if ok else " (wanted %s)" % want))
    return 1 if bad else 0
