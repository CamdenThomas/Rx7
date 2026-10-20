"""Every number of the distribution panel's drawing (D-689, D-674, D-677; work row Y69; 03-cad cad_plan
CX17). The ONE place numbers live: `cad/panel.py` and `tools/box_cad.py` hold no dimension of their own.

Each row of TABLE is (NAME, value, unit, what it is, confirm). `confirm` is empty for a number that
comes from a drawing, a datasheet or a ruling, and says why for a guess. Nothing here has been
measured (R11): the footwell space is work row M-1's, the RTMR figures are read off Eaton's drawing
(00-CAR SP-8260, secondary), the PMU-24 is its vendor STEP, the EMU Black its vendor IGES, and the
rest are estimates until the parts are in hand. Change a value, run

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/distribution-panel/cad/panel.py

and the panel rebuilds; a part that no longer fits comes back as a sentence naming it.

Frame: box_cad.py's - mm, z up out of the plate, x across, +y the plug wall (the legs' receptacles),
the plate's centre at the origin. The front zone (the blocks and the sockets under their cover) is
toward -y; the back zone (the feed stud, the big-fuse bank, the ground bar, the small board) behind
it, then 60 mm of wiring room, then the plug wall. The EMU Black stands on its own bracket at -x, beside the engine leg's
receptacles, and the PMU-24 on its own at +x (D-674: beside the panel on their own leads).
"""

TABLE = [
    # --- the plate
    ("PLATE_W", 420.0, "mm", "the mounting plate across (x)", "estimate from the parts' footprints; the footwell space is M-1's"),
    ("PLATE_D", 290.0, "mm", "the mounting plate along y, front zone to plug wall", "estimate, as PLATE_W"),
    ("PLATE_T", 3.0, "mm", "the plate's thickness (aluminium, P243)", "estimate"),
    ("MARGIN", 12.0, "mm", "the clear edge round the plate and between zones", "estimate"),
    # --- the front zone: two RTMR blocks and three single sockets under a cover (D-689)
    ("RTMR_W", 105.4, "mm", "a Bussmann RTMR 15305 block across, with its deep cover (P262)", "00-CAR SP-8260 reads 105.4 off the drawing, secondary - confirm against Eaton's print"),
    ("RTMR_D", 86.0, "mm", "the block's depth, with its deep cover", "00-CAR SP-8260 (86.0), secondary - confirm"),
    ("RTMR_H", 112.8, "mm", "the block's height with the deep cover (B151-7168-2-J)", "00-CAR SP-8260 (112.8), secondary - confirm"),
    ("RTMR_GAP", 10.0, "mm", "between block A and block B, and to the sockets", "estimate: a hand's room to lift a cover"),
    ("SOCKET_W", 27.0, "mm", "a panel-mount micro relay socket (P006, Waytek 75290) across", "harness_devices.py's stand-in; TE's drawing not read - confirm"),
    ("SOCKET_D", 34.5, "mm", "the socket's depth", "as SOCKET_W"),
    ("SOCKET_H", 24.6, "mm", "the socket's height above the plate", "as SOCKET_W"),
    ("SOCKET_GAP", 6.0, "mm", "between the three sockets (K11, K13, K16)", "estimate"),
    ("RELAY_W", 15.5, "mm", "an ISO micro 280 relay (P003) across", "harness_devices.py's stand-in from the ISO 280 outline - confirm"),
    ("RELAY_D", 23.0, "mm", "the relay's depth", "as RELAY_W"),
    ("RELAY_H", 36.6, "mm", "the relay's height standing in its socket", "as RELAY_W"),
    ("COVER_CLEAR", 10.0, "mm", "the removable cover's clearance round the blocks and sockets", "estimate"),
    ("COVER_T", 2.5, "mm", "the cover's wall and top thickness", "estimate: a bent aluminium or printed cover (P243)"),
    # --- the back zone (D-689): the feed stud, the big-fuse bank, the ground bar, the small board
    ("FEED_BASE_W", 40.0, "mm", "the feed stud's insulated base across (C03 in, C10 to the PMU's stud)", "estimate: a bolt-down insulated stud base; no part picked"),
    ("FEED_BASE_D", 30.0, "mm", "the base's depth", "estimate"),
    ("FEED_BASE_H", 22.0, "mm", "the base's height", "estimate"),
    ("FEED_STUD_R", 4.76, "mm", "the feed stud's radius (3/8 in)", "the heavy lugs are 3/8 in (parts P064); the stud size itself is not ruled - confirm"),
    ("FEED_STUD_H", 25.0, "mm", "the stud's length above its base", "estimate: two lugs and a nut"),
    ("BIG_HOLDER_W", 40.0, "mm", "a bolt-mount MIDI / MAXI holder of the big-fuse bank (P241) across", "estimate; the holder is the CAD pass's part to pick - confirm"),
    ("BIG_HOLDER_D", 22.0, "mm", "the holder's depth", "estimate"),
    ("BIG_HOLDER_H", 32.0, "mm", "the holder's height with its fuse in", "estimate"),
    ("BIG_GAP", 8.0, "mm", "between the four holders (F30, F39, F40, F41)", "estimate"),
    ("GND_BAR_W", 110.0, "mm", "the ground bar (N57, N58) along the plate", "estimate: a copper bar on two insulators, two 3/8 studs and the legs' return screws"),
    ("GND_BAR_D", 12.0, "mm", "the bar's depth", "estimate"),
    ("GND_BAR_H", 15.0, "mm", "the bar's height above the plate, insulators included", "estimate"),
    ("GND_STUD_R", 4.76, "mm", "the bar's two 3/8 studs (the 4 AWG lead N58, the PMU's pin 25 lead N57)", "estimate, as FEED_STUD_R"),
    ("GND_STUD_H", 22.0, "mm", "the studs' length above the bar", "estimate"),
    ("BOARD_W", 90.0, "mm", "the small board (P244) across", "estimate: a few dozen through-hole parts (the A8 wake stage, the bias and series resistors, the diodes, the TVS)"),
    ("BOARD_D", 60.0, "mm", "the board's depth", "estimate"),
    ("BOARD_T", 1.6, "mm", "the board's thickness", "a standard FR4 board"),
    ("BOARD_STANDOFF", 8.0, "mm", "the board's standoffs above the plate", "estimate"),
    ("TVS_R", 4.5, "mm", "the main-feed TVS (P136) body radius, an axial 5 kW part", "estimate: a 5KP-class axial body is 9.1 mm across (a maker's outline) - confirm the part"),
    ("TVS_L", 22.0, "mm", "the TVS body length", "estimate, as TVS_R"),
    ("ROW_GAP", 12.0, "mm", "between the back zone's rows", "estimate"),
    # --- the plug wall and the wiring room
    ("WIRING_ROOM", 60.0, "mm", "clear behind every receptacle for the wires to leave", "the rule the dash spaces were measured to (V-055, E24)"),
    ("WALL_T", 3.0, "mm", "the plug wall standing along +y", "estimate"),
    ("WALL_H", 70.0, "mm", "the plug wall's height", "estimate: an HDP24 flange is 44 square (the connectors' manifest), plus room over and under"),
    ("HDP_FLANGE", 50.8, "mm", "an HDP24 24-shell threaded receptacle's round flange diameter, 2.000 in (it has a flat at 47.63)", "TE's drawing HDP24-24-XXP/SX rev L (00-CAR SP-8270)"),
    ("HDP_FLANGE_T", 2.54, "mm", "the flange's thickness, 0.100 in", "TE's drawing (SP-8270)"),
    ("HDP_R", 21.4, "mm", "the threaded body's radius: 1-11/16 in UNEF, through a D-shaped hole in the wall, the jam nut behind", "TE's drawing (SP-8270); the hole's size is in TE's 0425-021-0000, not read - confirm"),
    ("HDP_DEPTH", 39.3, "mm", "the receptacle's body behind the flange, 1.648 in overall less the flange, where the thread, the jam nut and the contacts' rear are", "TE's drawing (SP-8270), the grommet's protrusion excluded"),
    ("HDP_PITCH", 58.0, "mm", "between the five receptacles' centres along the wall", "estimate: the 50.8 flange, the jam nut's wrench and a hand"),
    ("HDP_ZC", 35.0, "mm", "the receptacles' centre height above the plate", "estimate"),
    ("GLAND_R", 11.0, "mm", "a cable gland's body radius (the hard-wired bundles' way out, the PMU's and the ECU's leads in)", "estimate: an M20 gland"),
    ("GLAND_H", 18.0, "mm", "the gland's length", "estimate"),
    ("GLAND_PITCH", 30.0, "mm", "between glands on the wall", "estimate"),
    ("GLAND_ZC", 22.0, "mm", "the glands' centre height above the plate", "estimate"),
    # --- the PMU-24 and the EMU Black beside the panel (D-674)
    ("PMU_GAP", 20.0, "mm", "from the plate's +x edge to the PMU's bracket", "estimate"),
    ("PMU_BRACKET_T", 3.0, "mm", "the PMU's own bracket plate", "estimate"),
    ("PMU_BRACKET_MARGIN", 10.0, "mm", "the bracket round the PMU's footprint", "estimate"),
    ("ECU_GAP", 20.0, "mm", "from the plate's -x edge to the EMU Black's bracket", "estimate"),
    ("ECU_W", 91.1, "mm", "the EMU Black's case across", "its vendor IGES's bounding box (00-CAR cad ecumaster-emu-black-cad-ecumaster, 91 x 150 x 32)"),
    ("ECU_D", 150.0, "mm", "the EMU Black's case along", "as ECU_W"),
    ("ECU_H", 32.1, "mm", "the EMU Black's case height", "as ECU_W"),
    ("TAIL_SLACK", 1.3, "x", "a tail's cut length over its straight line, from the PMU's or the ECU's connector to a receptacle's rear", "estimate: the route bends and a service loop (K5 reads these)"),
]
