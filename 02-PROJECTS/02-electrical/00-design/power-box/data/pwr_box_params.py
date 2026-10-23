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
    ("BAY", 96.0, "mm", "the fuse bay along x past the battery's +x end", "the disconnect's round body (2 x DISC_R) and 2 mm each side"),
    ("SIGNAL", 20.0, "mm", "the -x end past the battery: the clamp's bolt and a floor bolt only", "an M8 hex's 15 across its corners and the rim (D-792)"),
    ("SEAL_T", 3.0, "mm", "the gasket round the amplifier's shell where it is the wall", "a choice"),
    ("QT_R", 7.0, "mm", "a quarter-turn fastener's head on the lid (two)", "estimate - a flush quarter-turn, Y134 picks it"),
    # --- the master disconnect (P049, Blue Sea 9003e), hanging from the lid, its knob through it (D-319)
    ("DISC_R", 46.0, "mm", "the disconnect's round body", "estimate - Blue Sea's 3 5/8 in rear-mount hole; confirm on its drawing"),
    ("DISC_FLANGE", 100.0, "mm", "its square mounting face under the lid", "estimate"),
    ("DISC_H", 58.0, "mm", "the body below the lid, studs excluded", "estimate"),
    ("KNOB_R", 30.0, "mm", "the red knob's radius above the lid", "estimate"),
    ("KNOB_H", 24.0, "mm", "the knob above the lid", "estimate"),
    ("DISC_STUD_R", 4.76, "mm", "its two 3/8-16 studs", "Blue Sea: 3/8-16, 7/8 in long"),
    ("DISC_STUD_H", 22.2, "mm", "the studs' length", "Blue Sea"),
    ("DISC_STUD_PITCH", 56.0, "mm", "input to output stud", "estimate - confirm"),
    # --- the 2151 dual MRBF block on the output stud (P051, D-560): the starter's MRBF 250 A and the amplifier's F34
    ("MRBF_W", 64.0, "mm", "the 2151 across", "a retailer's 6.4 x 8.9 cm; confirm on Blue Sea's drawing"),
    ("MRBF_D", 89.0, "mm", "the 2151 along", "as MRBF_W"),
    ("MRBF_H", 32.0, "mm", "its height with both fuses in", "estimate"),
    # --- the Class-T block (P047, Blue Sea 5007100)
    ("CLASST_L", 125.0, "mm", "the Class-T with its cover, along", "harness_devices.py's stand-in; confirm on the drawing"),
    ("CLASST_W", 42.0, "mm", "across", "as CLASST_L"),
    ("CLASST_H", 46.0, "mm", "high", "as CLASST_L"),
    # --- the negative bus: C05's battery lead, the C05 bond and C11 return plugs' leads, C14
    ("NEGBUS_L", 90.0, "mm", "the bus along (four 3/8 studs)", "estimate"),
    ("NEGBUS_W", 22.0, "mm", "across", "estimate"),
    ("NEGBUS_H", 24.0, "mm", "high on its insulators, studs excluded", "estimate"),
    # --- the quick plugs (Amphenol SurLok Plus class, D-729): four in the +x wall, red C03, C04; black C11, C05
    ("QP_FLANGE", 32.0, "mm", "a panel receptacle's square flange", "estimate - Y134 picks the part"),
    ("QP_BODY_R", 12.0, "mm", "its body behind the panel", "estimate"),
    ("QP_DEPTH", 34.0, "mm", "its body's depth inside the wall, its lug's tail included", "estimate"),
    ("QP_PLUG", 62.0, "mm", "the mated right-angle plug's length out of the wall", "estimate"),
    ("QP_PITCH", 40.0, "mm", "between two receptacles", "a choice: a gloved hand on a plug"),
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
