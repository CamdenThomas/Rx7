"""internals/params.py - what is inside the housings: the 12A's rotors, eccentric shaft, stationary gears and drive
plate (PT326); the 3N71B's converter, pump, clutches, planetaries, band, shafts and valve body; the differential's
gears, case and bearings; the steering box's worm and sector (03-cad B01).

Pure python: read by the build (FreeCAD) and by export_scene. Places come from the assemblies that own the
housings (powertrain's stack, chassis' axle and box - one home). The rotor is exact to the record: its apexes
lie on the housing's trochoid, its centre e (SP-821) from the shaft, its tips at R (derived in powertrain from
SP-010 / SP-821 / SP-838); the journals are SP-822 (main 43) and SP-823 (rotor 74). Everything else inside is
sized by guess within its housing. NOTHING is measured on the car (R11). CAR_FRAME; origins at the car's.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from partlib import Dim, Params, part  # noqa: E402
from powertrain.params import params as pt_params, stack  # noqa: E402
from chassis.params import params as chassis_params  # noqa: E402


def params(dt):
    P = Params()
    PT, C = pt_params(dt), chassis_params(dt)

    def take(key, src, sname, skey, parts):
        b = src[skey]
        P[key] = Dim(b.value, b.how, "%s %s (%s)" % (sname, skey, b.source), b.note, parts, skey.replace("_", " "))

    for k in ("R", "e", "b", "shaft_z", "front_y", "front_t", "rear_t", "mid_t"):
        take(k, PT, "powertrain", k, ["PT088", "PT079", "PT066", "PT067"])
    for k in ("axle_y", "wheel_z", "pinion_drop", "nose_len", "case_spread", "box_x", "box_y", "box_z"):
        take(k, C, "chassis", k, ["PT437", "PT440", "PT476", "PT477"])
    P["main_j"] = Dim(43.0, "factory", "SP-822", "", ["PT079"], "main journal diameter")
    P["rotor_j"] = Dim(74.0, "factory", "SP-823", "", ["PT079", "PT089"], "rotor journal diameter")
    P["flank"] = Dim(16.0, "guess", "", "each rotor flank's bulge beyond the chord between its apexes", ["PT088"], "rotor flank bulge")
    P["ring_d"] = Dim(178.0, "guess", "SP-1423 (the case spread 185.4 bounds it)", "a 7 in crown wheel", ["PT437"], "ring gear diameter")
    P._PT = PT
    return P


ITEMS = (  # id, record, name, system, zone, side, colour
    ("PT088-front", "PT088", "Rotor, front", "engine", "engine_bay", "front", "steel"),
    ("PT088-rear", "PT088", "Rotor, rear", "engine", "engine_bay", "rear", "steel"),
    ("PT079", "PT079", "Eccentric shaft", "engine", "engine_bay", None, "nut"),
    ("PT066", "PT066", "Front stationary gear", "engine", "engine_bay", None, "nut"),
    ("PT067", "PT067", "Rear stationary gear", "engine", "engine_bay", None, "nut"),
    ("PT326", "PT326", "Drive plate (flexplate) with adapter (the automatic's; the flywheel PT087 is the manual car's)", "engine", "engine_bay", None, "rail"),
    ("PT104", "PT104", "Oil pump", "engine", "engine_bay", None, "rail"),
    ("PT330", "PT330", "Torque converter", "transmission", "underbody", None, "hub"),
    ("PT332", "PT332", "Transmission oil pump", "transmission", "underbody", None, "rail"),
    ("PT336", "PT336", "Input shaft", "transmission", "underbody", None, "nut"),
    ("PT361", "PT361", "Front clutch", "transmission", "underbody", None, "rail"),
    ("PT360", "PT360", "Brake band (kickdown band)", "transmission", "underbody", None, "tyre"),
    ("PT370", "PT370", "Rear clutch", "transmission", "underbody", None, "rail"),
    ("PT374", "PT374", "Front planetary carrier", "transmission", "underbody", None, "nut"),
    ("PT375", "PT375", "Sun gear and connecting shell", "transmission", "underbody", None, "nut"),
    ("PT378", "PT378", "Rear planetary carrier", "transmission", "underbody", None, "nut"),
    ("PT386", "PT386", "Connecting drum (low and reverse)", "transmission", "underbody", None, "rail"),
    ("PT390", "PT390", "Low and reverse brake", "transmission", "underbody", None, "tyre"),
    ("PT383", "PT383", "Output shaft", "transmission", "underbody", None, "nut"),
    ("PT351", "PT351", "Control valve body", "transmission", "underbody", None, "hub"),
    ("PT344", "PT344", "Band servo", "transmission", "underbody", None, "rail"),
    ("PT408", "PT408", "Parking pawl", "transmission", "underbody", None, "nut"),
    ("PT437", "PT437", "Final drive gear set (ring gear and drive pinion)", "driveline", "underbody", None, "nut"),
    ("PT440", "PT440", "Differential case", "driveline", "underbody", None, "rail"),
    ("PT441", "PT441", "Differential side gears", "driveline", "underbody", None, "nut"),
    ("PT442", "PT442", "Differential pinion gears", "driveline", "underbody", None, "nut"),
    ("PT443", "PT443", "Differential pinion shaft", "driveline", "underbody", None, "steel"),
    ("PT444", "PT444", "Differential side bearings", "driveline", "underbody", None, "tyre"),
    ("PT438", "PT438", "Drive pinion front bearing", "driveline", "underbody", None, "tyre"),
    ("PT439", "PT439", "Drive pinion rear bearing", "driveline", "underbody", None, "tyre"),
    ("PT476", "PT476", "Steering worm and ball nut", "steering", "engine_bay", None, "nut"),
    ("PT477", "PT477", "Steering sector shaft", "steering", "engine_bay", None, "nut"),
)
PARENT = {"engine": "PT063", "transmission": "PT340", "driveline": "PT434", "steering": "PT053"}


def parts(P):
    conf = "the rotor is exact to the record's trochoid; every other inside part is sized by guess (R11)"
    return [part(pid, rec, name=nm, kind="part", origin=(0.0, 0.0, 0.0), made_from="factory" if rec in ("PT088", "PT079") else "guess",
                 source="internals/params.py", place_from="its housing's assembly (internals/params.py)",
                 dims=(["R", "e", "b", "shaft_z", "flank"] if rec == "PT088" else ["main_j", "rotor_j", "e", "shaft_z"] if rec == "PT079"
                       else ["ring_d", "case_spread", "axle_y"] if sys_ == "driveline" else ["box_x", "box_y", "box_z"] if sys_ == "steering"
                       else ["shaft_z"]),
                 mate={"to": PARENT[sys_], "kind": "fits-in", "fasteners": [], "apart": (0.0, -250.0, 0.0) if sys_ != "driveline" else (0.0, 0.0, -250.0), "offset": ""},
                 colour=col, zone=zone, side=side, system=sys_, origin_note="the car's origin; the glb is built in the car's frame",
                 confirm_text=conf) for pid, rec, nm, sys_, zone, side, col in ITEMS]
