"""harness/params.py - the FACTORY wiring as it stands on the car: the front, engine, instrument, rear,
transmission and A/C harnesses as bundles along guessed routes, the fuse block and its fuses, the fusible
links, the relays, the resistor, the hatch's cords (03-cad B01).

This is the old harness the electrical project replaces whole (no splices, nothing of it kept); the new
harness is 02-electrical's, drawn in its own scene from its routes and legs. Pure python: read by the
build (FreeCAD) and by export_scene. Anchors are other assemblies' figures (one home); every route and
place is a guess. NOTHING is measured on the car (R11). CAR_FRAME; origins at the car's.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from partlib import Dim, Params, part  # noqa: E402
from unibody.params import params as body_params  # noqa: E402
from cabin.params import params as cabin_params  # noqa: E402
from bay.params import params as bay_params  # noqa: E402


def params(dt):
    P = Params()
    srcs = {"unibody": body_params(dt), "cabin": cabin_params(dt), "bay": bay_params(dt)}
    for sname, keys in (("unibody", ("firewall_y", "door_front_y", "door_rear_y", "sill_in", "kick_y", "rear_floor_z", "roof_rear_y",
                                     "rear_oh", "tail_y", "tail_z", "rad_y", "front_oh")),
                        ("cabin", ("dash_face_y", "dash_bottom_z", "floor_z")),
                        ("bay", ("bat_x", "bat_y", "bat_z"))):
        for k in keys:
            b = srcs[sname][k]
            P[k] = Dim(b.value, b.how, "%s %s (%s)" % (sname, k, b.source), b.note, [], k.replace("_", " "))
    P["bundle_d"] = Dim(18.0, "guess", "", "a main bundle's diameter in its tape", [], "harness bundle diameter")
    return P


ITEMS = (  # id, name, system, zone, colour
    ("PT309", "Front harness (factory)", "electrical", "front", "tyre"),
    ("PT321", "Engine harness (factory)", "electrical", "engine_bay", "tyre"),
    ("PT323", "Transmission harness (factory)", "electrical", "underbody", "tyre"),
    ("PT325", "Instrument harness (factory)", "electrical", "dash", "tyre"),
    ("PT318", "Rear harness (factory)", "electrical", "rear", "tyre"),
    ("PT245", "A/C wire harness, engine bay (factory)", "climate", "engine_bay", "tyre"),
    ("PT226", "Blower wiring", "climate", "dash", "tyre"),
    ("PT253", "A/C evaporator wire harnesses", "climate", "dash", "tyre"),
    ("PT310", "Fuse block", "electrical", "dash", "rail"),
    ("PT311", "Fuse block cover", "electrical", "dash", "tyre"),
    ("PT312", "Fuses, 10 A", "electrical", "dash", "nut"),
    ("PT313", "Fuses, 15 A", "electrical", "dash", "nut"),
    ("PT314", "Fuses, 20 A", "electrical", "dash", "nut"),
    ("PT315", "Fuse, 30 A", "electrical", "dash", "nut"),
    ("PT316", "Fusible links, brown", "electrical", "engine_bay", "rail"),
    ("PT317", "Fusible link, black", "electrical", "engine_bay", "tyre"),
    ("PT322", "Engine harness fusible link", "electrical", "engine_bay", "rail"),
    ("PT324", "Short connector", "electrical", "engine_bay", "rail"),
    ("PT255", "Resistor on bracket (engine bay)", "electrical", "engine_bay", "steel"),
    ("PT304", "Lamp checker relay", "electrical", "dash", "rail"),
    ("PT306", "Choke and check relay", "electrical", "engine_bay", "rail"),
    ("PT307", "Power antenna relay", "electrical", "dash", "rail"),
    ("PT308", "3-point relay", "electrical", "engine_bay", "rail"),
    ("PT319", "Rear defogger cord", "electrical", "cargo", "tyre"),
    ("PT320", "Rear wiper terminals", "electrical", "cargo", "rail"),
)


def parts(P):
    conf = "every route and place is a guess (R11); the factory harness the electrical project replaces"
    return [part(pid, pid, name=nm, kind="part", origin=(0.0, 0.0, 0.0), made_from="guess", source="harness/params.py",
                 place_from="the car's frame (harness/params.py)", dims=["bundle_d"], colour=col, zone=zone, system=sys_,
                 mate={"to": "PT704", "kind": "clipped", "fasteners": [], "apart": (0.0, 0.0, 50.0), "offset": ""},
                 origin_note="the car's origin; the glb is built in the car's frame", confirm_text=conf,
                 note="the factory wiring as it stands; 02-electrical replaces it whole") for pid, nm, sys_, zone, col in ITEMS]
