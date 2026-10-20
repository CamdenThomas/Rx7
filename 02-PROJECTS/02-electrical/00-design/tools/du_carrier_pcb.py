#!/usr/bin/env python3
"""du_carrier_pcb.py - lays out the DU carrier (work row Y121; D-724, D-743, D-744, D-745).

Run with KiCad's own Python:
    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 du_carrier_pcb.py
    ... du_carrier_pcb.py --finish     then: the connections freerouting left, by board_gen's grid router, in rounds
    ... du_carrier_pcb.py --resume     (or) freerouting again over the last board's wiring
    ... du_carrier_pcb.py --place      placement only
    ... du_carrier_pcb.py --vias       then: the 2.5 A path's vias doubled or enlarged (D-549's rule)

The board is copied into display-unit/cad/du-carrier only when the DRC is 0 violations, 0 unconnected, 0 parity.

Owns no fact. The outline is du_assembly_params' (Y116): CARRIER_W x CARRIER_H with its bottom-right corner notched
CARRIER_NOTCH square for the lid's corner column, on four M3 standoffs at CARRIER_HOLES. KiCad's frame here is the
carrier seen from its component side, which faces the rear lid - so from behind the DU, where the driver's right is
the viewer's left: x = CARRIER_W - bx, y = CARRIER_H - bz (bx, bz the mock-up's, from the carrier's bottom-left as the
driver sees it). The top edge faces the scaler, KiCad's left edge the case's right wall, and the notch is at KiCad's
bottom left. (Y122: rev 1.00's first layout took x = bx, which drew the board's mirror image.) The pigtail's two
vertical Micro-Fits (J1 = DP-ICU-B, J3 = DP-ICU-C) stand at HEADERS by that edge, under the lid's hood. The
Teensy lies along the top on its socket, its USB end toward the driver's left. The XIAO is beside it, then the box header to the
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
    """The mock-up's (bx, bz), from the carrier's bottom-left as the driver sees it, to KiCad's (x, y) seen from the
    component side (behind the DU)."""
    return W - bx, H - bz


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


# the models this machine's KiCad lacks, drawn by tools/models_gen.py into 03-cad's library (Y122)
MODEL_OF = {
    "${KICAD10_3DMODEL_DIR}/Connector_Molex.3dshapes/Molex_Micro-Fit_3.0_43045-1212_2x06_P3.00mm_Vertical.step":
        "${RX7_MODELS}/rx7-drawn/molex-43045-1212.step",
    "${KICAD10_3DMODEL_DIR}/Connector_Molex.3dshapes/Molex_Micro-Fit_3.0_43045-0212_2x01_P3.00mm_Vertical.step":
        "${RX7_MODELS}/rx7-drawn/molex-43045-0212.step",
    "${KICAD10_3DMODEL_DIR}/Package_DFN_QFN.3dshapes/Texas_RNX0012C_VQFN-14-11-1EP_2x3mm_P0.5mm_EP0.25x1.825mm.step":
        "${RX7_MODELS}/rx7-drawn/ti-rnx-vqfn14.step",
}


def use_models(path):
    """Point the footprints whose KiCad model is missing here at the drawn ones (MODEL_OF)."""
    BG.use_models(path, MODEL_OF)


# The fixed parts: (ref, the centre of its body in the mock-up's (bx, bz), its turn in KiCad). Each footprint's
# origin is worked out from its own box at that turn (fixed_at), so the body lands where du_assembly draws it.
FIXED = [
    ("J1", "HEADER_B", 90), ("J3", "HEADER_C", 90),       # the pigtail's two Micro-Fits under the hood (D-743)
    ("J5", (32.5, 61.0), 270),                              # the Teensy along the top, its USB end at the driver's left
    ("U8", (73.2, 61.4), 0),                                # the XIAO beside it, clear of the top edge
    ("J4", (18.7, 34.5), 90),                               # the box header to the ME817EV's CN8
    ("U7", (60.7, 38.9), 0),                                # the IMU
    ("J2", (57.3, 22.8), 90), ("J6", (69.75, 22.9), 0), ("J7", (39.0, 44.9), 0),
    ("U1", (20.0, 10.5), 90),                               # the logic buck, clear of the bottom edge (KiCad 75, 63.5)
]

# Where the buck's parts aim, in KiCad's frame (TI SNVSAY8D's layout, IC12): a 220 nF hard against each VIN / PGND
# pair - pins 10 / 11 above the package, 2 / 1 below - the 4.7 uF bulk and the 68 uF beside it, the boot cap by pin 4,
# the VCC cap by pin 5, the feedback divider by pin 7, the inductor off the switch pin and the output caps after it.
# board_gen takes the free spot nearest each (its power nets give it nothing else to aim at).
NEAR = {"C22": (74.2, 61.2), "C21": (74.2, 65.8), "L2": (80.0, 64.6), "C24": (77.2, 67.2), "C25": (77.4, 61.2),
        "C20": (71.3, 63.5), "R41": (78.6, 59.4), "R42": (80.6, 59.4), "C26": (82.6, 59.4), "R43": (76.4, 58.6),
        "C23": (84.6, 64.6), "C2": (84.6, 61.2), "C3": (86.6, 61.2), "C1": (68.0, 58.0)}


def fixed_at():
    """FIXED as board_gen's (ref, x, y, turn, side): each footprint loaded, turned, its box's centre put on its target."""
    import pcbnew
    m = _load("p", os.path.join(DATA, "du_carrier_parts.py"))
    (hb, hc) = A["HEADERS"]
    out = []
    for ref, at, rot in FIXED:
        bx, bz = {"HEADER_B": hb, "HEADER_C": hc}.get(at, at) if isinstance(at, str) else at
        lib, name = m.PARTS[ref]["fp"].split(":", 1)
        fp = pcbnew.FootprintLoad(BG.lib_path(CAD, lib), name)
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(pcbnew.VECTOR2I(0, 0))
        b = fp.GetBoundingBox(False)
        cx = (pcbnew.ToMM(b.GetLeft()) + pcbnew.ToMM(b.GetRight())) / 2.0
        cy = (pcbnew.ToMM(b.GetTop()) + pcbnew.ToMM(b.GetBottom())) / 2.0
        x, y = k(bx, bz)
        out.append((ref, round(x - cx, 2), round(y - cy, 2), rot, "F"))
    return out


def placement():
    return fixed_at()


# The sheet's blocks (du_carrier_parts.py `group`) and where each is aimed: (x0, y0, x1, y1) written in the first
# layout's frame (x = bx), turned into KiCad's by regions()
REGIONS_BX = {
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


def regions():
    return {g: (W - x1, y0, W - x0, y1) for g, (x0, y0, x1, y1) in REGIONS_BX.items()}


def group_of():
    m = _load("p", os.path.join(DATA, "du_carrier_parts.py"))
    return {r: p["group"] for r, p in m.PARTS.items()}


def cfg():
    holes = [(k(bx, bz)[0], k(bx, bz)[1], 3.2) for (bx, bz) in A["CARRIER_HOLES"]]
    return dict(name="du-carrier", cad=CAD, work=os.path.join(SCRATCH, "du-carrier"), w=W, h=H, corner=1.5,
                notch=NOTCH, notch_at="bl", layers=LAYERS, planes={}, fixed=placement(), auto_side={}, auto_default="F",
                default_target=(W / 2, H / 2), holes=holes,
                # each standoff's own courtyard (the M3 head's 6.9 mm), both sides
                keepouts=[(x - 3.6, y - 3.6, x + 3.6, y + 3.6, "FB") for (x, y, _d) in holes],
                texts=[("DU carrier rev 1.00", W - 40.0, 72.0, "B", 1.0)], fallback=[],
                regions=regions(), group_of=group_of(),
                ignore_nets=["+12V_LOGIC", "+12V_BL", "+12V_BL_SW", "/V12BL_RAW", "/V12L_RAW", "/BL_FUSED"],
                title="DU carrier - the Display Unit's main board (Y121)", rev="1.00", date="2026-10-19",
                comments=["%g x %g, its bottom-right corner notched %g, on four M3 standoffs (Y116, D-743)" % (W, H, NOTCH),
                          "the kit's 12 V 1.2 mm (2.5 A); the back faces the tray: nothing under it above 2.5 mm",
                          "Drawn by tools/du_carrier_pcb.py from the sheet; placeholders confirm (R11)"],
                near=NEAR, passes="40", timeout=3600, necks=True, rescue=True)


def power_vias(c, out):
    """The 2.5 A path's layer changes (D-549's rule, Y121): a via that only a thin branch uses (the gate network) at
    0.5 / 0.25; each via of the main path with a partner beside it on both layers, or where none fits a larger drill.
    A change is kept only when the DRC is no worse."""
    import pcbnew
    import shutil as sh
    MM, T = pcbnew.FromMM, pcbnew.ToMM
    nets = {n for *_r, ns in CLASSES[:1] for n in ns}

    def score():
        s = BG.summary(BG.drc(c, out))
        return s["violations"] + s["unconnected"] + s["parity"]

    def vias(b):
        return [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() in nets]

    def widths(b, v):
        return [T(t.GetWidth()) for t in b.GetTracks() if t.GetClass() == "PCB_TRACK" and t.GetNetCode() == v.GetNetCode()
                and (t.GetStart() == v.GetPosition() or t.GetEnd() == v.GetPosition())]
    b = pcbnew.LoadBoard(out)
    for v in [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() not in nets]:
        w, d = T(v.GetWidth()), T(v.GetDrillValue())          # freerouting's own via can be under the 0.1 ring:
        if w - d < 0.2 - 1e-6:                                 # a smaller drill in the same pad keeps its clearances
            d = max(0.25, w - 0.2)
            v.SetDrill(MM(d)); v.SetWidth(MM(max(w, d + 0.2)))
    for v in vias(b):
        w = widths(b, v)
        if w and max(w) < 1.0:
            v.SetWidth(MM(0.5)); v.SetDrill(MM(0.25))
        else:
            v.SetWidth(MM(0.8)); v.SetDrill(MM(0.4))
    pcbnew.SaveBoard(out, b)
    base = score()
    report = []
    b = pcbnew.LoadBoard(out)
    main = [(T(v.GetPosition().x), T(v.GetPosition().y), v.GetNetname()) for v in vias(b) if max(widths(b, v) or [0]) >= 1.0]
    for (x, y, net) in main:
        b = pcbnew.LoadBoard(out)
        if any(abs(T(o.GetPosition().x) - x) + abs(T(o.GetPosition().y) - y) < 2.0 and o.GetNetname() == net and
               (abs(T(o.GetPosition().x) - x) > 0.01 or abs(T(o.GetPosition().y) - y) > 0.01) for o in vias(b)):
            continue                                        # it has its partner already
        done = None
        for dx, dy in ((1.0, 0), (-1.0, 0), (0, 1.0), (0, -1.0), (0.8, 0.8), (-0.8, 0.8), (0.8, -0.8), (-0.8, -0.8),
                       (1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2), (1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5)):
            sh.copy(out, out + ".bak")
            b = pcbnew.LoadBoard(out)
            v = next(t for t in vias(b) if abs(T(t.GetPosition().x) - x) < 0.01 and abs(T(t.GetPosition().y) - y) < 0.01)
            p = v.GetPosition()
            n = pcbnew.PCB_VIA(b)
            n.SetPosition(pcbnew.VECTOR2I(p.x + MM(dx), p.y + MM(dy))); n.SetWidth(MM(0.8)); n.SetDrill(MM(0.4))
            n.SetNet(v.GetNet()); b.Add(n)
            for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
                t = pcbnew.PCB_TRACK(b); t.SetStart(p); t.SetEnd(n.GetPosition()); t.SetWidth(MM(0.8))
                t.SetLayer(layer); t.SetNet(v.GetNet()); b.Add(t)
            pcbnew.SaveBoard(out, b)
            if score() <= base:
                done = "a partner"; break
            sh.copy(out + ".bak", out)
        if done is None:
            for d, dr in ((1.0, 0.6), (0.95, 0.55), (0.9, 0.5)):
                sh.copy(out, out + ".bak")
                b = pcbnew.LoadBoard(out)
                v = next(t for t in vias(b) if abs(T(t.GetPosition().x) - x) < 0.01 and abs(T(t.GetPosition().y) - y) < 0.01)
                v.SetWidth(MM(d)); v.SetDrill(MM(dr)); pcbnew.SaveBoard(out, b)
                if score() <= base:
                    done = "%.2f drill" % dr; break
                sh.copy(out + ".bak", out)
        report.append("%s (%.1f, %.1f): %s" % (net, x, y, done or "left at 0.8 / 0.4"))
    return report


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
    if "--vias" in sys.argv:                     # the 2.5 A path's vias, over the last board (power_vias)
        out = os.path.join(c["work"], c["name"] + ".kicad_pcb")
        for line in power_vias(c, out):
            print("via:", line)
        left = 0
    elif "--finish" in sys.argv:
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
    use_models(out)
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
