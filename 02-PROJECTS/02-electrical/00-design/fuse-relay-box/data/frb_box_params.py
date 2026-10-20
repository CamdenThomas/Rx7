"""The Fuse & Relay Box's envelope - plan 6 (Y129; D-727, D-764, D-765, D-767). Owns no fact of the record: every
figure is a part's (00-CAR specs, named on its line) or a choice said here, and derive() computes the rest. The board's
layout (Y130, tools/frb_board_pcb.py) and the 3D model (Y131) read it.

The frame: X along the box's length (fore and aft in the car), Y across it from the inboard face (toward the car's centre,
Y = 0) outboard, Z up from the face plate's top (Z = 0; the box hangs below it, the relays stand above it).

The face plate (D-767) is on top: the fuse tops flush with it, the relays standing up out of it. The board sits under it
at the depth that brings a mini fuse's top flush. The DRB receptacle in the DRBM-3A flange is on the inboard face, under
the board; its leads bend up to the board's pads.
"""

P = {
    # ---- the plug on the inboard face (00-CAR SP-8327 to SP-8330, SP-8308)
    "FLANGE_L": 181.05,        # the DRBM-3A's outline, its long side along X
    "FLANGE_H": 98.55,         # its short side along Z
    "FLANGE_SCREW_X": 162.00,  # its four screws' centres
    "FLANGE_SCREW_Z": 79.50,
    "FLANGE_SCREW_D": 7.00,    # their holes in the wall
    "SCREW_LAND": 2.5,         # wall left round each screw hole (a choice: a printed wall's edge)
    "RECEPT_H": 75.34,         # the receptacle's height (SP-8308), centred on the flange's cutout
    "RECEPT_IN": 58.19,        # its length inside the wall
    "LEAD_BEND": 25.0,         # room behind it for its leads to turn up to the board (a choice: 14 AWG at 6 x OD)
    # ---- the face (00-CAR SP-8323 to SP-8325, SP-8318, S-499)
    "RELAY_PITCH_X": 24.0,     # a socket 21.04 long, a relay 23 wide: 1 mm rib between (a choice)
    "RELAY_PITCH_Y": 17.5,     # a socket 15.71 deep, a relay 15.5: 1.8 between
    "RELAYS_PER_ROW": 7,       # 14 relays (K9 among them since D-731) in two rows of 7
    "MINI_PITCH": 8.0,         # a 3568 6.73 thick: 1.27 between - a fuse puller's grip
    "MINI_LEN": 16.0,          # the 3568 across its row
    "ATO_PITCH": 8.5,          # a 3557-2 6.8 thick
    "ATO_LEN": 19.8,
    "MAXI_LEN": 35.8,          # a 3555-2, laid along the row
    "MAXI_PITCH": 13.0,
    "SERVICE_W": 40.0,         # the USB-C socket and DP-DIAG's flanged DT04-4P side by side in the service row (a choice)
    "LUG_PAD": 11.0,           # J4 / J5, the stud leads' M6 lug pads under the face (KiCad MountingHole_6.4mm_M6_Pad)
    "USB_W": 14.0,             # the panel-mount USB-C socket's flange in the face (a class figure - confirm on the part)
    "DIAG_W": 26.0,            # DP-DIAG's flanged DT04-4P (P129) in the face (a class figure - confirm on the part)
    "LABEL": 5.0,              # each row's label strip: the code and rating, moulded (D-767)
    "GAP": 2.0,                # between rows (a choice)
    # ---- the stack (Z): the fuse's top flush with the face plate's
    "PLATE_T": 2.5,            # the printed face plate
    "MINI_HOLDER_H": 7.37,     # the 3568 above the board (SP-8323)
    "MINI_BODY_H": 8.8,        # the mini fuse's body above its blades (00-CAR SP-8343's sheet: 8.8)
    "BOARD_T": 1.6,
    "THT_TAIL": 3.0,           # the through-hole leads under the board
    "SOCKET_H": 14.50,         # the DZ82 above the board (SP-8318)
    "RELAY_H": 25.4,           # the 871's body (S-499)
    "WALL": 2.5,               # the printed box's walls (a choice, as the CU's)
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
    "FLANGE_T": 46.56,         # the flange's depth through the wall (SP-8327)
}


def derive(p=P):
    d = {}
    # the inboard face must carry the flange's screws; the flange's own outline may overhang it a little
    d["face_min_x"] = p["FLANGE_SCREW_X"] + p["FLANGE_SCREW_D"] + 2 * p["SCREW_LAND"]
    d["face_min_z"] = p["FLANGE_SCREW_Z"] + p["FLANGE_SCREW_D"] + 2 * p["SCREW_LAND"]
    # the face's rows across Y, from the inboard side: the service row, the minis, two relay rows
    # each row with its own label strip below it, so every label sits by its part (D-767)
    rows = [("service", max(p["MAXI_LEN"] / 2 + 2, p["ATO_LEN"], 20.0)), ("minis", p["MINI_LEN"]),
            ("relays1", p["RELAY_PITCH_Y"]), ("relays2", p["RELAY_PITCH_Y"])]
    y, d["rows"] = p["WALL"] + p["GAP"], {}
    for name, h in rows:
        d["rows"][name] = (y, y + h)
        y += h + p["LABEL"] + p["GAP"]
    d["inside_y"] = y - p["WALL"]
    # the length: the relays' row, the minis' row, the service row, against the flange's face
    n_mini = 21                                      # the 3568s (fuses with box FRB, holder mini - Y127)
    d["len_relays"] = p["RELAYS_PER_ROW"] * p["RELAY_PITCH_X"]
    d["len_minis"] = n_mini * p["MINI_PITCH"]
    # the service row: J4, F30 (MAXI), F17 F39 F40 F41 (3557-2 - F17 at 30 A in Keystone's UL 30 A holder, Y130), J5,
    # the USB-C socket, DP-DIAG
    d["len_service"] = (2 * p["LUG_PAD"] + p["MAXI_LEN"] + 4 * p["ATO_PITCH"] + p["USB_W"] + p["DIAG_W"]
                        + 7 * p["GAP"])
    d["inside_x"] = max(d["len_relays"], d["len_minis"], d["len_service"]) + 2 * p["GAP"]
    d["box_x"] = max(d["inside_x"] + 2 * p["WALL"], d["face_min_x"])
    d["box_y"] = max(d["inside_y"] + 2 * p["WALL"], p["RECEPT_IN"] + p["LEAD_BEND"] + 2 * p["WALL"])
    # the stack: the board under the plate at the depth that brings a fuse's top flush
    d["board_top"] = -(p["MINI_HOLDER_H"] + p["MINI_BODY_H"])
    d["board_bottom"] = d["board_top"] - p["BOARD_T"]
    d["relay_top"] = d["board_top"] + p["SOCKET_H"] + p["RELAY_H"]
    # the receptacle under the board's leads, the flange centred on it
    recept_top = d["board_bottom"] - p["THT_TAIL"] - 1.0
    recept_mid = recept_top - p["RECEPT_H"] / 2
    d["flange_z"] = (recept_mid - p["FLANGE_H"] / 2, recept_mid + p["FLANGE_H"] / 2)
    d["box_z"] = -min(d["flange_z"][0], recept_mid - d["face_min_z"] / 2) + p["WALL"]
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
    """Where each face part stands: {ref: (kind, x, y, rot)} in the box's frame - x from the box's end, y from its
    inboard face, both to the part's centre; rot about z (degrees). The board's own frame is this less WALL + 0.5."""
    d = derive(p)
    out = {}
    x0 = p["WALL"] + p["GAP"]
    ys, ym = [sum(d["rows"][r]) / 2 for r in ("service", "minis")]
    for row, refs in enumerate(RELAY_ROWS):
        y = sum(d["rows"]["relays%d" % (row + 1)]) / 2
        for i, ref in enumerate(refs):
            out[ref] = ("relay", x0 + p["RELAY_PITCH_X"] * (i + 0.5), y, 0)
    for i, ref in enumerate(MINIS):
        out[ref] = ("mini", x0 + p["MINI_PITCH"] * (i + 0.5), ym, 90)
    x = x0
    # the feed and ground lugs first, at the end where the DRBM-3A's studs are, so their 2 AWG / 4 AWG leads are short
    for ref, kind, w in (("J4", "lug", p["LUG_PAD"]), ("J5", "lug", p["LUG_PAD"]), ("F30", "maxi", p["MAXI_LEN"]),
                         ("F17", "ato", p["ATO_PITCH"]), ("F39", "ato", p["ATO_PITCH"]), ("F40", "ato", p["ATO_PITCH"]),
                         ("F41", "ato", p["ATO_PITCH"]), ("J7", "usb", p["USB_W"]), ("J6", "diag", p["DIAG_W"])):
        out[ref] = (kind, x + w / 2, ys, 0 if kind in ("maxi", "lug", "usb", "diag") else 90)
        x += w + p["GAP"]
    return out


if __name__ == "__main__":
    d = derive()
    for k in ("box_x", "box_y", "box_z", "board_x", "board_y", "board_top", "relay_top", "flange_z",
              "len_relays", "len_minis", "len_service", "face_min_x", "face_min_z", "rows"):
        v = d[k]
        print("%-12s %s" % (k, tuple(round(x, 2) for x in v) if isinstance(v, tuple) else
                            {a: tuple(round(x, 2) for x in b) for a, b in v.items()} if isinstance(v, dict) else round(v, 2)))
