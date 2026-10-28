"""The FRB board's parts - every part, value, footprint and pin net of frb-board.kicad_sch (Y127; sheet rev 1.00).

The ONE place the Fuse & Relay Box board's circuit lives: tools/frb_board_sch.py draws the sheet from it. Drawn from
the record (02-electrical), read here at import so the sheet cannot drift from it:
  cavities        DP-FRB 1-102 - J1 / J2 / J3, the pigtail's lap pads under the board, pad n = cavity n (D-764, D-768); a plug has none (D-783)
  fuses, relays   every fuse and relay with box FRB, its rating and its terminals (D-727, D-764, D-765)
  wake_stages     the A8 wake stage's parts, WS00-WS2A (D-686)
  node_conductors the board's inside connections, box FRB (N145-N172)
and the parts of Y125 / Y127: P286 the DRB, P290 / P291 Keystone's holders (00-CAR SP-8323 to SP-8326), P292 Durakool's
DZ82 sockets (SP-8318, SP-8319) for the Song Chuan 871 (S-499: its bottom view 86 / 87a / 85, 87 6 below, 30 8 below
that), P136 the load-dump TVS, the FE1.1 hub (00-CAR S-686, Terminus rev 22), D-758's two coil switches.

Each row: ref -> symbol (frb-board.kicad_sym), value, footprint, {pin number or name: net, None = no connection},
note, dnp, datasheet, group.
"""
import csv
import os

DATA = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "data"))

FP_R = "Resistor_SMD:R_0805_2012Metric"
FP_C = "Capacitor_SMD:C_0805_2012Metric"
FP_C1206 = "Capacitor_SMD:C_1206_3216Metric"
FP_SOD = "Diode_SMD:D_SOD-123"
FP_SOT23 = "Package_TO_SOT_SMD:SOT-23"
FP_MINI = "Fuse:Fuseholder_Blade_Mini_Keystone_3568"
FP_MAXI = "Fuse:Fuseholder_Keystone_3555-2"
FP_ATO = "frb-board:Fuseholder_Blade_ATO_Keystone_3557-2"
FP_RELAY = "frb-board:RelaySocket_Durakool_DZ82AB-5-PCB"
DS_3568 = "https://www.keyelco.com/userAssets/file/M65p42.pdf"
DS_3555 = "https://www.keyelco.com/userAssets/file/M65p40.pdf"
DS_3557 = "https://www.keyelco.com/userAssets/file/M65p41.pdf"
DS_DZ82 = "https://www.aecsensors.com/products/durakool-relays/dz82"
DS_871 = "https://dalroad.com/wp-content/uploads/2019/01/Song-Chuan-Series-No.-871-Automotive-Relay-Datasheet.pdf"
DS_FE11 = "https://atta.szlcsc.com/upload/public/pdf/source/20260126/C0F9BB51662521C94637C740F6B04B61.pdf"


def _rows(name):
    with open(os.path.join(DATA, name + ".csv"), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


CAV = {int(r["cav"]): r for r in _rows("cavities") if r["housing"] == "DP-FRB"}
FUSE = {r["id"]: r for r in _rows("fuses") if r["box"] == "FRB"}
RELAY = {r["id"]: r for r in _rows("relays") if r["box"] == "FRB"}
WS = {r["id"]: r for r in _rows("wake_stages")}

PARTS = {}


def add(ref, sym, value, fp, nets, note="", group="", dnp=False, ds="", bom=True):
    """A part of the sheet; bom False for a field of pads alone (the wires' and the links'), which nobody buys or
    places (D-783)."""
    assert ref not in PARTS, ref
    PARTS[ref] = dict(sym=sym, value=value, fp=fp, nets=nets, note=note, dnp=dnp, ds=ds, group=group, bom=bom)


# ---- the plug: DP-FRB's cavities, each a short lead from the DRB receptacle to its pad (pad n = cavity n). The net
# of each cavity, checked against the cavity's own src in the record so the two cannot part.
PLUG = {
    # size 12 (J2)
    # D-826 §2 (2026-10-28, Y192): 4 and 96 (size 12) and 9 and 18 (size 16) carry the spare conductors laid in the trunk to the
    # nose, each capped there and landing here on a lap pad of its own single-pad net - a future circuit jumpers from the pad
    4: ("SPARE_4", "spare"), 96: ("SPARE_96", "spare"), 9: ("SPARE_9", "spare"), 18: ("SPARE_18", "spare"),
    # D-815 (2026-10-25): 18, 23, 24, 48, 63, 64, 97 are plugged - the fuel pump, the releases, the starter and
    # the comfort feeds are PMU outputs now; D-816: 3, 13, 14 carry J5 returns (the head unit, the glove box lamp, the column)
    1: ("O12", "O12"), 2: ("O10", "O10"), 3: ("GND", "GND"), 5: ("WIN_D_A", "K5 30"),
    6: ("WIN_D_B", "K6 30"), 7: ("WIN_P_A", "K7 30"), 8: ("WIN_P_B", "K8 30"), 95: ("HORNS", "K17 87"),
    98: ("GND", "GND"), 99: ("GND", "GND"), 100: ("GND", "GND"),
    101: ("O1", "O1"),
    # size 8 (J3): 48 plugged since D-815 (the starter's S is O15's own run through DP-JMP 48)
    # size 16 (J1)
    10: ("O2", "O2"), 11: ("O3", "O3"), 12: ("O8", "O8"), 13: ("GND", "GND"), 14: ("GND", "GND"), 15: ("O22", "O22"),
    16: ("IG", "WAKE 2"), 17: ("ACC", "WAKE 1"), 19: ("WINK_R_NC", "K1 85"),
    20: ("WINK_L_NC", "K2 85"), 21: ("A8", "A8"), 22: ("A8", "A8"),
    25: ("WIN_D_UP", "K5 86"), 26: ("WIN_D_DN", "K6 86"), 27: ("WIN_P_UP", "K7 86"), 28: ("WIN_P_DN", "K8 86"),
    29: ("CU_WAKE", "WAKE 7"), 30: ("WASH_SW", "K12 85"), 31: ("HORN_PAD", "K17 85"), 32: ("PMU_5V", "PMU +5V"),
    33: ("A15", "A15"), 34: ("A16", "A16"), 35: ("A4_SW", "A4"), 36: ("CAN1_H", "CAN1 H"), 37: ("CAN1_L", "CAN1 L"),
    38: ("WAKE_RAIL", "WAKE RAIL"), 39: ("HU_MEM", "K11 87"), 40: ("KEY_SUP", "F3"), 41: ("LIGHT_COM", "F24"),
    42: ("INT_LAMP", "F12"), 44: ("MOD_FEED", "F13"), 45: ("ALT_EXC", "F15"), 46: ("DU_BL", "F16"),
    47: ("COURTESY", "F19"), 50: ("CU_LOGIC", "F22"), 51: ("AC_CLUTCH", "F42"), 52: ("BRAKE_FEED", "F43"),
    53: ("ECU_CONST", "F44"), 56: ("REV_FEED", "F46"), 57: ("CU_USB", "F47"), 58: ("POPUP_L_UP", "K1 87"),
    59: ("POPUP_L_DN", "K1 87a"), 61: ("POPUP_R_UP", "K2 87"), 62: ("POPUP_R_DN", "K2 87a"),
    65: ("WASHER", "K12 87"), 66: ("IG", "WAKE 2"), 67: ("A8", "A8"), 68: ("A15", "A15"),
    69: ("A16", "A16"), 70: ("A4", "A4"),
    71: ("P1_VBUS", "HUB 1 VBUS"), 72: ("P1_DP", "HUB 1 D+"), 73: ("P1_DM", "HUB 1 D-"), 74: ("GND", "HUB 1 GND"),
    75: ("P2_VBUS", "HUB 2 VBUS"), 76: ("P2_DP", "HUB 2 D+"), 77: ("P2_DM", "HUB 2 D-"), 78: ("GND", "HUB 2 GND"),
    79: ("P3_VBUS", "HUB 3 VBUS"), 80: ("P3_DP", "HUB 3 D+"), 81: ("P3_DM", "HUB 3 D-"), 82: ("GND", "HUB 3 GND"),
    83: ("GND", "GND"), 84: ("GND", "GND"), 85: ("GND", "GND"), 86: ("GND", "GND"), 87: ("GND", "GND"),
    88: ("GND", "GND"), 89: ("GND", "GND"), 90: ("GND", "GND"),
}
for cav, (net, src) in PLUG.items():
    rec = CAV[cav]
    assert (rec["src"] or "").strip() == src, "DP-FRB %d: the record's src is %r, the board expects %r" % (cav, rec["src"], src)
    assert rec["state"] in ("LIVE", "CAPPED", "RESERVED"), "DP-FRB %d is %s in the record" % (cav, rec["state"])
for cav, rec in CAV.items():
    if cav not in PLUG:
        assert rec["state"] == "PLUG", "DP-FRB %d is %s in the record but has no net on the board" % (cav, rec["state"])

GROUPS_OF = {"4": "J4", "8": "J3", "12": "J2", "16": "J1"}
for j, size, what in (("J1", "16", "size-16 leads, 14-20 AWG"), ("J2", "12", "size-12 leads, 12-14 AWG"),
                      ("J3", "8", "size-8 leads, 8-10 AWG")):
    cavs = sorted(c for c, r in CAV.items() if r["contact"] == size and r["state"] != "PLUG")   # a plug: no hole (D-783)
    add(j, "DRB_LEADS_%s" % size, "DP-FRB %s - the DRB's %s" % (j, what), "frb-board:DRB_LapPads_Size%s" % size,
        {str(c): PLUG[c][0] if c in PLUG else None for c in cavs},
        "the DRB12-102PAE-L018 receptacle (P286) on the end of the pigtail (D-768): each wire crimped in its cavity and "
        "lap-soldered to its pad under the board, pad n = DP-FRB n (D-764), the pad beside the part it serves "
        "(frb_board_layout.py); a plugged spare has none", "1 Plug", bom=False)
# the size-4 pair is spare since D-765: the feed and the ground come in on the FRB's two booted posts (D-801)
# the soldered links under the board (D-782): what the board's copper cannot carry at a 20 C rise, each an insulated wire
# lap-soldered like the pigtail's, the feed's two on J4's stud at their other end (frb_board_layout.links())
add("J8", "Conn_01x02", "the links' board ends - 1 the always-hot bus's (three), 2 the feed's (two)",
    "frb-board:Links_FRB", {"1": "BUS_AH", "2": "FEED"},
    "the wires under the board (D-782), each lap-soldered at its board end; pads of one number are joined by them "
    "(KiCad's duplicate pad numbers as jumpers): F30's output to the second row's bus inputs (about 21 A) and to the "
    "first row's (about 35 A), each pad inside its row, 10 AWG each; J4's stud to F30's input (40 A, 10 AWG) and to the "
    "blade fuses' feed strip (60 A, two 10 AWG side by side), their J4 ends on a lug stacked under the pigtail's - the "
    "copper between the minis' pins and past J7 and J5 carries less at a 20 C rise; all from P018", "1 Plug", bom=False)
add("J4", "Conn_01x01", "FEED - the pigtail's 2 AWG from the DRBM-3A's M8 stud", "frb-board:REDCUBE_Wurth_7461097_M6",
    {"1": "FEED"}, "the FRB's 2 AWG feed (C03) on the red booted 3/8 post in the box's outboard end (D-801); a short 2 AWG lead "
    "from the post's inner end, its M6 lug bolted from below to this Würth 7461097 REDCUBE pressed into the board's underside (D-775, "
    "P303 / P304) - the copper's width and weight are plan 5's (Y128), 2 oz outer (D-775)", "1 Plug")
add("J5", "Conn_01x01", "GND - the pigtail's 4 AWG from the DRBM-3A's M10 stud", "frb-board:REDCUBE_Wurth_7461097_M6",
    {"1": "GND"}, "the ground star (D-764): a short 4 AWG lead from the black booted 3/8 post in the box's outboard end (C16 outside, D-801), "
    "its M6 lug bolted from below to this REDCUBE (D-775)", "1 Plug")
add("D1", "D_TVS_Uni", "5.0SMDJ20A", "Diode_SMD:D_SMC", {"1": "FEED", "2": "GND"},
    "P136, the load-dump backstop across the FRB's feed (D-764): 5 kW, 20 V standoff, clamping about 32 V - the "
    "alternator-side clamp in the jump box is the one sized for the dump (D-731); the part confirm on Littelfuse's sheet",
    "1 Plug")

# ---- the fuses (fuses, box FRB): every holder takes its fuse from the record; the net either side is this board's
FUSES = {   # fuse: (in, out, holder)
    "F30": ("FEED", "BUS_AH", "maxi"),                                          # F17 and F41 left with D-815
    "F39": ("FEED", "WIN_D", "ato"), "F40": ("FEED", "WIN_P", "ato"),
    "F1": ("BUS_AH", "K11_30", "mini"), "F2": ("BUS_AH", "SVC_12V", "mini"), "F3": ("BUS_AH", "KEY_SUP", "mini"),
    "F24": ("KEY_SUP", "LIGHT_COM", "mini"), "F12": ("BUS_AH", "INT_LAMP", "mini"), "F13": ("BUS_AH", "MOD_FEED", "mini"),
    "F19": ("BUS_AH", "COURTESY", "mini"), "F22": ("BUS_AH", "CU_LOGIC", "mini"), "F23": ("BUS_AH", "WAKE_SUP", "mini"),
    "F43": ("BUS_AH", "BRAKE_FEED", "mini"), "F44": ("BUS_AH", "ECU_CONST", "mini"), "F45": ("BUS_AH", "HORN_FEED", "mini"),
    "F15": ("O12", "ALT_EXC", "mini"), "F16": ("O12", "DU_BL", "mini"), "F42": ("O12", "AC_CLUTCH", "mini"),
    "F46": ("O12", "REV_FEED", "mini"), "F33": ("O10", "REL_FEED", "mini"), "F47": ("O10", "CU_USB", "mini"),
    "F37": ("O1", "POPUP_CMD", "mini"),                                        # F48 / F49 left with D-815: O7 / O11 feed the CU
}
assert set(FUSES) == set(FUSE), "the board's fuses %s against the record's %s" % (sorted(FUSES), sorted(FUSE))
HOLDER = {"mini": (FP_MINI, "Keystone 3568 (P290)", DS_3568), "ato": (FP_ATO, "Keystone 3557-2 (P291)", DS_3557),
          "maxi": (FP_MAXI, "Keystone 3555-2 (P291)", DS_3555)}
for fid, (a, b, kind) in FUSES.items():
    r = FUSE[fid]
    fp, holder, ds = HOLDER[kind]
    rating = (r["rating"] or "").strip()
    group = "2 Feed" if a == "FEED" else ("3 Always-hot bus" if a in ("BUS_AH", "KEY_SUP") else "4 PMU-fed and comfort")
    add(fid, "Fuse", "%s %s - %s" % (fid, rating or "no fuse this build", r["label"]), fp, {"1": a, "2": b},
        "%s in %s; feeds %s (fuses %s)" % (rating or "no fuse fitted this build", holder, (r["feeds"] or "")[:120], fid),
        group, dnp=not rating, ds=ds)

# ---- the relays (relays, box FRB): Song Chuan 871 in Durakool DZ82 sockets; the coil's diode has its anode on 85
RELAYS = {  # relay: (30, 85, 86, 87, 87a)
    "K1": ("POPUP_CMD", "GND", "K1_COIL", "POPUP_L_UP", "POPUP_L_DN"),
    "K2": ("POPUP_CMD", "GND", "K2_COIL", "POPUP_R_UP", "POPUP_R_DN"),
    # K3, K4, K9, K13 and K16 left the board with D-815: the releases, the starter and the fuel pump are PMU outputs
    "K5": ("WIN_D_A", "GND", "WIN_D_UP", "WIN_D", "GND"),
    "K6": ("WIN_D_B", "GND", "WIN_D_DN", "WIN_D", "GND"),
    "K7": ("WIN_P_A", "GND", "WIN_P_UP", "WIN_P", "GND"),
    "K8": ("WIN_P_B", "GND", "WIN_P_DN", "WIN_P", "GND"),
    "K11": ("K11_30", "GND", "O22", "HU_MEM", None),
    "K12": ("O8", "WASH_SW", "REL_FEED", "WASHER", None),   # its coil on F33 (D-784), F33's only consumer since D-815
    "K17": ("HORN_FEED", "HORN_PAD", "HORN_FEED", "HORNS", None),
}
assert set(RELAYS) == set(RELAY), "the board's relays %s against the record's %s" % (sorted(RELAYS), sorted(RELAY))
for kid, (c30, c85, c86, c87, c87a) in RELAYS.items():
    r = RELAY[kid]
    add(kid, "RELAY_MICRO_ISO", "%s - %s (871-1C-C-D1-12VDC, P003)" % (kid, r["label"]), FP_RELAY,
        {"30": c30, "85": c85, "86": c86, "87": c87, "87a": c87a},
        "Song Chuan 871-1C-C-D1 (P003) in a Durakool DZ82AB-5-PCB socket (P292); its coil's diode anode on 85, so 86 is "
        "always the coil's + side; %s" % (r["function"] or "")[:110], "5 Relays", ds=DS_871)

# D-758: the pop-up relays' coils switched by a P-channel MOSFET each, on while the CUR's wink NC line holds the gate low
add("D2", "D_Schottky", "1N5819HW", FP_SOD, {"1": "POPUP_UP", "2": "O2"},
    "the lamps-up command from O2 (low beam), diode-ORed with O3 (N09, D-482)", "5 Relays")
add("D3", "D_Schottky", "1N5819HW", FP_SOD, {"1": "POPUP_UP", "2": "O3"},
    "the lamps-up command from O3 (high beam), diode-ORed with O2", "5 Relays")
for q, k, line, rg, rp in (("Q1", "K1", "WINK_R_NC", "R1", "R2"), ("Q2", "K2", "WINK_L_NC", "R3", "R4")):
    gate = "%s_G" % k
    add(q, "Q_PMOS_GSD", "SQ2361ES", FP_SOT23, {"1": gate, "2": "POPUP_UP", "3": "%s_COIL" % k},
        "%s's coil switch (D-758): Vishay SQ2361ES, the CU's P-channel part (-60 V, +/-20 V gate); on while the CUR's "
        "%s line is closed to the ground star by the wink's NC pole, off while that wink is held - the pin-out "
        "confirm on Vishay's sheet" % (k, line), "5 Relays")
    add(rg, "R", "10k", FP_R, {"1": gate, "2": line},
        "%s's gate to the wink line: the line carries 1.2 mA at most (the wink is a signal, D-758)" % q, "5 Relays")
    add(rp, "R", "100k", FP_R, {"1": gate, "2": "POPUP_UP"},
        "%s's gate held at its source: off with the line open or the CUR unplugged" % q, "5 Relays")

# ---- the wake strip (N33-N38, N76): five inputs ORed onto the PMU's +12V SW, a 10 k bleed
for d, src, what in (("D4", "ACC", "ACC, the ignition switch"), ("D5", "IG", "RUN, the ignition switch"),
                     ("D6", "A8_WAKE", "the A8 wake stage's pulse"), ("D7", "O22", "O22, the PMU's own hold"),
                     ("D8", "CU_WAKE", "the CU's wake request (DP-DCU-A 22)")):
    add(d, "D_Schottky", "1N5819HW", FP_SOD, {"1": "WAKE_RAIL", "2": src},
        "the wake strip's input from %s (D-056)" % what, "6 Wake strip and A8")
add("R5", "R", "10k", FP_R, {"1": "WAKE_RAIL", "2": "GND"}, "the wake rail's bleed (D-056)", "6 Wake strip and A8")

# ---- the A8 wake stage, part for part from wake_stages (D-686; wake_a8.cir): its nets named here
A8 = {   # ws id: (ref, symbol, value, footprint, nets)
    "WS00": ("Q3", "MMBT3904", "MMBT3904", FP_SOT23, {"1": "A8_Q0_B", "2": "GND", "3": "A8_EXC_B"}),
    "WS01": ("R6", "R", "10k", FP_R, {"1": "O22", "2": "A8_Q0_B"}),
    "WS02": ("R7", "R", "100k", FP_R, {"1": "A8_Q0_B", "2": "GND"}),
    "WS20": ("R8", "R", "100k", FP_R, {"1": "WAKE_SUP", "2": "A8_EXC_B"}),
    "WS21": ("Q4", "MMBT3904", "MMBT3904", FP_SOT23, {"1": "A8_EXC_B", "2": "A8_EXC_E", "3": "WAKE_SUP"}),
    "WS22": ("R9", "R", "220k", FP_R, {"1": "A8_EXC_E", "2": "A8"}),
    "WS23": ("R10", "R", "1M 1%", FP_R, {"1": "WAKE_SUP", "2": "A8_THR"}),
    "WS24": ("R11", "R", "130k 1%", FP_R, {"1": "A8_THR", "2": "GND"}),
    "WS26": ("R12", "R", "47k", FP_R, {"1": "WAKE_SUP", "2": "A8_CMP"}),
    "WS27": ("C1", "C", "2.2uF 50V film", "Capacitor_SMD:C_1812_4532Metric", {"1": "A8_CMP", "2": "A8_PULSE"}),
    "WS28": ("R13", "R", "1M", FP_R, {"1": "A8_PULSE", "2": "GND"}),
    "WS29": ("D9", "D", "1N4148W", FP_SOD, {"1": "A8_PULSE", "2": "GND"}),
    "WS2A": ("Q5", "MMBT3904", "MMBT3904", FP_SOT23, {"1": "A8_PULSE", "2": "A8_WAKE", "3": "WAKE_SUP"}),
    "WS03": ("C2", "C", "100nF 50V", FP_C, {"1": "WAKE_SUP", "2": "GND"}),
}
for ws, (ref, sym, value, fp, nets) in A8.items():
    assert ws in WS, ws
    add(ref, sym, value, fp, nets, "%s (wake_stages %s): %s" % (WS[ws]["role"] or "", ws, (WS[ws]["note"] or "")[:90]),
        "6 Wake strip and A8")
assert set(WS) - set(A8) == {"WS25"}, sorted(set(WS) - set(A8))
add("U1", "LM2903_DUAL", "LM2903QDRQ1", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
    {"1": None, "2": "GND", "3": "GND", "4": "GND", "5": "A8_THR", "6": "A8", "7": "A8_CMP", "8": "WAKE_SUP"},
    "wake_stages WS25: the A8 sense comparator on its B half (IN- the A8 line, IN+ the threshold, OUT open collector); "
    "the A half unused, its inputs on ground (P160, 00-CAR S-501)", "6 Wake strip and A8")

# ---- the ladders' parts that moved in from the small board (N39, N40)
add("R14", "R", "100k 1%", FP_R, {"1": "PMU_5V", "2": "A15"}, "A15's bias so a broken wire reads 0 (D-167)", "7 Ladders")
add("R15", "R", "100k 1%", FP_R, {"1": "PMU_5V", "2": "A16"}, "A16's bias (D-167)", "7 Ladders")
add("R16", "R", "8.2k 1%", "Resistor_SMD:R_1206_3216Metric", {"1": "A4_SW", "2": "A4"},
    "the clutch pedal switch's 8.2 k in series to A4 (D-653)", "7 Ladders")

# ---- the service point under the hatch (D-725, D-727, D-764): DP-DIAG, the hub and its upstream socket
add("J6", "Conn_01x04", "DP-DIAG's lead - 1 CAN1 H, 2 CAN1 L, 3 +12 V, 4 GND", "frb-board:LapPads_DIAG_1x04",
    {"1": "CAN1_H", "2": "CAN1_L", "3": "SVC_12V", "4": "GND"},
    "DP-DIAG 1-4 (P129): a plain inline DT04-4P on a short lead lap-soldered to these four pads under the board and out "
    "with the pigtail, beside the USB-to-CAN adapter (P138) that lives behind the glovebox (D-725, D-777)", "8 Service point",
    bom=False)
add("R23", "R", "10R 1W", "Resistor_SMD:R_2512_6332Metric", {"1": "SVC_12V", "2": "SVC_REG"},
    "U2's input resistor (Y128): with D10 it holds U2 under its 28 V while the feed's clamp D1 lets about 32 V through "
    "in a load dump; 0.25 A drops 2.5 V, leaving U2 over its 7 V at a cranking 9.5 V", "8 Service point")
add("D10", "D_TVS_Uni", "SMAJ24A", "Diode_SMD:D_SMA", {"1": "SVC_REG", "2": "GND"},
    "U2's input clamp (Y128), the CU's part: 24 V standoff, 26.7 V breakdown - through R23 its current is small, so it "
    "holds near its breakdown", "8 Service point")
add("U2", "R-78E", "R-78E5.0-0.5", "Converter_DCDC:Converter_DCDC_RECOM_R-78E-0.5_THT",
    {"1": "SVC_REG", "2": "GND", "3": "HUB_5V"},
    "RECOM's 5 V 0.5 A switching regulator for the hub and its ports' VBUS, on F2 through R23 / D10: 7-28 V in, -40 to "
    "85 C; 1 +Vin, 2 GND, 3 +Vout by RECOM's sheet as distributors copy it (00-CAR SP-8341) - confirm on RECOM's own",
    "8 Service point")
add("C3", "C", "10uF 50V", FP_C1206, {"1": "SVC_REG", "2": "GND"}, "U2's input", "8 Service point")
add("C4", "C", "22uF 10V", FP_C1206, {"1": "HUB_5V", "2": "GND"}, "U2's output", "8 Service point")
add("J7", "USB_C_Receptacle_USB2.0_16P", "USB4115-03-C", "Connector_USB:USB_C_Receptacle_GCT_USB4115-03-C",
    {"VBUS": "UP_VBUS", "D-": "UP_DM", "D+": "UP_DP", "GND": "GND", "SHIELD": "GND", "CC1": "UP_CC1", "CC2": "UP_CC2",
     "SBU1": None, "SBU2": None},
    "the laptop's USB-C: GCT's vertical receptacle on the board's top, its mouth 1.9 under the face in the circle's "
    "recess (00-CAR SP-8345; D-777) - rated to 85 C, the dash top's heat case: confirm", "8 Service point")
add("R24", "R", "5.1k", FP_R, {"1": "UP_CC1", "2": "GND"}, "J7's CC1 pull-down: the laptop sees a USB device (D-777)",
    "8 Service point")
add("R25", "R", "5.1k", FP_R, {"1": "UP_CC2", "2": "GND"}, "J7's CC2 pull-down (D-777)", "8 Service point")
add("U3", "USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6",
    {"1": "UP_DP", "6": "UP_DP", "3": "UP_DM", "4": "UP_DM", "2": "GND", "5": "UP_VBUS"},
    "the service socket's ESD clamp", "8 Service point")
add("R19", "R", "10k", FP_R, {"1": "UP_VBUS", "2": "HUB_VBUSM"}, "VBUSM's divider, top: the laptop's 5 V to about 3.3 V",
    "8 Service point")
add("R20", "R", "20k", FP_R, {"1": "HUB_VBUSM", "2": "GND"}, "VBUSM's divider, bottom", "8 Service point")
FE = {"1": "GND", "2": None, "3": "HUB_VDC", "4": None, "5": "GND", "6": "GND", "7": "GND", "8": "GND", "9": "HUB_VDC",
      "10": "GND", "11": "HUB_XOUT", "12": "HUB_XIN", "13": "HUB_3V3", "14": "P4_DM", "15": "P4_DP", "16": "GND",
      "17": "P3_DM", "18": "P3_DP", "19": "HUB_3V3", "20": "P2_DM", "21": "P2_DP", "22": "GND",
      "23": "P1_DM", "24": "P1_DP", "25": "GND", "26": "HUB_VDC", "27": "HUB_3V3", "28": "HUB_REXT",
      "29": "HUB_VDC", "30": "UP_DM", "31": "UP_DP", "32": "HUB_3V3", "33": "GND", "34": "HUB_3V3",
      "35": "HUB_VBUSM", "36": "HUB_3V3", "37": "GND", "38": "HUB_5V", "39": "HUB_3V3", "40": "GND",
      "41": "HUB_3V3", "42": "GND", "43": None, "44": None, "45": None, "46": None, "47": None, "48": "HUB_OVC"}
add("U4", "FE1.1_LQFP48", "FE1.1-AQFP48AT", "Package_QFP:LQFP-48_7x7mm_P0.5mm", FE,
    "Terminus FE1.1, USB 2.0 high-speed 4-port hub (00-CAR S-686), the -40 to 85 C part: ganged power, global "
    "over-current (PWRB4 and OVCB2-4 on ground, OVCB1 pulled high), no port LEDs (DRV on ground), port 4 out on J9 to the "
    "USB-to-CAN adapter's socket (D-819); its own "
    "5 V to 3.3 V and core regulators (VD5_IN on HUB_5V, DIS_REG low); BUS_B and XRSTJ high (self-powered, power-on "
    "reset). In place of the bought hub board P285 (D-766)", "8 Service point", ds=DS_FE11)
add("R21", "R", "2.7k 1%", FP_R, {"1": "HUB_REXT", "2": "GND"}, "REXT, 2.7 k 1 % to VS_A (S-686 p.9)", "8 Service point")
add("R22", "R", "10k", FP_R, {"1": "HUB_OVC", "2": "HUB_3V3"}, "OVCB1 held high: no over-current sensing (S-686 note 1)",
    "8 Service point")
add("C5", "C", "10uF 10V", FP_C, {"1": "HUB_3V3", "2": "GND"}, "VREG33's 10 uF (S-686 note 3)", "8 Service point")
add("C6", "C", "10uF 10V", FP_C, {"1": "HUB_VDC", "2": "GND"}, "VREGC's 10 uF to the VDC pins (note 3)", "8 Service point")
for n, ref in enumerate(("C7", "C8", "C9", "C10", "C11")):
    add(ref, "C", "100nF", FP_C, {"1": "HUB_3V3", "2": "GND"}, "a VD33 pin's decoupling, at the package", "8 Service point")
add("C12", "C", "1uF", FP_C, {"1": "HUB_5V", "2": "GND"}, "VD5_IN's decoupling, at the package", "8 Service point")
add("Y1", "Crystal_GND24", "12MHz 18pF 50ohm", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
    {"1": "HUB_XIN", "3": "HUB_XOUT", "2": "GND", "4": "GND"},
    "12 MHz +/-50 ppm, 16-20 pF load, 50 ohm ESR at most (S-686 note 4); the FE1.1 holds the load capacitance itself",
    "8 Service point")
add("J9", "Conn_01x04", "the fourth port's lead - 1 VBUS, 2 D+, 3 D-, 4 GND", "frb-board:LapPads_DIAG_1x04",
    {"1": "P4_VBUS", "2": "P4_DP", "3": "P4_DM", "4": "GND"},
    "the hub's port 4 (D-819): four more pigtail wires lap-soldered to these pads under the board beside J6, out with the "
    "pigtail through the grommet to a USB-A socket on a short lead behind the glovebox (P324), the USB-to-CAN adapter's "
    "own plug in it (DV73, P138)", "8 Service point", bom=False)
for p, port, who in ((1, "P1", "the EMU Black (D-691)"), (2, "P2", "the CU's Teensy"), (3, "P3", "the DU's Teensy (P284)"),
                     (4, "P4", "the USB-to-CAN adapter's socket behind the glovebox (DV73, D-819)")):
    add("F%d" % (60 + p), "Polyfuse", "0.5A", "Fuse:Fuse_1812_4532Metric", {"1": "HUB_5V", "2": "%s_VBUS" % port},
        "port %d's VBUS to %s, a 0.5 A resettable fuse: the far end's VBUS signals a host; whether that device takes "
        "power from it is plan 5's check (Y128)" % (p, who), "8 Service point")
    add("U%d" % (4 + p), "USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6",
        {"1": "%s_DP" % port, "6": "%s_DP" % port, "3": "%s_DM" % port, "4": "%s_DM" % port, "2": "GND", "5": "%s_VBUS" % port},
        "port %d's clamp at the plug - its run leaves the box (D-764); each line runs through the package, pins 1-6 and "
        "3-4 one line" % p, "8 Service point")
