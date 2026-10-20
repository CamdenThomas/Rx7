#!/usr/bin/env python3
"""du_carrier_pcb.py - lays out the DU carrier (work row Y121; D-724, D-743, D-744, D-745).

Run with KiCad's own Python:
    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 du_carrier_pcb.py
    ... du_carrier_pcb.py --finish     then: the connections freerouting left, by board_gen's grid router, in rounds
    ... du_carrier_pcb.py --resume     (or) freerouting again over the last board's wiring
    ... du_carrier_pcb.py --place      placement only

The board is copied into display-unit/cad/du-carrier only when the DRC is 0 violations, 0 unconnected, 0 parity.

Owns no fact. The outline is du_assembly_params' (Y116): CARRIER_W x CARRIER_H with its bottom-right corner notched
CARRIER_NOTCH square for the lid's corner column, on four M3 standoffs at CARRIER_HOLES. KiCad's frame here is the
carrier seen from behind the DU (its parts face the rear lid): x = the mock-up's bx, y = CARRIER_H - bz. So the top
edge faces the scaler, the right edge the case's right wall, and the notch is at the bottom right. The pigtail's two
vertical Micro-Fits (J1 = DP-ICU-B, J3 = DP-ICU-C) stand at HEADERS near the right edge, under the lid's hood. The
Teensy lies along the top on its socket, its USB end at the left. The XIAO is beside it, then the box header to the
ME817EV's CN8 (J4), the IMU and the small headers (J2 the kit's 12 V, J6 the bridge's 5 V, J7 the kit's dimming), as
the mock-up draws them. Everything else is placed by board_gen.py near what it connects to, then routed by
freerouting, poured and checked. The back faces the tray across a 3 mm standoff (STANDOFF): only parts under 2.5 mm
go underneath. Nothing on top stands above 10.6 mm (CARRIER_PARTS_H, the Teensy on its kit).

The classes: the kit's 12 V path (J1 2 - Q5 - F1 - Q1 - J2, 2.5 A) 1.2 mm on 1 oz outer copper (about 15 C of rise,
IPC-2221); the logic feed and +5V 0.4; the rest 0.2 (the pours carry ground).
"""
import importlib.util
import json
import os
import shutil
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import board_gen as BG  # noqa: E402

DESIGN = os.path.dirname(TOOLS)
CAD = os.path.join(DESIGN, "display-unit", "cad", "du-carrier")
DATA = os.path.join(DESIGN, "display-unit", "data")
SCRATCH = os.environ.get("RX7_SCRATCH", "/private/tmp/rx7-board")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


A = _load("du_assembly_params", os.path.join(DATA, "du_assembly_params.py")).P
W, H, NOTCH = A["CARRIER_W"], A["CARRIER_H"], A["CARRIER_NOTCH"]
LAYERS = int(os.environ.get("RX7_LAYERS", "2"))


def k(bx, bz):
    """The mock-up's (bx, bz) from the carrier's bottom-left, seen from behind, to KiCad's (x, y)."""
    return bx, H - bz


CLASSES = [
    # name, track, clearance, via d, via drill, nets
    ("BL", 1.2, 0.25, 0.8, 0.4, ["/V12BL_RAW", "+12V_BL", "/BL_FUSED", "+12V_BL_SW"]),
    ("PWR_LOGIC", 0.4, 0.2, 0.6, 0.3, ["+12V_LOGIC", "/V12L_RAW", "+5V", "/BUCK_SW"]),
]


def rules():
    """The board's classes and minimums, written into its own .kicad_pro (TACH_HV went with the tach, D-744)."""
    p = os.path.join(CAD, "du-carrier.kicad_pro")
    pro = json.load(open(p, encoding="utf-8"))
    default = next(c for c in pro["net_settings"]["classes"] if c["name"] == "Default")
    default.update({"clearance": 0.15, "track_width": 0.2, "via_diameter": 0.5, "via_drill": 0.25})
    classes = [default]
    for name, tw, clr, vd, vdr, _nets in CLASSES:
        c = dict(default)
        c.update({"name": name, "track_width": tw, "clearance": clr, "via_diameter": vd, "via_drill": vdr})
        classes.append(c)
    pro["net_settings"]["classes"] = classes
    pro["net_settings"]["netclass_patterns"] = [{"netclass": name, "pattern": n} for name, *_r, nets in CLASSES for n in nets]
    pro["net_settings"]["netclass_assignments"] = None
    pro["board"]["design_settings"]["rules"].update({"min_clearance": 0.15, "min_track_width": 0.15, "min_via_diameter": 0.45,
                                                      "min_through_hole_diameter": 0.25, "min_hole_clearance": 0.2,
                                                      "min_hole_to_hole": 0.25, "min_copper_edge_clearance": 0.5})
    with open(p, "w", encoding="utf-8") as f:
        json.dump(pro, f, indent=2)
        f.write("\n")
    with open(os.path.join(CAD, "du-carrier.kicad_dru"), "w", encoding="utf-8") as f:
        f.write('''(version 1)
# Y121 (du_carrier_pcb.py): the 0.5 mm-pitch buck (U1, VQFN-14) keeps the maker's own pad spacing; only pad to pad
# inside the part. (Rev 0.07's TACH_HV rule went with the tach stage, D-744.)
(rule "the buck's own pins"
  (condition "A.Type == 'Pad' && B.Type == 'Pad' && A.memberOfFootprint('U1') && B.memberOfFootprint('U1')")
  (constraint clearance (min 0.15mm)))
''')


def placement():
    (hb, hc) = A["HEADERS"]
    return [
        # the pigtail's two vertical Micro-Fits under the hood (D-743), their long axis up the board; pin 1 at the
        # bottom of each (origin = pin 1: the footprint's centre is 2.0 right and 8.0 above pin 1, turned)
        ("J1", k(*hb)[0] - 1.92, k(*hb)[1] + 7.50, 90, "F"),     # DP-ICU-B
        ("J3", k(*hc)[0] - 1.92, k(*hc)[1] + 7.50, 90, "F"),     # DP-ICU-C
        # the Teensy along the top, its USB end at the left; the XIAO beside it, clear of the top edge
        ("J5", 3.83, 20.62, 90, "F"),
        ("U8", 73.20, 13.35, 0, "F"),
        # the box header to the ME817EV's CN8, the IMU, and the three small headers, as du_assembly draws them
        ("J4", 9.81, 40.25, 90, "F"),
        ("U7", 60.70, 35.10, 0, "F"),
        ("J2", 55.38, 51.20, 90, "F"),
        ("J6", 68.50, 50.58, 0, "F"),
        ("J7", 36.50, 28.58, 0, "F"),
    ]


# The sheet's blocks (du_carrier_parts.py `group`) and where each is aimed (x0, y0, x1, y1), KiCad's frame
REGIONS = {
    "2 Logic supply": (2.0, 55.0, 32.0, 73.0),
    "3 Backlight switch": (56.0, 55.0, 85.0, 73.0),
    "4 Teensy": (2.0, 22.0, 33.0, 34.0),
    "5 CAN": (32.0, 55.0, 56.0, 73.0),
    "6 Senders": (44.0, 44.0, 83.0, 56.0),
    "7 Sense inputs": (74.0, 24.0, 83.0, 47.0),
    "8 Road speed": (33.0, 44.0, 52.0, 56.0),
    "9 Display host": (4.0, 45.0, 33.0, 55.0),
    "10 Radio and IMU": (44.0, 22.0, 64.0, 34.0),
    "11 Spare input": (33.0, 33.0, 47.0, 44.0),
}


def group_of():
    m = _load("p", os.path.join(DATA, "du_carrier_parts.py"))
    return {r: p["group"] for r, p in m.PARTS.items()}


def cfg():
    holes = [(k(bx, bz)[0], k(bx, bz)[1], 3.2) for (bx, bz) in A["CARRIER_HOLES"]]
    return dict(name="du-carrier", cad=CAD, work=os.path.join(SCRATCH, "du-carrier"), w=W, h=H, corner=1.5,
                notch=NOTCH, layers=LAYERS, planes={}, fixed=placement(), auto_side={}, auto_default="F",
                default_target=(W / 2, H / 2), holes=holes,
                # each standoff's own courtyard (the M3 head's 6.9 mm), both sides
                keepouts=[(x - 3.6, y - 3.6, x + 3.6, y + 3.6, "FB") for (x, y, _d) in holes],
                texts=[("DU carrier rev 1.00", 40.0, 72.0, "B", 1.0)], fallback=[],
                regions=REGIONS, group_of=group_of(),
                ignore_nets=["+12V_LOGIC", "+12V_BL", "+12V_BL_SW", "/V12BL_RAW", "/V12L_RAW", "/BL_FUSED"],
                title="DU carrier - the Display Unit's main board (Y121)", rev="1.00", date="2026-10-19",
                comments=["%g x %g, its bottom-right corner notched %g, on four M3 standoffs (Y116, D-743)" % (W, H, NOTCH),
                          "the kit's 12 V 1.2 mm (2.5 A); the back faces the tray: nothing under it above 2.5 mm",
                          "Drawn by tools/du_carrier_pcb.py from the sheet; placeholders confirm (R11)"],
                passes="40", timeout=3600, necks=True, rescue=True)


def main():
    rules()
    c = cfg()
    import pcbnew
    sch_refs = list(_load("p", os.path.join(DATA, "du_carrier_parts.py")).PARTS)
    # every two-pin passive, SOT and small IC may go underneath (the back clears the tray by 3 mm)
    c["fallback"] = [r for r in sch_refs if r[:1] in ("R", "C", "D", "L") and r not in ("C1", "L2")] + ["U3", "U5", "Q2", "Q3", "Q4", "F1"]
    c["place_only"] = "--place" in sys.argv
    c["fanout"] = {n: tw for _nm, tw, _c, _vd, _vdr, nets in CLASSES for n in nets}
    problems, board = {}, None
    if "--finish" in sys.argv:
        out = os.path.join(c["work"], c["name"] + ".kicad_pcb")
        rep = json.load(open(os.path.join(c["work"], c["name"] + "-drc.json"), encoding="utf-8"))
        clear = {n: cl for _nm, _tw, cl, _vd, _vdr, nets in CLASSES for n in nets}
        for rnd in range(int(os.environ.get("RX7_ROUNDS", "4"))):
            done, failed = BG.finish(c, out, rep, c["fanout"], clear)
            print("round %d: %d routed by the grid router; not: %s" % (rnd + 1, done, failed))
            rep = BG.drc(c, out)
            if not rep.get("unconnected_items") and not rep.get("violations"):
                break
        left = len(rep.get("unconnected_items", []))
    elif "--resume" in sys.argv:
        b0 = pcbnew.LoadBoard(os.path.join(c["work"], c["name"] + ".kicad_pcb"))
        print("taken up for the router:", BG.prune_dangling(b0, os.path.join(c["work"], c["name"] + "-drc.json")))
        pcbnew.SaveBoard(os.path.join(c["work"], c["name"] + ".kicad_pcb"), b0)
        out, left = BG.resume(c)
    else:
        out, left, problems, board = BG.build(c)
    if c["place_only"] and not problems:
        print("placed only:", out)
        return 0
    if problems.get("unplaced"):
        print("could not place:", problems["unplaced"])
        return 1
    b = pcbnew.LoadBoard(out)
    b.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(1.6))
    pcbnew.SaveBoard(out, b)
    rep = BG.drc(c, out)
    s = BG.summary(rep)
    print("routed (%s fan-out stubs), %s connection(s) left by the router; DRC: %s" % (c.get("fanned"), left, s))
    ok = s["violations"] == 0 and s["unconnected"] == 0 and s["parity"] == 0
    if ok or "--keep" in sys.argv:
        for f in (c["name"] + ".kicad_pcb", c["name"] + ".kicad_pro", c["name"] + ".kicad_prl", c["name"] + ".kicad_dru"):
            src = os.path.join(c["work"], f)
            if os.path.exists(src):
                shutil.copy(src, os.path.join(CAD, f))
        print("copied into", CAD)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
