"""hardware/params.py - the body's hardware and the smaller fittings: hood hinges, prop and latch, cowl grille,
mouldings, splash shields, under cover, tow hooks, filler lid, rear finisher, the spare and the jack, the coolant
sub tank and radiator hoses, the battery cables, the exhaust's heat protectors and hangers, the suspension's
bump stops, dust covers and tension rod brackets (03-cad B01).

Pure python: read by the build (FreeCAD) and by export_scene. Every anchor is another assembly's point,
read from its params (one home); the fittings' own sizes are guesses, but the spare's (SP-1532, SP-1533).
NOTHING here is measured on the car (R11). CAR_FRAME.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from partlib import Dim, Params, part  # noqa: E402
from unibody.params import params as body_params  # noqa: E402
from bay.params import params as bay_params  # noqa: E402
from chassis.params import params as chassis_params, axis  # noqa: E402
from fuel.params import params as fuel_params  # noqa: E402
from powertrain.params import params as pt_params  # noqa: E402


def params(dt):
    P = Params()
    B, Bay, C, F, PT = body_params(dt), bay_params(dt), chassis_params(dt), fuel_params(dt), pt_params(dt)

    def take(key, src, sname, skey, parts, label):
        b = src[skey]
        P[key] = Dim(b.value, b.how, "%s %s (%s)" % (sname, skey, b.source), b.note, parts, label)

    def d(key, value, how, source, note, parts, label):
        P[key] = Dim(round(value, 2), how, source, note, parts, label)

    for key, parts_, label in (("ws_base_y", ["PT739", "PT732", "PT745"], "windshield base, lengthwise"), ("ws_base_z", ["PT739", "PT732"], "windshield base height"),
                               ("ws_corner_y", ["PT731"], "A-pillar top, lengthwise"), ("ws_corner_z", ["PT731"], "A-pillar top height"),
                               ("roof_front_y", ["PT730", "PT733"], "roof front edge"), ("roof_rear_y", ["PT733"], "roof rear edge"),
                               ("roof_half", ["PT733"], "roof half-width"), ("half_w", ["PT734"], "overall half-width"),
                               ("front_oh", ["PT734", "PT788"], "front overhang"), ("rear_oh", ["PT734", "PT789", "PT740"], "rear overhang"),
                               ("rear_floor_z", ["PT532", "PT535"], "rear (cargo) floor height"), ("hood_z0", ["PT745", "PT747"], "hood line at the front axle")):
        take(key, B, "unibody", key, parts_, label)
    take("arch_r", B, "unibody", "arch_r", ["PT734"], "wheel arch radius")
    take("wheelbase", B, "unibody", "wheelbase", ["PT734"], "wheelbase")
    take("rad_y", Bay, "bay", "rad_y", ["PT182", "PT183", "PT195", "PT747", "PT746"], "radiator support, lengthwise")
    take("rad_z", Bay, "bay", "rad_z", ["PT182", "PT183"], "radiator core centre height")
    take("core_h", Bay, "bay", "core_h", ["PT182", "PT183"], "radiator core height")
    take("bat_x", Bay, "bay", "bat_x", ["PT289", "PT290"], "battery, across")
    take("bat_y", Bay, "bay", "bat_y", ["PT289", "PT290"], "battery, lengthwise")
    take("bat_z", Bay, "bay", "bat_z", ["PT289", "PT290"], "battery tray height")
    take("axle_y", C, "chassis", "axle_y", ["PT459"], "rear axle, lengthwise")
    take("rspring_x", C, "chassis", "rspring_x", ["PT459"], "rear spring, across")
    take("rspring_top_z", C, "chassis", "rspring_top_z", ["PT459"], "rear spring upper seat height")
    take("tr_front_x", C, "chassis", "tr_front_x", ["PT520"], "tension rod front end, across")
    take("tr_front_y", C, "chassis", "tr_front_y", ["PT520"], "tension rod front end, lengthwise")
    take("filler_x", F, "fuel", "filler_x", ["PT173"], "filler neck, across")
    take("filler_y", F, "fuel", "filler_y", ["PT173"], "filler neck, lengthwise")
    take("filler_z", F, "fuel", "filler_z", ["PT173"], "filler neck height")
    take("shaft_z", PT, "powertrain", "shaft_z", ["PT182", "PT183", "PT289"], "eccentric shaft height")
    take("exh_z", PT, "powertrain", "exh_z", ["PT548", "PT549", "PT551", "PT543"], "exhaust pipe height")
    take("muff_x", PT, "powertrain", "muff_x", ["PT551", "PT543"], "muffler, across")
    d("spare_od", 381.0 + 2 * 135 * 0.70, "derived", "SP-1533 (T135/70 D 15), SP-1532 (4-T x 15)", "15 in + 2 x 70 % of 135", ["PT532", "PT533"], "spare tyre outside diameter")
    d("spare_w", 135.0, "factory", "SP-1533", "", ["PT533"], "spare tyre width")
    d("rim15", 381.0, "factory", "SP-1532 (4-T x 15)", "", ["PT532"], "spare rim diameter")
    P._C = C
    return P


def parts(P):
    conf = "the anchors are other assemblies' points; every fitting's size and place is a guess (R11)"
    out = []

    def add(pid, record, name, dims, system="body", colour="rail", zone="underbody", side=None, made="guess", apart=(0, 0, -80), note=""):
        out.append(part(pid, record, name=name, kind="part", origin=(0.0, 0.0, 0.0), made_from=made, source="hardware/params.py",
                        place_from="the car's frame (hardware/params.py)", dims=dims, colour=colour, zone=zone, side=side, system=system,
                        mate={"to": "PT704", "kind": "bolted", "fasteners": [], "apart": tuple(apart), "offset": ""},
                        origin_note="the car's origin; the glb is built in the car's frame", confirm_text=conf, note=note))

    for sd, s in (("L", -1), ("R", 1)):
        nm = "left" if s < 0 else "right"
        add("PT745-" + sd, "PT745", "Hood hinge, %s" % nm, ["ws_base_y", "hood_z0"], zone="engine_bay", side=sd, apart=(0, 0, 120))
        add("PT758-" + sd, "PT758", "Front splash shield, %s" % nm, ["front_oh"], colour="tyre", zone="engine_bay", side=sd, apart=(s * 150, 0, 0))
        add("PT788-" + sd, "PT788", "Front towing hook, %s" % nm, ["front_oh"], zone="front", side=sd, apart=(0, 100, -50))
        add("PT734-" + sd, "PT734", "Side protector mouldings, %s" % nm, ["half_w", "front_oh", "rear_oh", "arch_r", "wheelbase"], colour="tyre", zone="doors", side=sd, apart=(s * 80, 0, 0))
        add("PT733-" + sd, "PT733", "Drip moulding, %s" % nm, ["roof_front_y", "roof_rear_y", "roof_half"], colour="nut", zone="cabin", side=sd, apart=(s * 60, 0, 60))
        add("PT731-" + sd, "PT731", "Windshield moulding, side, %s" % nm, ["ws_base_y", "ws_corner_y", "ws_corner_z"], colour="nut", zone="cabin", side=sd, apart=(s * 60, 0, 60))
        add("PT459-" + sd, "PT459", "Rear bump stopper, %s" % nm, ["rspring_x", "rspring_top_z", "axle_y"], system="suspension", colour="tyre", side=sd)
        add("PT510-" + sd, "PT510", "Front strut dust cover, %s" % nm, [], system="suspension", colour="tyre", zone="corners", side=sd, apart=(0, 0, 150))
        add("PT520-" + sd, "PT520", "Tension rod bracket, %s" % nm, ["tr_front_x", "tr_front_y"], system="suspension", zone="engine_bay", side=sd)
    for pid, nm, dims, sys_, col, zone in (
            ("PT746", "Hood stay (prop rod)", ["rad_y"], "body", "nut", "engine_bay"),
            ("PT747", "Hood lock (latch)", ["rad_y", "hood_z0"], "body", "rail", "engine_bay"),
            ("PT739", "Cowl grille", ["ws_base_y", "ws_base_z"], "body", "tyre", "engine_bay"),
            ("PT732", "Windshield moulding, lower", ["ws_base_y", "ws_base_z"], "body", "nut", "cabin"),
            ("PT730", "Windshield moulding, upper", ["roof_front_y", "ws_corner_z"], "body", "nut", "cabin"),
            ("PT787", "Engine under cover", ["front_oh"], "body", "tyre", "underbody"),
            ("PT789", "Rear towing hook", ["rear_oh"], "body", "rail", "rear"),
            ("PT173", "Fuel filler lid", ["filler_x", "filler_y", "filler_z"], "body", "skin", "rear"),
            ("PT740", "Rear finisher panel", ["rear_oh"], "body", "tyre", "rear"),
            ("PT532", "Spare wheel (mini, 4-T x 15)", ["rim15", "rear_floor_z"], "wheels", "wheel", "cargo"),
            ("PT533", "Spare tyre (T135/70 D 15)", ["spare_od", "spare_w", "rear_floor_z"], "wheels", "tyre", "cargo"),
            ("PT535", "Jack", ["rear_floor_z"], "wheels", "hub", "cargo"),
            ("PT195", "Coolant sub tank", ["rad_y"], "cooling", "skin", "engine_bay"),
            ("PT182", "Radiator hose, upper", ["rad_y", "rad_z", "core_h", "shaft_z"], "cooling", "tyre", "engine_bay"),
            ("PT183", "Radiator hose, lower", ["rad_y", "rad_z", "core_h", "shaft_z"], "cooling", "tyre", "engine_bay"),
            ("PT289", "Battery positive cable", ["bat_x", "bat_y", "bat_z", "shaft_z"], "electrical", "nut", "engine_bay"),
            ("PT290", "Battery ground cable", ["bat_x", "bat_y", "bat_z"], "electrical", "tyre", "engine_bay"),
            ("PT210", "Heater hose no. 1 (engine to the heater's inlet)", ["shaft_z"], "climate", "tyre", "engine_bay"),
            ("PT211", "Heater hose no. 2 (the heater's outlet back to the engine)", ["shaft_z"], "climate", "tyre", "engine_bay"),
            ("PT548", "Exhaust heat protector No. 1", ["exh_z"], "engine", "steel", "underbody"),
            ("PT549", "Exhaust heat protector No. 2", ["exh_z"], "engine", "steel", "underbody"),
            ("PT551", "Exhaust heat protector No. 4", ["exh_z", "muff_x", "axle_y"], "engine", "steel", "underbody"),
            ("PT543", "Exhaust hangers", ["exh_z", "muff_x", "axle_y"], "engine", "tyre", "underbody")):
        add(pid, pid, nm, dims, system=sys_, colour=col, zone=zone,
            made="factory" if pid in ("PT532", "PT533") else "guess")
    return out
