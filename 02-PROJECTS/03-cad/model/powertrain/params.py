"""powertrain/params.py - the car's powertrain as it stands: the 12A, the 3N71B automatic and the exhaust (03-cad B01).

Pure python: read by the build (FreeCAD) and by export_scene. This is the car before the swap (00-CAR
is the car as it is): the dead 12A, its automatic and its exhaust, all of which the swap removes
(01-engine). The rotor housing's trochoid is derived from the record - a rotary's chamber displacement
is 3 sqrt(3) R e b, so SP-010's 573 cc with SP-821's e = 15 and SP-838's b = 69.8 gives R = 105.4 -
the side housings' thicknesses are the 1983 Technical Data's (S-040: front 40, intermediate 50, rear 60);
the rest are guesses fitted to the bay (the SA bay photo S-632 puts the front pulley on the line
between the strut towers) and to the 12A propeller shaft (SP-1396), and say so. NOTHING here is
measured on the car (R11). geometry.py builds every solid in the car's frame (CAR_FRAME).

Record: 00-CAR specs SP-010, SP-821, SP-838, SP-1396; datums DT15 (the automatic's engine side
reference, from hole A); parts PT001, PT061-PT064, PT077, PT086, PT101, PT136, PT126, PT054,
PT331, PT340, PT349, PT357, PT537-PT542; the accessories PT021 (water pump), PT025 (alternator), PT014
(distributor), PT013 (coils), PT003 (oil filter), PT026 (starter), PT149 (air pump), PT002 (metering
pump), PT198 (oil cooler) - placed as the SA bay photo (S-632) shows them: the alternator low on the right
of the front cover, the distributor above it, the oil filter standing at the front left.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from partlib import Dim, Params, part  # noqa: E402
from chassis.params import params as chassis_params  # noqa: E402
from unibody.params import params as body_params  # noqa: E402


def params(dt):
    P = Params()
    C = chassis_params(dt)

    def d(key, value, how, source, note, parts, label):
        P[key] = Dim(round(value, 2), how, source, note, parts, label)

    def take(key, skey, parts, label):
        b = C[skey]
        P[key] = Dim(b.value, b.how, "chassis %s (%s)" % (skey, b.source), b.note, parts, label)

    disp, e, b = 573.0, 15.0, 69.8
    d("e", e, "factory", "SP-821", "the rotor journal's eccentricity", ["PT061"], "eccentricity")
    d("b", b, "factory", "SP-838 (rotor width 69.8)", "the rotor housing's width taken as the rotor's", ["PT061"], "rotor housing width")
    d("R", disp * 1000.0 / (3 * math.sqrt(3) * e * b), "derived", "SP-010, SP-821, SP-838 (V = 3 sqrt3 R e b)",
      "the trochoid's generating radius from the chamber displacement", ["PT061", "PT063", "PT064", "PT062"], "generating radius")
    d("wall", 48.0, "guess", "", "the housing round the trochoid: its wall and water jacket", ["PT061", "PT063", "PT064", "PT062"], "housing wall round the trochoid")
    d("front_t", 40.0, "factory", "S-040 1983 Technical Data (DOC-061 p.3: side housings' width, front)", "", ["PT063"], "front housing thickness")
    d("rear_t", 60.0, "factory", "S-040 (DOC-061 p.3: rear)", "", ["PT064"], "rear housing thickness")
    d("mid_t", 50.0, "factory", "S-040 (DOC-061 p.3: intermediate)", "", ["PT062"], "intermediate housing thickness")
    d("shaft_z", 330.0, "guess", "", "the eccentric shaft's height: the pan above the ground clearance, the air cleaner under the hood",
      ["PT001", "PT054"], "eccentric shaft height")
    d("front_y", -20.0, "guess", "S-632 (the front pulley on the line between the strut towers)", "the pulley's front face",
      ["PT001", "PT086"], "engine front face, lengthwise")
    d("pan_depth", 95.0, "guess", "", "below the housings", ["PT077"], "oil pan depth")
    take("axle_y", "axle_y", ["PT054", "PT540", "PT541"], "rear axle, lengthwise")
    rb = body_params(dt)["rad_y"]
    P["rad_y"] = Dim(rb.value, rb.how, "unibody rad_y (%s)" % rb.source, rb.note, ["PT198"], "radiator support, lengthwise")
    P._C = C
    take("nose_len", "nose_len", ["PT054"], "carrier nose length")
    take("prop_len", "prop_len", ["PT054"], "propeller shaft length")
    d("exh_z", 190.0, "guess", "", "the pipe's centre under the floor; under the axle (its tube bottom about 259)", ["PT537", "PT540"], "exhaust pipe height")
    d("pipe_d", 55.0, "guess", "", "", ["PT537", "PT540"], "exhaust pipe diameter")
    d("muff_x", 300.0, "guess", "", "beside the tank's centre, under it", ["PT541"], "muffler, across")
    return P


def stack(P):
    """[(name, y front, y rear)] along the shaft, front to back, and the transmission's sections."""
    y = P.v("front_y")
    out = []
    for nm, t in (("pulley", 40.0), ("front cover", 50.0), ("front housing", P.v("front_t")), ("front rotor housing", P.v("b")),
                  ("intermediate housing", P.v("mid_t")), ("rear rotor housing", P.v("b")), ("rear housing", P.v("rear_t")),
                  ("drive plate", 25.0)):
        out.append((nm, y, y - t))
        y -= t
    out_y = P.v("axle_y") + P.v("nose_len") + P.v("prop_len")      # the transmission's output, where the shaft starts
    return out, out_y


def parts(P):
    conf = "every dimension but the trochoid; the places are guesses (R11)"
    st, out_y = stack(P)
    yb = {nm: (a, b) for nm, a, b in st}
    out = []

    def add(pid, record, name, origin, dims, system, made="guess", mate=None, colour="hub", zone="engine_bay", side=None, note=""):
        out.append(part(pid, record, name=name, kind="part", origin=origin, made_from=made, source="powertrain/params.py",
                        place_from="the car's frame (powertrain/params.py)", dims=dims, mate=mate, colour=colour, zone=zone,
                        side=side, system=system, origin_note="the part's reference point in the car's frame; its glb is built there",
                        confirm_text=conf, note=note))

    def m(to, apart, kind="bolted", fasteners=()):
        return {"to": to, "kind": kind, "fasteners": list(fasteners), "apart": tuple(apart), "offset": ""}

    z = P.v("shaft_z")
    trochoid = ["R", "e", "b", "wall", "shaft_z", "front_y"]
    add("PT086", "PT086", "Eccentric shaft pulley", (0.0, yb["pulley"][0], z), ["front_y", "shaft_z"], "engine",
        mate=m("PT063", (0, 150, 0)), colour="nut")
    add("PT063", "PT063", "Front housing", (0.0, yb["front housing"][0], z), trochoid + ["front_t"], "engine",
        mate=m("PT704", (0, 0, 500)))
    add("PT071", "PT071", "Front cover", (0.0, yb["front cover"][0], z), trochoid, "engine", mate=m("PT063", (0, 150, 0)))
    add("PT061-front", "PT061", "Rotor housing, front", (0.0, yb["front rotor housing"][0], z), trochoid, "engine",
        made="factory", mate=m("PT063", (0, -100, 0)), side="front")
    add("PT062", "PT062", "Intermediate housing", (0.0, yb["intermediate housing"][0], z), trochoid + ["mid_t"], "engine",
        mate=m("PT061-front", (0, -100, 0)))
    add("PT061-rear", "PT061", "Rotor housing, rear", (0.0, yb["rear rotor housing"][0], z), trochoid, "engine",
        made="factory", mate=m("PT062", (0, -100, 0)), side="rear")
    add("PT064", "PT064", "Rear housing", (0.0, yb["rear housing"][0], z), trochoid + ["rear_t"], "engine",
        mate=m("PT061-rear", (0, -100, 0)))
    add("PT077", "PT077", "Oil pan", (0.0, yb["front housing"][0], z), ["pan_depth", "R", "e", "wall"], "engine",
        mate=m("PT063", (0, 0, -150)), colour="rail")
    add("PT100", "PT100", "Intake manifold", (-40.0, yb["intermediate housing"][0], z + 160), ["shaft_z"], "engine",
        mate=m("PT062", (-150, 0, 100)), colour="hub", note="a runner to each rotor's port, its shape a guess")
    add("PT136", "PT136", "Carburettor", (-40.0, yb["intermediate housing"][0], z + 245), ["shaft_z"], "fuel",
        mate=m("PT100", (0, 0, 200)), colour="nut", note="which carburettor is on the car (the factory Nikki or the Weber, PT006) is the parts rows' business")
    add("PT126", "PT126", "Air cleaner assembly", (-40.0, yb["intermediate housing"][0], z + 330), ["shaft_z"], "fuel",
        mate=m("PT136", (0, 0, 150)), colour="tyre")
    add("PT101", "PT101", "Exhaust manifold (with its heat insulator)", (175.0, yb["intermediate housing"][0], z - 40), ["shaft_z"], "engine",
        mate=m("PT062", (150, 0, 0)), colour="steel", note="on the right, low - a guess")
    add("PT331", "PT331", "Converter housing", (0.0, yb["drive plate"][1], z), ["prop_len", "nose_len", "axle_y"], "transmission",
        mate=m("PT064", (0, -150, 0)), zone="underbody")
    add("PT340", "PT340", "Transmission case", (0.0, yb["drive plate"][1] - 215, z), ["prop_len"], "transmission",
        mate=m("PT331", (0, -100, 0)), zone="underbody")
    add("PT349", "PT349", "Extension housing", (0.0, out_y + 210, z), ["prop_len", "nose_len", "axle_y"], "transmission",
        mate=m("PT340", (0, -150, 0)), zone="underbody", note="its output meets the 12A propeller shaft's front (chassis PT422)")
    add("PT357", "PT357", "Transmission oil pan", (0.0, yb["drive plate"][1] - 215, z - 115), [], "transmission",
        mate=m("PT340", (0, 0, -100)), zone="underbody", colour="rail")
    fy = yb["front cover"][0]
    for pid, nm, org, sys_, col in (
            ("PT021", "Water pump", (0.0, fy, z + 150), "cooling", "hub"),
            ("PT025", "Alternator", (190.0, fy, z + 70), "electrical", "steel"),
            ("PT014", "Distributor", (120.0, fy - 40, z + 190), "ignition", "tyre"),
            ("PT013", "Ignition coils, leading and trailing", (-250.0, fy - 160, z + 230), "ignition", "tyre"),
            ("PT003", "Oil filter", (-140.0, fy - 40, z + 190), "engine", "skin"),
            ("PT026", "Starter motor", (-170.0, yb["rear housing"][1], z - 70), "electrical", "steel"),
            ("PT149", "Air pump", (-180.0, fy, z), "engine", "steel"),
            ("PT002", "Oil metering pump", (100.0, fy - 50, z + 60), "engine", "rail"),
            ("PT198", "Engine oil cooler", (-200.0, P.v("rad_y") + 40, 290.0), "engine", "hub")):
        add(pid, pid, nm, org, ["shaft_z", "front_y"] + (["rad_y"] if pid == "PT198" else []), sys_,
            mate=m("PT063" if pid != "PT198" else "PT704", (0, 120, 0)), colour=col,
            note="placed from the SA bay photo (S-632) and the housings; its size a guess")
    for pid, nm, col in (("PT005", "Alternator belt", "tyre"), ("PT151", "Air pump V-belt", "tyre"), ("PT022", "Thermostat (in its housing)", "hub"),
                         ("PT193", "Fan drive (viscous coupling)", "hub")):
        add(pid, pid, nm, (0.0, fy, z), ["shaft_z", "front_y"], {"PT022": "cooling", "PT193": "cooling"}.get(pid, "engine"),
            mate=m("PT086" if pid in ("PT005", "PT151") else "PT021", (0, 100, 0)), colour=col, note="its run round the pulleys a guess")
    # the mounts: brackets on the front housing to rubbers on the crossmember; the transmission's member under its extension
    xm_y = P._C.v("xm_y")
    for pid, nm, sx in (("PT115", "Engine mount rubber, right", 1), ("PT116", "Engine mount rubber, left", -1)):
        add(pid, pid, nm, (sx * 260.0, xm_y, P._C.v("xm_top_z") + 25), ["shaft_z", "front_y"], "engine",
            mate=m("PT517", (sx * 60, 0, 100), kind="sits-on"), colour="tyre", side="R" if sx > 0 else "L",
            note="on the front crossmember (chassis PT517); its place a guess until the 12A comes out (01-engine CD09)")
    add("PT114", "PT114", "Engine mounting brackets", (0.0, yb["front housing"][0], z), ["shaft_z", "front_y", "front_t"], "engine",
        mate=m("PT063", (0, 0, 120)), colour="rail", note="both sides, from the front housing down to the rubbers")
    add("PT117", "PT117", "Transmission mount member", (0.0, out_y + 90, z - 140), ["prop_len", "nose_len", "axle_y"], "transmission",
        mate=m("PT704", (0, 0, -150)), zone="underbody", colour="rail",
        note="under the extension by the transmission's length; DT15's l1 (897 from hole A for the automatic) would put the mount area at "
             "y -317 with hole A at unibody's guessed 580 - on the engine, not under the gearbox: one of the two readings is wrong (the strip settles it)")
    add("PT118", "PT118", "Transmission mount rubber", (0.0, out_y + 90, z - 95), ["prop_len"], "transmission",
        mate=m("PT117", (0, 0, 60), kind="sits-on"), zone="underbody", colour="tyre")
    ez = P.v("exh_z")
    add("PT537", "PT537", "Exhaust front pipe", (175.0, yb["intermediate housing"][0], z - 90), ["exh_z", "pipe_d"], "engine",
        mate=m("PT101", (0, -100, -100)), colour="steel", zone="underbody")
    add("PT538", "PT538", "Monolith catalytic converter", (150.0, -560.0, ez + 20), ["exh_z"], "engine", mate=m("PT537", (0, 0, -80)),
        colour="steel", zone="underbody")
    add("PT539", "PT539", "Catalytic converter", (90.0, -1150.0, ez), ["exh_z"], "engine", mate=m("PT537", (0, -100, -80)),
        colour="steel", zone="underbody")
    add("PT540", "PT540", "Exhaust intermediate pipe", (90.0, -1350.0, ez), ["exh_z", "pipe_d", "axle_y"], "engine",
        mate=m("PT539", (0, -100, -80)), colour="steel", zone="underbody")
    add("PT541", "PT541", "Main silencer (muffler)", (P.v("muff_x"), P.v("axle_y") - 300, ez + 35), ["muff_x", "axle_y"], "engine",
        mate=m("PT540", (0, -100, -100)), colour="steel", zone="rear")
    add("PT542", "PT542", "Exhaust tail funnel", (P.v("muff_x"), P.v("axle_y") - 760, ez + 35), ["muff_x"], "engine",
        mate=m("PT541", (0, -100, 0)), colour="nut", zone="rear")
    return out
