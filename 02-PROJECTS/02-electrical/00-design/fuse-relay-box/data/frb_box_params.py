"""The Fuse & Relay Box's envelope - plan 6 (Y129; D-727, D-764, D-765, D-767 to D-780). Owns no fact of the record:
every figure is a part's (00-CAR specs, named on its line) or a choice said here, and derive() computes the rest. The
board's layout (Y130, fuse-relay-box/data/frb_board_layout.py, tools/frb_board_pcb.py) and the 3D model (Y131) read it.

The frame (D-768): X along the box's length, across the car, from its inboard end (X = 0, toward the car's centre)
outboard; Y across it from its forward edge (toward the windscreen, Y = 0) back toward the seat; Z up from the face
plate's top (Z = 0; the box hangs below it, the relays stand above it).

The face (D-778), packed with one gap (GAP) between every two openings and every label strip under its part:
  - the minis' block at the inboard end, a grid of 8 mm columns and four rows: the 21 minis standing in a boxed grid of
    three rows, under them F30's MAXI lying across five slots and the laptop's USB-C lying across the last two (D-779);
  - the relays' block beside it, the relays turned so their width runs along X, two rows of seven;
  - under the relays, on the seat's side, the four blade fuses lying in a row, and at its inboard end the plain patch
    over the REDCUBE terminals J4 / J5 (D-775), whose pins need clear board above them.
The fuse tops stand 5 mm proud (D-771), the relays on their sockets. Under the board only its own leads, the REDCUBEs and
the pigtail's wires, gathered to one flat sealed grommet in the forward wall (D-776) in line with the terminals' lugs.
The DRB pair and its studs are on a bracket inboard of the box, on that pigtail (D-768).
"""

P = {
    # ---- the plug on its bracket, inboard of the box (00-CAR SP-8327 to SP-8330, SP-8308; D-768)
    "FLANGE_L": 181.05,        # the DRBM-3A's outline
    "FLANGE_H": 98.55,
    "FLANGE_SCREW_X": 162.00,  # its four screws' centres
    "FLANGE_SCREW_Z": 79.50,
    "FLANGE_SCREW_D": 7.00,
    "RECEPT_H": 75.34,         # the receptacle's height (SP-8308), centred on the flange's cutout
    "RECEPT_IN": 58.19,        # its length behind the flange, toward the box
    "PIGTAIL_LEN": 200.0,      # the box's inboard end to the flange's outer face (a choice - confirm with the dash, R11)
    "BRACKET_T": 3.0,          # the bracket's plate (a choice: 3 mm aluminium)
    # ---- the pigtail through the forward wall (D-768, D-776): about 100 conductors, 16 to 2 AWG, about 500 mm2 of wire
    "PIGTAIL_D": 28.0,         # the bundle in its sleeve, round, between the box and the receptacle
    "SLOT_W": 40.0,            # the flat grommet's slot low in the inboard end wall, along Y (D-776 -> D-797)
    "SLOT_H": 20.0,            # and along Z: 800 mm2, the bundle at about 60 % fill
    "LOOM": 22.5,              # the space under the board: the wires to the slot, and the power plugs' 30 mm flanges within
                               # the end wall's height (D-797)
    # ---- the face's grid (D-778)
    "GAP": 1.4,                # between every two openings, a relay's rib (its 15.5 body at 17.5)
    "LABEL": 3.6,              # every part's label strip, two lines of 1.8 text: its code, its rating or job (D-767)
    "MINI_PITCH": 8.0,         # the minis' block's columns: a 3568 6.73 thick, 1.27 between for the fingers
    "MINI_COLS": 7,            # its grid: 7 columns x 4 rows = 21 minis, then F30 across 5 and the USB-C across 2
    "MINI_ROWS": 4,
    "SLOT_OPEN": 12.6,         # a slot's opening along Y: a mini's 11.9, the USB-C plug's overmold (12.35 at most)
    "RELAY_PITCH": 17.5,       # the relays turned: 15.5 wide along X at 17.5, the DZ82s (15.71) 1.8 apart
    "RELAYS_PER_ROW": 7,       # 14 relays (K9 among them since D-731) in two rows of 7
    "ATO_PITCH": 21.5,         # the blade fuses lying: a 20.1 opening and the gap
    "ATO_LEN": 19.8,           # the 3557-2 (SP-8324)
    "MAXI_LEN": 35.8,          # a 3555-2 (SP-8325), lying along X across five slots
    "MAXI_FOOT": 11.0,         # its width
    "RELAY_OPEN": 0.6,         # a relay's opening in the face over its body (a choice)
    "FUSE_OPEN": 1.0,          # a fuse's opening over its body
    # ---- J4 / J5, the pigtail's feed and ground on Würth 7461097 REDCUBE M6 press-fit terminals under the board (D-775;
    # 00-CAR SP-8344): a 10 square body 10.5 tall, 16 pins on 2.54 (7.62 square) in 1.60 holes, each hole 3 mm at least
    # from other parts and the board's edge
    "REDCUBE": 10.0,
    "REDCUBE_H": 10.5,
    "REDCUBE_PINS": 7.62,
    "REDCUBE_HOLE": 1.60,
    "REDCUBE_CLEAR": 3.0,
    "LUG_PALM_R": 6.5,         # an M6 ring lug's palm round its bolt, and the cables' outsides (class figures - confirm on P304)
    "AWG2_OD": 10.5,
    "AWG4_OD": 8.5,
    "CABLE_CLEAR": 0.3,        # a cable passing a terminal (a choice)
    # ---- the laptop's USB-C, GCT USB4115-03-C on the board (00-CAR SP-8345; D-777)
    "USBC_MOUTH": (8.34, 2.56),  # its shell's mouth, its ends fully round
    "USBC_BODY": (8.94, 3.16),   # its body on the board, 9.30 tall
    "USBC_H": 9.30,
    "USBC_PLUG": (12.6, 6.8),    # the face's opening for the plug's overmold (USB-C's 12.35 x 6.5 at most), so it seats
    # ---- the stack (Z): the fuse tops proud of the face plate, enough for fingers (D-771)
    "FUSE_PROUD": 5.0,         # a mini or blade fuse's top above the face: his 4 mm or more, leaving 1.3 under the plate (D-771)
    "PLATE_T": 2.5,            # the printed face plate
    "MINI_HOLDER_H": 7.37,     # the 3568 above the board (SP-8323)
    "MINI_LEN": 16.0,          # the 3568's length, its thickness 6.73 (SP-8323)
    "MINI_THICK": 6.73,
    "MINI_BODY_H": 8.8,        # the mini fuse's body above its blades (00-CAR SP-8343's sheet: 8.8)
    "BOARD_T": 1.6,
    "THT_TAIL": 3.0,           # the through-hole leads under the board - inside LOOM
    "SOCKET_H": 14.50,         # the DZ82 above the board (SP-8318)
    "RELAY_H": 25.4,           # the 871's body (S-499)
    "WALL": 2.5,               # the printed box's walls and floor (a choice, as the CU's)
    "RELAY_W": 23.0,           # the 871's body across its terminals' row (S-499: 23 x 15.5 x 25.4)
    "RELAY_D": 15.5,
    "SOCKET_W": 21.04,         # the DZ82 (SP-8319)
    "SOCKET_D": 15.71,
    "MINI_W": 10.9,            # a MINI fuse's body (SP-8343's sheet: 10.9 x 3.8, 8.8 tall)
    "MINI_T": 3.8,
    "ATO_W": 19.1,             # an ATO fuse's body (class figure - confirm on Littelfuse's ATO sheet)
    "ATO_T": 5.1,
    "MAXI_W": 29.2,            # a MAXI fuse's body (class figure - confirm on Littelfuse's MAXI sheet)
    "MAXI_T": 8.5,
    "MAXI_H": 34.0,            # its height with its blades (class figure)
    "MAXI_HOLDER_H": 11.3,     # the 3555-2 above the board (SP-8325's drawing)
    "ATO_HOLDER_H": 7.4,       # the 3557-2 (SP-8324)
    "STUD_OUT": 24.69,         # the DRBM-3A's studs out of the flange's outer face, and in (SP-8328)
    "STUD_IN": 35.31,
    "STUD_PITCH": 39.0,        # the two studs apart (SP-8327)
    "STUD_X": 84.0,            # the studs' line from the DRB opening's centre (SP-8327)
    "FLANGE_T": 46.56,         # the flange's depth (SP-8327)
    # ---- the drawing whole (Y131): the wires' outsides by gauge (TXL / GXL class figures, confirm on P018), the ring
    # lugs (the fasteners' ISO figures are tools/cad_shapes.py's), the DRBF-1A's sections the DRBM-3A is drawn from (TE's
    # model, read 2026-10-21: the plate's panel face 19.3 from the sleeve's back end, the receptacle's collar at 33.7 in
    # its own frame, the plug's front 37.1 from that end - so the collars meet the sleeve's two ends)
    "WIRE_OD": {"20": 1.4, "18": 1.6, "16": 1.8, "14": 2.1, "12": 2.5, "10": 3.0, "8": 4.0, "4": 8.5, "2": 10.5},
    "DRBF_PANEL_Z": -19.3,     # the DRBF-1A's panel face in TE's frame (its sleeve's back end at 0, its front at -46.56)
    "DRBF_CUT_X": 61.0,        # TE's DRBF-1A kept to here along its length, the DRBM-3A's stud end drawn on from it
    "DRBF_LEFT": -74.2,        # its end, so the DRBM-3A's 181.05 runs to -74.2 + 181.05
    "RECEPT_COLLAR": 33.7,     # the DRB12's collar face, from its own origin (TE's model)
    "PLUG_FRONT": 37.1,        # the DRB16's front, from the sleeve's back end, its collar on the sleeve's front end
    "STUD_BOSS_R": 11.2,       # the studs' bosses through the panel's 22.99 holes
    # the power's two quick plugs low in the outboard end wall (D-797, D-798): Amphenol SurLok Plus 8 mm, threaded-stud
    # panel receptacles (00-CAR SP-8353), C03's red toward the forward side, C16's black; short leads under the board to J4 / J5
    "QP_FLANGE": 30.0,         # the receptacle's square flange (Amphenol IC-10)
    "QP_BODY_D": 19.0,         # its body
    "QP_INSIDE": 20.0,         # its body inside the wall to the stud's shoulder (estimate - the threaded version's drawing)
    "QP_STUD": 16.0,           # its M8 termination stud (estimate)
    "QP_RA": (29.0, 74.5, 38.4, 21.6),   # the right-angle plug: sleeve, length, height, cable entry (SP-8353)
    "QP_Y": 18.5,              # each plug's centre either side of the box's centre line
    "HARNESS_STUB": 150.0,     # the harness drawn on from the plug and the studs, then left to the harness (D-727)
}

INSIDE_Y = 74.0                # the box's width inside its walls, held since D-768 (79 outside)


def opening(kind, rot, p=P):
    """A face part's opening (along X, along Y): rot 90 turns a part's length onto Y."""
    o = {"mini": (p["MINI_W"] + p["FUSE_OPEN"], p["MINI_T"] + p["FUSE_OPEN"]),
         "ato": (p["ATO_W"] + p["FUSE_OPEN"], p["ATO_T"] + p["FUSE_OPEN"]),
         "maxi": (p["MAXI_LEN"] + p["FUSE_OPEN"], p["MAXI_FOOT"] + p["FUSE_OPEN"]),   # its holder's top meets the face (D-771)
         "relay": (p["RELAY_W"] + p["RELAY_OPEN"], p["RELAY_D"] + p["RELAY_OPEN"]),
         "usb": p["USBC_PLUG"]}.get(kind)
    if o is None:
        return None
    return (o[1], o[0]) if rot == 90 else o


def derive(p=P):
    d = {}
    g, lab = p["GAP"], p["LABEL"]
    # the relays' block and the blade fuses' strip under it, centred in the box's width
    ro = opening("relay", 90)[1]
    ao = opening("ato", 0)[1]
    rb_h = 2 * (ro + lab) + 2 * g + ao + lab
    d["rb_y0"] = p["WALL"] + (INSIDE_Y - rb_h) / 2
    if rb_h + 2 * g > INSIDE_Y + 1e-6:
        raise ValueError("the relays' block and the blade fuses are %.1f tall inside %.1f" % (rb_h + 2 * g, INSIDE_Y))
    d["relay_y"] = [d["rb_y0"] + ro / 2 + k * (ro + lab + g) for k in range(2)]
    d["ato_y"] = d["rb_y0"] + 2 * (ro + lab + g) + ao / 2
    # the minis' block: its first openings level with the relays' first, its holders on the board, its first column's
    # opening at least one GAP inside the inboard wall
    board_lo, board_hi = p["WALL"] + 0.5, p["WALL"] + INSIDE_Y - 0.5
    inset = (p["MINI_PITCH"] - opening("mini", 90)[0]) / 2          # a mini's opening inside its column
    d["mb_x0"] = max(p["WALL"] + g - inset, board_lo + 0.5 - (p["MINI_PITCH"] - p["MINI_THICK"]) / 2)
    d["mb_pitch_y"] = p["SLOT_OPEN"] + lab + g
    mo = opening("mini", 90)[1]
    d["mb_y0"] = d["rb_y0"] - (p["SLOT_OPEN"] - mo) / 2
    top = d["mb_y0"] + p["SLOT_OPEN"] / 2 - p["MINI_LEN"] / 2
    bottom = d["mb_y0"] + (p["MINI_ROWS"] - 1) * d["mb_pitch_y"] + p["SLOT_OPEN"] / 2 + p["MINI_LEN"] / 2
    face_end = d["mb_y0"] + p["MINI_ROWS"] * d["mb_pitch_y"] - g
    if top < board_lo + 0.5 or bottom > board_hi - 0.5 or face_end > p["WALL"] + INSIDE_Y - g + 1e-6:
        raise ValueError("the minis' block does not fit: holders %.1f..%.1f on a board %.1f..%.1f, its labels end %.1f"
                         % (top, bottom, board_lo, board_hi, face_end))
    # the relays' block: its first opening one GAP from the minis' last
    r_inset = (p["RELAY_PITCH"] - opening("relay", 90)[0]) / 2
    d["rb_x0"] = d["mb_x0"] + p["MINI_COLS"] * p["MINI_PITCH"] - inset + g - r_inset
    d["rb_x1"] = d["rb_x0"] + p["RELAYS_PER_ROW"] * p["RELAY_PITCH"]
    d["inside_x"] = d["rb_x1"] - r_inset + g - p["WALL"]
    d["box_x"] = d["inside_x"] + 2 * p["WALL"]
    d["box_y"] = INSIDE_Y + 2 * p["WALL"]
    # the stack: the board under the plate at the height that stands a fuse's top FUSE_PROUD above it; the loom under it;
    # the floor. The relay sockets then rise through their openings and the MAXI holder's top meets the face (D-771)
    d["board_top"] = -(p["MINI_HOLDER_H"] + p["MINI_BODY_H"] - p["FUSE_PROUD"])
    d["socket_top"] = d["board_top"] + p["SOCKET_H"]
    d["board_bottom"] = d["board_top"] - p["BOARD_T"]
    d["relay_top"] = d["board_top"] + p["SOCKET_H"] + p["RELAY_H"]
    d["box_z"] = -d["board_bottom"] + p["LOOM"] + p["WALL"]
    d["slot_z"] = (d["board_bottom"] - p["SLOT_H"], d["board_bottom"])
    d["board_x"] = d["box_x"] - 2 * p["WALL"] - 1.0
    d["board_y"] = d["box_y"] - 2 * p["WALL"] - 1.0
    return d


# the relays by what feeds them, so each high-current path is short and none crosses another (D-781): the first row's
# from the minis' block on its left - the horn's and the head unit's nearest their fuses at the block's top right, then
# the releases' K3 / K4 and K12, whose coil is on their F33 (D-784), then the pop-ups'; the second row's from the blade
# fuses under it, each blade fuse's output (turned inboard) under or between what it feeds - K16 at the block's edge by
# F48 / F49, which its 87 feeds, its 30 from F41 across over J4 / J5; K13 (fed by its own wires alone) over J5; the
# driver's pair K5 / K6 over F39; K9 straight over F17; the passenger's pair K7 / K8 over F40
# D-815 (2026-10-25): K3, K4, K9, K13 and K16 left the board with F17, F41, F48 and F49 - the releases, the starter, the
# fuel pump and the comfort feeds are PMU outputs. PROVISIONAL PACK: their places are left empty in D-778's arrangement
# (two rows, the first of five, the second of four; the blade fuses F39 / F40 only; the minis' third row five long), the
# box unchanged, so every drawing drawn from here stays right. Y131 re-packs the face and may shrink the box.
RELAY_ROWS = (("K17", "K11", "K12", "K1", "K2"), ("K5", "K6", "K7", "K8"))
# the minis by the net that feeds them, so each group's inputs share one strip of copper (Y127's sheet)
MINIS = ("F1", "F2", "F3", "F12", "F13", "F19", "F22", "F23", "F43", "F44", "F45",      # the always-hot bus (F30)
         "F24",                                                                        # F3's output
         "F15", "F16", "F42", "F46", "F33", "F47", "F37")                              # O12, O10, O1
ATOS = ("F39", "F40")                    # inboard to outboard: the driver's pair's, the passenger's (D-781; F41 and F17 gone, D-815)
# the minis' block, row by row (D-778, D-779): the 21 minis in a boxed grid of three rows, under them F30's MAXI lying
# across five slots and the USB-C lying across the last two ("USB"). Each feed's group together (D-781): the always-hot
# bus's in the first row and the second's left, F45 and F1 at the first row's right end nearest K17 and K11 (F1's
# feed on the top above F45's, so they never cross), F2 (whose
# output stays on the board) past the bus's strip, F3 beside F24, which its output feeds, inside the second row; O10's
# (F33, F47) at the second row's right end toward K3 / K4 and K12; O12's four in the third row's left, F37, then
# K16's F48 / F49 at its right end beside K16
GRID = (("F19", "F22", "F12", "F13", "F2", "F45", "F1"),
        ("F23", "F43", "F44", "F3", "F24", "F33", "F47"),
        ("F42", "F46", "F15", "F16", "F37", "", ""),             # F48 / F49's two slots empty since D-815
        ("F30", "F30", "F30", "F30", "F30", "USB", "USB"))


def face_layout(p=P):
    """Where each face part stands: {ref: (kind, x, y, rot)} in the box's frame - x from the inboard end, y from the
    forward edge, both to the part's centre; rot about z (degrees, 90 = the part's length along Y). Each part's label
    strip is on the seat's side of its opening (opening()). The board's own frame is this less WALL + 0.5."""
    d = derive(p)
    out = {}
    pm, pr = p["MINI_PITCH"], d["mb_pitch_y"]
    assert sorted(r for row in GRID for r in row if r and r not in ("USB", "F30")) == sorted(MINIS)
    for i, row in enumerate(GRID):
        y = d["mb_y0"] + i * pr + p["SLOT_OPEN"] / 2
        for j, ref in enumerate(row):
            if ref in MINIS:
                out[ref] = ("mini", d["mb_x0"] + (j + 0.5) * pm, y, 90)
        for ref, kind, key in (("F30", "maxi", "F30"), ("J7", "usb", "USB")):     # the wide ones, lying across their slots
            cols = [j for j, r in enumerate(row) if r == key]
            if cols:
                out[ref] = (kind, d["mb_x0"] + (cols[0] + cols[-1] + 1) / 2 * pm, y, 0)
    for k, refs in enumerate(RELAY_ROWS):
        for i, ref in enumerate(refs):
            out[ref] = ("relay", d["rb_x0"] + (i + 0.5) * p["RELAY_PITCH"], d["relay_y"][k], 90)
    # the blade fuses lying, their right end under the relays' (their openings end where the relays' do)
    right = d["rb_x1"] - (p["RELAY_PITCH"] - opening("relay", 90)[0]) / 2
    aw = opening("ato", 0)[0]
    for i, ref in enumerate(reversed(ATOS)):
        out[ref] = ("ato", right - aw / 2 - i * p["ATO_PITCH"], d["ato_y"], 0)
    # J4 / J5 under the plain patch at the strip's inboard end: their pins' 3 mm clear of the minis' last holders, the
    # relays' sockets above and the board's edge; their lugs side by side, pointing forward at the grommet (D-776)
    k = p["REDCUBE_PINS"] / 2 + p["REDCUBE_HOLE"] / 2 + p["REDCUBE_CLEAR"]
    foot = {"mini": p["MINI_THICK"] / 2, "usb": 5.015, "maxi": p["MAXI_LEN"] / 2}   # the USB4115's courtyard half-length
    holder_edge = max(x + foot[kind] for ref, (kind, x, y, r) in out.items()
                      if kind in foot and y > d["relay_y"][1])               # the block's bottom row's last part
    sock_edge = d["relay_y"][1] + p["SOCKET_W"] / 2
    y_lo, y_hi = sock_edge + k, INSIDE_Y + p["WALL"] + 0.5 - k
    if y_lo > y_hi + 1e-6:
        raise ValueError("J4 / J5 find no room between the relays' sockets and the board's edge (%.2f > %.2f)" % (y_lo, y_hi))
    yj = (y_lo + y_hi) / 2
    x4 = holder_edge + k
    x5 = x4 + 2 * p["LUG_PALM_R"] + p["CABLE_CLEAR"]
    first_ato = min(x for ref, (kind, x, y, r) in out.items() if kind == "ato") - p["ATO_LEN"] / 2
    if x5 + k > first_ato:
        raise ValueError("J5 runs under the first blade fuse")
    out["J4"] = ("lug", x4, yj, 0)
    out["J5"] = ("lug", x5, yj, 0)
    return out


def slot_x(p=P):
    """The grommet's centre along X in the forward wall: in line with J4 / J5's lugs (D-776)."""
    f = face_layout(p)
    return (f["J4"][1] + f["J5"][1]) / 2


if __name__ == "__main__":
    d = derive()
    for k in ("box_x", "box_y", "box_z", "board_x", "board_y", "board_top", "socket_top", "relay_top", "slot_z", "mb_x0",
              "mb_y0", "rb_x0", "rb_x1", "rb_y0", "relay_y", "ato_y"):
        v = d[k]
        print("%-12s %s" % (k, [round(x, 2) for x in v] if isinstance(v, (tuple, list)) else round(v, 2)))
    for ref, v in sorted(face_layout().items()):
        if v[0] not in ("relay", "mini"):
            print("%-4s %s" % (ref, tuple(round(x, 1) if isinstance(x, float) else x for x in v)))
    print("slot_x", round(slot_x(), 1))
