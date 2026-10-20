"""Every number of the Control Unit Remote's 3D model (Y113; D-602, D-615, D-707, D-713, D-717, D-721, D-722, D-727,
D-752 to D-754, D-759). The ONE place numbers live: tools/cur_assembly.py holds no dimension of its own.

The CUR is a small sealed box in a cut-out of the rebuilt dash right of the wheel, nothing of it showing but its face
(D-721). Its board (cad/cur-board, laid out at Y112) carries the makers' switches, whose 3D models the board's STEP
holds; this model draws everything else, as built:

    the face       printed 0.6 under on every edge and wrapped in the CU's black vinyl, glued round its edges (D-707,
                   D-717, D-721), with D-727's green stitching 1.0 in from its edge; a printed trim ring at every opening
                   over the vinyl's cut edge; the mirror control's well a pocket in the face; the hazard's wide cap run
                   in a guide collar on the face's back so it presses evenly (D-721)
    the shell      the face and four walls one print (ASA), corner ledges the board's front rests on, the rear cover
                   plugged in on a lip, its four posts pressing the board's corners, two M2 screws through the walls
    the mounting   no ear, screw or bracket outside the face (D-721): the cover's two M2 heat-set inserts take a printed
                   bracket behind the dash, its arms screwed to the dash's back past the cut-out
    the controls   a cap per key, printed clear and painted, its symbol left clear and lit (D-713); the screen knob made
                   as the CU's, on the EC09E's 20 mm shaft through the face - no nut (D-759); the mirror control's knob
                   on a stem to the SKRH; light pipes from each board LED to its symbol
    the pigtail    through a grommet in the cover, about 150 mm to its DT04-12P (D-721)

Each row of TABLE is (NAME, value, unit, what it is, confirm): `confirm` says why the number is a guess - nothing right
of the wheel is measured and no part of the CUR is in hand (R11). Change a value, run
    freecadcmd 00-design/tools/mockup.py --pass cur-assembly
and the unit rebuilds; a number that no longer fits comes back as a sentence naming the parameter and which way to
move it, never as a traceback.

Frame: X across the face (0 = its left edge seen from the driver), Y back from the face's front (the vinyl's, Y = 0), Z
up from the face's bottom edge; mm throughout. Read, never typed: from cad/cur-board/cur-board.kicad_pcb the board's
outline, thickness and every footprint - each cap (the dashed F.Fab rectangle), each switch body, the mirror control's
well and the knob (dashed circles), the LEDs and every part behind by its courtyard; from cur-board.step the board with
its parts; the face's size and the board's place in it from cur_board_sch.py (FACE_W x FACE_H, BOARD_IN).
"""
ENVELOPE = None                      # the dash opening right of the wheel - not measured, confirm
# the parts on the board's back: their height above its back face, by reference or prefix (the makers' packages)
BACK_HEIGHTS = {
    "U1": 0.9,      # IS31FL3218, QFN-24 4 x 4 (SP-8290)
    "U2": 1.2,      # PCA9555PW, TSSOP-24 (SP-8291)
    "U3": 1.45,     # AP2112K, SOT-23-5 (SP-8292)
    "U4": 1.1,      # TPD2E2U06, SC-70
    "U5": 1.1,
    "C6": 1.35,     # 0805
    "C": 0.9,       # 0603
    "R": 0.55,      # 0603
}
FRONT_HEIGHTS = {"LED": 0.8}         # APT1608, 0603 (SP-8287)
# the symbol on each control's face: its shape, drawn on the cap or the knob, lit through it (D-713, D-721 tags 7-8)
SYMBOLS = {"SW3": "wink left", "SW4": "wink right", "SW5": "hazard", "SW1": "hatch", "SW2": "fuel", "ENC1": "bulb",
           "SW6": "mirror"}
# which board LED lights which control's symbol (the record's cur_io U1 rows); the keys' lights are in their TLL62s
LIGHTS = {"LED1": "SW3", "LED2": "SW4", "LED6": "SW5", "LED5": "SW6", "LED7": "ENC1"}
TABLE = [
    # --------------------------------------------------------------------------- the face --
    ("WRAP_T", 0.6, "mm", "the vinyl wrap's thickness (D-707, D-717)", "the vinyl bought (LP20)"),
    ("FACE_T", 2.5, "mm", "the printed face's thickness under the wrap", "a trial print"),
    ("BEZEL_OVERLAP", 0.6, "mm", "how far the face stands out past the shell's walls on every side: the printed face's edge "
     "is the walls' outer face, the vinyl wraps round it and covers the dash opening's edge", "the opening is unmeasured"),
    ("TRIM_W", 0.6, "mm", "a trim ring's lip over the vinyl's cut edge round an opening (D-707) - two neighbours' lips "
     "must leave room in the face's 1.6 gap", "a trial print"),
    ("TRIM_PROUD", 0.4, "mm", "a trim ring's lip in front of the vinyl", "a trial print"),
    ("TRIM_SLEEVE", 0.3, "mm", "the trim ring's sleeve through the vinyl, outside the opening", "a trial print"),
    ("STITCH", False, "", "D-727's green stitching on the face's vinyl: none - just the vinyl, as the CU's (D-741, D-761)", ""),
    ("STITCH_IN", 1.0, "mm", "the stitching's line in from the face's edge - D-727's 2 mm would cross the trim rings, "
     "the openings 2.5 in from the edge", "a printed trial"),
    ("STITCH_L", 2.5, "mm", "a stitch's length", "the sewing's"),
    ("STITCH_PITCH", 3.5, "mm", "stitch to stitch", "the sewing's"),
    ("STITCH_W", 0.5, "mm", "a stitch's width (the thread)", "the thread bought (D-727)"),
    ("STITCH_PROUD", 0.15, "mm", "how far a stitch stands on the vinyl", ""),
    # ---------------------------------------------------------------------------- the caps --
    ("CAP_PROUD", 1.5, "mm", "how far a key cap stands in front of the face", "taste"),
    ("CAP_CLEAR", 0.2, "mm", "gap round a cap in its opening, per side", "the print's tolerance"),
    ("CAP_FLANGE", 0.5, "mm", "a cap's flange behind the face, past its opening per side (it keeps the cap in)", "a trial print"),
    ("CAP_FLANGE_T", 0.8, "mm", "that flange's thickness", "a trial print"),
    ("CAP_TRAVEL", 0.4, "mm", "gap between a cap's flange and the face's back at rest - the cap's play forward", "a trial print"),
    ("CAP_NECK", 0.5, "mm", "the tallest switch's cap stem past its flange before the plunger's socket: with the switch it "
     "sets the board's depth behind the face", "a trial print"),
    ("CAP_SOCKET", 1.5, "mm", "how deep a cap's stem sits over its switch's plunger or stem", "a trial print"),
    ("CAP_STEM_W", 4.4, "mm", "a TL2230 cap's stem across (over the 3.0 x 2.0 plunger)", "a trial print"),
    ("CAP_STEM_H", 3.4, "mm", "that stem's height", "a trial print"),
    ("KEY_STEM", 4.8, "mm", "a TLL62 key cap's stem, square, over the 2.9 x 4.04 stem with its LED (SP-8273)", "a trial print"),
    ("SYMBOL_DEPTH", 0.4, "mm", "a symbol's clear window in a cap's or knob's painted face", "a trial print"),
    ("SYMBOL", 4.6, "mm", "a symbol's size on a wink's or key's cap (cur_symbols, D-762)", "taste"),
    ("HAZ_SYMBOL", 5.5, "mm", "the hazard's double triangle on its wide cap", "taste"),
    ("STICK_SYMBOL", 3.6, "mm", "the door mirror on the mirror control's dished top, horizontal (D-762)", "taste"),
    ("HAZ_GUIDE_DX", 9.0, "mm", "the hazard cap's two guide pins from its middle (D-721: so it presses evenly) - a "
     "keyboard's stabilisers: each pin slides in a printed sleeve glued on the board", "a trial print"),
    ("HAZ_PIN_D", 1.4, "mm", "a guide pin", "a trial print"),
    ("HAZ_SLEEVE_D", 3.0, "mm", "its sleeve", "a trial print"),
    ("HAZ_PIN_IN", 4.0, "mm", "how far a pin sits in its sleeve at rest", "a trial print"),
    ("HAZ_GUIDE_CLEAR", 0.15, "mm", "a pin's play in its sleeve, per side", "the print's tolerance"),
    # --------------------------------------------------------------- the switches (makers') --
    ("WINK_SW_H", 12.5, "mm", "a wink's TL2230 from the board to its plunger's top (SP-8284)", ""),
    ("HAZ_SW_H", 12.5, "mm", "the hazard's TL2230, unlatched (SP-8284; 1.0 lower latched)", ""),
    ("KEY_SW_H", 7.0, "mm", "a release key's TLL62 from the board to its stem's top (SP-8273)", ""),
    ("STICK_SW_H", 5.0, "mm", "the SKRH from the board to its stem's top (SP-8285)", ""),
    ("STICK_STEM_SQ", 2.15, "mm", "the SKRH's square stem (SP-8285)", ""),
    # ------------------------------------------------------------------- the mirror control --
    ("STICK_KNOB_D", 7.1, "mm", "the mirror control's knob, in its 12.7 mm well (the face's stickD, D-602)", "the face's"),
    ("STICK_KNOB_PROUD", 2.5, "mm", "how far that knob stands in front of the face", "taste"),
    ("STICK_SHAFT_D", 3.0, "mm", "the knob's stem down to the SKRH's", "a trial print"),
    ("WELL_DEPTH", 1.5, "mm", "the well's pocket in the face, from the vinyl's front", "the face's (D-602)"),
    ("WELL_HOLE_CLEAR", 0.6, "mm", "the stem's hole in the well's floor, per side: room to tilt it four ways", "the SKRH's travel"),
    ("STICK_PIPE_D", 1.0, "mm", "the mirror light's pipe, ending in the well's floor under its knob's clear back (D-762)", "a trial print"),
    ("STICK_PIPE_WALL", 0.25, "mm", "the face between the stem's hole and the mirror light's pipe hole in the well's floor", "a trial print"),
    # ------------------------------------------------------------- the screen knob (EC09E) --
    ("ENC_BUSHING_D", 7.0, "mm", "the EC09E's bushing (SP-8293)", ""),
    ("ENC_BUSHING_TOP", 11.5, "mm", "the bushing's end above the board (SP-8293)", ""),
    ("ENC_SHAFT_D", 6.0, "mm", "the shaft (SP-8293)", ""),
    ("ENC_SHAFT_TOP", 24.5, "mm", "the shaft's tip above the board (SP-8293)", ""),
    ("ENC_FLAT", 4.5, "mm", "the shaft across its flat (SP-8293)", ""),
    ("ENC_FLAT_L", 10.0, "mm", "the flat's length from the tip (SP-8293)", ""),
    ("KNOB_D", 10.0, "mm", "the screen knob, smaller than the face's 12.7 column (D-761): the 6 mm D-shaft's printed bore and 1.6 walls "
     "put the floor near 9", "a trial print"),
    ("KNOB_PROUD", 5.5, "mm", "the screen knob's height, its back KNOB_FLOAT off the face (D-761): the shaft's grip and a 1 mm front wall "
     "put the floor near 5", "a trial print"),
    ("KNOB_FLOAT", 0.5, "mm", "the knob's back to the vinyl", "a trial print"),
    ("KNOB_GRIP", 4.0, "mm", "least of the shaft's flat inside the knob", "a trial print"),
    ("ENC_SHAFT_CUT", 22.3, "mm", "the EC09E's shaft cut to this above the board, 1 mm inside the knob's front (as the CU's, D-739; tools/models_gen.py draws it so)", "the cut on the bench"),
    ("KNOB_PIPE_D", 1.2, "mm", "the knob's light pipe, under its rim between the shaft's hole and its edge", "a trial print"),
    ("KNOB_HOLE_CLEAR", 0.3, "mm", "the face's hole round the shaft, per side", "the print's"),
    ("KNOB_FLUTES", 14, "", "grip flutes round the knob (made as the CU's, D-713)", "taste"),
    # ------------------------------------------------------------------------ the light --
    ("PIPE_D", 1.5, "mm", "a light pipe, printed clear, from a board LED to its symbol", "a trial print"),
    ("PIPE_GAP", 0.3, "mm", "a pipe's foot above its LED", "a trial print"),
    ("PIPE_TOP_GAP", 2.2, "mm", "a pipe's top behind a cap's back: the cap's 1.8 travel and room", "SP-8284's travel"),
    # ------------------------------------------------------------------------ the shell --
    ("WALL", 1.2, "mm", "the shell's walls: with BEZEL_OVERLAP they reach BOARD_IN less GAP", "nothing printed yet"),
    ("GAP", 0.2, "mm", "the board's edge to the wall (cur_board_sch BOARD_IN - BEZEL_OVERLAP - WALL)", "the print's"),
    ("LEDGE_W", 1.0, "mm", "the ledge the board's front rests on, from the walls inward: it bears GAP less under the board, "
     "and runs only along the stretches of the board's edge its front parts leave free", "nothing printed"),
    ("LEDGE_MIN", 3.0, "mm", "the shortest stretch of ledge kept", "nothing printed"),
    ("LEDGE_H", 1.0, "mm", "the ledge's depth in front of the board", "nothing printed"),
    ("PIN_TAIL", 2.0, "mm", "the switches' leads behind the board, clipped", "the build's"),
    ("SOLDER_JOINT_H", 3.0, "mm", "the pigtail's soldered ends and their insulation behind the board", "no pigtail made"),
    ("BACK_ROOM", 7.0, "mm", "room behind the board for the joints, the leads and their turn to the grommet", "no pigtail made"),
    ("MATERIAL", "ASA", "", "as the other boxes: the dash reaches 70 C (D-270); never PLA", ""),
    # --------------------------------------------------------------------- the rear cover --
    ("COVER_T", 2.0, "mm", "the rear cover's plate", "nothing printed"),
    ("COVER_LIP", 3.0, "mm", "how deep the cover's lip goes into the shell", "nothing printed"),
    ("COVER_LIP_T", 1.4, "mm", "the lip's wall", "nothing printed"),
    ("COVER_CLEAR", 0.15, "mm", "the lip's play in the shell, per side", "the print's"),
    ("POST_D", 2.4, "mm", "the four posts pressing the board's corners onto the ledges", "nothing printed"),
    ("POST_INSET", 1.5, "mm", "a post's centre from the board's corner, along each edge", "nothing printed"),
    ("SCREW_D", 2.2, "mm", "M2 clearance hole through a side wall", "against the screw bought"),
    ("SCREW_PILOT_D", 1.6, "mm", "pilot hole in the lip for a self-tapping M2", "against the screw bought"),
    ("SCREW_HEAD_D", 3.8, "mm", "an M2 pan head", "against the screw bought"),
    ("SCREW_HEAD_H", 1.3, "mm", "its height", "against the screw bought"),
    ("GROMMET_HOLE_D", 7.0, "mm", "the grommet's hole in the cover, for the nine-wire pigtail", "no cable chosen"),
    ("GROMMET_WEB", 0.5, "mm", "least rubber round the pigtail in the grommet's hole, per side", "no grommet chosen"),
    ("GROMMET_FLANGE_D", 11.0, "mm", "the grommet's lips, inside and out", "no grommet chosen"),
    ("GROMMET_FLANGE_T", 1.5, "mm", "each lip's thickness", "no grommet chosen"),
    ("PIGTAIL_D", 6.0, "mm", "the pigtail's jacket: nine 20 AWG conductors (P200)", "no cable chosen"),
    ("PIGTAIL_L", 150.0, "mm", "the pigtail from the grommet to its DT04-12P (D-721)", "length confirm at the cut-out"),
    ("PIGTAIL_BEND_R", 15.0, "mm", "its bend down behind the box", "the cable's"),
    # --------------------------------------------------------------------- the mounting (D-721) --
    ("INSERT_D", 3.2, "mm", "an M2 heat-set insert in the cover's back", "against the insert bought"),
    ("INSERT_L", 3.0, "mm", "its length", "against the insert bought"),
    ("BOSS_D", 5.5, "mm", "the boss on the cover's back that holds it", "nothing printed"),
    ("BOSS_H", 3.0, "mm", "the boss's height behind the cover", "nothing printed"),
    ("BOSS_DX", 12.0, "mm", "each boss's X from the face's middle", "nothing printed"),
    ("BRACKET_T", 2.5, "mm", "the printed bracket behind the box", "nothing printed"),
    ("BRACKET_W", 9.0, "mm", "its arms' height (along Z)", "nothing printed"),
    ("BRACKET_REACH", 9.0, "mm", "how far an arm's foot reaches past the cut-out on the dash's back", "the dash's back is unmeasured"),
    ("DASH_T", 3.0, "mm", "the rebuilt dash's skin round the cut-out (drawn as a reference)", "the dash is not built"),
    ("DASH_CLEAR", 0.2, "mm", "the cut-out round the shell, per side", "the cut's tolerance"),
    ("DASH_MARGIN", 10.0, "mm", "how much dash is drawn round the cut-out", "a picture only"),
    # ----------------------------------------------------------------- tolerances and slack --
    ("VOLUME_EPS", 1e-3, "mm3", "an overlap smaller than this is numerical noise", ""),
    ("EPS", 1e-6, "mm", "slack when comparing two derived numbers", ""),
    ("OVERCUT", 1.0, "mm", "how far a cutting tool overshoots the face it cuts through (no effect)", ""),
    ("VIEW_MARGIN", 4.0, "mm", "white space round the SVG views", ""),
    ("VIEW_STROKE", 0.12, "mm", "line width in the SVG views", ""),
    ("VIEW_DEFLECTION", 0.02, "mm", "how closely a curve is followed in the SVG views", ""),
]

P = {name: value for (name, value, unit, what, confirm) in TABLE}
P["ENVELOPE"] = ENVELOPE
P["BACK_HEIGHTS"] = BACK_HEIGHTS
P["FRONT_HEIGHTS"] = FRONT_HEIGHTS
P["SYMBOLS"] = SYMBOLS
P["LIGHTS"] = LIGHTS
UNIT = {name: unit for (name, value, unit, what, confirm) in TABLE}
UNIT.update({"BACK_HEIGHTS": "mm", "FRONT_HEIGHTS": "mm", "SYMBOLS": "", "LIGHTS": ""})
WHAT = {name: what for (name, value, unit, what, confirm) in TABLE}
CONFIRM = {name: confirm for (name, value, unit, what, confirm) in TABLE if confirm}
CONFIRM["ENVELOPE"] = "not measured (nothing right of the wheel is)"

# The self-test (`freecadcmd tools/mockup.py --pass cur-assembly --selftest`): the defaults and perturbed sets, each with
# the outcome it must have - "clear", "fails" (built, a check fails) or "refused" (a fit rule says no, in words).
SELFTEST = [
    ("the defaults: the D-602 face, the makers' switches (Y112), the hidden mounting (D-721)", {}, "clear"),
    ("with D-727's stitching after all", {"STITCH": True}, "clear"),
    ("a deeper back room", {"BACK_ROOM": 10.0}, "clear"),
    ("CAP_NECK 0: no room for a cap's stem", {"CAP_NECK": 0.0}, "refused"),
    ("WALL 2.0: the walls reach the board", {"WALL": 2.0}, "refused"),
    ("TRIM_W 0.9: two keys' trim rings meet in the 1.6 gap", {"TRIM_W": 0.9}, "refused"),
    ("LEDGE_MIN 30: no free stretch of the board's edge that long", {"LEDGE_MIN": 30.0}, "refused"),
    ("STITCH_IN 2.0: the stitching runs under the trim rings", {"STITCH": True, "STITCH_IN": 2.0}, "refused"),
    ("KNOB_PROUD 3: the knob shorter than its grip on the shaft", {"KNOB_PROUD": 3.0}, "refused"),
    ("KNOB_D 8: no wall round the shaft's bore", {"KNOB_D": 8.0}, "refused"),
    ("GROMMET_FLANGE_D 40: wider than the cover", {"GROMMET_FLANGE_D": 40.0}, "refused"),
    ("PIGTAIL_D 8: the cable thicker than its grommet's hole", {"PIGTAIL_D": 8.0}, "refused"),
    ("BACK_ROOM 2: the joints into the cover", {"BACK_ROOM": 2.0}, "refused"),
    ("CAP_FLANGE 1.0: two caps' flanges meet", {"CAP_FLANGE": 1.0}, "refused"),
    ("STICK_SYMBOL 5: the mirror wider than its knob's dish", {"STICK_SYMBOL": 5.0}, "refused"),
    ("STICK_PIPE_D 1.6: the mirror's light pipe shows past its knob", {"STICK_PIPE_D": 1.6}, "refused"),
    ("an opening it slides into", {"ENVELOPE": {"OPENING_W": 42.5, "OPENING_H": 31.5, "DEPTH": 60.0}}, "clear"),
    ("an opening too small", {"ENVELOPE": {"OPENING_W": 38.0, "OPENING_H": 28.0, "DEPTH": 60.0}}, "refused"),
    ("a nonsense value", {"WALL": -3.0}, "refused"),
]
