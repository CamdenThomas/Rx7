"""bay/params.py - the engine bay's fittings that stay with the car: radiator, shroud and fan, brake booster and
master cylinder, battery, washer tank, horns (03-cad B01).

Pure python: read by the build (FreeCAD) and by export_scene. The body's figures come from
unibody/params.py (one home); the rest are published figures or guesses and say so. NOTHING here is
measured on the car (R11): every part is confirm. Places follow the SA bay photo (00-CAR S-632): the
booster on the firewall behind the left strut tower, the front of the bay empty to the core support.
geometry.py builds every solid in the car's frame (CAR_FRAME). The engine (the 12A now, the BP after
the swap) is not here: the 12A is the powertrain assembly's, the BP 01-engine's.

Record: 00-CAR specs SP-1918 (radiator core about 533 x 273 x 57, S-627), SP-054 / SP-250 (fan 410 x 7
blades), SP-118 (booster 8 in), SP-117 (master cylinder 20.64 bore), SP-061 / SP-321 (battery NS70S);
parts PT020, PT184, PT192, PT052, PT051, PT560, PT024, PT288, PT674, PT647, PT648.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from partlib import Dim, Params, part  # noqa: E402
from unibody.params import params as body_params  # noqa: E402


def params(dt):
    P = Params()
    B = body_params(dt)

    def d(key, value, how, source, note, parts, label):
        P[key] = Dim(round(value, 2), how, source, note, parts, label)

    def body(key, bkey, parts, label, delta=0.0, note=""):
        b = B[bkey]
        P[key] = Dim(round(b.value + delta, 2), b.how if not delta else "derived", "unibody %s (%s)" % (bkey, b.source),
                     note or b.note, parts, label)

    body("rad_y", "rad_y", ["PT020", "PT184"], "radiator support, lengthwise")
    body("firewall_y", "firewall_y", ["PT052", "PT051"], "firewall, lengthwise")
    body("strut_half", "strut_half", ["PT052"], "strut tower centre, across")
    d("core_w", 533.0, "catalogue", "SP-1918 (S-627, CC701)", "an aftermarket replacement's core for 1979-82", ["PT020"], "radiator core width")
    d("core_h", 273.0, "catalogue", "SP-1918", "", ["PT020"], "radiator core height")
    d("core_t", 57.0, "catalogue", "SP-1918", "", ["PT020"], "radiator core thickness")
    d("tank_h", 55.0, "guess", "", "the down-flow radiator's top and bottom tanks", ["PT020"], "radiator tank height")
    d("rad_z", 430.0, "guess", "", "the core's centre", ["PT020", "PT184", "PT192"], "radiator core centre height")
    d("fan_d", 410.0, "factory", "SP-054 / SP-250 (S-004)", "7 blades; the 1985 manual's is 390 x 8", ["PT192"], "cooling fan diameter")
    d("fan_gap", 90.0, "guess", "", "the core's back face to the fan's plane", ["PT192", "PT184"], "radiator to fan")
    d("booster_d", 203.2, "factory", "SP-118 (8 in)", "", ["PT052"], "brake booster diameter")
    d("booster_l", 150.0, "guess", "", "", ["PT052"], "brake booster length")
    d("booster_z", 620.0, "guess", "S-632 (the photo: level with the top of the strut tower's base)", "its axis", ["PT052", "PT051"], "brake booster axis height")
    d("mc_bore", 20.64, "factory", "SP-117", "", ["PT051"], "master cylinder bore")
    d("mc_l", 190.0, "guess", "", "", ["PT051"], "master cylinder length")
    d("bat_l", 260.0, "catalogue", "SP-061 (NS70S: JIS 260 x 173 x 225)", "the JIS size's case", ["PT024", "PT288"], "battery length")
    d("bat_w", 173.0, "catalogue", "SP-061 (JIS NS70)", "", ["PT024", "PT288"], "battery width")
    d("bat_h", 225.0, "catalogue", "SP-061 (JIS NS70)", "to the terminals' tops", ["PT024", "PT288"], "battery height")
    d("bat_x", 470.0, "guess", "", "the front right corner of the bay; the Ionic in the cargo bin replaces it (02-electrical)", ["PT024"], "battery, across")
    d("bat_y", 380.0, "guess", "", "", ["PT024"], "battery, lengthwise")
    d("bat_z", 330.0, "guess", "", "the tray's top", ["PT024", "PT288"], "battery tray height")
    return P


def parts(P):
    conf = "every dimension and place (R11)"
    out = []

    def add(pid, record, name, origin, dims, system, made="guess", src="bay/params.py", mate=None,
            colour="rail", zone="engine_bay", note=""):
        out.append(part(pid, record, name=name, kind="part", origin=origin, made_from=made, source=src,
                        place_from="the car's frame (bay/params.py)", dims=dims, mate=mate, colour=colour,
                        zone=zone, system=system,
                        origin_note="the part's reference point in the car's frame; its glb is built there",
                        confirm_text=conf, note=note))

    def m(to, apart, kind="bolted", fasteners=()):
        return {"to": to, "kind": kind, "fasteners": list(fasteners), "apart": tuple(apart), "offset": ""}

    ry, rz = P.v("rad_y") - 40, P.v("rad_z")
    add("PT020", "PT020", "Radiator", (0.0, ry, rz), ["core_w", "core_h", "core_t", "tank_h", "rad_z", "rad_y"], "cooling",
        made="catalogue", src="SP-1918; bay/params.py", mate=m("PT753", (0, 250, 200)), colour="hub",
        note="a replacement's core size; the car's own radiator is measured at 01-engine M03 item 3")
    add("PT184", "PT184", "Radiator fan shroud", (0.0, ry - P.v("core_t") / 2 - 10, rz), ["fan_d", "fan_gap", "core_w", "core_h"],
        "cooling", mate=m("PT020", (0, -150, 0)), colour="tyre")
    add("PT192", "PT192", "Cooling fan", (0.0, ry - P.v("core_t") / 2 - P.v("fan_gap"), rz), ["fan_d", "fan_gap"], "cooling",
        made="factory", src="SP-054; bay/params.py", mate=m("PT184", (0, -150, 0)), colour="tyre",
        note="the 12A's engine-driven fan on its viscous drive (PT193); the BP swap uses electric fans (01-engine)")
    fy, bx = P.v("firewall_y"), -(P.v("strut_half") - 60)
    add("PT052", "PT052", "Brake booster", (bx, fy, P.v("booster_z")), ["booster_d", "booster_l", "booster_z", "firewall_y", "strut_half"],
        "brakes", made="factory", src="SP-118; S-632; bay/params.py", mate=m("PT704", (0, 200, 0)), colour="tyre")
    add("PT051", "PT051", "Brake master cylinder", (bx, fy + P.v("booster_l"), P.v("booster_z")), ["mc_bore", "mc_l", "booster_l"],
        "brakes", made="factory", src="SP-117; bay/params.py", mate=m("PT052", (0, 150, 0)), colour="hub")
    add("PT560", "PT560", "Brake fluid reservoir", (bx, fy + P.v("booster_l") + 80, P.v("booster_z") + 40), ["mc_l"], "brakes",
        mate=m("PT051", (0, 0, 80), kind="pressed"), colour="skin")
    add("PT288", "PT288", "Battery carrier, tray and clamp", (P.v("bat_x"), P.v("bat_y"), P.v("bat_z")), ["bat_l", "bat_w", "bat_x", "bat_y", "bat_z"],
        "electrical", mate=m("PT704", (100, 0, -100)))
    add("PT024", "PT024", "Battery (NS70S)", (P.v("bat_x"), P.v("bat_y"), P.v("bat_z")), ["bat_l", "bat_w", "bat_h", "bat_x", "bat_y", "bat_z"],
        "electrical", made="catalogue", src="SP-061; bay/params.py", mate=m("PT288", (0, 0, 250), kind="sits-on"), colour="tyre",
        note="the factory battery's place; the build moves the battery to the cargo bin (02-electrical Y73)")
    add("PT674", "PT674", "Washer tank", (-520.0, 380.0, 360.0), [], "electrical", mate=m("PT704", (-120, 0, 0)), colour="skin")
    add("PT647", "PT647", "Horn, high tone", (-250.0, P.v("rad_y") + 60, 380.0), ["rad_y"], "electrical", mate=m("PT704", (0, 100, 0)),
        zone="front")
    add("PT648", "PT648", "Horn, low tone", (250.0, P.v("rad_y") + 60, 380.0), ["rad_y"], "electrical", mate=m("PT704", (0, 100, 0)),
        zone="front")
    return out
