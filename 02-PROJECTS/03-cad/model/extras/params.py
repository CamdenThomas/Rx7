"""extras/params.py - the remaining visible fittings: the A/C compressor, its bracket and hoses; the ATF cooler
lines; the air intake ducts; the throttle and choke cables; the coil wires; the column covers, combination
switch, ignition lock, shift knob and foot rest; the audio (amplifiers, speakers, antenna); the chime,
lighter, CPU and cruise unit; the blower motor and fan; the heater pipe and hose no. 3; the defroster
hoses; the wheels' centre caps and valves; the spare's clamp and the jack handle (03-cad B01).

Pure python: read by the build (FreeCAD) and by export_scene. Every anchor is another assembly's point,
read from its params (one home); these parts' own sizes and places are guesses, and the A/C is drawn as
a car with A/C has it. NOTHING is measured on the car (R11). CAR_FRAME; origins at the car's.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from partlib import Dim, Params, part  # noqa: E402
from unibody.params import params as body_params  # noqa: E402
from cabin.params import params as cabin_params  # noqa: E402
from bay.params import params as bay_params  # noqa: E402
from powertrain.params import params as pt_params, stack  # noqa: E402
from chassis.params import params as chassis_params  # noqa: E402
from corner.params import params as corner_params  # noqa: E402


def params(dt):
    P = Params()
    srcs = {"unibody": body_params(dt), "cabin": cabin_params(dt), "bay": bay_params(dt), "powertrain": pt_params(dt),
            "chassis": chassis_params(dt), "corner": corner_params(dt)}
    for sname, keys in (("unibody", ("ws_base_y", "ws_base_z", "door_front_y", "door_rear_y", "sill_in", "kick_y", "rear_floor_z",
                                     "roof_rear_y", "tail_z", "roof_half", "rear_oh")),
                        ("cabin", ("dash_face_y", "dash_bottom_z", "seat_x", "wheel_y", "wheel_z", "column_angle", "floor_z", "firewall_y",
                                   "tunnel_h", "console_len", "pedal_y")),
                        ("bay", ("rad_y", "rad_z", "core_h")),
                        ("powertrain", ("shaft_z", "front_y", "axle_y")),
                        ("chassis", ("track_f_half", "track_r_half", "wheel_z")),
                        ("corner", ("offset", "disc_t", "rim_dia"))):
        for k in keys:
            b = srcs[sname][k]
            P[k] = Dim(b.value, b.how, "%s %s (%s)" % (sname, k, b.source), b.note, [], k.replace("_", " "))
    P._PT = srcs["powertrain"]
    return P


ITEMS = (  # id, record, name, system, zone, side, colour, dims
    ("PT230", "PT230", "A/C compressor and clutch (on a car with A/C)", "climate", "engine_bay", None, "steel", ["shaft_z", "front_y"]),
    ("PT228", "PT228", "A/C compressor bracket and strap", "climate", "engine_bay", None, "rail", ["shaft_z", "front_y"]),
    ("PT244", "PT244", "A/C suction and discharge hoses", "climate", "engine_bay", None, "tyre", ["shaft_z", "firewall_y"]),
    ("PT242", "PT242", "A/C liquid hose, condenser to receiver-drier", "climate", "engine_bay", None, "tyre", ["rad_y"]),
    ("PT243", "PT243", "A/C liquid hose, receiver-drier to evaporator", "climate", "engine_bay", None, "tyre", ["rad_y", "firewall_y"]),
    ("PT338", "PT338", "ATF cooler pipes", "transmission", "underbody", None, "steel", ["rad_y", "shaft_z"]),
    ("PT339", "PT339", "ATF cooler hoses", "transmission", "engine_bay", None, "tyre", ["rad_y", "rad_z", "core_h"]),
    ("PT129", "PT129", "Air intake pipe (snorkel)", "fuel", "engine_bay", None, "tyre", ["rad_y", "shaft_z"]),
    ("PT130", "PT130", "Hot air hose", "fuel", "engine_bay", None, "steel", ["shaft_z"]),
    ("PT103", "PT103", "Hot air duct", "engine", "engine_bay", None, "steel", ["shaft_z"]),
    ("PT166", "PT166", "Accelerator cable", "fuel", "engine_bay", None, "nut", ["firewall_y", "pedal_y"]),
    ("PT133", "PT133", "Starting assist cable", "fuel", "engine_bay", None, "nut", ["firewall_y", "dash_face_y"]),
    ("PT018", "PT018", "Coil wires", "ignition", "engine_bay", None, "tyre", ["shaft_z"]),
    ("PT850", "PT850", "Steering column cover, right half", "body", "dash", "R", "tyre", ["wheel_y", "wheel_z", "column_angle", "seat_x"]),
    ("PT851", "PT851", "Steering column cover, left half", "body", "dash", "L", "tyre", ["wheel_y", "wheel_z", "column_angle", "seat_x"]),
    ("PT638", "PT638", "Combination switch (steering column)", "electrical", "dash", None, "rail", ["wheel_y", "wheel_z", "column_angle"]),
    ("PT707", "PT707", "Steering lock and ignition key cylinder", "body", "dash", None, "nut", ["wheel_y", "wheel_z", "column_angle"]),
    ("PT412", "PT412", "Shift knob", "transmission", "dash", None, "tyre", ["dash_face_y", "console_len", "tunnel_h"]),
    ("PT558", "PT558", "Foot rest", "body", "cabin", None, "tyre", ["pedal_y", "floor_z", "seat_x"]),
    ("PT660", "PT660", "Main amplifier", "electrical", "dash", None, "rail", ["dash_face_y"]),
    ("PT661", "PT661", "Front power amplifier", "electrical", "dash", None, "rail", ["dash_face_y"]),
    ("PT662-L", "PT662", "Front speaker, left", "electrical", "doors", "L", "tyre", ["door_front_y", "sill_in"]),
    ("PT662-R", "PT662", "Front speaker, right", "electrical", "doors", "R", "tyre", ["door_front_y", "sill_in"]),
    ("PT664-L", "PT664", "Rear speaker, left", "electrical", "cargo", "L", "tyre", ["roof_rear_y", "roof_half"]),
    ("PT664-R", "PT664", "Rear speaker, right", "electrical", "cargo", "R", "tyre", ["roof_rear_y", "roof_half"]),
    ("PT668", "PT668", "Power antenna (with its mast)", "electrical", "rear", None, "nut", ["rear_oh", "tail_z"]),
    ("PT630", "PT630", "Warning chime", "electrical", "dash", None, "rail", ["dash_face_y"]),
    ("PT631", "PT631", "Cigar lighter", "electrical", "dash", None, "nut", ["dash_face_y"]),
    ("PT301", "PT301", "Central processing unit (warning and flasher control)", "electrical", "dash", None, "rail", ["dash_face_y"]),
    ("PT649", "PT649", "Auto cruise control unit", "electrical", "dash", None, "rail", ["dash_face_y"]),
    ("PT039", "PT039", "Blower motor", "climate", "dash", None, "steel", ["dash_face_y"]),
    ("PT223", "PT223", "Blower fan wheel", "climate", "dash", None, "tyre", ["dash_face_y"]),
    ("PT213", "PT213", "Heater pipe", "climate", "engine_bay", None, "steel", ["firewall_y"]),
    ("PT212", "PT212", "Heater hose no. 3", "climate", "engine_bay", None, "tyre", ["firewall_y", "shaft_z"]),
    ("PT867", "PT867", "Defroster hoses", "climate", "dash", None, "tyre", ["ws_base_y", "ws_base_z", "dash_face_y"]),
    ("PT534", "PT534", "Spare tyre clamp", "wheels", "cargo", None, "rail", ["rear_floor_z"]),
    ("PT132", "PT132", "Starting assist motor", "fuel", "engine_bay", None, "steel", ["shaft_z", "firewall_y"]),
    ("PT008", "PT008", "Fuel pressure regulator", "fuel", "engine_bay", None, "steel", ["shaft_z", "firewall_y"]),
    ("PT010", "PT010", "Fuel cut-off", "fuel", "dash", None, "rail", ["dash_face_y"]),
    ("PT011", "PT011", "Fuel line, 3/8 in (hose, pressure regulator to carburettor)", "fuel", "engine_bay", None, "tyre", ["shaft_z"]),
    ("PT029", "PT029", "Interval wiper control unit", "electrical", "dash", None, "rail", ["dash_face_y"]),
    ("PT296", "PT296", "Emission control unit", "engine", "dash", None, "rail", ["dash_face_y"]),
    ("PT300", "PT300", "Horn relay", "electrical", "engine_bay", None, "rail", ["rad_y"]),
    ("PT667", "PT667", "Audio diode", "electrical", "dash", None, "rail", ["dash_face_y"]),
    ("PT699", "PT699", "Rear washer tank", "electrical", "cargo", None, "skin", ["roof_rear_y", "rear_floor_z"]),
    ("PT700", "PT700", "Rear washer tank cap", "electrical", "cargo", None, "tyre", ["roof_rear_y", "rear_floor_z"]),
    ("PT701", "PT701", "Rear washer pump", "electrical", "cargo", None, "rail", ["roof_rear_y", "rear_floor_z"]),
    ("PT968", "PT968", "Model plate", "body", "engine_bay", None, "steel", ["firewall_y"]),
    ("PT969", "PT969", "Tire pressure label", "body", "doors", None, "skin", ["door_rear_y"]),
    ("PT970", "PT970", "Temporary spare tire label", "body", "cargo", None, "skin", ["rear_floor_z"]),
    ("PT971", "PT971", "Caution label (MVSS)", "body", "doors", None, "skin", ["door_rear_y"]),
    ("PT972", "PT972", "Fuel label", "body", "rear", None, "skin", ["rear_floor_z"]),
    ("PT973", "PT973", "Emission control label", "body", "engine_bay", None, "skin", ["rad_y"]),
    ("PT974", "PT974", "Vacuum hose routing label", "body", "engine_bay", None, "skin", ["rad_y"]),
    ("PT536", "PT536", "Jack handle", "wheels", "cargo", None, "rail", ["rear_floor_z"]),
) + tuple(("PT529-" + c, "PT529", "Wheel centre cap, %s" % c, "wheels", "corners", c, "nut", ["track_f_half", "track_r_half", "offset", "disc_t"])
          for c in ("FL", "FR", "RL", "RR")) + tuple(("PT531-" + c, "PT531", "Tyre valve, %s" % c, "wheels", "corners", c, "tyre",
                                                       ["track_f_half", "track_r_half", "rim_dia"]) for c in ("FL", "FR", "RL", "RR"))


def parts(P):
    conf = "the anchors are other assemblies' points; every size and place here is a guess (R11)"
    return [part(pid, rec, name=nm, kind="part", origin=(0.0, 0.0, 0.0), made_from="guess", source="extras/params.py",
                 place_from="the car's frame (extras/params.py)", dims=dims, colour=col, zone=zone,
                 side=side if side in ("L", "R", "FL", "FR", "RL", "RR") else None, system=sys_,
                 mate={"to": "PT704", "kind": "clipped", "fasteners": [], "apart": (0.0, 0.0, 60.0), "offset": ""},
                 origin_note="the car's origin; the glb is built in the car's frame", confirm_text=conf)
            for pid, rec, nm, sys_, zone, side, col, dims in ITEMS]
