"""placed/params.py - parts with no drawn parent, placed where the car keeps them instead of spread through their
zone: the cabin's, cargo's and pillars' trims and pads, the cargo's lamp, straps and tools; the hatch glass's grid,
weatherstrip, moulding and rear wiper; the dash's switches and gauges; the doors' switches and glass weatherstrips;
the 12A's sensors, filler, plugs and emission valves; the side turn lamps; the transmission's switches and clutch
packs (03-cad B01).

Pure python: read by the build (FreeCAD) and by export_scene. Every anchor is another assembly's figure (one
home); each part's own size and exact place are guesses. NOTHING is measured on the car (R11). CAR_FRAME.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from partlib import Dim, Params, part  # noqa: E402
from unibody.params import params as body_params  # noqa: E402
from cabin.params import params as cabin_params  # noqa: E402
from bay.params import params as bay_params  # noqa: E402
from powertrain.params import params as pt_params  # noqa: E402


def params(dt):
    P = Params()
    srcs = {"unibody": body_params(dt), "cabin": cabin_params(dt), "bay": bay_params(dt), "powertrain": pt_params(dt)}
    for sname, keys in (("unibody", ("firewall_y", "door_front_y", "door_rear_y", "sill_in", "sill_out", "sill_top", "kick_y", "rear_floor_z",
                                     "roof_front_y", "roof_rear_y", "roof_rear_z", "roof_half", "rear_oh", "tail_y", "tail_z", "rad_y",
                                     "front_oh", "ws_base_y", "ws_base_z", "ws_corner_y", "ws_corner_z", "belt_z", "bpillar_top_y",
                                     "rear_panel_y", "wheelbase", "arch_r", "half_w")),
                        ("cabin", ("dash_face_y", "dash_bottom_z", "floor_z", "seat_x", "pedal_y", "h_point_y")),
                        ("powertrain", ("shaft_z", "front_y", "axle_y"))):
        for k in keys:
            b = srcs[sname][k]
            P[k] = Dim(b.value, b.how, "%s %s (%s)" % (sname, k, b.source), b.note, [], k.replace("_", " "))
    P._PT = srcs["powertrain"]
    return P


# id, name override (None: the parts row's), colour
ITEMS = [
    ("PT930", "tyre"), ("PT931", "tyre"), ("PT934", "nut"), ("PT935", "nut"), ("PT920", "tyre"), ("PT921", "tyre"), ("PT922", "tyre"), ("PT923", "tyre"),
    ("PT924", "tyre"), ("PT925", "tyre"), ("PT926", "tyre"), ("PT927", "tyre"), ("PT928", "tyre"), ("PT929", "tyre"), ("PT941", "skin"), ("PT942", "skin"),
    ("PT943", "skin"), ("PT952", "nut"), ("PT552", "tyre"), ("PT936", "tyre"), ("PT937", "tyre"), ("PT938", "tyre"), ("PT939", "tyre"), ("PT940", "tyre"),
    ("PT946", "tyre"), ("PT947", "skin"), ("PT948", "skin"), ("PT953", "tyre"), ("PT954", "tyre"), ("PT965", "tyre"), ("PT966", "steel"), ("PT967", "steel"),
    ("PT611", "skin"), ("PT613", "skin"), ("PT612", "skin"), ("PT030", "rail"), ("PT037", "nut"), ("PT817", "tyre"), ("PT818", "nut"), ("PT688", "rail"),
    ("PT689", "rail"), ("PT690", "rail"), ("PT691", "rail"), ("PT692", "rail"), ("PT693", "rail"), ("PT695", "tyre"), ("PT696", "tyre"), ("PT697", "tyre"),
    ("PT702", "tyre"), ("PT036", "rail"), ("PT634", "rail"), ("PT635", "rail"), ("PT034", "rail"), ("PT636", "rail"), ("PT637", "rail"), ("PT659", "tyre"),
    ("PT711", "nut"), ("PT028", "rail"), ("PT977", "rail"), ("PT645", "rail"), ("PT643", "rail"), ("PT914", "tyre"), ("PT915", "tyre"), ("PT644", "rail"),
    ("PT646", "rail"),
    # the engine bay, the lamps on the body's sides, the transmission's own
    ("PT594", "rail"), ("PT229", "rail"), ("PT041", "tyre"), ("PT074", "steel"), ("PT076", "nut"), ("PT110", "hub"), ("PT004", "nut"), ("PT291", "nut"),
    ("PT023", "nut"), ("PT294", "nut"), ("PT295", "nut"), ("PT012", "tyre"), ("PT019", "nut"), ("PT058", "skin"), ("PT121", "tyre"), ("PT293", "rail"),
    ("PT675", "tyre"), ("PT676", "tyre"), ("PT038", "rail"), ("PT305", "rail"), ("PT598", "nut"), ("PT600", "nut"), ("PT599", "skin"), ("PT608", "nut"),
    ("PT610", "nut"), ("PT609", "skin"), ("PT550", "steel"), ("PT099", "nut"), ("PT109", "rail"), ("PT120", "rail"), ("PT135", "rail"), ("PT134", "skin"),
    ("PT152", "rail"), ("PT153", "tyre"), ("PT154", "rail"), ("PT155", "rail"), ("PT156", "rail"), ("PT157", "steel"), ("PT158", "tyre"), ("PT159", "rail"),
    ("PT160", "rail"), ("PT161", "rail"), ("PT162", "rail"), ("PT297", "rail"), ("PT544", "rail"), ("PT545", "steel"), ("PT546", "tyre"), ("PT547", "steel"),
    ("PT978", "nut"), ("PT979", "nut"), ("PT980", "nut"), ("PT981", "nut"), ("PT982", "nut"), ("PT983", "nut"), ("PT984", "nut"), ("PT985", "nut"),
    ("PT986", "nut"), ("PT987", "tyre"), ("PT298", "rail"), ("PT299", "rail"), ("PT180", "rail"), ("PT363", "rail"), ("PT365", "nut"), ("PT366", "rail"),
    ("PT367", "steel"), ("PT368", "tyre"), ("PT379", "nut"),
]


def parts(P):
    import csv
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
    rows = {r["id"]: r for r in csv.DictReader(open(os.path.join(root, "00-CAR", "data", "parts.csv"), encoding="utf-8"))}
    conf = "its place is where the car keeps such a part, its size a guess (R11)"
    out = []
    for pid, col in ITEMS:
        r = rows[pid]
        out.append(part(pid, pid, name=r["name"], kind="part", origin=(0.0, 0.0, 0.0), made_from="guess", source="placed/params.py",
                        place_from="the car's frame (placed/params.py)", dims=[], colour=col, zone=r.get("zone") or "cabin",
                        system=r.get("system") or "body", mate={"to": "PT704", "kind": "clipped", "fasteners": [], "apart": (0.0, 0.0, 60.0), "offset": ""},
                        origin_note="the car's origin; the glb is built in the car's frame", confirm_text=conf))
    return out
