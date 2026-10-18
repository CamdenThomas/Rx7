"""corner/params.py - the four wheel corners' governing dimensions and their parts (03-cad A04).

Pure python: read by the build (FreeCAD) and by export_scene (the drafts). Every number has how it
is known and its source; nothing here is measured on the car, so every dimension is confirm (R11).
Record: 00-CAR parts PT525 (road wheels), PT530 (tyres), PT526 (wheel nuts), PT042 (front rotor
hubs), PT050 (front calipers), PT047 (rear drums), PT445 (rear backing plates); specs SP-1513 /
SP-126 (5-J x 13), SP-128 (185/70HR13), SP-1520 / SP-127 (ET 20), SP-1519 / SP-123 (4 x 110),
SP-124 (M12 x 1.5), SP-113 (front disc), SP-114 (caliper bore), SP-115 (rear drum); 03-cad datums
DT02 (front wheel centres), DT03 (rear).

The part frame: the origin on the wheel's axis, x along the axis and outboard. A left wheel is
turned half a turn about z (rz 180) so its +x points to the car's left. CORNERS: FL, FR on DT02;
RL, RR on DT03 (the found model's wheels stood in for three of them until 2026-10-17).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from partlib import Dim, Params, part  # noqa: E402

CORNERS = (("FL", -1, False), ("FR", 1, False), ("RL", -1, True), ("RR", 1, True))   # (corner, side, rear)
NAMES = {"FL": "front left", "FR": "front right", "RL": "rear left", "RR": "rear right"}


def params(dt):
    P = Params()
    x02, z02 = dt["DT02"].num("x_mm"), dt["DT02"].num("z_mm")
    P["wheel_x_r"] = Dim(dt["DT03"].num("x_mm"), "factory", "03-cad DT03 (SP-132, S-004 p.14)",
                         "rear track 1399.5 / 2", ["PT525"], "rear wheel centre, across")
    P["wheelbase"] = Dim(-dt["DT03"].num("y_mm"), "factory", "03-cad DT03 (SP-131)", "", ["PT525", "PT047"], "wheelbase")
    P["wheel_x"] = Dim(x02, "factory", "03-cad DT02 (SP-132, S-004 p.14)",
                       "front track 1419.9 / 2; the tyre's centre plane", ["PT525"], "wheel centre, across")
    P["wheel_z"] = Dim(z02, "derived", "03-cad DT02 (tyre size, unloaded)",
                       "the unloaded tyre radius; loaded it is less - confirm at the ride height",
                       ["PT525"], "wheel centre height")
    P["rim_dia"] = Dim(330.2, "factory", "SP-1513 (S-038 T:6), SP-126", "13 in bead seat",
                       ["PT525"], "rim bead seat diameter")
    P["rim_width"] = Dim(127.0, "factory", "SP-1513 (5-J x 13)", "5 in between the flanges",
                         ["PT525"], "rim width between flanges")
    P["flange_h"] = Dim(17.5, "catalogue", "ETRTO J flange (catalogue figure)",
                        "the J contour's flange height; not measured", ["PT525"], "rim flange height")
    P["offset"] = Dim(20.0, "catalogue", "SP-1520 (S-020, secondary)",
                      "mounting face outboard of the rim centre line", ["PT525", "PT042"], "wheel offset ET")
    P["pcd"] = Dim(110.0, "catalogue", "SP-1519 (S-021, secondary)", "4 studs",
                   ["PT525", "PT526", "PT042"], "bolt circle (PCD)")
    P["studs"] = Dim(4, "catalogue", "SP-1519 (4 x 110)", "", ["PT526"], "stud count")
    P["bore"] = Dim(60.0, "guess", "", "centre bore; not in the record", ["PT525"], "centre bore")
    P["disc_t"] = Dim(4.0, "guess", "", "pressed steel disc thickness", ["PT525"], "disc thickness")
    P["rim_t"] = Dim(3.0, "guess", "", "rim sheet thickness", ["PT525"], "rim thickness")
    P["drop_depth"] = Dim(24.0, "guess", "", "well depth below the bead seat", ["PT525"], "drop centre depth")
    P["tyre_w"] = Dim(185.0, "factory", "SP-128 (S-004 p.14-15)", "section width", ["PT530"], "tyre section width")
    P["tyre_aspect"] = Dim(70.0, "factory", "SP-128", "per cent", ["PT530"], "tyre aspect ratio")
    P["tyre_od"] = Dim(330.2 + 2 * 185.0 * 0.70, "derived", "SP-128, SP-1513",
                       "13 in + 2 x 70 % of 185; DT02's 589", ["PT530"], "tyre outside diameter")
    P["nut_af"] = Dim(19.0, "catalogue", "00-CAR PT526 note (Mazdatrix M12x1.5 19 mm)", "",
                      ["PT526"], "nut across flats")
    P["nut_h"] = Dim(22.0, "guess", "", "open-top nut height", ["PT526"], "nut height")
    P["nut_thread"] = Dim(12.0, "factory", "SP-124 (M12 x 1.5)", "", ["PT526"], "stud thread")
    P["disc_eff"] = Dim(202.0, "factory", "SP-113 (S-002 p.11-2)", "effective diameter",
                        ["PT042"], "brake disc effective diameter")
    P["disc_od"] = Dim(227.0, "catalogue", "SP-1921 (S-635, a replacement rotor's listing)", "outside diameter (the guess was 228)",
                       ["PT042"], "brake disc outside diameter")
    P["disc_th"] = Dim(18.0, "factory", "SP-113", "new; limit 17", ["PT042"], "brake disc thickness")
    P["hub_flange"] = Dim(140.0, "guess", "", "", ["PT042"], "hub flange diameter")
    P["hub_barrel"] = Dim(76.0, "guess", "", "bearing barrel", ["PT042"], "hub barrel diameter")
    P["hub_len"] = Dim(95.0, "guess", "", "flange face to the inner bearing end", ["PT042"], "hub length")
    P["cal_bore"] = Dim(50.8, "factory", "SP-114 (S-002 p.11-2)", "single-piston floating caliper",
                        ["PT050"], "caliper piston bore")
    P["cal_angle"] = Dim(90.0, "guess", "", "where round the disc the caliper sits, degrees from the "
                         "top towards the rear (90 = behind the axle, level); a look at the car settles it",
                         ["PT050"], "caliper position round the disc")
    P["cal_w"] = Dim(110.0, "guess", "", "the caliper body along the disc's rim", ["PT050"], "caliper length")
    P["cal_h"] = Dim(62.0, "guess", "", "radially, from the disc's edge inward and out", ["PT050"], "caliper height")
    P["drum_id"] = Dim(200.0, "factory", "SP-115 (S-002 p.11-2)", "limit 201", ["PT047"], "rear drum inside diameter")
    P["drum_od"] = Dim(228.0, "guess", "", "the drum's outside with its fins", ["PT047"], "rear drum outside diameter")
    P["drum_depth"] = Dim(48.0, "guess", "", "the shoe width 35-40 plus the hat", ["PT047"], "rear drum depth")
    P["bp_dia"] = Dim(250.0, "guess", "", "the backing plate's outside", ["PT445"], "rear backing plate diameter")
    P["lining_t"] = Dim(4.0, "factory", "SP-1350 (rear lining, standard)", "", ["PT046"], "rear shoe lining thickness")
    P["shoe_w"] = Dim(35.0, "guess", "", "the shoes' width", ["PT046"], "rear shoe width")
    P["wc_bore"] = Dim(19.05, "factory", "SP-116 (S-002 p.11-2)", "", ["PT049"], "rear wheel cylinder bore")
    P["pad_t"] = Dim(10.0, "guess", "SP-1779 (1980: lining 14, limit 6)", "the pad's lining and plate, part worn", ["PT045"], "front pad thickness")
    return P


def parts(P):
    """Each corner's hub (front: hub and disc, PT042; rear: the drum, PT047), its brake (front: the
    caliper, PT050; rear: the backing plate, PT445), its wheel, tyre and nuts."""
    zc, et = P.v("wheel_z"), P.v("offset")
    conf = "every dimension (rim, tyre, hub and nut sizes are catalogue or guess)"
    out = []
    for c, s, rear in CORNERS:
        x = P.v("wheel_x_r") if rear else P.v("wheel_x")
        y = -P.v("wheelbase") if rear else 0.0
        rz = 180 if s < 0 else 0
        nm, dt = NAMES[c], ("datum DT03" if rear else "datum DT02")
        hub = ("PT047-" if rear else "PT042-") + c
        if rear:
            out.append(part(hub, "PT047", name="Rear brake drum, " + nm, kind="part",
                            origin=(s * (x + et), y, zc), rot=(0, 0, rz), made_from="factory",
                            source="SP-115, SP-1519; corner/params.py", place_from=dt,
                            dims=["drum_id", "drum_od", "drum_depth", "pcd", "offset", "wheelbase"],
                            mate=None, colour="hub", zone="corners", side=c, system="brakes",
                            origin_note="the drum's wheel-mounting face on the axis; +x outboard",
                            confirm_text="the drum's outside, depth and fins (only its inside is factory)",
                            note="on the axle shaft's flange (PT430, chassis assembly)"))
            out.append(part("PT445-" + c, "PT445", name="Rear brake backing plate, " + nm, kind="part",
                            parent=hub, origin=(-P.v("drum_depth") - 4.0, 0.0, 0.0), made_from="guess",
                            source="corner/params.py", place_from=dt, dims=["bp_dia", "drum_depth"],
                            mate={"to": hub, "kind": "bolted", "fasteners": [], "apart": (s * -60.0, 0.0, 0.0),
                                  "offset": "the drum's open face, inboard"},
                            colour="steel", zone="corners", side=c, system="brakes",
                            origin_note="the plate's outer face on the axis",
                            confirm_text="its diameter and dish", note="bolted to the axle casing's flange (PT426)"))
            out.append(part("PT046-" + c, "PT046", name="Rear brake shoes, " + nm, kind="part", parent="PT445-" + c,
                            origin=(0.0, 0.0, 0.0), made_from="factory", source="SP-115, SP-1350; corner/params.py", place_from=dt,
                            dims=["drum_id", "lining_t", "shoe_w"], mate={"to": "PT445-" + c, "kind": "pivot", "fasteners": ["PT450"],
                            "apart": (s * 80.0, 0.0, 0.0), "offset": "on the plate, inside the drum"}, colour="tyre", zone="corners",
                            side=c, system="brakes", origin_note="the plate's outer face on the axis", confirm_text="the shoes' width and arc"))
            out.append(part("PT049-" + c, "PT049", name="Rear wheel cylinder, " + nm, kind="part", parent="PT445-" + c,
                            origin=(0.0, 0.0, 0.0), made_from="factory", source="SP-116; corner/params.py", place_from=dt,
                            dims=["wc_bore", "drum_id"], mate={"to": "PT445-" + c, "kind": "bolted", "fasteners": [],
                            "apart": (s * 50.0, 0.0, 60.0), "offset": "at the top of the plate"}, colour="nut", zone="corners",
                            side=c, system="brakes", origin_note="the plate's outer face on the axis", confirm_text="its body's size"))
        else:
            out.append(part(hub, "PT042", name="Front rotor hub, " + nm, kind="part",
                            origin=(s * (x + et), y, zc), rot=(0, 0, rz), made_from="factory",
                            source="SP-113, SP-1519; corner/params.py", place_from=dt,
                            dims=["disc_eff", "disc_od", "disc_th", "hub_flange", "hub_barrel", "hub_len", "pcd", "offset"],
                            mate=None, colour="hub", zone="corners", side=c, system="brakes",
                            origin_note="the hub's wheel-mounting face on the axis; +x outboard",
                            confirm_text=conf, note="hub and disc as one unit (S-002 p.9-5); it turns on the knuckle's spindle (PT056, chassis assembly)"))
            out.append(part("PT050-" + c, "PT050", name="Front caliper, " + nm, kind="part",
                            parent=hub, origin=(-12.0 - P.v("disc_th") / 2, 0.0, 0.0), made_from="factory",
                            source="SP-114; corner/params.py", place_from=dt,
                            dims=["cal_bore", "cal_angle", "cal_w", "cal_h", "disc_od", "disc_th"],
                            mate={"to": hub, "kind": "slides", "fasteners": ["PT499"], "apart": (0.0, -120.0, 0.0),
                                  "offset": "astride the disc's mid-plane"},
                            colour="nut", zone="corners", side=c, system="brakes",
                            origin_note="the disc's mid-plane on the axis; the body at cal_angle round it",
                            confirm_text="its size and where round the disc it sits",
                            note="on its mounting adapter (PT496), on the knuckle"))
            out.append(part("PT045-" + c, "PT045", name="Front brake pads, " + nm, kind="part", parent="PT050-" + c,
                            origin=(0.0, 0.0, 0.0), made_from="guess", source="SP-1779; corner/params.py", place_from=dt,
                            dims=["pad_t", "disc_od", "disc_th", "cal_angle"], mate={"to": "PT050-" + c, "kind": "slides", "fasteners": ["PT502"],
                            "apart": (0.0, -60.0, 0.0), "offset": "either side of the disc"}, colour="rail", zone="corners", side=c,
                            system="brakes", origin_note="the disc's mid-plane on the axis", confirm_text="the pads' shape and thickness"))
            out.append(part("PT496-" + c, "PT496", name="Front caliper mounting adapter, " + nm, kind="part", parent="PT050-" + c,
                            origin=(0.0, 0.0, 0.0), made_from="guess", source="corner/params.py", place_from=dt,
                            dims=["disc_od", "cal_angle"], mate={"to": "PT050-" + c, "kind": "bolted", "fasteners": [],
                            "apart": (0.0, -40.0, 0.0), "offset": "inboard of the disc"}, colour="hub", zone="corners", side=c,
                            system="brakes", origin_note="the disc's mid-plane on the axis", confirm_text="its shape"))
        out.append(part("PT525-" + c, "PT525", name="Road wheel, " + nm, kind="part",
                        origin=(s * x, y, zc), rot=(0, 0, rz), made_from="factory",
                        source="SP-1513, SP-1520, SP-1519; corner/params.py", place_from=dt,
                        dims=["wheel_x_r" if rear else "wheel_x", "wheel_z", "rim_dia", "rim_width", "flange_h", "offset",
                              "pcd", "bore", "disc_t", "rim_t", "drop_depth"],
                        mate={"to": hub, "kind": "bolted", "fasteners": ["PT526"],
                              "apart": (s * 160.0, 0.0, 0.0), "offset": "%g 0 0 in the hub's frame (ET %g)" % (-et, et)},
                        colour="wheel", zone="corners", side=c, system="wheels",
                        origin_note="the rim's centre plane on the axis (%s); +x outboard" % dt[6:],
                        confirm_text=conf, note="5-J x 13 steel (GS) assumed; the GSL alloy is 5.5-JJ - which is on the car is a check (PT525 note)"))
        out.append(part("PT530-" + c, "PT530", name="Tyre, " + nm, kind="part", parent="PT525-" + c,
                        origin=(0.0, 0.0, 0.0), made_from="factory", source="SP-128; corner/params.py",
                        place_from=dt, dims=["tyre_w", "tyre_aspect", "tyre_od"],
                        mate={"to": "PT525-" + c, "kind": "fits-in", "fasteners": [],
                              "apart": (s * 140.0, 0.0, 0.0), "offset": "0 0 0 in the wheel's frame"},
                        colour="tyre", zone="corners", side=c, system="wheels",
                        origin_note="the tyre's centre plane on the axis",
                        confirm_text="the fitted tyre's make and size (PT530 note: not recorded)"))
        out.append(part("PT526-" + c, "PT526", name="Wheel nuts, %s (4)" % nm, kind="part", parent="PT525-" + c,
                        origin=(et + P.v("disc_t"), 0.0, 0.0), made_from="catalogue",
                        source="SP-124, SP-1519, PT526 note; corner/params.py", place_from=dt,
                        dims=["nut_af", "nut_h", "nut_thread", "pcd", "studs"],
                        mate={"to": "PT525-" + c, "kind": "bolted", "fasteners": [],
                              "apart": (s * 70.0, 0.0, 0.0), "offset": "%g 0 0 in the wheel's frame (the disc's outer face)" % (et + P.v("disc_t"))},
                        colour="nut", zone="corners", side=c, system="wheels",
                        origin_note="the nuts' seat plane on the axis; the four on the bolt circle",
                        confirm_text="nut height; the seat type (taper / flat)"))
    return out
