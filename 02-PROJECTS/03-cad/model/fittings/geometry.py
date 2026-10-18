"""fittings/geometry.py - the fittings' solids, built in the car's frame (FreeCAD only).

build(P) -> {part id: [(node name, shape, colour)]}; P is fittings/params.py's. CAR_FRAME. Small boxes, bars, loops.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import partlib as L  # noqa: E402
from fittings.params import ITEMS  # noqa: E402

CAR_FRAME = True


def build(P):
    v = P.v
    o = {}
    yf, yr, bz, st = v("door_front_y"), v("door_rear_y"), v("belt_z"), v("sill_top")
    so, si = v("sill_out"), v("sill_in")
    for sd, s in (("L", -1), ("R", 1)):
        hx = s * (so - 20)
        o["PT800-" + sd] = L.beam((hx, yf - 10, 480), (hx, yf + 30, 480), 30, 60).fuse(L.beam((hx, yf - 10, 760), (hx, yf + 30, 760), 30, 60))
        o["PT801-" + sd] = L.beam((s * (so - 40), yr + 30, 600), (s * (so - 40), yr + 70, 600), 40, 90)
        o["PT805-" + sd] = L.beam((s * (so + 8), yr + 140, bz - 90), (s * (so + 8), yr + 260, bz - 90), 14, 28)
        o["PT803-" + sd] = L.beam((s * (si - 32), yr + 260, bz - 140), (s * (si - 32), yr + 360, bz - 140), 16, 26)
        loop = [(s * (so - 15), yf, st + 10), (s * (so - 15), yr, st + 10), (s * (so - 15), yr, bz), (s * (so - 15), yf, bz), (s * (so - 15), yf, st + 10)]
        o["PT799-" + sd] = L.rods(loop, 7)
        ry, rz = v("roof_rear_y"), v("roof_rear_z")
        o["PT811-" + sd] = L.beam((s * 420, ry - 10, rz - 20), (s * 420, ry + 50, rz - 20), 40, 25)
        o["PT815-" + sd] = L.rods([(s * (v("roof_half") - 60), ry - 260, v("tail_z") + 40), (s * (v("roof_half") - 80), ry + 20, rz - 60)], 11)
        o["PT741-" + sd] = L.beam((s * (v("roof_half") + 5), ry - 120, 980), (s * (v("roof_half") + 5), ry - 20, 980), 10, 70)
        o["PT736-" + sd] = L.beam((s * (v("sill_out") + 30), 150, 640), (s * (v("sill_out") + 30), 290, 640), 4, 25)
        o[("PT933" if s < 0 else "PT932")] = L.plate([(s * (si - 70), v("kick_y"), v("rear_floor_z")), (s * (si - 70), v("tail_y") + 100, v("rear_floor_z")),
                                                      (s * (si - 70), v("tail_y") + 100, v("tail_z")), (s * (si - 70), v("kick_y"), bz)], 6, (s, 0, 0))
        o[("PT919" if s < 0 else "PT918")] = L.beam((s * (v("roof_half") - 30), v("roof_front_y") - 20, 1135), (s * (v("roof_half") - 30), ry + 20, 1135), 40, 12)
    o["PT812"] = L.beam((0, v("tail_y") + 10, v("tail_z") - 40), (0, v("tail_y") - 40, v("tail_z") - 40), 90, 60)
    o["PT814"] = L.beam((0, v("tail_y") - 20, v("tail_z") - 90), (0, v("tail_y") - 50, v("tail_z") - 90), 40, 30)
    fy, bzd, fw = v("dash_face_y"), v("dash_bottom_z"), v("firewall_y")
    o["PT822"] = L.rod((-680, fw - 220, bzd + 130), (680, fw - 220, bzd + 130), 30)
    o["PT830"] = L.beam((350, fy + 10, bzd + 70), (350, fy + 200, bzd + 70), 320, 140)
    o["PT831"] = L.beam((350, fy - 5, bzd + 70), (350, fy + 10, bzd + 70), 330, 150)
    o["PT619"] = L.beam((-v("seat_x"), fy + 10, v("ws_base_z") - 20), (-v("seat_x"), fy + 110, v("ws_base_z") - 10), 340, 25)
    fo, ro = v("front_oh"), v("rear_oh")
    o["PT750"] = L.beam((0, fo - 170, 215), (0, fo - 110, 200), 1150, 50)
    o["PT743"] = L.beam((0, v("tail_y") + 60, v("tail_z") + 50), (0, v("tail_y") - 20, v("tail_z") + 70), 1050, 15)
    # the bumpers' insides: a box reinforcement behind each cover on two shock absorbers to the rails; plate holders, grille, bezels
    ry0 = -2420 - ro
    o["PT715"] = L.beam((-650, fo - 110, 400), (650, fo - 110, 400), 70, 90)
    o["PT723"] = L.beam((-650, ry0 + 110, 420), (650, ry0 + 110, 420), 70, 90)
    for sd, s in (("L", -1), ("R", 1)):
        o["PT717-" + sd] = L.rod((s * 420, fo - 145, 400), (s * 420, fo - 330, 390), 28)
        o["PT725-" + sd] = L.rod((s * 420, ry0 + 145, 420), (s * 420, ry0 + 330, 430), 28)
        o["PT721-" + sd] = L.beam((s * 560, fo - 45, 380), (s * 560, fo - 25, 380), 180, 80)
    o["PT719"] = L.beam((0, fo - 15, 330), (0, fo - 5, 330), 320, 170)
    o["PT728"] = L.beam((0, ry0 + 130, 600), (0, ry0 + 120, 600), 320, 170)
    o["PT720"] = L.beam((0, fo - 60, 470), (0, fo - 40, 470), 600, 70)
    o["PT737"] = L.beam((0, fo - 10, 600), (0, fo + 2, 600), 140, 25)
    o["PT738"] = L.beam((0, -2420 - ro + 150, 720), (0, -2420 - ro + 138, 720), 140, 25)
    o["PT917"] = L.beam((-560, v("roof_front_y") - 15, 1160), (560, v("roof_front_y") - 15, 1160), 50, 15)
    ry0 = v("rad_y")
    o["PT749"] = L.rods([(-650, v("ws_base_y") + 200, 840), (650, v("ws_base_y") + 200, 840)], 8)
    o["PT748"] = L.rods([(0, ry0 - 30, 600), (-500, ry0 - 150, 560), (-640, v("firewall_y") + 40, 500), (-640, v("firewall_y") - 120, 450)], 4)
    col = {pid: c for pid, _, _, _, _, _, c in ITEMS}
    return {pid: [("part:" + pid, sh, col[pid])] for pid, sh in o.items()}
