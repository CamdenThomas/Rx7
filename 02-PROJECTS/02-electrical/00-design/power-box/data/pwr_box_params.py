"""Every number of the Power Box's packing (D-729, D-787, D-788; PWR plan 6 of 9, work row Y138; 03-cad cad_plan CX18).
The ONE place its numbers live: `cad/pwr_box.py` holds no dimension of its own. Each row of TABLE is
(NAME, value, unit, what it is, how it is known).

His words: packed snug like tetris (I-010), "super space conscious audio perfecting safe" (D-787), and on 2026-10-21
"make the box as tightly packed as you can". Nothing here is measured (R11): the battery is LithiumHub's listing, the
amplifier JL's connection guide, the Blue Sea parts retailers' figures or estimates (Blue Sea's own drawings refuse the
fetch), the quick plugs and the upmix board estimates until Y134 picks and draws them; the cargo bin itself is his to
measure (01-engine M28). This file replaces the bin box's table (bin_box_params.py, retired by D-787).

The packing (the frame: mm, x along the battery's long side toward the fuse bay, y across toward the amplifier, z up
from the floor's top; the interior from x = -SIGNAL to BATTERY_L + BAY, y 0 to the amplifier's outer face):
  - the battery in the middle, its posts along the -y edge, + at the bay's end;
  - the amplifier standing on its connection edge-up as the +y wall, its shell (its heatsink) the box's outside there,
    its power end at the bay, its speaker end at the signal end;
  - the fuse bay at +x: the disconnect hanging from the lid with its knob through it, the 2151 MRBF block on its output
    stud, the Class-T and the negative bus on the floor, the four quick plugs in the +x wall;
  - every connector on the +x wall, the one facing the passenger side (D-792): the four quick plugs low, L4-AMP in the
    top corner on the amplifier's side above and beyond them, the upmix board and F38 in that corner beside it - the
    line-level run a few centimetres, the speaker and input leads along the amplifier's inner side under its plugs;
  - the -x end only the clamp's bolt and a floor bolt;
  - held to the floor as D-063 holds a battery: one steel backing plate under the bin's floor takes every bolt - the
    battery's clamp bar on two M8 grade-8 bolts up from it (one in the signal end, one in the bay), the box's floor on
    three more, two of them through the foot of the aluminium spine that stands between the battery and the amplifier;
    the amplifier's four corner screws go into the spine, and a rim in the floor holds the battery's base.
His 2026-10-21 words "make thin box as small as possible": every clearance at its least - the bay the disconnect's
round body and 2 mm, the signal end the HDP24's depth, the top a post and its boot.
"""

TABLE = [
    # --- the battery (00-CAR planned P-002, Ionic IC-12V40-S9H)
    ("BATTERY_L", 229.0, "mm", "the Ionic S9H along x (its long side)", "LithiumHub's listing (00-CAR SP-8264); measure it (01-engine M03 14)"),
    ("BATTERY_W", 173.0, "mm", "the battery along y", "as BATTERY_L"),
    ("BATTERY_H", 188.0, "mm", "the battery's height to its case top", "as BATTERY_L"),
    ("POST_R", 8.75, "mm", "an SAE post's top radius", "SAE J537; the S9H's posts are car posts per the listing - confirm"),
    ("POST_H", 18.0, "mm", "a post above the case", "estimate"),
    ("POST_INSET", 32.0, "mm", "the posts in from the case's ends and from its -y edge", "estimate - which end is + is not known, confirm"),
    # --- the amplifier (luxury PK045, JL Audio VX800/8i - proposed; its connection guide VX800/8i_MAN_041118)
    ("AMP_L", 287.0, "mm", "the amplifier along x", "JL's guide: 287 x 168 x 54"),
    ("AMP_W", 168.0, "mm", "its width - standing on edge, its height", "JL's guide"),
    ("AMP_T", 54.0, "mm", "its thickness - in y, the shell's outer face the box's wall", "JL's guide"),
    ("AMP_HOLES", (260.0, 141.0), "mm", "its four mounting holes' pitch", "JL's guide"),
    ("AMP_PLUG_H", 34.0, "mm", "its plugs and harness heads above the connection edge", "estimate from the guide's drawing - confirm"),
    ("AMP_POWER_X", 30.0, "mm", "the power connector's centre in from the amplifier's power end", "estimate from the guide's drawing"),
    ("AMP_DSUB_X", 150.0, "mm", "the 25-pin input harness's centre from the power end", "estimate from the drawing"),
    ("AMP_SPK_X", 245.0, "mm", "the speaker harnesses' centre from the power end", "estimate from the drawing"),
    ("AMP_GAP", 5.0, "mm", "between the battery's +y face and the amplifier's inner face: the spine and 2 mm", "SPINE_T and a choice"),
    # --- the box
    ("WALL_T", 3.0, "mm", "the walls (printed or bent aluminium, P245 not picked)", "estimate"),
    ("FLOOR_T", 3.0, "mm", "the floor", "estimate"),
    ("LID_T", 4.0, "mm", "the lid", "estimate"),
    ("TOP_CLEAR", 26.0, "mm", "the battery's top to the lid's underside: a post, its lug and boot", "POST_H and a 1/0 lug under its boot"),
    ("BAY", 117.0, "mm", "the fuse bay along x past the battery's +x end", "the Class-T along the far wall past the spine (its 50.8) and the 2151 beside it (D-794's figures)"),
    ("SIGNAL", 20.0, "mm", "the -x end past the battery: the clamp's bolt and a floor bolt only", "an M8 hex's 15 across its corners and the rim (D-792)"),
    ("SEAL_T", 3.0, "mm", "the gasket round the amplifier's shell where it is the wall", "a choice"),
    ("QT_R", 7.0, "mm", "a quarter-turn fastener's head on the lid (two)", "estimate - a flush quarter-turn, Y134 picks it"),
    # --- the master disconnect (P049, Blue Sea 9003e), rear-panel mounted through the lid, its knob above it (D-319); Blue Sea's
    #     9003e instructions (00-CAR S-694): the body 3.625 in (92.08) round, its four M6 holes on 3.000 in (76.20) square,
    #     1.590 in (40.39) behind the panel, the 3/8-16 studs 7/8 in (22.22) long; the stud pitch and the knob scaled off
    #     the drawing (confirm)
    ("DISC_R", 46.04, "mm", "the disconnect's round body", "Blue Sea 9003e: 3.625 in (S-694)"),
    ("DISC_HOLES", 76.2, "mm", "its four M6 screws' square", "Blue Sea 9003e: 3.000 in (S-694)"),
    ("DISC_LOBE", 94.0, "mm", "its lobed flange across", "scaled off Blue Sea's drawing - confirm"),
    ("DISC_H", 40.39, "mm", "the body behind the lid, studs excluded", "Blue Sea 9003e: 1.590 in rear-panel mounted (S-694)"),
    ("LID_HOLE", 92.08, "mm", "the lid's hole for it", "Blue Sea's panel hole, 3-5/8 in"),
    ("KNOB_R", 34.0, "mm", "its front ring's radius above the lid", "scaled off Blue Sea's drawing - confirm"),
    ("KNOB_H", 26.0, "mm", "the knob's height above the lid", "scaled off Blue Sea's drawing - confirm"),
    ("DISC_STUD_R", 4.76, "mm", "its two 3/8-16 studs", "Blue Sea: 3/8-16 (M10), tin-plated copper"),
    ("DISC_STUD_H", 22.22, "mm", "the studs' length", "Blue Sea: 7/8 in (S-694)"),
    ("DISC_STUD_PITCH", 41.0, "mm", "input to output stud", "scaled off Blue Sea's drawing - confirm"),
    # --- the 2151 dual MRBF block on the output stud (P051, D-560); Blue Sea's 5191 / 2151 dimensioned drawing (S-695)
    ("MRBF_L", 88.5, "mm", "the 2151's base along", "Blue Sea 2151: 3.48 in"),
    ("MRBF_W", 20.0, "mm", "its base across", "Blue Sea 2151: 0.79 in"),
    ("MRBF_PLATE", 2.5, "mm", "its bus plate", "Blue Sea 2151: 0.10 in"),
    ("MRBF_INS", 11.0, "mm", "its insulator", "Blue Sea 2151: 0.43 in"),
    ("MRBF_STUD_H", 44.5, "mm", "its two fuse studs' length", "Blue Sea 2151: 1.75 in"),
    ("MRBF_STUD_PITCH", 56.5, "mm", "between them", "Blue Sea 2151: 2.22 in"),
    ("MRBF_STUD_R", 3.97, "mm", "a fuse stud (5/16)", "Blue Sea: 5/16 ring terminals on its studs"),
    # --- the Class-T block (P047, Blue Sea 5007100), its dimensioned drawing (S-696)
    ("CLASST_L", 177.8, "mm", "the Class-T block along", "Blue Sea 5007100: 7.00 in"),
    ("CLASST_W", 50.8, "mm", "across", "Blue Sea 5007100: 2.00 in"),
    ("CLASST_H", 58.4, "mm", "high with its cover", "Blue Sea 5007100: 2.3 in"),
    ("CLASST_STUD_Z", 29.6, "mm", "its studs' base above the floor", "Blue Sea 5007100: 1.17 in"),
    ("CLASST_HOLES", (158.8, 33.5), "mm", "its four 1/4 mounting holes", "Blue Sea 5007100: 6.25 x 1.32 in"),
    # --- the negative bus: C05's battery lead, the C05 bond and C11 return plugs' leads, C14
    ("NEGBUS_L", 149.0, "mm", "the bus along (four 5/16 studs)", "Blue Sea 2127 drawing: 5.875 in"),
    ("NEGBUS_W", 38.0, "mm", "across", "Blue Sea 2127 drawing: 1.5 in"),
    ("NEGBUS_H", 24.0, "mm", "its base high, studs excluded", "Blue Sea 2127 drawing: 0.94 in"),
    ("NEGBUS_STUD_H", 19.0, "mm", "its studs above the base", "Blue Sea 2127 drawing: 1.7 in overall"),
    ("NEGBUS_PITCH", 30.0, "mm", "its studs' pitch", "Blue Sea 2127 drawing: 1.2 in"),
    ("NEGBUS_HOLES", 133.0, "mm", "its two #10 mounting holes apart", "Blue Sea 2127 drawing: 5.25 in"),
    # --- the quick plugs (Amphenol SurLok Plus, D-729, D-793), their catalogue IC-10 (S-697): per size (8.0 mm, 10.3 mm) the
    #     receptacle's square flange, body and crimp length, and the right-angle plug's sleeve, length, height and cable entry
    ("QP_SIZE", {"C03": "8.0", "C04": "10.3", "C11": "10.3", "C05": "10.3"}, "-", "each plug's size by its cable", "D-793"),
    ("QP_FLANGE", {"8.0": 30.0, "10.3": 35.0}, "mm", "the receptacle's flange", "Amphenol IC-10: D"),
    ("QP_BODY_D", {"8.0": 19.0, "10.3": 25.8}, "mm", "its body", "Amphenol IC-10: A"),
    ("QP_LEN", {"8.0": 52.7, "10.3": 65.8}, "mm", "its crimp receptacle's length, 35 / 50 mm2", "Amphenol IC-10: B"),
    ("QP_RA", {"8.0": (29.0, 74.5, 38.4, 21.6), "10.3": (41.2, 83.5, 42.5, 28.0)}, "mm",
     "the right-angle plug: its sleeve, length, height and cable entry", "Amphenol IC-10: A, B, C, D"),
    ("QP_Z", 78.0, "mm", "the plugs' centre height on the +x wall, over the Class-T", "the Class-T's 58.4 and the 10.3's 25.8 body"),
    ("QP_Y", {"C03": 22.0, "C04": 64.0, "C11": 108.0, "C05": 152.0}, "mm", "each plug's place along the wall", "the plugs' 41.2 sleeves and a gloved hand"),
    ("STUB", 150.0, "mm", "the heavy cables drawn on outside, then left to the backbone (D-792)", "a choice"),
    # --- the signal end: the upmix board (LP56, DV66; home-built, so we size it) and F38
    ("UPMIX_L", 48.0, "mm", "the upmix board along y, in the bay's corner by the amplifier", "a choice: the board is ours (D-503, D-788), sized to the corner (D-792)"),
    ("UPMIX_H", 120.0, "mm", "its height standing", "a choice"),
    ("UPMIX_T", 18.0, "mm", "its thickness with its parts", "a choice"),
    ("F38_L", 60.0, "mm", "F38's sealed inline holder (P002)", "estimate"),
    ("F38_R", 9.0, "mm", "its radius", "estimate"),
    # --- L4-AMP: the multi-pin plug in the -x wall (an HDP24-24-29PE until Y134 / Y136, 00-CAR SP-8270)
    ("HDP_FLANGE_R", 25.4, "mm", "its round flange outside the wall", "TE: 2.000 in (SP-8270)"),
    ("HDP_BODY_R", 21.4, "mm", "its threaded body", "box_cad's stand-in"),
    ("HDP_DEPTH", 30.0, "mm", "its body and jam nut inside the wall", "estimate - confirm on TE's drawing"),
    # --- holding it all to the floor (D-063: a backing plate under the floor, never sheet metal alone; P057, P092)
    ("HOLD_W", 25.0, "mm", "the clamp bar across the battery's top", "a choice"),
    ("HOLD_T", 5.0, "mm", "the clamp bar's thickness (steel)", "a choice"),
    ("RIM_H", 8.0, "mm", "the rim in the box's floor round the battery's base", "a choice: holds the base from sliding"),
    ("RIM_T", 3.0, "mm", "the rim's thickness", "a choice"),
    ("SPINE_T", 3.0, "mm", "the aluminium spine between the battery and the amplifier, its foot under the amplifier", "P092's stock, 3 to 4 mm"),
    ("SPINE_H", 170.0, "mm", "the spine's height", "the amplifier's 168 and its foot"),
    ("BACKING_T", 3.0, "mm", "the steel backing plate under the bin's floor (D-063)", "P092's stock"),
    ("BIN_SHEET", 0.8, "mm", "the bin floor's sheet between the box and the plate", "estimate - look under the car before drilling (E8)"),
    ("BOLT_D", 8.0, "mm", "every floor bolt: M8 grade 8, nyloc, fender washers (P057)", "D-063, P057"),
]


def values():
    return {n: v for n, v, *_ in TABLE}
