"""Every number of the jump box's drawing (was the bay junction's, D-792) (D-609, D-676, D-681; work row Y74; 03-cad cad_plan
CX19). The ONE place numbers live: `cad/plate.py` and `tools/box_cad.py` hold no dimension of their
own. Each row of TABLE is (NAME, value, unit, what it is, confirm).

Nothing here has been measured (R11): the PowerPost's base and stud are Blue Sea's (00-CAR S-633),
the APD12's size is Sterling's listing (00-CAR SP-8262), the MIDI block a retailer's figure, the
rest estimates; where the plate goes on the body waits on the photo of the bay's lower right (the passenger side, D-792)
(01-engine M03). Change a value, run

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/jump-box/cad/plate.py

Frame: box_cad.py's - mm, z up out of the plate, x across, +y the edge the heavy cables arrive at
(C04 in, C15 out to the starter, C11 to the ground post), the plate's centre at the origin. The
plate has a 10 mm lip all round (Y74) and no enclosure: each part carries its own cover.
"""

TABLE = [
    ("PLATE_W", 450.0, "mm", "the plate across (x)", "estimate from the parts' footprints"),
    ("PLATE_D", 150.0, "mm", "the plate along y", "estimate"),
    ("PLATE_T", 4.0, "mm", "the plate's thickness (aluminium)", "estimate"),
    ("LIP", 10.0, "mm", "the lip standing up round the plate's edge", "D-609 / Y74: one plate with a 10 mm lip"),
    ("LIP_T", 3.0, "mm", "the lip's thickness", "estimate"),
    ("MARGIN", 12.0, "mm", "the clear edge inside the lip", "estimate"),
    ("GAP", 10.0, "mm", "between parts", "estimate: a spanner"),
    # --- the covered positive jump post (P050, Blue Sea 2003 PowerPost)
    ("POST_BASE_W", 83.8, "mm", "the PowerPost's insulated base along", "Blue Sea's drawing (00-CAR S-633)"),
    ("POST_BASE_D", 45.0, "mm", "the base across", "Blue Sea's drawing (S-633)"),
    ("POST_BASE_H", 38.0, "mm", "the base's height", "estimate: the insulated base's height is not on the sheet read"),
    ("POST_STUD_R", 4.76, "mm", "its 3/8-16 stud", "Blue Sea: 3/8-16 x 7/8 in (S-633)"),
    ("POST_STUD_H", 22.2, "mm", "the stud's length (7/8 in)", "Blue Sea (S-633)"),
    ("POST_COVER_H", 30.0, "mm", "the hinged red cover's height over the stud", "estimate"),
    # --- the ground post (a 3/8 stainless stud, P058) beside it - also the ECU's three power grounds' landing (G43, D-681)
    ("GND_BASE", 30.0, "mm", "the ground post's base, square (bare metal to the plate, the plate bonded to the block)", "estimate"),
    ("GND_BASE_H", 12.0, "mm", "the base's height", "estimate"),
    ("GND_STUD_R", 4.76, "mm", "the 3/8 in stud", "parts P058"),
    ("GND_STUD_H", 30.0, "mm", "the stud's length: C11's lug, the block bond's lug, the ECU's three rings, a nut", "estimate"),
    # --- F17 and F18 in MIDI blocks (P053, Blue Sea 7720)
    ("MIDI_W", 125.0, "mm", "a 7720 MIDI block along", "a retailer's 125 x 38; Blue Sea's drawing not read - confirm"),
    ("MIDI_D", 38.0, "mm", "the block across", "as MIDI_W"),
    ("MIDI_H", 35.0, "mm", "the block's height with its cover", "estimate"),
    # --- K9's weatherproof socket (P005, Chief 75340) and the relay in it (P004)
    ("SOCKET_W", 44.0, "mm", "the socket across", "harness_devices.py's stand-in (44 x 44 x 40.6); Chief's drawing not read - confirm"),
    ("SOCKET_D", 44.0, "mm", "the socket along", "as SOCKET_W"),
    ("SOCKET_H", 40.6, "mm", "the socket's height", "as SOCKET_W"),
    ("RELAY_W", 28.0, "mm", "the sealed mini ISO relay (P004) across", "harness_devices.py's stand-in (28 x 28 x 40.5)"),
    ("RELAY_H", 40.5, "mm", "the relay's height standing in its socket", "as RELAY_W"),
    # --- the Sterling APD12 clamp (P260, D-676) across the jump post and the ground post
    ("APD_W", 90.0, "mm", "the APD12 across", "Sterling's listing (00-CAR SP-8262: 90 x 90 x 60) - confirm on the datasheet"),
    ("APD_D", 90.0, "mm", "the APD12 along", "as APD_W"),
    ("APD_H", 60.0, "mm", "the APD12's height", "as APD_W"),
    ("GLAND_R", 12.0, "mm", "a heavy cable's grommet through the lip", "estimate"),
]
