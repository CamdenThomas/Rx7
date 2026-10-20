"""The CUR board's parts - every part, value, footprint and pin net of cur-board.kicad_sch (Y109; sheet rev 2.00).

The ONE place the CUR board's circuit lives: tools/cur_board_sch.py draws the sheet from it. Drawn from the record
(02-electrical), read here at import so the sheet cannot drift from it:
  cur_io     U1's light channels and U2's inputs, row for row (D-753)
  cavities   DP-CUR 1-9 - J1, the pigtail's pads, pad n = cavity n (D-604, D-721)
and the parts rounds of D-722 / D-752: P204 / P226 the E-Switch TL2230s, P199 the APEM TLL62AW keys and the
IS31FL3218, P156 the ALPS SKRHABE010, P250 the PCA9555PW and AP2112K-3.3, P274 the Kingbright 0603s, P219 the screen
knob's encoder (D-759: the ALPS EC09E1524417). The makers' figures are
00-CAR's SP-8284 to SP-8292 and SP-8273 / S-649.

Each row: ref -> symbol (cur-board.kicad_sym), value, footprint, {pin number: net, None = no connection}, note,
dnp, datasheet, group.
"""
import csv
import os

DATA = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "data"))

FP_LED = "LED_SMD:LED_0603_1608Metric"
FP_R = "Resistor_SMD:R_0603_1608Metric"
FP_C = "Capacitor_SMD:C_0603_1608Metric"
FP_C0805 = "Capacitor_SMD:C_0805_2012Metric"
FP_WINK = "cur-board:SW_E-Switch_TL2230_DPDT"
FP_KEY = "cur-board:SW_APEM_TLL62_LED"
FP_STICK = "cur-board:SW_ALPS_SKRHABE010"
FP_ENC = "cur-board:RotaryEncoder_Alps_EC09E-Switch_Vertical"
FP_PIG = "cur-board:Pigtail_SolderPads_1x09_P2.54mm"
DS_TL2230 = "https://configured-product-images.s3.amazonaws.com/Datasheets/TL2230.pdf"
DS_TLL = "https://www.farnell.com/datasheets/33725.pdf"
DS_SKRH = "https://tech.alpsalpine.com/e/products/detail/SKRHABE010/"
DS_EC09E = "https://tech.alpsalpine.com/cms.media/product_catalog_ec_01_ec09e_en_e963c12f14.pdf"
DS_3218 = "https://www.lumissil.com/assets/pdf/core/IS31FL3218_DS.pdf"
DS_9555 = "https://www.ti.com/lit/ds/symlink/pca9555.pdf"
DS_2112 = "https://www.diodes.com/assets/Datasheets/AP2112.pdf"
DS_LZG = "https://www.kingbrightusa.com/images/catalog/SPEC/APT1608LZGCK.pdf"
DS_SUR = "https://www.kingbrightusa.com/images/catalog/SPEC/APT1608SURCK.pdf"


def _rows(name):
    with open(os.path.join(DATA, name + ".csv"), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


IO = {r["id"]: r for r in _rows("cur_io")}
CAV = {int(r["cav"]): r for r in _rows("cavities") if r["housing"] == "DP-CUR"}

PARTS = {}


def add(ref, sym, value, fp, nets, note="", group="", dnp=False, ds=""):
    assert ref not in PARTS, ref
    PARTS[ref] = dict(sym=sym, value=value, fp=fp, nets=nets, note=note, dnp=dnp, ds=ds, group=group)


# ---- J1, the pigtail's nine pads: pad n = DP-CUR n (the net is the first word of the cavity's circuit)
J1 = {}
for n in range(1, 10):
    first = CAV[n]["circuit"].split(" ")[0]
    J1[str(n)] = first if first in ("PNL_SDA", "PNL_SCL", "GND", "+5V_PNL") else None
J1.update({"5": "WINK_L_NC", "6": "WINK_R_NC", "7": "WINK_REQ", "8": "WINK_COM", "9": "HAZ_LADDER"})
add("J1", "Conn_01x09", "pigtail pads 1x9 - DP-CUR 1-9", FP_PIG, J1,
    "the CUR's sealed pigtail (P200, D-615, D-721): nine 20 AWG conductors soldered into these plated holes from the "
    "back, out through the rear cover's grommet, about 150 mm to the DT04-12P (P249); pad n = DP-CUR n", "1 Pigtail")
add("U4", "TPD2E2U06", "TPD2E2U06DCKR", "Package_TO_SOT_SMD:SOT-323_SC-70", {"1": "PNL_SDA", "2": "PNL_SCL", "3": "GND"},
    "the I2C link's ESD clamp at J1 - the bus runs about a metre of harness from the CU (Y109); the CU's own part (P279, 00-CAR S-657)",
    "1 Pigtail")
add("U5", "TPD2E2U06", "TPD2E2U06DCKR", "Package_TO_SOT_SMD:SOT-323_SC-70", {"1": "+5V_PNL", "2": "+5V_PNL", "3": "GND"},
    "+5V_PNL's ESD clamp at J1, both channels on the rail (5.5 V working)", "1 Pigtail")
add("C6", "C", "10uF 16V X7R", FP_C0805, {"1": "+5V_PNL", "2": "GND"},
    "+5V_PNL's bulk at the pigtail: the lights' PWM current at the end of a metre of 20 AWG", "1 Pigtail")

# ---- the winks (D-499, D-722): E-Switch TL2230OAF140, DPDT momentary. Pole A: 1 NC to K1 / K2's input, 2 the common,
# 3 NO to A8 through its ladder resistor. Pole B (4-6) is left open: its common cannot be the board's GND (D-753).
for side, ref, rref, ohms in (("L", "SW3", "R3", "18k"), ("R", "SW4", "R4", "33k")):
    name = "left" if side == "L" else "right"
    add(ref, "SW_Push_DPDT", "wink - %s (P204)" % name, FP_WINK,
        {"1": "WINK_%s_NC" % side, "2": "WINK_COM", "3": "WINK_%s_NO" % side, "4": None, "5": None, "6": None},
        "E-Switch TL2230OAF140 under the wink's 11.1 x 7.9 lit cap (00-CAR SP-8284): pins 1 NC, 2 common, 3 NO; the "
        "second pole (4-6) open; 100 mA 30 V DC - the NC pole switches K%d's coil transistor in the Fuse & Relay Box, a signal (D-758)" % (2 if side == "L" else 1),
        "2 Winks and hazard", ds=DS_TL2230)
    add(rref, "R", ohms, FP_R, {"1": "WINK_%s_NO" % side, "2": "WINK_REQ"},
        "the wink %s ladder resistor (DV24, DP-CUR 7, D-499) - 1 %%" % name, "2 Winks and hazard")
# the hazard (D-586, D-722): TL2230EEF140, DPDT latching; pole A's NO (3) to the 4.7 k, its common (2) to the commons
add("SW5", "SW_Push_DPDT", "hazard - latching (P226)", FP_WINK + "_Hazard",
    {"1": None, "2": "WINK_COM", "3": "HAZ_SW", "4": None, "5": None, "6": None},
    "E-Switch TL2230EEF140 under the hazard's 23.8 x 7.9 red-triangle cap (SP-8284): pole A's NO closes while latched; "
    "pole B open", "2 Winks and hazard", ds=DS_TL2230)
add("R5", "R", "4.7k", FP_R, {"1": "HAZ_LADDER", "2": "HAZ_SW"},
    "the hazard's ladder resistor (DV21, D-368, D-586): HAZARD on A8 while latched - 1 %", "2 Winks and hazard")
add("R6", "R", "47k", FP_R, {"1": "HAZ_LADDER", "2": "WINK_COM"},
    "the hazard's 47 k baseline (D-368): the PMU reads the wire present with the button out - 1 %", "2 Winks and hazard")

# ---- the keys and the controls, read by U2 (each closes to GND)
for ref, io_led, io_in, what in (("SW1", "U1 OUT3", "U2 IO0_4", "hatch"), ("SW2", "U1 OUT4", "U2 IO0_5", "fuel door")):
    add(ref, "SW_Push_LED", "key - %s (P199)" % what, FP_KEY,
        {"1": IO[io_in]["net"], "2": "GND", "3": IO[io_led]["net"], "4": "+5V_PNL"},
        "APEM TLL62AW, a 6 x 6 tact with its white LED (spec A) behind the cap's emerald window (D-722, D-752; 00-CAR "
        "SP-8273, S-649): 1 / 2 the switch, 3 K / 4 A the LED on %s - which lead is the cathode (its red mark) confirm on the part" % io_led,
        "3 Keys and controls", ds=DS_TLL)


def _io(net):
    hits = [r for r in IO.values() if r["net"] == net]
    assert len(hits) == 1, net
    return hits[0]["net"]


# the SKRH's A-D with the part turned 45 degrees clockwise seen from the front: a (top-left) up, b right, c left, d down
add("SW6", "SW_SKRH", "mirror control - 4 way + push (P156)", FP_STICK,
    {"1": _io("MIR_UP"), "2": _io("MIR_PUSH"), "3": _io("MIR_LEFT"), "4": _io("MIR_RIGHT"), "5": "GND", "6": _io("MIR_DOWN")},
    "ALPS SKRHABE010 (00-CAR SP-8285): 1 A, 2 centre, 3 C, 4 B, 5 common, 6 D; its directions lie on its diagonals, so it "
    "sits turned 45 degrees clockwise seen from the front (KiCad -45) and A is up, B right, C left, D down - confirm on the bench",
    "3 Keys and controls", ds=DS_SKRH)
add("ENC1", "RotaryEncoder_Switch", "screen knob - encoder with push (P219)", FP_ENC,
    {"A": _io("KNOB_A"), "C": "GND", "B": _io("KNOB_B"), "S1": _io("KNOB_PUSH"), "S2": "GND"},
    "ALPS EC09E1524417 (D-759; 00-CAR SP-8293): 30 clicks, 15 pulses - two steps a click; A, B, C the common, S1 / S2 its "
    "push's D / E; its four frame tabs soldered, the knob on its 20 mm shaft through the face", "3 Keys and controls", ds=DS_EC09E)

# ---- the lights: U1 IS31FL3218 at 0x54 (cur_io U1), anodes on +5V_PNL, R_EXT 10 k = 7.6 mA a channel
U1 = {"5": "PNL_SDA", "6": "PNL_SCL", "24": "LED_SDB", "2": "LED_REXT", "3": "+5V_PNL", "4": "GND", "25": "GND"}
for n in range(1, 19):
    U1["OUT%d" % n] = IO["U1 OUT%d" % n]["net"] or None
add("U1", "IS31FL3218-QF", "IS31FL3218-QFLS2-TR", "Package_DFN_QFN:QFN-24-1EP_4x4mm_P0.5mm_EP2.6x2.6mm", U1,
    "the CUR's LED driver (P199, 00-CAR SP-8290): fixed address 0x54, VCC on +5V_PNL; the channels are cur_io's", "4 Lights",
    ds=DS_3218)
add("C1", "C", "1uF", FP_C, {"1": "+5V_PNL", "2": "GND"}, "U1's VCC - X7R 10 V", "4 Lights")
add("C2", "C", "100nF", FP_C, {"1": "+5V_PNL", "2": "GND"}, "U1's VCC - X7R", "4 Lights")
add("R1", "R", "10k", FP_R, {"1": "LED_REXT", "2": "GND"},
    "R_EXT: 7.6 mA a channel, the face board's current (SP-8290) - 1 %", "4 Lights")
add("R2", "R", "100k", FP_R, {"1": "+5V_PNL", "2": "LED_SDB"}, "holds SDB high: on and blank until written", "4 Lights")
for io_id, ref, part, ds in (("U1 OUT1", "LED1", "APT1608LZGCK", DS_LZG), ("U1 OUT2", "LED2", "APT1608LZGCK", DS_LZG),
                             ("U1 OUT13", "LED5", "APT1608LZGCK", DS_LZG), ("U1 OUT6", "LED6", "APT1608SURCK", DS_SUR),
                             ("U1 OUT14", "LED7", "APT1608LZGCK", DS_LZG)):
    r = IO[io_id]
    assert r["ref"] == ref, (io_id, r["ref"], ref)
    add(ref, "LED", "%s - %s" % (part, r["serves"]), FP_LED, {"1": r["net"], "2": "+5V_PNL"},
        "Kingbright %s (P274, D-722, D-752) on %s" % (part, io_id), "4 Lights", ds=ds)

# ---- the expander: U2 PCA9555PW at 0x20 on +3V3 from U3 (cur_io U2)
U2 = {"1": None, "2": "GND", "3": "GND", "21": "GND", "12": "GND", "24": "+3V3", "22": "PNL_SCL", "23": "PNL_SDA"}
for r in IO.values():
    if r["chip"] == "U2":
        U2[r["pin"]] = r["net"] or None
add("U2", "PCA9555PW", "PCA9555PW", "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm", U2,
    "the I/O expander (P250, 00-CAR SP-8291): 0x20 (A0-A2 low), its own 100 k pull-ups, VDD 3.3 V so its inputs read "
    "the CU's 3.3 V bus; INT not wired - the CU polls it (Y80); the pins are cur_io's", "5 Expander", ds=DS_9555)
add("C3", "C", "100nF", FP_C, {"1": "+3V3", "2": "GND"}, "U2's VDD - X7R", "5 Expander")
add("U3", "AP2112K-3.3", "AP2112K-3.3TRG1", "Package_TO_SOT_SMD:SOT-23-5", {"1": "+5V_PNL", "2": "GND", "3": "+5V_PNL", "4": None, "5": "+3V3"},
    "Diodes AP2112K-3.3, SOT25 (00-CAR SP-8292): 600 mA, 1 uF in and out; the expander takes under 1 mA", "5 Expander", ds=DS_2112)
add("C4", "C", "1uF", FP_C, {"1": "+5V_PNL", "2": "GND"}, "U3's input - X7R 10 V", "5 Expander")
add("C5", "C", "1uF", FP_C, {"1": "+3V3", "2": "GND"}, "U3's output - X7R 10 V", "5 Expander")
