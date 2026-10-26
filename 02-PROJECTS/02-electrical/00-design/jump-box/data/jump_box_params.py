"""Every number of the jump box's drawing - the engine leg's firewall bulkhead (D-795; redrawn to the makers' figures at
Y177, JMP plan 4c). The ONE place numbers live: `cad/jmp_box.py` and `tools/box_cad.py` hold no dimension of their own.
Each row of TABLE is (NAME, value, unit, what it is, its source or 'estimate').

Nothing here has been measured (R11). The makers' figures are 00-CAR's: the Blue Sea 2151 dual MRBF block (SP-8351,
SP-8359), the Cole Hersee 46210 jump terminals (SP-8360, listings only), the Littelfuse JBPT posts (SP-8361: ratings, its
print not read - the post's shape is tools/cad_shapes.py's POST, estimate), the MIDI 498 holder 04980902ZXT (SP-8362:
ratings and studs, its outline not read), TE's DRBF-1A flange (SP-8315, SP-8316) and DRB 102-way pair (their STEP models
in 03-cad's library), the APD12's listing (SP-8262). The rest is estimate; the firewall spot and its hole wait on a look
at the car (Y156); the makers' STEP files behind logins are Y184's. Change a value, run

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/jump-box/cad/jmp_box.py

Frame: box_cad.py's - mm, the plate's centre at the origin, z up out of the plate into the engine bay (the plate's cabin face
at z 0 on the firewall), x across the car (+x outboard, toward the passenger fender; -x the inboard wall, toward the car's
centre), +y DOWN the firewall (-y the cover's top, where the jump posts stand). The scene turns it onto the firewall.

The packing (Y177): the inboard wall carries the engine leg's one DRB pair in its DRBF-1A flange (D-808) low, and the two
cranking posts C15 and C17 above it, stacked off the plate; the flange is 148 x 99, so the wall is 232 long and the cover
102 deep. C07's post (the alternator's 6 AWG) stands in the posts' angle on the cover's top beside the jump terminals, which
keeps the wall 48 mm shorter than three posts beside the flange would. The grounded divider (D-807) runs across the box
between the bars' end and the DRB's end.
"""

TABLE = [
    # --- the plate and the cover (D-795): aluminium against the firewall, printed ASA over it
    ("PLATE_W", 248.0, "mm", "the plate across the car (x)", "estimate: the parts' packing"),
    ("PLATE_H", 232.0, "mm", "the plate up the firewall (y): the DRBF-1A flange and the two stacked posts along the inboard wall", "estimate: the parts' packing (SP-8315's 148.41 flange)"),
    ("PLATE_T", 3.0, "mm", "the plate: 5052 aluminium", "D-795"),
    ("GASKET_T", 2.0, "mm", "the closed-cell gasket between the plate and the firewall", "estimate"),
    ("FIREWALL_T", 0.9, "mm", "the firewall's sheet, for the studs' and posts' reach", "estimate - the FB's body steel"),
    ("STUD_IN", 6.0, "mm", "the four pressed-in M6 studs in from the plate's corners, outside the cover", "estimate"),
    ("STUD_L", 25.0, "mm", "the studs' length out of the plate's cabin face", "estimate: gasket, firewall, washer, nut, two threads"),
    ("COVER_H", 102.0, "mm", "the cover's depth off the plate, outside: the DRBF-1A's 98.55 across the wall", "SP-8315's flange plus the plate's rim and the cover's top"),
    ("COVER_T", 3.0, "mm", "the cover's walls and top", "the Power Box's (D-794)"),
    ("COVER_R", 6.0, "mm", "the cover's edges rounded", "estimate"),
    ("COVER_INSET", 12.0, "mm", "the cover's rim in from the plate's edge: the studs outside it", "estimate"),
    ("SCREW_IN", 9.0, "mm", "the cover's four M5 screws in from its corners", "estimate"),
    # --- the jump terminals (D-795): Cole Hersee 46210-02 (+) and -03 (-), through the cover's top and the posts' angle
    ("POST_X", (-62.0, -4.0), "mm", "the + and - posts across", "estimate: a clamp's jaw beside each"),
    ("POST_Z", 38.0, "mm", "the posts off the plate", "estimate"),
    ("POST_R", 10.3, "mm", "the brass contact post (13/16 in across)", "Cole Hersee 46210 listings (00-CAR SP-8360)"),
    ("POST_H", 28.8, "mm", "the post above its insulator (1-1/8 in)", "SP-8360"),
    ("POST_HOLE", 33.3, "mm", "its panel hole (1-5/16 in) through the cover's top and the angle", "SP-8360"),
    ("POST_FLANGE_R", 19.0, "mm", "its insulating flange on the panel", "estimate - no maker's drawing found (SP-8360)"),
    ("POST_FLANGE_H", 7.0, "mm", "the flange's height", "estimate"),
    ("POST_STUD_L", 22.0, "mm", "its 3/8-16 stud inside, under the angle", "estimate - 'two 3/8-16 brass studs' (SP-8360)"),
    ("BRACKET_T", 4.0, "mm", "the aluminium angle the posts stand on under the cover's top", "estimate: a clamp's pull"),
    ("CAP_R", 21.0, "mm", "a flip cover over a post (our print, not the maker's 1-1/8 x 2 x 3 in cap)", "estimate: the post and its flange"),
    ("CAP_H", 40.0, "mm", "the flip cover's height above the cover's top", "estimate"),
    # --- the booted posts (D-801): Littelfuse JBPT0001Z / 0002Z pass-thru studs, 3/8 - the shape is tools/cad_shapes.py's
    #     POST (estimate: its print not read, SP-8361); five here: cabin + and -, bay C15 and C17 in the inboard wall, C07 on top
    ("CABIN_POST", {"+": (-62.0, -68.0), "-": (-4.0, -68.0)}, "mm", "the two cabin-side posts through the plate (x, y) (D-797)", "estimate: on the bars' verticals"),
    ("CABIN_OUT", {"+": 30.0, "-": 26.0}, "mm", "each cabin post's stud past its collar: C04's lug, the 2151 and a nut on the +; two lugs and a nut on the -",
     "estimate - the JBPT's stud length not read (SP-8361), confirm"),
    ("CABIN_IN", {"+": 36.0, "-": 62.0}, "mm", "each cabin post's stud past its locknut inside, to its bar's nut", "the bars' planes (BAR_Z) plus a nut and two threads"),
    ("WALL_POST", {"C15": (-72.0, 24.0), "C17": (-72.0, 66.0)}, "mm", "the inboard wall's two posts (y, z): C15 low, C17 above it, stacked off the plate", "estimate: the bars' planes, their boots apart"),
    ("WALL_IN", 18.0, "mm", "a wall post's stud past its locknut, to its bar's tab and nut", "estimate"),
    ("ALT_POST", (75.0, 40.0), "mm", "C07's post in the cover's top (x, z), outboard of the - jump terminal", "estimate: clear of the flip covers"),
    ("ALT_IN", 16.0, "mm", "C07's stud past its locknut under the angle, to the link's tab and nut", "estimate"),
    # --- the 2151 dual MRBF block on the cabin + post (D-803, P313): MRBF-FRB 80 A to C03, MRBF-PMU 150 A to C10
    ("MRBF_BASE", (88.5, 20.0), "mm", "the 2151's base, long along the firewall (y) x across", "Blue Sea's drawing (00-CAR SP-8351)"),
    ("MRBF_BUS_T", 2.5, "mm", "its bus plate", "SP-8351"),
    ("MRBF_INSUL_H", 11.0, "mm", "its insulator under the bus plate", "SP-8351"),
    ("MRBF_PITCH", 56.5, "mm", "its two fuse studs apart, either side of the post", "SP-8351"),
    ("MRBF_STUD_L", 44.5, "mm", "a fuse stud's length off the bus plate", "SP-8351"),
    ("MRBF_HOLE", 9.525, "mm", "its mounting hole, for the post's 3/8 stud", "SP-8351"),
    ("MRBF_STUD", "M8", "", "its fuse studs: 5/16-18; 8.5 N-m at most, 300 A through both positions at most", "SP-8359"),
    ("MRBF_FUSE", (42.0, 19.0, 14.0), "mm", "an MRBF fuse: long (its hole to past its own stud) x across x thick", "estimate - the MRBF class; 19 as Blue Sea draws it (SP-8351); confirm with the part"),
    ("MRBF_REACH", 27.0, "mm", "the fuse's own terminal stud from its mounting hole, outward along the base", "estimate - confirm with the part"),
    # --- the bars (D-795: nothing hangs): tinned copper flat, 20 x 3 (P318)
    ("BAR_W", 20.0, "mm", "a bar's width", "estimate: 250 A in 20 x 3 copper"),
    ("BAR_T", 3.0, "mm", "a bar's thickness", "estimate"),
    ("BAR_Z", {"+": 30.0, "-": 54.0}, "mm", "the + and - bars' planes off the plate, apart: the - crosses over the +", "estimate: the stacked posts' studs"),
    ("BAR_Y", -72.0, "mm", "the branches' line across the box (y): the + from C15's post to F18, the - from C17's post to the - jump post", "the wall posts' y"),
    # --- F18 (100 A, the alternator's charge wire) in its MIDI 498 holder (P317) on the plate; the APD12 clamp (D-676)
    ("MIDI_AT", (35.0, -72.0), "mm", "the holder's centre on the plate (x, y), its studs along x", "estimate"),
    ("MIDI_PITCH", 30.2, "mm", "its two M5 fuse studs apart (the 498 class's 1.19 in)", "estimate - the holder's outline not read (SP-8362); its studs M5 (SP-8362)"),
    ("MIDI_L", 45.0, "mm", "the holder's base along its studs", "estimate - SP-8362"),
    ("MIDI_W", 22.0, "mm", "its base across", "estimate"),
    ("MIDI_BASE_H", 12.0, "mm", "its base under the fuse's blades", "estimate"),
    ("MIDI_COVER_H", 10.0, "mm", "its cover over the fuse, open at its ends for the bars", "estimate - 'a cover open at its ends' (SP-8362)"),
    ("APD_W", 90.0, "mm", "the APD12 across", "Sterling's listing (00-CAR SP-8262: 90 x 90 x 60) - confirm"),
    ("APD_D", 90.0, "mm", "the APD12 up the plate", "as APD_W"),
    ("APD_H", 60.0, "mm", "the APD12 off the plate", "as APD_W"),
    ("APD_AT", (62.0, -6.0), "mm", "its centre on the plate (x, y), outboard, straddling the divider's line (it carries no main current)", "estimate"),
    # --- the engine leg's one DRB pair in the inboard wall (D-808, P316): TE's DRBF-1A flange and the DRB12 / DRB16 102-way
    ("DRB_AT", (28.0, 54.0), "mm", "the flange's centre on the wall (y, z): low on the wall, its plate clear of the plate's rim", "estimate: the packing"),
    ("FLANGE_L", 148.41, "mm", "the DRBF-1A's outline along the wall", "TE's drawing (00-CAR SP-8315)"),
    ("FLANGE_W", 98.55, "mm", "its outline across the wall", "SP-8315"),
    ("FLANGE_T", 46.56, "mm", "its depth", "SP-8315"),
    ("FLANGE_SCREWS", (128.65, 79.50, 6.35), "mm", "its four screw holes: apart along, across; their diameter (10-14 thread-forming, 2.26 N-m)", "SP-8315, SP-8316"),
    ("CUTOUT", (121.03, 71.17, 12.07), "mm", "the wall's cutout for the sleeve: along x across, its corner radius", "SP-8316 (its R4.32 key notch not drawn)"),
    ("DRBF_PANEL_Z", -19.3, "mm", "the flange's panel face in TE's frame (its sleeve's back end at 0, its front at -46.56)", "the FRB's reading of TE's model (frb_box_params.py)"),
    ("RECEPT_COLLAR", 33.7, "mm", "the DRB12's collar face from its own origin (TE's model)", "the FRB's (frb_box_params.py)"),
    ("PLUG_FRONT", 37.1, "mm", "the DRB16's front from the sleeve's back end, its collar on the sleeve's front end", "the FRB's (frb_box_params.py)"),
    # --- the engine leg inside (D-808): the cabin harness through the plate's grommet into the receptacle's back
    ("LEG_D", 26.0, "mm", "the leg's bundle, about 90 conductors", "estimate - L1's 63 wires today, 102 cavities (Y162)"),
    ("LEG_PLATE", (-12.0, 72.0), "mm", "its grommet in the plate (x, y), under the receptacle's wire end", "estimate"),
    ("STUB", 150.0, "mm", "each run drawn on past the box", "the Power Box's"),
    # --- the grounded divider (D-807, P318): 3 mm 5052 across the box between the bars and the leg's path, bonded to the - bar
    ("DIVIDER_Y", -50.0, "mm", "the divider's plane (y): the bars and the cabin posts above it, the DRB and the grommet below", "estimate: the packing"),
    ("DIVIDER_END", 2.0, "mm", "where it ends outboard (x): the APD12's and the EMU Black's light leads pass round its end", "estimate"),
    ("DIVIDER_T", 3.0, "mm", "its sheet", "P318 (D-807)"),
]


def values():
    return {n: v for n, v, _u, _w, _c in TABLE}
