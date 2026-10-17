"""trim/params.py - the doors' insides, the cabin's trim, the wipers and the climate units (03-cad B01).

Pure python: read by the build (FreeCAD) and by export_scene. The body's and the cabin's figures come
from unibody/params.py and cabin/params.py (one home); the trim's own sizes are guesses fitted inside
them. The A/C parts are drawn where the factory puts them on a car that has A/C - whether this car has
it is the parts rows' business. NOTHING is measured on the car (R11). CAR_FRAME.

Record: 00-CAR parts PT796 (door glass), PT807 (regulators), PT910 / PT911 (door trim panels), PT032
(mirror heads), PT957 (interior mirror), PT955 / PT956 (sun visors), PT944 / PT945 (carpets), PT916
(headliner), PT904 / PT907 (seat belts), PT678 (wiper motor), PT684 (linkage), PT685 (arms), PT655
(radio), PT221 (heater blower unit), PT246 (A/C evaporator unit), PT239 (condenser), PT240
(receiver-drier).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from partlib import Dim, Params, part  # noqa: E402
from unibody.params import params as body_params  # noqa: E402
from cabin.params import params as cabin_params  # noqa: E402


def params(dt):
    P = Params()
    B, C = body_params(dt), cabin_params(dt)

    def take(key, src, sname, skey, parts, label):
        b = src[skey]
        P[key] = Dim(b.value, b.how, "%s %s (%s)" % (sname, skey, b.source), b.note, parts, label)

    def d(key, value, how, source, note, parts, label):
        P[key] = Dim(round(value, 2), how, source, note, parts, label)

    for key, parts_, label in (("door_front_y", ["PT796", "PT910"], "door opening front"), ("door_rear_y", ["PT796", "PT910"], "door opening rear"),
                               ("belt_z", ["PT796", "PT910"], "belt line height"), ("sill_top", ["PT910"], "sill top height"),
                               ("sill_in", ["PT910", "PT944"], "sill inner face, across"), ("sill_out", ["PT796", "PT032"], "sill outer face, across"),
                               ("ws_base_y", ["PT685", "PT678"], "windshield base, lengthwise"), ("ws_base_z", ["PT685", "PT678"], "windshield base height"),
                               ("roof_front_y", ["PT916", "PT955"], "roof front edge"), ("roof_rear_y", ["PT916"], "roof rear edge"),
                               ("roof_rear_z", ["PT916"], "roof rear edge height"), ("kick_y", ["PT944", "PT945"], "floor kick-up"),
                               ("rear_floor_z", ["PT945"], "rear (cargo) floor height"), ("rear_panel_y", ["PT945"], "rear end panel"),
                               ("bpillar_top_y", ["PT904", "PT907"], "centre pillar top, lengthwise"), ("rad_y", ["PT239"], "radiator support")):
        take(key, B, "unibody", key, parts_, label)
    take("floor_z", C, "cabin", "floor_z", ["PT944"], "front floor top")
    take("dash_face_y", C, "cabin", "dash_face_y", ["PT655", "PT221", "PT246"], "dash face, lengthwise")
    take("seat_x", C, "cabin", "seat_x", ["PT904", "PT907", "PT955"], "seat centreline, across")
    d("glass_up", 270.0, "guess", "", "the door glass above the belt, closed", ["PT796"], "door glass height above the belt")
    d("liner_drop", 40.0, "guess", "", "the headliner under the roof's skin", ["PT916"], "headliner below the roof")
    d("wiper_l", 420.0, "guess", "", "each wiper arm and blade", ["PT685"], "wiper arm length")
    return P


def parts(P):
    conf = "every size and place inside the body's figures (R11)"
    out = []

    def add(pid, record, name, origin, dims, system="body", colour="tyre", zone="cabin", side=None, mate_to="PT704", apart=(0, 0, 100), note=""):
        out.append(part(pid, record, name=name, kind="part", origin=origin, made_from="guess", source="trim/params.py",
                        place_from="the car's frame (trim/params.py)", dims=dims, colour=colour, zone=zone, side=side, system=system,
                        mate={"to": mate_to, "kind": "clipped", "fasteners": [], "apart": tuple(apart), "offset": ""},
                        origin_note="the part's reference point in the car's frame; its glb is built there", confirm_text=conf, note=note))

    dy = (P.v("door_front_y") + P.v("door_rear_y")) / 2
    for sd, s, trim_id in (("L", -1, "PT911"), ("R", 1, "PT910")):
        nm = "left" if s < 0 else "right"
        add("PT796-" + sd, "PT796", "Door glass, %s" % nm, (s * (P.v("sill_out") - 40), dy, P.v("belt_z")),
            ["door_front_y", "door_rear_y", "belt_z", "glass_up", "sill_out"], colour="skin", zone="doors", side=sd,
            mate_to="PT794-skin-" + sd, apart=(s * 60, 0, 200))
        add("PT807-" + sd, "PT807", "Window regulator, %s" % nm, (s * (P.v("sill_out") - 70), dy, P.v("belt_z") - 260),
            ["door_front_y", "door_rear_y", "belt_z"], colour="rail", zone="doors", side=sd, mate_to="PT794-skin-" + sd, apart=(s * 100, 0, 0))
        add(trim_id, trim_id, "Door trim panel, %s" % nm, (s * (P.v("sill_in") - 20), dy, P.v("sill_top")),
            ["door_front_y", "door_rear_y", "belt_z", "sill_top", "sill_in"], zone="doors", side=sd, mate_to="PT794-skin-" + sd,
            apart=(-s * 150, 0, 0))
        add("PT032-" + sd, "PT032", "Outside mirror, %s" % nm, (s * (P.v("sill_out") + 40), P.v("door_front_y") - 90, P.v("belt_z") + 40),
            ["sill_out", "door_front_y", "belt_z"], zone="doors", side=sd, mate_to="PT794-skin-" + sd, apart=(s * 150, 0, 0),
            note="the head on its base (PT963 / PT964)")
        add(("PT956" if s < 0 else "PT955"), ("PT956" if s < 0 else "PT955"), "Sun visor, %s" % nm, (s * P.v("seat_x"), P.v("roof_front_y") - 120, 1150.0),
            ["seat_x", "roof_front_y"], side=sd, apart=(0, 0, -120))
        add(("PT907" if s < 0 else "PT904"), ("PT907" if s < 0 else "PT904"), "Front seat belt, %s" % nm, (s * (P.v("sill_in") - 30), P.v("bpillar_top_y") + 40, 300.0),
            ["bpillar_top_y", "sill_in", "seat_x"], side=sd, apart=(0, 0, 100))
    add("PT957", "PT957", "Interior mirror", (0.0, P.v("roof_front_y") + 40, 1120.0), ["roof_front_y"], apart=(0, 0, -100))
    add("PT916", "PT916", "Headliner", (0.0, (P.v("roof_front_y") + P.v("roof_rear_y")) / 2, P.v("roof_rear_z") - P.v("liner_drop")),
        ["roof_front_y", "roof_rear_y", "roof_rear_z", "liner_drop"], colour="skin", apart=(0, 0, -200))
    add("PT944", "PT944", "Front floor carpet", (0.0, (P.v("door_front_y") + P.v("kick_y")) / 2, P.v("floor_z")),
        ["door_front_y", "kick_y", "floor_z", "sill_in"], apart=(0, 0, 150), note="with its pad (PT941) as one")
    add("PT945", "PT945", "Rear floor carpet", (0.0, (P.v("kick_y") + P.v("rear_panel_y")) / 2, P.v("rear_floor_z")),
        ["kick_y", "rear_floor_z", "rear_panel_y"], zone="cargo", apart=(0, 0, 150))
    add("PT678", "PT678", "Wiper motor", (-420.0, P.v("ws_base_y") + 120, P.v("ws_base_z") - 120), ["ws_base_y", "ws_base_z"],
        system="electrical", colour="rail", zone="engine_bay", apart=(0, 100, 0))
    add("PT684", "PT684", "Wiper linkage and pivots", (0.0, P.v("ws_base_y") + 60, P.v("ws_base_z") - 60), ["ws_base_y", "ws_base_z"],
        system="electrical", colour="rail", zone="engine_bay", apart=(0, 80, 0))
    for sd, x in (("L", -470.0), ("R", 80.0)):
        add("PT685-" + sd, "PT685", "Wiper arm and blade, %s" % ("driver" if sd == "L" else "passenger"), (x, P.v("ws_base_y") + 30, P.v("ws_base_z") - 10),
            ["wiper_l", "ws_base_y", "ws_base_z"], system="electrical", zone="front", side=sd, mate_to="PT684", apart=(0, 0, 80))
    add("PT655", "PT655", "Radio", (0.0, P.v("dash_face_y") + 60, 700.0), ["dash_face_y"], system="electrical", colour="rail", zone="dash", apart=(0, -150, 0))
    add("PT221", "PT221", "Heater blower unit", (430.0, P.v("dash_face_y") + 200, 650.0), ["dash_face_y"], system="climate", colour="rail", zone="dash",
        apart=(0, -150, -100))
    add("PT246", "PT246", "A/C evaporator unit (on a car with A/C)", (200.0, P.v("dash_face_y") + 180, 580.0), ["dash_face_y"], system="climate",
        colour="rail", zone="dash", apart=(0, -150, -100))
    add("PT239", "PT239", "A/C condenser (on a car with A/C)", (0.0, P.v("rad_y") - 5, 430.0), ["rad_y"], system="climate", colour="hub", zone="front",
        apart=(0, 150, 0))
    add("PT240", "PT240", "A/C receiver-drier (on a car with A/C)", (430.0, P.v("rad_y") - 80, 450.0), ["rad_y"], system="climate", colour="nut",
        zone="engine_bay", apart=(80, 0, 0))
    return out
