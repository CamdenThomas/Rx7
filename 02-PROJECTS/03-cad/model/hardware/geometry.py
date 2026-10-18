"""hardware/geometry.py - the hardware's solids, built in the car's frame (FreeCAD only).

build(P) -> {part id: [(node name, shape, colour)]}; P is hardware/params.py's. CAR_FRAME; every part's
origin is the car's (0, 0, 0). Plates, bars, rings.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import partlib as L  # noqa: E402
from chassis.params import axis  # noqa: E402

CAR_FRAME = True


def build(P):
    o = {}

    def put(pid, sh, col):
        o[pid] = [("part:" + pid, sh, col)]

    wy, wz = P.v("ws_base_y"), P.v("ws_base_z")
    cy, cz = P.v("ws_corner_y"), P.v("ws_corner_z")
    ry = P.v("rad_y")
    fo, ro = P.v("front_oh"), P.v("rear_oh")
    hw = P.v("half_w")
    ay = P.v("axle_y")
    for sd, s in (("L", -1), ("R", 1)):
        put("PT745-" + sd, L.beam((s * 540, wy + 40, wz - 70), (s * 540, wy + 140, wz - 40), 30, 40), "rail")
        put("PT758-" + sd, L.plate([(s * 640, 420, 260), (s * 640, -420, 260), (s * 640, -420, 520), (s * 640, 420, 520)], 3, (s, 0, 0)), "tyre")
        put("PT788-" + sd, L.rods([(s * 400, fo - 140, 240), (s * 400, fo - 80, 200), (s * 400, fo - 40, 240)], 8), "rail")
        ar, wb = P.v("arch_r") + 20, P.v("wheelbase")
        mould = None
        for y0, y1 in ((fo - 160, ar), (-ar, -wb + ar), (-wb - ar, -wb - ro + 200)):      # broken round both arches
            seg = L.beam((s * (hw - 8), y0, 430), (s * (hw - 8), y1, 430), 12, 28)
            mould = seg if mould is None else mould.fuse(seg)
        put("PT734-" + sd, mould, "tyre")
        put("PT733-" + sd, L.beam((s * (P.v("roof_half") + 10), P.v("roof_front_y"), 1130), (s * (P.v("roof_half") + 10), P.v("roof_rear_y"), 1130), 12, 10), "nut")
        put("PT731-" + sd, L.beam((s * 690, wy, wz - 10), (s * 600, cy, cz), 14, 10), "nut")
        put("PT459-" + sd, L.rod((s * P.v("rspring_x"), ay, P.v("rspring_top_z") - 70), (s * P.v("rspring_x"), ay, P.v("rspring_top_z")), 28), "tyre")
        top, bj, wc = axis(P._C, s)
        seat = tuple(bj[i] + (top[i] - bj[i]) * (P._C.v("seat_z") - bj[2]) / (top[2] - bj[2]) for i in range(3))
        put("PT510-" + sd, L.rod(seat, tuple(seat[i] + (top[i] - seat[i]) * 0.75 for i in range(3)), 34), "tyre")
        tx, ty = s * P.v("tr_front_x"), P.v("tr_front_y")
        put("PT520-" + sd, L.beam((tx, ty - 30, 200), (tx, ty + 30, 200), 90, 110).fuse(L.beam((tx, ty, 255), (tx + s * 40, ty, 300), 60, 20)), "rail")
    put("PT746", L.rod((-450.0, ry - 20, 560), (300.0, ry - 20, 560), 5), "nut")
    put("PT747", L.beam((0, ry - 30, 600), (0, ry + 10, 600), 90, 60), "rail")
    put("PT739", L.plate([(-640, wy + 10, wz - 30), (640, wy + 10, wz - 30), (640, wy + 130, wz - 60), (-640, wy + 130, wz - 60)], 4, (0, 0, 1)), "tyre")
    put("PT732", L.beam((-650, wy - 5, wz - 5), (650, wy - 5, wz - 5), 14, 10), "nut")
    put("PT730", L.beam((-560, P.v("roof_front_y") + 5, cz + 55), (560, P.v("roof_front_y") + 5, cz + 55), 14, 10), "nut")
    put("PT787", L.plate([(-350, 520, 168), (350, 520, 168), (350, -320, 168), (-350, -320, 168)], 2, (0, 0, 1)), "tyre")
    put("PT789", L.rods([(-300, -2420 - ro + 150, 280), (-300, -2420 - ro + 90, 240), (-300, -2420 - ro + 50, 280)], 8), "rail")
    fx, fy, fz = P.v("filler_x"), P.v("filler_y"), P.v("filler_z")
    put("PT173", L.rod((fx + 95, fy, fz), (fx + 100, fy, fz), 60), "skin")
    put("PT740", L.plate([(-400, -2420 - ro + 120, 560), (400, -2420 - ro + 120, 560), (400, -2420 - ro + 120, 690), (-400, -2420 - ro + 120, 690)], 4, (0, -1, 0)), "tyre")
    rf = P.v("rear_floor_z")
    r_od, r_rim, w = P.v("spare_od") / 2, P.v("rim15") / 2, P.v("spare_w")
    tyre = L.rod((0, -2700, rf + 12), (0, -2700, rf + 12 + w), r_od).cut(L.rod((0, -2700, rf), (0, -2700, rf + w + 30), r_rim))
    rim = L.rod((0, -2700, rf + 30), (0, -2700, rf + 30 + w - 30), r_rim).cut(L.rod((0, -2700, rf + 40), (0, -2700, rf + w + 10), r_rim - 8))
    o["PT533"] = [("part:PT533", tyre, "tyre")]
    o["PT532"] = [("part:PT532", rim, "wheel")]
    put("PT535", L.beam((480, -2450, rf + 40), (480, -2150, rf + 40), 90, 70), "hub")
    put("PT195", L.rod((430, ry - 60, 480), (430, ry - 60, 660), 55), "skin")
    rz, ch, sz = P.v("rad_z"), P.v("core_h"), P.v("shaft_z")
    put("PT182", L.rods([(200, ry - 70, rz + ch / 2 + 30), (180, ry - 250, rz + ch / 2 + 20), (90, 150, sz + 170), (60, 20, sz + 160)], 19), "tyre")
    put("PT183", L.rods([(-200, ry - 70, rz - ch / 2 - 30), (-180, ry - 250, rz - ch / 2 - 40), (-80, 150, sz - 60), (-60, 20, sz - 40)], 19), "tyre")
    put("PT210", L.rods([(40, -60, sz + 150), (60, -250, sz + 230), (80, -600, 560), (80, -660, 560)], 9), "tyre")
    put("PT211", L.rods([(-60, -660, 540), (-60, -600, 540), (-80, -250, sz + 120), (-40, -60, sz + 110)], 9), "tyre")
    bx, by, bz = P.v("bat_x"), P.v("bat_y"), P.v("bat_z")
    put("PT289", L.rods([(bx - 100, by, bz + 225), (bx - 160, by - 80, bz + 180), (300, -150, sz), (170, -420, sz - 90)], 9), "nut")
    put("PT290", L.rods([(bx + 100, by, bz + 225), (bx + 170, by + 40, bz + 150), (bx + 200, by + 60, bz + 60)], 9), "tyre")
    ez = P.v("exh_z")
    put("PT548", L.plate([(30, -480, ez + 95), (270, -480, ez + 95), (270, -860, ez + 95), (30, -860, ez + 95)], 1.5, (0, 0, 1)), "steel")
    put("PT549", L.plate([(-60, -980, ez + 85), (240, -980, ez + 85), (240, -1370, ez + 85), (-60, -1370, ez + 85)], 1.5, (0, 0, 1)), "steel")
    mx = P.v("muff_x")
    put("PT551", L.plate([(mx - 110, ay - 60, ez + 140), (mx + 110, ay - 60, ez + 140), (mx + 110, ay - 580, ez + 140), (mx - 110, ay - 580, ez + 140)], 1.5, (0, 0, 1)), "steel")
    hang = None
    for hy in (ay - 120, ay - 520, -1700):
        hx = mx if hy < ay else 90
        h = L.rod((hx, hy, ez + 60), (hx, hy, ez + 150), 9)
        hang = h if hang is None else hang.fuse(h)
    put("PT543", hang, "tyre")
    return o
