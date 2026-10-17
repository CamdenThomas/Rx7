"""lighting/geometry.py - the lamps' solids, built in the car's frame (FreeCAD only).

build(P) -> {part id: [(node name, shape, colour)]}; P is lighting/params.py's. CAR_FRAME. Boxes and discs.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import partlib as L  # noqa: E402

CAR_FRAME = True


def build(P):
    out = {}
    fy, z, w, h = P.v("hl_face_y"), P.v("hl_z"), P.v("hl_w"), P.v("hl_h")
    for sd, s in (("L", -1), ("R", 1)):
        x = s * P.v("hl_x")
        unit = L.beam((x, fy - 200, z), (x, fy - 10, z), w, h).cut(L.rod((x, fy - 30, z), (x, fy + 5, z), P.v("lamp_d") / 2 + 4))
        lamp = L.rod((x, fy - 40, z), (x, fy - 8, z), P.v("lamp_d") / 2)
        out["PT589-" + sd] = [("part:PT589-" + sd, unit, "tyre"), ("part:PT589-%s#lamp" % sd, lamp, "skin")]
        out["PT587-" + sd] = [("part:PT587-" + sd, L.beam((x, fy - 210, z + h / 2 + 3), (x, fy, z + h / 2 + 3), w + 10, 6), "skin")]
        out["PT590-" + sd] = [("part:PT590-" + sd, L.rod((x - s * 40, fy - 300, z - 140), (x - s * 40, fy - 200, z - 140), 35), "rail")]
        cx = s * P.v("comb_x")
        cy = P.v("front_oh") - 40
        out["PT595-" + sd] = [("part:PT595-" + sd, L.beam((cx, cy - 50, P.v("comb_z")), (cx, cy + 10, P.v("comb_z")), 150, 60), "nut")]
    ly = -2420.0 - P.v("rear_oh") + 60
    out["PT605"] = [("part:PT605", L.beam((0, ly - 20, P.v("lic_z")), (0, ly + 40, P.v("lic_z")), 160, 35), "nut")]
    return out
