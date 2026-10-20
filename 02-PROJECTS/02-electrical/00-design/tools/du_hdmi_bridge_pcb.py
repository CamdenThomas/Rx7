"""du_hdmi_bridge_pcb.py - the display bridge board's board (Y46; laid out again at Y121 / Y122 for the flat DU, D-724).
Called as `du_hdmi_bridge_sch.py pcb` with KiCad's own Python: board_gen.py reads the netlist kicad-cli exports from
du-hdmi-bridge.kicad_sch (so the board's footprints, values and nets are the sheet's - schematic parity), places what
is not fixed here near the pads it serves, routes by freerouting, pours and checks; the board is copied into the
project only when the DRC is 0 violations, 0 unconnected, 0 parity.

Why rev 0.02 (Y122): the DU stands the bridge upright between the ME817EV and the carrier, its parts facing the rear
lid (du_assembly_params BOARDS). Its ribbon socket J1 must face the ME817EV and its HDMI socket J2 must face up, mouth
to mouth with the scaler's under it (the coupler). Rev 0.01 had J1 and J2 on opposite edges, which no turn of the
board can seat. So: 46 x 62, KiCad's frame the board seen from its component side - from behind the DU, x toward the
driver's left - J1 on the right edge (toward the ME817EV), J2 on the top edge 23 in (under the scaler's socket), the
TFP410 turned so its TMDS side faces J2. Its configuration side then faces J1, and the RGB lines run under it to its
two data sides: the router's work. J3, the 5 V in, at the bottom left (toward the carrier's J6).

Owns nothing in the record (R6); nothing here is measured (R11).
"""
import os
import shutil
import sys

import pcbnew

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import board_gen as BG  # noqa: E402
import du_hdmi_bridge_sch as G  # noqa: E402

W, H = 46.0, 62.0
UX, UY = 23.0, 22.0                 # the TFP410's centre
SCRATCH = os.environ.get("RX7_SCRATCH", "/private/tmp/rx7-board")

# (ref, the centre of its body, its turn): each footprint's origin worked out from its own box (fixed_at)
FIXED = [("J2", (23.0, 6.25), 90),           # HDMI, its mouth 0.6 over the top edge, 23 in: under the scaler's socket
         ("U1", (UX, UY), 180),              # TMDS (17-32) toward J2
         ("J1", None, 90),                   # the FH12, its mouth on the right edge (placed by its own box below)
         ("J3", (12.5, 57.5), 0)]            # 5 V in, toward the carrier


def fixed_at(cad):
    out = []
    fps = {"J1": "Connector_FFC-FPC:Hirose_FH12-50S-0.5SH_1x50-1MP_P0.50mm_Horizontal",
           "J2": "Connector_Video:HDMI_A_Molex_208658-1001_Horizontal",
           "U1": "Package_QFP:Texas_TQFP-64-1EP_10x10mm_P0.5mm_EP8x8mm_Mask4.44x4.44mm",
           "J3": "Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical"}
    for ref, at, rot in FIXED:
        lib, name = fps[ref].split(":", 1)
        fp = pcbnew.FootprintLoad(BG.lib_path(cad, lib), name)
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(pcbnew.VECTOR2I(0, 0))
        b = fp.GetBoundingBox(False)
        l, t, r, bt = (pcbnew.ToMM(v) for v in (b.GetLeft(), b.GetTop(), b.GetRight(), b.GetBottom()))
        if at is None:                       # J1: its box's right side on the edge, its middle 38.5 down
            x, y = W - r, 38.5 - (t + bt) / 2.0
        else:
            x, y = at[0] - (l + r) / 2.0, at[1] - (t + bt) / 2.0
        out.append((ref, round(x, 2), round(y, 2), rot, "F"))
    return out


# the model this machine's KiCad lacks, drawn by tools/models_gen.py (Y122)
MODEL_OF = {"${KICAD10_3DMODEL_DIR}/Package_QFP.3dshapes/Texas_TQFP-64-1EP_10x10mm_P0.5mm_EP8x8mm_Mask4.44x4.44mm.step":
            "${RX7_MODELS}/rx7-drawn/ti-tqfp64-pap.step"}

# the TFP410's six 100 nF, each on the back under its own supply pin (rev 0.01's rule): (cap, TFP410 pin)
DECOUPLE = [("C3", "1"), ("C4", "12"), ("C5", "33"), ("C6", "18"), ("C7", "23"), ("C8", "29")]


def pin_at(fixed, ref, fpid, num):
    """Where pin `num` of a fixed part lands on the board."""
    _r, x, y, rot, _s = next(f for f in fixed if f[0] == ref)
    lib, name = fpid.split(":", 1)
    fp = pcbnew.FootprintLoad(BG.lib_path(G.HERE, lib), name)
    fp.SetOrientationDegrees(rot)
    fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
    q = next(p for p in fp.Pads() if p.GetNumber() == num).GetPosition()
    return pcbnew.ToMM(q.x), pcbnew.ToMM(q.y)


def cfg():
    holes = [(3.5, 3.5, 3.2), (W - 3.5, 3.5, 3.2), (3.5, H - 3.5, 3.2), (W - 3.5, H - 3.5, 3.2)]
    fixed = fixed_at(G.HERE)
    tq = "Package_QFP:Texas_TQFP-64-1EP_10x10mm_P0.5mm_EP8x8mm_Mask4.44x4.44mm"
    near = {}
    for cap, pin in DECOUPLE:
        px, py = pin_at(fixed, "U1", tq, pin)
        dx, dy = px - UX, py - UY                    # a little in from the pin, toward the package's middle
        near[cap] = (px - 1.2 * (dx > 0) + 1.2 * (dx < 0) if abs(dx) > abs(dy) else px,
                     py - 1.2 * (dy > 0) + 1.2 * (dy < 0) if abs(dy) >= abs(dx) else py)
    return dict(name=G.NAME, cad=G.HERE, work=os.path.join(SCRATCH, G.NAME), w=W, h=H, corner=2.0, layers=2, planes={},
                fixed=fixed, auto_side={cap: "B" for cap, _p in DECOUPLE}, auto_default="F", near=near, default_target=(UX, UY + 12.0), holes=holes,
                keepouts=[(x - 3.6, y - 3.6, x + 3.6, y + 3.6, "FB") for (x, y, _d) in holes],
                # nine 0.6 / 0.3 vias in the TFP410's exposed pad to the back pour (TI's PowerPAD guidance)
                vias=[(UX + dx, UY + dy, 0.6, 0.3, "GND") for dx in (-2.0, 0.0, 2.0) for dy in (-2.0, 0.0, 2.0)],
                texts=[("DISPLAY BRIDGE rev %s" % G.REV, W / 2, H - 1.6, "B", 0.9)],
                fallback=[], regions={}, group_of={}, ignore_nets=[],
                title="Display bridge board (P119, D-550, Y46) - rev %s for the flat DU (D-724)" % G.REV, rev=G.REV,
                date=G.DATE, comments=["46 x 62, 2 layers: J1 (from the ME817EV's CN1) on the right edge, J2 (HDMI) on the top",
                                       "seen from its component side, which faces the DU's rear lid",
                                       "Drawn by tools/du_hdmi_bridge_pcb.py; placeholders confirm (R11)"],
                passes="40", timeout=3600, necks=True, rescue=True)


def main():
    G.gen_pro()
    c = cfg()
    c["fallback"] = [r for r in G_refs() if r[:1] in ("R", "C", "TP") or r.startswith("TP")]
    c["fanout"] = {}
    c["place_only"] = "--place" in sys.argv
    if "--finish" in sys.argv:
        import json
        out = os.path.join(c["work"], c["name"] + ".kicad_pcb")
        rep = json.load(open(os.path.join(c["work"], c["name"] + "-drc.json"), encoding="utf-8"))
        for rnd in range(int(os.environ.get("RX7_ROUNDS", "4"))):
            done, failed = BG.finish(c, out, rep, {}, {})
            print("round %d: %d routed; not: %s" % (rnd + 1, done, failed))
            rep = BG.drc(c, out)
            if not rep.get("unconnected_items") and not rep.get("violations"):
                break
    else:
        out, left, problems, _board = BG.build(c)
        if problems.get("unplaced"):
            print("could not place:", problems["unplaced"])
            return 1
        if c["place_only"]:
            print("placed only:", out)
            return 0
    b = pcbnew.LoadBoard(out)
    b.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(1.6))
    pcbnew.SaveBoard(out, b)
    BG.use_models(out, MODEL_OF)
    s = BG.summary(BG.drc(c, out))
    print("bridge: DRC %s" % s)
    if s["violations"] == 0 and s["unconnected"] == 0 and s["parity"] == 0:
        for f in (G.NAME + ".kicad_pcb", G.NAME + ".kicad_pro", G.NAME + ".kicad_prl"):
            src = os.path.join(c["work"], f)
            if os.path.exists(src):
                shutil.copy(src, os.path.join(G.HERE, f))
        print("copied into", G.HERE)
        return 0
    return 1


def G_refs():
    import re
    txt = open(os.path.join(G.HERE, G.NAME + ".kicad_sch"), encoding="utf-8").read()
    return sorted(set(re.findall(r'\(property "Reference" "([A-Z]+\d+)"', txt)))


if __name__ == "__main__":
    sys.exit(main())
