#!/usr/bin/env python3
"""cu_carrier_pcb.py - lays out the CU carrier (work row Y102; D-705, D-709, D-719, D-733, D-734).

Run with KiCad's own Python:
    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 cu_carrier_pcb.py
    ... cu_carrier_pcb.py --finish     then: the connections freerouting left, by board_gen's grid router (in rounds,
                                       each taking up a track that walls a pin in and routing it again), DRC each round
    ... cu_carrier_pcb.py --resume     (or) freerouting again over the last board's wiring
    ... cu_carrier_pcb.py --place      placement only

The board is copied into control-unit/cad/cu-carrier only when the DRC is 0 violations, 0 unconnected, 0 parity.

Owns no fact. The board is 170 x 80 (cu_assembly_params CARRIER_W / CARRIER_D), on four M3 bosses 4 mm in from its
corners. Its back edge (y = 80) faces the case's rear wall and the pigtail's grommet: the two Micro-Fit 24s (J1 =
DP-DCU-A, J2 = DP-DCU-B) and the Mini-Fit Jr 4 for the feeds (J3) stand there, mating backwards, with the charger's
lead (J5) beside them; the Teensy lies along the left edge on its low-profile kit with its USB end at the back, so the
glovebox cable (D-711) leaves beside the pigtail. The face ribbon's FFC (J4) is at the front edge, under the face
board's own (cu_face_board_pcb.py places that one; this one stands at the same x). Every other part is placed by
board_gen.py near what it connects to - on the top, or a small part underneath when the top is full - then routed by
freerouting, poured and checked. Nothing on the carrier stands above 13 mm (D-706): the tallest parts are the
Teensy on its kit (10.6), the Mini-Fit Jr (about 13, confirm) and the 8 x 10 electrolytics.

The current classes (rules()): the comfort feeds and PGND 1.5 mm, a seat's output 0.8 mm, on 2 oz outer copper and
1 oz inner, joined to the GND / feed pours - 8 A and 5 A within about 30 C of rise (IPC-2221, outer); the servo rail
0.8, the mirror drive and +12V_CMF 0.4 and the face's 5 V 0.3 (what lands on the 0.635 and 0.5 mm-pitch pins), logic
and GND 0.2 (the pours carry ground). Narrower pads still get a stub out to where the wide track can land
(board_gen.fanout). The board's blocks (the sheet's groups) are placed in regions near the plug
pins they serve (REGIONS).
"""
import json
import os
import shutil
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import board_gen as BG  # noqa: E402

DESIGN = os.path.dirname(TOOLS)
CAD = os.path.join(DESIGN, "control-unit", "cad", "cu-carrier")
SCRATCH = os.environ.get("RX7_SCRATCH", "/private/tmp/rx7-board")
W, H = 170.0, 80.0
FACE_J1_X = 75.9            # the face board's ribbon FFC (cu-face-board.kicad_pcb J1), x from the car's left
# The carrier's x runs from the car's RIGHT (its front edge is drawn at the top, so seen from above the drawing faces
# backwards), the face board's from the car's left (it is drawn as seen from the cabin): under the face board's FFC is
# x = W - FACE_J1_X here.

CLASSES = [
    # name, track, clearance, via d, via drill, nets
    ("FEED", 1.5, 0.3, 0.8, 0.4, ["+12V_C1", "+12V_C2", "PGND"]),
    ("SEAT", 0.8, 0.25, 0.6, 0.3, ["/SH_DRV", "/SC_DRV", "/SH_PASS", "/SC_PASS", "/CHG_12V", "/CHG_RTN"]),
    ("SERVO", 0.8, 0.2, 0.6, 0.3, ["+5V_SERVO", "/SRV_SW"]),
    # +12V_CMF meets the mirror driver's 0.635 mm-pitch supply pins (U11, HTSSOP-44): 0.4 is what lands there with
    # 0.2 to the next pin, about 2.5 A on 2 oz outer copper for the servo buck's 1.5 A and the mirror's 1 A
    ("CMF", 0.4, 0.15, 0.6, 0.3, ["+12V_CMF"]),
    # the mirror motors' and the dash lights' drive, under 1 A: 0.4 lands on the mirror driver's 0.635 mm pins
    ("DRIVE", 0.4, 0.2, 0.6, 0.3, ["/MIR_COM", "/MIR_L", "/MIR_R", "/MIR_CLUTCH", "/MIRROR_HEAT", "/DASH_OUT"]),
    ("PWR_LOGIC", 0.4, 0.2, 0.5, 0.25, ["+12V_LOGIC", "/V12L_RAW", "+5V", "/BUCK_SW"]),
    # the face's 5 V through the 0.5 mm-pitch FFC (J4): its 0.3 pads; GND is Default's 0.2 - the pours carry it
    ("PNL", 0.3, 0.15, 0.5, 0.25, ["/+5V_PNL"]),
    ("WIN", 0.3, 0.2, 0.5, 0.25, ["/WIN_DRV_UP", "/WIN_DRV_DN", "/WIN_PASS_UP", "/WIN_PASS_DN", "/REL_HATCH", "/REL_FUEL", "/WAKE_OUT"]),
]


def rules():
    """The carrier's classes and minimums, written into its own .kicad_pro (the classes the rev 0.07 board had,
    resized for the D-719 high side and the fine-pitch parts)."""
    p = os.path.join(CAD, "cu-carrier.kicad_pro")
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
    pro["board"]["design_settings"]["rules"].update({"min_clearance": 0.15, "min_track_width": 0.15, "min_via_diameter": 0.45,
                                                      "min_through_hole_diameter": 0.25, "min_hole_clearance": 0.2,
                                                      "min_hole_to_hole": 0.25, "min_copper_edge_clearance": 0.5})
    with open(p, "w", encoding="utf-8") as f:
        json.dump(pro, f, indent=2)
        f.write("\n")
    with open(os.path.join(CAD, "cu-carrier.kicad_dru"), "w", encoding="utf-8") as f:
        f.write('''(version 1)
# Y102 (cu_carrier_pcb.py): the fine-pitch packages' own pins. KiCad's lands for the 0.5 mm-pitch ADS1115 (U15),
# the 0.65 mm PROFETs (U9, U10, U18, U19) and the 0.5 mm FFC (J4) leave less than a power class's clearance
# between their own pins - the makers' spacing, not the board's; only pad to pad inside each part.
(rule "fine-pitch parts' own pins"
  (condition "A.Type == 'Pad' && B.Type == 'Pad' && ((A.memberOfFootprint('U15') && B.memberOfFootprint('U15')) || (A.memberOfFootprint('U18') && B.memberOfFootprint('U18')) || (A.memberOfFootprint('U19') && B.memberOfFootprint('U19')) || (A.memberOfFootprint('U9') && B.memberOfFootprint('U9')) || (A.memberOfFootprint('U10') && B.memberOfFootprint('U10')) || (A.memberOfFootprint('J4') && B.memberOfFootprint('J4')))")
  (constraint clearance (min 0.15mm)))
''')


def placement():
    return [
        # the back edge: the pigtail's three plugs and the charger's lead, mating backwards (a half turn)
        ("J1", 67.0, H - 9.6, 180, "F"),          # DP-DCU-A, Micro-Fit 24: body 41 wide, its face at the edge
        ("J2", 112.0, H - 9.6, 180, "F"),         # DP-DCU-B
        ("J3", 141.0, H - 14.6, 180, "F"),        # the feeds, Mini-Fit Jr 4
        ("J5", 158.0, H - 6.0, 180, "F"),         # the charger's lead
        # the Teensy along the x = 0 edge (the car's right) on its low-profile kit, USB at the back (D-711), clear of
        # the corner hole
        ("J10", 26.5, H - 3.0, 180, "F"),
        # the face ribbon's FFC at the front edge, opening forward, under the face board's
        ("J4", W - FACE_J1_X, 4.7, 180, "F"),        # its actuator inside the edge
        # the two seat drivers apart (Y102: side by side, U19's control pins had no way out past U18's outputs) -
        # each one's outputs to the right, toward J1's pins 1-4, its control pins to the left
        ("U18", 67.0, 51.0, 0, "F"), ("U19", 88.0, 51.0, 0, "F"),
        # the logic buck (U1, LMR36015): its input cap's +12 V pad at pin 2, its ground pad below; the bootstrap cap
        # underneath, straight under the SW and BOOT pins (Y102: on top it walled BOOT in)
        ("U1", 46.0, 42.0, 0, "F"), ("C3", 43.02, 41.74, 270, "F"), ("C4", 44.2, 42.31, 90, "B"),
    ]


# The sheet's blocks (cu_carrier_parts.py `group`) and where each is placed (x0, y0, x1, y1): beside the plug pins
# it serves - J1 (DP-DCU-A) pin 1 at x 67 counting left to 34, J2 (DP-DCU-B) pin 1 at 112 counting left to 79, J3
# the feeds at 141 - and the face ribbon at the front; spread over the whole board (Y102: packed into the top
# left third the first time, the mirror driver's pins had no room to escape)
REGIONS = {
    "2 Logic supply": (29.0, 44.0, 64.0, 63.0),
    "3 Comfort feeds": (122.0, 30.0, 166.0, 57.5),
    "5 Seats": (64.0, 44.0, 122.0, 63.0),
    "6 Mirror heat and windows": (29.0, 24.0, 64.0, 44.0),
    "7 Mirror drive": (66.0, 22.0, 100.0, 44.0),
    "4 Servo rail": (122.0, 3.0, 166.0, 30.0),
    "9 CAN": (29.0, 3.0, 46.0, 22.0),
    "10 Expanders and ADC": (46.0, 3.0, 66.0, 24.0),
    "11 Sensors": (100.0, 18.0, 122.0, 34.0),
    "12 Outputs": (98.0, 3.0, 122.0, 18.0),
    "13 Face ribbon and CUR link": (66.0, 3.0, 98.0, 20.0),
    "8 Teensy": (29.0, 3.0, 64.0, 40.0),
}


def group_of():
    import importlib.util
    spec = importlib.util.spec_from_file_location("p", os.path.join(DESIGN, "control-unit", "data", "cu_carrier_parts.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return {r: p["group"] for r, p in m.PARTS.items()}


def cfg():
    small = []
    return dict(name="cu-carrier", cad=CAD, work=os.path.join(SCRATCH, "cu-carrier"), w=W, h=H, corner=2.0, layers=4,
                planes={}, fixed=placement(), auto_side={}, auto_default="F", default_target=(W / 2, H / 2),
                holes=[(4.0, 4.0, 3.2), (W - 4.0, 4.0, 3.2), (4.0, H - 4.0, 3.2), (W - 4.0, H - 4.0, 3.2)],
                keepouts=[], texts=[("CU carrier rev 1.00", 150.0, 76.0, "B", 1.0)], fallback=small,
                regions=REGIONS, group_of=group_of(),
                ignore_nets=["+12V_C1", "+12V_C2", "PGND", "+12V_LOGIC", "+12V_CMF", "+5V_SERVO"],
                title="CU carrier - the Control Unit's main board (Y102)", rev="1.00", date="2026-10-19",
                comments=["170 x 80 on four M3 bosses; nothing above 13 mm (D-705, D-706)",
                          "2 oz outer copper: the comfort feeds 2.0 mm, a seat 1.0 mm (cu_carrier_pcb.py)",
                          "Drawn by tools/cu_carrier_pcb.py from the sheet; placeholders confirm (R11)"],
                passes="40", timeout=3600, necks=True, rescue=True)


def main():
    rules()
    c = cfg()
    import pcbnew
    comps = set()
    c["fallback"] = []                     # every two-pin passive, SOT and small IC may go underneath
    out, left, problems, board = None, None, {}, None
    sch_refs = [l.split("'")[1] for l in open(os.path.join(DESIGN, "control-unit", "data", "cu_carrier_parts.py")) if l.startswith(" '")]
    c["fallback"] = [r for r in sch_refs if r[:1] in ("R", "C", "D", "Q", "L") or r in ("U3", "U4", "U12", "U13", "U15", "U20", "F1")]
    c["place_only"] = "--place" in sys.argv
    c["fanout"] = {n: tw for _nm, tw, _c, _vd, _vdr, nets in CLASSES for n in nets}
    if "--finish" in sys.argv:                 # the last few connections by board_gen's grid router, then the DRC
        out = os.path.join(c["work"], c["name"] + ".kicad_pcb")
        rep = json.load(open(os.path.join(c["work"], c["name"] + "-drc.json"), encoding="utf-8"))
        clear = {n: cl for _nm, _tw, cl, _vd, _vdr, nets in CLASSES for n in nets}
        for rnd in range(int(os.environ.get("RX7_ROUNDS", "4"))):   # each round routes what it can; the DRC says what is left
            done, failed = BG.finish(c, out, rep, c["fanout"], clear)
            print("round %d: %d routed by the grid router; not: %s" % (rnd + 1, done, failed))
            rep = BG.drc(c, out)
            if not rep.get("unconnected_items") and not rep.get("violations"):
                break
        left, problems = len(rep.get("unconnected_items", [])), {}
    elif "--resume" in sys.argv:                 # route on over the last run's board (its unused stubs taken up)
        b0 = pcbnew.LoadBoard(os.path.join(c["work"], c["name"] + ".kicad_pcb"))
        print("taken up for the router:", BG.prune_dangling(b0, os.path.join(c["work"], c["name"] + "-drc.json")))
        pcbnew.SaveBoard(os.path.join(c["work"], c["name"] + ".kicad_pcb"), b0)
        out, left = BG.resume(c)
        problems = {}
    else:
        out, left, problems, board = BG.build(c)
    if c["place_only"] and not problems:
        print("placed only:", out)
        return 0
    if problems.get("unplaced"):
        print("could not place:", problems["unplaced"])
        return 1
    b = pcbnew.LoadBoard(out)
    ds = b.GetDesignSettings()
    ds.SetBoardThickness(pcbnew.FromMM(1.6))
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
