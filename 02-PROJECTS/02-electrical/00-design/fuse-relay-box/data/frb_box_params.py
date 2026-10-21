"""The Fuse & Relay Box's envelope - plan 6 (Y129; D-727, D-764, D-765, D-767 to D-777). Owns no fact of the record:
every figure is a part's (00-CAR specs, named on its line) or a choice said here, and derive() computes the rest. The
board's layout (Y130, tools/frb_board_pcb.py) and the 3D model (Y131) read it.

The frame (D-768): X along the box's length, across the car, from its inboard end (X = 0, toward the car's centre)
outboard; Y across it from its forward edge (toward the windscreen, Y = 0) back toward the seat; Z up from the face
plate's top (Z = 0; the box hangs below it, the relays stand above it).

The face plate (D-767) is on top: the fuse tops 5 mm proud of it (D-771), the relays standing up out of it, in three rows along X -
the minis, then two rows of relays, each with its label strip on the seat's side of it. Beside the rows, at the inboard
end, the service block: F30's MAXI, the four blade fuses, the USB-C socket and DP-DIAG. The board sits right under the
plate; under the board only its own leads and the pigtail's wires, soldered to pads on its underside and gathered to one
flat sealed grommet in the forward wall by the inboard corner (D-768, D-776). The DRB pair and its studs are on a
bracket inboard of the box, on that pigtail.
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
    "SLOT_W": 40.0,            # the flat grommet's slot in the forward wall by the inboard corner, along X (D-776)
    "SLOT_H": 20.0,            # and along Z: 800 mm2, the bundle at about 60 % fill
    "LOOM": 20.0,              # the space under the board for the wires to gather to the slot (= SLOT_H)
    # ---- the face (00-CAR SP-8323 to SP-8325, SP-8318, S-499)
    "RELAY_PITCH_X": 24.0,     # a socket 21.04 long, a relay 23 wide: 1 mm rib between (a choice)
    "RELAY_PITCH_Y": 17.5,     # a socket 15.71 deep, a relay 15.5: 1.8 between
    "RELAYS_PER_ROW": 7,       # 14 relays (K9 among them since D-731) in two rows of 7
    "MINI_PITCH": 8.0,         # a 3568 6.73 thick: 1.27 between - a fuse puller's grip
    "MINI_LEN": 16.0,          # the 3568 across its row
    "ATO_PITCH": 8.5,          # a 3557-2 6.8 thick
    "ATO_LEN": 19.8,
    "MAXI_LEN": 35.8,          # a 3555-2, its length along Y in the service block
    "MAXI_FOOT": 11.0,         # its width
    # J4 / J5, the pigtail's feed and ground on Würth 7461097 REDCUBE M6 press-fit terminals under the board (D-775;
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
    "USB_W": 14.0,             # the room the face keeps under the circle along Y (the old panel socket's, D-774), plain face
                               # over J4 / J5 since D-777 - kept so the face's grid stays D-773's (a class
                               # figure - confirm on P300)
    "USB_D": 9.0,              # and across it
    "USBC_MOUTH": (8.34, 2.56),  # the USB4115's shell mouth (00-CAR SP-8345), its ends fully round
    "USBC_BODY": (8.94, 3.16),   # its body on the board, 9.30 tall (SP-8345; D-777)
    "USBC_H": 9.30,
    "USBC_PLUG": (12.8, 7.0),    # the plug's overmold, which the face's opening takes so the plug seats (USB-C's 12.35 x 6.5 max)
    "RING_DEPTH": 1.0,           # the circle's recess in the face round the USB-C's opening (D-777)
    "DIAG_W": 16.0,            # the circle in the face (D-773): DP-DIAG's until D-777, now the USB-C's round recess (P129 is the plain DT04-4P, 20 x 21 -
                               # the panel-mount form and its flange confirm on the part; D-773)
    "DIAG_HOLE": 16.0,         # DP-DIAG's round hole in the face, the circle seen (D-773)
    "DIAG_D": 16.0,            # DP-DIAG's room along Y: its circle (D-774)
    "RELAY_OPEN": 0.6,         # a relay's opening in the face over its body (a choice)
    "LABEL": 5.0,              # each row's label strip: the code and rating, moulded (D-767)
    "GAP": 2.0,                # between rows and blocks (a choice)
    # ---- the stack (Z): the fuse tops proud of the face plate, enough for fingers (D-771)
    "FUSE_PROUD": 5.0,         # a mini or blade fuse's top above the face: his 4 mm or more, leaving 1.3 under the plate (D-771)
    "PLATE_T": 2.5,            # the printed face plate
    "MINI_HOLDER_H": 7.37,     # the 3568 above the board (SP-8323)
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
}


def derive(p=P):
    d = {}
    # the three rows across Y, from the forward edge: the minis, two relay rows, each with its label strip behind it
    rows = [("minis", p["MINI_LEN"]), ("relays1", p["RELAY_PITCH_Y"]), ("relays2", p["RELAY_PITCH_Y"])]
    y, d["rows"] = p["WALL"] + p["GAP"], {}
    for name, h in rows:
        d["rows"][name] = (y, y + h)
        y += h + p["LABEL"] + p["GAP"]
    d["inside_y"] = y - p["WALL"]
    # the service block beside the rows (D-769): the four blade fuses in a row at its top, running on from the minis;
    # below them F30's MAXI along Y against the relays (column B) and, to its left, DP-DIAG with the USB-C socket behind
    # it (column A), the J4 / J5 lugs under the USB-C socket
    d["col_a"] = max(p["DIAG_W"], p["USB_W"], p["REDCUBE_PINS"] + p["REDCUBE_HOLE"] + 2 * p["REDCUBE_CLEAR"] - 2 * p["GAP"])
    d["redcube_keep"] = p["REDCUBE_PINS"] / 2 + p["REDCUBE_HOLE"] / 2 + p["REDCUBE_CLEAR"]   # a terminal's centre to what it must clear
    d["col_b"] = p["MAXI_FOOT"]
    d["service_x"] = max(4 * p["ATO_PITCH"], d["col_a"] + p["GAP"] + d["col_b"])
    d["service_y"] = p["ATO_LEN"] + p["LABEL"] + p["GAP"] + max(
        p["MAXI_LEN"] + p["LABEL"], p["DIAG_D"] + p["LABEL"] + p["GAP"] + p["USB_W"] + p["LABEL"])
    d["inside_y"] = max(d["inside_y"], d["service_y"] + 2 * p["GAP"])
    # the length: the service block, then the rows
    n_mini = 21                                      # the 3568s (fuses with box FRB, holder mini - Y127)
    d["len_relays"] = p["RELAYS_PER_ROW"] * p["RELAY_PITCH_X"]
    d["len_minis"] = n_mini * p["MINI_PITCH"]
    d["rows_x0"] = p["WALL"] + p["GAP"] + d["service_x"] + p["GAP"]
    d["inside_x"] = d["rows_x0"] - p["WALL"] + max(d["len_relays"], d["len_minis"]) + p["GAP"]
    d["box_x"] = d["inside_x"] + 2 * p["WALL"]
    d["box_y"] = d["inside_y"] + 2 * p["WALL"]
    # the stack: the board under the plate at the height that stands a fuse's top FUSE_PROUD above it; the loom under it;
    # the floor. The relay sockets then rise through their openings and the MAXI holder's top meets the face (D-771)
    d["board_top"] = -(p["MINI_HOLDER_H"] + p["MINI_BODY_H"] - p["FUSE_PROUD"])
    d["socket_top"] = d["board_top"] + p["SOCKET_H"]
    d["board_bottom"] = d["board_top"] - p["BOARD_T"]
    d["relay_top"] = d["board_top"] + p["SOCKET_H"] + p["RELAY_H"]
    d["box_z"] = -d["board_bottom"] + p["LOOM"] + p["WALL"]
    d["slot_z"] = (d["board_bottom"] - p["SLOT_H"], d["board_bottom"])
    d["slot_x"] = p["WALL"] + p["GAP"] + p["SLOT_W"] / 2          # its centre from the inboard end (D-776)
    d["board_x"] = d["box_x"] - 2 * p["WALL"] - 1.0
    d["board_y"] = d["box_y"] - 2 * p["WALL"] - 1.0
    return d


RELAY_ROWS = (("K1", "K2", "K3", "K4", "K11", "K12", "K17"), ("K5", "K6", "K7", "K8", "K9", "K13", "K16"))
# the minis by the net that feeds them, so each group's inputs share one strip of copper (Y127's sheet)
MINIS = ("F1", "F2", "F3", "F12", "F13", "F19", "F22", "F23", "F43", "F44", "F45",      # the always-hot bus (F30)
         "F24",                                                                        # F3's output
         "F15", "F16", "F42", "F46", "F33", "F47", "F37",                              # O12, O10, O1
         "F48", "F49")                                                                 # K16's 87


def face_layout(p=P):
    """Where each face part stands: {ref: (kind, x, y, rot)} in the box's frame - x from the inboard end, y from the
    forward edge, both to the part's centre; rot about z (degrees, 90 = the part's length along Y). The board's own
    frame is this less WALL + 0.5. Each part's label strip is on the seat's side of it (+y)."""
    d = derive(p)
    out = {}
    x0 = d["rows_x0"]
    ym = sum(d["rows"]["minis"]) / 2
    for row, refs in enumerate(RELAY_ROWS):
        y = sum(d["rows"]["relays%d" % (row + 1)]) / 2
        for i, ref in enumerate(refs):
            out[ref] = ("relay", x0 + p["RELAY_PITCH_X"] * (i + 0.5), y, 0)
    for i, ref in enumerate(MINIS):
        out[ref] = ("mini", x0 + p["MINI_PITCH"] * (i + 0.5), ym, 90)
    # the service block (D-769), snapped to the rows' grid (D-770): the blade fuses one pitch before F1, so they and the
    # minis run as one row; the circle halfway between the blade fuses' labels and the room kept under it (D-770, D-774),
    # the USB-C in it since D-777; F30 as D-772 below
    y0 = p["WALL"] + p["GAP"]
    x0s = p["WALL"] + p["GAP"]
    for i, ref in enumerate(("F17", "F39", "F40", "F41")):
        out[ref] = ("ato", x0 + p["MINI_PITCH"] / 2 - p["ATO_PITCH"] * (4 - i), y0 + p["ATO_LEN"] / 2, 90)
    y_line = d["rows"]["relays2"][1]                 # the bottom label line
    xa = x0s + d["col_a"] / 2
    # F30's slot halfway between the circle and the first relays' openings (D-773), centred on the two relay rows (D-772)
    x_relay_open = x0 + (p["RELAY_PITCH_X"] - p["RELAY_W"]) / 2 - p["RELAY_OPEN"] / 2
    y_relays = (sum(d["rows"]["relays1"]) + sum(d["rows"]["relays2"])) / 4
    x30 = (xa + p["DIAG_HOLE"] / 2 + x_relay_open) / 2
    if x30 - (p["MAXI_FOOT"] + 1.0) / 2 < xa + p["DIAG_W"] / 2:     # its slot must clear the circle
        raise ValueError("F30's slot runs into the circle: narrow DIAG_W or widen the block")
    out["F30"] = ("maxi", x30, y_relays, 90)
    yu = y_line - p["USB_W"] / 2                 # the room under the circle, plain face over J4 / J5 (D-777)
    y_top = y0 + p["ATO_LEN"] + p["LABEL"]          # under the blade fuses' labels
    slack = (yu - p["USB_W"] / 2) - y_top - (p["DIAG_D"] + p["LABEL"])
    ring_y = y_top + slack / 2 + p["DIAG_D"] / 2
    out["J7"] = ("usb", xa, ring_y, 90)             # the USB-C in the circle, its length along Y (D-774, D-777)
    # the feed and ground terminals under the USB-C socket's column, their lugs pointing straight at the forward wall's grommet
    # (D-776): J4 by the inboard wall, J5 behind it and to the side so its cable passes J4's body; each clear of the board's
    # edge, the USB-C's pads and the other by REDCUBE_CLEAR (D-775), J5's pins clear of F30's holder
    k = d["redcube_keep"]
    x4 = p["WALL"] + 0.5 + k
    y4 = ring_y + p["DIAG_HOLE"] / 2 + 0.5 + k        # as when DP-DIAG's body came through the board here (D-776)
    if y4 - k + p["REDCUBE_CLEAR"] < ring_y + 5.015 + p["REDCUBE_CLEAR"]:   # the USB4115's courtyard, half its length
        raise ValueError("J4 runs into the USB-C's pads")
    x5 = x4 + max(p["REDCUBE"], p["AWG2_OD"]) / 2 + p["CABLE_CLEAR"] + p["AWG4_OD"] / 2   # past J4's body and its cable
    y5 = y4 + p["REDCUBE"] / 2 + p["CABLE_CLEAR"] + p["LUG_PALM_R"]
    if x5 + k - p["REDCUBE_CLEAR"] > out["F30"][1] - p["MAXI_FOOT"] / 2:
        raise ValueError("J5's pins run under F30's holder: widen the service block")
    if y5 + k > d["board_y"] + p["WALL"] + 0.5:
        raise ValueError("J5 runs off the board's edge")
    for ref, xx, yy in (("J4", x4, y4), ("J5", x5, y5)):
        out[ref] = ("lug", xx, yy, 0)
    return out


if __name__ == "__main__":
    d = derive()
    for k in ("box_x", "box_y", "box_z", "board_x", "board_y", "board_top", "socket_top", "relay_top", "slot_z", "service_x",
              "service_y", "rows_x0", "len_relays", "len_minis", "rows"):
        v = d[k]
        print("%-12s %s" % (k, tuple(round(x, 2) for x in v) if isinstance(v, tuple) else
                            {a: tuple(round(x, 2) for x in b) for a, b in v.items()} if isinstance(v, dict) else round(v, 2)))
    for ref, v in sorted(face_layout().items()):
        if v[0] not in ("relay", "mini"):
            print("%-4s %s" % (ref, tuple(round(x, 1) if isinstance(x, float) else x for x in v)))
