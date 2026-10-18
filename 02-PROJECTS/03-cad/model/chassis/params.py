"""chassis/params.py - the FB's suspension, steering and rear axle: governing dimensions and parts (03-cad B01).

Pure python: read by the build (FreeCAD) and by export_scene (the scene and the record drafts). Every
number says how it is known and where from; NOTHING here is measured on the car (R11), so every part
is confirm. The hard points come from the factory's geometry where it gives one and from the FSM's
body checking holes (unibody/params.py reads the same ones); the rest are guesses sized to fit
between them, and say so. geometry.py builds every solid in the car's frame (CAR_FRAME).

Record: 00-CAR specs SP-1757 (steering geometry: king-pin 10 deg 44', camber offset 38 mm, caster
RH 4 deg 10' / LH 3 deg 40', trail 20 mm), SP-1460 / SP-1704 (front spring 123 mm coil, 12 mm
wire, free 325-327), SP-1467 / SP-1468 (front insert 559 / 381), SP-1511 (front bar 23 mm),
SP-1477 / SP-1478 / SP-1479 (rear spring 323.5 free, 10 mm wire, 105 coil), SP-1485 / SP-1486
(rear shock 527 / 340), SP-1495 (rear bar 18 mm), SP-1396 (propeller shaft 968 x 65, 12A),
SP-1423 (carrier case spread 185.4), SP-1798 (rear swing arm, S-053); 03-cad datums DT02, DT03,
DT10-DT13. Parts PT053, PT056, PT057, PT422, PT426, PT430, PT434, PT435, PT457, PT460-PT464,
PT484, PT488, PT489, PT491, PT505, PT508, PT512, PT514, PT517, PT518, PT521.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from partlib import Dim, Params, part  # noqa: E402
from unibody.params import params as body_params  # noqa: E402

FSM = "S-002 p.14-24 (FSM body checking dimensions)"
SIDES = (("L", -1), ("R", 1))


def params(dt):
    P = Params()
    B = body_params(dt)                     # the body's hard points have one home: unibody/params.py

    def d(key, value, how, source, note, parts, label):
        P[key] = Dim(round(value, 2), how, source, note, parts, label)

    def body(key, bkey, parts, label, delta=0.0, note=""):
        b = B[bkey]
        P[key] = Dim(round(b.value + delta, 2), b.how if not delta else "derived", "unibody %s (%s)" % (bkey, b.source),
                     note or b.note, parts, label)

    # ---- the front axle: wheel centre and the steering axis (factory geometry)
    d("track_f_half", dt["DT02"].num("x_mm"), "factory", "DT02 (SP-132)", "", ["PT056"], "front wheel centre, across")
    d("wheel_z", dt["DT02"].num("z_mm"), "derived", "DT02 (tyre size, unloaded)", "confirm at the ride height", ["PT056", "PT426"], "wheel centre height")
    d("kpi", 10.733, "factory", "SP-1757 (S-038 T:6)", "king-pin inclination 10 deg 44'", ["PT056"], "king-pin inclination (deg)")
    d("scrub", 38.0, "factory", "SP-1757 (camber offset)", "the steering axis meets the ground 38 inboard of the tyre's centre",
      ["PT056", "PT514"], "camber offset (scrub) at the ground")
    d("caster", 3.92, "factory", "SP-1757 (RH 4 deg 10', LH 3 deg 40')", "the mean of the two sides", ["PT056"], "caster (deg)")
    d("trail", 20.0, "factory", "SP-1757 (caster trail)", "the axis meets the ground 20 ahead of the contact patch", ["PT056"], "caster trail")
    body("strut_top_z", "strut_top", ["PT056", "PT508"], "strut top mount height", -14.0,
         "the tower's top less half the mount; with the factory axis it puts the mount 532 across, the FSM plan's tower 510")
    d("bj_z", 150.0, "guess", "", "the lower ball joint's centre", ["PT514"], "lower ball joint height")
    d("arm_pivot_x", 330.0, "guess", "", "the lower arm's inner pivot on the crossmember", ["PT514", "PT517"], "lower arm inner pivot, across")
    d("arm_pivot_z", 185.0, "guess", "", "", ["PT514", "PT517"], "lower arm inner pivot height")
    d("tr_front_y", 520.0, "guess", "SP-1506 (the rod's front nut A at its bracket); S-632 (an SA bay photo)",
      "the tension rod runs forward from the lower arm to its bracket (PT520); the photo shows it reaching almost to the core support's floor",
      ["PT518"], "tension rod front end, lengthwise")
    d("tr_front_x", 420.0, "guess", "", "", ["PT518"], "tension rod front end, across")
    d("strut_d", 52.0, "guess", "", "the strut housing tube", ["PT056"], "strut tube diameter")
    d("rod_d", 20.0, "guess", "", "the damper rod above the housing", ["PT503"], "damper rod diameter")
    d("seat_z", 520.0, "guess", "", "the lower spring seat on the strut", ["PT505"], "front lower spring seat height")
    d("seat_d", 150.0, "guess", "", "", ["PT505"], "front spring seat diameter")
    d("fspring_d", 123.0, "factory", "SP-1460 (coil diameters 123 and 65)", "taken as the mean coil diameter", ["PT505"], "front coil diameter")
    d("fspring_wire", 12.0, "factory", "SP-1704 (1985)", "", ["PT505"], "front spring wire diameter")
    d("fspring_free", 326.0, "factory", "SP-1704 / SP-1457 / SP-1458 (325-334.5)", "free; installed it is shorter", ["PT505"], "front spring free length")
    d("insert_ext", 559.0, "catalogue", "SP-1467 (KYB 363010)", "the replacement insert, extended", ["PT503"], "front insert extended length")
    d("insert_comp", 381.0, "catalogue", "SP-1468", "", ["PT503"], "front insert compressed length")
    d("karm_len", 140.0, "guess", "", "the knuckle arm, forward from the strut's foot to the tie-rod end (front steer)", ["PT512"], "knuckle arm length")
    d("fbar_d", 23.0, "factory", "SP-1511", "", ["PT521"], "front stabilizer bar diameter")
    d("fbar_y", 230.0, "guess", "", "the bar's cross run ahead of the crossmember", ["PT521"], "front bar cross run, lengthwise")
    # ---- the crossmember and the steering linkage (guesses until M03's photos)
    d("xm_half", dt["DT10"].num("x_mm") + 40.0, "derived", "DT10 (holes A 800 apart) + half a rail", "bolted under the front rails", ["PT517"], "crossmember half-length")
    d("xm_y", -20.0, "guess", "", "the crossmember's centre, just behind the axle line", ["PT517"], "crossmember centre, lengthwise")
    d("xm_top_z", 250.0, "guess", "", "where it meets the rails' bottom", ["PT517"], "crossmember top at the rails")
    d("xm_low_z", 150.0, "guess", "", "its middle, dropped under the engine", ["PT517"], "crossmember bottom in the middle")
    d("link_y", 170.0, "guess", "S-002 10A-2 (the structural view: the centre link in front of the gear box)",
      "front steer: the centre link ahead of the axle and the crossmember - the 12A's pan fills the space behind the axle at the linkage's "
      "height, so it cannot be there (was -170, rear steer, 2026-10-17)", ["PT488", "PT491"], "centre link, lengthwise")
    d("link_z", 200.0, "guess", "", "", ["PT488", "PT491"], "centre link height")
    d("link_half", 300.0, "guess", "", "the pitman and idler arms' ball joints", ["PT488"], "centre link half-length")
    d("box_x", -370.0, "guess", "", "on the left rail's inner face (left-hand drive)", ["PT053"], "steering box, across")
    d("box_y", 120.0, "guess", "S-002 10A-2", "on the left rail ahead of the crossmember, its pitman arm down to the centre link (was -150)",
      ["PT053"], "steering box, lengthwise")
    d("box_z", 330.0, "guess", "", "", ["PT053"], "steering box height")
    # ---- the rear axle (factory track and wheelbase; the links' body ends are the FSM's holes)
    d("track_r_half", dt["DT03"].num("x_mm"), "factory", "DT03 (SP-132)", "", ["PT426", "PT430"], "rear wheel centre, across")
    d("axle_y", dt["DT03"].num("y_mm"), "factory", "DT03 (SP-131)", "", ["PT426"], "rear axle, lengthwise")
    d("et", 20.0, "catalogue", "SP-1520 (ET 20)", "the drum's mounting face is ET outboard of the wheel's centre plane", ["PT430"], "wheel offset")
    d("tube_d", 70.0, "guess", "", "the casing's axle tubes", ["PT426"], "axle tube diameter")
    d("banjo_d", 270.0, "guess", "", "the casing's centre ring round the crown wheel", ["PT426"], "axle casing centre diameter")
    d("case_spread", 185.45, "factory", "SP-1423 (185.428-185.500)", "between the side-bearing cap pilots; sizes the carrier's body", ["PT434"], "carrier case spread")
    d("pinion_drop", 30.0, "guess", "", "the hypoid pinion's axis below the axle's", ["PT434", "PT435", "PT422"], "pinion offset below the axle")
    d("nose_len", 290.0, "guess", "", "the axle centre to the companion flange's face", ["PT434", "PT435"], "carrier nose length")
    body("y_a", "y_a", ["PT460", "PT461", "PT462"], "hole A forward of the front axle")
    body("z_datum", "z_datum", ["PT460", "PT461", "PT462"], "underbody datum above the ground")
    body("a_to_e", "a_to_e", ["PT461"], "hole A to hole E, lengthwise")
    body("e_half", "e_half", ["PT461"], "hole E, across")
    body("e_z_rel", "e_z_rel", ["PT461"], "hole E above the datum")
    body("a_to_f", "a_to_f", ["PT460"], "hole A to hole F, lengthwise")
    d("f_half", dt["DT13"].num("x_mm"), "factory", "DT13 (SP-238)", "", ["PT460"], "hole F, across")
    body("f_z_rel", "f_z_rel", ["PT460"], "hole F above the datum")
    d("ll_axle_z", 210.0, "guess", "", "the lower link's bracket under the casing", ["PT461"], "lower link axle end height")
    d("ul_axle_z", 395.0, "guess", "", "the upper link's bracket above the casing. With the holes as read, the links' side-view lines "
      "do not meet 28 in ahead of the axle as S-053 (SP-1798) says: one of the readings is wrong - the holes under the car settle it",
      ["PT460"], "upper link axle end height")
    d("ul_axle_x", 440.0, "guess", "", "", ["PT460"], "upper link axle end, across")
    d("watt_y", -150.0, "guess", "", "the Watt link's centre pivot behind the axle, on the casing's cover", ["PT463"], "Watt pivot behind the axle")
    d("watt_r", 70.0, "guess", "", "the centre bracket's arms, pivot to each arm's eye", ["PT463"], "Watt centre bracket radius")
    d("watt_body_x", dt["DT12"].num("x_mm"), "factory", "DT12 (holes C 890 apart)", "read as the Watt arms' body pivots, across", ["PT462"], "Watt arm body pivot, across")
    d("rspring_x", 480.0, "guess", "", "the spring perch on the casing", ["PT057"], "rear spring, across")
    d("rspring_d", 105.0, "factory", "SP-1479", "", ["PT057"], "rear coil diameter")
    d("rspring_wire", 10.0, "factory", "SP-1478", "", ["PT057"], "rear spring wire diameter")
    d("rspring_free", 323.5, "factory", "SP-1477 (1982)", "", ["PT057"], "rear spring free length")
    body("rspring_top_z", "rear_floor_z", ["PT057"], "rear spring upper seat height", 0.0, "the upper seat under the cargo floor")
    d("shock_ext", 527.0, "catalogue", "SP-1485 (KYB 343140)", "", ["PT457"], "rear shock extended length")
    d("shock_comp", 340.0, "catalogue", "SP-1486", "", ["PT457"], "rear shock compressed length")
    d("shock_x", 560.0, "guess", "", "", ["PT457"], "rear shock, across")
    d("rbar_d", 18.0, "factory", "SP-1495", "", ["PT464"], "rear stabilizer bar diameter")
    d("prop_len", 968.0, "factory", "SP-1396 (12A vehicle)", "the 12A car's shaft; the BP swap's is 01-engine's", ["PT422"], "propeller shaft length")
    d("prop_d", 65.0, "factory", "SP-1396", "", ["PT422"], "propeller shaft tube diameter")
    d("prop_rise", 60.0, "guess", "", "the gearbox output above the pinion flange", ["PT422"], "propeller shaft rise, rear to front")
    return P


def check(P):
    out = []
    if not 0 < P.v("kpi") < 20:
        out.append("kpi %.2f deg is not a king-pin inclination" % P.v("kpi"))
    if P.v("seat_z") >= P.v("strut_top_z") - 150:
        out.append("the front spring has no room between seat_z and the top mount")
    return out


# ---------------------------------------------------------------------------- hard points --
def axis(P, s):
    """The front steering axis on side s: (top mount, ball joint, the point at the wheel centre's
    height), car frame. It meets the ground `scrub` inboard of the tyre and `trail` ahead of it."""
    k, c = math.tan(math.radians(P.v("kpi"))), math.tan(math.radians(P.v("caster")))
    xg, yg = P.v("track_f_half") - P.v("scrub"), P.v("trail")

    def at(z):
        return (s * (xg - z * k), yg - z * c, z)
    return at(P.v("strut_top_z")), at(P.v("bj_z")), at(P.v("wheel_z"))


def rear_points(P):
    ya, zd = P.v("y_a"), P.v("z_datum")
    return {"E": (P.v("e_half"), ya - P.v("a_to_e"), zd + P.v("e_z_rel")),
            "F": (P.v("f_half"), ya - P.v("a_to_f"), zd + P.v("f_z_rel"))}


def parts(P):
    conf = "every dimension: the hard points are factory or FSM readings, the shapes guesses (R11)"
    out = []

    def add(pid, record, name, origin, dims, system, made="guess", src="chassis/params.py", place="", mate=None,
            colour="rail", zone="underbody", side=None, note="", confirm=conf):
        out.append(part(pid, record, name=name, kind="part", origin=origin, made_from=made, source=src,
                        place_from=place or "the car's frame (chassis/params.py hard points)", dims=dims, mate=mate,
                        colour=colour, zone=zone, side=side, system=system,
                        origin_note="the part's reference point in the car's frame; its glb is built there",
                        confirm_text=confirm, note=note))

    def m(to, apart, kind="bolted", fasteners=()):
        return {"to": to, "kind": kind, "fasteners": list(fasteners), "apart": tuple(apart), "offset": ""}

    xm_y, za = P.v("xm_y"), P.v("arm_pivot_z")
    add("PT517", "PT517", "Front crossmember", (0.0, xm_y, P.v("xm_top_z")),
        ["xm_half", "xm_y", "xm_top_z", "xm_low_z", "arm_pivot_x", "arm_pivot_z"], "suspension",
        mate=m("PT704", (0, 0, -300)), zone="engine_bay", note="the engine mounts' and the lower arms' carrier")
    add("PT521", "PT521", "Front stabilizer bar", (0.0, P.v("fbar_y"), 230.0), ["fbar_d", "fbar_y"], "suspension",
        made="factory", src="SP-1511; chassis/params.py", mate=m("PT704", (0, 150, -250)), zone="engine_bay")
    add("PT488", "PT488", "Steering centre link", (0.0, P.v("link_y"), P.v("link_z")),
        ["link_y", "link_z", "link_half"], "steering", mate=m("PT484", (0, -80, -150), kind="pivot"), zone="engine_bay")
    add("PT053", "PT053", "Steering gear box", (P.v("box_x"), P.v("box_y"), P.v("box_z")),
        ["box_x", "box_y", "box_z"], "steering", mate=m("PT704", (-150, 0, 0)), zone="engine_bay",
        note="recirculating ball, on the left rail; its place is M03 item 7's to measure", colour="hub")
    add("PT484", "PT484", "Pitman arm", (P.v("box_x"), P.v("box_y"), P.v("box_z") - 60),
        ["box_x", "box_y", "box_z", "link_half"], "steering", mate=m("PT053", (0, 0, -120), kind="pressed"), zone="engine_bay")
    add("PT489", "PT489", "Steering idler arm", (-P.v("box_x"), P.v("box_y"), P.v("box_z")),
        ["box_x", "box_y", "link_half"], "steering", mate=m("PT704", (150, 0, 0)), zone="engine_bay")
    for sd, s in SIDES:
        top, bj, wc = axis(P, s)
        nm = "left" if s < 0 else "right"
        add("PT056-" + sd, "PT056", "Front strut and knuckle, %s" % nm, top,
            ["kpi", "scrub", "caster", "trail", "strut_top_z", "strut_d", "insert_ext", "insert_comp", "wheel_z", "track_f_half"],
            "suspension", made="factory", src="SP-1757, SP-1467; chassis/params.py", mate=m("PT704", (0, 0, 250)),
            zone="corners", side=sd, colour="steel",
            note="the strut housing, its spindle and the insert's rod; the hub (PT042) turns on the spindle")
        add("PT508-" + sd, "PT508", "Front strut mounting block, %s" % nm, top, ["strut_top_z"], "suspension",
            mate=m("PT056-" + sd, (0, 0, 120)), zone="corners", side=sd, colour="tyre")
        for pid, what, col in (("PT503", "Front strut damper insert", "steel"), ("PT506", "Front spring upper seat", "rail"),
                               ("PT507", "Front spring rubber seat", "tyre"), ("PT511", "Front bound bumper", "tyre"),
                               ("PT509", "Front strut damper cap", "nut")):
            add(pid + "-" + sd, pid, "%s, %s" % (what, nm), top, ["strut_top_z", "insert_ext", "insert_comp", "strut_d", "rod_d", "seat_z",
                "fspring_d"], "suspension", made="catalogue" if pid == "PT503" else "guess", src="SP-1467, SP-1468; chassis/params.py",
                mate=m("PT056-" + sd, (0, 0, 200 if pid != "PT503" else 300), kind="fits-in"), zone="corners", side=sd, colour=col)
        add("PT505-" + sd, "PT505", "Front coil spring, %s" % nm, top,
            ["fspring_d", "fspring_wire", "fspring_free", "seat_z", "seat_d"], "suspension", made="factory",
            src="SP-1460, SP-1704; chassis/params.py", mate=m("PT056-" + sd, (s * 120, 0, 60), kind="sits-on"),
            zone="corners", side=sd, colour="nut")
        add("PT512-" + sd, "PT512", "Steering knuckle arm, %s" % nm, bj, ["karm_len", "bj_z"], "suspension",
            mate=m("PT056-" + sd, (0, -100, 0)), zone="corners", side=sd)
        add("PT514-" + sd, "PT514", "Front lower arm and ball joint, %s" % nm, (s * P.v("arm_pivot_x"), xm_y, za),
            ["arm_pivot_x", "arm_pivot_z", "bj_z", "scrub"], "suspension", mate=m("PT517", (s * 80, 0, -80), kind="pivot"),
            zone="corners", side=sd)
        add("PT518-" + sd, "PT518", "Tension rod, %s" % nm, (s * P.v("tr_front_x"), P.v("tr_front_y"), 200.0),
            ["tr_front_x", "tr_front_y"], "suspension", src="SP-1506; chassis/params.py",
            mate=m("PT514-" + sd, (0, 120, -40)), zone="corners", side=sd)
        add("PT491-" + sd, "PT491", "Tie rod, %s" % nm, (s * (P.v("link_half") - 10), P.v("link_y"), P.v("link_z")),
            ["link_half", "link_y", "link_z", "karm_len"], "steering", mate=m("PT488", (s * 60, 0, -60), kind="pivot"),
            zone="engine_bay", side=sd)
    # ---- the rear axle and its links
    ay, wz = P.v("axle_y"), P.v("wheel_z")
    add("PT426", "PT426", "Rear axle casing", (0.0, ay, wz), ["track_r_half", "axle_y", "tube_d", "banjo_d"], "driveline",
        mate=m("PT704", (0, 0, -350)), zone="underbody", colour="hub", note="banjo casing with its tubes, spring perches and link brackets")
    add("PT434", "PT434", "Differential carrier", (0.0, ay + P.v("banjo_d") / 2 - 20, wz - P.v("pinion_drop")),
        ["case_spread", "pinion_drop", "nose_len", "banjo_d"], "driveline", made="factory", src="SP-1423; chassis/params.py",
        mate=m("PT426", (0, 250, 0)), zone="underbody", colour="hub")
    add("PT435", "PT435", "Differential companion flange", (0.0, ay + P.v("nose_len"), wz - P.v("pinion_drop")),
        ["nose_len", "pinion_drop"], "driveline", mate=m("PT434", (0, 60, 0)), zone="underbody", colour="nut")
    add("PT422", "PT422", "Propeller shaft (12A)", (0.0, ay + P.v("nose_len"), wz - P.v("pinion_drop")),
        ["prop_len", "prop_d", "prop_rise", "nose_len"], "driveline", made="factory", src="SP-1396; chassis/params.py",
        mate=m("PT435", (0, 0, -200)), zone="underbody", colour="steel",
        note="the 12A car's; the BP swap's shaft is 01-engine BP09")
    add("PT463", "PT463", "Watt link centre bracket", (0.0, ay + P.v("watt_y"), wz), ["watt_y", "watt_r"], "suspension",
        mate=m("PT426", (0, -120, 0), kind="pivot"), zone="underbody")
    add("PT464", "PT464", "Rear stabilizer bar", (0.0, ay + 110, wz - 40), ["rbar_d"], "suspension", made="factory",
        src="SP-1495; chassis/params.py", mate=m("PT426", (0, 150, -100)), zone="underbody")
    for sd, s in SIDES:
        nm = "left" if s < 0 else "right"
        add("PT430-" + sd, "PT430", "Rear axle shaft, %s" % nm, (s * (P.v("track_r_half") + P.v("et") - 8), ay, wz),
            ["track_r_half", "et", "tube_d"], "driveline", mate=m("PT426", (s * 500, 0, 0), kind="fits-in"),
            zone="underbody", side=sd, colour="nut")
        add("PT461-" + sd, "PT461", "Rear lower link, %s" % nm, (s * P.v("e_half"), rear_points(P)["E"][1], rear_points(P)["E"][2]),
            ["a_to_e", "e_half", "e_z_rel", "ll_axle_z", "y_a", "z_datum"], "suspension", made="factory", src=FSM + "; chassis/params.py",
            mate=m("PT426", (0, 150, -120), kind="pivot"), zone="underbody", side=sd)
        add("PT460-" + sd, "PT460", "Rear upper link, %s" % nm, (s * P.v("f_half"), rear_points(P)["F"][1], rear_points(P)["F"][2]),
            ["a_to_f", "f_half", "f_z_rel", "ul_axle_z", "ul_axle_x", "y_a", "z_datum"], "suspension", made="factory",
            src="DT13, " + FSM + "; chassis/params.py", mate=m("PT426", (0, 150, 120), kind="pivot"), zone="underbody", side=sd)
        add("PT462-" + sd, "PT462", "Watt link arm, %s" % nm, (s * P.v("watt_body_x"), ay + P.v("watt_y"), wz + s * P.v("watt_r")),
            ["watt_body_x", "watt_y", "watt_r"], "suspension", src="DT12; chassis/params.py",
            mate=m("PT463", (s * 120, -60, 0), kind="pivot"), zone="underbody", side=sd)
        add("PT057-" + sd, "PT057", "Rear coil spring, %s" % nm, (s * P.v("rspring_x"), ay, P.v("rspring_top_z")),
            ["rspring_x", "rspring_d", "rspring_wire", "rspring_free", "rspring_top_z"], "suspension", made="factory",
            src="SP-1477, SP-1478, SP-1479; chassis/params.py", mate=m("PT426", (s * 60, 0, 150), kind="sits-on"),
            zone="underbody", side=sd, colour="nut")
        add("PT457-" + sd, "PT457", "Rear shock absorber, %s" % nm, (s * P.v("shock_x"), ay - 90, 600.0),
            ["shock_x", "shock_ext", "shock_comp"], "suspension", made="catalogue", src="SP-1485, SP-1486; chassis/params.py",
            mate=m("PT426", (s * 80, -80, 120)), zone="underbody", side=sd, colour="tyre")
    return out
