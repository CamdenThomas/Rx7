#!/usr/bin/env python3
"""cu_carrier_sch.py - draws the CU carrier's sheet (work row Y99; D-709, D-718, D-719, D-728, D-731).

Owns (R6) nothing in the record. Reads control-unit/data/cu_carrier_parts.py (the circuit: every part, value,
footprint and pin net) and control-unit/cad/cu-carrier/cu-carrier.kicad_sym (the symbols), and writes
cu-carrier.kicad_sch beside them through sheet_gen.py. The part list is drawn from these rows of ../../data/,
and check.py --board cu-carrier holds the sheet to them:
  dcu_channels   teensy_pin, the expander ports, the stages (SN11-SN34)
  panel_ribbon   J4, pin for pin
  cavities       DP-DCU-A 1-24 (J3 the feeds 1-4, J1 5-24) and DP-DCU-B 1-24 (J2), pin n = cavity n
  housings       DP-DCU-A / -B (the inside pin maps, Y98)

    python3 cu_carrier_sch.py          writes the sheet; then kicad-cli sch erc and check.py --board cu-carrier
"""
import importlib.util
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import sheet_gen as G  # noqa: E402

DESIGN = os.path.dirname(TOOLS)
CAD = os.path.join(DESIGN, "control-unit", "cad", "cu-carrier")
PARTS = os.path.join(DESIGN, "control-unit", "data", "cu_carrier_parts.py")
NAME = "cu-carrier"
ROOT_UUID = "9652d84f-b171-4144-b035-f61cf665afb4"        # the rev 0.07 sheet's, kept
REV, DATE = "1.00", "2026-10-19"
POWER = ("GND", "PGND", "+3V3", "+5V", "+5V_SERVO", "+12V_LOGIC", "+12V_CMF", "+12V_C1", "+12V_C2")
FLAGS = ("GND", "PGND", "+12V_C1", "+12V_C2", "+12V_CMF", "+12V_LOGIC", "+5V", "+5V_SERVO", "+3V3", "V12L_RAW")

GROUPS = [
    ("1 Connectors", "The pigtail and the charger lead (D-709, D-719)", [
        "J1 = DP-DCU-A, J2 = DP-DCU-B, pin n = cavity n (Molex Micro-Fit 3.0 43045-2400 right-angle, the pigtail's 43025 plugs).",
        "J1 1-4 are not fitted: DP-DCU-A 1-4, the two 10 A comfort feeds and their returns, land on J3 (Mini-Fit Jr, 16 AWG).",
        "J2 19 / 20, the charger's feed and return, pass straight to J5 - joined to neither GND nor PGND here.",
        "GND (J1 19 and the signal returns on J2) and PGND (J3 2 / 4) never meet on this board (D-382)."]),
    ("2 Logic supply", "Logic 12 V to 5 V (SN24)", [
        "DP-DCU-A 18 (F22, constant) through D1 SL310A, D2 SMBJ33A clamp, the LMR36015-Q1 buck to +5V for the Teensy's VIN; PG to U12 P16."]),
    ("3 Comfort feeds", "The two 10 A comfort feeds (D-719, SN27)", [
        "Feed 1 (+12V_C1, F48): the driver's seat switch U18 and the mirror heat U9. Feed 2 (+12V_C2, F49): the passenger's seat switch U19,",
        "and through D3 (B560C) +12V_CMF - the servo buck U2 and the mirror driver U11 (Y98). Each feed clamped to PGND by an SMBJ33A."]),
    ("4 Servo rail", "The servo rail and the four servo signals (SN15, D-728)", [
        "TPS54560B-Q1 5 V from +12V_CMF; one servo moves at a time (F-017). Teensy 2 / 3 / 4 / 17 through 330 R to DP-DCU-B 1-4."]),
    ("5 Seats", "The seats - two BTS7008-2EPA high-side switches (D-719, SN16; Infineon Rev 1.20, 00-CAR SP-8277)", [
        "OUT0 heat, OUT1 cool: DP-DCU-A 5-8. IN from Teensy 5-8 through RIN 4.7 k with 10 k pull-downs (off through a reset).",
        "DEN / DSEL from U13 P00 / P01 / P06 / P07 through 4.7 k; IS on 1.2 k into U15 AIN0 / AIN1 through 4.7 k, clamped to 3.3 V."]),
    ("6 Mirror heat and windows", "The mirror heat (U9, feed 1) and the window commands (U10, logic 12 V)", [
        "U9 BTT6050 to DP-DCU-A 9; U10 BTT6200-4ESA OUT0-3 to DP-DCU-A 14-17, the coils of K5-K8 (D-680). Both IS now read on U15 AIN2 / AIN3."]),
    ("7 Mirror drive", "The mirror drive - DRV8962-Q1 (SN17, D-360)", [
        "VM on +12V_CMF (comfort feed 2, Y98); OUT1-3 the common, left and right motors, OUT4's low FET the clutch: DP-DCU-A 10-13."]),
    ("8 Teensy", "The Teensy 4.1 on its low-profile kit (D-719)", [
        "Every edge pin 0-41 used once (dcu_channels.teensy_pin, firmware pins.h)."]),
    ("9 CAN", "CAN2 (SN26)", ["TCAN1042HV, unterminated (D-346); STB on U12 P15; DP-DCU-A 20 / 21."]),
    ("10 Expanders and ADC", "The expanders U12 (0x74), U13 (0x75) and the ADC U15 (0x48) on Wire (18 / 19)", [
        "U13: P00 / P01 the seats' DEN, P02 the wake request, P03 the dash stage's STATUS, P04 / P05 the release selects, P06 / P07 the seats' DSEL.",
        "U15 fitted (Y98): AIN0 / AIN1 the seats' sense, AIN2 the mirror heat's, AIN3 the windows'."]),
    ("11 Sensors", "The cabin and outside-air thermistors (SN11, SN12)", ["DP-DCU-B 9 / 10 the cabin NTC, DP-DCU-B 12 the outside air."]),
    ("12 Outputs", "The blower duty, the release selects, the wake request, the dash-light stage", [
        "Blower Teensy 10 to DP-DCU-B 7; releases U13 P04 / P05 into SQ2364EES, gate pull-downs (D-465), DP-DCU-B 13 / 14;",
        "wake U13 P02 to DP-DCU-A 22; the dash lamps' return through U17 BTS3011TE to DP-DCU-B 11 (SN31, D-577)."]),
    ("13 Face ribbon and CUR link", "The face board's ribbon J4 (panel_ribbon) and the CUR's link (DP-DCU-B 15-18, D-693)", [
        "Ribbon 17-20 the screen's DC / CS / MOSI / SCK through 33 R, 25 its reset (SN34); 22 / 24 the face's I2C through 100 R.",
        "The CUR link straight off the carrier: 100 R, 2.2 k pull-ups, U20 P82B715 unpopulated behind two 0 R links; +5V_PNL from F1."]),
]


def load_parts():
    spec = importlib.util.spec_from_file_location("cu_carrier_parts", PARTS)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.PARTS


def main():
    parts = load_parts()
    syms = G.lib_from_file(os.path.join(CAD, NAME + ".kicad_sym"))
    sh = G.Sheet(NAME, ROOT_UUID, "A0", "CU carrier - the Control Unit's main board (Y99)", REV, DATE, [
        "Drawn by tools/cu_carrier_sch.py from control-unit/data/cu_carrier_parts.py - edit the list, never this sheet.",
        "The record wins: dcu_channels, panel_ribbon, cavities DP-DCU-A / -B (Y98); check.py --board cu-carrier holds the sheet to them.",
        "Module pin numbers are the datasheets' (00-design/data/pin_tables.csv). Values marked confirm are proposals (R11).",
        "GND and PGND never meet on this board (D-382). Rev %s: the CU plan's carrier (D-709, D-718, D-719, D-728, D-731)." % REV],
        syms, POWER, "cu-carrier")
    sh.layout(parts, GROUPS, FLAGS)
    with open(os.path.join(CAD, NAME + ".kicad_sch"), "w", encoding="utf-8") as f:
        f.write(sh.text_out())
    print("wrote %s.kicad_sch: %d parts" % (NAME, len(parts)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
