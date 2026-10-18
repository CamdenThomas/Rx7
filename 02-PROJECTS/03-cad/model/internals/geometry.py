"""internals/geometry.py - the inside parts, built in the car's frame (FreeCAD only).

build(P) -> {part id: [(node name, shape, colour)]}; P is internals/params.py's. CAR_FRAME. The rotors are
three apexes on the trochoid joined by arcs; the rest discs, drums and bars on their shafts.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import partlib as L  # noqa: E402
from internals.params import ITEMS  # noqa: E402
from powertrain.params import stack  # noqa: E402

CAR_FRAME = True


def _rotor(P, y0, y1, phase):
    """A rotor in the x-z plane between y0 and y1: its centre e from the shaft (towards +z at phase 0, -z at 180),
    its apexes at R on the trochoid, each flank an arc bulging `flank` past the chord."""
    import Part
    R, e, z0 = P.v("R"), P.v("e"), P.v("shaft_z")
    cz = z0 + (e if phase == 0 else -e)
    base = 0.0 if phase == 0 else 180.0
    ap = [(R * math.sin(math.radians(base + k * 120)), cz + R * math.cos(math.radians(base + k * 120))) for k in range(3)]
    edges = []
    for k in range(3):
        a, b = ap[k], ap[(k + 1) % 3]
        mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dx, dz = mx, mz - cz
        n = math.hypot(dx, dz)
        mid = (mx + dx / n * P.v("flank"), mz + dz / n * P.v("flank"))
        edges.append(Part.Arc(L.V(a[0], y0, a[1]), L.V(mid[0], y0, mid[1]), L.V(b[0], y0, b[1])).toShape())
    face = Part.Face(Part.Wire(edges))
    rotor = face.extrude(L.V(0, y1 - y0, 0))
    hole = L.rod((0, y0 + 1, cz), (0, y1 - 1, cz), P.v("rotor_j") / 2 + 2)
    return rotor.cut(hole)


def build(P):
    PT = P._PT
    st, out_y = stack(PT)
    yb = {nm: (a, b) for nm, a, b in st}
    z = P.v("shaft_z")
    o = {}
    for pid, nm, ph in (("PT088-front", "front rotor housing", 0), ("PT088-rear", "rear rotor housing", 180)):
        y0, y1 = yb[nm]
        o[pid] = _rotor(P, y0 - 0.5, y1 + 0.5, ph)
    shaft = L.rod((0, yb["pulley"][0] - 10, z), (0, yb["drive plate"][1] + 5, z), P.v("main_j") / 2)
    for nm, sgn in (("front rotor housing", 1), ("rear rotor housing", -1)):
        y0, y1 = yb[nm]
        shaft = shaft.fuse(L.rod((0, y0 - 2, z + sgn * P.v("e")), (0, y1 + 2, z + sgn * P.v("e")), P.v("rotor_j") / 2))
    o["PT079"] = shaft
    for pid, nm in (("PT066", "front housing"), ("PT067", "rear housing")):
        y0, y1 = yb[nm]
        ym = (y0 + y1) / 2
        o[pid] = L.rod((0, ym + 12, z), (0, ym - 12, z), 52).cut(L.rod((0, ym + 13, z), (0, ym - 13, z), P.v("main_j") / 2 + 1))
    y0, y1 = yb["drive plate"]
    o["PT326"] = L.rod((0, y0, z), (0, y1, z), 140)
    fy = yb["front cover"][0]
    o["PT104"] = L.beam((0, fy - 10, z - 120), (0, fy - 45, z - 120), 90, 60)
    # the automatic: bell from the drive plate's back, case to out_y + 210
    yt = yb["drive plate"][1]
    o["PT330"] = L.rod((0, yt - 10, z), (0, yt - 110, z), 125)
    o["PT332"] = L.rod((0, yt - 215, z), (0, yt - 245, z), 90)
    o["PT336"] = L.rod((0, yt - 60, z), (0, yt - 360, z), 12)
    o["PT361"] = L.rod((0, yt - 250, z), (0, yt - 290, z), 70)
    o["PT360"] = L.rod((0, yt - 255, z), (0, yt - 285, z), 76).cut(L.rod((0, yt - 254, z), (0, yt - 286, z), 72))
    o["PT370"] = L.rod((0, yt - 295, z), (0, yt - 335, z), 67)
    o["PT374"] = L.rod((0, yt - 340, z), (0, yt - 365, z), 60)
    o["PT375"] = L.rod((0, yt - 365, z), (0, yt - 375, z), 64).cut(L.rod((0, yt - 364, z), (0, yt - 376, z), 20))
    o["PT378"] = L.rod((0, yt - 378, z), (0, yt - 403, z), 60)
    o["PT386"] = L.rod((0, yt - 405, z), (0, yt - 445, z), 72).cut(L.rod((0, yt - 404, z), (0, yt - 446, z), 66))
    o["PT390"] = L.rod((0, yt - 410, z), (0, yt - 440, z), 85).cut(L.rod((0, yt - 409, z), (0, yt - 441, z), 74))
    o["PT383"] = L.rod((0, yt - 400, z), (0, out_y + 5, z), 15)
    o["PT351"] = L.beam((0, yt - 240, z - 105), (0, yt - 440, z - 105), 220, 45)
    o["PT344"] = L.rod((95, yt - 270, z - 30), (145, yt - 270, z - 30), 30)
    o["PT408"] = L.beam((0, yt - 455, z - 60), (0, yt - 475, z - 60), 20, 40)
    # the differential, on the axle's axis; the pinion along y from the nose
    ay, wz, pd = P.v("axle_y"), P.v("wheel_z"), P.v("pinion_drop")
    cs = P.v("case_spread") / 2
    rg = L.cylinder_x(P.v("ring_d") / 2, 25, 55, (0, ay, wz)).cut(L.cylinder_x(P.v("ring_d") / 2 - 30, 20, 60, (0, ay, wz)))
    pin = L.rod((0, ay + 40, wz - pd), (0, ay + P.v("nose_len") - 40, wz - pd), 22)
    o["PT437"] = rg.fuse(pin)
    o["PT440"] = L.cylinder_x(62, -cs + 20, 25, (0, ay, wz))
    o["PT441"] = L.cylinder_x(30, -48, -28, (0, ay, wz)).fuse(L.cylinder_x(30, 28, 48, (0, ay, wz)))
    o["PT442"] = L.rod((0, ay, wz + 22), (0, ay, wz + 40), 22).fuse(L.rod((0, ay, wz - 40), (0, ay, wz - 22), 22))
    o["PT443"] = L.rod((0, ay, wz - 55), (0, ay, wz + 55), 8)
    o["PT444"] = L.cylinder_x(40, -cs, -cs + 20, (0, ay, wz)).fuse(L.cylinder_x(40, cs - 20, cs, (0, ay, wz)))
    o["PT438"] = L.rod((0, ay + P.v("nose_len") - 70, wz - pd), (0, ay + P.v("nose_len") - 50, wz - pd), 34)
    o["PT439"] = L.rod((0, ay + 100, wz - pd), (0, ay + 122, wz - pd), 40)
    # the steering box: its worm along the input, the sector shaft down to the pitman arm
    bx, by, bz = P.v("box_x"), P.v("box_y"), P.v("box_z")
    o["PT476"] = L.rod((bx, by + 60, bz + 20), (bx, by - 60, bz + 20), 14)
    o["PT477"] = L.rod((bx, by, bz - 60), (bx, by, bz + 30), 15)
    col = {pid: c for pid, _, _, _, _, _, c in ITEMS}
    return {pid: [("part:" + pid, sh, col[pid])] for pid, sh in o.items()}
