#!/usr/bin/env python3
"""du_carrier_sch.py - draws the DU carrier's sheet (work row Y118; D-724, D-743, D-744, D-745).

Owns (R6) nothing in the record. Reads display-unit/data/du_carrier_parts.py (the circuit: every part, value,
footprint and pin net) and display-unit/cad/du-carrier/du-carrier.kicad_sym (the symbols), and writes
du-carrier.kicad_sch beside them through sheet_gen.py. The part list is drawn from these rows of ../../data/,
and check.py --board du-carrier holds the sheet to them:
  icu_channels   teensy_pin, the stages (IC03-IC26)
  cavities       DP-ICU-B 1-12 (J1) and DP-ICU-C 1-12 (J3), pin n = cavity n
  housings       DP-ICU-B / -C (the inside pin maps, Y117)

    python3 du_carrier_sch.py          writes the sheet; then kicad-cli sch erc and check.py --board du-carrier
"""
import importlib.util
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import sheet_gen as G  # noqa: E402

DESIGN = os.path.dirname(TOOLS)
CAD = os.path.join(DESIGN, "display-unit", "cad", "du-carrier")
PARTS = os.path.join(DESIGN, "display-unit", "data", "du_carrier_parts.py")
NAME = "du-carrier"
ROOT_UUID = "c75d3432-4fb5-46c2-a0c1-15c6416c4dd0"        # the rev 0.07 sheet's, kept
REV, DATE = "1.00", "2026-10-19"
POWER = ("GND", "+3V3", "+5V", "+12V_LOGIC", "+12V_BL", "+12V_BL_SW")
FLAGS = ("GND", "+12V_LOGIC", "+12V_BL", "+5V", "+3V3", "V12L_RAW", "V12BL_RAW", "+12V_BL_SW", "RADIO_5V")   # the last two: a FET's drain

GROUPS = [
    ("1 Connectors", "The pigtail's two plugs and the kit's feed (D-724, D-743)", [
        "J1 = DP-ICU-B, J3 = DP-ICU-C, pin n = cavity n (Molex Micro-Fit 3.0 43045-1212 vertical; the pigtail's 43025 plugs mate from behind).",
        "J1: 1 logic +12 V (O10), 2 the backlight's +12 V (F16), 3 ground, 4 / 5 CAN2, 6 illumination; 7-12 sealing plugs.",
        "J3: 1 fuel, 2 brake, 3 charge, 4 road speed, 5 the phase-2 spare (unread), 6-8 the tell-tales, 9 oil temperature's footprint; 10-12 plugs.",
        "J2: the switched 12 V to the display kit's DC jack (the scaler and its backlight driver), 2.5 A.",
        "J6: 5 V to the HDMI bridge's J3 (P119, ~0.2 A) - the outlet the bridge's sheet asked for (Y118).",
        "J7: the kit's backlight driver's dimming (PWM, Teensy 2) and enable (Teensy 14) - IC26, D-745."]),
    ("2 Logic supply", "Logic 12 V to 5 V (IC12)", [
        "DP-ICU-B 1 (O10) through D23 SL310A, D24 SMBJ33A clamp, the LMR36015-Q1 buck to +5V for the Teensy's VIN; PG to Teensy 37."]),
    ("3 Backlight switch", "The display kit's 12 V, switched (IC13, D-268)", [
        "DP-ICU-B 2 (F16) through Q5 (reverse protection, D-745), D26, the 4 A fuse F1 and Q1 (gate held to 15 V by D27) to J2;",
        "BL_EN (Teensy 36) through Q2. R49 / R50 feed J7, the kit's dimming and enable (IC26)."]),
    ("4 Teensy", "The Teensy 4.1 in its socket (D-259)", [
        "Pins per icu_channels.teensy_pin; 15 spare since D-744. Its own micro-B carries updates to the hub (IC25, D-725)."]),
    ("5 CAN", "CAN2 (IC16)", ["TCAN1042HV, unterminated (D-346); STB on Teensy 32; the choke L1 a DNP footprint behind 0 R links."]),
    ("6 Senders", "The fuel sender and oil temperature's footprint (IC03, IC07)", [
        "J3 / J7 the sender pull-ups from +5V (J3 fitted, J7 not), dividers x0.4, RC and clamps to the ADC."]),
    ("7 Sense inputs", "Charge, brake, the three tell-tales, illumination (IC05, IC06, IC09-IC11, IC14)", [
        "Dividers and BAT54S clamps; the brake line pulled up to 3V3 through R17 (low = warn)."]),
    ("8 Road speed", "Road speed (IC08)", ["R36 into the Schmitt U5 for input capture; J8A pulls the cavity side up (open collector), J8B down - one, never both."]),
    ("9 Display host", "The ME817EV's host header CN8 (IC21)", ["SPI0 single-lane to the BT817 on a 16-way ribbon, 33 R at the source (D-745);",
                                                              "5 V from this board (the ME817EV's JP1 at 2-3)."]),
    ("10 Radio and IMU", "The XIAO ESP32-C3 (IC24) and the IMU (IC23)", [
        "Serial2 to the radio; its 5 V switched by Q3 / Q4 (a power-cycle reset); the IMU on Wire (18 / 19), INT1 on 33."]),
    ("11 Spare input", "The page button's input, a spare (IC22, D-580)", ["Pull-up and debounce kept; the socket SW1 not fitted."]),
]


def load_parts():
    spec = importlib.util.spec_from_file_location("du_carrier_parts", PARTS)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.PARTS


def main():
    parts = load_parts()
    syms = G.lib_from_file(os.path.join(CAD, NAME + ".kicad_sym"))
    sh = G.Sheet(NAME, ROOT_UUID, "A1", "DU carrier - the Display Unit's main board (Y118)", REV, DATE, [
        "Drawn by tools/du_carrier_sch.py from display-unit/data/du_carrier_parts.py - edit the list, never this sheet.",
        "The record wins: icu_channels, cavities DP-ICU-B / -C (Y117); check.py --board du-carrier holds the sheet to them.",
        "Module pin numbers are the datasheets' (00-design/data/pin_tables.csv). Values marked confirm are proposals (R11).",
        "Rev %s: the DU plan's carrier, flat behind the display (D-724, D-743, D-744, D-745)." % REV],
        syms, POWER, "du-carrier")
    sh.layout(parts, GROUPS, FLAGS)
    with open(os.path.join(CAD, NAME + ".kicad_sch"), "w", encoding="utf-8") as f:
        f.write(sh.text_out())
    print("wrote %s.kicad_sch: %d parts" % (NAME, len(parts)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
