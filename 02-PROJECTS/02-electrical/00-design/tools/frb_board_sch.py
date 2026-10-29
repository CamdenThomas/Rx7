#!/usr/bin/env python3
"""frb_board_sch.py - the Fuse & Relay Box's board: its sheet, its own symbols and footprints, its project (Y127).

    <kicad python> 00-design/tools/frb_board_sch.py sch     the sheet, the symbols, the footprints, the tables
    <kicad python> 00-design/tools/frb_board_sch.py pro     the project file (the CUR board's rules, one net class)

Owns no fact. The circuit is fuse-relay-box/data/frb_board_parts.py, which reads the record (DP-FRB, fuses, relays,
wake_stages); this draws it with tools/sheet_gen.py. The footprints drawn here come from the makers' drawings read into
00-CAR: Durakool's DZ82AB-5-PCB layout (SP-8319) with Song Chuan's 871 bottom view (S-499), Keystone's 3557-2 (SP-8324),
the DRB pigtail's lap pads (pad n = DP-FRB n, placed by fuse-relay-box/data/frb_board_layout.py) and Würth's 7461097
REDCUBE (SP-8344). Keystone's 3568 and 3555-2, the USB-C socket, the R-78E and the
packages are KiCad's own library footprints.
"""
import json
import os
import sys
import uuid as uuidlib

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import parts as layout  # noqa: E402
from cur_board_sch import lib_symbol, fmt, _fp, _tht, _crtyd, by_number  # noqa: E402

NAME = "frb-board"
HERE = layout.cad_dir(NAME)
KICAD_SYMS = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/"
CARRIER_SYM = layout.board_file("cu-carrier", "kicad_sym")
ROOT_UUID = "2f6b9c1e-8a47-4d3b-b5e2-7c0d9a14e6f3"     # fixed so re-runs keep the footprint links
REV = "1.02"
DATE = "2026-10-28"


def uid(seed):
    return str(uuidlib.uuid5(uuidlib.NAMESPACE_URL, "rx7/%s/%s" % (NAME, seed)))


# ============================================================================================
# Symbols
# ============================================================================================
def custom(name, ref, desc, half_w, half_h, pins):
    import cu_face_board_sch as F
    return F.custom(name, ref, desc, half_w, half_h, pins)


def _column(pins, x, angle, top=None, pitch=2.54):
    """pins [(name, number)] down one side from `top`."""
    top = (len(pins) - 1) * pitch / 2 if top is None else top
    return [(x, top - i * pitch, angle, nm, num) for i, (nm, num) in enumerate(pins)]


def drb_leads(size, cavs):
    """The DRB receptacle's leads of one contact size: a pin per cavity, numbered by it, in two columns."""
    half = (len(cavs) + 1) // 2
    left = [("%d" % c, "%d" % c) for c in cavs[:half]]
    right = [("%d" % c, "%d" % c) for c in cavs[half:]]
    h = max(len(left), len(right)) * 2.54 / 2 + 1.27
    pins = _column(left, -7.62, 0) + _column(right, 7.62, 180, top=(len(left) - 1) * 2.54 / 2)
    return custom("DRB_LEADS_%s" % size, "J", "The DRB 102-way receptacle's size-%s leads, pin n = DP-FRB n (D-764)" % size,
                  5.08, h, pins)


def symbols(parts):
    out = {}
    for n in ("GND", "PWR_FLAG"):
        out[n] = lib_symbol(KICAD_SYMS + "power.kicad_sym", n)
    for n in ("R", "C", "D", "D_Schottky", "Fuse", "Polyfuse", "Crystal_GND24"):
        out[n] = lib_symbol(KICAD_SYMS + "Device.kicad_sym", n)
    out["USBLC6-2SC6"] = lib_symbol(KICAD_SYMS + "Power_Protection.kicad_sym", "USBLC6-2SC6")
    out["USB_C_Receptacle_USB2.0_16P"] = lib_symbol(KICAD_SYMS + "Connector.kicad_sym", "USB_C_Receptacle_USB2.0_16P")
    for n in ("Conn_01x01", "Conn_01x02", "Conn_01x04"):
        out[n] = lib_symbol(KICAD_SYMS + "Connector_Generic.kicad_sym", n)
    import sheet_gen as S
    car = S.lib_from_file(CARRIER_SYM)
    for n in ("D_TVS_Uni", "Q_PMOS_GSD", "MMBT3904"):
        out[n] = car[n]
    for ref in ("J1", "J2", "J3"):
        p = parts[ref]
        size = p["sym"].split("_")[-1]
        out[p["sym"]] = drb_leads(size, sorted(int(k) for k in p["nets"]))
    out["RELAY_MICRO_ISO"] = custom(
        "RELAY_MICRO_ISO", "K", "ISO micro 280 relay in its socket (Song Chuan 871-1C in a Durakool DZ82AB-5-PCB): 86 the "
        "coil's +, 85 its -, 30 the common, 87 NO, 87a NC", 5.08, 5.08,
        [(-7.62, 2.54, 0, "86", "86"), (-7.62, -2.54, 0, "85", "85"), (7.62, 2.54, 180, "87", "87"),
         (7.62, 0, 180, "87a", "87a"), (7.62, -2.54, 180, "30", "30")])
    out["LM2903_DUAL"] = custom(
        "LM2903_DUAL", "U", "LM2903 dual comparator, one body: 1 OUTA, 2 IN-A, 3 IN+A, 4 GND, 5 IN+B, 6 IN-B, 7 OUTB, 8 V+",
        5.08, 6.35, _column([("OUTA", "1"), ("IN-A", "2"), ("IN+A", "3"), ("GND", "4")], -7.62, 0)
        + _column([("V+", "8"), ("OUTB", "7"), ("IN-B", "6"), ("IN+B", "5")], 7.62, 180))
    out["R-78E"] = custom("R-78E", "U", "RECOM R-78E switching regulator, SIP3: 1 +Vin, 2 GND, 3 +Vout", 5.08, 2.54,
                          [(-7.62, 1.27, 0, "VIN", "1"), (-7.62, -1.27, 0, "GND", "2"), (7.62, 0, 180, "VOUT", "3")])
    fe = [("OVCB2", "1"), ("PWRB2", "2"), ("VDC", "3"), ("PWRB3", "4"), ("OVCB3", "5"), ("VSS", "6"), ("OVCB4", "7"),
          ("PWRB4", "8"), ("VDC", "9"), ("VSS", "10"), ("XOUT", "11"), ("XIN", "12"), ("VD33", "13"), ("DM4", "14"),
          ("DP4", "15"), ("VSS", "16"), ("DM3", "17"), ("DP3", "18"), ("VD33", "19"), ("DM2", "20"), ("DP2", "21"),
          ("VSS", "22"), ("DM1", "23"), ("DP1", "24")]
    fe2 = [("VS_A", "25"), ("VREGC", "26"), ("VD33", "27"), ("REXT", "28"), ("VDC", "29"), ("DMU", "30"), ("DPU", "31"),
           ("VD33", "32"), ("VSS", "33"), ("XRSTJ", "34"), ("VBUSM", "35"), ("BUS_B", "36"), ("DIS_REG", "37"),
           ("VD5_IN", "38"), ("VREG33", "39"), ("TEST", "40"), ("VD33", "41"), ("DRV", "42"), ("LED1", "43"),
           ("LED2", "44"), ("LED3", "45"), ("LED4", "46"), ("PWRB1", "47"), ("OVCB1", "48")]
    out["FE1.1_LQFP48"] = custom("FE1.1_LQFP48", "U", "Terminus FE1.1 USB 2.0 4-port hub, LQFP-48 (00-CAR S-686, rev 22 p.5, p.8-9)",
                                 10.16, 31.75, _column(fe, -12.7, 0) + _column(fe2, 12.7, 180))
    return out


# ============================================================================================
# Footprints drawn here
# ============================================================================================
def relay_socket_fp():
    """Durakool DZ82AB-5-PCB (00-CAR SP-8319, fig. 2): five 2.34 holes - 30, then 87 8.00 on, then 87a 6.00 on with 85
    and 86 4.50 either side of it. Which side is 85 is the relay's own (S-499's bottom view: 86 / 87a / 85 across, 87 6
    below 87a, 30 8 below that), seen from the board's top: 85 above, 86 below. The body 21.04 x 15.71 (centred on the
    pins - confirm against the socket)."""
    n = "RelaySocket_Durakool_DZ82AB-5-PCB"
    x0 = -7.0
    pads = [_tht(n, "30", x0, 0, 3.6, 2.4, rect=True), _tht(n, "87", x0 + 8.0, 0, 3.6, 2.4),
            _tht(n, "87a", x0 + 14.0, 0, 3.4, 2.4), _tht(n, "85", x0 + 14.0, -4.5, 3.4, 2.4),
            _tht(n, "86", x0 + 14.0, 4.5, 3.4, 2.4)]
    return _fp(n, "frb_board_sch.py", "Durakool DZ82AB-5-PCB socket for ISO micro 280 relays (00-CAR SP-8318, SP-8319; S-499)",
               "relay socket micro ISO 280", "through_hole", (21.04, 15.71), pads="\n".join(pads),
               extra=_crtyd(n, -10.77, -8.1, 10.77, 8.1), note="the relay's terminals from Song Chuan's 871 bottom view")


def ato_fp():
    """Keystone 3557-2 (00-CAR SP-8324): two clips' legs, 4 holes 1.60 on 13.5 x 3.4, the body 19.8 x 6.8, 7.4 tall."""
    n = "Fuseholder_Blade_ATO_Keystone_3557-2"
    pads = [_tht(n, "1", -6.75, -1.7, 2.6, 1.6, rect=True), _tht(n, "1", -6.75, 1.7, 2.6, 1.6),
            _tht(n, "2", 6.75, -1.7, 2.6, 1.6), _tht(n, "2", 6.75, 1.7, 2.6, 1.6)]
    return _fp(n, "frb_board_sch.py", "Keystone 3557-2 2-in-1 standard / low-profile mini blade fuse holder, UL 30 A (00-CAR SP-8324)",
               "fuse holder ATO blade", "through_hole", (19.8, 6.8), pads="\n".join(pads),
               extra=_crtyd(n, -10.15, -3.65, 10.15, 3.65))


def frb_layout():
    import importlib.util
    path = os.path.join(layout.data_dir("frb"), "frb_board_layout.py")
    spec = importlib.util.spec_from_file_location("frb_board_layout", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def pads_only(text):
    """A footprint of pads alone - the wires' and the links' - kept out of the BOM and the placement file (D-783)."""
    return text.replace("\t(attr smd)", "\t(attr smd exclude_from_pos_files exclude_from_bom)", 1)


def lap_fp(size, pads_at):
    """The pigtail's wires of one contact size, each lap-soldered to its own pad on the board's underside: pad n = DP-FRB
    n (D-764, D-768). The footprint's origin is the board's (0, 0) and each pad stands where frb_board_layout.lap_pads()
    puts it, in its band beside the part it serves; drawn mirrored and flipped onto B.Cu at the origin. A plugged spare
    has none (D-783)."""
    n = "DRB_LapPads_Size%s" % size
    pads = []
    for c, (x, y, w, l, _s, _band) in sorted(pads_at.items()):      # drawn mirrored: the footprint is flipped onto B.Cu
        pads.append('\t(pad "%s" smd rect (at %s %s) (size %s %s) (layers "F.Cu" "F.Mask") (uuid "%s"))'
                    % (c, fmt(-x), fmt(y), fmt(w), fmt(l), uid("%s.pad%s" % (n, c))))
    return pads_only(_fp(n, "frb_board_sch.py", "The DRB 102-way's size-%s wires on the pigtail (P286, D-768), lap-soldered under the "
               "board, pad n = DP-FRB n (D-764); each pad in frb_board_layout.py's band beside the part it serves" % size,
               "DRB pigtail lap pads", "smd", (1.0, 1.0), pads="\n".join(pads)))


def links_fp():
    """The soldered links' board ends under the board (D-782), where frb_board_layout.links() puts them, numbered by net
    (1 the bus, 2 the feed) and declared joined pad to pad of one number (duplicate pad numbers are jumpers), as the
    wires join them: the footprint's origin is the board's (0, 0), drawn mirrored and flipped onto B.Cu like the lap
    pads."""
    n = "Links_FRB"
    num = {"BUS_AH": 1, "FEED": 2}
    pads = []
    for c, (x, y, w, l, net, _band) in sorted(frb_layout().links().items()):
        pads.append('\t(pad "%d" smd rect (at %s %s) (size %s %s) (layers "F.Cu" "F.Mask") (uuid "%s"))'
                    % (num[net], fmt(-x), fmt(y), fmt(w), fmt(l), uid("%s.pad.%s" % (n, c))))
    text = _fp(n, "frb_board_sch.py", "The FRB's soldered links' board ends under the board (D-782): 1 the always-hot bus's, "
               "2 the feed's (their J4 ends on J4's stud); each an insulated wire lap-soldered, joining its number's pads",
               "links lap pads", "smd", (1.0, 1.0), pads="\n".join(pads))
    return pads_only(text.replace("\t(attr ", "\t(duplicate_pad_numbers_are_jumpers yes)\n\t(attr ", 1))


def diag_lap_fp():
    """DP-DIAG's four wires lap-soldered under the board (D-777): the size-16 lap pad (frb_board_layout.LAP) four in a
    row, pad n = DP-DIAG n. Drawn on F.Cu and placed flipped on the underside."""
    n = "LapPads_DIAG_1x04"
    w, l, pitch = frb_layout().LAP["16"]
    pads = []
    for i in range(4):
        pads.append('\t(pad "%d" smd rect (at %s 0) (size %s %s) (layers "F.Cu" "F.Mask") (uuid "%s"))'
                    % (i + 1, fmt((i - 1.5) * pitch), fmt(w), fmt(l), uid("%s.pad%d" % (n, i + 1))))
    k = 1.5 * pitch + w / 2 + 0.5
    return pads_only(_fp(n, "frb_board_sch.py", "DP-DIAG's lead (P129) lap-soldered under the board, pad n = DP-DIAG n (D-777)",
               "lap pads DIAG", "smd", (2 * k, l + 1.0), pads="\n".join(pads),
               extra=_crtyd(n, -k, -l / 2 - 0.5, k, l / 2 + 0.5)))


def redcube_fp():
    """Würth 7461097 WP-BUFU REDCUBE PRESS-FIT, M6 internal thread (00-CAR SP-8344, S-691): 16 press-fit pins in a 4 x 4
    grid on 2.54 in 1.60 holes (finished 1.475), the body 10.0 square. Its courtyard keeps half the datasheet's 3 mm
    round the holes, so two terminals keep it between them; frb_board_pcb.py's keep-outs hold the full 3 mm from the
    other parts on both sides (D-775)."""
    n = "REDCUBE_Wurth_7461097_M6"
    pads = []
    for i in range(4):
        for j in range(4):
            pads.append(_tht(n, "1", (i - 1.5) * 2.54, (j - 1.5) * 2.54, 2.2, 1.6, rect=(i == 0 and j == 0)))
    k = 1.5 * 2.54 + 0.8 + 1.5                         # half the 3 mm a side: two terminals' courtyards meeting keep 3 mm
    crt = _crtyd(n, -k, -k, k, k) + "\n" + _crtyd(n + "B", -k, -k, k, k).replace('"F.CrtYd"', '"B.CrtYd"')
    return _fp(n, "frb_board_sch.py", "Würth 7461097 REDCUBE PRESS-FIT M6 power terminal, 180 A (00-CAR SP-8344): pressed in, "
               "never soldered; the lug bolted to it from the side its body stands on (D-775)",
               "REDCUBE press-fit M6 power terminal", "through_hole", (10.0, 10.0), pads="\n".join(pads), extra=crt)


# ============================================================================================
GROUPS = [
    ("1 Plug", "The plug - DP-FRB's leads, the feed and ground studs (D-764, D-765)", [
        "J1-J3 the DRB 102-way's leads by contact size, pad n = DP-FRB n; J4 / J5 the leads from the two booted",
        "posts, the feed and the ground (D-801); D1 the load-dump backstop across the feed."]),
    ("2 Feed", "On the feed - the big fuses (MAXI 3555-2, ATO 3557-2)", [
        "F30 the always-hot bus, F39 / F40 the windows (F17 and F41 left with D-815: the starter and the comfort feeds are PMU outputs)."]),
    ("3 Always-hot bus", "On the always-hot bus - the mini fuses (Keystone 3568)", [
        "One fuse to one circuit; F24 after F3; F13 held empty this build."]),
    ("4 PMU-fed and comfort", "On the PMU's outputs", [
        "O12 feeds F15 / F16 / F42 / F46, O10 F33 / F47, O1 F37; F33 feeds K12's coil alone since D-815."]),
    ("5 Relays", "The relays - Song Chuan 871 in Durakool DZ82 sockets; K1 / K2's coil switches (D-758)", [
        "The lamps-up command O2 / O3 through D2 / D3; Q1 / Q2 on while the CUR's wink NC lines hold their gates low."]),
    ("6 Wake strip and A8", "The wake strip and the A8 wake stage (wake_stages, D-056, D-686)", [
        "Five inputs ORed onto the PMU's +12V SW; the A8 stage excites the ladder asleep and pulses the strip on a press."]),
    ("7 Ladders", "The ladders' parts from the old small board (N39, N40)", ["The A15 / A16 biases, the clutch's 8.2 k."]),
    ("8 Service point", "The service point under the hatch - DP-DIAG, the USB-C socket, the FE1.1 hub (D-725, D-764)", [
        "The laptop on J7; the hub's ports 1-3 out on DP-FRB 71-82 to the EMU Black, the CU and the DU; port 4 out on J9's",
        "four pigtail wires to the USB-to-CAN adapter's socket behind the glovebox (D-819); DP-DIAG on CAN1 (J6)."]),
]


def load_parts():
    import importlib.util
    path = os.path.join(layout.data_dir("frb"), "frb_board_parts.py")
    spec = importlib.util.spec_from_file_location("frb_board_parts", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def write(path, text):
    full = os.path.join(HERE, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def gen_sch():
    import sheet_gen as S
    m = load_parts()
    parts = m.PARTS
    syms = symbols(parts)
    by_number(syms, parts)
    write(NAME + ".kicad_sym", S.sym_lib_text(syms))
    write(NAME + ".pretty/RelaySocket_Durakool_DZ82AB-5-PCB.kicad_mod", relay_socket_fp())
    write(NAME + ".pretty/Fuseholder_Blade_ATO_Keystone_3557-2.kicad_mod", ato_fp())
    pads_at = frb_layout().lap_pads(parts, m.PLUG, m.CAV)
    for ref in ("J1", "J2", "J3"):
        size = parts[ref]["sym"].split("_")[-1]
        write(NAME + ".pretty/DRB_LapPads_Size%s.kicad_mod" % size,
              lap_fp(size, {c: v for c, v in pads_at.items() if v[4] == size}))
    write(NAME + ".pretty/REDCUBE_Wurth_7461097_M6.kicad_mod", redcube_fp())
    write(NAME + ".pretty/LapPads_DIAG_1x04.kicad_mod", diag_lap_fp())
    write(NAME + ".pretty/Links_FRB.kicad_mod", links_fp())
    sh = S.Sheet(NAME, ROOT_UUID, "A1", "FRB board - fuses, relays, wake strip, service hub (Y127)",
                 REV, DATE, [
                     "Drawn by tools/frb_board_sch.py from fuse-relay-box/data/frb_board_parts.py - edit the list, never this sheet.",
                     "The record wins: DP-FRB 1-102 (J1-J3), fuses and relays with box FRB, wake_stages; check.py --board frb-board.",
                     "The makers' parts: P286, P290-P292 (00-CAR SP-8307 to SP-8330), the FE1.1 (S-686, D-766), D-758's coil switches.",
                     "Rev 1.01 (2026-10-20): the first sheet (D-727, D-764, D-765). Rev %s: the face re-packed for D-815 - nine relays, "
                     "22 fuses, the four spare conductors' pads, the wake stage's and O1's hand links (D-825, Y188)." % REV],
                 syms, ("GND",), NAME)
    sh.layout(parts, GROUPS, FLAGS)
    write(NAME + ".kicad_sch", sh.text_out())
    write("sym-lib-table", '(sym_lib_table\n\t(version 7)\n\t(lib (name "%s")(type "KiCad")(uri "${KIPRJMOD}/%s.kicad_sym")(options "")(descr "Every symbol this schematic uses, kept with the project"))\n)\n' % (NAME, NAME))
    write("fp-lib-table", '(fp_lib_table\n\t(version 7)\n\t(lib (name "%s")(type "KiCad")(uri "${KIPRJMOD}/%s.pretty")(options "")(descr "Footprints drawn for the FRB from the makers drawings, and the DRB leads"))\n)\n' % (NAME, NAME))
    print("wrote %s.kicad_sch: %d parts" % (NAME, len(parts)))


FLAGS = ("GND",)


def gen_pro():
    """The CUR board's project file, its rules kept, renamed, one net class."""
    pro = json.load(open(layout.board_file("cur-board", "kicad_pro"), encoding="utf-8"))
    pro["meta"]["filename"] = NAME + ".kicad_pro"
    pro["schematic"]["top_level_sheets"] = [{"filename": NAME + ".kicad_sch", "name": NAME, "uuid": ROOT_UUID}]
    pro["schematic"]["used_designators"] = ""
    pro["sheets"] = [[ROOT_UUID, NAME]]
    pro["board"]["design_settings"]["drc_exclusions"] = []
    os.makedirs(HERE, exist_ok=True)
    with open(os.path.join(HERE, NAME + ".kicad_pro"), "w", encoding="utf-8") as f:
        json.dump(pro, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "sch"
    if what == "sch":
        gen_sch()
    elif what == "pro":
        gen_pro()
    else:
        print(__doc__)
        sys.exit(3)
