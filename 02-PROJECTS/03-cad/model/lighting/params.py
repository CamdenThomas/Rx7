"""lighting/params.py - the pop-up headlamps (units, lids, retractor motors), the front combination lamps and the
licence lamp (03-cad B01). The rear combination lamps are the skin assembly's (cut from the found FB model).

Pure python: read by the build (FreeCAD) and by export_scene. The headlamps' place is the found SA's
(00-CAR cad rx7-mk1-1978-dae-camden, scaled to the wheelbase: raised, x 455-730, y 470-731, z 445-714);
the SA and the FB share the pop-up mechanism. The rest are guesses. NOTHING is measured on the car (R11).
geometry.py builds every solid in the car's frame (CAR_FRAME).

Record: 00-CAR parts PT589 (headlamp assembly), PT587 (lids), PT590 (retractor motor and link),
PT035 (the LED units fitted in the halogen buckets), PT595 (front combination lamps), PT605 (licence
lamp); specs SP-189 (halogen 60/50 W).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from partlib import Dim, Params, part  # noqa: E402
from unibody.params import params as body_params  # noqa: E402

FOUND = "found model rx7-mk1-1978-dae-camden (an SA, scaled 0.6817 to the wheelbase)"


def params(dt):
    P = Params()
    B = body_params(dt)

    def d(key, value, how, source, note, parts, label):
        P[key] = Dim(round(value, 2), how, source, note, parts, label)

    d("hl_x", 592.0, "found", FOUND, "the raised unit's centre, across (455-730)", ["PT589", "PT587", "PT590"], "headlamp centre, across")
    d("hl_face_y", 731.0, "found", FOUND, "the raised lamp's front face", ["PT589"], "headlamp front face, lengthwise")
    d("hl_z", 580.0, "found", FOUND, "the raised unit's centre height (445-714)", ["PT589"], "headlamp centre height, raised")
    d("hl_w", 270.0, "found", FOUND, "the unit across", ["PT589", "PT587"], "headlamp unit width")
    d("hl_h", 260.0, "found", FOUND, "the unit tall, raised", ["PT589"], "headlamp unit height")
    d("lamp_d", 178.0, "catalogue", "SP-1922 (S-636, sellers' fitment for 1979-85)", "7 in round; the LED housings in the buckets (PT035) are the same size",
      ["PT589", "PT035"], "headlamp lamp diameter")
    d("front_oh", B.v("front_oh"), B["front_oh"].how, "unibody front_oh (%s)" % B["front_oh"].source, "", ["PT595"], "front overhang")
    d("rear_oh", B.v("rear_oh"), B["rear_oh"].how, "unibody rear_oh (%s)" % B["rear_oh"].source, "", ["PT605"], "rear overhang")
    d("comb_x", 560.0, "guess", "", "the front combination lamps in the bumper", ["PT595"], "front combination lamp, across")
    d("comb_z", 380.0, "guess", "", "", ["PT595"], "front combination lamp height")
    d("lic_z", 520.0, "guess", "", "over the rear plate", ["PT605"], "licence lamp height")
    return P


def parts(P):
    conf = "the raised headlamps' box is the found SA's; the lamps' size and every other place are guesses (R11)"
    out = []

    def add(pid, record, name, origin, dims, made="guess", mate=None, colour="tyre", zone="front", side=None, note=""):
        out.append(part(pid, record, name=name, kind="part", origin=origin, made_from=made, source="lighting/params.py",
                        place_from="the car's frame (lighting/params.py)", dims=dims, mate=mate, colour=colour, zone=zone,
                        side=side, system="lighting", origin_note="the part's reference point in the car's frame; its glb is built there",
                        confirm_text=conf, note=note))

    def m(to, apart, kind="bolted", fasteners=()):
        return {"to": to, "kind": kind, "fasteners": list(fasteners), "apart": tuple(apart), "offset": ""}

    for sd, s in (("L", -1), ("R", 1)):
        nm = "left" if s < 0 else "right"
        x = s * P.v("hl_x")
        add("PT589-" + sd, "PT589", "Headlamp assembly, %s (raised)" % nm, (x, P.v("hl_face_y") - 100, P.v("hl_z")),
            ["hl_x", "hl_face_y", "hl_z", "hl_w", "hl_h", "lamp_d"], made="found", mate=m("PT704", (0, 0, 250), kind="pivot"), side=sd,
            note="drawn raised, as the found model has it; the LED units sit in its halogen buckets (PT035)")
        add("PT587-" + sd, "PT587", "Headlamp lid, %s" % nm, (x, P.v("hl_face_y") - 100, P.v("hl_z") + P.v("hl_h") / 2),
            ["hl_w", "hl_h"], mate=m("PT589-" + sd, (0, 0, 150)), colour="skin", side=sd)
        add("PT590-" + sd, "PT590", "Headlamp retractor motor and link, %s" % nm, (x - s * 40, P.v("hl_face_y") - 250, P.v("hl_z") - 140),
            ["hl_x", "hl_face_y", "hl_z"], mate=m("PT704", (0, -100, -100)), colour="rail", side=sd)
        add("PT595-" + sd, "PT595", "Front combination lamp, %s" % nm, (s * P.v("comb_x"), P.v("front_oh") - 40, P.v("comb_z")),
            ["comb_x", "comb_z", "front_oh"], mate=m("PT704", (0, 100, 0)), colour="nut", side=sd)
    add("PT605", "PT605", "Licence lamp", (0.0, -2420.0 - P.v("rear_oh") + 60, P.v("lic_z")), ["rear_oh", "lic_z"],
        mate=m("PT704", (0, -80, 0)), colour="nut", zone="rear")
    return out
