"""corner/geometry.py - the four corners' solids, each in its own frame (FreeCAD only).

build(P) -> {part id: [(node name, shape, colour)]}; P is corner/params.py's. Frame: the axis is x,
+x outboard; the wheel's origin is the rim's centre plane, the hub's its mounting face, the nuts'
their seat plane. Rough shapes from the dimensions; see params.py for every number's source.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import partlib as L  # noqa: E402
from corner.params import CORNERS  # noqa: E402


def _hex_x(af, x0, x1, cy, cz):
    r = af / math.sqrt(3)                      # circumradius of a hexagon across flats af
    pts = [(x0, cy + r * math.cos(math.radians(30 + 60 * k)), cz + r * math.sin(math.radians(30 + 60 * k)))
           for k in range(6)]
    return L.plate(pts, x1 - x0, (1, 0, 0))


def build(P):
    out = {}
    for c, side, rear in CORNERS:
        out.update(_corner(P, c, side, rear))
    return out


def _corner(P, c, side, rear):
    rb = P.v("rim_dia") / 2
    half = P.v("rim_width") / 2
    fl = rb + P.v("flange_h")
    drop = rb - P.v("drop_depth")
    et, dt = P.v("offset"), P.v("disc_t")
    pcr = P.v("pcd") / 2
    n = int(P.v("studs"))
    angles = [math.radians(45 + 360.0 / n * k) for k in range(n)]

    # the tyre: a rounded section revolved
    ro = P.v("tyre_od") / 2
    tw = P.v("tyre_w") / 2
    tyre = L.revolve_xr([(-half - 4, rb), (half + 4, rb), (tw, rb + 40), (tw, ro - 45),
                         (tw - 10, ro - 12), (tw - 30, ro), (-tw + 30, ro), (-tw + 10, ro - 12),
                         (-tw, ro - 45), (-tw, rb + 40)])

    # the wheel: the rim's contour thickened inward, and the dished disc with its stud holes
    rim_line = [(-half - 7, fl), (-half, rb + 5), (-half, rb), (-half + 22, rb), (-half + 38, drop),
                (half - 52, drop), (half - 36, rb), (half, rb), (half, rb + 5), (half + 7, fl)]
    rim = L.revolve_xr(L._offset2(rim_line, -P.v("rim_t")))
    rbore = P.v("bore") / 2
    disc = L.revolve_xr([(et - dt, rbore), (et, rbore), (et, rbore + 52), (et - 12, rbore + 82),
                         (et - 12, drop - 1), (et - 12 - dt, drop - 1), (et - 12 - dt, rbore + 80),
                         (et - dt, rbore + 50)])
    for a in angles:
        disc = disc.cut(L.cylinder_x(6.75, et - 30, et + 10, (0, pcr * math.cos(a), pcr * math.sin(a))))
    wheel = rim.fuse(disc)

    # the hub: flange, barrel, the disc on its hat, four studs (no stud row: they are the hub's)
    hub = L.cylinder_x(P.v("hub_flange") / 2, -10, 0)
    hub = hub.fuse(L.cylinder_x(P.v("hub_barrel") / 2, -P.v("hub_len"), 22))
    dod = P.v("disc_od") / 2
    disc_r = L.revolve_xr([(-12 - P.v("disc_th"), 62), (-12, 62), (-12, dod), (-12 - P.v("disc_th"), dod)])
    hat = L.revolve_xr([(-12, 58), (-10, 58), (-10, 72), (-12, 72)])
    hub = hub.fuse(disc_r).fuse(hat)
    for a in angles:
        hub = hub.fuse(L.cylinder_x(P.v("nut_thread") / 2, -10, et + dt + 18,
                                    (0, pcr * math.cos(a), pcr * math.sin(a))))

    nuts = []
    for k, a in enumerate(angles):
        cy, cz = pcr * math.cos(a), pcr * math.sin(a)
        nut = _hex_x(P.v("nut_af"), 0, P.v("nut_h"), cy, cz)
        nut = nut.cut(L.cylinder_x(P.v("nut_thread") / 2, -1, P.v("nut_h") + 1, (0, cy, cz)))
        nuts.append(("part:PT526-%s#%d" % (c, k + 1), nut, "nut"))

    if rear:
        # the drum: open inboard; its face on the wheel side carries the studs
        ri, ro_d, dd = P.v("drum_id") / 2, P.v("drum_od") / 2, P.v("drum_depth")
        drum = L.revolve_xr([(-dd, ri), (-8, ri), (-8, 38), (0, 38), (0, ro_d - 20), (-6, ro_d),
                             (-dd, ro_d)])
        for a in angles:
            drum = drum.fuse(L.cylinder_x(P.v("nut_thread") / 2, -8, et + dt + 18,
                                          (0, pcr * math.cos(a), pcr * math.sin(a))))
        r_bp = P.v("bp_dia") / 2
        plate_ = L.revolve_xr([(-2, 40), (0, 40), (0, ri - 6), (-14, r_bp), (-16, r_bp), (-2, ri - 4)])
        # the shoes: two arcs inside the drum, on the plate; the wheel cylinder across their tops
        ro_s = ri - 0.5
        ri_s = ro_s - P.v("lining_t") - 4
        x0, x1 = 6.0, 6.0 + P.v("shoe_w")
        shoes = None
        for start in (15.0, 195.0):
            arc = L.revolve_xr([(x0, ri_s), (x1, ri_s), (x1, ro_s), (x0, ro_s)], 150.0)
            arc.rotate(L.V(0, 0, 0), L.V(1, 0, 0), start)
            shoes = arc if shoes is None else shoes.fuse(arc)
        wcyl = L.beam((x0 + 10, -32, ro_s - 20), (x0 + 10, 32, ro_s - 20), 30, P.v("wc_bore") + 10, up=(1, 0, 0))
        return {
            "PT046-" + c: [("part:PT046-" + c, shoes, "tyre")],
            "PT049-" + c: [("part:PT049-" + c, wcyl, "nut")],
            "PT047-" + c: [("part:PT047-" + c, drum, "hub")],
            "PT445-" + c: [("part:PT445-" + c, plate_, "steel")],
            "PT525-" + c: [("part:PT525-" + c, wheel, "wheel")],
            "PT530-" + c: [("part:PT530-" + c, tyre, "tyre")],
            "PT526-" + c: nuts,
        }
    # the caliper: a block astride the disc's edge, at cal_angle from the top towards the car's rear;
    # its frame is the disc's mid-plane, so the block straddles x 0
    th = math.radians(P.v("cal_angle"))
    rc = dod - P.v("cal_h") / 2 + 14
    cy, cz = -side * rc * math.sin(th), rc * math.cos(th)   # a left hub is turned rz 180: its -y is forward
    span = P.v("disc_th") + 2 * 28
    body = L.cylinder_x(P.v("cal_w") / 2, -span / 2, span / 2, (0, cy, cz))
    slot = L.cylinder_x(dod + 2, -P.v("disc_th") / 2 - 2, P.v("disc_th") / 2 + 2)
    keep = L.cylinder_x(rc + P.v("cal_h") / 2, -span, span)
    body = body.common(keep).cut(slot.cut(L.cylinder_x(dod - 30, -span, span)))
    # the pads: two plates either side of the disc under the caliper; the adapter inboard of them
    half_t = P.v("disc_th") / 2
    pads = None
    for sx in (-1, 1):
        a0, a1 = half_t + 0.5, half_t + 0.5 + P.v("pad_t")
        xa, xb = (a0, a1) if sx > 0 else (-a1, -a0)
        pad = L.revolve_xr([(xa, dod - 52), (xb, dod - 52), (xb, dod - 4), (xa, dod - 4)], 50.0)
        # centre the 50 deg arc on the caliper: revolve_xr starts at +z and turns towards -y
        pad.rotate(L.V(0, 0, 0), L.V(1, 0, 0), side * P.v("cal_angle") - 25)
        pads = pad if pads is None else pads.fuse(pad)
    adapter = L.beam((-half_t - 30, cy, cz), (-half_t - 12, cy, cz), P.v("cal_w") + 30, 40)
    return {
        "PT045-" + c: [("part:PT045-" + c, pads, "rail")],
        "PT496-" + c: [("part:PT496-" + c, adapter, "hub")],
        "PT042-" + c: [("part:PT042-" + c, hub, "hub")],
        "PT050-" + c: [("part:PT050-" + c, body, "nut")],
        "PT525-" + c: [("part:PT525-" + c, wheel, "wheel")],
        "PT530-" + c: [("part:PT530-" + c, tyre, "tyre")],
        "PT526-" + c: nuts,
    }
