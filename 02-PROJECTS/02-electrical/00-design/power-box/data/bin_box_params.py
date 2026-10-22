"""Retired with the bin box (D-787, 2026-10-21): kept as the Power Box packing's starting figures (Y138), read by
no script until then.

Every number of the bin box's drawing (D-608, D-609, D-319, D-560; work row Y73; 03-cad cad_plan
CX18). The ONE place numbers live: `cad/bin_box.py` and `tools/box_cad.py` hold no dimension of
their own. Each row of TABLE is (NAME, value, unit, what it is, confirm).

Nothing here has been measured (R11): the battery's size is LithiumHub's listing for the IC-12V40-S9H
(00-CAR SP-8264, secondary; the pack is in his hands - 01-engine M03 14 measures it), the bin's
inside is M03 13's, and every fuse part is a retailer's figure or an estimate until it is in the
box. His words for the box (I-010): packed snug round the battery and its parts like tetris, no
empty space. Change a value, run

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/bin-box/cad/bin_box.py

Frame: box_cad.py's - mm, z up, x across, +y the wall the four heavy cables leave by, the floor's
centre at the origin. The battery stands beside the box at -x (in the tray, D-608); the amplifier
dock docks against +x (D-609). The disconnect hangs from the lid with its knob through it (D-319),
its two studs pointing down; the 2151 MRBF block bolts straight onto its output stud (D-560).
"""

TABLE = [
    # --- the battery beside the box (00-CAR planned P-002, the Ionic IC-12V40-S9H)
    ("BATTERY_L", 229.0, "mm", "the Ionic S9H across (its long side)", "LithiumHub's listing (00-CAR SP-8264, 229 x 173 x 188); the overview table says 230 x 175 x 190 - measure it (M03 14)"),
    ("BATTERY_W", 173.0, "mm", "the battery's short side", "as BATTERY_L"),
    ("BATTERY_H", 188.0, "mm", "the battery's height to its case top", "as BATTERY_L"),
    ("POST_R", 8.75, "mm", "an SAE car post's top radius (the + post; the - post is 16 mm across)", "SAE J537 post sizes; the S9H's posts are the car-post type per the listing - confirm"),
    ("POST_H", 18.0, "mm", "a post's height above the case", "estimate"),
    ("POST_INSET", 35.0, "mm", "the posts in from the case's ends, on the box side", "estimate; which end the + post is on is not known - confirm"),
    ("BATTERY_GAP", 10.0, "mm", "between the battery and the box's -x wall", "estimate: a boot's thickness and a finger"),
    # --- the box
    ("WALL_T", 3.0, "mm", "the box's walls", "estimate: a printed or bent-aluminium box (P245, not picked)"),
    ("FLOOR_T", 3.0, "mm", "the box's floor", "estimate"),
    ("LID_T", 4.0, "mm", "the lid", "estimate"),
    ("MARGIN", 10.0, "mm", "the clear space round the parts inside", "estimate"),
    ("GAP", 10.0, "mm", "between parts", "estimate: a lug and a spanner"),
    ("HEADROOM", 12.0, "mm", "over the tallest floor part, under the hanging disconnect", "estimate"),
    # --- the master disconnect (P049, Blue Sea 9003e), hanging from the lid, its knob through it
    ("DISC_W", 94.0, "mm", "the disconnect's body across", "estimate: the e-Series body; Blue Sea's drawing not read (its site refuses the fetch) - confirm"),
    ("DISC_D", 94.0, "mm", "the body's depth", "as DISC_W"),
    ("DISC_H", 60.0, "mm", "the body's height under the lid, studs excluded", "estimate - confirm"),
    ("KNOB_R", 30.0, "mm", "the knob's radius", "estimate"),
    ("KNOB_H", 22.0, "mm", "the knob's height above the lid", "harness_boxes.py's THROUGH_LID figure; estimate"),
    ("DISC_STUD_R", 4.76, "mm", "the disconnect's two 3/8-16 studs", "Blue Sea: 3/8-16 (M10) studs, 7/8 in long"),
    ("DISC_STUD_H", 22.2, "mm", "the studs' length (7/8 in)", "Blue Sea's figure"),
    ("DISC_STUD_PITCH", 56.0, "mm", "between the input and output studs", "estimate - confirm on the part"),
    # --- the 2151 dual MRBF block on the output stud (P051, D-560)
    ("MRBF_W", 64.0, "mm", "the 2151 block across", "a retailer's 6.4 x 8.9 cm; Blue Sea's drawing not read - confirm"),
    ("MRBF_D", 89.0, "mm", "the block along", "as MRBF_W"),
    ("MRBF_H", 40.0, "mm", "the block's height with two MRBF fuses in", "estimate"),
    # --- the Class-T block (P047, Blue Sea 5007100)
    ("CLASST_W", 125.0, "mm", "the Class-T block with its cover, along", "harness_devices.py's stand-in (125 x 42 x 46); the drawing not read - confirm"),
    ("CLASST_D", 42.0, "mm", "the block across", "as CLASST_W"),
    ("CLASST_H", 46.0, "mm", "the block's height", "as CLASST_W"),
    # --- the negative bus, F38, the four studs under the lid
    ("NEGBUS_W", 100.0, "mm", "the negative bus along (four 3/8 studs: C05's two lugs, C11, C14)", "estimate"),
    ("NEGBUS_D", 20.0, "mm", "the bus across", "estimate"),
    ("NEGBUS_H", 25.0, "mm", "the bus's height on its insulators", "estimate"),
    ("F38_W", 60.0, "mm", "F38's sealed inline holder (P002) along", "estimate"),
    ("F38_D", 20.0, "mm", "the holder across", "estimate"),
    ("F38_H", 15.0, "mm", "the holder's height", "estimate"),
    ("STUD_BASE", 30.0, "mm", "a lid stud's insulated base, square", "estimate: an insulated 3/8 stud base; no part picked"),
    ("STUD_BASE_H", 20.0, "mm", "the base's height", "estimate"),
    ("STUD_R", 4.76, "mm", "the four 3/8 in studs (C03, C04, C11, C05)", "the heavy lugs are 3/8 in (P064, P098)"),
    ("STUD_H", 25.0, "mm", "the studs' length above their bases", "estimate: two lugs and a nut"),
    ("GLAND_R", 12.0, "mm", "a heavy cable's grommet through the +y wall", "estimate: 1/0 cable is about 15 mm over the jacket"),
]
