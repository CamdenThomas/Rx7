"""frb_box.py - the Fuse & Relay Box drawn whole, inside and out to its plug (Y131; D-727, D-764 to D-784).

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/fuse-relay-box/cad/frb_box.py [--out DIR]

The box as it mounts under the dash (D-767), its long side across the car (D-768), its face packed (D-778, D-779). The
face plate and its four walls are one print, open below: the board hangs from four standoffs under the plate on M3
screws from below, and a cover closes the bottom on four corner bosses, its posts holding up the minis' block; a tab on
each end wall takes an M5 bolt to the dash's frame. On the face, through fitted openings: the minis' block (21 minis,
F30's MAXI and the laptop's USB-C), the relays turned in two rows of seven, the blade fuses under them; every fuse's top
5 mm proud (D-771), every code and rating moulded under its part and filled white.

The board is KiCad's own (kicad-cli's glb of frb-board.kicad_pcb: the laminate, the copper, the mask and the silkscreen,
board only); every part on it from its KiCad model where tools/frb_board_pcb.py placed it (data/frb_board_placement.json);
the face's parts drawn here as the vendors draw them - the Keystone holders and the Durakool sockets with their pins
through the board and soldered, the fuses with their clear bodies, test points and ratings, the Song Chuan relays with
their print. Under the board: the pigtail's wires, each from its cavity's lap pad (pad n = DP-FRB n, its gauge the
record's) to its band's bundle, tied, to the flat sealed grommet in the forward wall (D-776); the soldered links (D-782);
the REDCUBE terminals with their press-fit pins, the feed's and ground's lugs, washers and bolts (D-775).

Outside, on the pigtail: the sleeved bundle and its boots to the bracket inboard of the box (D-768), the DRBM-3A drawn
from TE's DRBF-1A model and lengthened to SP-8327's outline for its studs, the DRB12 receptacle and the DRB16 plug mated in
it (TE's models, their collars on the sleeve's two ends), the M8 and M10 studs with their nuts, washers and O-rings, the
pigtail's feed and ground lugged on their inner ends and the harness's C03, C10 and C16 on their outer ends (D-765),
the harness drawn on from the plug and the studs for HARNESS_STUB and then left to the harness (D-727).

Reads ../data/frb_box_params.py (every size, and face_layout()), ../data/frb_board_layout.py and the placement file,
and through rx7.py sql the fuses' ratings, the relays' labels and DP-FRB's cavities. Writes through tools/box_cad.py:
frb_box.step beside this file, ../data/frb_box-manifest.json and -report.json, and the app's boxes/FRB.glb with a glb
per part. Frame: box_cad's - the board's centre at the origin, its top at z = BOARD_T, x along the box outboard (-x the
inboard end, toward the car's centre), +y forward. Owns no fact: nothing measured (R11); the wires' colours are not in
the record (cavities.colour is empty), so every pigtail wire is drawn white.
"""
import importlib.util
import math
import os
import subprocess
import sys
import tempfile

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
PCB = os.path.join(PART_DIR, "cad", "frb-board", "frb-board.kicad_pcb")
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
    cv = {int(r["cav"]): r for r in frame.sql("02-PROJECTS/02-electrical",
                                              "select cav, awg, circuit, state from cavities where housing='DP-FRB'")}
    hs = frame.sql("02-PROJECTS/02-electrical", "select code, box_side, leg_side from housings where code='DP-FRB'")[0]
    return bx, fs, rs, cv, hs


# ======================================================================================= shapes ==
def text_solid(s, cx, cy, z_top, h, depth, rot=0.0):
    """Flat text, centred on (cx, cy), its top face at z_top, `depth` down; `rot` degrees about z."""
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
    if rot:
        comp.rotate(V(0, 0, 0), V(0, 0, 1), rot)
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


def matrix(rows, shape):
    """`shape` taken through the rigid map rows = [[a, b, c, d] x 3] (x' = a x + b y + c z + d)."""
    M = FreeCAD.Matrix(*rows[0], *rows[1], *rows[2], 0, 0, 0, 1)
    s = shape.copy()
    s.transformShape(M)
    return s


def orient(shape, origin, zdir, xdir):
    """`shape` drawn about its own origin with its axis along z, set at `origin` with z along zdir and x along xdir."""
    z = V(*zdir)
    z.normalize()
    x = V(*xdir)
    x = x - z * x.dot(z)
    x.normalize()
    y = z.cross(x)
    o = V(*origin)
    return matrix([[x.x, y.x, z.x, o.x], [x.y, y.y, z.y, o.y], [x.z, y.z, z.z, o.z]], shape)


def soften(shape, r_vert=0.0, r_top=0.0):
    """Round a block's vertical edges by r_vert and its top face's edges by r_top, where the kernel can."""
    try:
        if r_vert:
            es = [e for e in shape.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.99]
            shape = shape.makeFillet(r_vert, es)
        if r_top:
            zt = shape.BoundBox.ZMax
            es = [e for e in shape.Edges if abs(e.BoundBox.ZMin - zt) < 1e-6 and abs(e.BoundBox.ZMax - zt) < 1e-6]
            shape = shape.makeFillet(r_top, es)
    except Exception:  # noqa: BLE001
        pass
    return shape


def round_corners(shape, corners, r, z0, h):
    """Round a block's vertical corners at (x, y, sx, sy) - the corner and which way is outward - by r."""
    for (x, y, sx, sy) in corners:
        cutter = B.cuboid(x - sx * r / 2.0, y - sy * r / 2.0, z0 - 1.0, r + 0.01, r + 0.01, h + 2.0).cut(
            Part.makeCylinder(r, h + 4.0, V(x - sx * r, y - sy * r, z0 - 2.0)))
        shape = shape.cut(cutter)
    return shape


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


def tube(a, b, r):
    """A round bundle from point a to point b."""
    d = V(*b) - V(*a)
    return Part.makeCylinder(r, d.Length, V(*a), d)


def path_wire(pts, bend):
    """A polyline through pts with each corner rounded (a quadratic Bezier tangent to both legs, `bend` back along each)."""
    P = [V(*p) for p in pts]
    P = [p for i, p in enumerate(P) if i == 0 or (p - P[i - 1]).Length > 1e-3]
    edges, cur = [], P[0]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        d1, d2 = a - b, c - b
        l1, l2 = d1.Length, d2.Length
        u1, u2 = V(d1) * (1.0 / l1), V(d2) * (1.0 / l2)
        if u1.dot(u2) < -0.9999:                    # straight on: no corner
            continue
        k = min(bend, l1 * 0.45, l2 * 0.45)
        pin, pout = b + u1 * k, b + u2 * k
        if (pin - cur).Length > 1e-3:
            edges.append(Part.LineSegment(cur, pin).toShape())
        bz = Part.BezierCurve()
        bz.setPoles([pin, b, pout])
        edges.append(bz.toShape())
        cur = pout
    edges.append(Part.LineSegment(cur, P[-1]).toShape())
    return Part.Wire(edges)


def sweep(pts, r, bend=None):
    """A round wire or bundle of radius r along pts, its corners bent (bend: how far back each bend starts)."""
    if len(pts) == 2:
        return tube(pts[0], pts[1], r)
    w = path_wire(pts, bend if bend is not None else 3.0 * r)
    e0 = w.Edges[0]
    prof = Part.Wire([Part.makeCircle(r, e0.valueAt(e0.FirstParameter), e0.tangentAt(e0.FirstParameter))])
    try:
        s = w.makePipeShell([prof], True, True)
        if s.isValid() and s.Volume > 0:
            return s
    except Exception:  # noqa: BLE001
        pass
    out = None                                       # the kernel refused the sweep: straight pieces and balls
    for a, b in zip(pts, pts[1:]):
        t = tube(a, b, r).fuse(Part.makeSphere(r, V(*b)))
        out = t if out is None else out.fuse(t)
    return out


def rrect_wire(c, u, v, w, h, r):
    """A rounded rectangle w along u by h along v about centre c, its corners r."""
    c, u, v = V(*c), V(*u), V(*v)
    hw, hh = w / 2.0, h / 2.0
    pts = lambda a, b: c + u * a + v * b  # noqa: E731
    edges = []
    corners = [(hw, hh, 1, 1), (-hw, hh, -1, 1), (-hw, -hh, -1, -1), (hw, -hh, 1, -1)]
    for i, (x, y, sx, sy) in enumerate(corners):
        a0 = math.atan2(sy, sx) - math.pi / 4
        cc = (x - sx * r, y - sy * r)
        p1 = pts(cc[0] + r * math.cos(a0), cc[1] + r * math.sin(a0))
        pm = pts(cc[0] + r * math.cos(a0 + math.pi / 4), cc[1] + r * math.sin(a0 + math.pi / 4))
        p2 = pts(cc[0] + r * math.cos(a0 + math.pi / 2), cc[1] + r * math.sin(a0 + math.pi / 2))
        edges.append(Part.Arc(p1, pm, p2).toShape())
    out = []
    for i, e in enumerate(edges):
        out.append(e)
        nxt = edges[(i + 1) % 4]
        out.append(Part.LineSegment(e.Vertexes[-1].Point, nxt.Vertexes[0].Point).toShape())
    return Part.Wire(out)


def boot(c0, n, u, w, h, r, c1, rr):
    """A moulded boot from a rounded rectangle (w x h about c0, facing n, w along u) to a circle of radius rr at c1."""
    n = V(*n)
    u = V(*u)
    v = n.cross(u)
    a = rrect_wire(c0, u, v, w, h, r)
    b = Part.Wire([Part.makeCircle(rr, V(*c1), n)])
    return Part.makeLoft([a, b], True)


def hex_prism(af, h):
    """A hexagon `af` across its flats, standing h from z 0, about the z axis."""
    rc = af / math.sqrt(3.0)
    pts = [V(rc * math.cos(math.radians(30 + 60 * k)), rc * math.sin(math.radians(30 + 60 * k)), 0) for k in range(7)]
    return Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, h))


def nut(size, P):
    af, h = P["NUT"][size]
    d = float(size[1:])
    n = hex_prism(af, h).cut(Part.makeCylinder(d / 2.0, h + 2, V(0, 0, -1)))
    try:
        n = n.common(Part.makeCone(af * 0.62 + h, af * 0.62, h, V(0, 0, 0)).common(
            Part.makeCone(af * 0.62, af * 0.62 + h, h, V(0, 0, 0))))   # both faces chamfered, as a nut is
    except Exception:  # noqa: BLE001
        pass
    return n


def washer(size, P):
    od, idd, t = P["WASHER"][size]
    return Part.makeCylinder(od / 2.0, t).cut(Part.makeCylinder(idd / 2.0, t + 2, V(0, 0, -1)))


def bolt(size, length, P, head="hex"):
    """A bolt about the z axis, its head under z 0 and its shank up from 0."""
    d = float(size[1:])
    if head == "hex":
        af, _ = P["NUT"][size]
        hd = hex_prism(af, 0.65 * d)
        hd.translate(V(0, 0, -0.65 * d))
    else:                                           # a pan head with its cross recess
        hd = Part.makeCylinder(0.95 * d, 0.6 * d, V(0, 0, -0.6 * d))
        hd = soften(hd, 0.0, 0.25 * d)
        hd = hd.cut(B.cuboid(0, 0, -0.6 * d - 0.1, 0.25 * d, 1.1 * d, 0.3 * d)).cut(
            B.cuboid(0, 0, -0.6 * d - 0.1, 1.1 * d, 0.25 * d, 0.3 * d))
    return hd.fuse(Part.makeCylinder(d / 2.0 * 0.92, length))


def ring_lug(hole_r, palm_r, t, barrel_od, barrel_len):
    """A ring lug about the z axis, its palm from z 0 to t, its barrel along +x: (the lug, its heat-shrink)."""
    palm = Part.makeCylinder(palm_r, t)
    tongue = B.cuboid(palm_r * 0.9, 0, 0, palm_r * 1.8, palm_r * 1.5, t)
    lug = palm.fuse(tongue).cut(Part.makeCylinder(hole_r, t + 2, V(0, 0, -1)))
    x0 = palm_r * 1.6
    zc = t - barrel_od / 2.0                        # the barrel's top flush with the palm's, hanging off its back
    barrel = Part.makeCylinder(barrel_od / 2.0, barrel_len, V(x0, 0, zc), V(1, 0, 0))
    neck = Part.makeLoft([Part.Wire(Part.makePolygon([V(x0 - 3.0, -palm_r * 0.75, 0), V(x0 - 3.0, palm_r * 0.75, 0),
                                                      V(x0 - 3.0, palm_r * 0.75, t), V(x0 - 3.0, -palm_r * 0.75, t),
                                                      V(x0 - 3.0, -palm_r * 0.75, 0)])),
                          Part.Wire([Part.makeCircle(barrel_od / 2.0, V(x0 + 0.5, 0, zc), V(1, 0, 0))])], True)
    lug = lug.fuse(barrel).fuse(neck)
    shrink = Part.makeCylinder(barrel_od / 2.0 + 0.6, barrel_len * 0.55 + 10.0, V(x0 + barrel_len * 0.45, 0, zc), V(1, 0, 0))
    return lug, shrink, (x0 + barrel_len, 0.0, zc)


# ========================================================================================= main ==
def main():
    m = params()
    P, d, face = m.P, m.derive(), m.face_layout()
    bx, fuses, relays, cavs, hs = record()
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

    def pin_at(x, y, dx, dy):                        # a face part's pin: its centre (face frame) and the pin's offset on the board
        cx, cy = at(x, y)
        return cx + dx, cy - dy

    # ---- the board: KiCad's own, the laminate with its copper, mask and silkscreen (kicad-cli, board only); the board in
    #      the STEP stays box_cad's plate
    board_glb(box, bc)

    # ---- the shell (Y131): the face plate and its four walls are one print, open below; the board hangs from the plate's
    #      standoffs, screwed from below; a cover closes the bottom on four corner bosses and holds up the minis' block on
    #      its posts; a tab on each end wall fixes the box to the dash's frame
    wt = P["WALL"]
    outer = soften(B.cuboid(0, 0, bottom + wt, BX, BY, face_bot - bottom - wt), 3.0)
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
    tab_holes = []
    for k in (-1, 1):                                # the tabs at the face's level, an M5 hole each
        tx = k * (BX / 2 + tab_l / 2)
        tab = soften(B.cuboid(tx, 0, face_bot - tab_t, tab_l, tab_w, tab_t), 3.0)
        tab = tab.cut(Part.makeCylinder(2.75, tab_t + 2, V(tx + k * 1.5, 0, face_bot - tab_t - 1)))
        tab_holes.append((tx + k * 1.5, 0.0))
        shell = shell.fuse(tab.fuse(B.cuboid(k * (BX / 2 + 2.0), 0, face_bot - tab_t - 6.0, 4.0, tab_w, 6.0)))
    box.case.append(("case:walls", shell.removeSplitter(), "face"))
    cover = soften(B.cuboid(0, 0, bottom, BX, BY, wt), 3.0)
    for (cx_, cy_) in corners:
        cover = cover.cut(Part.makeCylinder(1.7, wt + 2, V(cx_, cy_, bottom - 1)))
        cover = cover.cut(Part.makeCylinder(3.2, 1.6, V(cx_, cy_, bottom - 0.01)))     # the screw head's counterbore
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
    plate = soften(B.cuboid(0, 0, face_bot, BX, BY, P["PLATE_T"]), 3.0, 0.8)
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

    # ---- the face's parts on the board, as their makers draw them; their pins through the board, soldered
    leads = {}                                       # the feed and ground cables' starts, from the lugs
    tails, fillets = [], []                          # every through-hole pin's tail under the board and its solder

    def joint(px, py, pad, pin, tail, square=False):
        fillets.append(Part.makeCone(pad / 2.0 * 0.9, pin / 2.0 + 0.1, 1.0, V(px, py, 0.0), V(0, 0, -1)))
        if square:
            tails.append(B.cuboid(px, py, -tail, pin, pin * 0.64, tail))
        else:
            tails.append(Part.makeCylinder(pin / 2.0, tail, V(px, py, -tail)))

    mini_holder = vendor(os.path.join(KICAD_3D, "Fuse.3dshapes", "Fuseholder_Blade_Mini_Keystone_3568.step"))
    for ref, (kind, x, y, rot) in face.items():
        cx, cy = at(x, y)
        if kind == "relay":
            relay_parts(box, P, ref, relays[ref]["label"], cx, cy, rot, T)
            for dx, dy in ((0.0, 7.0), (0.0, -1.0), (0.0, -7.0), (-4.5, -7.0), (4.5, -7.0)):   # 30, 87, 87a, 85, 86 (L)
                joint(*pin_at(x, y, dx, dy), L.RELAY_PAD, 1.98, 5.94 - T, square=True)
        elif kind in ("mini", "ato", "maxi"):
            rating = (fuses[ref]["rating"] or "").replace(" A", "").strip()
            hh = {"mini": P["MINI_HOLDER_H"], "ato": P["ATO_HOLDER_H"], "maxi": P["MAXI_HOLDER_H"]}[kind]
            if kind == "mini" and mini_holder is not None:
                hold = to_bbox(B.placed(mini_holder, 0, 0, 0, rot), cx=cx, cy=cy, z0=T)
                pins = [(sx_ * 1.7, sy_ * 4.95) for sx_ in (-1, 1) for sy_ in (-1, 1)]
                pad, pin = L.MINI_PAD, 1.0
            else:
                hold, pins, pad, pin = holder(kind, cx, cy, rot, T, hh)
            box.add("%s-HOLDER" % ref, "%s's holder - Keystone %s" % (ref, {"mini": "3568", "ato": "3557-2", "maxi": "3555-2"}[kind]),
                    hold, "black", what="the fuse's PCB holder", source="00-CAR SP-8323 to SP-8325")
            for dx, dy in pins:
                joint(*pin_at(x, y, dx, dy), pad, pin, P["THT_TAIL"] - 1.0)
            if not rating:
                continue                              # F13: held empty this build
            top = face_top + P["FUSE_PROUD"] if kind != "maxi" else T + hh + P["MAXI_H"] - 8.0
            layers = fuse_layers(kind, P, cx, cy, T + hh, top, rot, rating, FUSE_COLOUR.get(rating, "white"))
            box.add(ref, "%s %s A - %s" % (ref, rating, fuses[ref]["label"]), None, None, layers=layers,
                    what="the fuse, its top %s" % ("5 mm proud of the face, for the fingers" if kind != "maxi" else "standing up out of it"),
                    source="00-CAR S-689 (the MINI's 10.9 x 3.8 x 8.8); the ATO and MAXI class figures", on="%s-HOLDER" % ref)
        elif kind == "lug":
            leads[ref] = terminal(box, P, ref, cx, cy, T)
        elif kind == "usb":
            # GCT's USB4115 standing on the board, its mouth 1.9 under the face's top (00-CAR SP-8345; D-777)
            ay = rot == 90
            bl, bw = P["USBC_BODY"]
            ml, mw = P["USBC_MOUTH"]
            sock = stadium(cx, cy, T, bl, bw, P["USBC_H"], ay).cut(stadium(cx, cy, T + P["USBC_H"] - 6.6, ml, mw, 7.0, ay))
            sock = sock.fuse(B.cuboid(cx, cy, T + P["USBC_H"] - 6.4, 0.7 if ay else 6.6, 6.6 if ay else 0.7, 5.6))
            box.add("J7", "J7 - the laptop's USB-C, GCT USB4115-03-C on the board (D-777)", sock, "metal",
                    what="the service socket, its mouth up under the face's circle", source="00-CAR SP-8345 (8.94 x 3.16, 9.30 tall)")
    # ---- the board's other parts, each from its KiCad 3D model where frb_board_pcb.py placed it (its placement file)
    drawn = set(face) | {"J1", "J2", "J3", "J4", "J5", "J6", "J8"}
    pl = placement()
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
    pads = []
    for e in (pl or {}).get("parts", []):
        for pd in e.get("pads", []):
            if pd["b"]:
                qx, qy = bc(pd["x"], pd["y"])
                rot = abs(e["rot"]) % 180 == 90
                w, h = (pd["h"], pd["w"]) if rot else (pd["w"], pd["h"])
                pads.append(B.cuboid(qx, qy, -0.2, w * 0.92, h * 0.92, 0.13))
    box.add("SOLDER-JOINTS", "the board's solder underneath: the face's parts' pins, each soldered, and the pigtail's lap "
            "joints, pad n = DP-FRB n (D-764, D-768)", None, None,
            layers=[(Part.makeCompound(tails), "tin"), (Part.makeCompound(fillets + pads), "solder")],
            what="the sockets', holders' and terminals' pins under the board and their fillets; each wire lap-soldered flat to its pad",
            source="the parts' pin figures (SP-8319, SP-8323 to SP-8325), frb_board_layout.lap_pads()", on="plate")

    # ---- the pigtail's wires inside: each from its cavity's lap pad, along the pad, down to its band's bundle on the
    #      cover, the bundles tied and gathered to the grommet (D-764, D-768, D-776)
    zf = bottom + wt
    wires, bundles, ties = [], [], []
    bands = {}
    for c, (x, y, w, l, size, band) in L.lap_pads().items():   # a pad the plan sets apart (band None) is its own bundle
        bands.setdefault(band if band else ("pad", c), []).append((c, x, y, w, l, size))
    for band, items in bands.items():
        ods = [wire_od(P, cavs.get(c), size) for c, _x, _y, _w, _l, size in items]
        rb = max(1.2, math.sqrt(sum(o * o for o in ods) / 0.75) / 2.0)        # a bundle packs to about 75 %
        zb = zf + rb + 0.3
        by = items[0][2]
        xs = [x for _c, x, _y, _w, _l, _s in items]
        gx = L.board(m.slot_x(), 0)[0]
        far = min(xs) if abs(min(xs) - gx) > abs(max(xs) - gx) else max(xs)
        p1, p2 = (*bc(far, by), zb), (sx, bc(0, by)[1], zb)
        p3 = (sx, BY / 2 - wt - 1.0, slot_z0 + P["SLOT_H"] / 2)
        path = [p1, p2, p3] if abs(p1[0] - p2[0]) > 1.0 else [p1, p3]
        bundles.append(sweep(path, rb, bend=max(6.0, 3 * rb)))
        run = V(*p2) - V(*p1)
        if run.Length > 12.0:                        # a tie every 30 mm along the band
            u = V(run) * (1.0 / run.Length)
            for k in range(1, int(run.Length // 30) + 1):
                q = V(*p1) + u * (k * 30.0 - 15.0)
                ties.append(Part.makeTorus(rb + 0.45, 0.45, q, u))
                ties.append(orient(B.cuboid(0, 0, -1.2, 2.4, 3.2, 2.4), (q.x, q.y, q.z + rb + 0.6), (0, 0, 1), (u.x, u.y, u.z)))
        dirx = 1.0 if p2[0] > p1[0] else -1.0
        for (c, x, y, w, l, size), od in zip(items, ods):
            r = od / 2.0
            qx, qy = bc(x, y)
            zw = -0.2 - r                             # lying on its pad, under the solder
            if w >= l:                                # the pad's long side along x: the wire along it, toward the run
                a, b_ = (qx - dirx * w * 0.42, qy, zw), (qx + dirx * w * 0.42, qy, zw)
                c1 = (b_[0] + dirx * 3.0, qy, zw - 2.0)
            else:                                     # along y, toward the bundle's line
                sgn = 1.0 if bc(0, by)[1] >= qy else -1.0
                a, b_ = (qx, qy - sgn * l * 0.42, zw), (qx, qy + sgn * l * 0.42, zw)
                c1 = (qx, b_[1] + sgn * 3.0, zw - 2.0)
            c2 = (c1[0] + dirx * 4.0, bc(0, by)[1], zb + rb * 0.4)
            wires.append(sweep([a, b_, c1, c2], r, bend=1.5))
    box.add("PIGTAIL-INSIDE", "the pigtail's wires inside: each from its lap pad to its band's bundle, tied, to the grommet (D-768, D-776)",
            None, None, layers=[(Part.makeCompound(wires + bundles), "wire"), (Part.makeCompound(ties), "plastic")],
            what="%d wires, each its cavity's gauge (TXL), white - the record gives no colours" % sum(len(v) for v in bands.values()),
            source="frb_board_layout.lap_pads(), 02-electrical cavities DP-FRB (awg); the route a judgement", on="beside")

    # ---- the soldered links under the board (D-782): the bus's two from F30's output to each row's pad, the feed's from
    #      J4's stud (their lugs stacked under the pigtail's) to F30's input and to the blade fuses' strip, 10 AWG GXL
    lk = L.links()
    r10 = P["WIRE_OD"]["10"] / 2.0
    zl = zf + 9.0                                   # clear of the pigtail's bundles, under the board
    zlap = -0.2 - r10

    def lap(end, toward):                           # a link's end lying on its pad: (far end, near end) toward a point
        x, y, w, l = end[0], end[1], end[2], end[3]
        qx, qy = bc(x, y)
        if w >= l:
            s_ = 1.0 if toward[0] >= qx else -1.0
            return (qx - s_ * w * 0.4, qy, zlap), (qx + s_ * w * 0.4, qy, zlap)
        s_ = 1.0 if toward[1] >= qy else -1.0
        return (qx, qy - s_ * l * 0.4, zlap), (qx, qy + s_ * l * 0.4, zlap)

    links, solder = [], []
    for a_, b_ in ((lk["bus_f30"], lk["bus_row2"]), (lk["bus_f30"], lk["bus_row1"])):
        pa, pb = bc(a_[0], a_[1]), bc(b_[0], b_[1])
        fa, na = lap(a_, pb)
        fb, nb = lap(b_, pa)
        links.append(sweep([fa, na, (na[0], na[1], zl), (nb[0], nb[1], zl), nb, fb], r10, bend=4.0))
    j4 = leads["J4"]
    for k, end in enumerate((lk["feed_f30"], lk["feed_strip"])):
        pe = bc(end[0], end[1])
        fe, ne = lap(end, j4["xy"])
        ang = math.atan2(pe[1] - j4["xy"][1], pe[0] - j4["xy"][0])
        lug, shrink, tip = ring_lug(3.25, 5.0, 1.2, 5.6, 9.0)
        z0 = j4["link_z"][k]
        lug = orient(lug, (*j4["xy"], z0), (0, 0, 1), (math.cos(ang), math.sin(ang), 0))
        shrink = orient(shrink, (*j4["xy"], z0), (0, 0, 1), (math.cos(ang), math.sin(ang), 0))
        tx = j4["xy"][0] + math.cos(ang) * tip[0]
        ty = j4["xy"][1] + math.sin(ang) * tip[0]
        links.append(sweep([(tx, ty, z0 + tip[2]), (tx + math.cos(ang) * 6.0, ty + math.sin(ang) * 6.0, zl), (ne[0], ne[1], zl),
                            ne, fe], r10, bend=4.0))
        solder.append(lug)
        solder.append(shrink)
    for end in lk.values():
        qx, qy = bc(end[0], end[1])
        solder_blob = B.cuboid(qx, qy, -0.35, end[2] * 0.9, end[3] * 0.9, 0.28)
        links.append(solder_blob)
    box.add("LINKS", "the soldered links under the board: the always-hot bus to each row of minis, the feed from J4 to F30 and "
            "to the blade fuses' strip (D-782)", None, None,
            layers=[(Part.makeCompound(links), "wire-red"), (Part.makeCompound([s_ for i, s_ in enumerate(solder) if i % 2 == 0]), "tin"),
                    (Part.makeCompound([s_ for i, s_ in enumerate(solder) if i % 2 == 1]), "shrink-red")],
            what="10 AWG GXL (P018), lap-soldered to their pads; the feed's two on M6 ring lugs on J4's bolt",
            source="frb_board_layout.links()", on="beside")

    # ---- the pigtail's grommet in the forward wall by the inboard corner, flat, under the board (D-776)
    xe = -BX / 2
    yw = BY / 2
    zs = slot_z0 + P["SLOT_H"] / 2
    sw, sh = P["SLOT_W"], P["SLOT_H"]
    grom = B.cuboid(sx, yw - wt / 2, slot_z0, sw, wt + 2.0, sh)
    grom = grom.fuse(B.cuboid(sx, yw + 1.25, slot_z0 - 3.0, sw + 6.0, 2.5, sh + 6.0))
    grom = grom.fuse(B.cuboid(sx, yw - wt - 1.0, slot_z0 - 1.5, sw + 3.0, 2.0, sh + 3.0))   # its inner lip
    for k in range(3):                                # the sealing ribs round its neck, outside
        grom = grom.fuse(B.cuboid(sx, yw + 3.0 + 2.2 * k, slot_z0 - 0.6, sw + 1.2, 1.0, sh + 1.2))
    neck = boot((sx, yw + 9.0, zs), (0, 1, 0), (1, 0, 0), sw, sh, 6.0, (sx, yw + 24.0, zs), P["PIGTAIL_D"] / 2 + 1.0)
    box.add("PIGTAIL-GROMMET", "the pigtail's flat sealed grommet in the forward wall and its moulded boot (D-768, D-776)",
            grom.fuse(neck), "seal", what="the wires' one way out of the box, sealed, the bundle round out of it",
            source="a choice - frb_box_params.py SLOT_W x SLOT_H", on="beside")

    # ---- the plug on its bracket inboard of the box (D-768): the DRBM-3A drawn from TE's DRBF-1A, lengthened to SP-8327's
    #      181.05 for its studs; the DRB12 receptacle and the DRB16 plug mated in its sleeve, their collars on its two ends;
    #      its long side along y, its top 2 mm under the face's top, the plug mated from the inboard side
    zp = P["DRBF_PANEL_Z"]
    xf = xe - P["PIGTAIL_LEN"]                       # the flange's outer face (the sleeve's front end)
    xpf = xf + P["FLANGE_T"] + zp                    # the panel's front face: the bracket from here 3 mm toward the box
    fl_mid = face_top - P["FLANGE_H"] / 2 - 2.0
    open_cy = P["FLANGE_L"] / 2 - (P["FLANGE_L"] - P["FLANGE_SCREW_X"]) / 2 - 65.0   # the DRB opening's centre (SP-8330)
    # TE's frame (x along the flange, y across it, z its mate: 0 the sleeve's back end) -> the box's
    F = [[0, 0, 1, xpf - zp], [-1, 0, 0, open_cy], [0, -1, 0, fl_mid]]

    def fpt(x, y, z):
        return (xpf - zp + z, open_cy - x, fl_mid - y)
    right = P["DRBF_LEFT"] + P["FLANGE_L"]           # the DRBM-3A's stud end, in TE's x
    sx_l, sx_r = P["DRBF_LEFT"] + 9.87, P["DRBF_LEFT"] + 9.87 + P["FLANGE_SCREW_X"]   # its screws (TE's left at -64.33)
    studs_m = {"FEED-STUD": (P["STUD_X"], -P["STUD_PITCH"] / 2, "M8"), "GND-BAR": (P["STUD_X"], P["STUD_PITCH"] / 2, "M10")}
    drbf = B.vendor_shape(os.path.join(LIB, "deutsch-drbf-1a-te", "c-drbf-1a-99-3d.stp"))
    hh_ = P["FLANGE_H"] / 2
    ext = round_corners(B.cuboid((P["DRBF_CUT_X"] + right) / 2, 0, zp - 6.5, right - P["DRBF_CUT_X"], P["FLANGE_H"], 6.5),
                        [(right, hh_, 1, 1), (right, -hh_, 1, -1)], 6.0, zp - 6.5, 6.5)
    rim_o = B.cuboid((P["DRBF_CUT_X"] + right - 3.3) / 2, 0, -38.0, right - 3.3 - P["DRBF_CUT_X"], P["FLANGE_H"] - 6.6, 12.2)
    rim_i = B.cuboid((P["DRBF_CUT_X"] + right - 5.8) / 2 - 1.0, 0, -39.0, right - 5.8 - P["DRBF_CUT_X"] + 2.0, P["FLANGE_H"] - 11.6, 14.0)
    ext = ext.fuse(rim_o.cut(rim_i))
    for sid, (smx, smy, size) in studs_m.items():  # the studs' hex bosses in front, round through the panel behind
        hb = hex_prism(22.0 if size == "M10" else 19.0, 12.2)
        hb.translate(V(smx, smy, -38.0))
        ext = ext.fuse(hb).fuse(Part.makeCylinder(P["STUD_BOSS_R"], 4.0 + 0.0, V(smx, smy, zp)))
    for k in (-1, 1):
        ext = ext.cut(Part.makeCylinder(2.72, 20.0, V(sx_r, k * P["FLANGE_SCREW_Z"] / 2, zp - 15.0)))
    plus = text_solid("+", P["STUD_X"] + 15.0, -P["STUD_PITCH"] / 2, -38.0 + 0.6, 7.0, 0.6)
    if plus is not None:
        ext = ext.fuse(plus)
    if drbf is not None:
        drbf = drbf.cut(B.cuboid(P["DRBF_CUT_X"] + 50.0, 0, -39.0, 100.0, 120.0, 20.5))
        fl = drbf.fuse(ext)
    else:
        fl = ext.fuse(B.cuboid(0, 0, -46.56, 119.8, 69.9, 46.56).cut(B.cuboid(0, 0, -47.0, 113.5, 63.3, 48.0)))
    fl = matrix(F, fl)
    box.add("DRBM-3A", "the DRBM-3A interface flange with its two 125 A studs, on the bracket (D-765, D-768)", fl, "drb",
            what="the flange on its bracket: the DRB pair mated in its sleeve, its studs beside", source="TE's DRBF-1A model "
            "(03-cad deutsch-drbf-1a-te), drawn on to 00-CAR SP-8327 to SP-8330 for the DRBM-3A's studs", on="beside")
    # the bracket: 3 mm aluminium, the panel's cutouts (SP-8330), its leg up and over toward the box to the dash's frame
    bt = P["BRACKET_T"]
    by0, by1 = P["DRBF_LEFT"] - 6.0, right + 6.0
    panel = soften(B.cuboid((by0 + by1) / 2, 0, zp, by1 - by0, P["FLANGE_H"] + 12.0, bt), 4.0)
    cut = Part.Face(rrect_wire((0, 0, zp - 1), (1, 0, 0), (0, 1, 0), 121.03, 71.17, 12.07)).extrude(V(0, 0, bt + 2))
    panel = panel.cut(cut)
    for sid, (smx, smy, _s) in studs_m.items():
        panel = panel.cut(Part.makeCylinder(22.99 / 2, bt + 2, V(smx, smy, zp - 1)))
    screws_m = [(sx_l, k * P["FLANGE_SCREW_Z"] / 2) for k in (-1, 1)] + [(sx_r, k * P["FLANGE_SCREW_Z"] / 2) for k in (-1, 1)]
    for (qx, qy) in screws_m:
        panel = panel.cut(Part.makeCylinder(3.5, bt + 2, V(qx, qy, zp - 1)))
    ytop = -(P["FLANGE_H"] / 2 + 6.0)
    leg = B.cuboid((by0 + by1) / 2, ytop + bt / 2, zp, by1 - by0, bt, 42.0)
    for k in (-1, 1):                                # two slots for the dash frame's M6 bolts
        leg = leg.cut(B.cuboid((by0 + by1) / 2 + k * 60.0, ytop, zp + 24.0, 6.4, bt * 3, 12.0))
    brk = matrix(F, panel.fuse(leg).removeSplitter())
    box.add("DRB-BRACKET", "the plug's bracket, fixed to the dash frame inboard of the box (D-768)", brk, "alu",
            what="3 mm aluminium, the DRB's cutout and the studs' holes to SP-8330, its leg to the dash's frame",
            source="a choice - its place confirm with the dash (R11)", on="beside")
    fixings = []
    for (qx, qy) in screws_m:                        # the four 10-14 thread-forming screws from behind (SP-8329)
        sc = bolt("M5", 14.0, P, head="pan")
        sc.rotate(V(0, 0, 0), V(1, 0, 0), 180)
        sc.translate(V(qx, qy, zp + bt))
        fixings.append(matrix(F, sc))
    for k in (-1, 1):                                # the leg's two M6 flange bolts up into the dash's frame
        b_ = bolt("M6", 16.0, P)
        b_.rotate(V(0, 0, 0), V(1, 0, 0), -90)
        b_.translate(V((by0 + by1) / 2 + k * 60.0, ytop - 1.6, zp + 24.0))
        w_ = washer("M6", P)
        w_.rotate(V(0, 0, 0), V(1, 0, 0), -90)
        w_.translate(V((by0 + by1) / 2 + k * 60.0, ytop, zp + 24.0))
        fixings += [matrix(F, b_), matrix(F, w_)]
    box.add("BRACKET-FIXINGS", "the flange's four screws and the bracket's two bolts to the dash frame (SP-8329)",
            Part.makeCompound(fixings), "zinc", what="10-14 thread-forming screws at 2.26 N-m; M6 flange bolts",
            source="00-CAR SP-8329; the bolts a choice", on="beside")

    rec = vendor(os.path.join(LIB, "deutsch-drb12-102pae-l018-te", "c-drb12-102pae-l018-99-3d.stp"))
    plug = vendor(os.path.join(LIB, "deutsch-drb16-102sae-l018-te", "c-drb16-102sae-l018-99-3d.stp"))
    if rec is not None:                              # turned half about TE's y, its collar on the sleeve's back end
        rec = matrix([[0, 0, -1, xpf - zp - P["RECEPT_COLLAR"]], [1, 0, 0, open_cy], [0, -1, 0, fl_mid]], rec)
    if plug is not None:                             # its front into the sleeve's front end
        plug = matrix([[0, 0, 1, xpf - zp - P["PLUG_FRONT"]], [-1, 0, 0, open_cy], [0, -1, 0, fl_mid]], plug)
    rec_back = rec.BoundBox.XMax if rec is not None else xpf + 48.0
    plug_back = plug.BoundBox.XMin if plug is not None else xpf - 57.0
    box.add("DRB-RECEPTACLE", "DP-FRB - the %s receptacle, on the pigtail's end (P286)" % hs["box_side"], rec, "drb",
            what="the pigtail's receptacle, its collar on the flange's sleeve", source="TE's model (03-cad deutsch-drb12-102pae-l018-te)",
            on="beside")
    box.add("DRB-PLUG", "DP-FRB - the %s plug on the harness (P286)" % hs["leg_side"], plug, "drb",
            what="the harness's plug, mated from the inboard side on its jackscrew", source="TE's model (03-cad deutsch-drb16-102sae-l018-te)",
            on="beside")
    box.port("DP-FRB", "drawn", [(rec.BoundBox.XMin + rec.BoundBox.XMax) / 2 if rec is not None else xpf, open_cy, fl_mid], "-x",
             housing="DP-FRB", variant=hs["box_side"], plug=hs["leg_side"], parts=("DRB-RECEPTACLE", "DRB-PLUG"))

    # ---- the studs (SP-8328): brass, nickel; each with its O-ring, its nuts and washers; the pigtail's lug on the inner end,
    #      the harness's on the outer (D-765)
    stud_end = {}
    for sid, (smx, smy, size) in studs_m.items():
        dm = float(size[1:])
        nm = "the M8 feed stud (+) - C03's 2 AWG in, C10 on to the PMU-24" if size == "M8" else "the M10 ground stud - C16 to the chassis"
        z_ft, z_bt = -38.0 - 24.69, zp + P["STUD_IN"]          # its outer tip past the boss, its inner past the panel
        st = Part.makeCylinder(dm / 2.0, z_bt - z_ft, V(smx, smy, z_ft))
        st = st.fuse(Part.makeCylinder(dm / 2.0 + 0.4, 1.0, V(smx, smy, z_ft - 0.0)).common(
            Part.makeCone(dm / 2.0 - 0.6, dm / 2.0 + 0.6, 1.2, V(smx, smy, z_ft))))
        orng = Part.makeTorus(dm / 2.0 + 1.2, 1.2, V(smx, smy, -38.0 - 1.2))
        hw = []
        z = -38.0 - 2.4                              # the outer end, out from the boss: washer, the harness's lugs, washer, nut
        for piece in ["washer"] + ["lug"] * (2 if size == "M8" else 1) + ["washer", "nut"]:
            if piece == "lug":
                cid, od = (("C03", P["AWG2_OD"]), ("C10", P["AWG2_OD"]))[len(stud_end.get(sid, {}).get("out", []))] \
                    if size == "M8" else ("C16", P["AWG4_OD"])
                stud_end.setdefault(sid, {}).setdefault("out", []).append((cid, od, z))
                z -= 2.6
                continue
            p_ = washer(size, P) if piece == "washer" else nut(size, P)
            th = P["WASHER"][size][2] if piece == "washer" else P["NUT"][size][1]
            p_.translate(V(smx, smy, z - th))
            hw.append(p_)
            z -= th
        z = zp + bt + 1.0                            # the inner end, on from the panel's back: nut, washer, the pigtail's lug, washer, nut
        for piece in ("nut", "washer", "lug", "washer", "nut"):
            if piece == "lug":
                stud_end.setdefault(sid, {})["in"] = z
                z += 2.6
                continue
            p_ = nut(size, P) if piece == "nut" else washer(size, P)
            p_.translate(V(smx, smy, z))
            hw.append(p_)
            z += P["NUT"][size][1] if piece == "nut" else P["WASHER"][size][2]
        layers = [(matrix(F, st), "nickel"), (matrix(F, orng), "seal"), (matrix(F, Part.makeCompound(hw)), "zinc")]
        box.add(sid, nm + " (D-765)", None, None, layers=layers, what="a 125 A power stud through the flange, its nuts and washers",
                source="00-CAR SP-8328 (M8 x 1.25 +, M10 x 1.50; washer, two nuts and an O-ring each)", on="beside")

    # ---- the pigtail: the boot off the receptacle's wire seal, the sleeved bundle to the grommet's boot (D-768, D-776)
    r = P["PIGTAIL_D"] / 2
    be = rec_back + 34.0
    rboot = boot((rec_back - 1.0, open_cy, fl_mid), (1, 0, 0), (0, 1, 0), 118.0, 66.0, 10.0, (be, open_cy, fl_mid), r + 1.0)
    gend = (sx, yw + 24.0, zs)
    pig = sweep([(be - 1.0, open_cy, fl_mid), (be + 30.0, open_cy, fl_mid), (xe - 30.0, yw + 46.0, zs), (sx, yw + 46.0, zs),
                 (gend[0], gend[1] - 1.0, gend[2])], r, bend=40.0)
    box.add("FRB-PIGTAIL", "the FRB's pigtail - about 100 conductors in a braided sleeve, its boots at both ends (D-768, D-776)",
            None, None, layers=[(pig, "sleeve"), (rboot, "shrink")], what="the box's wires out to the receptacle",
            source="a choice - its length confirm (R11)", on="PIGTAIL-GROMMET")
    outside = ["FRB-PIGTAIL", "PIGTAIL-GROMMET", "DRB-RECEPTACLE", "DRB-PLUG", "DRBM-3A", "DRB-BRACKET", "BRACKET-FIXINGS",
               "FEED-STUD", "GND-BAR"]

    # ---- the pigtail's feed and ground: from their lugs under the board, out of the grommet with the bundle, on round
    #      under it to the studs' inner ends, each on an M8 / M10 ring lug (D-775, D-776)
    zlow = fl_mid - P["FLANGE_H"] / 2 - 18.0
    for ref, sid, what, colour, od, size in (("J4", "FEED-STUD", "2 AWG feed", "wire-red", P["AWG2_OD"], "M8"),
                                             ("J5", "GND-BAR", "4 AWG ground", "wire-black", P["AWG4_OD"], "M10")):
        smx, smy, _ = studs_m[sid]
        zlug = stud_end[sid]["in"]
        lug, shrink, tip = ring_lug(dm_r(size), 8.5 if size == "M10" else 7.5, 2.6, od + 2.6, 22.0)
        lug, shrink = matrix(F, orient(lug, (smx, smy, zlug), (0, 0, 1), (1, 0, 0))), \
            matrix(F, orient(shrink, (smx, smy, zlug), (0, 0, 1), (1, 0, 0)))
        lx, ly, lz = fpt(smx + tip[0], smy, zlug + tip[2])
        sx0, sy0, sz0, sr = leads[ref]["start"]
        k = 1.0 if ref == "J4" else -1.0
        path = [(sx0, sy0, sz0), (sx0, yw - wt - 1.0, sz0), (sx0, yw + 20.0, sz0), (sx0, yw + 34.0, zlow + 25.0 * k + 25.0),
                (xe - 60.0, yw + 30.0, zlow + 8.0 * k), (lx + 60.0, ly - 30.0, zlow + 8.0 * k), (lx, ly - 30.0, zlow + 8.0 * k),
                (lx, ly - 30.0, lz), (lx, ly + 1.0, lz)]
        cable = sweep(path, od / 2.0, bend=22.0)
        box.add("%s-CABLE" % ref, "the pigtail's %s, %s's lug to the %s stud on its ring lug (D-775, D-776)" % (what, ref, sid.split("-")[0].lower()),
                None, None, layers=[(cable, colour), (lug, "tin"), (shrink, "shrink-red" if ref == "J4" else "shrink")],
                what="under the board to the grommet, out with the pigtail and round under it to the bracket",
                source="a choice - its route confirm (R11)", on="beside")
        outside.append("%s-CABLE" % ref)

    # ---- the harness at the plug and the studs, drawn on for HARNESS_STUB and left to the harness (D-727): the Drop leg's
    #      bundle off the plug's wire seal, C03 and C10 on the feed stud, C16 on the ground stud (D-765)
    hb = plug_back - 30.0
    hboot = boot((plug_back + 1.0, open_cy, fl_mid), (-1, 0, 0), (0, 1, 0), 118.0, 66.0, 10.0, (hb, open_cy, fl_mid), 17.0)
    hrun = sweep([(hb + 1.0, open_cy, fl_mid), (hb - 40.0, open_cy, fl_mid), (hb - 60.0, open_cy, fl_mid - P["HARNESS_STUB"] + 60.0)],
                 16.0, bend=40.0)
    box.add("HARNESS-AT-PLUG", "the harness at DP-FRB: the Drop leg's bundle off the plug, taped (drawn %d mm, D-727)" % P["HARNESS_STUB"],
            None, None, layers=[(hrun, "shrink"), (hboot, "shrink")], what="the harness side of the plug, the rest the harness's",
            source="a choice - the legs set aside until the harness is drawn whole (D-727)", on="DRB-PLUG")
    outside.append("HARNESS-AT-PLUG")
    hcab = []
    for sid, ends in stud_end.items():
        smx, smy, size = studs_m[sid]
        n_ = len(ends["out"])
        for i, (cid, od, z) in enumerate(ends["out"]):
            a_ = math.radians(0.0 if n_ == 1 else (-28.0 if i == 0 else 28.0))
            dv = (math.sin(a_), math.cos(a_), 0.0)  # TE's +y is the box's down: the barrel down, fanned when two share it
            lug, shrink, tip = ring_lug(dm_r(size), 8.5 if size == "M10" else 7.5, 2.4, od + 2.6, 22.0)
            lug = matrix(F, orient(lug, (smx, smy, z), (0, 0, -1), dv))
            shrink = matrix(F, orient(shrink, (smx, smy, z), (0, 0, -1), dv))
            ex, ey, ez = fpt(smx + dv[0] * tip[0], smy + dv[1] * tip[0], z - tip[2])
            colour = "wire-red" if cid in ("C03", "C10") else "wire-black"
            run = sweep([(ex, ey, ez + 1.0), (ex, ey + (ey - fpt(smx, smy, z)[1]) * 0.6, ez - 45.0),
                         (ex - 60.0 - 14.0 * i, ey, ez - 80.0)], od / 2.0, bend=25.0)
            hcab.append((cid, run, lug, shrink, colour))
    for cid, run, lug, shrink, colour in hcab:
        box.add("HARNESS-%s" % cid, "the harness's %s on its stud's outer end, its ring lug and boot (D-765)" % cid,
                None, None, layers=[(run, colour), (lug, "tin"), (shrink, "shrink-red" if colour == "wire-red" else "shrink")],
                what="the cable's lug on the stud; its run on is the harness's (D-727)",
                source="02-electrical cables %s (its gauge and colour); the lug P064 / P298" % cid, on="beside")
        outside.append("HARNESS-%s" % cid)

    # ---- the box's own fixings: the board's four M3 screws from below into the standoffs, the cover's four into the bosses,
    #      the tabs' M5 bolts and washers to the dash's frame
    fx = []
    for (hx, hy, _hd) in L.holes():
        qx, qy = bc(hx, hy)
        s_ = bolt("M3", 7.0, P, head="pan")
        s_.translate(V(qx, qy, 0.0))
        fx.append(s_)
    for (cx_, cy_) in corners:
        s_ = bolt("M3", 10.0, P, head="pan")
        s_.translate(V(cx_, cy_, bottom))
        fx.append(s_)
    for (tx, ty) in tab_holes:
        w_ = washer("M5", P)
        w_.translate(V(tx, ty, face_bot))
        s_ = bolt("M5", 14.0, P, head="pan")
        s_.rotate(V(0, 0, 0), V(1, 0, 0), 180)
        s_.translate(V(tx, ty, face_bot + P["WASHER"]["M5"][2]))
        fx += [w_, s_]
    box.add("BOX-FIXINGS", "the board's four M3 screws, the cover's four and the tabs' two M5 bolts to the dash's frame",
            Part.makeCompound(fx), "zinc", what="pan heads, the board's into M3 heat-set inserts in the plate's standoffs",
            source="a choice (Y131)", on="beside")

    # ---- what may touch: the outside parts run and meet together; inside, the wires lie among the parts under the board
    for i, a_ in enumerate(outside):
        for b_ in outside[i + 1:]:
            box.allow_touch(a_, b_)
    under = [p_["id"] for p_ in box.parts if p_["shape"].BoundBox.ZMin < 0 and p_["id"] not in outside]
    for a_ in ("PIGTAIL-INSIDE", "LINKS", "J4-CABLE", "J5-CABLE", "SOLDER-JOINTS", "BOX-FIXINGS"):
        for b_ in under + ["PIGTAIL-GROMMET", "FRB-PIGTAIL"]:
            if a_ != b_:
                box.allow_touch(a_, b_)
    for a_, b_ in (("J5-CABLE", "J4-REDCUBE"), ("J5-CABLE", "J4-LUG"), ("J5-LUG", "J4-REDCUBE"), ("J5-LUG", "J4-LUG"),
                   ("J4-CABLE", "J5-LUG"), ("J4-CABLE", "J5-REDCUBE")):
        box.allow_touch(a_, b_)
    for p_ in box.parts:                             # the face's inlay spans the face; the screws stand in every part's box
        box.allow_touch("FACE-LABELS", p_["id"])
        box.allow_touch("SOLDER-JOINTS", p_["id"])
    box.note("the box %.0f x %.0f x %.0f mm, the relays %.1f mm proud of the face; the plug's bracket %.0f mm inboard (Y129, D-768)"
             % (BX, BY, d["box_z"], d["relay_top"], P["PIGTAIL_LEN"]))
    box.note("the board is kicad-cli's (frb-board.kicad_pcb, board only, with its copper, mask and silkscreen); its parts "
             "are their KiCad models; the DRBM-3A is TE's DRBF-1A drawn on to SP-8327's 181.05 for its studs")
    return B.run(box, B.out_dir_from_argv())


# ================================================================================== the parts ==
def dm_r(size):
    """A ring lug's hole for a stud: its radius, 0.25 over the thread's."""
    return float(size[1:]) / 2.0 + 0.25


def wire_od(P, cav, size):
    """A pigtail wire's outside: its cavity's gauge, else its pad's contact size's largest wire."""
    awg = ((cav or {}).get("awg") or "").strip() or {"16": "16", "12": "12", "8": "8"}.get(size, "16")
    return P["WIRE_OD"].get(awg, P["WIRE_OD"]["16"])


def relay_parts(box, P, ref, label, cx, cy, rot, T):
    """The Durakool DZ82AB-5-PCB socket (SP-8319) and the Song Chuan 871 in it (S-499), turned as the face turns them."""
    turned = rot == 90
    sw, sd = (P["SOCKET_D"], P["SOCKET_W"]) if turned else (P["SOCKET_W"], P["SOCKET_D"])
    base = soften(B.cuboid(cx, cy, T, sw, sd, 2.0), 1.0)
    body = soften(B.cuboid(cx, cy, T + 2.0, sw - 1.2, sd - 1.2, P["SOCKET_H"] - 2.0), 1.5)
    for k in (-1, 1):                                # the latch windows either side of the relay
        if turned:
            body = body.cut(B.cuboid(cx + k * (sw / 2 - 0.6), cy, T + 7.0, 1.6, 5.0, 5.5))
        else:
            body = body.cut(B.cuboid(cx, cy + k * (sd / 2 - 0.6), T + 7.0, 5.0, 1.6, 5.5))
    box.add("%s-SOCKET" % ref, "%s's socket - Durakool DZ82AB-5-PCB (P292)" % ref, base.fuse(body), "black",
            what="the relay's PCB socket, its five pins through the board", source="00-CAR SP-8318, SP-8319")
    rw, rd = (P["RELAY_D"], P["RELAY_W"]) if turned else (P["RELAY_W"], P["RELAY_D"])
    z0 = T + P["SOCKET_H"]
    cover = soften(B.cuboid(cx, cy, z0, rw, rd, P["RELAY_H"]), 1.0, 0.8)
    cover = cover.cut(B.cuboid(cx, cy, z0 + 3.0, rw + 1.0, rd + 1.0, 0.3).cut(B.cuboid(cx, cy, z0 + 2.9, rw - 0.4, rd - 0.4, 0.6)))
    ztop = z0 + P["RELAY_H"]
    turn = 90.0 if turned else 0.0
    prints = []
    for txt, h, off in ((ref, 3.6, 4.6), ("SONG CHUAN", 1.5, 0.2), ("871-1C-C-D1", 1.5, -2.2), ("12 VDC", 1.5, -4.6)):
        ox, oy = (-off, 0.0) if turned else (0.0, off)
        t = text_solid(txt, cx + ox, cy + oy, ztop + 0.05, h, 0.06, turn)
        if t is not None:
            prints.append(t)
    box.add(ref, "%s - %s (Song Chuan 871-1C-C-D1, P003)" % (ref, label), None, None,
            layers=[(cover, "relay"), (Part.makeCompound(prints), "white")], what="the relay, plugged in from above",
            source="00-CAR S-499 (23 x 15.5 x 25.4); its print the maker's, its code ours", on="%s-SOCKET" % ref)


def holder(kind, cx, cy, rot, T, hh):
    """A Keystone 3557-2 (ATO) or 3555-2 (MAXI) through-hole holder: (shape, its pins' offsets, pad, pin)."""
    if kind == "ato":
        w, t = 19.8, 6.8
        pins = [(sx_ * 6.75, sy_ * 1.7) for sx_ in (-1, 1) for sy_ in (-1, 1)]
        pad, pin = 2.6, 1.0
    else:
        w, t = 35.8, 11.0
        pins = [(x_, 0.0) for x_ in (-14.75, -6.35, 6.35, 14.75)]
        pad, pin = 6.0, 2.0
    turned = rot == 90
    fw, fd = (t, w) if turned else (w, t)
    body = soften(B.cuboid(cx, cy, T, fw, fd, hh), 1.0, 0.5)
    slot = {"ato": (1.0, 4.6), "maxi": (1.8, 9.0)}[kind]
    for k in (-1, 1):                                # the two blade slots, and the clips' windows down the sides
        off = k * (w / 2 - (4.5 if kind == "ato" else 7.0))
        if turned:
            body = body.cut(B.cuboid(cx, cy + off, T + hh - 5.0, slot[1], slot[0], 6.0))
        else:
            body = body.cut(B.cuboid(cx + off, cy, T + hh - 5.0, slot[0], slot[1], 6.0))
    if turned:
        pins = [(-y_, x_) for x_, y_ in pins]
    return body, pins, pad, pin


def fuse_layers(kind, P, cx, cy, z0, top, rot, rating, colour):
    """A blade fuse standing in its holder: its clear coloured body with the grip, its blades and element showing
    through, the test points in the top and the rating moulded in it - [(shape, colour)]."""
    w, t = {"mini": (P["MINI_W"], P["MINI_T"]), "ato": (P["ATO_W"], P["ATO_T"]), "maxi": (P["MAXI_W"], P["MAXI_T"])}[kind]
    head = {"mini": 3.0, "ato": 4.0, "maxi": 7.0}[kind]
    turned = rot == 90

    def blk(x, y, z, a, b, h):                      # a block along the fuse's width (x as drawn, turned with it)
        return B.cuboid(cx + (y if turned else x), cy + (x if turned else y), z, b if turned else a, a if turned else b, h)
    h = top - z0
    body = soften(blk(0, 0, z0, w - 0.6, t, h - head), 0.6)
    grip = soften(blk(0, 0, top - head, w, t + 0.6, head), 0.8, 0.5)
    tp = {"mini": (1.2, 1.0), "ato": (1.6, 1.4), "maxi": (3.0, 2.5)}[kind]
    tpx = w / 2 - {"mini": 2.2, "ato": 3.6, "maxi": 6.0}[kind]
    for k in (-1, 1):
        grip = grip.cut(blk(k * tpx, 0, top - 1.2, tp[0], tp[1], 2.0))
    txt = text_solid(rating, cx, cy, top + 0.01, {"mini": 2.4, "ato": 3.0, "maxi": 5.0}[kind], 0.3, 90.0 if turned else 0.0)
    if txt is not None:
        grip = grip.cut(txt)
    bw, bt_ = {"mini": (2.8, 0.64), "ato": (6.3, 0.8), "maxi": (8.0, 1.2)}[kind]
    blades = []
    for k in (-1, 1):                                # the blades, down into the holder and up inside the body to the tips
        blades.append(blk(k * tpx, 0, z0 - 6.0, bw, bt_, h - 1.3 + 6.0))
    element = blk(0, 0, top - head - 1.6, 2 * tpx - bw + 0.2, 0.3, 0.6)
    clear = {"mini": colour, "ato": colour, "maxi": "amber-clear"}[kind]
    return [(body.fuse(grip), clear), (Part.makeCompound(blades + [element]), "tin")]


def terminal(box, P, ref, cx, cy, T):
    """A Würth 7461097 REDCUBE pressed into the board's underside (SP-8344), its 16 pins through it; the pigtail's lug
    on an M6 bolt under it, its barrel toward the grommet (D-775, D-776); at J4 the feed links' two lugs stacked under
    the pigtail's (D-782). Returns where the cable starts and the links' lugs sit."""
    rc, rh = P["REDCUBE"], P["REDCUBE_H"]
    body = B.cuboid(cx, cy, -rh, rc, rc, rh)
    try:
        body = body.makeChamfer(0.5, [e for e in body.Edges if abs(e.BoundBox.ZMin + rh) < 1e-6 and abs(e.BoundBox.ZMax + rh) < 1e-6])
    except Exception:  # noqa: BLE001
        pass
    body = body.cut(Part.makeCylinder(2.5, rh - 0.5, V(cx, cy, -rh - 0.5)))
    pins = [B.cuboid(cx + i * 2.54, cy + j * 2.54, -0.01, 0.8, 0.8, T + 1.9) for i in (-1.5, -0.5, 0.5, 1.5) for j in (-1.5, -0.5, 0.5, 1.5)]
    box.add("%s-REDCUBE" % ref, "%s - Würth 7461097 REDCUBE M6 press-fit terminal (P303)" % ref, None, None,
            layers=[(body, "tin"), (Part.makeCompound(pins), "tin")],
            what="the board's %s terminal, pressed in from below, its pins through the board" % ("feed" if ref == "J4" else "ground"),
            source="00-CAR SP-8344 (10 x 10, 10.5 tall, 16 pins at 2.54)", on="plate")
    awg_d = P["AWG2_OD"] if ref == "J4" else P["AWG4_OD"]
    zl = -rh - 2.5
    lug, shrink, tip = ring_lug(3.25, P["LUG_PALM_R"], 2.5, awg_d + 2.4, 18.0)
    lug = orient(lug, (cx, cy, zl), (0, 0, 1), (0, 1, 0))
    shrink = orient(shrink, (cx, cy, zl), (0, 0, 1), (0, 1, 0))
    links = 2 if ref == "J4" else 0
    zb = zl - 1.2 * links
    stack = []
    w_ = washer("M6", P)
    w_.translate(V(cx, cy, zb - P["WASHER"]["M6"][2]))
    b_ = bolt("M6", 12.0, P)
    b_.translate(V(cx, cy, zb - P["WASHER"]["M6"][2]))
    stack += [w_, b_]
    box.add("%s-LUG" % ref, "%s - the pigtail's %s, its M6 lug, washer and bolt (P304)" % (ref, "2 AWG feed" if ref == "J4" else "4 AWG ground"),
            None, None, layers=[(lug, "tin"), (shrink, "shrink-red" if ref == "J4" else "shrink"), (Part.makeCompound(stack), "zinc")],
            what="the lug bolted on from below, its barrel toward the forward wall's grommet",
            source="P304 - the lug a class figure", on="%s-REDCUBE" % ref)
    zc = zl + tip[2]
    return {"start": (cx, cy + tip[0] - 1.0, zc, awg_d / 2), "xy": (cx, cy), "link_z": [zl - 1.2, zl - 2.4]}


def board_glb(box, bc):
    """The board as KiCad draws it (kicad-cli pcb export glb, board only, with tracks, pads, zones, silkscreen and mask),
    re-packed into the item frame (export_glb.repack_kicad) and placed by the board's frame: KiCad's x from the board's
    inboard edge, its y from the forward edge (the glb's -y)."""
    G = B.G
    cli = os.environ.get("KICAD_CLI", "/opt/homebrew/bin/kicad-cli")
    if not os.path.exists(PCB) or not os.path.exists(cli):
        print("the board's glb not built: %s" % ("no kicad-cli" if os.path.exists(PCB) else "no board"))
        return
    tmp = tempfile.mkdtemp(prefix="frb-board-")
    raw = os.path.join(tmp, "raw.glb")
    r = subprocess.run([cli, "pcb", "export", "glb", "--board-only", "--include-tracks", "--include-pads", "--include-zones",
                        "--include-silkscreen", "--include-soldermask", "-f", "-o", raw, PCB], capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(raw):
        print("kicad-cli failed on the board: %s" % (r.stderr or r.stdout)[-300:])
        return
    first = G.repack_kicad(raw, os.path.join(tmp, "a.glb"), "FRB-BOARD")
    (x0, y0, z0), (x1, y1, z1) = first["bbox"]
    cxr, cyr = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    out = os.path.join(tmp, "board.glb")
    G.repack_kicad(raw, out, "FRB-BOARD", offset=(-cxr, -cyr, -z0))
    bx, by = bc(cxr, -cyr)                           # the glb's y is -KiCad's
    sx, sy = (x1 - x0) / 2.0, (y1 - y0) / 2.0
    box.glb_item("BOARD", "the FRB board - 4 layers, 2 oz outside, its copper, mask and silkscreen (Y130, D-781 to D-784)", out,
                 (bx - sx, by - sy, z0), (bx + sx, by + sy, z1),
                 what="the assembled board's laminate as KiCad draws it; its parts are their own items",
                 source="kicad-cli pcb export glb of cad/frb-board/frb-board.kicad_pcb (board only)", on="plate")
    box.glb_skip.add("case:board")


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
