"""Every number of the jump box's drawing - the engine leg's firewall bulkhead (D-795; JMP plan 2 of 6, Y152). The ONE place
numbers live: `cad/jmp_box.py` and `tools/box_cad.py` hold no dimension of their own. Each row of TABLE is
(NAME, value, unit, what it is, its source or 'estimate').

Nothing here has been measured (R11): the APD12's size is Sterling's listing (00-CAR SP-8262), the quick plugs' Amphenol's
catalogue (00-CAR S-697, SP-8353), the jump terminals' the Cole Hersee 46210 listings' figures, the rest estimates; the
firewall spot and its hole wait on a look at the car (Y156). Change a value, run

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/jump-box/cad/jmp_box.py

Frame: box_cad.py's - mm, the plate's centre at the origin, z up out of the plate into the engine bay (the plate's cabin face
at z 0 on the firewall), x across the car (+x outboard, toward the passenger fender; -x the inboard wall, toward the car's
centre), +y DOWN the firewall (-y the cover's top, where the jump posts stand). The scene turns it onto the firewall.
"""

TABLE = [
    # --- the plate and the cover (D-795): aluminium against the firewall, printed ASA over it
    ("PLATE_W", 248.0, "mm", "the plate across the car (x)", "estimate: the parts' packing"),
    ("PLATE_H", 190.0, "mm", "the plate up the firewall (y)", "estimate: the parts' packing"),
    ("PLATE_T", 3.0, "mm", "the plate: 5052 aluminium", "D-795"),
    ("GASKET_T", 2.0, "mm", "the closed-cell gasket between the plate and the firewall", "estimate"),
    ("FIREWALL_T", 0.9, "mm", "the firewall's sheet, for the studs' and plugs' reach", "estimate - the FB's body steel"),
    ("STUD_IN", 6.0, "mm", "the four pressed-in M6 studs in from the plate's corners, outside the cover", "estimate"),
    ("STUD_L", 25.0, "mm", "the studs' length out of the plate's cabin face", "estimate: gasket, firewall, washer, nut, two threads"),
    ("COVER_H", 76.0, "mm", "the cover's depth off the plate, outside", "estimate: the APD12's 60 and the bars over the studs"),
    ("COVER_T", 3.0, "mm", "the cover's walls and top", "the Power Box's (D-794)"),
    ("COVER_R", 6.0, "mm", "the cover's edges rounded", "estimate"),
    ("COVER_INSET", 12.0, "mm", "the cover's rim in from the plate's edge: the studs outside it", "estimate"),
    ("SCREW_IN", 9.0, "mm", "the cover's four M5 screws in from its corners", "estimate"),
    # --- the jump terminals (D-795: compact remote jump terminals): Cole Hersee 46210-02 (+) and -03 (-) class
    ("POST_X", (-62.0, -4.0), "mm", "the + and - posts across", "estimate: a clamp's jaw beside each"),
    ("POST_Z", 38.0, "mm", "the posts off the plate", "estimate"),
    ("POST_R", 10.3, "mm", "the brass post (13/16 in)", "Cole Hersee 46210 listing: 13/16 x 1-1/8 in"),
    ("POST_H", 28.6, "mm", "the post above its insulator (1-1/8 in)", "Cole Hersee 46210 listing"),
    ("POST_FLANGE_R", 19.0, "mm", "its insulating flange on the panel", "estimate - the drawing not read"),
    ("POST_FLANGE_H", 7.0, "mm", "the flange's height", "estimate"),
    ("POST_STUD_L", 22.0, "mm", "its 3/8-16 stud inside, under the bracket", "estimate"),
    ("BRACKET_T", 4.0, "mm", "the aluminium angle the posts stand on under the cover's top", "estimate: a clamp's pull"),
    ("CAP_R", 21.0, "mm", "a flip cover over a post", "estimate: the post and its flange"),
    ("CAP_H", 40.0, "mm", "the flip cover's height above the cover's top", "estimate"),
    # --- the quick plugs (Amphenol SurLok Plus, D-793; the threaded-stud panel receptacles, D-795): per size the flange, the
    #     body and the right-angle plug's sleeve, length, height and cable entry (00-CAR SP-8353)
    ("QP_FLANGE", {"5.7": 27.0, "8.0": 30.0, "10.3": 35.0}, "mm", "the receptacle's square flange", "Amphenol IC-10 (00-CAR S-697)"),
    ("QP_BODY_D", {"5.7": 16.5, "8.0": 19.0, "10.3": 25.8}, "mm", "its body", "Amphenol IC-10"),
    ("QP_INSIDE", {"5.7": 18.0, "8.0": 22.0, "10.3": 26.0}, "mm", "its body behind the panel to the stud's shoulder", "estimate - the threaded receptacle's drawing not read"),
    ("QP_STUD", {"5.7": ("M6", 14.0), "8.0": ("M8", 16.0), "10.3": ("M8", 18.0)}, "mm", "its termination stud and its length", "estimate - confirm with the pick (Y153)"),
    ("QP_RA", {"5.7": (22.6, 55.1, 30.0, 18.0), "8.0": (29.0, 74.5, 38.4, 21.6), "10.3": (41.2, 83.5, 42.5, 28.0)}, "mm",
     "the right-angle plug: sleeve, length, height, cable entry", "Amphenol IC-10 (SP-8353)"),
    ("CABIN_POST", {"+": (-62.0, -22.0), "-": (-4.0, -20.0)}, "mm", "the two cabin-side posts through the plate (x, y) (D-797)", "estimate"),
    ("CABIN_FLANGE_R", 15.0, "mm", "a post's insulating flange on the firewall's cabin face", "estimate - the pick's drawing at Y153 (P314)"),
    ("CABIN_FLANGE_H", 6.0, "mm", "the flange's height", "estimate"),
    ("CABIN_STUD_L", 26.0, "mm", "a post's 3/8 stud out of its flange: two lugs, the MRBF's end, a washer and a nut", "estimate"),
    ("BOOT_T", 2.0, "mm", "a post's boot wall", "estimate"),
    ("QP_WALL", {"C15": (-46.0, 30.0), "C17": (0.0, 56.0), "C07": (34.0, 18.0)}, "mm",
     "the inboard wall's receptacles (y, z)", "estimate: the bars' heights"),
    ("STUB", 150.0, "mm", "each run drawn on past its plug", "the Power Box's"),
    # --- the bars (D-795: nothing hangs): tinned copper flat
    ("BAR_W", 20.0, "mm", "a bar's width", "estimate: 250 A in 20 x 3 copper"),
    ("BAR_T", 3.0, "mm", "a bar's thickness", "estimate"),
    ("BAR_Z", {"+": 30.0, "-": 46.0}, "mm", "the + and - bars' planes off the plate, apart", "estimate"),
    # --- F18 (100 A, the alternator's charge wire) as a MIDI fuse on its insulated base; the APD12 clamp (D-676)
    ("MIDI_L", 45.0, "mm", "the MIDI fuse's body along", "estimate - Littelfuse MIDI class, confirm (Y153)"),
    ("MIDI_W", 17.0, "mm", "its body across", "estimate"),
    ("MIDI_PITCH", 40.0, "mm", "its two M6 studs apart", "estimate"),
    ("MIDI_BASE_H", 14.0, "mm", "its insulated base under it", "estimate"),
    ("MIDI_AT", (-42.0, 26.0), "mm", "its centre on the plate (x, y)", "estimate"),
    # --- the FRB's feed fuse (D-796, D-797): a 150 A MRBF from the + post's cabin end to its single block's stud, beside it
    ("FEED_PITCH", 32.0, "mm", "the MRBF's two 3/8 holes apart", "estimate - the pick's drawing at Y153"),
    ("FEED_W", 19.0, "mm", "the MRBF across", "the 2151's fuses as drawn (00-CAR SP-8351)"),
    ("FEED_T", 6.0, "mm", "the MRBF's body thick", "estimate"),
    ("APD_W", 90.0, "mm", "the APD12 across", "Sterling's listing (00-CAR SP-8262: 90 x 90 x 60) - confirm"),
    ("APD_D", 90.0, "mm", "the APD12 up the plate", "as APD_W"),
    ("APD_H", 60.0, "mm", "the APD12 off the plate", "as APD_W"),
    ("APD_AT", (60.0, 22.0), "mm", "its centre on the plate (x, y)", "estimate"),
    # --- the engine leg straight through (D-795): its grommet in the plate, its gland in the inboard wall, a DRB pair each side
    ("LEG_D", 26.0, "mm", "the leg's bundle, about 90 conductors", "estimate - L1-E1 to E3's 91 cavities"),
    ("LEG_PLATE", (-36.0, 60.0), "mm", "its grommet in the plate (x, y)", "estimate"),
    ("LEG_WALL", (60.0, 54.0), "mm", "its gland in the inboard wall (y, z)", "estimate"),
    ("PIGTAIL", 160.0, "mm", "each pigtail from the box to its DRB", "estimate: a hand round the plug"),
]


def values():
    return {n: v for n, v, _u, _w, _c in TABLE}
