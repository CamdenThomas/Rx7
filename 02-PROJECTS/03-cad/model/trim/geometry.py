"""trim/geometry.py - the trim's solids, built in the car's frame (FreeCAD only).

build(P) -> {part id: [(node name, shape, colour)]}; P is trim/params.py's. CAR_FRAME. Plates, boxes, bars.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import partlib as L  # noqa: E402

CAR_FRAME = True


def build(P):
    out = {}
    yf, yr = P.v("door_front_y"), P.v("door_rear_y")
    bz = P.v("belt_z")
    for sd, s, trim_id in (("L", -1, "PT911"), ("R", 1, "PT910")):
        gx = s * (P.v("sill_out") - 40)
        top = bz + P.v("glass_up")
        glass = L.plate([(gx, yf - 40, bz), (gx, yr + 60, bz), (gx - s * 30, yr + 120, top), (gx - s * 30, yf - 180, top)], 5, (s, 0, 0))
        out["PT796-" + sd] = [("part:PT796-" + sd, glass, "skin")]
        out["PT807-" + sd] = [("part:PT807-" + sd, L.beam((s * (P.v("sill_out") - 70), (yf + yr) / 2 + 150, bz - 260),
                                                           (s * (P.v("sill_out") - 70), (yf + yr) / 2 - 150, bz - 260), 30, 260), "rail")]
        tx = s * (P.v("sill_in") - 20)
        panel = L.plate([(tx, yf - 30, P.v("sill_top")), (tx, yr + 30, P.v("sill_top")), (tx, yr + 30, bz), (tx, yf - 60, bz)], 12, (s, 0, 0))
        out[trim_id] = [("part:" + trim_id, panel, "tyre")]
        mx = s * (P.v("sill_out") + 40)
        mirror = L.beam((mx, yf - 120, bz + 40), (mx + s * 120, yf - 120, bz + 40), 70, 80).fuse(L.rod((mx - s * 40, yf - 100, bz + 5), (mx, yf - 110, bz + 30), 12))
        out["PT032-" + sd] = [("part:PT032-" + sd, mirror, "tyre")]
        vid = "PT956" if s < 0 else "PT955"
        out[vid] = [("part:" + vid, L.beam((s * P.v("seat_x") - 160, P.v("roof_front_y") - 120, 1150), (s * P.v("seat_x") + 160, P.v("roof_front_y") - 120, 1150), 160, 12), "tyre")]
        bid = "PT907" if s < 0 else "PT904"
        bx = s * (P.v("sill_in") - 30)
        belt = L.beam((bx, P.v("bpillar_top_y") + 40, 300), (bx, P.v("bpillar_top_y") + 40, 360), 60, 80, up=(0, 1, 0))
        belt = belt.fuse(L.beam((bx, P.v("bpillar_top_y") + 40, 360), (bx - s * 10, P.v("bpillar_top_y") + 30, 1030), 50, 2, up=(1, 0, 0)))
        out[bid] = [("part:" + bid, belt, "tyre")]
    out["PT957"] = [("part:PT957", L.beam((-110, P.v("roof_front_y") + 40, 1100), (110, P.v("roof_front_y") + 40, 1100), 15, 60).fuse(
        L.rod((0, P.v("roof_front_y") + 45, 1130), (0, P.v("roof_front_y") + 60, 1190), 8)), "tyre")]
    lz = P.v("roof_rear_z") - P.v("liner_drop")
    out["PT916"] = [("part:PT916", L.beam((0, P.v("roof_front_y") - 30, lz), (0, P.v("roof_rear_y") + 30, lz), 1080, 8), "skin")]
    si = P.v("sill_in")
    fz = P.v("floor_z")
    out["PT944"] = [("part:PT944", L.beam((0, yf - 150, fz + 6), (0, P.v("kick_y") + 20, fz + 6), 2 * si - 20, 12), "tyre")]
    out["PT945"] = [("part:PT945", L.beam((0, P.v("kick_y") - 20, P.v("rear_floor_z") + 6), (0, P.v("rear_panel_y") + 80, P.v("rear_floor_z") + 6), 1100, 12), "tyre")]
    wy, wz = P.v("ws_base_y"), P.v("ws_base_z")
    out["PT678"] = [("part:PT678", L.rod((-420, wy + 180, wz - 120), (-420, wy + 60, wz - 120), 40), "rail")]
    out["PT684"] = [("part:PT684", L.rods([(-470, wy + 30, wz - 50), (-420, wy + 70, wz - 100), (80, wy + 70, wz - 90), (80, wy + 30, wz - 50)], 6), "rail")]
    for sd, x in (("L", -470.0), ("R", 80.0)):
        # the arm lies along the glass's foot when parked, towards the car's left... then the blade
        arm = L.beam((x, wy + 30, wz - 10), (x + 340, wy - 40, wz + 10), 12, 8).fuse(L.beam((x + 300, wy - 35, wz + 15), (x + P.v("wiper_l"), wy - 50, wz + 18), 20, 12))
        out["PT685-" + sd] = [("part:PT685-" + sd, arm, "tyre")]
    fy = P.v("dash_face_y")
    out["PT655"] = [("part:PT655", L.beam((0, fy + 5, 700), (0, fy + 160, 700), 180, 50), "rail")]
    out["PT221"] = [("part:PT221", L.beam((430, fy + 100, 650), (430, fy + 300, 650), 220, 200), "rail")]
    out["PT246"] = [("part:PT246", L.beam((200, fy + 100, 580), (200, fy + 260, 580), 260, 220), "rail")]
    out["PT239"] = [("part:PT239", L.beam((0, P.v("rad_y") + 15, 430), (0, P.v("rad_y") - 5, 430), 560, 300), "hub")]
    out["PT240"] = [("part:PT240", L.rod((430, P.v("rad_y") - 80, 380), (430, P.v("rad_y") - 80, 560), 30), "nut")]
    return out
