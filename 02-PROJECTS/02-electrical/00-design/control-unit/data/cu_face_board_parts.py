"""The CU face board's parts - every part, value, footprint and pin net of cu-face-board.kicad_sch (Y99; sheet rev 1.00).

The ONE place the face board's circuit lives: tools/cu_face_board_sch.py draws the sheet from it. Drawn from the record
(02-electrical): panel_ribbon (J1, pin for pin), dcu_channels SN19 / SN20 / SN34, panel_lights (U2's OUT1-OUT36), and
the parts round of D-718 (P192 the driver and the 0603s, P201 the screen, P270 / P271 the encoders, P272 the twelve
keys). The makers' figures are 00-CAR's: SP-8271 / S-656 the PEL12S, SP-8272 the PEC11R, SP-8273 / S-649 the TLL62 (its white LED the A spec, TLL62AW - D-752),
SP-8276 / S-655 the ER-TFT1.47A1-1. Footprints marked PLACEHOLDER are drawn from those figures where the maker's land
pattern was not read - confirm before the board is ordered (Y102, R11).

Each row: ref -> symbol (cu-face-board.kicad_sym), value, footprint, {pin number: net, None = no connection}, note,
dnp, datasheet, group.
"""

FP_LED = "LED_SMD:LED_0603_1608Metric"
FP_R = "Resistor_SMD:R_0603_1608Metric"
FP_C = "Capacitor_SMD:C_0603_1608Metric"
FP_KEY = "cu-face-board:SW_APEM_TLL62_LED_Placeholder"
FP_PEL = "cu-face-board:RotaryEncoder_Bourns_PEL12S-4xxxG_Placeholder"
FP_PEC = "cu-face-board:RotaryEncoder_Bourns_Vertical_PEC11R-4xxxF-Sxxxx"
DS_KEY = "https://www.farnell.com/datasheets/33725.pdf"
DS_PEL = "https://www.bourns.com/docs/Product-Datasheets/PEL12S.pdf"
DS_PEC = "https://www.farnell.com/datasheets/3449647.pdf"
DS_LCD = "https://www.buydisplay.com/download/manual/ER-TFT1.47A1-1_Datasheet.pdf"
DS_3236 = "https://www.lumissil.com/assets/pdf/core/IS31FL3236A_DS.pdf"

PARTS = {}


def add(ref, sym, value, fp, nets, note="", group="", dnp=False, ds=""):
    assert ref not in PARTS, ref
    PARTS[ref] = dict(sym=sym, value=value, fp=fp, nets=nets, note=note, dnp=dnp, ds=ds, group=group)


# ---- J1, the ribbon to the carrier's J4 (panel_ribbon, pin for pin)
RIBBON = {"1": "+3V3", "2": "GND", "3": "ROW1", "4": "ROW2", "5": "ROW3", "6": "COL1", "7": "COL2", "8": "COL3",
          "9": "ENC_CENTRE_A", "10": "ENC_CENTRE_B", "11": "ENC_CENTRE_PUSH", "12": "ROW4", "13": "ENC_SEAT_DRV_A",
          "14": "ENC_SEAT_DRV_B", "15": "ENC_SEAT_PASS_A", "16": "ENC_SEAT_PASS_B", "17": "SCR_DC", "18": "SCR_CS",
          "19": "SCR_MOSI", "20": "SCR_SCK", "21": "GND", "22": "PNL_SDA", "23": "GND", "24": "PNL_SCL", "25": "SCR_RST",
          "26": "+5V_PNL"}
RIBBON["MP"] = "GND"
add("J1", "Conn_01x26_MountingPin", "face ribbon 26-way 0.5 mm FFC - Hirose FH12-26S-0.5SH", "%s" % "Connector_FFC-FPC:Hirose_FH12-26S-0.5SH_1x26-1MP_P0.50mm_Horizontal", RIBBON,
    "the 26-way flat-flex to the carrier's J4 (panel_ribbon, pin for pin): a 2.54 IDC header (40 long, through-hole) "
    "cannot stand behind the 19.4 board's controls - block 02.31 (Y102)", "1 Ribbon")

# ---- the keys and the window rockers: twelve APEM TLL62AW (P272, D-718, D-752), each a 6 x 6 tact with a white LED in its stem.
# (ref, the key's name as panel_ribbon writes it, diode, row, column, its LED's channel or None)
KEYS = [("SW1", "rear defog", "D1", "ROW1", "COL1", 1),
        ("SW2", "fan mode", "D2", "ROW2", "COL1", 4),
        ("SW3", "recirculate", "D3", "ROW2", "COL2", 5),
        ("SW4", "mirror defog", "D8", "ROW4", "COL1", 2),
        ("SW5", "window DRV up", "D4", "ROW2", "COL3", 6), ("SW6", "window DRV up", "D4", "ROW2", "COL3", None),
        ("SW7", "window DRV down", "D5", "ROW3", "COL1", 7), ("SW8", "window DRV down", "D5", "ROW3", "COL1", None),
        ("SW9", "window PASS up", "D6", "ROW3", "COL2", 8), ("SW10", "window PASS up", "D6", "ROW3", "COL2", None),
        ("SW11", "window PASS down", "D7", "ROW3", "COL3", 9), ("SW12", "window PASS down", "D7", "ROW3", "COL3", None)]
for ref, name, d, row, col, ch in KEYS:
    pair = name.startswith("window")
    add(ref, "SW_Push_LED", "key - %s" % name, FP_KEY,
        {"1": "K_" + d, "2": col, "3": "LED_OUT%d" % ch if ch else None, "4": "+5V_PNL" if ch else None},
        "APEM TLL62AW (P272, D-752): 6.1 x 6.1, 7.0 tall with the stem, 160 gf, white LED in the stem behind the cap's emerald window (SP-8273)%s; the land "
        "pattern a PLACEHOLDER - confirm on APEM's drawing" % (
            (" - one of the two under the rocker's %s end, contacts in parallel%s" % (name.split()[-1], "; its LED lit (OUT%d)" % ch if ch else "; its LED not wired"))
            if pair else "; its LED on OUT%d" % ch),
        "2 Keys and rockers", ds=DS_KEY)
for d, row in (("D1", "ROW1"), ("D2", "ROW2"), ("D3", "ROW2"), ("D4", "ROW2"), ("D5", "ROW3"), ("D6", "ROW3"), ("D7", "ROW3"),
               ("D8", "ROW4")):
    add(d, "D", "1N4148W", "Diode_SMD:D_SOD-123", {"1": row, "2": "K_" + d},
        "the matrix diode: K on the row, A to the key - no ghosting with any combination (P155)", "2 Keys and rockers")

# ---- the knobs (P270 / P271, D-713, D-718)
add("SW13", "ENCODER_PUSH", "encoder - centre", FP_PEC,
    {"1": "ENC_CENTRE_A", "2": "GND", "3": "ENC_CENTRE_B", "S1": "ENC_CENTRE_PUSH", "S2": "GND"},
    "Bourns PEC11R-4225F-S0024 (P271): 24 detents, push, 25 mm flatted metal shaft, M7 x 0.75 bushing (SP-8272); its ring "
    "lit by LED1-LED4", "3 Knobs", ds=DS_PEC)
for ref, side, ch in (("SW14", "driver seat", 17), ("SW15", "passenger seat", 18)):
    tag = "DRV" if side.startswith("driver") else "PASS"
    add(ref, "ENCODER_LED", "encoder - %s" % side, FP_PEL,
        {"1": "ENC_SEAT_%s_A" % tag, "2": "GND", "3": "ENC_SEAT_%s_B" % tag, "4": "+5V_PNL", "5": "LED_OUT%d" % ch},
        "Bourns PEL12S-4225G-N2024 (P270): 24 detents, no push, insulated flatted shaft lit green from inside (Vf 2.0, "
        "25 mA max), M9 x 0.75 bushing (SP-8271, S-656); the LED on OUT%d; the land pattern a PLACEHOLDER from KiCad's "
        "PEL12D - confirm on Bourns' drawing" % ch, "3 Knobs", ds=DS_PEL)

# ---- the lights: U2 IS31FL3236A at 0x3C (P192), its channels as panel_lights
U2 = {"VCC": "+5V_PNL", "SDA": "PNL_SDA", "SCL": "PNL_SCL", "AD": "GND", "SDB": "LED_SDB", "R_EXT": "LED_REXT",
      "GND": "GND", "PAD": "GND"}
LIT = {1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18} | set(range(24, 36)) | {36}
for n in range(1, 37):
    U2["OUT%d" % n] = ("LED_OUT%d" % n) if n in LIT else None
add("U2", "IS31FL3236A", "IS31FL3236A-TQLS4", "Package_QFP:TQFP-48-1EP_7x7mm_P0.5mm_EP4.11x4.11mm", U2,
    "Lumissil IS31FL3236A (P192): 36 constant-current sinks, 7.6 mA each on R1, I2C 0x3C (AD to GND); every channel as "
    "panel_lights - 28 lit, OUT36 the backlight's switch", "4 Lights", ds=DS_3236)
add("C1", "C", "10uF 16V X7R", "Capacitor_SMD:C_0805_2012Metric", {"1": "+5V_PNL", "2": "GND"}, "at J1 pin 26, for the lights' PWM current", "4 Lights")
add("C2", "C", "1uF", FP_C, {"1": "+5V_PNL", "2": "GND"}, "at U2 VCC", "4 Lights")
add("C3", "C", "100nF", FP_C, {"1": "+5V_PNL", "2": "GND"}, "at U2 VCC", "4 Lights")
add("R1", "R", "10k 1%", FP_R, {"1": "LED_REXT", "2": "GND"}, "R_EXT: 7.6 mA a channel", "4 Lights")
add("R2", "R", "100k", FP_R, {"1": "+5V_PNL", "2": "LED_SDB"}, "SDB held high: on and blank until written", "4 Lights")
RING = [("LED1", 10, "upper right"), ("LED2", 11, "lower right"), ("LED3", 12, "lower left"), ("LED4", 13, "upper left")]
for ref, ch, where in RING:
    add(ref, "LED", "APT1608LZGCK - ring %s (OUT%d)" % (where, ch), FP_LED, {"1": "LED_OUT%d" % ch, "2": "+5V_PNL"},
        "Kingbright APT1608SGC 568 nm (D-718) round the centre knob, %s on the diagonal (Y102: the encoder's pins above "
        "and below, its tabs at the sides); a printed ring carries the light to the knob's 1.2 mm ring" % where, "4 Lights")
DOTS = ["cool 3", "cool 2", "cool 1", "heat 1", "heat 2", "heat 3"]
for i in range(12):
    seat = "driver" if i < 6 else "passenger"
    ch = 24 + i
    add("LED%d" % (5 + i), "LED", "APT1608LZGCK - %s %s (OUT%d)" % (seat, DOTS[i % 6], ch), FP_LED,
        {"1": "LED_OUT%d" % ch, "2": "+5V_PNL"},
        "under the %s seat knob's 1.4 mm level dot, %s (panel_lights OUT%d)" % (seat, DOTS[i % 6], ch), "4 Lights")
# ---- the USB-C pockets' ends (D-738, D-740): each pocket's socket is alone on a strip in front of the board; its six
# wires land on J3 / J4 at the board's end, the protection is here, and the lead is soldered on J5 / J6 behind
FP_WIRE6 = "cu-face-board:WirePads_1x06_P1.27_SMD"
for side, s_, n, ch, strip, lead, u, d, c, led in (
        ("driver", "D", "USBD", 14, "J3", "J5", "U3", "D9", "C7", "LED17"),
        ("passenger", "P", "USBP", 15, "J4", "J6", "U4", "D10", "C8", "LED18")):
    cc1, cc2 = ("%s_CC" % n, "%s_CC" % n) if s_ == "D" else ("%s_CC1" % n, "%s_CC2" % n)
    add(strip, "Conn_01x06", "%s pocket strip - six wires" % side, FP_WIRE6,
        {"1": n + "_VBUS", "2": "GND", "3": cc1, "4": cc2, "5": n + "_DP", "6": n + "_DN"},
        "the %s pocket's socket-only strip (P279, D-738): six 28 AWG wires from its back pads - 1 VBUS, 2 GND, 3 CC1, "
        "4 CC2, 5 D+, 6 D-%s" % (side, "; CC1 and CC2 joined here onto the lead's one CC wire, as a passive extension "
                                 "does (a 5 A e-marked phone cable may not start - CK31)" if s_ == "D" else ""), "6 Pockets")
    lead_nets = ({"1": n + "_VBUS", "2": "GND", "3": n + "_CC", "4": n + "_DP", "5": n + "_DN", "6": "GND"} if s_ == "D" else
                 {"1": n + "_VBUS", "2": "GND", "3": n + "_CC1", "4": n + "_CC2", "5": n + "_DP", "6": n + "_DN"})
    add(lead, "Conn_01x06", "%s pocket lead - soldered" % side, FP_WIRE6, lead_nets,
        ("the driver's USB-C cable to the stereo's rear port (P267), cut and soldered (D-740): 1 VBUS, 2 GND, 3 CC, "
         "4 D+, 5 D- (the pair twisted to within 10 mm), 6 the shield and drain" if s_ == "D" else
         "the passenger's lead to the PD charger module's output (P268), soldered (D-740): 1 VBUS, 2 GND, 3 CC1, 4 CC2, "
         "5 D+, 6 D- (the module reads D+ / D- for its legacy modes)"), "6 Pockets")
    add(u, "TPD2E2U06", "TPD2E2U06DCKR", "Package_TO_SOT_SMD:SOT-323_SC-70", {"1": n + "_DP", "2": n + "_DN", "3": "GND"},
        "the %s pocket's data pair clamp (TI, 00-CAR S-657), next to the strip's pads (D-738)" % side, "6 Pockets")
    add(d, "D_TVS_Uni", "SMAJ24A", "Diode_SMD:D_SMA", {"1": n + "_VBUS", "2": "GND"},
        "VBUS clamp: 24 V stand-off over a 20 V PD contract, 38.9 V clamping under the socket's 48 V (D-738) - confirm the part",
        "6 Pockets")
    add(c, "C", "100nF 50V", FP_C, {"1": n + "_VBUS", "2": "GND"}, "VBUS at the pocket's pads", "6 Pockets")
    add(led, "LED", "APT1608LZGCK - %s pocket glow (OUT%d)" % (side, ch), FP_LED, {"1": "LED_OUT%d" % ch, "2": "+5V_PNL"},
        "on the board's front under the %s pocket's mouth, lighting the pocket through its clear trim ring (panel_lights "
        "OUT%d, D-738)" % (side, ch), "4 Lights")

# ---- the screen: EastRising ER-TFT1.47A1-1 on its 8-contact flex (P201, SP-8276)
add("J2", "ER-TFT1.47_FPC", "ER-TFT1.47A1-1 flex, 8-pin 0.5 mm ZIF",
    "Connector_FFC-FPC:Hirose_FH12-8S-0.5SH_1x08-1MP_P0.50mm_Horizontal",
    {"1": "SCR_LEDA", "2": "GND", "3": "SCR_RST", "4": "SCR_DC", "5": "SCR_MOSI", "6": "SCR_SCK", "7": "+3V3", "8": "SCR_CS",
     "MP": "GND"},
    "the panel's flex (SP-8276: 1 LEDA, 2 GND, 3 RESET, 4 RS, 5 SDA, 6 SCL, 7 VDD, 8 CS); a Hirose FH12-8S-class ZIF - "
    "the one BuyDisplay sells with it (US$0.17) is its class; confirm the contacts' side (the flex's contact side faces "
    "the board)", "5 Screen", ds=DS_LCD)
add("C4", "C", "1uF", FP_C, {"1": "+3V3", "2": "GND"}, "at J2 VDD (8-10 mA, SP-8276)", "5 Screen")
add("C5", "C", "100nF", FP_C, {"1": "+3V3", "2": "GND"}, "at J2 VDD", "5 Screen")
add("R5", "R", "10k", FP_R, {"1": "+3V3", "2": "SCR_RST"}, "the reset's pull-up: the panel runs while the Teensy's pin floats", "5 Screen")
add("C6", "C", "1uF", FP_C, {"1": "SCR_RST", "2": "GND"}, "with R5 a 10 ms power-on reset; the Teensy's pin 16 overrides it (SN34)", "5 Screen")
add("R6", "R", "10k", FP_R, {"1": "+3V3", "2": "SCR_CS"}, "CS high - deselected - while the Teensy is in reset (SN34)", "5 Screen")
add("Q1", "Q_PMOS_GSD", "SQ2361ES", "Package_TO_SOT_SMD:SOT-23", {"1": "BL_GATE", "2": "+5V_PNL", "3": "SCR_LEDA_SW"},
    "the backlight's switch: U2 OUT36 sinks the gate through R3, so the channel's PWM is the backlight's (panel_lights "
    "OUT36); 60 V, 0.6 A at 3 V on the gate (pin_tables, Vishay 66894)", "5 Screen")
add("R3", "R", "4.7k", FP_R, {"1": "+5V_PNL", "2": "BL_GATE"}, "holds Q1 off while OUT36 is off", "5 Screen")
add("R7", "R", "0R", FP_R, {"1": "BL_GATE", "2": "LED_OUT36"}, "OUT36 to Q1's gate (a link, so the gate can be probed apart)", "5 Screen")
add("R4", "R", "47R 1206", "Resistor_SMD:R_1206_3216Metric", {"1": "SCR_LEDA_SW", "2": "SCR_LEDA"},
    "the backlight's current: (5.0 - 3.0 V) / 47 = 43 mA, under the panel's 60 mA (SP-8276); 85 mW", "5 Screen")
