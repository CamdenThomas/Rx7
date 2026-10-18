"""fuel/geometry.py - the tank and its fittings, built in the car's frame (FreeCAD only).

build(P) -> {part id: [(node name, shape, colour)]}; P is fuel/params.py's. CAR_FRAME. Rough shapes.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import partlib as L  # noqa: E402
from fuel.params import tank_box  # noqa: E402

CAR_FRAME = True


def build(P):
    yf, yr, zb, zt = tank_box(P)
    w, h = P.v("tank_w"), P.v("tank_h")
    tank = L.beam((0, yf, (zb + zt) / 2), (0, yr, (zb + zt) / 2), w, h)
    tank = tank.fuse(L.rod((0, (yf + yr) / 2, zt), (0, (yf + yr) / 2, zt + 12), 60))      # the sender's flange
    bands = None
    for t in (0.3, 0.7):
        y = yf + (yr - yf) * t
        b = L.beam((-w / 2 - 10, y, zb - 3), (w / 2 + 10, y, zb - 3), 40, 4)
        bands = b if bands is None else bands.fuse(b)
    prot = L.beam((-w / 2, yr - 6, (zb + zt) / 2 - 30), (w / 2, yr - 6, (zb + zt) / 2 - 30), 4, h + 80, up=(0, 0, 1))
    fill = L.rods([(P.v("filler_x"), P.v("filler_y"), P.v("filler_z")), (P.v("filler_x") - 120, P.v("filler_y") - 40, P.v("filler_z") - 200),
                   (w / 2 - 80, yf - 60, zt)], 25)
    pump = L.rod((520, yf + 60, zb + 30), (520, yf + 180, zb + 30), 30)
    filt = L.rod((440, yf + 110, zb + 30), (440, yf + 210, zb + 30), 28)
    sender = L.rod((0, (yf + yr) / 2, zt + 12), (0, (yf + yr) / 2, zt + 40), 45).fuse(L.rod((0, (yf + yr) / 2, zb + 10), (0, (yf + yr) / 2, zt + 12), 8))
    hoses = L.rods([(400, yf - 40, zb + 40), (450, yf + 20, zb + 30), (520, yf + 60, zb + 30)], 8)
    can = L.rod((-520, 250, 300), (-520, 250, 460), 55)
    return {"PT169": [("part:PT169", sender, "nut")], "PT179": [("part:PT179", hoses, "tyre")], "PT124": [("part:PT124", can, "tyre")],
            "PT167": [("part:PT167", tank, "hub")], "PT168": [("part:PT168", bands, "rail")],
            "PT792": [("part:PT792", prot, "rail")], "PT170": [("part:PT170", fill, "steel")],
            "PT007": [("part:PT007", pump, "nut")], "PT009": [("part:PT009", filt, "skin")]}
