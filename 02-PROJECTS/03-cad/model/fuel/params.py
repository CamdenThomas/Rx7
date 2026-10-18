"""fuel/params.py - the fuel tank and what hangs on it: bands, protector, filler pipe, pump and filter (03-cad B01).

Pure python: read by the build (FreeCAD) and by export_scene. The body's and the axle's figures come
from unibody/params.py and chassis/params.py (one home); the tank's box is sized to its factory
capacity and the space between the axle's Watt link and the rear panel, a guess until DS12 (the
sender opening, 01-engine M03 item 12) and the strip. NOTHING here is measured on the car (R11).
geometry.py builds every solid in the car's frame (CAR_FRAME). The BP swap's new lines are 01-engine
BP08's; the lines are not drawn here yet.

Record: 00-CAR specs SP-027 / SP-1077 (63 L), SP-1059 (the pump within 24 in of the tank top);
parts PT167 (tank), PT168 (bands), PT792 (protector), PT170 (filler pipe), PT173 (filler lid), PT007
(pump), PT009 (filter).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from partlib import Dim, Params, part  # noqa: E402
from unibody.params import params as body_params  # noqa: E402
from chassis.params import params as chassis_params  # noqa: E402


def params(dt):
    P = Params()
    B, C = body_params(dt), chassis_params(dt)

    def d(key, value, how, source, note, parts, label):
        P[key] = Dim(round(value, 2), how, source, note, parts, label)

    def take(key, src, sname, skey, parts, label):
        b = src[skey]
        P[key] = Dim(b.value, b.how, "%s %s (%s)" % (sname, skey, b.source), b.note, parts, label)

    take("axle_y", C, "chassis", "axle_y", ["PT167"], "rear axle, lengthwise")
    take("watt_y", C, "chassis", "watt_y", ["PT167"], "Watt pivot behind the axle")
    take("rear_floor_z", B, "unibody", "rear_floor_z", ["PT167"], "rear (cargo) floor height")
    take("rear_panel_y", B, "unibody", "rear_panel_y", ["PT167", "PT792"], "rear end panel, lengthwise")
    d("capacity", 63.0, "factory", "SP-027 / SP-1077 (S-004, S-002)", "litres", ["PT167"], "fuel tank capacity (L)")
    d("tank_w", 880.0, "guess", "", "across, between the rear rails", ["PT167", "PT168"], "fuel tank width")
    d("tank_h", 200.0, "guess", "", "under the cargo floor; at 185 a 63 L box runs past the rear panel (the check)", ["PT167"], "fuel tank height")
    d("fill", 0.85, "guess", "", "the share of the tank's box that holds fuel (rounded corners, the sender's well)", ["PT167"],
      "fuel tank box fill (ratio)")
    d("watt_clear", 90.0, "guess", "", "the Watt link's centre bracket to the tank's front face", ["PT167"], "Watt bracket to the tank")
    d("filler_x", 700.0, "guess", "", "the filler lid on the right rear quarter", ["PT170", "PT173"], "filler neck, across")
    d("filler_y", -2650.0, "guess", "", "", ["PT170", "PT173"], "filler neck, lengthwise")
    d("filler_z", 760.0, "guess", "", "", ["PT170", "PT173"], "filler neck height")
    return P


def tank_box(P):
    """(y front, y rear, z bottom, z top): the box behind the Watt link, its length from the capacity."""
    yf = P.v("axle_y") + P.v("watt_y") - P.v("watt_clear")
    vol = P.v("capacity") * 1e6 / P.v("fill")                     # mm^3
    ln = vol / (P.v("tank_w") * P.v("tank_h"))
    zt = P.v("rear_floor_z") - 15
    return yf, yf - ln, zt - P.v("tank_h"), zt


def check(P):
    yf, yr, _, _ = tank_box(P)
    if yr < P.v("rear_panel_y") + 40:
        return ["the tank (%.0f long for %.0f L) runs past the rear panel at %.0f" % (yf - yr, P.v("capacity"), P.v("rear_panel_y"))]
    return []


def parts(P):
    conf = "every dimension and place: the tank is a box of its factory capacity (R11)"
    yf, yr, zb, zt = tank_box(P)
    out = []

    def add(pid, record, name, origin, dims, system, made="guess", mate=None, colour="rail", zone="underbody", note=""):
        out.append(part(pid, record, name=name, kind="part", origin=origin, made_from=made, source="fuel/params.py",
                        place_from="the car's frame (fuel/params.py)", dims=dims, mate=mate, colour=colour, zone=zone,
                        system=system, origin_note="the part's reference point in the car's frame; its glb is built there",
                        confirm_text=conf, note=note))

    def m(to, apart, kind="bolted", fasteners=()):
        return {"to": to, "kind": kind, "fasteners": list(fasteners), "apart": tuple(apart), "offset": ""}

    tdims = ["capacity", "tank_w", "tank_h", "fill", "watt_clear", "axle_y", "watt_y", "rear_floor_z", "rear_panel_y"]
    add("PT167", "PT167", "Fuel tank", (0.0, (yf + yr) / 2, zt), tdims, "fuel", made="factory", colour="hub",
        mate=m("PT704", (0, 0, -300)), note="%.0f long as a box; its sender opening is DS12" % (yf - yr))
    add("PT168", "PT168", "Fuel tank bands, left and right", (0.0, (yf + yr) / 2, zb), ["tank_w", "tank_h"], "fuel",
        mate=m("PT167", (0, 0, -120)))
    add("PT792", "PT792", "Fuel tank protector", (0.0, yr, zb), ["tank_w", "rear_panel_y"], "body", mate=m("PT167", (0, -150, -100)))
    add("PT170", "PT170", "Fuel filler pipe", (P.v("filler_x"), P.v("filler_y"), P.v("filler_z")), ["filler_x", "filler_y", "filler_z"],
        "fuel", mate=m("PT167", (150, 0, 150), kind="fits-in"), colour="steel", zone="rear")
    add("PT007", "PT007", "Fuel pump", (520.0, yf + 120, zb + 30), ["capacity"], "fuel", mate=m("PT704", (0, 0, -100)),
        colour="nut", note="the 12A's electric pump near the tank (SP-1059: within 24 in of the tank's top); the BP's is in the tank (01-engine)")
    add("PT169", "PT169", "Fuel gauge sender unit", (0.0, (yf + yr) / 2, zt), tdims, "fuel", mate=m("PT167", (0, 0, 150)),
        colour="nut", note="in the tank's top under the cargo floor's cover (DS12)")
    add("PT179", "PT179", "Fuel hoses, tank and pump", (520.0, yf, zb + 30), ["capacity"], "fuel", mate=m("PT167", (0, 80, 0)), colour="tyre")
    add("PT124", "PT124", "Charcoal canister", (-520.0, 250.0, 360.0), [], "fuel", mate=m("PT704", (-100, 0, 0)), colour="tyre",
        zone="engine_bay", note="in the bay's front left corner - a guess")
    add("PT009", "PT009", "Fuel filter", (440.0, yf + 160, zb + 30), [], "fuel", mate=m("PT704", (0, 0, -100)), colour="skin")
    return out
