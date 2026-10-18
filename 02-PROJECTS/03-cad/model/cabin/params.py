"""cabin/params.py - the FB's cabin fittings: seats, steering wheel and column, pedals, dash, consoles (03-cad B01).

Pure python: read by the build (FreeCAD) and by export_scene. The body's figures come from
unibody/params.py (one home); the cabin's own are guesses fitted between them and the few published
ones, and say so. NOTHING here is measured on the car (R11): every part is confirm. geometry.py builds
every solid in the car's frame (CAR_FRAME).

Record: 00-CAR specs SP-1919 (steering wheel 381 x 89 grip, S-629), SP-1920 (front interior: head-
room 940, hip room 1245, shoulder room 1295, legroom 1041, S-630), SP-1361 (brake pedal 190 above the
floor), SP-1074 (the accelerator 42 below the brake pedal); parts PT891 / PT878 (front seats),
PT469 (steering wheel), PT988 (steering column), PT553 (brake pedal), PT164 (accelerator pedal),
PT823 (dash crash pad), PT614 (instrument cluster), PT853 (front console), PT861 (rear console),
PT410 (selector lever), PT202 (heater unit), PT949 (storage boxes).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from partlib import Dim, Params, part  # noqa: E402
from unibody.params import params as body_params  # noqa: E402
from chassis.params import params as chassis_params  # noqa: E402


def params(dt):
    P = Params()
    B = body_params(dt)

    def d(key, value, how, source, note, parts, label):
        P[key] = Dim(round(value, 2), how, source, note, parts, label)

    def body(key, bkey, parts, label, delta=0.0, note=""):
        b = B[bkey]
        P[key] = Dim(round(b.value + delta, 2), b.how if not delta else "derived", "unibody %s (%s)" % (bkey, b.source),
                     note or b.note, parts, label)

    body("floor_z", "z_datum", ["PT891", "PT878", "PT553"], "front floor top", B.v("floor_rel") + 1.0,
         "the datum line plus the floor's height above it and the sheet")
    C = chassis_params(dt)
    for k in ("box_x", "box_y", "box_z"):                # the gear box the column's shaft reaches (chassis owns it)
        P[k] = Dim(C[k].value, C[k].how, "chassis %s (%s)" % (k, C[k].source), C[k].note, ["PT988"], C[k].label)
    body("ws_base_y", "ws_base_y", ["PT823"], "windshield base, lengthwise")
    body("ws_base_z", "ws_base_z", ["PT823"], "windshield base height")
    body("firewall_y", "firewall_y", ["PT823", "PT202", "PT553"], "firewall, lengthwise")
    body("kick_y", "kick_y", ["PT949", "PT861"], "floor kick-up, lengthwise")
    body("rear_floor_z", "rear_floor_z", ["PT949"], "rear (cargo) floor height")
    body("sill_in", "sill_in", ["PT823", "PT891"], "sill inner face, across")
    body("tunnel_top", "tunnel_top", ["PT853", "PT861"], "tunnel width at the top")
    body("tunnel_h", "tunnel_h", ["PT853", "PT861"], "tunnel height")
    d("seat_x", 351.0, "found", "found model rx7-mk1-1978-dae-camden (its steering wheel's centre); SP-1920", "each seat's centreline, on the steering wheel's; the console between",
      ["PT891", "PT878", "PT469", "PT988", "PT553"], "seat centreline, across")
    d("h_point_z", 390.0, "derived", "SP-1920 (headroom 940) against the roof liner (DT06 less 30)",
      "the hip point: the liner at about 1230 less 940 plus SAE's 102", ["PT891", "PT878"], "hip point height")
    d("h_point_y", -1480.0, "found", "found model rx7-mk1-1978-dae-camden (an SA, its seats profiled at the driver's centreline)", "about 100 ahead of the backrest's foot (y -1575); the guess was -1640",
      ["PT891", "PT878"], "hip point, lengthwise")
    d("cushion_w", 500.0, "guess", "SP-1920 (hip room 1245 for two)", "", ["PT891", "PT878"], "seat cushion width")
    d("cushion_l", 430.0, "guess", "", "front edge to the backrest; the SA's cushion front reads about -1300 (sparse)", ["PT891", "PT878"], "seat cushion length")
    d("back_h", 640.0, "guess", "", "the backrest with its head restraint", ["PT891", "PT878"], "seat back height")
    d("back_rake", 17.0, "found", "found model rx7-mk1-1978-dae-camden (an SA, its seats profiled at the driver's centreline)", "the backrest from its foot at -1575 to its top (965) at -1775; the guess was 22", ["PT891", "PT878"], "seat back rake (deg)")
    d("legroom", 1041.0, "catalogue", "SP-1920 (S-630)", "hip point to the accelerator heel point, plus 254 (SAE L34)", ["PT164", "PT553"], "legroom")
    d("wheel_d", 381.0, "catalogue", "SP-1919 (S-629)", "", ["PT469"], "steering wheel diameter")
    d("wheel_grip", 28.0, "derived", "SP-1919 (89 round = 28 across)", "", ["PT469"], "steering wheel grip diameter")
    d("wheel_y", -1112.0, "found", "found model rx7-mk1-1978-dae-camden (an SA, scaled 0.6817 to the wheelbase)", "the wheel's centre (the cabin's guess was -1150); the SA and the FB share the cabin", ["PT469", "PT988"], "steering wheel centre, lengthwise")
    d("wheel_z", 803.0, "found", "found model rx7-mk1-1978-dae-camden (an SA, scaled 0.6817 to the wheelbase)", "the guess was 770", ["PT469", "PT988"], "steering wheel centre height")
    d("column_angle", 24.3, "found", "found model rx7-mk1-1978-dae-camden (an SA, scaled 0.6817 to the wheelbase)", "the wheel's plane fitted; the guess was 23", ["PT469", "PT988"], "steering column angle (deg)")
    d("pedal_h", 190.0, "factory", "SP-1361 (190 +5/-0)", "the brake pad above the floor", ["PT553"], "brake pedal height")
    d("accel_drop", 42.0, "factory", "SP-1074 (42 +/-5)", "the accelerator pad below the brake pad", ["PT164"], "accelerator below the brake pedal")
    d("pedal_y", -900.0, "guess", "", "the pads, lengthwise", ["PT553", "PT164"], "pedal pads, lengthwise")
    d("dash_face_y", -1010.0, "guess", "", "the dash's face towards the seats", ["PT823", "PT614"], "dash face, lengthwise")
    d("dash_bottom_z", 560.0, "guess", "", "the dash's lower edge", ["PT823"], "dash lower edge height")
    d("console_len", 260.0, "guess", "", "the front console down the tunnel from the dash", ["PT853"], "front console length")
    d("rconsole_len", 480.0, "guess", "", "between the seats", ["PT861"], "rear console length")
    return P


def parts(P):
    conf = "every dimension: the cabin is guessed between the body's figures and a few published ones (R11)"
    out = []

    def add(pid, record, name, origin, dims, system, made="guess", src="cabin/params.py", mate=None,
            colour="tyre", zone="cabin", side=None, note=""):
        out.append(part(pid, record, name=name, kind="part", origin=origin, made_from=made, source=src,
                        place_from="the car's frame (cabin/params.py)", dims=dims, mate=mate, colour=colour,
                        zone=zone, side=side, system=system,
                        origin_note="the part's reference point in the car's frame; its glb is built there",
                        confirm_text=conf, note=note))

    def m(to, apart, kind="bolted", fasteners=()):
        return {"to": to, "kind": kind, "fasteners": list(fasteners), "apart": tuple(apart), "offset": ""}

    hz, hy, sx = P.v("h_point_z"), P.v("h_point_y"), P.v("seat_x")
    seat_dims = ["seat_x", "h_point_z", "h_point_y", "cushion_w", "cushion_l", "back_h", "back_rake", "floor_z"]
    add("PT891", "PT891", "Front seat, left (driver) - its base frame", (-sx, hy, hz), seat_dims, "body", src="SP-1920; cabin/params.py",
        mate=m("PT704", (-150, 0, 450)), note="the seat's riser frame; its cushion, back, recliners, covers and slides are its children")
    add("PT878", "PT878", "Front seat, right (passenger) - its base frame", (sx, hy, hz), seat_dims, "body", src="SP-1920; cabin/params.py",
        mate=m("PT704", (150, 0, 450)))
    for seat, s_, ids in (("PT891", -1, ("PT892", "PT895", "PT898", "PT901", "PT902", "PT903")),
                          ("PT878", 1, ("PT879", "PT882", "PT885", "PT888", "PT889", "PT890"))):
        nm = "left" if s_ < 0 else "right"
        for pid, what, col, apart in ((ids[0], "Seat cushion", "tyre", (0, 0, 150)), (ids[1], "Seat back", "tyre", (0, -150, 150)),
                                      (ids[2], "Seat recliner knuckle", "rail", (s_ * 120, 0, 0)), (ids[3], "Seat hinge cover", "rail", (s_ * 150, 0, 0)),
                                      (ids[4], "Seat slide adjuster (inner)", "steel", (0, 0, -80)), (ids[5], "Seat slide adjuster (outer)", "steel", (0, 0, -80))):
            out.append(part(pid, pid, name="%s, %s" % (what, nm), kind="part", parent=seat, origin=(0.0, 0.0, 0.0), made_from="guess",
                            source="SP-1920; cabin/params.py", place_from="its seat's frame (cabin/params.py)", dims=seat_dims, colour=col,
                            zone="cabin", system="body", mate=m(seat, apart, kind="bolted"),
                            origin_note="the seat's hip point; its glb is built in the car's frame", confirm_text=conf))
    add("PT469", "PT469", "Steering wheel, 4-spoke", (-sx, P.v("wheel_y"), P.v("wheel_z")),
        ["wheel_d", "wheel_grip", "wheel_y", "wheel_z", "column_angle", "seat_x"], "steering", made="catalogue",
        src="SP-1919; cabin/params.py", mate=m("PT988", (0, -120, 40), kind="pressed"))
    add("PT988", "PT988", "Steering column and shaft", (-sx, P.v("wheel_y"), P.v("wheel_z")),
        ["wheel_y", "wheel_z", "column_angle", "seat_x"], "steering", mate=m("PT704", (0, -200, 150)), colour="rail",
        zone="dash", note="the column tube to the firewall, the shaft on to the gear box (PT053, chassis) through its joint")
    add("PT553", "PT553", "Brake pedal", (-sx + 60, P.v("pedal_y"), P.v("floor_z") + P.v("pedal_h")),
        ["pedal_h", "pedal_y", "floor_z"], "brakes", made="factory", src="SP-1361; cabin/params.py",
        mate=m("PT704", (0, -100, 100), kind="pivot"), colour="rail", zone="dash")
    add("PT164", "PT164", "Accelerator pedal and arm", (-sx + 160, P.v("pedal_y") - 20, P.v("floor_z") + P.v("pedal_h") - P.v("accel_drop")),
        ["accel_drop", "pedal_h", "pedal_y", "legroom"], "fuel", made="factory", src="SP-1074; cabin/params.py",
        mate=m("PT704", (0, -100, 100), kind="pivot"), colour="rail", zone="dash")
    add("PT823", "PT823", "Dashboard crash pad (the dash)", (0.0, P.v("dash_face_y"), P.v("ws_base_z") - 30),
        ["ws_base_y", "ws_base_z", "dash_face_y", "dash_bottom_z", "sill_in", "firewall_y"], "body",
        mate=m("PT704", (0, -300, 100)), zone="dash", note="the pad over its frame (PT822), one rough solid")
    add("PT614", "PT614", "Instrument cluster", (-sx, P.v("dash_face_y") + 40, P.v("ws_base_z") - 60),
        ["dash_face_y", "seat_x"], "electrical", mate=m("PT823", (0, -120, 0)), colour="nut", zone="dash")
    add("PT853", "PT853", "Front console", (0.0, P.v("dash_face_y"), P.v("dash_bottom_z")),
        ["console_len", "tunnel_top", "tunnel_h", "dash_face_y"], "body", mate=m("PT704", (0, -200, 200)), zone="dash")
    add("PT861", "PT861", "Rear console", (0.0, hy + 100, P.v("floor_z") + P.v("tunnel_h")),
        ["rconsole_len", "tunnel_top", "tunnel_h", "h_point_y"], "body", mate=m("PT704", (0, 0, 300)))
    add("PT410", "PT410", "Shift lever (automatic selector)", (0.0, P.v("dash_face_y") - P.v("console_len") - 60, P.v("floor_z") + P.v("tunnel_h")),
        ["console_len", "tunnel_h"], "transmission", mate=m("PT861", (0, 0, 200), kind="bolted"), colour="nut",
        note="the 3N71B's selector; the BP swap's gear lever is 01-engine J4")
    for pid, nm, dx, r in (("PT620", "Tachometer", 0.0, 50.0), ("PT621", "Speedometer", 115.0, 45.0), ("PT623", "Fuel and water temperature gauge", -115.0, 40.0)):
        add(pid, pid, nm, (-sx + dx, P.v("dash_face_y") + 12, P.v("ws_base_z") - 75), ["dash_face_y", "seat_x"], "electrical",
            mate=m("PT614", (0, -60, 0), kind="fits-in"), colour="skin", zone="dash", note="inside the cluster (PT614); the faces' layout is a guess")
    add("PT215", "PT215", "Heater control panel", (0.0, P.v("dash_face_y") - 5, P.v("dash_bottom_z") + 90), ["dash_face_y", "dash_bottom_z"],
        "climate", mate=m("PT823", (0, -80, 0)), colour="nut", zone="dash")
    add("PT204", "PT204", "Heater core", (0.0, P.v("firewall_y") - 150, P.v("dash_bottom_z") + 90), ["firewall_y", "dash_bottom_z"], "climate",
        mate=m("PT202", (150, 0, 0), kind="fits-in"), colour="hub", zone="dash", note="inside the heater unit (PT202)")
    # the dash's pieces, the consoles' pieces, the heater's insides and the wheel's pad: drawn in place of their placeholders
    dash_dims = ["dash_face_y", "dash_bottom_z", "ws_base_y", "ws_base_z", "sill_in", "firewall_y"]
    for pid, nm, col, zone, sys_ in (
            ("PT824", "Dash upper garnish (windscreen base)", "tyre", "dash", "body"), ("PT826", "Dash side garnish, right", "tyre", "dash", "body"),
            ("PT827", "Dash side garnish, left", "tyre", "dash", "body"), ("PT828", "Dashboard insulator", "skin", "dash", "body"),
            ("PT829", "Dash upper insulator", "skin", "dash", "body"), ("PT834", "Glove side panel (lower dash, right)", "tyre", "dash", "body"),
            ("PT835", "Lower dash switch panel (driver side)", "tyre", "dash", "body"), ("PT837", "Dash centre panel (radio and heater surround)", "rail", "dash", "body"),
            ("PT849", "Digital clock", "nut", "dash", "electrical"), ("PT865", "Defroster nozzle, right", "tyre", "dash", "climate"),
            ("PT866", "Defroster nozzle, left", "tyre", "dash", "climate"), ("PT868", "Side demister duct, right", "tyre", "dash", "climate"),
            ("PT869", "Side demister duct, left", "tyre", "dash", "climate"), ("PT870", "Ventilation duct, centre", "tyre", "dash", "climate"),
            ("PT871", "Ventilation duct, right", "tyre", "dash", "climate"), ("PT872", "Ventilation duct No. 1, left", "tyre", "dash", "climate"),
            ("PT873", "Ventilation duct No. 2, left", "tyre", "dash", "climate"), ("PT874", "Ventilation duct No. 3, left", "tyre", "dash", "climate"),
            ("PT877", "Side vent louvers", "rail", "dash", "climate"), ("PT854", "Automatic shift position indicator panel", "rail", "dash", "transmission"),
            ("PT857", "Parking brake lever cover, right", "tyre", "cabin", "body"), ("PT858", "Parking brake lever cover, left", "tyre", "cabin", "body"),
            ("PT859", "Console switch panel", "rail", "dash", "body"), ("PT860", "Console coin box", "tyre", "dash", "body"),
            ("PT862", "Rear console lid", "tyre", "cabin", "body"), ("PT203", "Heater case", "rail", "dash", "climate"),
            ("PT206", "Heater water valve", "steel", "dash", "climate"), ("PT208", "Heater doors (shutters no. 1-3)", "rail", "dash", "climate"),
            ("PT222", "Blower fan case", "rail", "dash", "climate"), ("PT227", "Fresh/recirculation door", "rail", "dash", "climate"),
            ("PT470", "Steering wheel core cover", "tyre", "cabin", "steering"), ("PT471", "Horn cap (horn pad)", "tyre", "cabin", "steering")):
        add(pid, pid, nm, (0.0, 0.0, 0.0), dash_dims if zone == "dash" else ["h_point_y", "wheel_y", "wheel_z", "column_angle"], sys_,
            mate=m("PT823", (0, -80, 40)), colour=col, zone=zone, note="its shape and place inside the dash's are guesses")
    add("PT202", "PT202", "Heater unit", (0.0, P.v("firewall_y") - 150, P.v("dash_bottom_z") + 90),
        ["firewall_y", "dash_bottom_z"], "climate", mate=m("PT823", (0, -100, -150)), colour="rail", zone="dash")
    add("PT949", "PT949", "Storage boxes (behind the seats)", (0.0, P.v("kick_y") - 150, P.v("rear_floor_z")),
        ["kick_y", "rear_floor_z"], "body", mate=m("PT704", (0, 0, 300)), zone="cargo")
    return out
