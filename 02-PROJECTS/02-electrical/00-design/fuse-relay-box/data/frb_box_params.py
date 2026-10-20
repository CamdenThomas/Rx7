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
    "RELAYS_PER_ROW": 7,       # 13 relays in rows of 7 and 6
    "MINI_PITCH": 8.0,         # a 3568 6.73 thick: 1.27 between - a fuse puller's grip
    "MINI_LEN": 16.0,          # the 3568 across its row
    "ATO_PITCH": 8.5,          # a 3557-2 6.8 thick
    "ATO_LEN": 19.8,
    "MAXI_LEN": 35.8,          # a 3555-2, laid along the row
    "MAXI_PITCH": 13.0,
    "SERVICE_W": 40.0,         # the USB-C socket and DP-DIAG's flanged DT04-4P side by side in the service row (a choice)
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
}


def derive(p=P):
    d = {}
    # the inboard face must carry the flange's screws; the flange's own outline may overhang it a little
    d["face_min_x"] = p["FLANGE_SCREW_X"] + p["FLANGE_SCREW_D"] + 2 * p["SCREW_LAND"]
    d["face_min_z"] = p["FLANGE_SCREW_Z"] + p["FLANGE_SCREW_D"] + 2 * p["SCREW_LAND"]
    # the face's rows across Y, from the inboard side: the service row, the minis, two relay rows
    rows = [("service", max(p["MAXI_LEN"] / 2 + 2, p["ATO_LEN"], 20.0)), ("minis", p["MINI_LEN"]),
            ("relays", 2 * p["RELAY_PITCH_Y"])]
    y, d["rows"] = p["WALL"] + p["GAP"], {}
    for name, h in rows:
        d["rows"][name] = (y, y + h)
        y += h + p["LABEL"] + p["GAP"]
    d["inside_y"] = y - p["WALL"]
    # the length: the relays' row, the minis' row, the service row, against the flange's face
    n_mini = 21                                      # the 3568s (fuses with box FRB, holder mini - Y127)
    d["len_relays"] = p["RELAYS_PER_ROW"] * p["RELAY_PITCH_X"]
    d["len_minis"] = n_mini * p["MINI_PITCH"]
    d["len_service"] = 2 * p["MAXI_LEN"] + 2 + 3 * p["ATO_PITCH"] + p["SERVICE_W"]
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


if __name__ == "__main__":
    d = derive()
    for k in ("box_x", "box_y", "box_z", "board_x", "board_y", "board_top", "relay_top", "flange_z",
              "len_relays", "len_minis", "len_service", "face_min_x", "face_min_z", "rows"):
        v = d[k]
        print("%-12s %s" % (k, tuple(round(x, 2) for x in v) if isinstance(v, tuple) else
                            {a: tuple(round(x, 2) for x in b) for a, b in v.items()} if isinstance(v, dict) else round(v, 2)))
