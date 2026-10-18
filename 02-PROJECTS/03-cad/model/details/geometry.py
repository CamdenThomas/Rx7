"""details/geometry.py - the placeholders' solids (FreeCAD only), built in the car's frame.

build(P) -> {part id: [(node name, shape, colour)]}; P is details/params.py's, P._items the placeholders.
Each sits at its slot along its parent box's longest axis, sized from the box's two shorter sides.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import partlib as L  # noqa: E402
from details.params import COLOUR  # noqa: E402

CAR_FRAME = True


def build(P):
    out = {}
    for it in P._items:
        c, ax, r, t, ln, cross = it["c"], it["ax"], it["r"], it["t"], it["ln"], it["cross"]
        d = [0.0, 0.0, 0.0]
        d[ax] = 1.0
        p0 = tuple(c[i] - d[i] * t / 2 for i in range(3))
        p1 = tuple(c[i] + d[i] * t / 2 for i in range(3))
        k = it["kind"]
        if k == "ring":
            sh = L.rod(p0, p1, r).cut(L.rod(tuple(c[i] - d[i] * t for i in range(3)), tuple(c[i] + d[i] * t for i in range(3)), 0.6 * r))
        elif k == "rod":
            hl = min(0.12 * ln, 4 * r)
            sh = L.rod(tuple(c[i] - d[i] * hl for i in range(3)), tuple(c[i] + d[i] * hl for i in range(3)), max(1.5, min(0.05 * cross, r / 3)))
        elif k == "coil":
            sh = L.coil(p0, tuple(c[i] + d[i] * max(t, min(0.1 * ln, 3 * r)) for i in range(3)), max(4.0, 0.4 * r), max(1.0, 0.06 * r), 4, seg=6, balls=False)
        elif k == "ball":
            sh = L.ball(tuple(c), max(2.5, min(0.15 * cross, r)))
        else:
            sh = L.rod(p0, p1, 0.8 * r)
        out[it["id"]] = [("part:" + it["id"], sh, COLOUR[k])]
    return out
