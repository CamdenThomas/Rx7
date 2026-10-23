"""cad_shapes.py - the shapes the boxes' CAD scripts share (the FRB's frb_box.py, the Power Box's pwr_box.py): flat text,
vendor models moved into place, rigid maps, rounded blocks, swept wires and bundles with bent corners, moulded boots,
nuts, washers, bolts and ring lugs. Run under FreeCAD's interpreter, imported by a box script after box_cad.

Owns no fact of the record. NUT and WASHER are ISO 4032 / ISO 7089 figures (a standard's, not a part's): across flats and
height; outside, inside and thickness, mm.
"""
import math

import box_cad as B

import Part
from FreeCAD import Vector as V
import FreeCAD

FONT_DIR, FONT = "/System/Library/Fonts/Supplemental/", "Arial Bold.ttf"
NUT = {"M3": (5.5, 2.4), "M5": (8.0, 4.0), "M6": (10.0, 5.0), "M8": (13.0, 6.5), "M10": (16.0, 8.0)}
WASHER = {"M3": (7.0, 3.2, 0.5), "M5": (10.0, 5.3, 1.0), "M6": (12.0, 6.4, 1.6), "M8": (16.0, 8.4, 1.6), "M10": (20.0, 10.5, 2.0)}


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


def nut(size):
    af, h = NUT[size]
    d = float(size[1:])
    n = hex_prism(af, h).cut(Part.makeCylinder(d / 2.0, h + 2, V(0, 0, -1)))
    try:
        n = n.common(Part.makeCone(af * 0.62 + h, af * 0.62, h, V(0, 0, 0)).common(
            Part.makeCone(af * 0.62, af * 0.62 + h, h, V(0, 0, 0))))   # both faces chamfered, as a nut is
    except Exception:  # noqa: BLE001
        pass
    return n


def washer(size):
    od, idd, t = WASHER[size]
    return Part.makeCylinder(od / 2.0, t).cut(Part.makeCylinder(idd / 2.0, t + 2, V(0, 0, -1)))


def bolt(size, length, head="hex"):
    """A bolt about the z axis, its head under z 0 and its shank up from 0."""
    d = float(size[1:])
    if head == "hex":
        af, _ = NUT[size]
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


# a heavy conductor's ring lug by its gauge: (palm radius, palm thickness, barrel outside, barrel length) - class figures
LUG = {"1/0": (9.0, 2.4, 13.5, 20.0), "2": (7.5, 2.0, 10.5, 18.0), "4": (6.5, 2.0, 8.5, 16.0), "6": (5.5, 1.6, 7.0, 14.0)}
POST = {"collar_r": 14.0, "collar_h": 10.0, "stud_r": 4.76, "out": 26.0, "locknut_r": 15.0, "locknut_h": 8.0,
        "boot_r": 18.0, "boot_h": 40.0}          # an insulated 3/8 pass-thru post (Littelfuse JBPT class) - estimates (D-801)


def booted_post(face, nrm, lateral, lugs, wall, inside, dims=None):
    """An insulated 3/8 through-wall post (D-801) at `face` (the wall's outer face), looking out along `nrm`: its collar
    outside, its locknut inside the wall (`wall` thick), its stud `inside` past the locknut; on the stud outside the ring lugs
    [(gauge, barrel direction in the face's plane)] stacked from the collar, a washer and a nut; a boot over the stack.
    Returns {"insulator", "stud", "lugs", "shrinks", "hardware", "boot", "inner": the stud's inner end, "tips": [(point,
    direction)] each lug's barrel end}. `dims` overrides POST's figures (a smaller post where a wall is short)."""
    n = V(*nrm)
    n.normalize()
    o = V(*face)
    loc = lambda s: orient(s, face, nrm, lateral)    # noqa: E731
    p = dict(POST, **(dims or {}))
    collar = Part.makeCylinder(p["collar_r"], p["collar_h"])
    locknut = Part.makeCylinder(p["locknut_r"], p["locknut_h"], V(0, 0, -wall - p["locknut_h"]))
    z_in = -wall - p["locknut_h"] - inside
    stud = Part.makeCylinder(p["stud_r"], p["collar_h"] + p["out"] - z_in, V(0, 0, z_in))
    out = {"insulator": loc(collar.fuse(locknut)), "stud": loc(stud), "lugs": [], "shrinks": [], "hardware": [], "tips": []}
    z = p["collar_h"]
    lat = V(*lateral)
    lat = lat - n * lat.dot(n)
    lat.normalize()
    side = n.cross(lat)
    for gauge, bdir in lugs:
        pr, t, bod, bl = LUG[gauge]
        lug, shrink, tip = ring_lug(5.0, pr, t, bod, bl)
        d = lat * bdir[0] + side * bdir[1]
        d.normalize()
        at = o + n * z
        out["lugs"].append(orient(lug, (at.x, at.y, at.z), nrm, (d.x, d.y, d.z)))
        out["shrinks"].append(orient(shrink, (at.x, at.y, at.z), nrm, (d.x, d.y, d.z)))
        e = at + d * tip[0] + n * tip[2]
        out["tips"].append(((e.x, e.y, e.z), (d.x, d.y, d.z)))
        z += t
    w_ = washer("M10")
    w_.translate(V(0, 0, z))
    n_ = nut("M10")
    n_.translate(V(0, 0, z + WASHER["M10"][2]))
    out["hardware"] = [loc(w_), loc(n_)]
    boot = Part.makeCylinder(p["boot_r"], p["boot_h"], V(0, 0, 1.0)).cut(Part.makeCylinder(p["boot_r"] - 2.0, p["boot_h"] - 2.0, V(0, 0, 0.5)))
    out["boot"] = loc(boot)
    e = o + n * z_in
    out["inner"] = (e.x, e.y, e.z)
    return out


# ========================================================================================= main ==
