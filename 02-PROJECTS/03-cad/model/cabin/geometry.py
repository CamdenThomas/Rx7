"""cabin/geometry.py - the cabin fittings' solids, built in the car's frame (FreeCAD only).

build(P) -> {part id: [(node name, shape, colour)]}; P is cabin/params.py's. CAR_FRAME: every solid is
drawn where it sits and fc_run moves it to its part's own frame. Rough shapes: boxes, profiles
extruded across the car, a torus for the wheel's rim.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import partlib as L  # noqa: E402

CAR_FRAME = True


def _seat(P, x):
    """{role: shape}: the base frame, cushion, back, recliner knuckle, hinge cover, two slide rails."""
    hz, hy = P.v("h_point_z"), P.v("h_point_y")
    w, cl, bh = P.v("cushion_w"), P.v("cushion_l"), P.v("back_h")
    rake = math.radians(P.v("back_rake"))
    back_y = hy - 110                                   # the backrest's front face behind the hip point
    cushion = L.plate([(x - w / 2, back_y, hz - 40), (x - w / 2, back_y + cl, hz - 10), (x - w / 2, back_y + cl, hz - 130),
                       (x - w / 2, back_y, hz - 150)], w, (1, 0, 0))
    b0, b1 = (x, back_y - 60, hz - 60), (x, back_y - 60 - bh * math.sin(rake), hz - 60 + bh * math.cos(rake))
    back = L.beam(b0, b1, w - 20, 110, up=(0, 1, 0), w1=w - 120, h1=90)
    fz = P.v("floor_z")
    base = L.beam((x, back_y + 40, fz + 70), (x, back_y + cl - 40, fz + 70), w - 120, 60)
    out_x = x + (w / 2 if x > 0 else -w / 2)          # the outboard side, where the recliner sits
    knuckle = L.beam((out_x, back_y - 70, hz - 70), (out_x, back_y - 10, hz - 70), 14, 80)
    cover = L.beam((out_x + (8 if x > 0 else -8), back_y - 90, hz - 70), (out_x + (8 if x > 0 else -8), back_y + 10, hz - 70), 10, 100)
    rails = [L.beam((x + dx, back_y - 20, fz + 18), (x + dx, back_y + cl + 40, fz + 18), 35, 30) for dx in (-(w / 2 - 70), w / 2 - 70)]
    return {"base": base, "cushion": cushion, "back": back, "knuckle": knuckle, "cover": cover, "rail_in": rails[0 if x > 0 else 1],
            "rail_out": rails[1 if x > 0 else 0]}


def build(P):
    out = {}
    sx = P.v("seat_x")
    for seat, x, ids in (("PT891", -sx, ("PT892", "PT895", "PT898", "PT901", "PT902", "PT903")),
                         ("PT878", sx, ("PT879", "PT882", "PT885", "PT888", "PT889", "PT890"))):
        sh = _seat(P, x)
        out[seat] = [("part:" + seat, sh["base"], "rail")]
        for pid, role, col in zip(ids, ("cushion", "back", "knuckle", "cover", "rail_in", "rail_out"),
                                  ("tyre", "tyre", "rail", "rail", "steel", "steel")):
            out[pid] = [("part:" + pid, sh[role], col)]

    # the steering wheel: a torus rim tilted to the column, a hub, four spokes
    ang = math.radians(P.v("column_angle"))
    c = (-sx, P.v("wheel_y"), P.v("wheel_z"))
    axis = (0.0, math.cos(ang), -math.sin(ang))          # the column's direction from the wheel: forward and down
    import Part                                          # FreeCAD, inside the build only
    rr, gr = P.v("wheel_d") / 2 - P.v("wheel_grip") / 2, P.v("wheel_grip") / 2
    rim = Part.makeTorus(rr, gr, L.V(*c), L.V(*axis))
    hub = L.rod(c, tuple(c[i] + axis[i] * 70 for i in range(3)), 45)
    # spokes in the wheel's plane: two unit vectors square to the axis
    u = (1.0, 0.0, 0.0)
    v = (0.0, math.sin(ang), math.cos(ang))
    wheel = rim.fuse(hub)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        e = tuple(c[i] + (u[i] * math.cos(a) + v[i] * math.sin(a)) * rr for i in range(3))
        wheel = wheel.fuse(L.rod(c, e, 9))
    out["PT469"] = [("part:PT469", wheel, "tyre")]

    # the column: tube from behind the wheel's hub to the firewall, the shaft on to the gear box's input
    col0 = tuple(c[i] + axis[i] * 70 for i in range(3))
    fw = P.v("firewall_y")
    t = (fw - col0[1]) / axis[1]
    col1 = tuple(col0[i] + axis[i] * t for i in range(3))
    column = L.rod(col0, col1, 32).fuse(L.beam(col0, tuple(col0[i] + axis[i] * 260 for i in range(3)), 120, 110))
    box_in = (-370.0, -60.0, 400.0)                      # chassis params box_x, box_y + 90, box_z + 70: its input
    column = column.fuse(L.rod(col1, box_in, 10)).fuse(L.ball(col1, 18))
    out["PT988"] = [("part:PT988", column, "rail")]

    # the pedals: hanging arms from a pivot under the dash
    fz, py = P.v("floor_z"), P.v("pedal_y")
    bp = (-sx + 60, py, fz + P.v("pedal_h"))
    piv = (bp[0], fw - 140, P.v("dash_bottom_z") + 120)
    brake = L.beam(piv, bp, 18, 12).fuse(L.beam((bp[0], bp[1] - 15, bp[2] + 30), (bp[0], bp[1] + 15, bp[2] - 40), 75, 12))
    out["PT553"] = [("part:PT553", brake, "rail")]
    ap = (-sx + 160, py - 20, fz + P.v("pedal_h") - P.v("accel_drop"))
    apiv = (ap[0], fw - 120, P.v("dash_bottom_z") + 80)
    accel = L.beam(apiv, ap, 12, 10).fuse(L.beam((ap[0], ap[1] - 10, ap[2] + 50), (ap[0], ap[1] + 10, ap[2] - 60), 50, 10))
    out["PT164"] = [("part:PT164", accel, "rail")]

    # the dash: its side profile (y, z) extruded across between the sills
    wy, wz = P.v("ws_base_y"), P.v("ws_base_z")
    fy, bz = P.v("dash_face_y"), P.v("dash_bottom_z")
    prof = [(wy, wz - 20), (fy + 60, wz - 30), (fy, wz - 90), (fy - 20, bz + 120), (fy + 40, bz), (fw - 60, bz - 40), (fw - 60, wz - 120)]
    half = P.v("sill_in") - 20
    dash = L.plate([(-half, y, z) for y, z in prof], 2 * half, (1, 0, 0))
    out["PT823"] = [("part:PT823", dash, "tyre")]
    out["PT614"] = [("part:PT614", L.beam((-sx, fy + 70, wz - 70), (-sx, fy + 5, wz - 75), 300, 95), "nut")]

    # the consoles and the selector
    tz = fz + P.v("tunnel_h")
    tw = P.v("tunnel_top") + 40
    cl = P.v("console_len")
    fcon = L.plate([(-tw / 2, fy + 30, bz + 40), (-tw / 2, fy + 30, tz), (-tw / 2, fy - cl, tz), (-tw / 2, fy - cl, tz + 40),
                    (-tw / 2, fy - 20, bz + 120)], tw, (1, 0, 0))
    out["PT853"] = [("part:PT853", fcon, "tyre")]
    hy = P.v("h_point_y")
    rl = P.v("rconsole_len")
    out["PT861"] = [("part:PT861", L.beam((0, hy + 220, tz + 60), (0, hy + 220 - rl, tz + 60), tw, 140), "tyre")]
    sel_y = fy - cl - 60
    out["PT410"] = [("part:PT410", L.rod((0, sel_y, tz + 20), (0, sel_y - 20, tz + 200), 7).fuse(L.ball((0, sel_y - 20, tz + 200), 18)), "nut")]

    # the gauges in the cluster, the heater's control panel, its core
    for pid, dx, r in (("PT620", 0.0, 50.0), ("PT621", 115.0, 45.0), ("PT623", -115.0, 40.0)):
        out[pid] = [("part:" + pid, L.rod((-sx + dx, fy + 12, wz - 75), (-sx + dx, fy + 45, wz - 75), r), "skin")]
    out["PT215"] = [("part:PT215", L.beam((0, fy - 5, bz + 90), (0, fy + 15, bz + 90), 180, 60), "nut")]
    out["PT204"] = [("part:PT204", L.beam((-90, fw - 150, bz + 90), (90, fw - 150, bz + 90), 60, 150, up=(0, 0, 1)), "hub")]
    # the dash's, consoles' and heater's pieces (their origins are the car's: drawn where they sit)
    d = {}
    hw = P.v("sill_in") - 20
    d["PT824"] = L.beam((-hw + 40, wy - 40, wz - 25), (hw - 40, wy - 40, wz - 25), 60, 12)
    d["PT826"] = L.beam((hw - 10, fy + 20, bz + 120), (hw - 10, fy + 150, bz + 120), 20, 200)
    d["PT827"] = L.beam((-hw + 10, fy + 20, bz + 120), (-hw + 10, fy + 150, bz + 120), 20, 200)
    d["PT828"] = L.beam((-hw + 60, fw - 50, bz + 150), (hw - 60, fw - 50, bz + 150), 15, 250)
    d["PT829"] = L.beam((-hw + 60, wy - 120, wz - 55), (hw - 60, wy - 120, wz - 55), 150, 8)
    d["PT834"] = L.beam((420, fy + 20, bz - 40), (420, fy + 30, bz - 40), 300, 120)
    d["PT835"] = L.beam((-420, fy + 20, bz - 40), (-420, fy + 30, bz - 40), 300, 120)
    d["PT837"] = L.beam((0, fy - 8, bz + 140), (0, fy + 4, bz + 140), 240, 230)
    d["PT849"] = L.beam((0, fy - 6, wz - 140), (0, fy + 30, wz - 140), 90, 30)
    for pid, x in (("PT865", 300), ("PT866", -300)):
        d[pid] = L.beam((x, wy - 70, wz - 32), (x, wy - 140, wz - 32), 240, 14)
    for pid, x in (("PT868", hw - 60), ("PT869", -hw + 60)):
        d[pid] = L.rods([(x * 0.4, fy + 260, bz + 160), (x, fy + 120, wz - 80)], 25)
    for pid, x in (("PT870", 0), ("PT871", 350), ("PT872", -200), ("PT873", -420), ("PT874", -600)):
        d[pid] = L.rods([(0, fy + 280, bz + 120), (x, fy + 60, bz + 180)], 30)
    d["PT877"] = L.beam((hw - 30, fy + 20, bz + 210), (hw - 30, fy + 30, bz + 210), 70, 60).fuse(
        L.beam((-hw + 30, fy + 20, bz + 210), (-hw + 30, fy + 30, bz + 210), 70, 60))
    cl = P.v("console_len")
    d["PT854"] = L.beam((0, fy - cl - 120, tz + 42), (0, fy - cl, tz + 42), 70, 6)
    d["PT859"] = L.beam((0, fy - 40, bz + 30), (0, fy - 30, bz + 30), 160, 50)
    d["PT860"] = L.beam((0, fy - 150, tz + 45), (0, fy - 230, tz + 45), 90, 40)
    hy = P.v("h_point_y")
    for pid, dx in (("PT857", 40), ("PT858", -40)):
        d[pid] = L.beam((dx, hy + 220, tz + 120), (dx, hy - 40, tz + 120), 8, 60)
    d["PT862"] = L.beam((0, hy + 210, tz + 132), (0, hy + 210 - P.v("rconsole_len"), tz + 132), tw - 10, 12)
    d["PT203"] = L.beam((0, fw - 30, bz + 90), (0, fw - 270, bz + 90), 380, 220).cut(L.beam((0, fw - 40, bz + 90), (0, fw - 260, bz + 90), 360, 200))
    d["PT206"] = L.rod((120, fw + 20, bz + 140), (120, fw - 20, bz + 140), 22)
    d["PT208"] = L.beam((0, fw - 200, bz + 150), (0, fw - 210, bz + 150), 300, 100)
    d["PT222"] = L.rod((430, fy + 180, 600), (430, fy + 330, 600), 100).cut(L.rod((430, fy + 190, 600), (430, fy + 320, 600), 92))
    d["PT227"] = L.beam((430, fy + 330, 680), (430, fy + 340, 680), 140, 80)
    c = (-sx, P.v("wheel_y"), P.v("wheel_z"))
    d["PT471"] = L.rod(tuple(c[i] - axis[i] * 15 for i in range(3)), tuple(c[i] + axis[i] * 15 for i in range(3)), 60)
    d["PT470"] = L.rod(tuple(c[i] + axis[i] * 15 for i in range(3)), tuple(c[i] + axis[i] * 60 for i in range(3)), 50)
    cols = {"PT828": "skin", "PT829": "skin", "PT837": "rail", "PT849": "nut", "PT877": "rail", "PT854": "rail", "PT859": "rail",
            "PT203": "rail", "PT206": "steel", "PT208": "rail", "PT222": "rail", "PT227": "rail"}
    for pid, sh in d.items():
        out[pid] = [("part:" + pid, sh, cols.get(pid, "tyre"))]
    # the heater unit behind the dash, and the boxes behind the seats
    out["PT202"] = [("part:PT202", L.beam((0, fw - 40, bz + 90), (0, fw - 260, bz + 90), 360, 200), "rail")]
    ky, rz = P.v("kick_y"), P.v("rear_floor_z")
    boxes = None
    for s in (-1, 1):
        b = L.beam((s * 380, ky - 40, rz + 110), (s * 380, ky - 260, rz + 110), 300, 220)
        boxes = b if boxes is None else boxes.fuse(b)
    out["PT949"] = [("part:PT949", boxes, "tyre")]
    return out
