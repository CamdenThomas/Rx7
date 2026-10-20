"""cur_symbols.py - the CUR's symbols, drawn once (Y113; D-713, D-721, D-762): the shapes left clear in each painted cap
and knob and lit from behind - the winks' faces each winking its own eye, the hazard's double triangle, the hatch lifted
on the car, the fuel pump, the door mirror (on the joystick's knob, horizontal), the screen knob's bulb. Each is drawn as
smooth strokes of one width with round joints and ends, so it reads at a glance and etches clean.

FreeCAD's Part only (run inside freecadcmd): cur_assembly.py extrudes them into the caps; `artwork()` writes
control-unit-remote/diagrams/cur-symbols.svg, the etch artwork at 1:1 in mm with a 10x preview beside it.

Owns no fact of the record. Every icon is designed in units about 2 tall - u right, v up, seen from the driver - scaled by
its size s (mm, the design box's height) and centred on its own outline; the stroke is STROKE * s.
"""
import Part
from FreeCAD import Vector as V

STROKE = 0.085           # the line width, a fraction of the symbol's height


def _p(u, v, k):
    return V(u * k, v * k, 0)


def _seg(a, b, k):
    return ("seg", _p(*a, k), _p(*b, k))


def _arc(a, m, b, k):
    return ("arc", _p(*a, k), _p(*m, k), _p(*b, k))


def _disc(c, r):
    return Part.Face(Part.Wire(Part.makeCircle(r, c)))


def _band(e, w):
    """One edge of a stroke as a band of width w: a rectangle along a segment, an annular sector along an arc."""
    h = w / 2
    if e[0] == "seg":
        a, b = e[1], e[2]
        d = b - a
        n = V(-d.y, d.x, 0).normalize() * h
        return Part.Face(Part.makePolygon([a + n, b + n, b - n, a - n, a + n]))
    a, m, b = e[1], e[2], e[3]
    c = Part.Circle(a, m, b).Center
    r = (a - c).Length

    def at(q, rr):
        return c + (q - c) * (rr / r)
    outer = Part.Arc(at(a, r + h), at(m, r + h), at(b, r + h)).toShape()
    inner = Part.Arc(at(b, r - h), at(m, r - h), at(a, r - h)).toShape()
    return Part.Face(Part.Wire([outer, Part.makeLine(at(b, r + h), at(b, r - h)), inner,
                                Part.makeLine(at(a, r - h), at(a, r + h))]))


def _stroke(edges, w):
    """A line of width w along the edges, every end and joint round."""
    parts = []
    for e in edges:
        parts += [_band(e, w), _disc(e[1], w / 2), _disc(e[-1], w / 2)]
    return _union(parts)


def _poly_stroke(pts, w, k, closed=False):
    pts = list(pts) + ([pts[0]] if closed else [])
    return _stroke([_seg(a, b, k) for a, b in zip(pts, pts[1:])], w)


def _ring(c, r, w, k):
    return _disc(_p(*c, k), r * k + w / 2).cut(_disc(_p(*c, k), r * k - w / 2))


def _dot(c, r, k):
    return Part.Face(Part.Wire(Part.makeCircle(r * k, _p(*c, k))))


def _fill(pts, k):
    return Part.Face(Part.makePolygon([_p(*q, k) for q in pts] + [_p(*pts[0], k)]))


def _union(faces):
    out = faces[0]
    for f in faces[1:]:
        out = out.fuse(f)
    return out.removeSplitter()


# --------------------------------------------------------------------------------------- the icons --
def wink(side, k, w):
    """A round face winking its `side` eye (left or right, as the driver sees it): the head, the open eye a dot, the
    winking eye a closed arc, a smile."""
    s = -1 if side == "left" else 1
    head = _ring((0, 0), 0.92, w, k)
    open_eye = _dot((-s * 0.34, 0.2), 0.13, k)
    shut = _stroke([_arc((s * 0.15, 0.17), (s * 0.34, 0.31), (s * 0.53, 0.17), k)], w)
    smile = _stroke([_arc((-0.46, -0.2), (0.0, -0.52), (0.46, -0.2), k)], w)
    return _union([head, open_eye, shut, smile])


def hazard(k, w):
    """ISO 7000-0246: two triangles, one in the other."""
    outer = [(0, 0.95), (-1.1, -0.86), (1.1, -0.86)]
    cz = sum(q[1] for q in outer) / 3
    inner = [(q[0] * 0.46, cz + (q[1] - cz) * 0.46) for q in outer]
    return _union([_poly_stroke(outer, w, k, True), _poly_stroke(inner, w, k, True)])


def hatch(k, w):
    """The car in profile, nose left - one low outline, the screen raked to the roof - its glass hatch lifted on its
    hinge at the roof's end, an arrow up beside it."""
    nose = [(-1.2, -0.3), (-1.52, -0.3), (-1.6, -0.14), (-1.5, -0.02), (-0.62, 0.1), (-0.18, 0.44), (0.16, 0.46)]
    tail = [(0.92, -0.3), (1.0, -0.3), (1.0, 0.0), (0.82, 0.1)]
    lines = [_poly_stroke(nose, w, k), _poly_stroke(tail, w, k), _poly_stroke([(-0.6, -0.3), (0.32, -0.3)], w, k),
             _stroke([_arc((-1.2, -0.3), (-0.9, 0.0), (-0.6, -0.3), k)], w),
             _stroke([_arc((0.32, -0.3), (0.62, 0.0), (0.92, -0.3), k)], w),
             _poly_stroke([(0.16, 0.46), (0.98, 0.92)], w, k),                                   # the hatch, lifted
             _poly_stroke([(1.34, -0.02), (1.34, 0.6)], w, k),                                   # the arrow up
             _fill([(1.14, 0.56), (1.54, 0.56), (1.34, 0.9)], k)]
    wheels = [_dot((-0.9, -0.3), 0.14, k), _dot((0.62, -0.3), 0.14, k)]
    return _union(lines + wheels)


def fuel(k, w):
    """ISO 7000-0245: the pump, its window, its base; the hose out of its side to the nozzle hung up beside it."""
    pump = _poly_stroke([(-0.95, -0.82), (-0.95, 0.86), (0.22, 0.86), (0.22, -0.82)], w, k, True)
    window = _fill([(-0.72, 0.36), (-0.01, 0.36), (-0.01, 0.64), (-0.72, 0.64)], k)
    base = _fill([(-1.12, -0.98), (0.4, -0.98), (0.4, -0.82), (-1.12, -0.82)], k)
    hose = _stroke([_seg((0.22, -0.14), (0.5, -0.14), k), _arc((0.5, -0.14), (0.6, -0.04), (0.64, 0.08), k),
                    _seg((0.64, 0.08), (0.64, 0.56), k)], w)
    nozzle = _poly_stroke([(0.64, 0.56), (0.44, 0.78)], w, k)
    return _union([pump, window, base, hose, nozzle])


def mirror(k, w):
    """The door mirror seen from behind, horizontal: its head wider than tall, the outer corners round, the inner edge
    raked to the arm, the arm to the door."""
    head = _stroke([_seg((-0.42, 0.55), (0.7, 0.55), k), _arc((0.7, 0.55), (0.93, 0.46), (1.02, 0.23), k),
                    _seg((1.02, 0.23), (1.02, -0.2), k), _arc((1.02, -0.2), (0.92, -0.45), (0.66, -0.55), k),
                    _seg((0.66, -0.55), (-0.26, -0.55), k), _seg((-0.26, -0.55), (-0.42, 0.55), k)], w)
    arm = _poly_stroke([(-0.34, 0.0), (-0.8, 0.0)], w, k)
    door = _poly_stroke([(-0.8, -0.5), (-0.8, 0.5)], w, k)
    return _union([head, arm, door])


def bulb(k, w):
    """The screen knob's bulb, drawn round (D-721): the glass, its neck, the base's band and its tip."""
    glass = _stroke([_arc((-0.4, -0.12), (0.0, 0.92), (0.4, -0.12), k), _seg((0.4, -0.12), (0.22, -0.36), k),
                     _seg((-0.4, -0.12), (-0.22, -0.36), k)], w)
    band = _poly_stroke([(-0.24, -0.63), (0.24, -0.63)], w, k)
    tip = _poly_stroke([(-0.1, -0.9), (0.1, -0.9)], w, k)
    return _union([glass, band, tip])


ICONS = {"wink left": lambda k, w: wink("left", k, w), "wink right": lambda k, w: wink("right", k, w), "hazard": hazard,
         "hatch": hatch, "fuel": fuel, "mirror": mirror, "bulb": bulb}


def face2d(kind, s):
    """The icon as a flat face in XY (mm), centred on the origin, s its height."""
    k = s / 2.0
    f = ICONS[kind](k, STROKE * s)
    bb = f.BoundBox
    f.translate(V(-(bb.XMin + bb.XMax) / 2, -(bb.YMin + bb.YMax) / 2, 0))   # centred on its own outline
    return f


def solid(kind, cx, cz, s, y0, y1):
    """The icon as a solid in the unit's frame (cur_assembly: X across, Y back, Z up), centred at (cx, cz), from y0 to y1."""
    f = face2d(kind, s)
    f.rotate(V(0, 0, 0), V(1, 0, 0), 90)            # (u, v, 0) -> (u, 0, v)
    f.translate(V(cx, y0, cz))
    return f.extrude(V(0, y1 - y0, 0))


def artwork(path, sizes):
    """The etch artwork: every icon at 1:1 (mm) in a row, then the same at 10x for looking at, as filled SVG paths."""
    def paths(shape, ox, oy, scale):
        out = []
        for face in shape.Faces:
            d = []
            for wire in face.Wires:
                pts = wire.discretize(Deflection=0.005)
                d.append("M " + " L ".join("%.3f %.3f" % (ox + p.x * scale, oy - p.y * scale) for p in pts) + " Z")
            out.append('<path d="%s"/>' % " ".join(d))
        return out
    row, big = [], []
    x = 6.0
    for kind, s in sizes:
        f = face2d(kind, s)
        bb = f.BoundBox
        row += paths(f, x - bb.XMin, 8.0, 1.0)
        big += paths(f, 10 * (x - bb.XMin), 60.0 + 10 * 6.0, 10.0)
        big.append('<text x="%.1f" y="%.1f" font-family="sans-serif" font-size="3.5" fill="#555">%s (%s mm)</text>'
                   % (10 * x, 60.0 + 10 * 6.0 + 10 * s / 2 + 8, kind, s))
        x += bb.XLength + 6.0
    w = max(10 * x, 200)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%.0fmm" height="%.0fmm" viewBox="0 0 %.0f %.0f">' % (w, 160, w, 160),
           '<title>CUR symbols - etch artwork 1:1 (top), 10x (below)</title>', '<rect width="100%" height="100%" fill="white"/>',
           '<text x="6" y="3" font-family="sans-serif" font-size="2.2" fill="#555">1:1, mm - the clear left in the paint (D-713)</text>',
           '<g fill="black" fill-rule="evenodd">'] + row + ['</g>', '<g fill="black" fill-rule="evenodd" stroke="black" '
           'stroke-width="0.2">'] + big + ['</g>', '</svg>']
    with open(path, "w") as fh:
        fh.write("\n".join(svg) + "\n")
