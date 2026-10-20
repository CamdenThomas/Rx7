#!/usr/bin/env python3
"""cu_pocket_sch.py - draws the CU's USB-C pocket board (work row Y99; D-719; parts P279, P267, P268).

Owns (R6) nothing in the record. Reads control-unit/data/cu_pocket_board_parts.py (the circuit) and writes the KiCad
project control-unit/cad/cu-pocket-board: its symbol library (from KiCad's libraries, the carrier's and the face
board's, the ESD part drawn here), the USB4120's placeholder footprint, the sheet (through sheet_gen.py), the library
tables and, once, the project file (the face board's rules). check.py --board cu-pocket-board holds the sheet to the
pass-through rule: every line of the front socket on the same net as the back socket's.

    python3 cu_pocket_sch.py
"""
import importlib.util
import json
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import sheet_gen as G  # noqa: E402
from cur_board_sch import lib_symbol, fmt, uid  # noqa: E402

DESIGN = os.path.dirname(TOOLS)
CU = os.path.join(DESIGN, "control-unit")
CAD = os.path.join(CU, "cad", "cu-pocket-board")
PARTS = os.path.join(CU, "data", "cu_pocket_board_parts.py")
KS = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/"
NAME = "cu-pocket-board"
ROOT_UUID = "3b7f0c9e-1d2a-4f6b-9e8c-5a4d3c2b1a07"
REV, DATE = "2.00", "2026-10-19"
POWER = ("GND",)
FLAGS = ("GND", "VBUS")
GROUPS = [
    ("1 Socket", "The pocket's socket alone (D-738)", [
        "VBUS, GND, CC1, CC2, D+ and D- (both rows met here); SBU not carried."]),
    ("2 Wires", "Six wires to the face board's end", ["Pin for pin to J3 / J4 there, where the protection, the glow and the lead are (D-738, D-740)."]),
]


def symbols():
    return {"GND": lib_symbol(KS + "power.kicad_sym", "GND"), "PWR_FLAG": lib_symbol(KS + "power.kicad_sym", "PWR_FLAG"),
            "USB_C_Receptacle_USB2.0_16P": lib_symbol(KS + "Connector.kicad_sym", "USB_C_Receptacle_USB2.0_16P"),
            "Conn_01x06": lib_symbol(KS + "Connector_Generic.kicad_sym", "Conn_01x06")}


def strip_pads_fp():
    """Six SMD pads, 0.9 x 1.2, three each side of the USB4120's tabs at x +-5.1 (pads 1-3 at -x, 4-6 at +x), for the
    six wires to the face board; placed on the strip's back. Origin = the socket's axis."""
    n = "WirePads_2x3_Strip_Back"
    pos = [(-5.1, -1.6), (-5.1, 0.0), (-5.1, 1.6), (5.1, -1.6), (5.1, 0.0), (5.1, 1.6)]
    pads = ['\t(pad "%d" smd roundrect (at %s %s) (size 0.9 1.2) (layers "F.Cu" "F.Mask") (roundrect_rratio 0.25) (uuid "%s"))'
            % (i + 1, fmt(x), fmt(y), uid("%s.%d" % (n, i))) for i, (x, y) in enumerate(pos)]
    return "\n".join([
        '(footprint "%s"\n\t(version 20260206)\n\t(generator "rx7-y143")\n\t(layer "F.Cu")' % n,
        '\t(descr "Six wire pads for the pocket strip (D-738): 1 VBUS, 2 GND, 3 CC1 at -x; 4 CC2, 5 D+, 6 D- at +x. Placed on the back")',
        '\t(tags "wire pads")',
        '\t(property "Reference" "REF**" (at 0 -3.0 0) (layer "F.Fab") (uuid "%s") (effects (font (size 0.5 0.5) (thickness 0.08))))' % uid(n + "r"),
        '\t(property "Value" "%s" (at 0 3.0 0) (layer "F.Fab") (uuid "%s") (effects (font (size 0.5 0.5) (thickness 0.08))))' % (n, uid(n + "v")),
        '\t(attr smd)',
        '\t(fp_rect (start -5.75 -2.4) (end -4.45 2.4) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid "%s"))' % uid(n + "cy"),
        '\t(fp_rect (start 4.45 -2.4) (end 5.75 2.4) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid "%s"))' % uid(n + "cy2"),
    ] + pads + [")\n"])


def usb4120_fp():
    """PLACEHOLDER from GCT's drawing USB4120 rev A6's figures (00-CAR SP-8274): sixteen 0.30 pads on 0.50 in two rows,
    four shell tabs, two 0.52 location holes - not its recommended layout copied pad for pad (confirm, Y102)."""
    n = "USB_C_Receptacle_GCT_USB4120_Vertical_Placeholder"
    pads = []
    row_a = ["A1", "A4", "A5", "A6", "A7", "A8", "A9", "A12"]
    row_b = ["B12", "B9", "B8", "B7", "B6", "B5", "B4", "B1"]
    for i, (a, b) in enumerate(zip(row_a, row_b)):
        x = -1.75 + 0.5 * i
        for num, y in ((a, -2.15), (b, 2.15)):
            pads.append('\t(pad "%s" smd roundrect (at %s %s) (size 0.3 1.1) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.25) (uuid "%s"))'
                        % (num, fmt(x), fmt(y), uid("%s.%s" % (n, num))))
    for k, (x, y) in enumerate(((-3.75, -2.75), (3.75, -2.75), (-3.75, 2.75), (3.75, 2.75))):
        pads.append('\t(pad "SH" thru_hole oval (at %s %s) (size 1.35 0.85) (drill oval 1.1 0.6) (layers "*.Cu" "*.Mask") (uuid "%s"))'
                    % (fmt(x), fmt(y), uid("%s.sh%d" % (n, k))))
    for k, x in enumerate((-2.89, 2.89)):
        pads.append('\t(pad "" np_thru_hole circle (at %s 0) (size 0.52 0.52) (drill 0.52) (layers "*.Cu" "*.Mask") (uuid "%s"))'
                    % (fmt(x), uid("%s.h%d" % (n, k))))
    w, h = 8.94, 3.16
    return "\n".join([
        '(footprint "%s"\n\t(version 20260206)\n\t(generator "rx7-y99")\n\t(layer "F.Cu")' % n,
        '\t(descr "PLACEHOLDER - confirm. GCT USB4120-03-C vertical USB 2.0 Type-C receptacle, 16 contacts, 6.5 tall (00-CAR SP-8274, drawing rev A6): pad rows and shell tabs placed from the drawing\'s figures, not its recommended layout; a 1.00 mm board. Origin = the receptacle\'s axis")',
        '\t(tags "usb-c vertical placeholder confirm")',
        '\t(property "Reference" "REF**" (at 0 -4.5 0) (layer "F.SilkS") (uuid "%s") (effects (font (size 0.8 0.8) (thickness 0.12))))' % uid(n + "r"),
        '\t(property "Value" "%s" (at 0 4.5 0) (layer "F.Fab") (uuid "%s") (effects (font (size 0.8 0.8) (thickness 0.12))))' % (n, uid(n + "v")),
        '\t(property "Datasheet" "https://gct.co/files/drawings/usb4120.pdf" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "%s") (effects (font (size 1 1) (thickness 0.15))))' % uid(n + "d"),
        '\t(property "Description" "PLACEHOLDER - confirm" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "%s") (effects (font (size 1 1) (thickness 0.15))))' % uid(n + "ds"),
        '\t(attr smd)',
        '\t(fp_rect (start -%s -%s) (end %s %s) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab") (uuid "%s"))' % (fmt(w / 2), fmt(h / 2), fmt(w / 2), fmt(h / 2), uid(n + "fab")),
        '\t(fp_rect (start -4.75 -3.5) (end 4.75 3.5) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid "%s"))' % uid(n + "cy"),
    ] + pads + [")\n"])


def write(rel, text):
    p = os.path.join(CAD, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)


def gen_pro():
    pro = json.load(open(os.path.join(CU, "cad", "cu-face-board", "cu-face-board.kicad_pro"), encoding="utf-8"))
    pro["meta"]["filename"] = NAME + ".kicad_pro"
    pro["net_settings"]["classes"] = [c for c in pro["net_settings"]["classes"] if c["name"] == "Default"]
    for c in pro["net_settings"]["classes"]:
        c.update({"clearance": 0.15, "track_width": 0.2, "via_diameter": 0.5, "via_drill": 0.25})
    pro["net_settings"]["netclass_patterns"] = []
    pro["schematic"]["top_level_sheets"] = [{"filename": NAME + ".kicad_sch", "name": NAME, "uuid": ROOT_UUID}]
    pro["schematic"]["used_designators"] = ""
    pro["sheets"] = [[ROOT_UUID, NAME]]
    pro["board"]["design_settings"]["drc_exclusions"] = []
    write(NAME + ".kicad_pro", json.dumps(pro, indent=2) + "\n")


def main():
    spec = importlib.util.spec_from_file_location("cu_pocket_board_parts", PARTS)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    parts = m.PARTS
    syms = symbols()
    write(NAME + ".kicad_sym", G.sym_lib_text(syms))
    write(NAME + ".pretty/USB_C_Receptacle_GCT_USB4120_Vertical_Placeholder.kicad_mod", usb4120_fp())
    write(NAME + ".pretty/WirePads_2x3_Strip_Back.kicad_mod", strip_pads_fp())
    write("sym-lib-table", '(sym_lib_table\n\t(version 7)\n\t(lib (name "%s")(type "KiCad")(uri "${KIPRJMOD}/%s.kicad_sym")(options "")(descr "Every symbol this schematic uses, kept with the project"))\n)\n' % (NAME, NAME))
    write("fp-lib-table", '(fp_lib_table\n\t(version 7)\n\t(lib (name "%s")(type "KiCad")(uri "${KIPRJMOD}/%s.pretty")(options "")(descr "The USB4120 placeholder, drawn for this board"))\n)\n' % (NAME, NAME))
    if not os.path.exists(os.path.join(CAD, NAME + ".kicad_pro")):
        gen_pro()
    sh = G.Sheet(NAME, ROOT_UUID, "A4", "CU USB-C pocket strip - one design, built twice (Y143)", REV, DATE, [
        "Drawn by tools/cu_pocket_sch.py from control-unit/data/cu_pocket_board_parts.py - edit the list, never this sheet.",
        "D-738: the GCT USB4120 alone on a 12 x 7 strip, tilted 30 degrees; six wires to the face board's end. P279.",
        "D-740: the protection, the glow and the soldered lead are on the face board (J3 / J4, J5 / J6 there).",
        "R11: the USB4120's land pattern is a placeholder - confirm on GCT's recommended layout."],
        syms, POWER, "cu-pocket-board")
    sh.layout(parts, GROUPS, FLAGS)
    write(NAME + ".kicad_sch", sh.text_out())
    print("wrote %s.kicad_sch: %d parts" % (NAME, len(parts)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
