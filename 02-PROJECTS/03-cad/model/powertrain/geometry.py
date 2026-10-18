"""powertrain/geometry.py - the 12A, the automatic and the exhaust, built in the car's frame (FreeCAD only).

build(P) -> {part id: [(node name, shape, colour)]}; P is powertrain/params.py's. CAR_FRAME. The housings
are the trochoid (x = e cos 3t + R cos t, its major axis turned vertical) grown by the housing wall; the
rest boxes, cylinders and bent pipes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import partlib as L  # noqa: E402
from powertrain.params import stack  # noqa: E402

CAR_FRAME = True


def _housing(P, y0, y1, grow, z):
    """The trochoid grown outward by `grow`, in the x-z plane at y0, extruded to y1 (y1 < y0)."""
    R, e = P.v("R"), P.v("e")
    pts = []
    n = 96
    for k in range(n):
        t = 2 * math.pi * k / n
        # the trochoid and its outward normal (from the derivative), major axis along z
        u = e * math.cos(3 * t) + R * math.cos(t)
        w = e * math.sin(3 * t) + R * math.sin(t)
        du = -3 * e * math.sin(3 * t) - R * math.sin(t)
        dw = 3 * e * math.cos(3 * t) + R * math.cos(t)
        ln = math.hypot(du, dw)
        nu, nw = dw / ln, -du / ln
        pts.append((w + nw * grow, y0, z + u + nu * grow))
    return L.plate(pts, y0 - y1, (0, -1, 0))


def build(P):
    st, out_y = stack(P)
    yb = {nm: (a, b) for nm, a, b in st}
    z = P.v("shaft_z")
    wall = P.v("wall")
    out = {}
    out["PT086"] = [("part:PT086", L.rod((0, yb["pulley"][0], z), (0, yb["pulley"][1], z), 80), "nut")]
    out["PT063"] = [("part:PT063", _housing(P, *yb["front housing"], wall - 10, z), "hub")]
    out["PT071"] = [("part:PT071", _housing(P, *yb["front cover"], wall - 25, z), "hub")]
    for pid, nm in (("PT061-front", "front rotor housing"), ("PT061-rear", "rear rotor housing")):
        h = _housing(P, yb[nm][0], yb[nm][1], wall, z).cut(_housing(P, yb[nm][0] + 1, yb[nm][1] - 1, 0.0, z))
        out[pid] = [("part:" + pid, h, "hub")]
    out["PT062"] = [("part:PT062", _housing(P, *yb["intermediate housing"], wall - 10, z), "hub")]
    out["PT064"] = [("part:PT064", _housing(P, *yb["rear housing"], wall - 10, z), "hub")]
    R, e = P.v("R"), P.v("e")
    pan_top = z - (R + e) - wall + 30
    pan = L.beam((0, yb["front housing"][0], pan_top - P.v("pan_depth") / 2), (0, yb["rear housing"][1], pan_top - P.v("pan_depth") / 2),
                 260, P.v("pan_depth"))
    out["PT077"] = [("part:PT077", pan, "rail")]
    ym = (yb["intermediate housing"][0] + yb["intermediate housing"][1]) / 2
    manifold = L.beam((-40, ym + 60, z + 160), (-40, ym - 60, z + 160), 150, 90)
    for yy in (yb["front rotor housing"][0] - 35, yb["rear rotor housing"][0] - 35):       # a runner to each rotor's port
        manifold = manifold.fuse(L.beam((-40, ym, z + 160), (-150, yy, z + 40), 45, 40))
    out["PT100"] = [("part:PT100", manifold, "hub")]
    out["PT136"] = [("part:PT136", L.beam((-40, ym + 70, z + 245), (-40, ym - 70, z + 245), 150, 90), "nut")]
    out["PT126"] = [("part:PT126", L.rod((-40, ym, z + 290), (-40, ym, z + 360), 190), "tyre")]
    ex = L.beam((175, yb["front rotor housing"][0], z - 40), (175, yb["rear rotor housing"][1], z - 40), 90, 120)
    out["PT101"] = [("part:PT101", ex, "steel")]
    # the accessories on the front cover, from the SA bay photo
    fy = yb["front cover"][0]
    out["PT021"] = [("part:PT021", L.rod((0, fy + 40, z + 150), (0, fy - 40, z + 150), 60).fuse(L.rod((0, fy + 40, z + 150), (0, fy + 55, z + 150), 68)), "hub")]
    out["PT025"] = [("part:PT025", L.rod((190, fy + 30, z + 70), (190, fy - 140, z + 70), 62).fuse(L.rod((190, fy + 30, z + 70), (190, fy + 50, z + 70), 40)), "steel")]
    out["PT014"] = [("part:PT014", L.rod((120, fy - 40, z + 120), (120, fy - 40, z + 250), 42), "tyre")]
    out["PT013"] = [("part:PT013", L.rod((-250, fy - 120, z + 200), (-250, fy - 120, z + 290), 30).fuse(L.rod((-250, fy - 200, z + 200), (-250, fy - 200, z + 290), 30)), "tyre")]
    out["PT003"] = [("part:PT003", L.rod((-140, fy - 40, z + 140), (-140, fy - 40, z + 250), 40), "skin")]
    ys = yb["rear housing"][1]
    out["PT026"] = [("part:PT026", L.rod((-170, ys + 60, z - 70), (-170, ys - 160, z - 70), 45), "steel")]
    out["PT149"] = [("part:PT149", L.rod((-180, fy + 30, z), (-180, fy - 110, z), 55), "steel")]
    out["PT002"] = [("part:PT002", L.beam((100, fy - 20, z + 60), (100, fy - 80, z + 60), 50, 50), "rail")]
    ry = P.v("rad_y")
    out["PT198"] = [("part:PT198", L.beam((-200, ry + 30, 290), (-200, ry + 55, 290), 300, 110), "hub")]
    # the belts: a loop round the eccentric shaft pulley and the pulleys it drives, at the pulleys' plane
    py = yb["pulley"][0] - 20
    def belt(pts):
        return L.rods(pts + [pts[0]], 6)
    out["PT005"] = [("part:PT005", belt([(0, py, z - 82), (82, py, z), (232, py, z + 70), (190, py, z + 112), (0, py, z + 218), (-82, py, z)]), "tyre")]
    out["PT151"] = [("part:PT151", belt([(-30, py - 12, z - 80), (-235, py - 12, z - 30), (-235, py - 12, z + 30), (-60, py - 12, z + 60)]), "tyre")]
    out["PT022"] = [("part:PT022", L.rod((0, fy - 30, z + 210), (0, fy - 80, z + 210), 32), "hub")]
    out["PT193"] = [("part:PT193", L.rod((0, fy + 60, z + 150), (0, fy + 120, z + 150), 55), "hub")]
    # the mounts
    C = P._C
    xm_y, xm_z = C.v("xm_y"), C.v("xm_top_z")
    for pid, sx in (("PT115", 1), ("PT116", -1)):
        out[pid] = [("part:" + pid, L.rod((sx * 260, xm_y, xm_z + 5), (sx * 260, xm_y, xm_z + 55), 35), "tyre")]
    br = None
    yfh = (yb["front housing"][0] + yb["front housing"][1]) / 2
    for sx in (1, -1):
        b = L.beam((sx * 150, yfh, z - 20), (sx * 260, xm_y, xm_z + 55), 40, 12, up=(0, 1, 0))
        br = b if br is None else br.fuse(b)
    out["PT114"] = [("part:PT114", br, "rail")]
    out["PT117"] = [("part:PT117", L.beam((-320, out_y + 90, z - 140), (320, out_y + 90, z - 140), 60, 40), "rail")]
    out["PT118"] = [("part:PT118", L.rod((0, out_y + 90, z - 120), (0, out_y + 90, z - 70), 32), "tyre")]
    # the automatic: the converter housing's bell, the case, the extension to the propeller shaft
    y0 = yb["drive plate"][1]
    bell = L.rod((0, y0, z), (0, y0 - 215, z), 165).fuse(L.rod((0, y0 - 215, z), (0, y0 - 230, z), 130))
    out["PT331"] = [("part:PT331", bell, "hub")]
    case_end = out_y + 210
    out["PT340"] = [("part:PT340", L.beam((0, y0 - 215, z), (0, case_end, z), 220, 230), "hub")]
    out["PT349"] = [("part:PT349", L.rod((0, case_end, z), (0, out_y, z), 55).fuse(L.rod((0, case_end, z), (0, case_end - 60, z), 75)), "hub")]
    out["PT357"] = [("part:PT357", L.beam((0, y0 - 240, z - 140), (0, case_end + 20, z - 140), 230, 50), "rail")]
    # the exhaust: front pipe down from the manifold, the converters, the pipe under the axle, the muffler
    ez, pr = P.v("exh_z"), P.v("pipe_d") / 2
    yfp = yb["intermediate housing"][0]
    front = L.rods([(175, yfp, z - 100), (165, yfp - 120, ez + 40), (150, -520, ez + 20)], pr)
    out["PT537"] = [("part:PT537", front, "steel")]
    out["PT538"] = [("part:PT538", L.rod((150, -520, ez + 20), (130, -820, ez + 10), 60), "steel")]
    out["PT539"] = [("part:PT539", L.rods([(130, -820, ez + 10), (90, -1000, ez)], pr).fuse(L.beam((90, -1000, ez), (90, -1350, ez), 200, 110)), "steel")]
    ay = P.v("axle_y")
    mx = P.v("muff_x")
    inter = L.rods([(90, -1350, ez), (90, ay + 300, ez), (mx - 60, ay - 40, ez), (mx, ay - 80, ez + 35)], pr)
    out["PT540"] = [("part:PT540", inter, "steel")]
    out["PT541"] = [("part:PT541", L.rod((mx, ay - 80, ez + 35), (mx, ay - 560, ez + 35), 80), "steel")]
    out["PT542"] = [("part:PT542", L.rod((mx, ay - 560, ez + 35), (mx + 20, ay - 780, ez + 35), 30), "nut")]
    return out
