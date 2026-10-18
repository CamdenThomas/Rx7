"""chassis/geometry.py - the suspension, steering and rear axle's solids, built in the car's frame (FreeCAD only).

build(P) -> {part id: [(node name, shape, colour)]}; P is chassis/params.py's. CAR_FRAME: every solid
is drawn where it sits on the car and fc_run moves it to its part's own frame. Rough shapes from the
hard points and sizes in params.py (round bars, boxes, coils), each part one or a few solids.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import partlib as L  # noqa: E402
from chassis.params import SIDES, axis, rear_points  # noqa: E402

CAR_FRAME = True


def _lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _along(a, b, dist):
    """The point dist from a towards b."""
    ln = math.dist(a, b)
    return _lerp(a, b, dist / ln)


def build(P):
    out = {}
    wz = P.v("wheel_z")
    # ---------------------------------------------------------------- the front crossmember
    xh, xy = P.v("xm_half"), P.v("xm_y")
    zt, zl = P.v("xm_top_z"), P.v("xm_low_z")
    path = [(-xh, xy, zt - 30), (-xh + 120, xy, zl + 40), (xh - 120, xy, zl + 40), (xh, xy, zt - 30)]
    xm = L.box_tube(path, 110, 80, 2.5)
    for s in (-1, 1):                               # the lower arm pivot brackets
        x = s * P.v("arm_pivot_x")
        xm = xm.fuse(L.beam((x, xy - 45, P.v("arm_pivot_z")), (x, xy + 45, P.v("arm_pivot_z")), 40, 50))
        xm = xm.fuse(L.beam((s * xh, xy - 55, zt - 30), (s * xh, xy + 55, zt - 30), 90, 14))   # the rail pad
    out["PT517"] = [("part:PT517", xm, "rail")]

    # ---------------------------------------------------------------- the front corners
    for sd, s in SIDES:
        top, bj, wc = axis(P, s)
        # the strut: housing tube from the knuckle up to the spring seat, rod to the top mount
        seat = _lerp(bj, top, (P.v("seat_z") - bj[2]) / (top[2] - bj[2]))
        foot = _lerp(bj, top, (wz - 70 - bj[2]) / (top[2] - bj[2]))
        strut = L.rod(foot, seat, P.v("strut_d") / 2)
        strut = strut.fuse(L.rod(seat, _along(top, seat, 25), P.v("rod_d") / 2))
        dvec = tuple(top[i] - bj[i] for i in range(3))
        n = math.sqrt(sum(c * c for c in dvec))
        seat_plate = L.rod(seat, tuple(seat[i] + dvec[i] / n * 4 for i in range(3)), P.v("seat_d") / 2)
        strut = strut.fuse(seat_plate)
        # the knuckle: a block from the foot down to the ball joint, the spindle out to the hub
        strut = strut.fuse(L.beam(foot, (bj[0], bj[1], bj[2] + 18), 70, 60))
        hub_in = s * (P.v("track_f_half") + 20 - 95)            # the hub barrel's inner end (corner params)
        strut = strut.fuse(L.rod((wc[0], 0.0, wz), (hub_in + s * 40, 0.0, wz), 17))
        strut = strut.fuse(L.beam((wc[0], 0.0, wz), (foot[0], foot[1], foot[2]), 60, 60))
        out["PT056-" + sd] = [("part:PT056-" + sd, strut, "steel")]
        # the strut's own pieces: the insert inside the housing, the seats, the bump stop on the rod, the cap on top
        ins_top = _along(seat, top, 10)
        o_ins = L.rod(_along(seat, foot, P.v("insert_comp") - 80), ins_top, P.v("strut_d") / 2 - 6)
        out["PT503-" + sd] = [("part:PT503-" + sd, o_ins, "steel")]
        spr_top0 = _along(top, seat, 32)
        out["PT506-" + sd] = [("part:PT506-" + sd, L.rod(spr_top0, _along(spr_top0, seat, 5), P.v("fspring_d") / 2 + 12), "rail")]
        out["PT507-" + sd] = [("part:PT507-" + sd, L.rod(_along(seat, top, 4), _along(seat, top, 12), P.v("fspring_d") / 2 + 8), "tyre")]
        out["PT511-" + sd] = [("part:PT511-" + sd, L.rod(_along(top, seat, 60), _along(top, seat, 130), 22), "tyre")]
        out["PT509-" + sd] = [("part:PT509-" + sd, L.rod(_along(top, seat, -15), _along(top, seat, -45), 35), "nut")]
        # the top mount: a rubber block under the tower
        out["PT508-" + sd] = [("part:PT508-" + sd, L.rod(_along(top, seat, -15), _along(top, seat, 25), 65), "tyre")]
        # the spring: from the seat to under the top mount
        spr_top = _along(top, seat, 32)
        out["PT505-" + sd] = [("part:PT505-" + sd, L.coil(_along(seat, top, 4), spr_top, P.v("fspring_d"),
                                                            P.v("fspring_wire"), 6.5), "nut")]
        # the knuckle arm: from the knuckle's foot, rearward and a little inboard, to the tie-rod end
        k_end = (s * (abs(bj[0]) - 40), bj[1] + P.v("karm_len"), P.v("link_z"))       # front steer: the arm points forward
        out["PT512-" + sd] = [("part:PT512-" + sd, L.beam((bj[0], bj[1] + 20, bj[2] + 40), k_end, 30, 22), "rail")]
        # the lower arm: inner pivot to the ball joint, the ball joint itself
        piv = (s * P.v("arm_pivot_x"), xy, P.v("arm_pivot_z"))
        arm = L.beam(piv, bj, 50, 32).fuse(L.ball(bj, 24))
        out["PT514-" + sd] = [("part:PT514-" + sd, arm, "rail")]
        # the tension rod: from the arm's outer third, forward to its bracket
        tr0 = _lerp(piv, bj, 0.7)
        tr1 = (s * P.v("tr_front_x"), P.v("tr_front_y"), 200.0)
        out["PT518-" + sd] = [("part:PT518-" + sd, L.rod(tr0, tr1, 11).fuse(L.rod(_along(tr1, tr0, -10), _along(tr1, tr0, 30), 30)), "rail")]
        # the tie rod: from the centre link's end out to the knuckle arm
        t0 = (s * (P.v("link_half") - 10), P.v("link_y"), P.v("link_z"))
        out["PT491-" + sd] = [("part:PT491-" + sd, L.rod(t0, k_end, 8).fuse(L.ball(k_end, 16)).fuse(L.ball(t0, 16)), "nut")]
    # the front bar: across ahead of the crossmember, arms back to the lower arms
    fy = P.v("fbar_y")
    ends = []
    for s in (-1, 1):
        _, bj, _ = axis(P, s)
        piv = (s * P.v("arm_pivot_x"), xy, P.v("arm_pivot_z"))
        ends.append(_lerp(piv, bj, 0.75))
    fpath = [(ends[0][0], ends[0][1] + 30, ends[0][2] + 60), (-420, fy, 240), (420, fy, 240),
             (ends[1][0], ends[1][1] + 30, ends[1][2] + 60)]
    out["PT521"] = [("part:PT521", L.rods(fpath, P.v("fbar_d") / 2), "rail")]

    # ---------------------------------------------------------------- the steering linkage
    bx, by, bz = P.v("box_x"), P.v("box_y"), P.v("box_z")
    box = L.beam((bx, by + 70, bz), (bx, by - 70, bz), 95, 110).fuse(L.rod((bx, by + 70, bz + 20), (bx - 10, by + 160, bz + 120), 22))
    out["PT053"] = [("part:PT053", box, "hub")]
    lh, ly, lz = P.v("link_half"), P.v("link_y"), P.v("link_z")
    out["PT484"] = [("part:PT484", L.beam((bx, by, bz - 50), (-lh, ly, lz + 10), 40, 22), "rail")]
    out["PT489"] = [("part:PT489", L.beam((-bx, by, bz - 40), (lh, ly, lz + 10), 36, 20).fuse(L.rod((-bx, by, bz - 40), (-bx, by, bz + 40), 25)), "rail")]
    out["PT488"] = [("part:PT488", L.beam((-lh - 20, ly, lz), (lh + 20, ly, lz), 30, 30), "rail")]

    # ---------------------------------------------------------------- the rear axle
    ay, xr = P.v("axle_y"), P.v("track_r_half")
    tr = P.v("tube_d") / 2
    flange_x = xr + P.v("et") - 8 - 8                          # the casing's flange, inboard of the shaft's
    casing = L.cylinder_x(tr, -flange_x + 40, flange_x - 40, (0, ay, wz))
    casing = casing.fuse(L.rod((0, ay - 60, wz), (0, ay + 60, wz), P.v("banjo_d") / 2))
    for s in (-1, 1):
        casing = casing.fuse(L.cylinder_x(tr + 12, flange_x - 40 if s > 0 else -flange_x, flange_x if s > 0 else -flange_x + 40, (0, ay, wz)))
        casing = casing.fuse(L.beam((s * (flange_x - 4), ay, wz - 75), (s * (flange_x - 4), ay, wz + 75), 8, 150))   # the brake flange
        casing = casing.fuse(L.rod((s * P.v("rspring_x"), ay, wz + tr - 5), (s * P.v("rspring_x"), ay, wz + tr + 8), P.v("rspring_d") / 2 + 10))
    out["PT426"] = [("part:PT426", casing, "hub")]
    pz = wz - P.v("pinion_drop")
    nose0 = (0, ay + P.v("banjo_d") / 2 - 30, pz)
    nose1 = (0, ay + P.v("nose_len") - 30, pz)
    carrier = L.rod(nose0, nose1, 70).fuse(L.rod(_along(nose0, nose1, -40), nose0, P.v("case_spread") / 2 + 25))
    out["PT434"] = [("part:PT434", carrier, "hub")]
    fl0, fl1 = (0, ay + P.v("nose_len") - 30, pz), (0, ay + P.v("nose_len"), pz)
    out["PT435"] = [("part:PT435", L.rod(fl0, fl1, 48), "nut")]
    # the propeller shaft: forward from the flange, rising to the gearbox output
    p0 = (0, ay + P.v("nose_len"), pz)
    p1 = (0, p0[1] + P.v("prop_len"), pz + P.v("prop_rise"))
    prop = L.rod(_along(p0, p1, 60), _along(p1, p0, 60), P.v("prop_d") / 2)
    for a, b in ((p0, p1), (p1, p0)):
        prop = prop.fuse(L.rod(a, _along(a, b, 60), 38))
    out["PT422"] = [("part:PT422", prop, "steel")]
    for sd, s in SIDES:
        x0 = s * (xr + P.v("et") - 8)
        shaft = L.cylinder_x(15, min(x0, s * 60), max(x0, s * 60), (0, ay, wz))
        shaft = shaft.fuse(L.cylinder_x(62, min(x0, x0 - s * 8), max(x0, x0 - s * 8), (0, ay, wz)))
        out["PT430-" + sd] = [("part:PT430-" + sd, shaft, "nut")]
        rp = rear_points(P)
        e = (s * rp["E"][0], rp["E"][1], rp["E"][2])
        f = (s * rp["F"][0], rp["F"][1], rp["F"][2])
        ll_end = (s * P.v("e_half"), ay - 20, P.v("ll_axle_z"))
        ul_end = (s * P.v("ul_axle_x"), ay - 10, P.v("ul_axle_z"))
        out["PT461-" + sd] = [("part:PT461-" + sd, L.beam(e, ll_end, 40, 30).fuse(L.rod((e[0] - 25, e[1], e[2]), (e[0] + 25, e[1], e[2]), 25)), "rail")]
        out["PT460-" + sd] = [("part:PT460-" + sd, L.beam(f, ul_end, 36, 28).fuse(L.rod((f[0] - 22, f[1], f[2]), (f[0] + 22, f[1], f[2]), 22)), "rail")]
        wy = ay + P.v("watt_y")
        w_in = (0, wy, wz + s * P.v("watt_r"))
        w_out = (s * P.v("watt_body_x"), wy, wz + s * P.v("watt_r"))
        out["PT462-" + sd] = [("part:PT462-" + sd, L.beam(w_in, w_out, 34, 26), "rail")]
        sx = s * P.v("rspring_x")
        out["PT057-" + sd] = [("part:PT057-" + sd, L.coil((sx, ay, wz + tr + 8), (sx, ay, P.v("rspring_top_z")), P.v("rspring_d"),
                                                          P.v("rspring_wire"), 6.0), "nut")]
        sh0 = (s * P.v("shock_x"), ay - 90, wz - 60)
        sh1 = (s * (P.v("shock_x") - 30), ay - 120, wz - 60 + 0.5 * (P.v("shock_ext") + P.v("shock_comp")))
        shock = L.rod(sh0, _lerp(sh0, sh1, 0.62), 25).fuse(L.rod(_lerp(sh0, sh1, 0.55), sh1, 8))
        out["PT457-" + sd] = [("part:PT457-" + sd, shock, "tyre")]
    # the Watt centre bracket and the rear bar
    wy = ay + P.v("watt_y")
    wr = P.v("watt_r")
    crank = L.beam((0, wy, wz - wr - 15), (0, wy, wz + wr + 15), 60, 22).fuse(L.rod((0, wy + 20, wz), (0, ay - 40, wz), 18))
    out["PT463"] = [("part:PT463", crank, "rail")]
    by_ = ay + 110
    rpath = [(-520, by_ + 170, wz + 60), (-500, by_, wz - 40), (500, by_, wz - 40), (520, by_ + 170, wz + 60)]
    out["PT464"] = [("part:PT464", L.rods(rpath, P.v("rbar_d") / 2), "rail")]
    return out
