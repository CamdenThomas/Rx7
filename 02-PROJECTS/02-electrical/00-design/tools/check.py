#!/usr/bin/env python3
"""check.py - the five KiCad sheets against the record and the datasheets (work row Y3).

Reads (never writes) the record's tables - these are the facts it holds the drawings to:
  ../../data/icu_channels.csv   id, kind, at_the_drop, teensy_pin  (the ICU carrier, J5)
  ../../data/dcu_channels.csv   the same for the DCU carrier (J10, expander U12)
  ../../data/panel_ribbon.csv   pin, signal, panel_side             (DCU J4, the panel's J1, the upper board's J8)
  ../../data/cavities.csv       housing, cav, state, src_note,      (which board-edge pins must be wired, and where to)
                                circuit, lands_on                   (the left plate's wink lead, L3-S1 9-11)
and 00-design/data/pin_tables.csv (part, package, pin, name, source_url), the vendor pin tables
of every IC whose symbol was drawn as a functional block.

For each sheet it runs `kicad-cli sch export netlist --format kicadsexpr`, parses the
s-expression itself (no packages beyond the standard library, Python 3.9) and checks:

  * every pin the record puts on the Teensy (`teensy_pin`) is on the socket pad for that
    pin - pads are numbered as the Teensy41_Socket footprint numbers them, DIP-style, from the
    PJRC Teensy 4.1 card (www.pjrc.com/teensy/card11a_rev4_web.pdf) - and that pad's net is
    the one the sheet names for the channel, reaching the part the record says it reaches;
  * every expander port the record names (P00-P17 on the TCA9539-Q1) likewise;
  * every drop cavity a channel names (`at_the_drop`: DP-ICU-A 1, DP-DCU-B 5-8 ...) is wired
    on the board-edge connector and, walking through the board's parts, reaches that
    channel's processor pin; a cavity the record has LIVE or CAPPED is wired, a PLUG is not;
  * the ribbon header, pin by pin, against `panel_ribbon` - net names on both boards, and on
    the panel which keys, encoders and thumbstick pins hang off each conductor;
  * the panel matrix diodes: cathode to the row, anode toward the column (control-unit/cad/cu-face-board/README.md); a
    window switch's poles as two keys (COM_n to its diode, UP_n / DN_n to the column, D-492);
  * the panel's plate header J3, DP-DCU-E cavity n on pin n, as its src_note's panel_ribbon line,
    and the keys the record puts on the left plate held to the cavities that name them (D-492);
  * the two rules CONVENTIONS.md §5 asks for: the two 12 V inputs share no part (and on the
    DCU no part but the INA180 touches both GND and PGND), and every BAT54S has A on GND and
    K on +3V3;
  * each functional-block symbol's pin number -> name against pin_tables.csv, and each
    transistor's and each tabled diode's the same way (Y42: a SOT-23 FET's gate / source / drain,
    a SOT-23 zener's anode / unused / cathode, a one-way TVS's cathode on the footprint's mark);
  * on the upper connector board (Y15, no processor), DP-DCU-D and DP-DCU-E cavity by cavity: wired
    or a plug as `state` says, no two cavities joined, and on the header `src_note` names - the
    carrier header's lead (J6-J8, J5, J3) pin for pin, or the panel_ribbon line, named as that line;
  * on the left plate (Y21, D-492), its cable header J1 against DP-DCU-E cavity by cavity, the keys
    the cavities name on their row and column through their diodes, the stick on panel_ribbon 1 and
    17-20 (the push to GND), and the bus reaching the plate's LED driver; its wink lead J2 against the
    L3-S1 cavities whose lands_on name it (D-499, D-504) - each NC pole and common on its pin, the
    commons apart from the plate's GND, and the wink resistors at the values cavity 11 names.

Exit codes: 0 everything matches; 1 any mismatch (each printed as
`board:ref:pin expected X got Y`); 3 kicad-cli missing or a file unreadable. Notes (things
worth a look that are not contradictions) print with a `note` prefix and never fail.

    python3 check.py [-v] [--board du-carrier|cu-carrier|cu-face-board|cur-board] [--netlists DIR]

`--netlists DIR` reads DIR/<board>.net instead of exporting (kicad-cli still runs one sheet
at a time otherwise). The expected net names below are the sheets' own vocabulary; the
record's pins, roles and drops are read live, so moving a pin in the record moves the check.
"""
import argparse
import csv
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
AREA = os.path.normpath(os.path.join(HERE, "..", ".."))
DESIGN = os.path.dirname(HERE)          # 00-design: each board's sheet is under its unit (D-496)
DATA = os.path.join(AREA, "data")
PIN_TABLES = os.path.join(DESIGN, "data", "pin_tables.csv")   # the vendor pin tables every board shares

KICAD_CLI_CANDIDATES = [
    "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli",
    "/usr/bin/kicad-cli",
]

# --------------------------------------------------------------------------------------------
# The Teensy 4.1 socket. Both carriers use the Teensy41_Socket footprint, pads 1-48 numbered
# DIP-style: 1-24 down the left edge from the USB end, 25-48 up the right edge. The labels are
# the PJRC card's (front side, rev 4): left GND, 0-12, 3.3V, 24-32; right (from the USB end)
# VIN, GND, 3.3V, 23-13, GND, 41-33.
# --------------------------------------------------------------------------------------------
def teensy41_pads():
    left = ["GND"] + [str(n) for n in range(0, 13)] + ["3V3"] + [str(n) for n in range(24, 33)]
    right = [str(n) for n in range(33, 42)] + ["GND"] + [str(n) for n in range(13, 24)] + ["3V3", "GND", "VIN"]
    return {str(i + 1): label for i, label in enumerate(left + right)}


TEENSY_PADS = teensy41_pads()                       # pad number -> Teensy label
TEENSY_PAD_OF = {v: k for k, v in TEENSY_PADS.items() if v not in ("GND", "3V3")}  # label -> pad

# --------------------------------------------------------------------------------------------
# What each record pin is called on the sheet, in the order the record lists the pins.
# An entry is "NET" or ("NET", "REF.PINNAME" | "REF#PINNUMBER"): the pad must sit on NET and,
# when a far end is given, NET must reach that pin through nothing but two-pin passives.
# A channel absent here with pins in the record is a mismatch, so a new pin cannot slip by.
# --------------------------------------------------------------------------------------------
EXPECT = {
    "du-carrier": {
        "IC01": [], "IC02": [], "IC03": ["IC03_ADC"],   # D-744: IC01 / IC02 / IC04 left the carrier (no cavity reaches them)
        "IC04": [],
        "IC05": ["IC05_ADC"], "IC06": ["IC06_DIG"], "IC07": ["IC07_ADC"],
        "IC08": [("IC08_CAP", "U5#4")],                 # 74LVC1G17 Y
        "IC09": ["IC09_DIG"], "IC10": ["IC10_DIG"], "IC11": ["IC11_DIG"],
        "IC12": [("PG_5V", "U1.PG")],
        "IC13": ["BL_EN"],
        "IC14": ["IC14_ADC"],
        "IC15": [],
        "IC16": [("CAN_TXD", "U3.TXD"), ("CAN_RXD", "U3.RXD"), ("CAN_STB", "U3.STB")],
        "IC21": [("SPI_CS", "J4.QSPI_CS"), ("SPI_MOSI", "J4.QSPI_IO0"), ("SPI_MISO", "J4.QSPI_IO1"),   # through 33 R since D-745
                 ("SPI_SCK", "J4.QSPI_SCK"), ("BT817_PD", "J4.PD"), ("BT817_INT", "J4.INT"),
                 ("BT_IO2", "J4.QSPI_IO2"), ("BT_IO3", "J4.QSPI_IO3")],
        "IC22": ["PAGE_BTN"],
        "IC26": [("BL_PWM", "J7#1"), ("BL_ON", "J7#2")],      # Y119 (D-745): the kit's backlight dimming and enable
        "IC23": [("I2C_SDA", "U7.SDA"), ("I2C_SCL", "U7.SCL"), ("IMU_INT", "U7.INT1")],
        # The record's "RX 7" is the Teensy's receive pin, fed by the radio's TX: the sheet
        # names a UART net by its driver, so pin 7 is RADIO_TX and must land on the XIAO's TX.
        # U8 carries Seeed's castellation names (F9); EN is a power-cycle through the NPN Q4 and
        # the P-FET on VBUS, so RADIO_EN ends at Q4's base; BOOT lands on D9 / GPIO9 (IC24).
        "IC24": [("RADIO_TX", "U8.D6/TX"), ("RADIO_RX", "U8.D7/RX"), ("RADIO_EN", "Q4.B"), ("RADIO_BOOT", "U8.D9/MISO")],
    },
    "cu-carrier": {
        "SN24": ["+5V"],
        "SN25": [], "SN27": [],
        "SN26": [("CAN_RXD", "U3.RXD"), ("CAN_TXD", "U3.TXD")],
        "SN11": ["CABIN_ADC"], "SN12": ["OAT_ADC"], "SN13": [],
        "SN14": [("BLOWER_T", "J2#7")],
        # Y99 (D-728): the fourth servo, the heater valve, on 17; every signal to its DP-DCU-B cavity on J2
        "SN15": [("SRV_MODE_T", "J2#1"), ("SRV_BLEND_T", "J2#2"), ("SRV_RECIRC_T", "J2#3"), ("SRV_VALVE_T", "J2#4")],
        # Y99 (D-719): the seats on two BTS7008-2EPA, IN0 heat and IN1 cool of each
        "SN16": [("SH_DRV_IN", "U18.IN0"), ("SH_PASS_IN", "U19.IN0"), ("SC_DRV_IN", "U18.IN1"),
                 ("SC_PASS_IN", "U19.IN1"), ("MH_IN_T", "U9.IN")],
        "SN17": [("I2C_SDA", "U12.SDA"), ("I2C_SCL", "U12.SCL"), ("EXP_INT", "U12.INT"), ("EXP_RESET", "U12.RESET")],
        "SN18": [],
        # D-492: ROW4 on ribbon 12 (Teensy 35, was the temperature encoder B); the centre knob's
        # A / B on 9 / 10 (Teensy 40 / 41) and its push on 11 (Teensy 34).
        "SN19": [("ROW1", "J4#3"), ("ROW2", "J4#4"), ("ROW3", "J4#5"), ("ROW4", "J4#12"),
                 ("COL1", "J4#6"), ("COL2", "J4#7"), ("COL3", "J4#8")],
        "SN20": [("ENC_CENTRE_A", "J4#9"), ("ENC_CENTRE_B", "J4#10"), ("ENC_CENTRE_PUSH", "J4#11"),
                 ("ENC_SEAT_DRV_A", "J4#13"), ("ENC_SEAT_DRV_B", "J4#14"), ("ENC_SEAT_PASS_A", "J4#15"),
                 ("ENC_SEAT_PASS_B", "J4#16")],
        "SN21": [],                                    # D-577: on U13 P02 now (EXPECT_EXPANDER)
        "SN31": [("DASH_PWM", "U17.IN")],              # D-577 (Y49): Teensy 11 into the dash stage through R73
        "SN22": [("WIN_IN0", "U10.IN0"), ("WIN_IN1", "U10.IN1"), ("WIN_IN2", "U10.IN2"), ("WIN_IN3", "U10.IN3")],
        "SN23": [],                                    # Y98: on U13 P04 / P05 (EXPECT_EXPANDER)
        "SN28": [], "SN29": [], "SN30": [],            # retired at Y99 (D-489, D-731)
        # Y98 / Y99 (D-718): the face's screen on SPI1, its four lines and its reset on the ribbon
        "SN34": [("SCR_SCK_T", "J4#20"), ("SCR_MOSI_T", "J4#19"), ("SCR_CS_T", "J4#18"), ("SCR_DC_T", "J4#17"),
                 ("SCR_RST_T", "J4#25")],
    },
}
# Expander ports the record names, in the order it names them (SN17 "P00-P05 IN1/EN1-IN3/EN3" ...).
EXPECT_EXPANDER = {
    "cu-carrier": {
        "SN24": [("PG_5V", "U1.PG")],
        "SN26": [("CAN_STB", "U3.STB")],
        # Y99: the seat switches' DEN and DSEL on U13, the mirror heat's DEN on U12 (a cell may name both)
        "SN16": [("SEAT_DEN_DRV", "U18.DEN"), ("SEAT_DEN_PASS", "U19.DEN"), ("SEAT_DSEL_DRV", "U18.DSEL"),
                 ("SEAT_DSEL_PASS", "U19.DSEL"), ("MH_DEN", "U9.DEN")],
        "SN17": [("MIR_IN1", "U11.IN1"), ("MIR_EN1", "U11.EN1"), ("MIR_IN2", "U11.IN2"), ("MIR_EN2", "U11.EN2"),
                 ("MIR_IN3", "U11.IN3"), ("MIR_EN3", "U11.EN3"), ("MIR_EN4", "U11.EN4"),
                 ("MIR_nSLEEP", "U11.nSLEEP"), ("MIR_nFAULT", "U11.nFAULT")],
        "SN22": [("WIN_DEN", "U10.DEN"), ("WIN_DSEL0", "U10.DSEL0"), ("WIN_DSEL1", "U10.DSEL1")],
        "SN21": [("WAKE_T", "Q4.B")],                  # on the second expander, U13, as the cell names it
        "SN23": [("REL_HATCH_T", "Q1.G"), ("REL_FUEL_T", "Q2.G")],
    },
}

BOARDS = {
    # Y118 (D-724, D-743): the pigtail's two plugs inside on vertical Micro-Fits, J1 = DP-ICU-B and J3 = DP-ICU-C,
    # pin n = cavity n (the one DRC13-24PA of D-587 is gone)
    "du-carrier": dict(sch="display-unit/cad/du-carrier/du-carrier.kicad_sch", channels="icu_channels.csv", teensy="J5",
                drops={"DP-ICU-B": "J1", "DP-ICU-C": "J3"}, rails=("+12V_LOGIC", "+12V_BL"),
                grounds=(), ground_bridge=()),
    "cu-carrier": dict(sch="control-unit/cad/cu-carrier/cu-carrier.kicad_sch", channels="dcu_channels.csv", teensy="J10",
                expander="U12", ribbon="J4",
                # Y99 (D-709, D-719): the pigtail's two plugs inside the case - J1 = DP-DCU-A pin for pin but
                # its 1-4 (DP-DCU-A 1-4, the comfort feeds, are J3's, the Mini-Fit Jr): since Y100 they carry the
                # seat lines 5-8 a second time, each a partner on the same net; J2 = DP-DCU-B pin for pin
                drops=[("DP-DCU-A", "J1", 1, None, {"1": "5", "2": "6", "3": "7", "4": "8"}), ("DP-DCU-A", "J3", 1, 4),
                       ("DP-DCU-B", "J2", 1, None)],
                rails=("+12V_LOGIC", "+12V_C1", "+12V_C2"),
                grounds=("GND", "PGND"), ground_bridge=(),
                # D-682 (node_conductors N74): CAN2's second terminator is inside the CU
                can_term=("CANH_J", "CANL_J")),
    # The panel board (Y20, D-492): J1 the ribbon; J3 the left plate's header, DP-DCU 36-47 pin for pin (D-582)
    # (the plate's keys and the stick are reached through it, not drawn here).
    # Y99 (D-718): the plate header J3 is gone; the lights are held to panel_lights, the screen's lines to its flex
    "cu-face-board": dict(sch="control-unit/cad/cu-face-board/cu-face-board.kicad_sch", ribbon="J1", matrix=True,
                          lights=("U2", "panel_lights.csv"), pockets=True),
    # The upper connector board (Y15) was retired by D-582: its conductors are DP-DCU 26-47.
    # The left plate (Y21, D-492): J1 its cable header, DP-DCU-E pin for pin; the keys a DP-DCU-E
    # cavity names, on their rows and columns through their diodes; the stick on panel_ribbon 1, 17-20.
    # Its winks (Y22, D-499, D-504): J2 the wink lead, held to the L3-S1 cavities whose lands_on name it.
    # The CUR board (Y71, D-615): J1 the pigtail's pads, DP-CUR pin for pin - 1-4 the CU's I2C link, 5-9 the winks'
    # and the hazard's lines (check_winks, held to the DP-CUR cavities whose lands_on name J1's pins).
    # The USB-C pocket board (Y99, D-719): the pocket's socket J1 straight through to the cable's J2, pin for pin.
    # Y143 (D-738): the strip carries the socket alone, its six lines on six wire pads
    "cu-pocket-board": dict(sch="control-unit/cad/cu-pocket-board/cu-pocket-board.kicad_sch", strip=("J1", "J2")),
    "cur-board": dict(sch="control-unit/control-unit-remote/cad/cur-board/cur-board.kicad_sch", cur_link=("DP-CUR", "J1"),
                       winks=("DP-CUR", "J1"), cur_io="cur_io.csv"),
    # The Fuse & Relay Box's board (Y127, D-764): its plug DP-FRB on J1-J3 by contact size, its fuses and relays
    "frb-board": dict(sch="fuse-relay-box/cad/frb-board/frb-board.kicad_sch", frb="DP-FRB"),
}

# Symbol pin names and datasheet pin names that mean the same pin.
NAME_CLASSES = [
    {"VCC", "V+", "VDD"}, {"GND", "V-"}, {"IN+", "+"}, {"IN-", "-"},
    {"PAD", "THERMALPAD", "EP", "EPAD"}, {"NC", "N.C."},
    {"RESET", "NRESET", "/RESET"}, {"DRAIN", "D"}, {"SOURCE", "S"},
]


# --------------------------------------------------------------------------------------------
# The s-expression netlist
# --------------------------------------------------------------------------------------------
_TOK = re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))')


def parse_sexpr(text):
    stack = [[]]
    pos, n = 0, len(text)
    while pos < n:
        m = _TOK.match(text, pos)
        if not m or m.end() == pos:
            break
        pos = m.end()
        if m.group(1):
            stack.append([])
        elif m.group(2):
            done = stack.pop()
            stack[-1].append(done)
        elif m.group(3) is not None:
            stack[-1].append(m.group(3).replace('\\"', '"'))
        else:
            stack[-1].append(m.group(4))
    if len(stack) != 1 or not stack[0]:
        raise ValueError("unbalanced s-expression")
    return stack[0][0]


def kids(node, key):
    return [k for k in node[1:] if isinstance(k, list) and k and k[0] == key]


def kid(node, key):
    ks = kids(node, key)
    return ks[0] if ks else None


def val(node, key, default=None):
    k = kid(node, key) if node is not None else None
    return k[1] if k and len(k) > 1 and not isinstance(k[1], list) else default


class Netlist:
    """comps: ref -> {value, part}; pins: ref -> {num: (name, type)};
    net_of: (ref, num) -> net; nets: net -> [(ref, num, name)]."""

    def __init__(self, text):
        root = parse_sexpr(text)
        self.comps, self.pins, self.net_of, self.nets = {}, {}, {}, {}
        lib = {}
        for lp in kids(kid(root, "libparts") or [], "libpart"):
            table = {}
            for p in kids(kid(lp, "pins") or [], "pin"):
                table[val(p, "num")] = (val(p, "name", ""), val(p, "type", ""))
            lib[(val(lp, "lib"), val(lp, "part"))] = table
        for c in kids(kid(root, "components") or [], "comp"):
            ref = val(c, "ref")
            src = kid(c, "libsource")
            key = (val(src, "lib"), val(src, "part"))
            self.comps[ref] = {"value": val(c, "value", ""), "part": key[1] or ""}
            self.pins[ref] = dict(lib.get(key, {}))
        for net in kids(kid(root, "nets") or [], "net"):
            name = val(net, "name")
            nodes = []
            for node in kids(net, "node"):
                ref, num = val(node, "ref"), val(node, "pin")
                self.net_of[(ref, num)] = name
                # the libpart's pin name, not the node's pinfunction (KiCad 10 suffixes that)
                nodes.append((ref, num, self.pin_name(ref, num) or val(node, "pinfunction", "")))
            self.nets[name] = nodes

    def pin_name(self, ref, num):
        return self.pins.get(ref, {}).get(num, ("", ""))[0]

    def net(self, ref, num):
        """The net a pin is on, or None when it is unconnected."""
        n = self.net_of.get((ref, num))
        if n is None or n.startswith("unconnected-"):
            return None
        return n

    def find_pin(self, spec):
        """'REF.NAME' or 'REF#NUM' -> (ref, num) or None."""
        if "#" in spec:
            ref, num = spec.split("#", 1)
            return (ref, num) if num in self.pins.get(ref, {}) else None
        ref, name = spec.split(".", 1)
        for num, (pname, _t) in self.pins.get(ref, {}).items():
            if pname == name:
                return (ref, num)
        return None


def bare(net):
    return net[1:] if net and net.startswith("/") else net


def is_power_net(net):
    return net is None or net.startswith("+") or "GND" in net.upper() or net.startswith("unconnected-")


def prefix(ref):
    return re.match(r"[A-Za-z]+", ref).group(0) if re.match(r"[A-Za-z]+", ref) else ref


# --------------------------------------------------------------------------------------------
# Walking the board: from a net, through parts, to see what a signal reaches.
# --------------------------------------------------------------------------------------------
PASSIVE = {"R", "C", "L", "F", "FB", "D", "JP", "SW", "RV"}


def channel_digit(name):
    """IN0 / OUT0 / EN1 / IPROPI3 -> the channel digit a multi-channel part's pin carries."""
    m = re.match(r"^[A-Za-z]+(\d)$", name or "")
    return m.group(1) if m else None


def reach(nl, start, stop_refs, through_actives):
    """Nets reachable from `start` without crossing a power net, as {net: (prev_net, ref, depth)}.
    Two-pin passives always pass; U and Q parts pass when through_actives, except the refs in
    stop_refs (the processor side), and inside a multi-channel part a pin stays in its channel:
    OUT0 reaches IN0 and DEN, never IN1."""
    seen = {start: (None, None, 0)}
    q = deque([start])
    while q:
        net = q.popleft()
        depth = seen[net][2]
        for ref, num, name in nl.nets.get(net, []):
            pfx = prefix(ref)
            if ref in stop_refs or pfx == "J":
                continue
            passes = (pfx in PASSIVE and len(nl.pins.get(ref, {})) <= 2) or \
                     (through_actives and pfx in ("U", "Q", "D", "JP", "SW"))
            if not passes:
                continue
            chan = channel_digit(name)
            for other, (oname, _t) in nl.pins.get(ref, {}).items():
                if other == num:
                    continue
                ochan = channel_digit(oname)
                if chan and ochan and chan != ochan:
                    continue
                nxt = nl.net_of.get((ref, other))
                if nxt is None or nxt in seen or is_power_net(nxt):
                    continue
                seen[nxt] = (net, ref, depth + 1)
                q.append(nxt)
    return seen


def path(seen, net):
    out = []
    while net is not None and seen.get(net) is not None and seen[net][0] is not None:
        prev, ref, _d = seen[net]
        out.append("%s -%s-> %s" % (bare(prev), ref, bare(net)))
        net = prev
    return " ; ".join(reversed(out))


# --------------------------------------------------------------------------------------------
# Reading the record
# --------------------------------------------------------------------------------------------
def read_csv(name):
    p = os.path.join(DATA, name)
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


_COMMENT = re.compile(r"\((?:not |D-\d|ribbon\b|ROW\d)[^()]*\)")  # a negation, a decision cite, a ribbon line
_MOVED = re.compile(r"\bTeensy\s+\d+\s+went\s+to\b[^·;]*")      # "Teensy 35 went to ROW4 (SN19)": another channel's pin
_DECISION = re.compile(r"\bD-\d+\b")
_UNIT = re.compile(r"\b\d+(?:\.\d+)?\s*(?:k?Hz|m?V|m?A|m?Ω|W|%)\b")
_PIN = re.compile(r"(?<![\w.])(\d{1,2})(?![\w.])")
_PORT = re.compile(r"\bP(\d{2})(?:\s*-\s*P(\d{2}))?\b")


_VIN = re.compile(r"\b(?:\d+\s+VIN|VIN\s+\d+|VIN)\b")


def record_pins(text):
    """The Teensy pins a `teensy_pin` cell names, in order: standalone numbers 0-54 after
    dropping decision cites, parentheses that negate ("(not ...)"), and numbers with a unit.
    'VIN' (the record writes the socket's pad, "48 VIN") comes through as the label VIN.
    A cell that opens with "none" names no pin, whatever candidates it goes on to list."""
    if re.match(r"\s*(none|nothing|—|-|GND)\b", text or ""):
        return []
    t = _UNIT.sub(" ", _DECISION.sub(" ", _COMMENT.sub(" ", _MOVED.sub(" ", text or ""))))
    t = _VIN.sub(" <VIN> ", t)
    out = []
    for m in re.finditer(r"<VIN>|" + _PIN.pattern, t):
        if m.group(0) == "<VIN>":
            out.append("VIN")
        elif int(m.group(1)) <= 54:
            out.append(m.group(1))
    return out


_STOP = set("a an and the to on in of at its own from into through out digital input output pwm adc "
            "command select return coil feed line signal node sense high side dcu timer apart servos "
            "expander with for by is as k".split())
_ALIAS = {"driver": "drv", "passenger": "pass", "fuel-door": "fuel", "left": "l", "right": "r"}


def words(text):
    """The words of a record cell that tell one pin or cavity from another."""
    out = set()
    for w in re.findall(r"[A-Za-z][A-Za-z0-9-]*", (text or "").lower()):
        w = _ALIAS.get(w, w)
        if w not in _STOP and len(w) > 1:
            out.add(w)
    return out


def record_pin_words(text):
    """{pin: words} - the fragment of a `teensy_pin` cell that names each pin ("22 DRV up")."""
    if re.match(r"\s*(none|nothing|—|-|GND)\b", text or ""):
        return {}
    t = _UNIT.sub(" ", _DECISION.sub(" ", _COMMENT.sub(" ", _MOVED.sub(" ", text or ""))))
    t = _VIN.sub(" ", t)
    out = {}
    for frag in re.split(r"[·;,/]", t):
        frag = frag.split(" - ")[0]
        pins = [n for n in _PIN.findall(frag) if int(n) <= 54]
        if len(pins) == 1:
            out[pins[0]] = words(_PIN.sub(" ", frag))
    return out


def record_xports(text, default):
    """(expander, port) pairs a cell names, in order: a port is on the expander last named before it
    ("U13 P00 / P01 ... U12 P14"), the board's own expander until one is (Y99)."""
    out, cur = [], default
    t = _COMMENT.sub(" ", text or "")
    for m in re.finditer(r"\b(U\d+)\b|\bP(\d{2})(?:\s*-\s*P(\d{2}))?\b", t):
        if m.group(1):
            cur = m.group(1)
            continue
        lo, hi = int(m.group(2)), int(m.group(3)) if m.group(3) else int(m.group(2))
        for n in range(lo, hi + 1):
            if n % 10 <= 7:
                out.append((cur, "P%02d" % n))
    return out


def record_ports(text):
    """The expander ports a cell names (P00-P05 expands), in order."""
    out = []
    for a, b in _PORT.findall(_COMMENT.sub(" ", text or "")):
        lo, hi = int(a), int(b) if b else int(a)
        for n in range(lo, hi + 1):
            if n % 10 <= 7:
                out.append("P%02d" % n)
    return out


_DROP = re.compile(r"\b(DP-(?:ICU|DCU)(?:-[ABC])?)\s+(\d+)(?:\s*[-–]\s*(\d+)|((?:\s*/\s*\d+)+))?")


def record_drops(text):
    """(housing, cavity) pairs a cell names: 'DP-DCU 4 / 5', 'DP-DCU-B 5-8', 'DP-ICU-A 1'."""
    out = []
    for housing, a, b, slashes in _DROP.findall(text or ""):
        if b:
            out += [(housing, str(n)) for n in range(int(a), int(b) + 1)]
        elif slashes:
            out += [(housing, a)] + [(housing, n) for n in re.findall(r"\d+", slashes)]
        else:
            out.append((housing, a))
    return out


# --------------------------------------------------------------------------------------------
# The checks
# --------------------------------------------------------------------------------------------
class Report:
    def __init__(self, board, verbose):
        self.board, self.verbose = board, verbose
        self.mismatches, self.notes, self.checked = [], [], 0

    def ok(self, what):
        self.checked += 1
        if self.verbose:
            print("  ok   %s" % what)

    def bad(self, ref, pin, expected, got):
        self.checked += 1
        line = "%s:%s:%s expected %s got %s" % (self.board, ref, pin, expected, got)
        self.mismatches.append(line)
        print(line)

    def note(self, text):
        self.notes.append(text)
        print("note %s: %s" % (self.board, text))


def same_name(sym, ds):
    """A symbol pin name against a datasheet pin name: equal after normalising, or in one
    NAME_CLASSES set, or any '/'-separated part equal ('TX' matches 'D6/TX')."""
    def norm(s):
        s = s.strip().upper().replace("−", "-").replace("–", "-").replace(" ", "")
        s = re.sub(r"^[12](?=(IN[+-]|OUT)$)", "", s)      # 1IN+, 2OUT -> IN+, OUT
        return s
    a, b = {norm(x) for x in sym.split("/")}, {norm(x) for x in ds.split("/")}
    if a & b:
        return True
    for cls in NAME_CLASSES:
        if a & cls and b & cls:
            return True
    return False


def check_pin_on_net(rep, nl, ref, num, label, expected, far_end):
    """One record pin: the pad (ref, num) must be on `expected`, reaching `far_end`."""
    got = nl.net(ref, num)
    where = "%s(pin %s)" % (num, label)
    if got is None:
        rep.bad(ref, where, expected, "unconnected")
        return False
    if bare(got) != expected:
        rep.bad(ref, where, expected, bare(got))
        return False
    if far_end:
        target = nl.find_pin(far_end)
        if target is None:
            rep.bad(ref, where, "%s reaching %s" % (expected, far_end), "no such pin on the sheet")
            return False
        seen = reach(nl, got, set(), False)
        tnet = nl.net_of.get(target)
        if tnet not in seen:
            rep.bad(ref, where, "%s reaching %s" % (expected, far_end), "%s does not reach it" % bare(got))
            return False
        via = path(seen, tnet)
        rep.ok("%s %s = %s -> %s%s" % (ref, where, expected, far_end, (" via " + via) if via else ""))
        return True
    rep.ok("%s %s = %s" % (ref, where, expected))
    return True


def check_processor(rep, nl, cfg, rows):
    """Teensy pads and expander ports against teensy_pin, channel by channel."""
    sock, exp = cfg["teensy"], cfg.get("expander")
    expect, expect_x = EXPECT.get(rep.board, {}), EXPECT_EXPANDER.get(rep.board, {})
    claimed_pads, claimed_ports = {}, {}
    processor_nets = {}                      # channel -> {net: (pin label, record words)}
    for row in rows:
        cid = row["id"]
        pins = record_pins(row.get("teensy_pin", ""))
        ports = record_xports(row.get("teensy_pin", ""), exp) if exp else []
        # a cell that names a second expander (Y11, D-577: "U13 P02") is read on that one
        m_exp = re.search(r"\b(U\d+) P\d{2}\b", _COMMENT.sub(" ", row.get("teensy_pin", "")))
        exp_row = m_exp.group(1) if (exp and m_exp and m_exp.group(1) in nl.pins) else exp
        pin_words = record_pin_words(row.get("teensy_pin", ""))
        want, want_x = expect.get(cid), expect_x.get(cid, [])
        nets = {}
        if want is None:
            if pins:
                rep.bad(cid, "teensy_pin", "an EXPECT entry in check.py for pins %s" % ",".join(pins), "none")
            continue
        if len(pins) != len(want):
            rep.bad(cid, "teensy_pin", "%d pins in check.py's EXPECT (%s)" % (len(want), ", ".join(e if isinstance(e, str) else e[0] for e in want)),
                    "%d in the record (%s)" % (len(pins), ", ".join(pins)))
            continue
        for pin, entry in zip(pins, want):
            net, far = (entry, None) if isinstance(entry, str) else entry
            pad = TEENSY_PAD_OF.get(pin)
            if pad is None:
                rep.bad(cid, pin, "a Teensy 4.1 edge pin", "pin %s is not on the socket" % pin)
                continue
            if pad in claimed_pads:
                rep.bad(sock, "%s(pin %s)" % (pad, pin), "one channel", "%s and %s" % (claimed_pads[pad], cid))
            claimed_pads[pad] = cid
            if check_pin_on_net(rep, nl, sock, pad, pin, net, far):
                nets[nl.net(sock, pad)] = ("pin " + pin, pin_words.get(pin, set()))
        if exp:
            if len(ports) != len(want_x):
                rep.bad(cid, "teensy_pin", "%d expander ports in check.py's EXPECT_EXPANDER" % len(want_x),
                        "%d in the record (%s)" % (len(ports), ", ".join(ports)))
            else:
                for (exp_row, port), (net, far) in zip(ports, want_x):
                    if exp_row not in nl.pins:
                        rep.bad(exp_row, port, "an expander %s on the sheet" % exp_row, "none")
                        continue
                    pnum = None
                    for num, (name, _t) in nl.pins.get(exp_row, {}).items():
                        if name == port:
                            pnum = num
                    if pnum is None:
                        rep.bad(exp_row, port, "a port pin named %s" % port, "none")
                        continue
                    key = port if exp_row == exp else exp_row + " " + port
                    if key in claimed_ports:
                        rep.bad(exp_row, port, "one channel", "%s and %s" % (claimed_ports[key], cid))
                    claimed_ports[key] = cid
                    if check_pin_on_net(rep, nl, exp_row, pnum, port, net, far):
                        nets[nl.net(exp_row, pnum)] = (exp_row + " " + port, set())
        processor_nets[cid] = nets
    # Pads the sheet wires that no channel claims, and the DCU's self-naming pads (24_WIN_IN2).
    for pad, label in TEENSY_PADS.items():
        net = nl.net(sock, pad)
        name = nl.pin_name(sock, pad)
        m = re.match(r"(\d+)_", name or "")
        if m and m.group(1) != label:
            rep.bad(sock, pad, "a pin name starting %s_ (the card's pin for this pad)" % label, name)
        if label in ("GND", "3V3", "VIN"):
            want = {"GND": "GND", "3V3": "+3V3", "VIN": "+5V"}[label]
            if net != want:
                rep.bad(sock, "%s(%s)" % (pad, label), want, net or "unconnected")
            else:
                rep.ok("%s %s(%s) = %s" % (sock, pad, label, net))
            continue
        if net is not None and pad not in claimed_pads:
            rep.note("%s pad %s (pin %s) is wired to %s but no channel's teensy_pin names pin %s" % (sock, pad, label, bare(net), label))
    if exp:
        for num, (name, _t) in sorted(nl.pins.get(exp, {}).items(), key=lambda kv: int(kv[0])):
            if re.match(r"P[01][0-7]$", name) and name not in claimed_ports and nl.net(exp, num) is not None:
                rep.note("%s port %s is wired to %s but no channel names it" % (exp, name, bare(nl.net(exp, num))))
    return processor_nets


def _drops(cfg):
    """(housing, connector, first cavity, pins) for each board-edge connector: pin n is cavity
    first + n - 1. A plain {housing: connector} is pin n = cavity n, every pin."""
    d = cfg["drops"]
    if isinstance(d, dict):
        return [(h, c, 1, None) for h, c in d.items()]
    return [(t[0], t[1], int(t[2]), t[3] if len(t) > 3 else None) for t in d]


def _skipped(cfg, conn):
    """Pins of a board-edge connector that carry no cavity of their own (Y99: the Micro-Fit's 1-4, the feeds on J3):
    {pin: None} must be unconnected, {pin: partner} must sit on its partner pin's net (Y100: a seat line on two pins)."""
    for t in cfg["drops"] if not isinstance(cfg["drops"], dict) else ():
        if t[1] == conn and len(t) > 4:
            return dict(t[4]) if isinstance(t[4], dict) else {p: None for p in t[4]}
    return {}


def check_drops(rep, nl, cfg, rows, cavities, processor_nets):
    """Board-edge connectors against at_the_drop and the cavities table."""
    stop = {cfg["teensy"], cfg.get("expander")} - {None}
    by_pin = {}
    for row in rows:
        for housing, cav in record_drops(row.get("at_the_drop", "")):
            by_pin.setdefault((housing, cav), []).append(row)
    # Cavities whose src names a channel (DP-DCU-C 1-4 -> SN16) count as that channel's drops.
    ids = {r["id"]: r for r in rows}
    housings = {t[0] for t in _drops(cfg)}
    for c in cavities:
        if c["housing"] in housings:
            for m in re.findall(r"\b(?:IC|SN)\d\d\b", c.get("src", "") + " " + c.get("circuit", "")):
                if m in ids and ids[m] not in by_pin.setdefault((c["housing"], c["cav"]), []):
                    by_pin[(c["housing"], c["cav"])].append(ids[m])
    for housing, conn, lo, count in _drops(cfg):
        if conn not in nl.pins:
            rep.bad(conn, "-", "connector %s for %s" % (conn, housing), "no such part on the sheet")
            continue
        states = {c["cav"]: c["state"] for c in cavities if c["housing"] == housing}
        skip = _skipped(cfg, conn)
        for num in sorted(nl.pins[conn], key=int):
            net = nl.net(conn, num)
            if num in skip:
                partner = skip[num]
                if partner is None and net is None:
                    rep.ok("%s pin %s not fitted (its cavity lands on another connector)" % (conn, num))
                elif partner is None:
                    rep.bad(conn, num, "unconnected - not fitted, the cavity is another connector's", bare(net))
                elif net is not None and net == nl.net(conn, partner):
                    rep.ok("%s pin %s partners pin %s on %s" % (conn, num, partner, bare(net)))
                else:
                    rep.bad(conn, num, "the net of its partner pin %s (%s)" % (partner, bare(nl.net(conn, partner)) or "unconnected"),
                            bare(net) if net else "unconnected")
                continue
            cav = str(int(num) + lo - 1)
            if count is not None and int(num) > count:
                state = None if net is not None else "PLUG"
            else:
                state = states.get(cav)
            claimants = by_pin.get((housing, cav), []) if count is None or int(num) <= count else []
            pin = "%s(%s %s)" % (num, housing, cav)
            if count is not None and int(num) > count:
                if net is not None:
                    rep.note("%s pin %s is beyond the %d cavities it carries (%s %s-%s) and wired to %s"
                             % (conn, num, count, housing, lo, lo + count - 1, bare(net)))
                else:
                    rep.ok("%s pin %s unconnected, beyond the cavities it carries" % (conn, num))
                continue
            if state is None:
                rep.note("%s pin %s: no cavity row %s %s in the record" % (conn, num, housing, cav))
            elif state == "PLUG":
                if net is not None and not claimants:
                    rep.bad(conn, pin, "unconnected (the cavity is a sealing plug no channel names)", bare(net))
                elif net is not None:
                    rep.note("%s pin %s is wired to %s behind a sealing plug - %s's footprint-only stage" % (
                        conn, pin, bare(net), ",".join(r["id"] for r in claimants)))
                else:
                    rep.ok("%s %s unconnected, a plug" % (conn, pin))
            elif net is None:
                live = [r for r in claimants if record_pins(r.get("teensy_pin", ""))]
                if live:
                    rep.bad(conn, pin, "wired (%s names it)" % ",".join(r["id"] for r in live), "unconnected")
                elif claimants:
                    rep.note("%s pin %s is unconnected; %s names the cavity (%s) but has no processor pin" % (
                        conn, pin, ",".join(r["id"] for r in claimants), state))
                else:
                    rep.note("%s pin %s is unconnected; the record has the cavity %s (%s)" % (conn, pin, state, states and "no channel names it"))
            else:
                rep.ok("%s %s = %s (%s)" % (conn, pin, bare(net), state))
            for row in claimants:
                if net is None:
                    continue
                if row.get("kind") == "power" or not processor_nets.get(row["id"]) or bare(net).startswith("+") or bare(net) in ("GND", "PGND"):
                    # a rail or a ground the channel's cavity carries (Y99: the servo rail, +5V_PNL): no front end
                    rep.ok("%s %s wired for %s (%s, no front end to walk)" % (conn, pin, row["id"], row.get("kind")))
                    continue
                targets = processor_nets[row["id"]]
                seen = reach(nl, net, stop, True)
                # where the record's words tell the channel's pins apart, the cavity must land
                # on the pin whose words match its circuit best (DRV up on "DRV up", not "DRV down")
                cav_words = words(next((c["circuit"] for c in cavities if c["housing"] == housing and c["cav"] == cav), ""))
                score = {n: len(cav_words & w) for n, (_l, w) in targets.items()}
                hits = sorted(((-score[n], seen[n][2], n) for n in targets if n in seen))
                if not hits:
                    rep.bad(conn, pin, "a path to %s's processor pins (%s)" % (row["id"], ",".join(bare(n) for n in sorted(targets))),
                            "%s reaches none of them" % bare(net))
                    continue
                hit = hits[0][2]
                label = targets[hit][0]
                best = max(score.values())
                if best and score[hit] < best:
                    want = ", ".join("%s (%s)" % (targets[n][0], bare(n)) for n, s in sorted(score.items()) if s == best)
                    rep.bad(conn, pin, "%s - the record's words for the cavity" % want, "%s (%s)" % (label, bare(hit)))
                else:
                    rep.ok("%s %s reaches %s %s at %s via %s" % (conn, pin, row["id"], label, bare(hit), path(seen, hit) or "direct"))


def check_ribbon(rep, nl, cfg, ribbon):
    """The ribbon header (26-way since D-458) against panel_ribbon: pin n is on the conductor's signal net."""
    hdr = cfg["ribbon"]
    on_dcu = rep.board == "cu-carrier"
    for row in ribbon:
        pin, sig = row["pin"], row["signal"]
        net = nl.net(hdr, pin)
        want = sig if sig.startswith("+") or sig == "GND" else sig
        if sig == "AGND" and on_dcu:
            want = "GND"                  # "analog ground, joined to GND at the carrier"
        if net is None:
            rep.bad(hdr, pin, want, "unconnected")
        elif bare(net) != want:
            rep.bad(hdr, pin, want, bare(net))
        else:
            rep.ok("%s %s = %s" % (hdr, pin, want))
    for num in nl.pins.get(hdr, {}):
        if num == "MP":                                 # an FFC connector's mounting tabs (Y102, block 02.31)
            continue
        if num not in {r["pin"] for r in ribbon} and nl.net(hdr, num) is not None:
            rep.bad(hdr, num, "no conductor (panel_ribbon has no pin %s)" % num, bare(nl.net(hdr, num)))


_CARRIER_PIN = re.compile(r"\bJ(\d+)(?:\s*-\s*J(\d+))?\s+pin\s+(\d+)")
_RIBBON_LINE = re.compile(r"\bpanel_ribbon\s+(\d+)")


def check_relay(rep, nl, cfg, cavities, ribbon):
    """A board with no processor (the upper connector board): every cavity of each housing on its
    receptacle pin - wired when the record has it LIVE or CAPPED, bare when a PLUG - on a net of
    its own (no two cavities joined, so a return never shares another's conductor), and reaching
    what its src_note names: 'the carrier's J6 pin 1' / 'J6-J8 pin 2' on this board's header for
    that carrier header, pin for pin; 'panel_ribbon 3' on the straight-through header's same pin,
    the net named as panel_ribbon names the line."""
    signal = {r["pin"]: r["signal"] for r in ribbon}
    for housing, (conn, far) in cfg["relay"].items():
        rows = sorted((c for c in cavities if c["housing"] == housing), key=lambda c: int(c["cav"]))
        if conn not in nl.pins:
            rep.bad(conn, "-", "connector %s for %s" % (conn, housing), "no such part on the sheet")
            continue
        if not rows:
            rep.bad(conn, "-", "cavity rows for %s in the record" % housing, "none")
            continue
        owner = {}
        carried = set()
        for c in rows:
            cav, state = c["cav"], c["state"]
            pin = "%s(%s %s)" % (cav, housing, cav)
            net = nl.net(conn, cav)
            if state == "PLUG":
                if net is None:
                    rep.ok("%s %s unconnected, a plug" % (conn, pin))
                else:
                    rep.bad(conn, pin, "unconnected (the cavity is a sealing plug)", bare(net))
                continue
            if net is None:
                rep.bad(conn, pin, "wired (the cavity is %s)" % state, "unconnected")
                continue
            if net in owner:
                rep.bad(conn, pin, "a net of its own", "%s, joined to cavity %s" % (bare(net), owner[net]))
            owner[net] = cav
            carried.add(net)
            note = c.get("src_note", "")
            if isinstance(far, dict):
                hits = []
                for a, b, p in _CARRIER_PIN.findall(note):
                    for n in range(int(a), int(b or a) + 1):
                        hits.append(("J%d" % n, p))
                if not hits:
                    rep.bad(conn, pin, "a carrier header pin in src_note", repr(note))
                for carrier_ref, p in hits:
                    hdr = far.get(carrier_ref)
                    if hdr is None:
                        rep.bad(conn, pin, "a header on this board for the carrier's %s" % carrier_ref, "none in check.py")
                    elif nl.net(hdr, p) != net:
                        rep.bad(hdr, p, "%s (%s %s, to the carrier's %s pin %s)" % (bare(net), housing, cav, carrier_ref, p),
                                bare(nl.net(hdr, p) or "") or "unconnected")
                    else:
                        rep.ok("%s %s = %s -> %s.%s (the carrier's %s pin %s)" % (conn, pin, bare(net), hdr, p, carrier_ref, p))
            else:
                lines = _RIBBON_LINE.findall(note)
                if len(lines) != 1 or lines[0] not in signal:
                    rep.bad(conn, pin, "one panel_ribbon line in src_note", repr(note))
                    continue
                want = signal[lines[0]]
                if bare(net) != want:
                    rep.bad(conn, pin, "%s (panel_ribbon %s)" % (want, lines[0]), bare(net))
                elif nl.net(far, cav) != net:
                    rep.bad(far, cav, "%s, straight through from %s %s" % (want, conn, cav),
                            bare(nl.net(far, cav) or "") or "unconnected")
                else:
                    rep.ok("%s %s = %s (panel_ribbon %s) -> %s.%s" % (conn, pin, want, lines[0], far, cav))
        for num in nl.pins[conn]:
            if num not in {c["cav"] for c in rows} and nl.net(conn, num) is not None:
                rep.bad(conn, num, "no cavity row %s %s in the record" % (housing, num), bare(nl.net(conn, num)))
        for hdr in (far.values() if isinstance(far, dict) else [far]):
            for num in nl.pins.get(hdr, {}):
                n = nl.net(hdr, num)
                if n is not None and n not in carried:
                    rep.bad(hdr, num, "a net one of %s's cavities carries" % housing, bare(n))


def parts_on(nl, net, pfx=None):
    return [(ref, num, name) for ref, num, name in nl.nets.get(net, []) if pfx is None or prefix(ref) == pfx]


def key_name(nl, ref):
    v = nl.comps.get(ref, {}).get("value", "")
    return re.sub(r"^(key|encoder)\s*-\s*", "", v).strip().lower()


def _side(text):
    """A panel_side cell without its parentheses and its ' - ' commentary."""
    t = re.sub(r"\([^()]*\)", " ", text or "")
    return re.sub(r"\s+", " ", t.split(" - ")[0]).strip()


def _key(k):
    return re.sub(r"[\s-]+", " ", k.strip().lower())


def key_contacts(nl, ref):
    """{pin on the diode side: (key name, pin on the column side)} for one matrix switch: a plain
    key's two pins either way round, or a window switch's poles (D-492) - COM_n to its diode and
    whichever of UP_n / DN_n is wired to the column, the key named '<value> up' or '<value> down'."""
    # a lit key (Y99, D-718: SW_Push_LED) - its stem LED's pins are not contacts
    pins = {n: v for n, v in nl.pins.get(ref, {}).items() if v[0] not in ("K", "A", "LED+", "LED-")}
    base = _key(key_name(nl, ref))
    if len(pins) == 2:
        a, b = list(pins)
        return {a: (base, b), b: (base, a)}
    out = {}
    for num, (pname, _t) in pins.items():
        m = re.match(r"COM_(\d+)$", pname)
        if not m:
            continue
        wired = [(n2, pn2) for n2, (pn2, _t2) in pins.items()
                 if re.match(r"(UP|DN)_%s$" % m.group(1), pn2) and nl.net(ref, n2) is not None]
        if len(wired) == 1:
            out[num] = ("%s %s" % (base, "up" if wired[0][1].startswith("UP") else "down"), wired[0][0])
    return out


def board_keys(nl):
    """{key name: (row net, column net, ref)} for every key reached row -> diode K..A -> switch -> column."""
    out = {}
    for ref in nl.comps:
        if prefix(ref) != "SW" or nl.comps[ref]["value"].lower().startswith("encoder"):
            continue
        for snum, (kname, cnum) in key_contacts(nl, ref).items():
            anet = nl.net(ref, snum)
            ds = parts_on(nl, anet, "D") if anet else []
            if len(ds) != 1 or ds[0][2] != "A":
                continue
            knum = [n for n, (pn, _t) in nl.pins[ds[0][0]].items() if pn == "K"]
            out[kname] = (bare(nl.net(ds[0][0], knum[0]) or "") if knum else "", bare(nl.net(ref, cnum) or ""), ref)
    return out


def _plate(t):
    """(housing, header, first cavity) from a plate config: header pin n is cavity first + n - 1
    (D-582: the CUR's lines are DP-DCU 36-47 in the Control Unit's one plug; before it DP-DCU-E 1-12)."""
    return t[0], t[1], int(t[2]) if len(t) > 2 else 1


def _in_plate(c, housing, lo):
    return c["housing"] == housing and lo <= int(c["cav"]) <= lo + 11


def _pin(cav, lo):
    return str(int(cav) - lo + 1)


def plate_keys(cavities, housing, signal, lo=1):
    """{key name: (header pin, the panel_ribbon signal it carries)} for each '... - the <name> key'
    cavity."""
    out = {}
    for c in cavities:
        if not _in_plate(c, housing, lo):
            continue
        m = re.search(r"\bthe ([\w -]+?) key\b", c.get("circuit", ""))
        lines = _RIBBON_LINE.findall(c.get("src_note", ""))
        if m and len(lines) == 1:
            out[_key(m.group(1))] = (_pin(c["cav"], lo), signal.get(lines[0]))
    return out


def check_plate(rep, nl, cfg, cavities, ribbon):
    """The plate header (D-492): pin n is DP-DCU-E cavity n, on the net of the panel_ribbon line its
    src_note names - the same net as that ribbon pin on J1 (AGND stays AGND on the panel)."""
    housing, conn, lo = _plate(cfg["plate"])
    hdr = cfg["ribbon"]
    signal = {r["pin"]: r["signal"] for r in ribbon}
    rows = sorted((c for c in cavities if _in_plate(c, housing, lo)), key=lambda c: int(c["cav"]))
    if conn not in nl.pins:
        rep.bad(conn, "-", "the plate header for %s" % housing, "no such part on the sheet")
        return
    if not rows:
        rep.bad(conn, "-", "cavity rows for %s in the record" % housing, "none")
        return
    for c in rows:
        cav = c["cav"]
        pin = _pin(cav, lo)
        lines = _RIBBON_LINE.findall(c.get("src_note", ""))
        if len(lines) != 1 or lines[0] not in signal:
            rep.bad(conn, pin, "one panel_ribbon line in %s %s's src_note" % (housing, cav), repr(c.get("src_note", "")))
            continue
        want = signal[lines[0]]
        got = nl.net(conn, pin)
        if got is None or bare(got) != want:
            rep.bad(conn, "%s(%s %s)" % (pin, housing, cav), "%s (panel_ribbon %s)" % (want, lines[0]), bare(got) or "unconnected")
        elif nl.net(hdr, lines[0]) != got:
            rep.bad(conn, "%s(%s %s)" % (pin, housing, cav), "the same net as %s %s" % (hdr, lines[0]), bare(nl.net(hdr, lines[0])) or "unconnected")
        else:
            rep.ok("%s %s(%s %s) = %s = %s %s" % (conn, pin, housing, cav, want, hdr, lines[0]))
    for num in nl.pins[conn]:
        if num not in {_pin(c["cav"], lo) for c in rows} and nl.net(conn, num) is not None:
            rep.bad(conn, num, "no cavity row %s %s in the record" % (housing, int(num) + lo - 1), bare(nl.net(conn, num)))


def check_panel(rep, nl, cfg, ribbon, cavities=()):
    """What hangs off each conductor on the panel, and the matrix diodes' orientation. A key the
    record puts on the left plate is held to the plate header instead: a DP-DCU-E cavity names it
    ('the hatch key') on the column the record gives it, and the header carries the row too."""
    hdr = cfg["ribbon"]
    housing, plate, lo = _plate(cfg["plate"]) if cfg.get("plate") else (None, None, 1)
    signal = {r["pin"]: r["signal"] for r in ribbon}
    pkeys = plate_keys(cavities, housing, signal, lo) if housing else {}
    found = board_keys(nl)
    placed = set()
    for row in ribbon:
        sig, side, pin = row["signal"], row["panel_side"], row["pin"]
        net = nl.net(hdr, pin)
        if net is None:
            continue
        if plate:
            for cav in re.findall(r"\b%s\s+(\d+)" % re.escape(housing), side):
                hp = _pin(cav, lo)
                if nl.net(plate, hp) == net:
                    rep.ok("%s %s: on %s %s (%s %s)" % (hdr, sig, plate, hp, housing, cav))
                else:
                    rep.bad(plate, hp, "%s (panel_ribbon %s names %s %s)" % (sig, pin, housing, cav), bare(nl.net(plate, hp)) or "unconnected")
        m = re.match(r"keys:\s*(.*)", side)
        enc = re.match(r"(.*?)\s*encoder\s+(A|B|push)\b", _side(side), re.I)
        if m:
            want = [_key(k) for k in _side(m.group(1)).split("·")]
            for i, k in enumerate(want, 1):
                col = "COL%d" % i
                if k == "spare":
                    extra = [n for n, (r, c, _ref) in found.items() if r == sig and c == col]
                    if extra:
                        rep.bad(hdr, pin, "nothing at %s / %s (a spare)" % (sig, col), ", ".join(extra))
                    else:
                        rep.ok("%s %s: %s spare" % (hdr, sig, col))
                elif k in found:
                    placed.add(k)
                    r, c, ref = found[k]
                    if r != sig or c != col:
                        rep.bad(ref, "-", "key '%s' at %s / %s" % (k, sig, col), "%s / %s" % (r, c))
                    else:
                        rep.ok("%s %s: key '%s' (%s) via its diode to %s" % (hdr, sig, k, ref, col))
                elif k in pkeys and plate:
                    cav, csig = pkeys[k]
                    rnets = {nl.net(plate, n) for n in nl.pins.get(plate, {})}
                    if csig != col:
                        rep.bad(plate, cav, "key '%s' on %s (%s %s)" % (k, col, housing, cav), csig)
                    elif bare(nl.net(plate, cav) or "") != col:
                        rep.bad(plate, cav, "%s for the plate's key '%s'" % (col, k), bare(nl.net(plate, cav)) or "unconnected")
                    elif net not in rnets:
                        rep.bad(plate, "-", "%s on the plate header for its key '%s'" % (sig, k), "not on %s" % plate)
                    else:
                        rep.ok("%s %s: key '%s' on the left plate, %s %s = %s" % (hdr, sig, k, plate, cav, col))
                else:
                    rep.bad(hdr, pin, "key '%s' at %s / %s" % (k, sig, col),
                            "not on this board (keys found: %s) nor named by a %s cavity" % (", ".join(sorted(found)) or "none", housing))
        elif enc and not side.startswith("encoder commons"):
            name, phase = enc.group(1).strip().lower(), enc.group(2)
            if phase.lower() == "push":
                hits = [(r, n, pn) for r, n, pn in parts_on(nl, net, "SW") if key_name(nl, r) == name and pn in ("S1", "S2")]
                other = [n for r, n0, pn in hits for n, (pn2, _t) in nl.pins[r].items() if pn2 in ("S1", "S2") and n != n0]
                ok = bool(hits) and all(nl.net(hits[0][0], n) == "GND" for n in other) and other
                if ok:
                    rep.ok("%s %s: %s encoder push, the other side on GND" % (hdr, sig, name))
                else:
                    rep.bad(hdr, pin, "%s encoder push (S1 / S2) between %s and GND" % (name, sig),
                            ", ".join("%s.%s" % (r, pn) for r, n, pn in parts_on(nl, net)) or "nothing")
            else:
                hits = [(r, n, pn) for r, n, pn in parts_on(nl, net, "SW") if key_name(nl, r) == name and pn == phase.upper()]
                if hits:
                    rep.ok("%s %s: %s encoder %s" % (hdr, sig, name, phase.upper()))
                else:
                    rep.bad(hdr, pin, "%s encoder pin %s on %s" % (name, phase.upper(), sig), ", ".join("%s.%s" % (r, pn) for r, n, pn in parts_on(nl, net)) or "nothing")
        elif side.startswith("encoder commons"):
            encs = [r for r in nl.comps if r.startswith("SW") and nl.comps[r]["value"].lower().startswith("encoder")]
            for r in encs:
                cnum = [n for n, (pn, _t) in nl.pins[r].items() if pn == "C"]
                if not cnum or nl.net(r, cnum[0]) != net:
                    rep.bad(r, "C", "on %s" % sig, bare(nl.net(r, cnum[0]) if cnum else None) or "unconnected")
                else:
                    rep.ok("%s %s: %s common" % (hdr, sig, key_name(nl, r)))
        elif "thumbstick" in side and "left plate" not in side:
            want = {"X wiper": ["X_WIPER"], "Y wiper": ["Y_WIPER"], "push switch": ["SW_A", "SW_B"],
                    "pot supply": ["X_VCC", "Y_VCC"], "pot ground": ["X_GND", "Y_GND"]}
            for phrase, pins in want.items():
                if phrase in side:
                    names = {pn for r, n, pn in parts_on(nl, net, "U")}
                    if names & set(pins):
                        rep.ok("%s %s: thumbstick %s" % (hdr, sig, "/".join(sorted(names & set(pins)))))
                    else:
                        rep.bad(hdr, pin, "thumbstick %s on %s" % ("/".join(pins), sig), ", ".join(sorted(names)) or "nothing")
        elif side.startswith("the screen's"):
            # Y99 (SN34): each SPI line and the reset straight to the panel flex's pin of that name (S-655 p.7)
            word = {"D/C": "RS", "chip select": "CS", "SDA": "SDA", "SCL": "SCL", "reset": "RESET"}
            m2 = re.match(r"the screen's (D/C|chip select|SDA|SCL|reset)", side)
            want = word.get(m2.group(1)) if m2 else None
            hits = [r for r, n, pn in parts_on(nl, net, "J") if pn == want and r != hdr]
            if want and hits:
                rep.ok("%s %s: the screen's %s (%s)" % (hdr, sig, want, hits[0]))
            elif want:
                rep.bad(hdr, pin, "the screen flex's %s on %s" % (want, sig), ", ".join("%s.%s" % (r, pn) for r, n, pn in parts_on(nl, net)) or "nothing")
        elif "column" in side:
            keys = sorted(k for k, (r, c, _ref) in found.items() if c == sig)
            rep.ok("%s %s: keys %s" % (hdr, sig, ", ".join(keys) or "none on this board"))
    for k, (r, c, ref) in sorted(found.items()):
        if k not in placed:
            rep.bad(ref, "-", "only the record's keys on the board", "also '%s' at %s / %s" % (k, r, c))
    # every matrix diode, whichever row it is on: K on a row, A to one switch contact whose
    # column side is a COL net
    for ref in nl.comps:
        if prefix(ref) != "D" or len(nl.pins.get(ref, {})) != 2:
            continue
        if not any(re.match(r"ROW\d$", bare(nl.net(ref, n) or "")) or re.match(r"COL\d$", bare(nl.net(ref, n) or ""))
                   for n in nl.pins[ref]) and any(bare(nl.net(ref, n) or "") == "GND" for n in nl.pins[ref]):
            continue                    # a clamp to ground (the pockets' TVS, D-738), not a matrix diode
        knum = [n for n, (pn, _t) in nl.pins[ref].items() if pn == "K"]
        anum = [n for n, (pn, _t) in nl.pins[ref].items() if pn == "A"]
        if not knum or not anum:
            continue
        knet, anet = bare(nl.net(ref, knum[0]) or ""), nl.net(ref, anum[0])
        if not re.match(r"ROW\d$", knet):
            rep.bad(ref, knum[0], "K on a ROW net", knet or "unconnected")
        sws = parts_on(nl, anet, "SW") if anet else []
        cols = []
        # one key on the diode, or (Y99, D-718) a rocker end's two switches in parallel: one name, one column
        if sws and len({key_name(nl, r) for r, _n, _p in sws}) == 1:
            for r, n, _p in sws:
                kc = key_contacts(nl, r).get(n)
                cols.append(bare(nl.net(r, kc[1]) or "") if kc else "")
            cols = sorted(set(cols))
        if not sws or len(cols) != 1 or not re.match(r"COL\d$", cols[0]):
            rep.bad(ref, anum[0], "A to one key whose other pin is a COL net", bare(anet) if anet else "unconnected")
        else:
            rep.ok("%s K on %s, A to %s.%s -> %s" % (ref, knet, sws[0][0], sws[0][2], cols[0]))


def check_lights(rep, nl, cfg):
    """panel_lights (Y98, D-718): each of the driver's OUTn - a row with an LED reaches one LED cathode (or, OUT36, the
    backlight switch's gate through two-pin parts); a row with none is not wired."""
    drv, table = cfg["lights"]
    rows = read_csv(table)
    if drv not in nl.pins:
        rep.bad(drv, "-", "the light driver %s" % drv, "no such part on the sheet")
        return
    by_name = {name: num for num, (name, _t) in nl.pins[drv].items()}
    for row in rows:
        out = row["id"]
        num = by_name.get(out)
        if num is None:
            rep.bad(drv, out, "a pin named %s" % out, "none")
            continue
        net = nl.net(drv, num)
        lit = bool(row.get("led", "").strip())
        if not lit:
            if net is not None:
                rep.bad(drv, out, "unconnected (panel_lights %s lights nothing)" % out, bare(net))
            else:
                rep.ok("%s %s unused, as panel_lights" % (drv, out))
            continue
        if net is None:
            rep.bad(drv, out, "wired to what panel_lights %s lights (%s)" % (out, row["lights"]), "unconnected")
            continue
        seen = reach(nl, net, {drv}, False)
        ends = []
        for n2 in seen:
            for r, pnum, pn in nl.nets.get(n2, []):
                if r != drv and pn in ("K", "LED-", "G"):
                    ends.append("%s.%s" % (r, pn))
                elif r != drv and pnum == "2" and prefix(r) == "J":
                    ends.append("%s.%s" % (r, pn))       # a pocket glow lead: the far LED's cathode
        if ends:
            rep.ok("%s %s (%s) reaches %s" % (drv, out, row["lights"], ", ".join(sorted(ends))))
        else:
            rep.bad(drv, out, "an LED cathode for %s" % row["lights"], "%s reaches none" % bare(net))


def check_can_term(rep, nl, cfg):
    """A CAN bus end (D-682): the resistors between H and L, directly or split through one centre node, sum to
    120 ohm (118-122)."""
    h, l = [next((n for n in nl.nets if bare(n) == want), want) for want in cfg["can_term"]]
    def rs(net):
        return [(r, n) for r, n, _p in nl.nets.get(net, []) if prefix(r) == "R" and len(nl.pins.get(r, {})) == 2]
    best = None
    for r1, n1 in rs(h):
        o1 = [x for x in nl.pins[r1] if x != n1][0]
        mid = nl.net(r1, o1)
        if mid == l:
            best = ohms(nl.comps[r1]["value"])
            break
        for r2, n2 in rs(l):
            o2 = [x for x in nl.pins[r2] if x != n2][0]
            if nl.net(r2, o2) == mid and r2 != r1:
                a, b = ohms(nl.comps[r1]["value"]), ohms(nl.comps[r2]["value"])
                if a is not None and b is not None:
                    best = a + b
    if best is not None and 118 <= best <= 122:
        rep.ok("%s / %s terminated, %.1f ohm" % (h, l, best))
    else:
        rep.bad("-", "%s / %s" % (h, l), "a 120 ohm terminator across the bus (D-682)", "%s" % ("%.1f ohm" % best if best else "none"))


def check_passthrough(rep, nl, cfg):
    """The pocket board (Y99, D-719): every pin of the front socket on the same net as the back socket's pin of that
    number - CC1 to CC1, CC2 to CC2 - and the two CC lines never joined, so the far end negotiates as if plugged in."""
    a, b = cfg["passthrough"]
    for conn in (a, b):
        if conn not in nl.pins:
            rep.bad(conn, "-", "the socket %s" % conn, "no such part on the sheet")
            return
    for num in sorted(nl.pins[a]):
        na, nb = nl.net(a, num), nl.net(b, num)
        if na != nb:
            rep.bad(b, num, "%s, as %s pin %s" % (bare(na) if na else "unconnected", a, num), bare(nb) if nb else "unconnected")
        else:
            rep.ok("%s %s = %s %s (%s)" % (a, num, b, num, bare(na) if na else "unconnected"))
    if nl.net(a, "A5") is not None and nl.net(a, "A5") == nl.net(a, "B5"):
        rep.bad(a, "A5/B5", "CC1 and CC2 apart", "joined")


# The pocket strip's six wire pads (D-738): pad -> the socket's pins of that line, and the two CC lines apart
STRIP_LINES = {"1": ("VBUS", ("A4", "A9", "B4", "B9")), "2": ("GND", ("A1", "A12", "B1", "B12", "SH")),
               "3": ("CC1", ("A5",)), "4": ("CC2", ("B5",)), "5": ("D+", ("A6", "B6")), "6": ("D-", ("A7", "B7"))}


def check_strip(rep, nl, cfg):
    """The USB-C pocket strip (Y143, D-738): the socket alone, each of its lines on the wire pad of that line, CC1 and
    CC2 apart, D+ and D- each joining their two rows - the face board's J3 / J4 take the six wires pin for pin."""
    sock, pads = cfg["strip"]
    for conn in (sock, pads):
        if conn not in nl.pins:
            rep.bad(conn, "-", "the strip's %s" % conn, "no such part on the sheet")
            return
    for pad, (line, pins) in sorted(STRIP_LINES.items()):
        want = nl.net(pads, pad)
        for pin in pins:
            got = nl.net(sock, pin)
            if not want or got != want:
                rep.bad(sock, pin, "%s, on %s pad %s" % (line, pads, pad), bare(got) if got else "unconnected")
            else:
                rep.ok("%s %s on %s %s (%s)" % (sock, pin, pads, pad, line))
    if nl.net(sock, "A5") and nl.net(sock, "A5") == nl.net(sock, "B5"):
        rep.bad(sock, "A5/B5", "CC1 and CC2 apart on the strip", "joined")


# The face board's pocket ends (D-738, D-740): (strip pads, lead pads, ESD clamp, TVS, cap, glow LED, light channel,
# the lead's pins for (VBUS, GND, CC1, CC2, D+, D-) - a CC pin may repeat when the lead has one CC wire)
POCKET_ENDS = [("J3", "J5", "U3", "D9", "C7", "LED17", "LED_OUT14", ("1", "2", "3", "3", "4", "5")),
               ("J4", "J6", "U4", "D10", "C8", "LED18", "LED_OUT15", ("1", "2", "3", "4", "5", "6"))]


def check_pockets(rep, nl, cfg):
    """Each pocket's end of the face board (Y143, D-738, D-740): the strip's six wires (VBUS, GND, CC1, CC2, D+, D-)
    on the soldered lead's pins, pin for pin; D+ / D- on the ESD clamp's IO1 / IO2, its GND on ground; VBUS on the TVS
    and the cap to ground; the glow LED on its light channel."""
    for strip, lead, u, tvs, cap, led, ch, lead_pins in POCKET_ENDS:
        for r in (strip, lead, u, tvs, cap, led):
            if r not in nl.pins:
                rep.bad(r, "-", "the pocket end's %s" % r, "no such part on the sheet")
                return
        for k, lp in enumerate(lead_pins):
            a, b = nl.net(strip, str(k + 1)), nl.net(lead, lp)
            if not a or a != b:
                rep.bad(lead, lp, "%s pin %d's net" % (strip, k + 1), bare(b) if b else "unconnected")
            else:
                rep.ok("%s %d = %s %s (%s)" % (strip, k + 1, lead, lp, bare(a)))
        checks = [(u, "1", nl.net(strip, "5")), (u, "2", nl.net(strip, "6")), (u, "3", nl.net(strip, "2")),
                  (tvs, "1", nl.net(strip, "1")), (tvs, "2", nl.net(strip, "2")),
                  (cap, "1", nl.net(strip, "1")), (cap, "2", nl.net(strip, "2"))]
        for r, pin, want in checks:
            got = nl.net(r, pin)
            if not want or got != want:
                rep.bad(r, pin, bare(want) if want else "?", bare(got) if got else "unconnected")
            else:
                rep.ok("%s %s on %s" % (r, pin, bare(got)))
        if bare(nl.net(led, "1") or "") != ch:
            rep.bad(led, "1", ch, bare(nl.net(led, "1") or "unconnected"))
        else:
            rep.ok("%s on %s" % (led, ch))


def check_plate_board(rep, nl, cfg, cavities, ribbon):
    """The left plate itself (Y21, D-492). Its cable header: DP-DCU-E cavity n on pin n, on the net the
    cavity's src_note panel_ribbon line names, each on a net of its own. Its keys: every key a DP-DCU-E
    cavity names ('the hatch key') reached row -> 1N4148W K..A -> key -> column, on the row panel_ribbon's
    'keys:' line puts it and the column its cavity carries, both on the header, and no other key on the
    board. Its stick: the pins panel_ribbon gives the thumbstick on the plate (X / Y wiper, the push to
    GND, the pot supply, the pot ground) on those lines. Its lights: the bus lines reach a driver's SDA /
    SCL. The wink switches are check_winks' (J2, D-504)."""
    housing, conn, lo = _plate(cfg["plate_board"])
    signal = {r["pin"]: r["signal"] for r in ribbon}
    rows = sorted((c for c in cavities if _in_plate(c, housing, lo)), key=lambda c: int(c["cav"]))
    if conn not in nl.pins:
        rep.bad(conn, "-", "the plate's cable header for %s" % housing, "no such part on the sheet")
        return
    if not rows:
        rep.bad(conn, "-", "cavity rows for %s in the record" % housing, "none")
        return
    owner = {}
    for c in rows:
        cav = c["cav"]
        pin = "%s(%s %s)" % (_pin(cav, lo), housing, cav)
        got = nl.net(conn, _pin(cav, lo))
        if c["state"] == "PLUG":
            if got is None:
                rep.ok("%s %s unconnected, a plug" % (conn, pin))
            else:
                rep.bad(conn, pin, "unconnected (the cavity is a sealing plug)", bare(got))
            continue
        lines = _RIBBON_LINE.findall(c.get("src_note", ""))
        if len(lines) != 1 or lines[0] not in signal:
            rep.bad(conn, pin, "one panel_ribbon line in src_note", repr(c.get("src_note", "")))
            continue
        want = signal[lines[0]]
        if got is None or bare(got) != want:
            rep.bad(conn, pin, "%s (panel_ribbon %s)" % (want, lines[0]), bare(got) or "unconnected")
        elif got in owner:
            rep.bad(conn, pin, "a net of its own", "%s, joined to cavity %s" % (bare(got), owner[got]))
        else:
            rep.ok("%s %s = %s (panel_ribbon %s)" % (conn, pin, want, lines[0]))
        owner[got] = cav
    for num in nl.pins[conn]:
        if num not in {_pin(c["cav"], lo) for c in rows} and nl.net(conn, num) is not None:
            rep.bad(conn, num, "no cavity row %s %s in the record" % (housing, int(num) + lo - 1), bare(nl.net(conn, num)))
    on_hdr = {bare(nl.net(conn, n)) for n in nl.pins[conn] if nl.net(conn, n)}
    # the keys
    pkeys = plate_keys(cavities, housing, signal, lo)
    found = board_keys(nl)
    key_row = {}
    for r in ribbon:
        m = re.match(r"keys:\s*(.*)", r["panel_side"])
        if m:
            for k in _side(m.group(1)).split("·"):
                key_row[_key(k)] = r["signal"]
    if not pkeys:
        rep.bad(conn, "-", "the keys %s's cavities name ('the ... key')" % housing, "none in the record")
    for k, (cav, col) in sorted(pkeys.items()):
        row = key_row.get(k)
        if k not in found:
            rep.bad(conn, cav, "key '%s' on the board: %s -> diode -> key -> %s" % (k, row, col),
                    "not found (keys found: %s)" % (", ".join(sorted(found)) or "none"))
            continue
        r, c, ref = found[k]
        if r != row or c != col:
            rep.bad(ref, "-", "key '%s' at %s / %s" % (k, row, col), "%s / %s" % (r, c))
        elif row not in on_hdr or col not in on_hdr:
            rep.bad(conn, "-", "%s and %s on %s for the key '%s'" % (row, col, conn, k), "not both")
        else:
            rep.ok("key '%s' (%s) on %s / %s, %s %s" % (k, ref, row, col, housing, cav))
    for k, (r, c, ref) in sorted(found.items()):
        if k not in pkeys:
            rep.bad(ref, "-", "only the keys %s names" % housing, "also '%s' at %s / %s" % (k, r, c))
    for ref in nl.comps:
        if prefix(ref) != "D" or len(nl.pins.get(ref, {})) != 2:
            continue
        if not any(re.match(r"ROW\d$", bare(nl.net(ref, n) or "")) or re.match(r"COL\d$", bare(nl.net(ref, n) or ""))
                   for n in nl.pins[ref]) and any(bare(nl.net(ref, n) or "") == "GND" for n in nl.pins[ref]):
            continue                    # a clamp to ground (the pockets' TVS, D-738), not a matrix diode
        knum = [n for n, (pn, _t) in nl.pins[ref].items() if pn == "K"]
        anum = [n for n, (pn, _t) in nl.pins[ref].items() if pn == "A"]
        if not knum or not anum:
            continue
        knet = bare(nl.net(ref, knum[0]) or "")
        sws = parts_on(nl, nl.net(ref, anum[0]), "SW") if nl.net(ref, anum[0]) else []
        if not re.match(r"ROW\d$", knet) or len(sws) != 1:
            rep.bad(ref, knum[0], "K on a ROW net, A to one key", "%s / %d keys" % (knet or "unconnected", len(sws)))
        else:
            rep.ok("%s K on %s, A to %s" % (ref, knet, sws[0][0]))
    # the stick
    sticks = [r for r in nl.comps if {"X_WIPER", "Y_WIPER"} <= {pn for pn, _t in nl.pins[r].values()}]
    if len(sticks) != 1:
        rep.bad("-", "-", "one thumbstick (X_WIPER / Y_WIPER pins)", "%d" % len(sticks))
    else:
        st = sticks[0]
        net_of = {pn: bare(nl.net(st, num) or "") for num, (pn, _t) in nl.pins[st].items()}
        want = {"X wiper": ["X_WIPER"], "Y wiper": ["Y_WIPER"], "pot supply": ["X_VCC", "Y_VCC"],
                "pot ground": ["X_GND", "Y_GND"]}
        for r in ribbon:
            side, sig = r["panel_side"], r["signal"]
            if "thumbstick" not in side or "left plate" not in side:
                continue
            for phrase, pins in want.items():
                if phrase in side:
                    if all(net_of.get(p) == sig for p in pins):
                        rep.ok("%s %s on %s (panel_ribbon %s)" % (st, "/".join(pins), sig, r["pin"]))
                    else:
                        rep.bad(st, "/".join(pins), "%s (panel_ribbon %s, %s)" % (sig, r["pin"], phrase),
                                "/".join(net_of.get(p) or "unconnected" for p in pins))
            if "push switch" in side:
                ends = sorted([net_of.get("SW_A") or "", net_of.get("SW_B") or ""])
                other = "GND" if "to GND" in side else None
                if sig in ends and (other is None or other in ends) and ends[0] != ends[1]:
                    rep.ok("%s push between %s and %s" % (st, sig, other or "its other side"))
                else:
                    rep.bad(st, "SW_A/SW_B", "%s and %s (panel_ribbon %s)" % (sig, other, r["pin"]), "/".join(e or "unconnected" for e in ends))
    # the lights' bus
    for sig, pname in (("PNL_SDA", "SDA"), ("PNL_SCL", "SCL")):
        net = next((n for n in nl.nets if bare(n) == sig), None)
        hits = [ref for ref, _n, pn in (parts_on(nl, net, "U") if net else []) if pn == pname]
        if hits:
            rep.ok("%s reaches %s.%s" % (sig, hits[0], pname))
        else:
            rep.bad("-", sig, "the plate's LED driver %s" % pname, "nothing")


_NET_TOKEN = re.compile(r"^\s*([+\w]+)\s+-\s")


def check_cur_io(rep, nl, cfg):
    """cur_io (Y108, D-753): the CUR board's two chips pin for pin. A U1 row (OUTn) or a U2 row (its TSSOP pin) with a net
    has that net on that pin and, where it names a board part, that part on the net; a spare row's pin is unconnected."""
    for row in read_csv(cfg["cur_io"]):
        chip = row["chip"]
        if chip not in nl.pins:
            rep.bad(chip, "-", "the chip of cur_io %s" % row["id"], "no such part on the sheet")
            continue
        if chip == "U1":
            hits = [num for num, (pn, _t) in nl.pins[chip].items() if pn == row["id"].split()[1]]
            num = hits[0] if len(hits) == 1 else None
        else:
            num = row["pin"] if row["pin"] in nl.pins[chip] else None
        if num is None:
            rep.bad(chip, row["id"], "the pin cur_io names", "none")
            continue
        got, want = nl.net(chip, num), row["net"].strip()
        if not want:
            if got is None:
                rep.ok("%s %s spare, as cur_io" % (chip, row["id"]))
            else:
                rep.bad(chip, row["id"], "unconnected (cur_io: spare)", bare(got))
            continue
        if got is None or bare(got) != want:
            rep.bad(chip, row["id"], want, bare(got) or "unconnected")
            continue
        ref = row["ref"].strip()
        if ref and ref not in {r for r, _n, _p in nl.nets.get(got, [])}:
            rep.bad(chip, row["id"], "%s on %s" % (ref, want), "not on it")
        else:
            rep.ok("%s %s = %s%s" % (chip, row["id"], want, (" -> " + ref) if ref else ""))


def check_frb(rep, nl, cfg, cavities):
    """The Fuse & Relay Box's board (Y127, D-764): its plug, its fuses and its relays held to the record.
    Every DP-FRB cavity: a plugged spare has no hole, or an unconnected one (D-783); a live or reserved one's pad (on J1 / J2 / J3 by its
    contact size, pad n = cavity n) is on the net its src names - a fuse's output (pin 2), a relay's terminal (K1 / K2's
    85 through D-758's switch: the pad drives a P-channel MOSFET's gate whose drain is the relay's 86), GND for a
    return, a PMU output or a control line on a net that goes somewhere, and a capped spare's pad alone on a net of its
    own (D-826 §2). Every fuse and relay with box FRB is on the sheet, a fuse's value naming its rating."""
    by_size = {"16": "J1", "12": "J2", "8": "J3"}
    fuses = {r["id"]: r for r in read_csv("fuses.csv") if r.get("box") == "FRB"}
    relays = {r["id"]: r for r in read_csv("relays.csv") if r.get("box") == "FRB"}
    housing = cfg["frb"]
    for fid, r in fuses.items():
        if fid not in nl.comps:
            rep.bad(fid, "-", "the fuse on the sheet", "missing")
        elif (r.get("rating") or "").strip() and r["rating"].strip() not in nl.comps[fid].get("value", ""):
            rep.bad(fid, "-", "its value naming %s" % r["rating"].strip(), nl.comps[fid].get("value", ""))
        else:
            rep.ok("%s on the sheet" % fid)
    for kid in relays:
        if kid in nl.comps:
            rep.ok("%s on the sheet" % kid)
        else:
            rep.bad(kid, "-", "the relay on the sheet", "missing")
    for c in cavities:
        if c["housing"] != housing:
            continue
        cav, state = int(c["cav"]), c["state"]
        if state in ("LIVE", "RESERVED", "PLUG") and (c.get("contact") or "") == "4":
            if state != "PLUG":
                rep.bad(housing, cav, "a size-4 cavity plugged (D-765: the feed and ground on the studs)", state)
            continue
        pad = by_size.get(c.get("contact") or "")
        if pad is None or pad not in nl.pins or str(cav) not in nl.pins[pad]:
            if state == "PLUG":                          # a plugged spare carries no wire: it needs no hole (D-783)
                rep.ok("%s %d plugged, no hole" % (housing, cav))
            else:
                rep.bad(housing, cav, "a pad %s %d" % (pad, cav), "none")
            continue
        got = nl.net(pad, str(cav))
        if state == "PLUG":
            if got is None:
                rep.ok("%s %d plugged, its pad empty" % (housing, cav))
            else:
                rep.bad(housing, cav, "unconnected (plugged)", bare(got))
            continue
        if got is None:
            rep.bad(housing, cav, "a net", "unconnected")
            continue
        on = {(r_, n_) for r_, n_, _nm in nl.nets.get(got, [])}
        src = (c.get("src") or "").strip()
        m_f = re.match(r"^(F\d+)$", src)
        m_k = re.match(r"^(K\d+) (30|85|86|87a?)$", src)
        if src == "GND":
            ok = bare(got) == "GND"
            want = "GND"
        elif m_f:
            ok, want = (m_f.group(1), "2") in on, "%s's output" % m_f.group(1)
        elif m_k and m_k.group(1) in ("K1", "K2") and m_k.group(2) == "85":
            k = m_k.group(1)
            coil = nl.net(k, "86")
            gates = [r_ for r_, _n in on if r_.startswith("R")]
            ok = any((q, "1") in {(a, b) for a, b, _ in nl.nets.get(nl.net(r_, "1" if nl.net(r_, "2") == got else "2"), [])}
                     and nl.net(q, "3") == coil for r_ in gates for q in nl.comps if q.startswith("Q"))
            want = "%s's coil switch (D-758)" % k
        elif m_k:
            ok, want = (m_k.group(1), m_k.group(2)) in on, "%s terminal %s" % m_k.groups()
        elif src == "spare":                             # a capped spare's pad stands alone, for a future circuit (D-826 §2)
            ok, want = len(on) == 1, "a pad alone (spare, capped)"
        else:
            ok, want = len(on) >= 2, "a net that goes somewhere (%s)" % src
        if ok:
            rep.ok("%s %d = %s" % (housing, cav, want))
        else:
            rep.bad(housing, cav, want, "%s (%s)" % (bare(got), ", ".join(sorted("%s.%s" % x for x in on))[:120]))


def check_cur_link(rep, nl, cfg, cavities):
    """The CUR board (Y71, D-604, D-615). Its I2C link: every cavity of the housing whose lands_on names a pin of
    the pigtail's pads and whose circuit starts with a net ('PNL_SDA - ...', 'GND - ...') is on that net there, each
    a net of its own. Its keys: every switch that is not a wink or the hazard (the releases, the mirror control's
    four directions and push, the knob's push and quadrature) closes from an expander's IO pin to GND, and nothing
    else is on that line. Its bus: PNL_SDA / PNL_SCL reach every chip's SDA / SCL."""
    housing, hdr = cfg["cur_link"]
    if hdr not in nl.pins:
        rep.bad(hdr, "-", "the pigtail's pads for %s" % housing, "no such part on the sheet")
        return
    owner = {}
    for c in sorted((c for c in cavities if c["housing"] == housing), key=lambda c: int(c["cav"])):
        m = _NET_TOKEN.match(c["circuit"])
        hits = [p for h, p in _HDR_PIN.findall(c.get("lands_on", "")) if h == hdr]
        if not m or len(hits) != 1:
            continue
        want, pin = m.group(1), hits[0]
        got = nl.net(hdr, pin)
        where = "%s(%s %s)" % (pin, housing, c["cav"])
        if got is None or bare(got) != want:
            rep.bad(hdr, where, want, bare(got) or "unconnected")
        elif got in owner:
            rep.bad(hdr, where, "a net of its own", "%s, joined to %s" % (bare(got), owner[got]))
        else:
            rep.ok("%s %s = %s" % (hdr, where, want))
            owner[got] = where
    # the inputs: each switch contact from an expander IO pin to GND
    io_nets = {}
    for ref in nl.comps:
        for num, (pn, _t) in nl.pins.get(ref, {}).items():
            if prefix(ref) == "U" and re.match(r"IO\d_\d$", pn) and nl.net(ref, num):
                io_nets[nl.net(ref, num)] = "%s.%s" % (ref, pn)
    for ref in sorted(nl.comps):
        if prefix(ref) not in ("SW", "ENC"):
            continue
        val = nl.comps[ref]["value"].lower()
        if "wink" in val or "hazard" in val:
            continue
        names = {pn for pn, _t in nl.pins[ref].values()}
        led = {"K", "A"} <= names and len(names) > 2       # a lit key (SW_Push_LED): its LED's K / A are not contacts (Y109)
        nets = {nl.net(ref, k) for k, (pn, _t) in nl.pins[ref].items() if not (led and pn in ("K", "A"))} - {None}
        gnd = {x for x in nets if bare(x) == "GND"}
        lines = nets - gnd
        if not gnd or not lines:
            rep.bad(ref, "-", "its contacts between expander lines and GND", ", ".join(sorted(bare(x) for x in nets)) or "unconnected")
            continue
        for ln in sorted(lines):
            if ln not in io_nets:
                rep.bad(ref, "-", "%s on an expander IO pin" % bare(ln), "not on one")
            elif len(nl.nets.get(ln, [])) != 2:
                rep.bad(ref, "-", "only %s and %s on %s" % (ref, io_nets[ln], bare(ln)), "%d pins" % len(nl.nets.get(ln, [])))
            else:
                rep.ok("%s %s on %s, to GND" % (ref, bare(ln), io_nets[ln]))
    for sig, pname in (("PNL_SDA", "SDA"), ("PNL_SCL", "SCL")):
        net = next((x for x in nl.nets if bare(x) == sig), None)
        chips = {ref for ref in nl.comps if prefix(ref) == "U" and pname in {pn for pn, _t in nl.pins[ref].values()}}
        hit = {ref for ref, _n, pn in (parts_on(nl, net, "U") if net else []) if pn == pname}
        if chips and hit == chips:
            rep.ok("%s reaches %s" % (sig, ", ".join("%s.%s" % (r, pname) for r in sorted(hit))))
        else:
            rep.bad("-", sig, "every chip's %s (%s)" % (pname, ", ".join(sorted(chips))), ", ".join(sorted(hit)) or "none")


# The wink switches' contacts, as KiCad's SW_Push_SPDT draws them: the pole B rests on A (NC), C is NO.
SPDT_ROLE = {"NC": "A", "common": "B", "NO": "C"}
_HDR_PIN = re.compile(r"\b(J\d+) pin (\d+)\b")
_WINK_SIDE = re.compile(r"\bwink\s+(left|right|l|r)\b", re.I)
_WINK_RES = re.compile(r"\bwink\s+(left|right|l|r)\s+NO\s+through\s+(\d+(?:\.\d+)?)\s*([kM]?)\s*(?:Ω|ohm)", re.I)


def ohms(text):
    """'18k', '18 kΩ', '4.7k', '100' -> ohms as a float, or None."""
    m = re.match(r"\s*(\d+(?:\.\d+)?)\s*([kKmM]?)", text or "")
    if not m:
        return None
    return float(m.group(1)) * {"": 1, "k": 1e3, "K": 1e3, "m": 1e6, "M": 1e6}[m.group(2)]


def _wside(text):
    m = _WINK_SIDE.search(text or "")
    return m.group(1)[0].upper() if m else None


def check_winks(rep, nl, cfg, cavities):
    """The left plate's wink switches and their lead (D-499, D-504). Every cavity of the wink lead's
    housing whose lands_on names a pin of the plate's wink header ('J2 pin 1') is held to it, fragment
    by fragment (split on ';'): an NC terminal is that side's SPDT A pin on that header pin, a common is
    its B pin there - a net of its own, never the plate's GND or a J1 line (the winks return to the dash
    post) - and 'the wink resistors ... on J2 pin n' means each 'wink L NO through 18 kΩ' the row names
    is one resistor of that value from that side's C pin (nothing else on it) to that header pin. No
    other pin of the header is wired, and no wink switch the record does not name is on the board."""
    housing, hdr = cfg["winks"]
    if hdr not in nl.pins:
        rep.bad(hdr, "-", "the wink lead's header for %s" % housing, "no such part on the sheet")
        return
    sw = {}
    for ref in nl.comps:
        names = {pn for pn, _t in nl.pins.get(ref, {}).values()}
        if prefix(ref) == "SW" and names == set(SPDT_ROLE.values()) and "wink" in nl.comps[ref]["value"].lower():
            m = re.search(r"\b(left|right)\b", nl.comps[ref]["value"], re.I)      # 'wink - left (P204)'
            side = m.group(1)[0].upper() if m else None
            if side in sw:
                rep.bad(ref, "-", "one wink switch a side", "%s and %s both on %s" % (sw[side], ref, side))
            sw[side] = ref

    def pin_net(ref, role):
        num = [n for n, (pn, _t) in nl.pins[ref].items() if pn == SPDT_ROLE[role]]
        return nl.net(ref, num[0]) if num else None

    plate_hdr = cfg.get("plate_board", (None, None))[1]
    plate_nets = {nl.net(plate_hdr, n) for n in nl.pins.get(plate_hdr, {})} - {None}
    named, sides = set(), set()
    rows = [c for c in cavities if c["housing"] == housing and any(
        h == hdr for h, _p in _HDR_PIN.findall(c.get("lands_on", "")))]
    if not rows:
        rep.bad(hdr, "-", "%s cavities whose lands_on names %s" % (housing, hdr), "none in the record")
        return
    for c in sorted(rows, key=lambda c: int(c["cav"])):
        for frag in c["lands_on"].split(";"):
            hits = [p for h, p in _HDR_PIN.findall(frag) if h == hdr]
            if len(hits) != 1:
                continue
            pin = hits[0]
            where = "%s(%s %s)" % (pin, housing, c["cav"])
            named.add(pin)
            if not re.search(r"\b(winks?|hazard|resistors?)\b", frag, re.I):
                continue                          # the CUR's I2C link on the same pads (check_cur_link)
            hnet = nl.net(hdr, pin)
            if hnet is None:
                rep.bad(hdr, where, "wired (%s)" % frag.strip(), "unconnected")
                continue
            side = _wside(frag) or _wside(c["circuit"])
            if re.search(r"\bhazard\b", frag, re.I):
                check_hazard(rep, nl, hdr, where, hnet, frag, sw, pin_net)
                continue
            if re.search(r"\bresistors?\b", frag):
                want = [(m[0][0].upper(), ohms(m[1] + m[2])) for m in _WINK_RES.findall(c["circuit"] + " " + c["lands_on"])]
                if not want:
                    rep.bad(hdr, where, "'wink L NO through <value>' in %s %s" % (housing, c["cav"]), "none")
                for s, r_ohms in want:
                    sides.add(s)
                    if s not in sw:
                        rep.bad(hdr, where, "a wink %s switch for its %g Ω" % (s, r_ohms), "none on the board")
                        continue
                    no = pin_net(sw[s], "NO")
                    rs = [ref for ref, _n, _pn in parts_on(nl, hnet, "R") if no and
                          no in {nl.net(ref, k) for k in nl.pins[ref]} and len(nl.pins[ref]) == 2]
                    vals = [ohms(nl.comps[r]["value"]) for r in rs]
                    if len(rs) != 1:
                        rep.bad(hdr, where, "one resistor from %s NO to it" % sw[s], ", ".join(rs) or "none")
                    elif vals[0] != r_ohms:
                        rep.bad(rs[0], "-", "%g Ω (%s %s: wink %s NO through it)" % (r_ohms, housing, c["cav"], s), nl.comps[rs[0]]["value"])
                    elif len(nl.nets.get(no, [])) != 2:
                        rep.bad(sw[s], SPDT_ROLE["NO"], "only %s on its NO" % rs[0], ", ".join("%s.%s" % (r, n) for r, n, _p in nl.nets[no]))
                    else:
                        rep.ok("%s %s: wink %s NO (%s.C) through %s %s" % (hdr, where, s, sw[s], rs[0], nl.comps[rs[0]]["value"]))
                continue
            role = "NC" if re.search(r"\bNC\b", frag) else "common" if re.search(r"\bcommons?\b", frag) else None
            if role is None or side is None:
                rep.bad(hdr, where, "a wink side and contact (NC, common) or the resistors", repr(frag.strip()))
                continue
            sides.add(side)
            if side not in sw:
                rep.bad(hdr, where, "a wink %s switch (SPDT, A / B / C)" % side, "none on the board")
                continue
            got = pin_net(sw[side], role)
            if got != hnet:
                rep.bad(sw[side], SPDT_ROLE[role], "%s on %s %s (%s %s)" % (role, hdr, pin, housing, c["cav"]), bare(got) or "unconnected")
            elif role == "common" and (bare(hnet) == "GND" or hnet in plate_nets):
                rep.bad(hdr, where, "the winks' own return to the dash post", "%s, the plate's own" % bare(hnet))
            else:
                rep.ok("%s %s: wink %s %s (%s.%s) on %s" % (hdr, where, side, role, sw[side], SPDT_ROLE[role], bare(hnet)))
    for num in nl.pins[hdr]:
        if num not in named and nl.net(hdr, num) is not None:
            rep.bad(hdr, num, "a pin some %s cavity's lands_on names" % housing, bare(nl.net(hdr, num)))
    for s, ref in sorted(sw.items()):
        if s not in sides:
            rep.bad(ref, "-", "only the winks %s names" % housing, "also a wink %s" % s)


_HAZ_SERIES = re.compile(r"through\s+(\d+(?:\.\d+)?)\s*([kM]?)\s*(?:Ω|ohm)", re.I)
_HAZ_BASE = re.compile(r"(\d+(?:\.\d+)?)\s*([kM]?)\s*(?:Ω|ohm)\s+baseline", re.I)


def check_hazard(rep, nl, hdr, where, hnet, frag, sw, pin_net):
    """The hazard on the wink lead (D-586, D-589, Y62): the header pin through one resistor of the value the
    row names ('through 4.7 kΩ') to a two-pin switch whose other side is the winks' commons, and one
    resistor of the baseline's value ('47 kΩ baseline') from the pin to the commons (D-368)."""
    m, b = _HAZ_SERIES.search(frag), _HAZ_BASE.search(frag)
    if not m or not b:
        rep.bad(hdr, where, "'through <value>' and '<value> baseline' in the hazard's lands_on", repr(frag.strip()))
        return
    series, base = ohms(m.group(1) + m.group(2)), ohms(b.group(1) + b.group(2))
    coms = {pin_net(r, "common") for r in sw.values()} - {None}
    if len(coms) != 1:
        rep.bad(hdr, where, "the winks' one commons net for the hazard's return", ", ".join(sorted(bare(c) for c in coms)) or "none")
        return
    com = coms.pop()
    good_series = good_base = None
    for ref, _n, _pn in parts_on(nl, hnet, "R"):
        other = [nl.net(ref, k) for k in nl.pins[ref] if nl.net(ref, k) != hnet]
        if len(nl.pins[ref]) != 2 or len(other) != 1:
            continue
        val = ohms(nl.comps[ref]["value"])
        if other[0] == com and val == base:
            good_base = ref
        elif val == series:
            sws = [r for r, _k, _p in parts_on(nl, other[0], "SW")
                   if len([k for k in nl.pins[r] if nl.net(r, k)]) == 2 and      # a DPDT with its second pole open counts (Y109)
                   {nl.net(r, k) for k in nl.pins[r]} - {None} == {other[0], com}]
            if len(sws) == 1 and len(nl.nets.get(other[0], [])) == 2:
                good_series = (ref, sws[0])
    if good_series is None:
        rep.bad(hdr, where, "%g Ω from the hazard's pin to a two-pin switch on the winks' commons" % series, "none")
    else:
        rep.ok("%s %s: the hazard through %s %s and %s to %s" % (hdr, where, good_series[0], nl.comps[good_series[0]]["value"], good_series[1], bare(com)))
    if good_base is None:
        rep.bad(hdr, where, "a %g Ω baseline from the hazard's pin to the winks' commons" % base, "none")
    else:
        rep.ok("%s %s: the hazard's baseline %s %s" % (hdr, where, good_base, nl.comps[good_base]["value"]))


def check_conventions(rep, nl, cfg):
    """CONVENTIONS.md §5: the rails never meet; every BAT54S A on GND, K on +3V3."""
    rails = cfg.get("rails", ())
    grounds = cfg.get("grounds", ())
    for ref, pins in nl.pins.items():
        nets = {nl.net_of.get((ref, n)) for n in pins} - {None}
        if rails and len(set(rails) & nets) > 1 and not prefix(ref) == "J":   # a connector may bring both in (Y99: J3)
            rep.bad(ref, "-", "pins on at most one of %s" % "/".join(rails), "/".join(sorted(set(rails) & nets)))
        if grounds and set(grounds) <= nets and ref not in cfg.get("ground_bridge", ()):
            rep.bad(ref, "-", "pins on at most one of %s" % "/".join(grounds), "both")
    for ref, c in nl.comps.items():
        if "BAT54S" not in c["value"].upper() and "BAT54S" not in c["part"].upper():
            continue
        a, k = nl.net(ref, "1"), nl.net(ref, "2")
        if a != "GND":
            rep.bad(ref, "1(A)", "GND", a or "unconnected")
        if k != "+3V3":
            rep.bad(ref, "2(K)", "+3V3", k or "unconnected")
        if a == "GND" and k == "+3V3":
            rep.ok("%s BAT54S A on GND, K on +3V3" % ref)
    if rails:
        rep.ok("no part on two of %s" % ", ".join(rails))


def load_pin_tables():
    tables = {}
    if not os.path.exists(PIN_TABLES):
        return tables
    with open(PIN_TABLES, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            tables.setdefault(row["part"], []).append(row)
    return tables


def norm_part(s):
    return re.sub(r"[^A-Z0-9]", "", s.upper())


def check_pin_tables(rep, nl, tables):
    """Each functional-block symbol's pin number -> name against the vendor table. A transistor
    or a diode (Q, D) is held to its table too when pin_tables.csv has one for its value (Y42:
    a P-FET drawn gate / drain / source on a SOT-23, a zener's cathode on the package's unused
    pin and six one-way TVS diodes drawn with two anodes were each found by hand); one with no
    table: a transistor is noted, as an IC is (its pin order is the thing that goes wrong); a
    diode is passed over - most are two-pin parts whose direction the netlist checks hold."""
    keys = sorted(tables, key=len, reverse=True)
    for ref in sorted(nl.comps, key=lambda r: (prefix(r), int(re.sub(r"\D", "", r) or 0))):
        if prefix(ref) not in ("U", "Q", "D"):
            continue
        value, part = nl.comps[ref]["value"], nl.comps[ref]["part"]
        hit = None
        for k in keys:
            if norm_part(value).startswith(norm_part(k)) or norm_part(part).startswith(norm_part(k)):
                hit = k
                break
        if hit is None:
            if prefix(ref) in ("U", "Q"):
                rep.note("%s (%s) has no pin table in pin_tables.csv" % (ref, value))
            continue
        rows = tables[hit]
        package = rows[0]["package"]
        ds = {r["pin"]: r["name"] for r in rows}
        # PAD / TAB rows are unnumbered in the datasheet: matched by name, not by number
        unnumbered = {num: name for num, name in ds.items() if not num.isdigit()}
        sym = nl.pins.get(ref, {})
        bad = 0
        for num in sorted(sym, key=lambda n: (len(n), n)):
            sname = sym[num][0]
            if num in ds:
                if sname and not same_name(sname, ds[num]):
                    rep.bad(ref, num, "%s (%s %s)" % (ds[num], hit, package), sname)
                    bad += 1
            elif sname and any(same_name(sname, n) for n in unnumbered.values()) and not num.isdigit():
                pass
            elif sname and any(same_name(sname, n) and same_name(n, "PAD") for n in unnumbered.values()):
                pass                                    # the symbol's thermal pad, numbered by KiCad
            else:
                rep.bad(ref, num, "no pin %s on the %s (%s)" % (num, hit, package), sname or "(unnamed)")
                bad += 1
        for num, name in ds.items():
            if num.isdigit():
                if num not in sym and not same_name("NC", name):
                    rep.bad(ref, num, "%s (%s %s)" % (name, hit, package), "no such pin on the symbol")
                    bad += 1
            elif not any(same_name(sname, name) for sname, _t in sym.values()):
                rep.note("%s has no %s pin for the %s's %s" % (ref, name, hit, num))
        if not bad:
            rep.ok("%s pins match the %s %s table" % (ref, hit, package))


# --------------------------------------------------------------------------------------------
def export_netlist(cli, sch, out):
    cmd = [cli, "sch", "export", "netlist", "--format", "kicadsexpr", "-o", out, sch]
    try:
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    except (OSError, subprocess.TimeoutExpired) as e:
        return "kicad-cli failed: %s" % e
    if r.returncode != 0 or not os.path.exists(out):
        return "kicad-cli rc %d: %s" % (r.returncode, (r.stderr or b"").decode("utf-8", "replace").strip()[-400:])
    return None


def find_kicad_cli():
    p = shutil.which("kicad-cli")
    if p:
        return p
    for c in KICAD_CLI_CANDIDATES:
        if os.access(c, os.X_OK):
            return c
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("-v", "--verbose", action="store_true", help="print every check that passed")
    ap.add_argument("--board", choices=sorted(BOARDS), action="append", help="only this board (repeatable)")
    ap.add_argument("--netlists", metavar="DIR", help="read DIR/<board>.net instead of running kicad-cli")
    ap.add_argument("--kicad-cli", metavar="PATH", help="the kicad-cli to run")
    args = ap.parse_args(argv)
    boards = args.board or sorted(BOARDS)

    for name in ("icu_channels.csv", "dcu_channels.csv", "panel_ribbon.csv", "cavities.csv"):
        if not os.path.exists(os.path.join(DATA, name)):
            print("cannot read %s" % os.path.join(DATA, name))
            return 3
    cli = None
    if not args.netlists:
        cli = args.kicad_cli or find_kicad_cli()
        if cli is None:
            print("kicad-cli not found - the schematics were not checked against the record")
            return 3
    try:
        ribbon = read_csv("panel_ribbon.csv")
        cavities = read_csv("cavities.csv")
        tables = load_pin_tables()
    except OSError as e:
        print("cannot read the record: %s" % e)
        return 3

    tmp = tempfile.mkdtemp(prefix="rx7-cad-check-")
    total_bad, total_notes, rc = 0, 0, 0
    try:
        for board in boards:
            cfg = BOARDS[board]
            sch = os.path.join(DESIGN, cfg["sch"])
            if args.netlists:
                netfile = os.path.join(args.netlists, board + ".net")
            else:
                if not os.path.exists(sch):
                    print("%s: cannot read %s" % (board, sch))
                    return 3
                netfile = os.path.join(tmp, board + ".net")
                err = export_netlist(cli, sch, netfile)
                if err:
                    print("%s: %s" % (board, err))
                    return 3
            try:
                with open(netfile, encoding="utf-8") as f:
                    nl = Netlist(f.read())
            except (OSError, ValueError) as e:
                print("%s: cannot read the netlist: %s" % (board, e))
                return 3
            rep = Report(board, args.verbose)
            if "channels" in cfg:
                rows = read_csv(cfg["channels"])
                pnets = check_processor(rep, nl, cfg, rows)
                check_drops(rep, nl, cfg, rows, cavities, pnets)
            if cfg.get("ribbon"):
                check_ribbon(rep, nl, cfg, ribbon)
            if cfg.get("matrix"):
                check_panel(rep, nl, cfg, ribbon, cavities)
            if cfg.get("plate"):
                check_plate(rep, nl, cfg, cavities, ribbon)
            if cfg.get("lights"):
                check_lights(rep, nl, cfg)
            if cfg.get("passthrough"):
                check_passthrough(rep, nl, cfg)
            if cfg.get("strip"):
                check_strip(rep, nl, cfg)
            if cfg.get("pockets"):
                check_pockets(rep, nl, cfg)
            if cfg.get("can_term"):
                check_can_term(rep, nl, cfg)
            if cfg.get("relay"):
                check_relay(rep, nl, cfg, cavities, ribbon)
            if cfg.get("plate_board"):
                check_plate_board(rep, nl, cfg, cavities, ribbon)
            if cfg.get("cur_link"):
                check_cur_link(rep, nl, cfg, cavities)
            if cfg.get("winks"):
                check_winks(rep, nl, cfg, cavities)
            if cfg.get("cur_io"):
                check_cur_io(rep, nl, cfg)
            if cfg.get("frb"):
                check_frb(rep, nl, cfg, cavities)
            check_conventions(rep, nl, cfg)
            check_pin_tables(rep, nl, tables)
            n = len(rep.mismatches)
            total_bad += n
            total_notes += len(rep.notes)
            print("%s: %d checks, %d mismatch%s, %d note%s (%s: %d parts, %d nets)" % (
                board, rep.checked, n, "" if n == 1 else "es", len(rep.notes), "" if len(rep.notes) == 1 else "s",
                os.path.basename(cfg["sch"]), len(nl.comps), len(nl.nets)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if total_bad:
        print("%d mismatch%s - the record is right and the sheet is stale (00-design/README.md)" % (total_bad, "" if total_bad == 1 else "es"))
        rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
