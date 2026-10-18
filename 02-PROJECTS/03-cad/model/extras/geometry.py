"""extras/geometry.py - the remaining fittings' solids, built in the car's frame (FreeCAD only).

build(P) -> {part id: [(node name, shape, colour)]}; P is extras/params.py's. CAR_FRAME. Boxes, discs, bent bars.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import partlib as L  # noqa: E402
from extras.params import ITEMS  # noqa: E402
from powertrain.params import stack  # noqa: E402

CAR_FRAME = True


def build(P):
    v = P.v
    st, out_y = stack(P._PT)
    yb = {nm: (a, b) for nm, a, b in st}
    z = v("shaft_z")
    fy = yb["front cover"][0]
    ry, rz, ch = v("rad_y"), v("rad_z"), v("core_h")
    fw = v("firewall_y")
    o = {}
    # A/C: the compressor high on the left of the front cover, its hoses to the firewall and the condenser
    o["PT230"] = L.rod((-200, fy + 10, z + 200), (-200, fy - 150, z + 200), 62)
    o["PT228"] = L.beam((-150, fy - 20, z + 150), (-150, fy - 120, z + 150), 60, 70)
    o["PT244"] = L.rods([(-200, fy - 150, z + 230), (-250, fy - 300, z + 280), (-200, fw + 60, 640), (150, fw + 30, 640)], 11)
    o["PT242"] = L.rods([(300, ry - 30, rz + ch / 2), (430, ry - 80, 560)], 6)
    o["PT243"] = L.rods([(430, ry - 80, 600), (450, 0.0, 640), (250, fw + 30, 640)], 6)
    # the ATF cooler: pipes along the transmission and the left rail to the radiator's bottom tank, hoses at the end
    ys = yb["drive plate"][1]
    o["PT338"] = L.rods([(120, ys - 300, z - 80), (230, ys, z - 60), (300, -100.0, 260), (300, ry - 200, 260)], 5).fuse(
        L.rods([(130, ys - 320, z - 90), (245, ys, z - 75), (315, -100.0, 250), (315, ry - 200, 250)], 5))
    o["PT339"] = L.rods([(300, ry - 200, 260), (250, ry - 80, rz - ch / 2 - 30)], 8).fuse(L.rods([(315, ry - 200, 250), (270, ry - 80, rz - ch / 2 - 20)], 8))
    # the air intake: a snorkel from behind the grille to the air cleaner; the hot-air hose from the duct over the manifold
    ym = (yb["intermediate housing"][0] + yb["intermediate housing"][1]) / 2
    o["PT129"] = L.rods([(-150, ym + 120, z + 330), (-300, 150.0, z + 300), (-350, ry - 80, z + 100)], 35)
    o["PT103"] = L.beam((175, yb["front rotor housing"][0], z + 30), (175, yb["rear rotor housing"][1], z + 30), 110, 20)
    o["PT130"] = L.rods([(175, ym, z + 45), (100, ym + 60, z + 250), (-60, ym + 40, z + 320)], 25)
    # the throttle and choke cables from the pedal and the dash through the firewall to the carburettor
    o["PT166"] = L.rods([(-v("seat_x") + 160, v("pedal_y") + 120, v("floor_z") + 380), (-300, fw + 40, 560), (-150, ym + 20, z + 230), (-60, ym, z + 245)], 3)
    o["PT133"] = L.rods([(-150, v("dash_face_y") + 30, v("dash_bottom_z") + 40), (-200, fw + 40, 600), (-80, ym + 40, z + 260)], 3)
    # coil wires from the coils to the distributor and the plugs (the rotor housings' sides)
    o["PT018"] = L.rods([(-250, fy - 160, z + 290), (-100, fy - 80, z + 300), (120, fy - 40, z + 250)], 4).fuse(
        L.rods([(120, fy - 40, z + 250), (170, yb["front rotor housing"][0] - 35, z + 120), (170, yb["rear rotor housing"][0] - 35, z + 120)], 4))
    # the column's covers and the switches on it
    ang = math.radians(v("column_angle"))
    ax = (0.0, math.cos(ang), -math.sin(ang))
    c0 = (-v("seat_x"), v("wheel_y"), v("wheel_z"))
    p0 = tuple(c0[i] + ax[i] * 80 for i in range(3))
    p1 = tuple(c0[i] + ax[i] * 330 for i in range(3))
    for pid, dx in (("PT850", 30), ("PT851", -30)):
        o[pid] = L.beam((p0[0] + dx, p0[1], p0[2]), (p1[0] + dx, p1[1], p1[2]), 60, 120)
    o["PT638"] = L.beam(tuple(c0[i] + ax[i] * 60 for i in range(3)), tuple(c0[i] + ax[i] * 90 for i in range(3)), 260, 60)
    k = tuple(c0[i] + ax[i] * 200 for i in range(3))
    o["PT707"] = L.rod((k[0] + 65, k[1], k[2]), (k[0] + 95, k[1], k[2]), 16)
    tz = v("floor_z") + v("tunnel_h")
    sel_y = v("dash_face_y") - v("console_len") - 60
    o["PT412"] = L.ball((0, sel_y - 25, tz + 210), 24)
    o["PT558"] = L.beam((-v("seat_x") - 190, v("pedal_y") + 40, v("floor_z") + 80), (-v("seat_x") - 190, v("pedal_y") - 60, v("floor_z") + 20), 70, 10)
    # the audio and the small units under the dash
    dfy, dbz = v("dash_face_y"), v("dash_bottom_z")
    o["PT660"] = L.beam((150, dfy + 120, dbz + 30), (150, dfy + 260, dbz + 30), 150, 40)
    o["PT661"] = L.beam((-150, dfy + 120, dbz + 30), (-150, dfy + 260, dbz + 30), 150, 40)
    for sd, s in (("L", -1), ("R", 1)):
        o["PT662-" + sd] = L.rod((s * (v("sill_in") - 15), v("door_front_y") - 140, 420), (s * (v("sill_in") - 60), v("door_front_y") - 140, 420), 55)
        o["PT664-" + sd] = L.rod((s * (v("roof_half") - 60), v("roof_rear_y") - 250, v("tail_z") - 60), (s * (v("roof_half") - 100), v("roof_rear_y") - 250, v("tail_z") - 60), 60)
    ant_y = -2420 - v("rear_oh") + 330
    o["PT668"] = L.rod((640, ant_y, 450), (640, ant_y, 760), 18).fuse(L.rod((640, ant_y, 760), (640, ant_y, 820), 3))
    o["PT630"] = L.beam((-250, dfy + 150, dbz + 20), (-250, dfy + 200, dbz + 20), 50, 40)
    o["PT631"] = L.rod((60, dfy - 3, dbz + 40), (60, dfy + 40, dbz + 40), 12)
    o["PT301"] = L.beam((-450, dfy + 150, dbz + 30), (-450, dfy + 250, dbz + 30), 120, 30)
    o["PT649"] = L.beam((450, dfy + 250, dbz - 20), (450, dfy + 350, dbz - 20), 140, 60)
    o["PT039"] = L.rod((520, dfy + 200, 600), (620, dfy + 200, 600), 45)
    o["PT223"] = L.rod((430, dfy + 200, 600), (500, dfy + 200, 600), 65)
    o["PT213"] = L.rods([(80, fw + 10, 560), (80, fw - 60, 600), (40, fw - 160, 620)], 8)
    o["PT212"] = L.rods([(-60, fw + 10, 540), (-120, fw + 120, 520), (-60, yb["front cover"][0] - 30, z + 120)], 9)
    wy, wz = v("ws_base_y"), v("ws_base_z")
    o["PT867"] = L.rods([(0, dfy + 250, v("dash_bottom_z") + 150), (-300, wy - 120, wz - 40), (-500, wy - 60, wz - 20)], 25).fuse(
        L.rods([(0, dfy + 250, v("dash_bottom_z") + 150), (300, wy - 120, wz - 40), (500, wy - 60, wz - 20)], 25))
    # the stragglers: regulator and hose by the carburettor, units under the dash, the rear washer, the plate and the labels
    o["PT132"] = L.rod((-520, fw + 200, 560), (-520, fw + 300, 560), 35)
    o["PT008"] = L.rod((-250, fw + 120, z + 230), (-250, fw + 120, z + 300), 25)
    o["PT011"] = L.rods([(-250, fw + 120, z + 230), (-170, ym + 80, z + 240), (-60, ym + 40, z + 250)], 6)
    o["PT010"] = L.beam((-380, dfy + 60, dbz - 10), (-380, dfy + 100, dbz - 10), 40, 30)
    o["PT029"] = L.beam((-330, dfy + 200, dbz + 60), (-330, dfy + 260, dbz + 60), 70, 25)
    o["PT296"] = L.beam((330, dfy + 280, dbz - 30), (330, dfy + 400, dbz - 30), 160, 40)
    o["PT300"] = L.beam((-560, ry - 120, 520), (-560, ry - 150, 520), 30, 35)
    o["PT667"] = L.beam((100, dfy + 220, dbz + 10), (100, dfy + 240, dbz + 10), 15, 10)
    rf0 = v("rear_floor_z")
    o["PT699"] = L.beam((600, v("roof_rear_y") - 420, rf0 + 150), (600, v("roof_rear_y") - 560, rf0 + 150), 90, 180)
    o["PT700"] = L.rod((600, v("roof_rear_y") - 490, rf0 + 240), (600, v("roof_rear_y") - 490, rf0 + 260), 18)
    o["PT701"] = L.rod((600, v("roof_rear_y") - 440, rf0 + 50), (600, v("roof_rear_y") - 440, rf0 + 110), 15)
    o["PT968"] = L.beam((300, fw + 8, 660), (300, fw + 10, 660), 110, 60)
    o["PT969"] = L.beam((-760, v("door_rear_y") - 20, 600), (-762, v("door_rear_y") - 20, 600), 2, 70, up=(0, 1, 0))
    o["PT971"] = L.beam((-760, v("door_rear_y") - 20, 700), (-762, v("door_rear_y") - 20, 700), 2, 60, up=(0, 1, 0))
    o["PT970"] = L.beam((200, -2900, rf0 + 13), (200, -2980, rf0 + 13), 120, 1)
    o["PT972"] = L.beam((690, -2650, 760), (692, -2650, 760), 2, 40, up=(0, 1, 0))
    o["PT973"] = L.beam((-200, ry - 120, 780), (-200, ry - 200, 780), 150, 1)
    o["PT974"] = L.beam((200, ry - 120, 780), (200, ry - 200, 780), 150, 1)
    rf = v("rear_floor_z")
    o["PT534"] = L.rod((0, -2700, rf + 150), (0, -2700, rf + 230), 10).fuse(L.rod((0, -2700, rf + 220), (0, -2700, rf + 235), 40))
    o["PT536"] = L.rod((420, -2480, rf + 90), (420, -2160, rf + 90), 9)
    for c, s, rear in (("FL", -1, False), ("FR", 1, False), ("RL", -1, True), ("RR", 1, True)):
        x = s * (v("track_r_half") if rear else v("track_f_half"))
        y = -2420.0 if rear else 0.0
        face = x + s * (v("offset") + v("disc_t") + 6)
        o["PT529-" + c] = L.rod((face, y, v("wheel_z")), (face + s * 25, y, v("wheel_z")), 75)
        rv = v("rim_dia") / 2 - 25
        o["PT531-" + c] = L.rod((x + s * 30, y, v("wheel_z") - rv), (x + s * 75, y + 10, v("wheel_z") - rv - 10), 5)
    col = {pid: c for pid, _, _, _, _, _, c, _ in ITEMS}
    return {pid: [("part:" + pid, sh, col[pid])] for pid, sh in o.items()}
