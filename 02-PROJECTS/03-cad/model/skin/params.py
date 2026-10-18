"""skin/params.py - B01's second pass (2026-10-13): the skin, the glass, the trim, the tail lamps and
three road wheels from the found FB model the app's home page shows (02-PROJECTS/03-cad/model/sa/rx7-fb.glb,
built by found/blend.py from the free library's FB body, the bought SA model's wheels and the
tail-lamp scans), cut into parts and laid on the hard points.

How it sits: that model is already at factory size. Its wheel centres land on DT02 / DT03 within a
millimetre (front x +-710, rear +-700, wheelbase 2420, centre height 294.5), its roof on DT06 (1260)
and its length on DT04 (4320), so the only move is the frame: the glb is y-up in centimetres with the
front at -z; the car's frame is D-418's (mm, x right, y forward, z up, front axle y = 0):
    X = 10 x,   Y = -10 z - 1210,   Z = 10 y
Nothing is measured from it (R11): it is an artist's model scaled to the factory figures, every
part's shape is the model's and every one carries confirm. Reads: 03-cad datums DT02, DT03.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from partlib import Dim, Params, part  # noqa: E402
from unibody.params import params as body_params  # noqa: E402

FOUND = "found model 02-PROJECTS/03-cad/model/sa/rx7-fb.glb (found/blend.py)"
FIT = "found model on DT02 / DT03 (wheel centres within 1 mm), DT04, DT06"
# the found wheels: none since 2026-10-17 - all four corners are the corner assembly's, from factory figures
CORNERS = []


def params(dt):
    P = Params()
    P["scale"] = Dim(10.0, "found", FOUND, "centimetres to millimetres; at that scale the model's wheel "
                     "centres, roof and length match the factory figures", [], "found model, cm to mm")
    P["y_shift"] = Dim(-1210.0, "derived", "03-cad DT02 (front axle y = 0)",
                       "the model's front axle is at z = -121.0 cm", [], "found model, front axle to y 0")
    P["wheel_x_f"] = Dim(dt["DT02"].num("x_mm"), "factory", "03-cad DT02 (SP-132)", "", ["PT525"],
                         "front wheel centre, across")
    P["wheel_x_r"] = Dim(dt["DT03"].num("x_mm"), "factory", "03-cad DT03 (SP-132)", "", ["PT525"],
                         "rear wheel centre, across")
    P["wheelbase"] = Dim(-dt["DT03"].num("y_mm"), "factory", "03-cad DT03 (SP-131)", "", ["PT525"], "wheelbase")
    P["wheel_z"] = Dim(dt["DT02"].num("z_mm"), "derived", "03-cad DT02", "unloaded", ["PT525"], "wheel centre height")
    # the panel cuts (2026-10-17): the paint is split along the body's own lines, read from unibody (one home)
    B = body_params(dt)
    for key, parts_, label in (("ws_base_y", ["PT744", "PT751"], "windshield base (the hood's rear cut)"),
                               ("door_front_y", ["PT794", "PT751"], "door opening front (the door's front cut)"),
                               ("door_rear_y", ["PT794", "PT768"], "door opening rear (the door's rear cut)"),
                               ("belt_z", ["PT794"], "belt line (the door's top cut)"),
                               ("roof_front_y", ["PT774"], "roof front edge"),
                               ("roof_rear_y", ["PT774"], "roof rear edge"),
                               ("rear_panel_y", ["PT768"], "rear end panel (the quarters' rear cut)")):
        b = B[key]
        P[key] = Dim(b.value, b.how, "unibody %s (%s)" % (key, b.source), b.note, parts_, label)
    P["fender_x"] = Dim(742.0, "found", "found model rx7-mk1-1978-dae-camden (an SA, scaled 0.6817 to the wheelbase; the SA and FB share the hood line and cowl)", "the hood's half-width behind the headlamps (was a 590 guess)", ["PT744", "PT751"], "hood to fender seam, across")
    P["lamp_x"] = Dim(455.0, "found", "found model rx7-mk1-1978-dae-camden (an SA, scaled 0.6817 to the wheelbase; the SA and FB share the hood line and cowl)", "the hood's half-width between the headlamps (their inner edge)", ["PT744", "PT751"], "hood half-width between the lamps")
    P["lamp_y"] = Dim(470.0, "found", "found model rx7-mk1-1978-dae-camden (an SA, scaled 0.6817 to the wheelbase; the SA and FB share the hood line and cowl)", "the headlamps' rear edge, where the hood narrows", ["PT744", "PT751"], "headlamp rear edge, lengthwise")
    P["nose_y"] = Dim(593.0, "found", "found model rx7-mk1-1978-dae-camden (an SA, scaled 0.6817 to the wheelbase; the SA and FB share the hood line and cowl)", "the hood's front edge against the nose panel (was an 820 guess)", ["PT744", "PT752"], "hood front edge, lengthwise")
    P["hood_rear_y"] = Dim(-509.0, "found", "found model rx7-mk1-1978-dae-camden (an SA, scaled 0.6817 to the wheelbase; the SA and FB share the hood line and cowl)", "the hood's rear edge; the cowl lies between it and the windshield", ["PT744"], "hood rear edge, lengthwise")
    P["roof_z"] = Dim(1100.0, "guess", "", "the roof panel's lower edge at the drip rails", ["PT774"], "roof panel lower edge")
    P["bumper_top"] = Dim(520.0, "found", FOUND, "the bumper covers' top line at both ends (the paint below the nose and the tail lamps)",
                          ["PT714", "PT722"], "bumper cover top line")
    P["bumper_y"] = Dim(760.0, "guess", "", "where the front bumper cover begins, lengthwise", ["PT714"], "front bumper cover rear edge")
    return P


PANELS = (("PT744", "Hood"), ("PT752", "Nose panel"), ("PT774", "Roof panel"), ("PT714", "Front bumper (cover)"), ("PT722", "Rear bumper (cover)"))
SIDED = (("PT751", "Front fender"), ("PT794", "Front door (outer skin)"), ("PT768", "Quarter panel"))


def panel_of(P, x, y, z):
    """Which part a piece of the paint at (x, y, z) belongs to: a part id, or PT704-skin for the rest."""
    ax, sd = abs(x), ("L" if x < 0 else "R")
    if y > P.v("bumper_y") and 250 < z < P.v("bumper_top"):
        return "PT714-skin"
    if y < P.v("rear_panel_y") and z < P.v("bumper_top"):
        return "PT722-skin"
    if y > P.v("nose_y") and z > 300:
        return "PT752-skin"
    if y >= P.v("ws_base_y"):
        half = P.v("lamp_x") if y > P.v("lamp_y") else P.v("fender_x")
        if ax < half and z > 600:
            return "PT744-skin" if y > P.v("hood_rear_y") else "PT704-skin"     # the cowl stays with the shell
        if ax >= half and z > 200:
            return "PT751-skin-" + sd
        return "PT704-skin"
    if P.v("door_rear_y") < y < P.v("door_front_y") and ax > 600 and z < P.v("belt_z"):
        return "PT794-skin-" + sd
    if P.v("roof_rear_y") < y < P.v("roof_front_y") and z > P.v("roof_z") and ax < 600:
        return "PT774-skin"
    if P.v("rear_panel_y") < y < P.v("door_rear_y") and ax > 550 and z < 1050:
        return "PT768-skin-" + sd
    return "PT704-skin"


def glass_of(P, x, y, z):
    """Which glass part a piece of the found model's glass at (x, y, z) belongs to."""
    ax, sd = abs(x), ("L" if x < 0 else "R")
    if ax > 600 and P.v("door_rear_y") < y < P.v("door_front_y"):
        return "PT796-skin-" + sd
    if ax > 600 and y <= P.v("door_rear_y") and y > P.v("roof_rear_y") - 400:
        return "PT819-skin-" + sd
    if y <= P.v("roof_rear_y"):
        return "PT989-skin"
    return "PT729"


def cut_planes(P):
    """The planes the paint is split along before each piece is sorted: (axis, value)."""
    f = P.v("fender_x")
    lx = P.v("lamp_x")
    return ([(0, v) for v in (-f, f, -lx, lx, -600.0, 600.0, -550.0, 550.0)] +
            [(1, P.v(k)) for k in ("bumper_y", "nose_y", "lamp_y", "hood_rear_y", "ws_base_y", "door_front_y", "door_rear_y", "roof_front_y", "roof_rear_y", "rear_panel_y")] +
            [(2, v) for v in (200.0, 250.0, 300.0, P.v("bumper_top"), 600.0, P.v("belt_z"), 1050.0, P.v("roof_z"))])


def _mate(to, apart, kind="welded", fasteners=()):
    return {"to": to, "kind": kind, "fasteners": list(fasteners), "apart": tuple(apart), "offset": ""}


def wheel_centre(P, corner):
    side, rear = {c: (s, r) for c, s, r in CORNERS}[corner]
    x = side * (P.v("wheel_x_r") if rear else P.v("wheel_x_f"))
    return (x, -P.v("wheelbase") if rear else 0.0, P.v("wheel_z"))


def parts(P):
    conf = "the found model's shape, scaled to the factory figures: nothing measured (R11)"
    out = [
        part("PT704-skin", "PT704", name="Body skin - the rest: cowl, pillars, sills, rear end, bumpers (found FB model)",
             kind="part", origin=(0.0, 0.0, 0.0), made_from="found", source=FOUND, place_from=FIT,
             dims=["scale", "y_shift"], mate=_mate("PT704", (0.0, 0.0, 420.0)), colour="skin", zone="doors", system="body",
             origin_note="the car's origin (D-418); the glb is in the car's frame",
             confirm_text=conf, note="what is left once the hood, fenders, nose, doors, roof and quarters are cut out along the body's lines (2026-10-17); the bumpers and the hatch are still in it"),
        part("PT729", "PT729", name="Windshield glass (found FB model, cut from its glass)",
             kind="part", origin=(0.0, 0.0, 0.0), made_from="found", source=FOUND, place_from=FIT,
             dims=["scale", "y_shift", "roof_front_y", "door_front_y"], mate=_mate("PT704-skin", (0.0, 100.0, 300.0), kind="clipped"),
             colour="skin", zone="cabin", system="body", origin_note="the car's origin; the glb is in the car's frame",
             confirm_text=conf, note="the found model's glass is cut like its paint (glass_of): this is what lies ahead of the roof and inside the pillars"),
        part("PT989-skin", "PT989", name="Back door (hatch) glass (found FB model, cut from its glass)",
             kind="part", origin=(0.0, 0.0, 0.0), made_from="found", source=FOUND, place_from=FIT,
             dims=["scale", "y_shift", "roof_rear_y"], mate=_mate("PT704-skin", (0.0, -150.0, 300.0), kind="pivot"),
             colour="skin", zone="cargo", system="body", origin_note="the car's origin; the glb is in the car's frame",
             confirm_text=conf, note="what lies behind the roof's rear edge"),
        part("PT704-trim", "PT704", name="Trim, seals, mirrors and the cabin shell (found FB model)",
             kind="part", origin=(0.0, 0.0, 0.0), made_from="found", source=FOUND, place_from=FIT,
             dims=["scale", "y_shift"], mate=_mate("PT704-skin", (0.0, 0.0, 180.0), kind="clipped"),
             colour="skin", zone="cabin", system="body", origin_note="the car's origin; the glb is in the car's frame",
             confirm_text=conf, note="the model's other surfaces: bumper rubbers, garnishes, mirrors, seals and a rough cabin"),
    ]
    for pid, nm in PANELS:
        out.append(part(pid + "-skin", pid, name=nm + " (found FB model, cut along the body's lines)", kind="part", origin=(0.0, 0.0, 0.0),
                        made_from="found", source=FOUND, place_from=FIT, dims=["scale", "y_shift", "nose_y", "fender_x", "lamp_x", "lamp_y", "hood_rear_y", "ws_base_y",
                        "roof_front_y", "roof_rear_y", "roof_z", "bumper_top", "bumper_y", "rear_panel_y"], mate=_mate("PT704-skin", (0.0, 0.0, 400.0), kind="bolted"),
                        colour="skin", zone={"PT744": "engine_bay", "PT752": "front", "PT774": "cabin", "PT714": "front", "PT722": "rear"}[pid], system="body",
                        origin_note="the car's origin; the glb is in the car's frame", confirm_text=conf,
                        note="cut from the one-piece skin at the planes panel_of() names; its edges are the cuts, not the real seams"))
    for pid, nm in SIDED:
        for side, k in (("L", -1), ("R", 1)):
            out.append(part(pid + "-skin-" + side, pid, name="%s, %s (found FB model, cut along the body's lines)" % (nm, "left" if k < 0 else "right"),
                            kind="part", origin=(0.0, 0.0, 0.0), made_from="found", source=FOUND, place_from=FIT,
                            dims=["scale", "y_shift", "fender_x", "ws_base_y", "door_front_y", "door_rear_y", "belt_z", "rear_panel_y"],
                            mate=_mate("PT704-skin", (k * 350.0, 0.0, 0.0), kind="bolted"), colour="skin",
                            zone={"PT751": "front", "PT794": "doors", "PT768": "rear"}[pid], side=side, system="body",
                            origin_note="the car's origin; the glb is in the car's frame", confirm_text=conf,
                            note="cut from the one-piece skin at the planes panel_of() names; its edges are the cuts, not the real seams"))
    for pid, nm, zone in (("PT796", "Door glass", "doors"), ("PT819", "Side (quarter) window glass", "rear")):
        for side, k in (("L", -1), ("R", 1)):
            out.append(part(pid + "-skin-" + side, pid, name="%s, %s (found FB model, cut from its glass)" % (nm, "left" if k < 0 else "right"),
                            kind="part", origin=(0.0, 0.0, 0.0), made_from="found", source=FOUND, place_from=FIT,
                            dims=["scale", "y_shift", "door_front_y", "door_rear_y", "roof_rear_y"],
                            mate=_mate("PT794-skin-" + side if pid == "PT796" else "PT704-skin", (k * 200.0, 0.0, 100.0), kind="clipped"),
                            colour="skin", zone=zone, side=side, system="body", origin_note="the car's origin; the glb is in the car's frame",
                            confirm_text=conf))
    for side, k in (("L", -1), ("R", 1)):
        out.append(part("PT601-" + side, "PT601", name="Rear combination lamp, %s (scan in the found model)" % ("left" if k < 0 else "right"),
                        kind="part", origin=(0.0, 0.0, 0.0), made_from="found", source=FOUND, place_from=FIT,
                        dims=["scale", "y_shift"], mate=_mate("PT704-skin", (0.0, -220.0, 0.0), kind="bolted"),
                        colour="skin", zone="rear", side=side, system="lighting",
                        origin_note="the car's origin; the glb is in the car's frame", confirm_text=conf))
    for corner, s, rear in CORNERS:
        out.append(part("PT525-" + corner, "PT525", name="Road wheel, %s (found model's, with its brake and nuts)" % corner,
                        kind="part", origin=wheel_centre(P, corner), made_from="found", source=FOUND, place_from="datum %s" % ("DT03" if rear else "DT02"),
                        dims=["wheel_x_r" if rear else "wheel_x_f", "wheel_z", "wheelbase"],
                        mate=_mate("PT704", (s * 260.0, 0.0, 0.0), kind="bolted", fasteners=["PT526"]),
                        colour="wheel", zone="corners", side=corner, system="wheels",
                        origin_note="the wheel centre on DT02 / DT03", confirm_text=conf,
                        note="the SA model's wheel; the FL corner is built from factory figures. The found brakes are discs all round; the car's rears are drums (PT047)"))
        out.append(part("PT530-" + corner, "PT530", name="Tyre, %s (found model's)" % corner, kind="part",
                        parent="PT525-" + corner, origin=(0.0, 0.0, 0.0), made_from="found", source=FOUND,
                        place_from="datum %s" % ("DT03" if rear else "DT02"), dims=["wheel_z"],
                        mate=_mate("PT525-" + corner, (s * 140.0, 0.0, 0.0), kind="fits-in"),
                        colour="tyre", zone="corners", side=corner, system="wheels",
                        origin_note="the wheel centre", confirm_text="the fitted tyre's make and size (PT530: not recorded)"))
    return out
