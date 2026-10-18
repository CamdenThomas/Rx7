"""harness/geometry.py - the factory harness's bundles and boxes, built in the car's frame (FreeCAD only).

build(P) -> {part id: [(node name, shape, colour)]}; P is harness/params.py's. CAR_FRAME. Bundles are bent bars.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import partlib as L  # noqa: E402
from harness.params import ITEMS  # noqa: E402

CAR_FRAME = True


def build(P):
    v = P.v
    r = v("bundle_d") / 2
    fw, fy, bz = v("firewall_y"), v("dash_face_y"), v("dash_bottom_z")
    si, ry, fo = v("sill_in"), v("rad_y"), v("front_oh")
    kick = (-si + 40, fw - 260, 420)                        # the left kick panel, where the fuse block sits
    o = {}
    o["PT309"] = L.rods([kick, (-si + 40, fw - 20, 560), (-600, fw + 60, 600), (-600, ry - 150, 560), (-520, ry + 40, 480), (520, ry + 40, 480),
                         (600, ry - 150, 560), (600, fw + 300, 600)], r)
    o["PT321"] = L.rods([(-560, fw + 60, 600), (-300, fw + 200, 640), (-100, -200, 640), (100, -60, 600), (200, -150, 450)], r * 0.8)
    o["PT323"] = L.rods([(100, -60, 600), (150, -520, 400), (130, -850, 300)], r * 0.5)
    o["PT325"] = L.rods([kick, (-500, fy + 200, bz + 150), (0, fy + 200, bz + 170), (500, fy + 200, bz + 150), (si - 40, fw - 260, 420)], r)
    rf = v("rear_floor_z")
    o["PT318"] = L.rods([kick, (-si + 20, v("door_front_y"), 240), (-si + 20, v("kick_y"), 240), (-si + 20, v("kick_y") - 100, rf + 30),
                         (-600, v("tail_y") + 150, rf + 30), (-600, v("tail_y") + 60, 620), (600, v("tail_y") + 60, 620)], r * 0.8)
    o["PT245"] = L.rods([(-560, fw + 120, 600), (-250, -150, 620), (-200, -40, 600)], r * 0.4)
    o["PT226"] = L.rods([(0, fy + 250, bz + 160), (430, fy + 220, 640)], r * 0.4)
    o["PT253"] = L.rods([(0, fy + 250, bz + 150), (200, fy + 190, 620)], r * 0.4)
    fb = (kick[0] + 15, kick[1], kick[2])
    o["PT310"] = L.beam((fb[0], fb[1] - 90, fb[2]), (fb[0], fb[1] + 90, fb[2]), 40, 120)
    o["PT311"] = L.beam((fb[0] + 25, fb[1] - 95, fb[2]), (fb[0] + 25, fb[1] + 95, fb[2]), 6, 126)
    for k, pid in enumerate(("PT312", "PT313", "PT314", "PT315")):
        o[pid] = L.beam((fb[0] + 18, fb[1] - 60 + 40 * k, fb[2] + 20), (fb[0] + 18, fb[1] - 50 + 40 * k, fb[2] + 20), 8, 20)
    bx, by, bzb = v("bat_x"), v("bat_y"), v("bat_z")
    o["PT316"] = L.beam((bx - 150, by - 140, bzb + 180), (bx - 150, by - 200, bzb + 180), 40, 25)
    o["PT317"] = L.beam((bx - 150, by - 210, bzb + 180), (bx - 150, by - 240, bzb + 180), 30, 20)
    o["PT322"] = L.beam((-560, fw + 160, 620), (-560, fw + 200, 620), 30, 20)
    o["PT324"] = L.beam((-560, fw + 240, 620), (-560, fw + 260, 620), 20, 15)
    o["PT255"] = L.beam((-580, ry - 250, 520), (-580, ry - 300, 520), 20, 40)
    o["PT304"] = L.beam((kick[0] + 20, kick[1] + 130, kick[2] + 60), (kick[0] + 20, kick[1] + 160, kick[2] + 60), 30, 35)
    o["PT306"] = L.beam((-580, fw + 300, 600), (-580, fw + 330, 600), 30, 35)
    o["PT307"] = L.beam((kick[0] + 20, kick[1] + 170, kick[2] + 60), (kick[0] + 20, kick[1] + 200, kick[2] + 60), 30, 35)
    o["PT308"] = L.beam((-580, fw + 350, 600), (-580, fw + 380, 600), 30, 35)
    o["PT319"] = L.rods([(-600, v("tail_y") + 60, 620), (-560, v("tail_y") + 10, v("tail_z") + 20)], 3)
    o["PT320"] = L.beam((300, v("tail_y") + 5, v("tail_z") + 30), (300, v("tail_y") - 10, v("tail_z") + 30), 30, 15)
    col = {pid: c for pid, _, _, _, c in ITEMS}
    return {pid: [("part:" + pid, sh, col[pid])] for pid, sh in o.items()}
