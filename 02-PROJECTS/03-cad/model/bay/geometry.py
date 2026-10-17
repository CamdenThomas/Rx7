"""bay/geometry.py - the bay fittings' solids, built in the car's frame (FreeCAD only).

build(P) -> {part id: [(node name, shape, colour)]}; P is bay/params.py's. CAR_FRAME. Rough shapes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import partlib as L  # noqa: E402

CAR_FRAME = True


def build(P):
    out = {}
    ry, rz = P.v("rad_y") - 40, P.v("rad_z")
    w, h, t, th = P.v("core_w"), P.v("core_h"), P.v("core_t"), P.v("tank_h")
    rad = L.beam((0, ry + t / 2, rz), (0, ry - t / 2, rz), w, h)
    for s in (-1, 1):
        rad = rad.fuse(L.beam((0, ry + t / 2 + 5, rz + s * (h + th) / 2), (0, ry - t / 2 - 5, rz + s * (h + th) / 2), w + 20, th))
    rad = rad.fuse(L.rod((w / 2 - 40, ry, rz + h / 2 + th - 5), (w / 2 - 40, ry, rz + h / 2 + th + 25), 16))     # the cap neck
    out["PT020"] = [("part:PT020", rad, "hub")]
    sy = ry - t / 2 - 10
    shroud = L.beam((0, sy, rz), (0, sy - 4, rz), w, h + 2 * th).cut(L.rod((0, sy + 5, rz), (0, sy - 10, rz), P.v("fan_d") / 2 + 12))
    shroud = shroud.fuse(L.rod((0, sy - 4, rz), (0, sy - 60, rz), P.v("fan_d") / 2 + 16).cut(L.rod((0, sy, rz), (0, sy - 70, rz), P.v("fan_d") / 2 + 12)))
    out["PT184"] = [("part:PT184", shroud, "tyre")]
    fy = ry - t / 2 - P.v("fan_gap")
    fan = L.rod((0, fy + 20, rz), (0, fy - 40, rz), 55)
    for k in range(7):
        a = 2 * math.pi * k / 7
        tip = (0.95 * P.v("fan_d") / 2 * math.cos(a), fy, rz + 0.95 * P.v("fan_d") / 2 * math.sin(a))
        fan = fan.fuse(L.beam((50 * math.cos(a), fy, rz + 50 * math.sin(a)), tip, 6, 70, up=(0, 1, 0), w1=4, h1=95))
    out["PT192"] = [("part:PT192", fan, "tyre")]
    fw, bx, bz = P.v("firewall_y"), -(P.v("strut_half") - 60), P.v("booster_z")
    bl = P.v("booster_l")
    out["PT052"] = [("part:PT052", L.rod((bx, fw, bz), (bx, fw + bl, bz), P.v("booster_d") / 2), "tyre")]
    mc = L.rod((bx, fw + bl, bz), (bx, fw + bl + P.v("mc_l"), bz), P.v("mc_bore") / 2 + 12)
    mc = mc.fuse(L.beam((bx, fw + bl, bz), (bx, fw + bl + 14, bz), 110, 80))
    out["PT051"] = [("part:PT051", mc, "hub")]
    out["PT560"] = [("part:PT560", L.beam((bx, fw + bl + 30, bz + 70), (bx, fw + bl + 150, bz + 70), 70, 75), "skin")]
    bx2, by, bz2 = P.v("bat_x"), P.v("bat_y"), P.v("bat_z")
    tray = L.beam((bx2, by - P.v("bat_w") / 2 - 10, bz2 - 6), (bx2, by + P.v("bat_w") / 2 + 10, bz2 - 6), P.v("bat_l") + 20, 12)
    out["PT288"] = [("part:PT288", tray, "rail")]
    bat = L.beam((bx2, by - P.v("bat_w") / 2, bz2 + (P.v("bat_h") - 20) / 2), (bx2, by + P.v("bat_w") / 2, bz2 + (P.v("bat_h") - 20) / 2),
                 P.v("bat_l"), P.v("bat_h") - 20)
    for s in (-1, 1):
        bat = bat.fuse(L.rod((bx2 + s * (P.v("bat_l") / 2 - 30), by, bz2 + P.v("bat_h") - 22), (bx2 + s * (P.v("bat_l") / 2 - 30), by, bz2 + P.v("bat_h")), 9))
    out["PT024"] = [("part:PT024", bat, "tyre")]
    out["PT674"] = [("part:PT674", L.beam((-520, 320, 460), (-520, 440, 460), 150, 200), "skin")]
    for pid, x in (("PT647", -250.0), ("PT648", 250.0)):
        hy = P.v("rad_y") + 60
        out[pid] = [("part:" + pid, L.rod((x, hy, 380), (x, hy + 50, 380), 45), "rail")]
    return out
