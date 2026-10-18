"""fittings/params.py - the body's smaller fittings: door hinges, locks, handles and weatherstrips; the hatch's
hinges, stays, lock and striker; the dash's frame, glove box and meter hood; the spoilers, extractors, badges,
quarter trims and roof garnishes; the hood's weatherstrip and release cable (03-cad B01).

Pure python: read by the build (FreeCAD) and by export_scene. Every anchor is the body's or the cabin's
figure (unibody/params.py, cabin/params.py - one home); the fittings' sizes and exact places are guesses.
NOTHING is measured on the car (R11). CAR_FRAME; every part's origin is the car's.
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

    def take(key, src, sname, skey):
        b = src[skey]
        P[key] = Dim(b.value, b.how, "%s %s (%s)" % (sname, skey, b.source), b.note, [], skey.replace("_", " "))

    for k in ("door_front_y", "door_rear_y", "belt_z", "sill_top", "sill_in", "sill_out", "roof_front_y", "roof_rear_y", "roof_rear_z",
              "roof_half", "tail_y", "tail_z", "front_oh", "rear_oh", "rad_y", "kick_y", "rear_floor_z", "ws_base_y", "ws_base_z"):
        take(k, B, "unibody", k)
    for k in ("dash_face_y", "dash_bottom_z", "seat_x", "firewall_y"):
        take(k, C, "cabin", k)
    return P


ITEMS = (  # (id, record, name, system, zone, side, colour)
    ("PT800-L", "PT800", "Front door hinges, left (upper and lower)", "body", "doors", "L", "rail"),
    ("PT800-R", "PT800", "Front door hinges, right (upper and lower)", "body", "doors", "R", "rail"),
    ("PT801-L", "PT801", "Front door lock, left", "body", "doors", "L", "rail"),
    ("PT801-R", "PT801", "Front door lock, right", "body", "doors", "R", "rail"),
    ("PT805-L", "PT805", "Door outer handle, left", "body", "doors", "L", "nut"),
    ("PT805-R", "PT805", "Door outer handle, right", "body", "doors", "R", "nut"),
    ("PT803-L", "PT803", "Door inner handle, left", "body", "doors", "L", "nut"),
    ("PT803-R", "PT803", "Door inner handle, right", "body", "doors", "R", "nut"),
    ("PT799-L", "PT799", "Door weatherstrip, left", "body", "doors", "L", "tyre"),
    ("PT799-R", "PT799", "Door weatherstrip, right", "body", "doors", "R", "tyre"),
    ("PT811-L", "PT811", "Back door (hatch) hinge, left", "body", "cargo", "L", "rail"),
    ("PT811-R", "PT811", "Back door (hatch) hinge, right", "body", "cargo", "R", "rail"),
    ("PT815-L", "PT815", "Back door damper stay, left", "body", "cargo", "L", "steel"),
    ("PT815-R", "PT815", "Back door damper stay, right", "body", "cargo", "R", "steel"),
    ("PT812", "PT812", "Back door (hatch) lock", "body", "cargo", None, "rail"),
    ("PT814", "PT814", "Back door lock striker", "body", "cargo", None, "nut"),
    ("PT822", "PT822", "Instrument panel frame", "body", "dash", None, "rail"),
    ("PT830", "PT830", "Glove box tray", "body", "dash", None, "tyre"),
    ("PT831", "PT831", "Glove box lid", "body", "dash", None, "tyre"),
    ("PT619", "PT619", "Meter hood", "electrical", "dash", None, "tyre"),
    ("PT750", "PT750", "Front spoiler (air dam)", "body", "front", None, "tyre"),
    ("PT715", "PT715", "Front bumper reinforcement", "body", "front", None, "rail"),
    ("PT791", "PT791", "Floor heat insulators (over the exhaust)", "body", "underbody", None, "steel"),
    ("PT793", "PT793", "Fuel tank insulators", "body", "underbody", None, "tyre"),
    ("PT802-L", "PT802", "Front door striker, left", "body", "doors", "L", "nut"),
    ("PT802-R", "PT802", "Front door striker, right", "body", "doors", "R", "nut"),
    ("PT763-L", "PT763", "Instrument panel bracket, left", "body", "dash", "L", "rail"),
    ("PT763-R", "PT763", "Instrument panel bracket, right", "body", "dash", "R", "rail"),
    ("PT785", "PT785", "Jack bracket", "body", "cargo", None, "rail"),
    ("PT790", "PT790", "Tie-down hook", "body", "cargo", None, "rail"),
    ("PT759-L", "PT759", "Splash shield, rear left", "body", "rear", "L", "tyre"),
    ("PT759-R", "PT759", "Splash shield, rear right", "body", "rear", "R", "tyre"),
    ("PT760-L", "PT760", "Seal rubber, left", "body", "doors", "L", "tyre"),
    ("PT760-R", "PT760", "Seal rubber, right", "body", "doors", "R", "tyre"),
    ("PT765", "PT765", "Rear drain hoses", "body", "cargo", None, "tyre"),
    ("PT786", "PT786", "Floor drain plugs and hole covers", "body", "underbody", None, "tyre"),
    ("PT713", "PT713", "Fuel filler lid lock", "body", "rear", None, "rail"),
    ("PT816", "PT816", "Back door room lamp switch", "electrical", "cargo", None, "rail"),
    ("PT717-L", "PT717", "Front bumper shock absorber, left", "body", "front", "L", "steel"),
    ("PT717-R", "PT717", "Front bumper shock absorber, right", "body", "front", "R", "steel"),
    ("PT719", "PT719", "Front licence plate holder", "body", "front", None, "tyre"),
    ("PT720", "PT720", "Radiator grille", "body", "front", None, "tyre"),
    ("PT721-L", "PT721", "Front lamp bezel, left", "body", "front", "L", "tyre"),
    ("PT721-R", "PT721", "Front lamp bezel, right", "body", "front", "R", "tyre"),
    ("PT723", "PT723", "Rear bumper reinforcement", "body", "rear", None, "rail"),
    ("PT725-L", "PT725", "Rear bumper shock absorber, left", "body", "rear", "L", "steel"),
    ("PT725-R", "PT725", "Rear bumper shock absorber, right", "body", "rear", "R", "steel"),
    ("PT728", "PT728", "Rear licence plate holder", "body", "rear", None, "tyre"),
    ("PT743", "PT743", "Rear spoiler", "body", "cargo", None, "tyre"),
    ("PT741-L", "PT741", "Body air extractor, left", "body", "rear", "L", "tyre"),
    ("PT741-R", "PT741", "Body air extractor, right", "body", "rear", "R", "tyre"),
    ("PT736-L", "PT736", "Side name badge, left", "body", "front", "L", "nut"),
    ("PT736-R", "PT736", "Side name badge, right", "body", "front", "R", "nut"),
    ("PT737", "PT737", "Front ornament (MAZDA)", "body", "front", None, "nut"),
    ("PT738", "PT738", "Rear ornament (MAZDA)", "body", "rear", None, "nut"),
    ("PT933", "PT933", "Quarter trim, left", "body", "cabin", "L", "tyre"),
    ("PT932", "PT932", "Quarter trim, right", "body", "cabin", "R", "tyre"),
    ("PT917", "PT917", "Roof trim garnish, front", "body", "cabin", None, "tyre"),
    ("PT919", "PT919", "Roof side garnish, left", "body", "cabin", "L", "tyre"),
    ("PT918", "PT918", "Roof side garnish, right", "body", "cabin", "R", "tyre"),
    ("PT749", "PT749", "Hood weatherstrip", "body", "engine_bay", None, "tyre"),
    ("PT748", "PT748", "Hood release cable", "body", "engine_bay", None, "nut"),
)


DOOR = ["door_front_y", "door_rear_y", "belt_z", "sill_top", "sill_in", "sill_out"]
HATCH = ["roof_rear_y", "roof_rear_z", "tail_y", "tail_z", "roof_half"]
DASH = ["dash_face_y", "dash_bottom_z", "firewall_y", "seat_x", "ws_base_z"]
DIMS = {"PT800": DOOR, "PT801": DOOR, "PT805": DOOR, "PT803": DOOR, "PT799": DOOR,
        "PT811": HATCH, "PT815": HATCH, "PT812": HATCH, "PT814": HATCH, "PT741": HATCH, "PT743": HATCH,
        "PT822": DASH, "PT830": DASH, "PT831": DASH, "PT619": DASH,
        "PT791": ["kick_y", "dash_face_y"], "PT793": ["rear_floor_z", "tail_y"], "PT802": DOOR, "PT763": DASH, "PT785": ["rear_floor_z", "kick_y"],
        "PT790": ["rear_floor_z", "tail_y"], "PT759": ["rear_oh", "tail_z"], "PT760": DOOR, "PT765": ["rear_floor_z"], "PT786": ["kick_y"],
        "PT713": ["tail_y"], "PT816": HATCH,
        "PT750": ["front_oh"], "PT715": ["front_oh"], "PT717": ["front_oh"], "PT719": ["front_oh"], "PT720": ["front_oh", "rad_y"],
        "PT721": ["front_oh"], "PT723": ["rear_oh"], "PT725": ["rear_oh"], "PT728": ["rear_oh"], "PT737": ["front_oh"], "PT738": ["rear_oh"], "PT736": ["sill_out"],
        "PT933": ["kick_y", "tail_y", "rear_floor_z", "belt_z", "sill_in"], "PT932": ["kick_y", "tail_y", "rear_floor_z", "belt_z", "sill_in"],
        "PT917": ["roof_front_y", "roof_rear_y", "roof_half"], "PT918": ["roof_front_y", "roof_rear_y", "roof_half"],
        "PT919": ["roof_front_y", "roof_rear_y", "roof_half"], "PT749": ["ws_base_y"], "PT748": ["rad_y", "firewall_y"]}


def parts(P):
    conf = "the anchors are the body's and cabin's figures; every fitting's size and place is a guess (R11)"
    return [part(pid, rec, name=nm, kind="part", origin=(0.0, 0.0, 0.0), made_from="guess", source="fittings/params.py",
                 place_from="the car's frame (fittings/params.py)", dims=DIMS[rec], colour=col, zone=zone, side=side, system=sys_,
                 mate={"to": "PT704", "kind": "bolted", "fasteners": [], "apart": (0.0, 0.0, 80.0) if not side else ((-1 if side == "L" else 1) * 120.0, 0.0, 0.0), "offset": ""},
                 origin_note="the car's origin; the glb is built in the car's frame", confirm_text=conf)
            for pid, rec, nm, sys_, zone, side, col in ITEMS]
