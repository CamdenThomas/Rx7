"""placed/geometry.py - the placed parts' solids, built in the car's frame (FreeCAD only).

build(P) -> {part id: [(node name, shape, colour)]}; P is placed/params.py's. CAR_FRAME. Plates, boxes, bars.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import partlib as L  # noqa: E402
from placed.params import ITEMS  # noqa: E402

CAR_FRAME = True


def build(P):
    v = P.v
    o = {}
    si, so, st = v("sill_in"), v("sill_out"), v("sill_top")
    fw, yf, yr, bz = v("firewall_y"), v("door_front_y"), v("door_rear_y"), v("belt_z")
    fz, rf = v("floor_z"), v("rear_floor_z")
    ky, ty, tz = v("kick_y"), v("tail_y"), v("tail_z")
    rfy, rry, rrz, rh = v("roof_front_y"), v("roof_rear_y"), v("roof_rear_z"), v("roof_half")
    wy, wz, cy, cz = v("ws_base_y"), v("ws_base_z"), v("ws_corner_y"), v("ws_corner_z")
    by = v("bpillar_top_y")
    dfy, dbz = v("dash_face_y"), v("dash_bottom_z")
    for s, (kp, sc, ap, bpu, bpl, gar, cp) in ((1, ("PT930", "PT934", "PT920", "PT922", "PT924", "PT926", "PT928")),
                                               (-1, ("PT931", "PT935", "PT921", "PT923", "PT925", "PT927", "PT929"))):
        x = s * (si - 15)
        o[kp] = L.plate([(x, fw - 60, fz + 20), (x, yf + 20, fz + 20), (x, yf + 20, dbz), (x, fw - 60, dbz)], 6, (s, 0, 0))
        o[sc] = L.beam((s * (si + 30), yf - 20, st + 3), (s * (si + 30), yr + 20, st + 3), 90, 6)
        o[ap] = L.beam((s * (si + 10), wy - 20, wz + 10), (s * (rh - 20), cy, cz - 20), 60, 10)
        o[bpu] = L.beam((s * (si - 5), by + 20, bz + 40), (s * (rh - 20), by, rrz - 80), 70, 10)
        o[bpl] = L.beam((s * (si - 5), yr - 30, st + 20), (s * (si - 5), yr - 30, bz), 70, 10)
        o[gar] = L.beam((s * (si - 2), by + 10, bz), (s * (si - 2), by - 60, bz), 15, 40)
        o[cp] = L.plate([(s * (rh - 30), rry + 60, bz), (s * (rh - 30), rry - 200, bz), (s * (rh - 60), rry - 120, rrz - 40), (s * (rh - 60), rry + 20, rrz - 40)], 6, (s, 0, 0))
    o["PT941"] = L.beam((0, yf - 160, fz + 1), (0, ky + 30, fz + 1), 2 * si - 40, 4)
    o["PT942"] = L.beam((0, ky - 30, rf + 1), (0, ty + 300, rf + 1), 1050, 4)
    o["PT943"] = L.beam((-v("seat_x"), v("pedal_y") - 150, fz + 4), (-v("seat_x"), v("pedal_y") - 450, fz + 4), 300, 6)
    o["PT952"] = L.beam((-(rh - 40), by - 150, rrz - 60), (-(rh - 40), by - 200, rrz - 60), 20, 30)
    o["PT552"] = L.rod((0, ky + 250, fz - 3), (0, ky + 250, fz + 3), 35)
    wb, ar = v("wheelbase"), v("arch_r")
    for s, (wa, cs) in ((1, ("PT936", "PT938")), (-1, ("PT937", "PT939"))):
        o[wa] = L.beam((s * (si - 120), -wb + ar, rf + 140), (s * (si - 120), -wb - ar, rf + 140), 140, 260)
        o[cs] = L.plate([(s * (si - 60), ky - 50, rf + 20), (s * (si - 60), ty + 150, rf + 20), (s * (si - 60), ty + 150, bz - 20), (s * (si - 60), ky - 50, bz - 20)], 5, (s, 0, 0))
    o["PT940"] = L.plate([(-500, ty + 110, rf + 10), (500, ty + 110, rf + 10), (500, ty + 110, tz - 40), (-500, ty + 110, tz - 40)], 5, (0, 1, 0))
    o["PT946"] = L.beam((0, ky - 40, rf + 10), (0, ty + 140, rf + 10), 1000, 5)
    o["PT947"] = L.beam((-350, ky - 60, rf + 4), (-350, ky - 500, rf + 4), 300, 3)
    o["PT948"] = L.plate([(si - 70, ky - 60, rf + 30), (si - 70, ty + 200, rf + 30), (si - 70, ty + 200, rf + 200), (si - 70, ky - 60, rf + 200)], 3, (1, 0, 0))
    o["PT953"] = L.beam((-450, ky - 300, rf + 15), (450, ky - 300, rf + 15), 30, 3)
    o["PT954"] = L.beam((-450, ty + 400, rf + 15), (450, ty + 400, rf + 15), 30, 3)
    o["PT965"] = L.beam((-480, ky - 700, rf + 50), (-480, ky - 950, rf + 50), 140, 80)
    o["PT966"] = L.beam((-480, ky - 720, rf + 60), (-480, ky - 930, rf + 60), 100, 40)
    o["PT967"] = L.rod((-430, ky - 700, rf + 100), (-430, ky - 950, rf + 100), 8)
    o["PT611"] = L.beam((si - 40, ky - 250, bz + 50), (si - 40, ky - 350, bz + 50), 20, 40)
    o["PT613"] = L.beam((si - 52, ky - 255, bz + 50), (si - 52, ky - 345, bz + 50), 4, 34)
    o["PT612"] = L.rod((si - 45, ky - 280, bz + 50), (si - 45, ky - 320, bz + 50), 5)
    o["PT030"] = L.beam((150, ty - 10, tz - 60), (150, ty + 40, tz - 60), 40, 40)
    gx = rh - 120
    grid = None
    for k in range(8):
        f = (k + 1) / 9.0
        yy = rry + (ty - rry) * f
        zz = rrz + (tz - rrz) * f + 8
        g = L.beam((-gx, yy, zz), (gx, yy, zz), 2, 1)
        grid = g if grid is None else grid.fuse(g)
    o["PT037"] = grid
    loop = [(-rh + 20, rry - 20, rrz - 5), (rh - 20, rry - 20, rrz - 5), (rh - 60, ty + 20, tz + 5), (-rh + 60, ty + 20, tz + 5)]
    o["PT817"] = L.rods(loop + [loop[0]], 6)
    o["PT818"] = L.rods([(p[0] * 1.02, p[1], p[2] + 4) for p in loop] + [(loop[0][0] * 1.02, loop[0][1], loop[0][2] + 4)], 4)
    o["PT688"] = L.rod((0, ty + 30, tz - 20), (0, ty - 20, tz - 20), 30)
    for k, pid in enumerate(("PT689", "PT690", "PT691", "PT692", "PT693")):
        o[pid] = L.rod((0, ty + 25 - 10 * k, tz - 20), (0, ty + 18 - 10 * k, tz - 20), 22 - 2 * k)
    o["PT695"] = L.beam((0, ty + 40, tz + 20), (250, ty + 120, tz + 60), 10, 8)
    o["PT696"] = L.beam((150, ty + 90, tz + 45), (380, ty + 160, tz + 80), 18, 10)
    o["PT697"] = L.beam((160, ty + 92, tz + 42), (370, ty + 158, tz + 76), 6, 4)
    o["PT702"] = L.rods([(600, rry - 500, rf + 200), (500, rry - 300, rrz - 40), (50, ty + 60, tz + 10)], 4)
    for k, pid in enumerate(("PT036", "PT634", "PT635", "PT034", "PT636", "PT637")):
        o[pid] = L.beam((-560 + 45 * k, dfy - 4, dbz + 30), (-560 + 45 * k, dfy + 20, dbz + 30), 30, 22)
    o["PT659"] = L.beam((0, dfy - 6, 640), (0, dfy + 2, 640), 180, 50)
    o["PT711"] = L.rod((350, dfy - 8, dbz + 120), (350, dfy + 15, dbz + 120), 10)
    o["PT028"] = L.rod((-40, dfy - 20, v("ws_base_z") - 120), (-40, dfy + 40, v("ws_base_z") - 120), 27)
    o["PT977"] = L.rod((40, dfy - 20, v("ws_base_z") - 120), (40, dfy + 40, v("ws_base_z") - 120), 27)
    o["PT645"] = L.beam((-620, dfy - 4, dbz + 60), (-620, dfy + 20, dbz + 60), 30, 22)
    o["PT643"] = L.beam((-v("seat_x") + 160, v("pedal_y") + 160, dbz + 20), (-v("seat_x") + 160, v("pedal_y") + 200, dbz + 20), 25, 25)
    for pid, off in (("PT914", 15), ("PT915", -15)):
        g = None
        for s in (1, -1):
            b = L.beam((s * (so - 40 + off), yf - 60, bz + 2), (s * (so - 40 + off), yr + 60, bz + 2), 6, 10)
            g = b if g is None else g.fuse(b)
        o[pid] = g
    o["PT644"] = L.rod((so - 20, yf + 10, 450), (so - 5, yf + 10, 450), 9).fuse(L.rod((-so + 20, yf + 10, 450), (-so + 5, yf + 10, 450), 9))
    o["PT646"] = L.beam((-(si - 25), yf - 400, bz - 60), (-(si - 25), yf - 480, bz - 60), 15, 40)
    # the engine bay: from the 12A's stack (powertrain owns it)
    from powertrain.params import stack
    st, out_y = stack(P._PT)
    yb = {nm: (a, b) for nm, a, b in st}
    z = v("shaft_z")
    fc = yb["front cover"][0]
    ym = (yb["intermediate housing"][0] + yb["intermediate housing"][1]) / 2
    ry = v("rad_y")
    o["PT594"] = L.beam((-560, ry - 60, 470), (-560, ry - 90, 470), 30, 35)
    o["PT305"] = L.beam((560, ry - 60, 470), (560, ry - 90, 470), 40, 30)
    o["PT229"] = L.beam((-150, fc - 60, z + 120), (-200, fc - 60, z + 170), 15, 40)
    o["PT041"] = L.rods([(0, fc + 20, z - 80), (-200, fc + 20, z + 140), (-262, fc + 20, z + 200), (-150, fc + 20, z + 250), (60, fc + 20, z + 20), (0, fc + 20, z - 80)], 5)
    o["PT074"] = L.rods([(-120, fc - 20, z + 60), (-160, fc - 40, z + 260)], 15)
    o["PT076"] = L.rods([(-110, yb["rear housing"][0], z - 60), (-150, yb["rear housing"][0], z + 260)], 4)
    o["PT110"] = L.beam((-140, fc - 40, z + 120), (-140, fc - 70, z + 120), 70, 50)
    for k, (pid, x, yy, zz) in enumerate((("PT004", -120, fc - 120, z - 40), ("PT291", 0, yb["front housing"][0], z - 190),
                                          ("PT023", 60, fc - 30, z + 200), ("PT294", 100, fc - 30, z + 190), ("PT295", -60, fc - 30, z + 200))):
        o[pid] = L.rod((x, yy, zz), (x, yy - 25, zz), 9)
    plugs = None
    for nm in ("front rotor housing", "rear rotor housing"):
        for dz in (-30, 30):
            pl = L.rod((150, yb[nm][0] - 35, z + dz), (185, yb[nm][0] - 35, z + dz), 8)
            plugs = pl if plugs is None else plugs.fuse(pl)
    o["PT019"] = plugs
    o["PT012"] = L.rods([(-40, ym, z + 200), (-250, ym + 100, z + 250), (-450, fw + 200, 600)], 3)
    o["PT058"] = L.rod((-40, ym, z + 300), (-40, ym, z + 345), 150).cut(L.rod((-40, ym, z + 290), (-40, ym, z + 355), 110))
    o["PT121"] = L.rods([(450, fw + 100, 300), (300, fw + 300, 450), (-60, ym + 40, z + 250)], 6)
    o["PT293"] = L.beam((470, ry - 100, 560), (470, ry - 130, 560), 30, 30)
    o["PT675"] = L.rod((-520, 380, 560), (-520, 380, 580), 20)
    o["PT676"] = L.rods([(-520, 380, 460), (-300, 0.0, 700), (-150, wy + 80, wz - 40)], 3)
    o["PT038"] = L.rod((-470, 380, 300), (-470, 380, 360), 15)
    o["PT109"] = L.beam((-60, fc - 10, z - 120), (-60, fc - 40, z - 120), 25, 25)
    o["PT099"] = L.rod((0, yb["front rotor housing"][0] - 30, z + 15), (0, yb["front rotor housing"][0] - 34, z + 15), 50).cut(
        L.rod((0, yb["front rotor housing"][0] - 29, z + 15), (0, yb["front rotor housing"][0] - 35, z + 15), 47))
    o["PT120"] = L.rod((300, fw + 250, 300), (300, fw + 290, 300), 10)
    o["PT135"] = L.rod((-520, fw + 330, 560), (-520, fw + 360, 560), 12)
    o["PT134"] = L.rod((-560, fw + 400, 520), (-560, fw + 400, 640), 40)
    for k, pid in enumerate(("PT152", "PT155", "PT156", "PT159", "PT160", "PT161", "PT162", "PT544", "PT154")):
        o[pid] = L.beam((-420 + 45 * k, fw + 60, 640), (-420 + 45 * k, fw + 100, 640), 35, 35)
    o["PT157"] = L.rods([(-450, fw + 80, 620), (0, fw + 80, 620)], 4)
    o["PT158"] = L.rods([(-420, fw + 80, 660), (-100, ym, z + 230)], 3)
    o["PT153"] = L.rods([(-180, fc - 50, z), (-200, yb["front rotor housing"][0], z - 80), (150, yb["front rotor housing"][0], z - 100)], 9)
    o["PT545"] = L.rods([(150, yb["front rotor housing"][0], z - 100), (175, yb["intermediate housing"][0], z - 90)], 8)
    o["PT546"] = L.rods([(-180, fc - 50, z + 40), (-260, fc - 150, z + 100)], 9)
    o["PT547"] = L.rods([(175, yb["rear housing"][0], z - 90), (160, -600.0, 230)], 8)
    o["PT297"] = L.beam((40, ym + 70, z + 245), (40, ym + 85, z + 245), 30, 30)
    for k, pid in enumerate(("PT978", "PT979", "PT980", "PT981", "PT982", "PT983", "PT984", "PT985", "PT986")):
        o[pid] = L.rod((-90 + 12 * k, ym + 20, z + 225), (-90 + 12 * k, ym + 20, z + 255), 4)
    o["PT987"] = L.beam((-40, ym + 65, z + 290), (-40, ym - 65, z + 290), 140, 2)
    # the side turn lamps on the fenders and quarters
    hw = v("half_w")
    for pid, lens, bulb, yy in (("PT598", "PT600", "PT599", 560.0), ("PT608", "PT610", "PT609", -v("wheelbase") - 560)):
        sh = None
        for s in (1, -1):
            b = L.beam((s * (hw - 25), yy - 50, 470), (s * (hw - 25), yy + 50, 470), 20, 30)
            sh = b if sh is None else sh.fuse(b)
        o[pid] = sh
        o[lens] = L.beam((hw - 12, yy - 48, 470), (hw - 12, yy + 48, 470), 4, 28).fuse(L.beam((-hw + 12, yy - 48, 470), (-hw + 12, yy + 48, 470), 4, 28))
        o[bulb] = L.ball((hw - 25, yy, 470), 5).fuse(L.ball((-hw + 25, yy, 470), 5))
    o["PT550"] = L.beam((300, v("axle_y") - 60, 340), (300, v("axle_y") - 560, 340), 260, 2)
    # the transmission's switches, solenoid and clutch packs (in its case)
    yt = yb["drive plate"][1]
    o["PT298"] = L.beam((-120, yt - 330, z - 40), (-150, yt - 330, z - 40), 40, 40)
    o["PT299"] = L.rod((120, yt - 360, z - 60), (160, yt - 360, z - 60), 15)
    o["PT180"] = L.rod((480, -2600, 300), (480, -2640, 300), 15)
    o["PT363"] = L.rod((0, yt - 255, z), (0, yt - 262, z), 62).cut(L.rod((0, yt - 254, z), (0, yt - 263, z), 30))
    o["PT365"] = L.rod((0, yt - 263, z), (0, yt - 266, z), 45).cut(L.rod((0, yt - 262, z), (0, yt - 267, z), 35))
    o["PT366"] = L.rod((0, yt - 267, z), (0, yt - 269, z), 60).cut(L.rod((0, yt - 266, z), (0, yt - 270, z), 40))
    o["PT367"] = L.rod((0, yt - 270, z), (0, yt - 278, z), 64).cut(L.rod((0, yt - 269, z), (0, yt - 279, z), 45))
    o["PT368"] = L.rod((0, yt - 279, z), (0, yt - 287, z), 58).cut(L.rod((0, yt - 278, z), (0, yt - 288, z), 35))
    o["PT379"] = L.rod((0, yt - 336, z), (0, yt - 339, z), 40).cut(L.rod((0, yt - 335, z), (0, yt - 340, z), 25))
    col = dict(ITEMS)
    return {pid: [("part:" + pid, sh, col[pid])] for pid, sh in o.items() if sh is not None}
