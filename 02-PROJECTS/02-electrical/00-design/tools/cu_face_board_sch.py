#!/usr/bin/env python3
"""cu_face_board_sch.py - draws the CU face board's sheet (work row Y99; D-707, D-713, D-718).

Owns (R6) nothing in the record. Reads control-unit/data/cu_face_board_parts.py (the circuit) and writes, in
control-unit/cad/cu-face-board: the symbol library (cu-face-board.kicad_sym - the standard symbols from KiCad's own
libraries and the carrier's, the encoders' and the screen's flex drawn here), the placeholder footprints the part list
names, and cu-face-board.kicad_sch through sheet_gen.py. check.py --board cu-face-board holds the sheet to:
  panel_ribbon   J1 pin for pin, the keys on their rows and columns, the encoders, the screen's lines
  panel_lights   U2's OUT1-OUT36: a lit channel reaches its LED, an unused one is not wired

    python3 cu_face_board_sch.py
"""
import importlib.util
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import sheet_gen as G  # noqa: E402
from cur_board_sch import lib_symbol, pins_of, fmt, uid  # noqa: E402

DESIGN = os.path.dirname(TOOLS)
CAD = os.path.join(DESIGN, "control-unit", "cad", "cu-face-board")
PARTS = os.path.join(DESIGN, "control-unit", "data", "cu_face_board_parts.py")
CARRIER_SYM = os.path.join(DESIGN, "control-unit", "cad", "cu-carrier", "cu-carrier.kicad_sym")
KS = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/"
NAME = "cu-face-board"
ROOT_UUID = "5d8efeb0-479e-4b23-be4d-c354e17a84d9"        # the old sheet's, kept
REV, DATE = "1.00", "2026-10-19"
POWER = ("GND", "+3V3")
FLAGS = ("GND", "+3V3", "+5V_PNL")

GROUPS = [
    ("1 Ribbon", "J1 - the ribbon to the carrier's J4 (panel_ribbon)", [
        "26-way, keyed. 3-8 and 12 the matrix, 9-16 the knobs, 17-20 and 25 the screen, 22 / 24 the lights' I2C, 26 +5V_PNL."]),
    ("2 Keys and rockers", "The keys and the window rockers - twelve APEM TLL62AW, white LEDs behind emerald windows (D-718, D-751, D-752)", [
        "Eight contacts on the matrix, each through a 1N4148W: K on the row, A to the key. A rocker end is two TLL62 in",
        "parallel on one cell; one of the two lights (OUT6-OUT9). The keys' own LEDs on OUT1, 2, 4, 5."]),
    ("3 Knobs", "The knobs - PEC11R centre with push, two PEL12S lit seat knobs (D-713, D-718)", [
        "Commons on GND; the seat knobs' shaft LEDs on OUT17 / OUT18."]),
    ("4 Lights", "U2 IS31FL3236A at 0x3C - the face's lights (panel_lights)", [
        "28 lit channels at 7.6 mA, anodes on +5V_PNL: the ring OUT10-13, the level dots OUT24-35, the pocket glows OUT14 / 15 (LED17 / 18)."]),
    ("5 Screen", "The screen - ER-TFT1.47A1-1 on its 8-contact flex (00-CAR SP-8276)", [
        "VDD 3.3 V; SPI from the ribbon; the backlight (60 mA max) through Q1 and R4 from +5V_PNL, switched by OUT36."]),
    ("6 Pockets", "The USB-C pockets' ends - the strips' wires in, the protection, the leads soldered out (D-738, D-740)", [
        "J3 / J4 the six wires from each socket-only strip; J5 the driver's cable to the stereo, J6 the passenger's lead to",
        "the PD charger. D+ / D- on a TPD2E2U06, VBUS on an SMAJ24A; the driver's CC1 / CC2 joined onto the cable's CC."]),
]


def custom(name, ref, desc, half_w, half_h, pins):
    body = "\n".join(
        '\t\t\t\t(pin passive line (at %s %s %d) (length 2.54) (name "%s" (effects (font (size 1.27 1.27)))) '
        '(number "%s" (effects (font (size 1.27 1.27)))))' % (fmt(x), fmt(y), a, n, num) for x, y, a, n, num in pins)
    return ('''(symbol "%s"
			(pin_names (offset 1.016))
			(exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "%s" (at 0 %s 0) (effects (font (size 1.27 1.27))))
			(property "Value" "%s" (at 0 -%s 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Description" "%s" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "%s_0_1"
				(rectangle (start -%s %s) (end %s -%s) (stroke (width 0.254) (type default)) (fill (type background)))
			)
			(symbol "%s_1_1"
%s
			)
		)''' % (name, ref, fmt(half_h + 1.27), name, fmt(half_h + 1.27), desc, name, fmt(half_w), fmt(half_h),
                fmt(half_w), fmt(half_h), name, body))


def symbols():
    old = G.lib_from_file(os.path.join(CAD, NAME + ".kicad_sym"))
    syms = {}
    for n in ("GND", "+3V3", "D", "LED", "R", "C", "IS31FL3236A"):
        syms[n] = old[n]
    syms["PWR_FLAG"] = lib_symbol(KS + "power.kicad_sym", "PWR_FLAG")
    syms["Conn_01x26_MountingPin"] = lib_symbol(KS + "Connector_Generic_MountingPin.kicad_sym", "Conn_01x26_MountingPin")
    syms["Conn_01x02_MountingPin"] = lib_symbol(KS + "Connector_Generic_MountingPin.kicad_sym", "Conn_01x02_MountingPin")
    syms["SW_Push_LED"] = lib_symbol(KS + "Switch.kicad_sym", "SW_Push_LED")
    syms["Q_PMOS_GSD"] = G.lib_from_file(CARRIER_SYM)["Q_PMOS_GSD"]
    syms["D_TVS_Uni"] = G.lib_from_file(CARRIER_SYM)["D_TVS_Uni"]
    syms["Conn_01x06"] = lib_symbol(KS + "Connector_Generic.kicad_sym", "Conn_01x06")
    syms["TPD2E2U06"] = custom("TPD2E2U06", "U", "TI TPD2E2U06 two-channel ESD clamp, SC-70 (DCK): 1 IO1, 2 IO2, 3 GND (00-CAR S-657)",
                               5.08, 2.54, [(-7.62, 1.27, 0, "IO1", "1"), (-7.62, -1.27, 0, "IO2", "2"), (7.62, 0, 180, "GND", "3")])
    syms["ENCODER_PUSH"] = custom(
        "ENCODER_PUSH", "SW", "Quadrature encoder with push, pads as the PEC11R footprint: 1 A, 2 C (common), 3 B, S1 / S2 the push",
        5.08, 5.08, [(-7.62, 2.54, 0, "A", "1"), (-7.62, 0, 0, "C", "2"), (-7.62, -2.54, 0, "B", "3"),
                     (7.62, 2.54, 180, "S1", "S1"), (7.62, -2.54, 180, "S2", "S2")])
    syms["ENCODER_LED"] = custom(
        "ENCODER_LED", "SW", "Quadrature encoder with a lit shaft (Bourns PEL12S single LED): 1 A, 2 C, 3 B, 4 the LED's +, 5 its -",
        5.08, 5.08, [(-7.62, 2.54, 0, "A", "1"), (-7.62, 0, 0, "C", "2"), (-7.62, -2.54, 0, "B", "3"),
                     (7.62, 2.54, 180, "LED+", "4"), (7.62, -2.54, 180, "LED-", "5")])
    syms["ER-TFT1.47_FPC"] = custom(
        "ER-TFT1.47_FPC", "J", "EastRising ER-TFT1.47A1-1's flex in its ZIF: 1 LEDA, 2 GND, 3 RESET, 4 RS, 5 SDA, 6 SCL, 7 VDD, 8 CS (S-655 p.7), MP the ZIF's tabs",
        7.62, 12.7, [(-10.16, 8.89, 0, "LEDA", "1"), (-10.16, 6.35, 0, "GND", "2"), (-10.16, 3.81, 0, "RESET", "3"),
                     (-10.16, 1.27, 0, "RS", "4"), (-10.16, -1.27, 0, "SDA", "5"), (-10.16, -3.81, 0, "SCL", "6"),
                     (-10.16, -6.35, 0, "VDD", "7"), (-10.16, -8.89, 0, "CS", "8"), (10.16, -8.89, 180, "MP", "MP")])
    return syms


def by_number(syms, parts):
    """A part list may key a pin by its name (U2: 'OUT5', 'GND'): every pin of that name takes the net."""
    for ref, p in parts.items():
        plist = pins_of(syms[p["sym"]])
        nums = {num for num, *_r in plist}
        out = {}
        for k, net in p["nets"].items():
            if k in nums:
                out[k] = net
            else:
                hits = [num for num, name, *_r in plist if name == k]
                if not hits:
                    raise KeyError("%s: no pin numbered or named %s" % (ref, k))
                for num in hits:
                    out[num] = net
        p["nets"] = out


# ------------------------------------------------------------------ footprints (PLACEHOLDERS, R11)
def _pad(name, num, x, y, size, drill, shape="circle"):
    return ('\t(pad "%s" thru_hole %s (at %s %s) (size %s %s) (drill %s) (layers "*.Cu" "*.Mask") (remove_unused_layers no) (uuid "%s"))'
            % (num, shape, fmt(x), fmt(y), fmt(size), fmt(size), fmt(drill), uid("%s.%s.%s.%s" % (name, num, x, y))))


def _footprint(name, descr, body, pads, extra=(), crtyd=None):
    w, h = body
    cw, ch = crtyd if crtyd else (w + 1.0, h + 1.0)
    lines = [
        '(footprint "%s"\n\t(version 20260206)\n\t(generator "rx7-y99")\n\t(layer "F.Cu")\n\t(descr "%s")\n\t(tags "placeholder confirm")' % (name, descr),
        '\t(property "Reference" "REF**" (at 0 -%s 0) (layer "F.Fab") (uuid "%s") (effects (font (size 0.8 0.8) (thickness 0.12))))' % (fmt(h / 2 + 1.2), uid(name + "r")),
        '\t(property "Value" "%s" (at 0 %s 0) (layer "F.Fab") (uuid "%s") (effects (font (size 0.8 0.8) (thickness 0.12))))' % (name, fmt(h / 2 + 1.2), uid(name + "v")),
        '\t(property "Datasheet" "" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "%s") (effects (font (size 1 1) (thickness 0.15))))' % uid(name + "d"),
        '\t(property "Description" "PLACEHOLDER - confirm" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "%s") (effects (font (size 1 1) (thickness 0.15))))' % uid(name + "ds"),
        '\t(attr through_hole)',
        '\t(fp_rect (start -%s -%s) (end %s %s) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab") (uuid "%s"))' % (fmt(w / 2), fmt(h / 2), fmt(w / 2), fmt(h / 2), uid(name + "fab")),
        '\t(fp_rect (start -%s -%s) (end %s %s) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid "%s"))' % (fmt(cw / 2), fmt(ch / 2), fmt(cw / 2), fmt(ch / 2), uid(name + "cy")),
    ]
    lines += list(extra) + pads + [")\n"]
    return "\n".join(lines)


def key_fp():
    n = "SW_APEM_TLL62_LED_Placeholder"
    pads = [_pad(n, "1", -3.25, -2.25, 1.6, 1.0), _pad(n, "1", 3.25, -2.25, 1.6, 1.0),
            _pad(n, "2", -3.25, 2.25, 1.6, 1.0), _pad(n, "2", 3.25, 2.25, 1.6, 1.0),
            _pad(n, "3", 0.0, 2.5, 1.3, 0.8), _pad(n, "4", 0.0, -2.5, 1.3, 0.8)]
    model = '\t(model "${RX7_MODELS}/rx7-drawn/apem-tll62-led.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'
    return _footprint(n, "APEM TLL62AW, the white-LED A spec (D-752), illuminated 6 x 6 tact (P272, 00-CAR SP-8273, S-649): body 6.1 "
                      "square, 7.0 tall with the stem; switch pins on 6.5 x 4.5 (1 the pair at -y, 2 at +y), the LED's two 0.80 leads "
                      "on the centre line 5.0 apart as APEM's drawing (3 K at +y, 4 A at -y - the cathode's red mark confirm on the "
                      "part; Y113 moved them from beside the stem). Origin = the stem's axis", (6.1, 6.1), pads + [model])


def pel12s_fp():
    n = "RotaryEncoder_Bourns_PEL12S-4xxxG_Placeholder"
    pads = [_pad(n, "1", -2.5, 7.5, 1.8, 1.1), _pad(n, "2", 0, 7.5, 1.8, 1.1), _pad(n, "3", 2.5, 7.5, 1.8, 1.1),
            _pad(n, "4", -2.5, -7.0, 1.8, 1.1), _pad(n, "5", 2.5, -7.0, 1.8, 1.1),
            ('\t(pad "" np_thru_hole oval (at -6.6 0) (size 1.8 2.6) (drill oval 1.8 2.6) (layers "*.Cu" "*.Mask") (uuid "%s"))' % uid(n + "mh1")),
            ('\t(pad "" np_thru_hole oval (at 6.6 0) (size 1.8 2.6) (drill oval 1.8 2.6) (layers "*.Cu" "*.Mask") (uuid "%s"))' % uid(n + "mh2"))]
    return _footprint(n, "PLACEHOLDER - confirm. Bourns PEL12S-4xxxG (P270, 00-CAR SP-8271 / S-656): 13.2 x 12.4 body, the "
                      "insulated lit shaft on the origin with its M9 x 0.75 bushing; five 1.1 holes - 1 A, 2 C, 3 B on 2.5 below "
                      "the shaft, 4 the LED's +, 5 its - above it - and the two body tabs' slots at the sides: the pattern of the "
                      "PEC11R's KiCad footprint (the same 12 mm Bourns body, rear-facing pins), not the PEL12S's land pattern, "
                      "which was not read. No 3D model", (13.2, 12.4), pads, crtyd=(15.4, 17.2))


def wire_pads_fp():
    """Six SMD pads on 1.27 for wires soldered straight to the board (D-738, D-740): 0.8 x 1.8, a row along y."""
    n = "WirePads_1x06_P1.27_SMD"
    pads = ['\t(pad "%d" smd roundrect (at 0 %s) (size 1.8 0.8) (layers "F.Cu" "F.Mask") (roundrect_rratio 0.25) (uuid "%s"))'
            % (i + 1, fmt(-3.175 + 1.27 * i), uid("%s.%d" % (n, i))) for i in range(6)]
    lines = [
        '(footprint "%s"\n\t(version 20260206)\n\t(generator "rx7-y143")\n\t(layer "F.Cu")' % n,
        '\t(descr "Six SMD pads, 0.8 x 1.8 on 1.27, for 28 AWG wires soldered on (the USB-C pockets, D-738 / D-740). Pin 1 at -y")',
        '\t(tags "wire pads solder")',
        '\t(property "Reference" "REF**" (at -1.8 -4.4 0) (layer "F.Fab") (uuid "%s") (effects (font (size 0.6 0.6) (thickness 0.1))))' % uid(n + "r"),
        '\t(property "Value" "%s" (at 0 4.6 0) (layer "F.Fab") (uuid "%s") (effects (font (size 0.6 0.6) (thickness 0.1))))' % (n, uid(n + "v")),
        '\t(attr smd)',
        '\t(fp_rect (start -1.15 -4.0) (end 1.15 4.0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid "%s"))' % uid(n + "cy"),
        '\t(fp_circle (center -1.4 -3.175) (end -1.25 -3.175) (stroke (width 0.1) (type solid)) (fill yes) (layer "F.Fab") (uuid "%s"))' % uid(n + "p1"),
    ] + pads + [")\n"]
    return "\n".join(lines)


def main():
    spec = importlib.util.spec_from_file_location("cu_face_board_parts", PARTS)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    parts = m.PARTS
    syms = symbols()
    by_number(syms, parts)
    with open(os.path.join(CAD, NAME + ".kicad_sym"), "w", encoding="utf-8") as f:
        f.write(G.sym_lib_text(syms))
    for fname, text in (("SW_APEM_TLL62_LED_Placeholder", key_fp()), ("RotaryEncoder_Bourns_PEL12S-4xxxG_Placeholder", pel12s_fp()),
                        ("WirePads_1x06_P1.27_SMD", wire_pads_fp())):
        with open(os.path.join(CAD, NAME + ".pretty", fname + ".kicad_mod"), "w", encoding="utf-8") as f:
            f.write(text)
    sh = G.Sheet(NAME, ROOT_UUID, "A1", "CU face board - the keys, knobs, lights and screen behind the face (Y99)", REV, DATE, [
        "Drawn by tools/cu_face_board_sch.py from control-unit/data/cu_face_board_parts.py - edit the list, never this sheet.",
        "The record wins: panel_ribbon (J1), panel_lights (U2), dcu_channels SN19 / SN20 / SN34; check.py --board cu-face-board.",
        "The makers' figures: 00-CAR SP-8271 to SP-8276. Footprints marked PLACEHOLDER confirm on the makers' drawings (R11).",
        "Rev %s: the CU plan's face (D-707, D-713, D-718) - the plate header J3, the thumbstick and the toggles gone." % REV],
        syms, POWER, "cu-face-board")
    sh.layout(parts, GROUPS, FLAGS)
    with open(os.path.join(CAD, NAME + ".kicad_sch"), "w", encoding="utf-8") as f:
        f.write(sh.text_out())
    print("wrote %s.kicad_sch: %d parts" % (NAME, len(parts)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
