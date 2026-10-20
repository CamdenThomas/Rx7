"""Every number of the Control Unit's 3D model (work row Y103, the CU plan's step 8; D-705, D-706, D-707, D-709,
D-712, D-713, D-717, D-718, D-719, D-721, D-727, D-733). The ONE place numbers live: tools/cu_assembly.py holds no
dimension of its own and reads the three boards it places from their own files (their STEPs, exported from the laid-out
boards, Y102). Each row of TABLE is (NAME, value, unit, what it is, confirm): `confirm` empty for a number from a
drawing or a ruling, saying why for a guess. Nothing here is measured (R11).

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/tools/mockup.py --pass cu-assembly
    (add --selftest for the self-test)

Frame: X across the face (0 = its left edge seen from the cabin), Y back from the face's front surface (Y = 0), Z up
from the face's bottom edge; mm.

The unit (D-709): one flat case exactly the stereo's chassis, 178 wide and 25.4 tall, flat on top so it sits snug
under the stereo; the 171 x 22 face set in from it as the stereo's nose is from its chassis, wrapped in black vinyl
with a row of green stitching (D-707, D-717, D-727); nothing visible but the face (D-721). Inside: the face board 10.5
behind the face on the encoders' nuts, the two USB-C pocket boards tilted 30 degrees between them, the carrier on four
bosses behind. Out of the back through one printed boot: the pigtail - a sleeved trunk splitting into two legs ending
in TE's inline DRC14-24PA and DRC14-24PB receptacles (D-709, D-719) - and the Teensy's shielded USB lead (D-711).
"""

ENVELOPE = None                      # not a gate (D-542) - confirm

# The head unit this case is made like (D-542, work row Y40): luxury parts LP55, the Pioneer
# DMH-W4660NEX, double-DIN. Every figure is a PUBLISHED one, never the unit in hand (R11), so
# every row is confirm; what Pioneer does not publish is None until it is measured on the unit.
# The case rows below refer to these by name (_HU): a head-unit number is typed once, here.
_OPM = ("Pioneer's Operation Manual for DMH-WT8600NEX / WT7600NEX / WC6600NEX / W4660NEX / "
        "W4600NEX (<OPM_DMHWC6600NEXUC_EN_B>), p.137 Specifications, 'Dimensions (W x H x D)', "
        "the copy at customsounds.com/uploads/docs/6dad08ed81235bfb15502a0ddf10131925fedebb.pdf "
        "read 2026-10-13")
_PUBLISHED = "a published sheet, not the unit in hand: measure it when it is bought"
_UNPUBLISHED = ("not published: Pioneer's Installation Manual for this model was not found "
                "(2026-10-13) and its Operation Manual does not give it - measure on the unit")
HEAD_UNIT = [
    ("HEAD_UNIT_CHASSIS_W", 178.0, "mm", "head unit's chassis width: 'Chassis (D): 178 mm x "
     "100 mm x 87 mm (7 in. x 3-7/8 in. x 3-3/8 in.)' - " + _OPM, _PUBLISHED),
    ("HEAD_UNIT_CHASSIS_H", 100.0, "mm", "head unit's chassis height (the same line)", _PUBLISHED),
    ("HEAD_UNIT_CHASSIS_D", 87.0, "mm", "head unit's chassis depth, behind the nose (the same "
     "line)", _PUBLISHED),
    ("HEAD_UNIT_NOSE_W", 171.0, "mm", "head unit's nose (its face) width: 'Nose: 171 mm x 97 mm "
     "x 3 mm (6-3/4 in. x 3-7/8 in. x 1/8 in.)' - the same page. So the nose is set in from the "
     "chassis by 3.5 mm a side", _PUBLISHED),
    ("HEAD_UNIT_NOSE_H", 97.0, "mm", "head unit's nose height (the same line): set in 1.5 mm top "
     "and bottom", _PUBLISHED),
    ("HEAD_UNIT_NOSE_D", 3.0, "mm", "how far the nose stands in front of the chassis (the same "
     "line)", _PUBLISHED),
    ("HEAD_UNIT_NOSE_R", None, "mm", "corner radius of the nose; None = unknown, and the case "
     "uses FACE_R until it is given", _UNPUBLISHED),
    ("HEAD_UNIT_SIDE_SCREW_D", 5.0, "mm", "thread of the screws into the chassis's sides (ISO "
     "side mount): M5. Source is weak: a retailer's box list, 'Pan-head ISO screws (M5 x 9mm)', "
     "seen only as a web search's summary on 2026-10-13 (the page would not open), and Pioneer's "
     "installation manuals for its other receivers, which fasten the sides with 5 mm screws",
     "not from Pioneer's sheet for this model: try the screw in the unit"),
    ("HEAD_UNIT_SIDE_HOLES", None, "mm", "the side-mount holes one side of the chassis carries, "
     "as a list of (back from the chassis's front face, up from its underside); None = unknown, "
     "and the case uses SIDE_SCREWS until it is given", _UNPUBLISHED),
    ("HEAD_UNIT_SLEEVE", False, "", "does it mount in a DIN sleeve? False: fastened by its side "
     "screws. onlinecarstereo.com's box list for it (read 2026-10-13) has installation screws "
     "and no sleeve or trim ring", "a retailer's list, not Pioneer's Installation Manual"),
]
_HU = {row[0]: row[1] for row in HEAD_UNIT}

# The controls on the face: the ninth pass at 22 tall (D-705 on D-602; his chat 2026-10-19: "the 22mm
# face plate is the best alligned look", the four keys "a 2x2 grid not 1x4"; control-unit/diagrams/
# cu-face-concept.html, its geo(22)): 171 wide, one row - the driver's USB-C, driver window, driver
# seat, the screen, the four keys in a 2 x 2 grid, the centre knob with its ring, passenger seat,
# passenger window, the passenger's USB-C, each USB-C socket upright in a 7.4 x 14 pocket tilted 30
# down; knobs 14, slots 7, keys 8 x 9, the same 3.82 gap between neighbours, 3 at the ends, 1.6 above
# and below. Here x is from the face's centre line (the page's x - 85.5) and z is DOWN from the face's
# top edge; SKETCH_W x SKETCH_H = 171 x 22.
#   kind     what is cut in the faceplate          the placeholder solid
#   window   w x h opening                         a thin slab behind it (the display)
#   knob     KNOB_HOLE_D bushing hole              a cylinder d across, KNOB_PROUD in front
#   key      w x h + KEY_CLEAR a side              a cap w x h, KEY_PROUD in front
#   slot     w x h opening                         a paddle, PADDLE_PROUD in front
#   usb      w x h opening, tilted `tilt` down     a USB-C module (USB_MODULE) behind it, tilted the same
# Not drawn: the centre knob's 1.2 light ring (17.2 across) and the seat knobs' six 1.4 level lights.
# The face is wrapped in about 0.6 mm black leather or vinyl (D-707): this is the finished face; the
# printed one under the wrap is 0.6 smaller on every edge. The USB-C pockets and window slots end in trim rings.
CONTROLS = [
    # name                   kind      x        z      size
    ("USB-C driver",        "usb",   -78.8,  11.0, {"w": 7.4, "h": 14.0, "tilt": 30.0}),   # the stereo's pass-through (P267)
    ("window switch left",  "slot",  -67.78, 11.0, {"w": 7.0, "h": 18.8}),
    ("seat knob left",      "knob",  -51.55, 11.0, {"d": 14.0}),
    ("screen",              "window", -20.82, 11.0, {"w": 34.4, "h": 17.2}),   # a 128 x 64 display, about 1.5 in
    ("key grid",            "key",     9.4,  11.0, {"w": 16.8, "h": 18.8}),    # D-707: the four 8 x 9 caps (fan mode, recirculate /
                                                                               # rear defog, mirror defog) in one opening with a
                                                                               # thin printed bezel - the wrap cannot cover the webs
    ("centre knob",         "knob",   30.22, 11.0, {"d": 14.0}),
    ("seat knob right",     "knob",   51.55, 11.0, {"d": 14.0}),
    ("window switch right", "slot",   67.78, 11.0, {"w": 7.0, "h": 18.8}),
    ("USB-C passenger",     "usb",    78.8,  11.0, {"w": 7.4, "h": 14.0, "tilt": 30.0}),   # the charger (P268)
]

# The printed parts and the bought ones the boards do not carry a model of: (name, what, size, source, confirm)
PRINTED = [
    ("knob", "the three knobs: clear resin painted black, the symbol and a ring left clear (D-713)", (14.0, 12.0), "D-714 tag 10 (14 across)", "height a trial print's"),
    ("key cap", "the four key caps, 8 x 9, on stems reaching the TLL62BGV's stems", (8.0, 9.0), "D-707, D-714 tag 4", "the stem's fit on APEM's drawing"),
    ("rocker", "the two window rockers: a 5.6 x 7 paddle on a pivot, its foot over the two switches of each end", (5.6, 7.0), "D-714 tag 8, D-718", "the pivot and travel a trial print's"),
]

TABLE = HEAD_UNIT + [
    # ---------------------------------------------------------------------------------- the face --
    ("FACE_W", 171.0, "mm", "the finished face: the stereo's nose (D-705)", ""),
    ("FACE_H", 22.0, "mm", "the finished face's height (D-706)", ""),
    ("FACE_PRINT_T", 3.0, "mm", "the printed face's thickness under the wrap", "a trial print"),
    ("WRAP_T", 0.6, "mm", "the vinyl wrap's thickness (D-707)", "the vinyl bought (LP20)"),
    ("FACE_R", 2.0, "mm", "the face's corner radius", "the stereo's nose radius is not published"),
    ("STITCH", False, "", "stitching on the face's vinyl: none on the CU's (D-741 amends D-727)", ""),
    ("STITCH_IN", 2.0, "mm", "the stitching's line in from the face's long edges (D-727), when STITCH", ""),
    ("STITCH_L", 2.5, "mm", "a stitch's length", "the sewing's"),
    ("STITCH_PITCH", 3.5, "mm", "stitch to stitch", "the sewing's"),
    ("SEAT_HOLE_D", 9.4, "mm", "a seat knob's hole: the PEL12S's M9 x 0.75 bushing (00-CAR SP-8271) and 0.2 a side", ""),
    ("CENTRE_HOLE_D", 7.4, "mm", "the centre knob's hole: the PEC11R's M7 x 0.75 bushing (SP-8272) and 0.2 a side", ""),
    ("RING_R0", 7.4, "mm", "the centre knob's light ring, inner radius (D-714 tag 6: 1.2 wide)", ""),
    ("RING_R1", 8.6, "mm", "the light ring, outer radius", ""),
    ("DOT_D", 1.4, "mm", "a seat level dot's hole (D-714 tag 7)", ""),
    ("DOT_R", 8.5, "mm", "the dots' radius from the seat knob's shaft (the concept page)", ""),
    ("TRIM_W", 0.8, "mm", "a trim ring's lip over the wrap's cut edge (D-707)", "a trial print"),
    ("KEY_BEZEL_W", 0.8, "mm", "the key grid's printed bezel", ""),
    ("KNOB_D", 14.0, "mm", "a knob's diameter (D-714 tag 10)", ""),
    ("KNOB_PROUD", 12.0, "mm", "how far a knob stands in front of the face", "a trial print"),
    ("KEY_PROUD", 1.5, "mm", "how far a key cap stands in front of the face", "a trial print"),
    ("KEY_CLEAR", 0.3, "mm", "a key cap's gap in the bezel, a side", ""),
    ("PADDLE_PROUD", 5.0, "mm", "how far a rocker's paddle stands in front of the face", "a trial print"),
    ("POCKET_DEPTH", 12.0, "mm", "a USB-C pocket's depth into the face to the socket's mouth", "the plug's overmould"),
    ("POCKET_TILT", 30.0, "deg", "the pockets' tilt down (D-705, D-714 tag 13)", ""),
    ("POCKET_STRIP_W", 7.0, "mm", "the socket's strip across the pocket (block 02.32 (a))", ""),
    ("POCKET_STRIP_L", 12.0, "mm", "the strip along the socket's long side, upright in the pocket", ""),
    ("NUT_CB_D_SEAT", 13.0, "mm", "the face's counterbore for a seat knob's M9 nut and washer, under the knob", "the nut supplied"),
    ("NUT_CB_D_CENTRE", 11.8, "mm", "the counterbore for the centre knob's M7 nut and washer", "the nut supplied"),
    ("NUT_CB_DEPTH", 2.5, "mm", "both counterbores' depth: a nut and its washer", "the nut supplied"),
    ("ENC_BOSS_D", 12.0, "mm", "the face's printed spacer behind an encoder hole, down to the encoder's mounting surface: "
     "the nut clamps the face to the encoder through it", ""),
    ("SHAFT_TIP", 1.7, "mm", "a knob's front wall: the shaft cut to end this far behind the knob's front", "block 02.33"),
    # ----------------------------------------------------------------------------- the boards --
    ("PANEL_GAP", 10.5, "mm", "the face's back to the face board's front (D-706)", ""),
    ("PANEL_W", 170.0, "mm", "the face board (cu-face-board.kicad_pcb)", ""),
    ("PANEL_H", 19.4, "mm", "the face board", ""),
    ("BOARD_T", 1.6, "mm", "the face board's and the carrier's thickness", ""),
    ("POCKET_T", 1.0, "mm", "the pocket board's thickness (GCT's for the USB4120, SP-8274)", ""),
    ("CARRIER_W", 170.0, "mm", "the carrier (cu-carrier.kicad_pcb)", ""),
    ("CARRIER_D", 80.0, "mm", "the carrier, front edge to back edge", ""),
    ("CARRIER_GAP", 8.0, "mm", "the face board's back to the carrier's front edge: the ribbon's fold", "a trial fit"),
    ("PART_MAX_H", 13.0, "mm", "the tallest part on the carrier above its top (D-706)", ""),
    # ------------------------------------------------------------------------------- the case --
    ("CASE_W", 178.0, "mm", "the case: the stereo's chassis (D-705)", ""),
    ("CASE_H", 25.4, "mm", "the case's height (D-706)", ""),
    ("WALL", 2.0, "mm", "the side and rear walls", "ASA at 2: a trial print"),
    ("FLOOR", 2.0, "mm", "the floor", ""),
    ("LID", 2.0, "mm", "the lid (the case's flat top, under the stereo)", ""),
    ("BOSS_H", 3.5, "mm", "a carrier boss: the floor to the carrier's underside", ""),
    ("BOSS_D", 7.0, "mm", "a boss's diameter", ""),
    ("INSERT_D", 4.0, "mm", "an M3 heat-set insert's bore", "the insert bought"),
    ("INSERT_L", 4.5, "mm", "its depth (an M3 x 4 insert, D-719's everyday parts)", ""),
    ("SIDE_INSERT_D", 6.4, "mm", "an M5 insert's bore in a side wall (D-712)", "the insert bought"),
    ("SIDE_INSERT_L", 8.0, "mm", "its depth", ""),
    ("SIDE_BOSS_D", 10.0, "mm", "the side insert's boss inside the wall", ""),
    ("SIDE_INSERTS", [(32.0, 11.0), (96.0, 11.0)], "mm", "the two M5 inserts each side: (back from the face, up from the face's bottom) - the shared brackets' holes (D-712)", "the stereo's side holes are not published"),
    ("BOOT_HOLE_D", 18.0, "mm", "the rear wall's hole for the pigtail's boot", ""),
    ("BOOT_X", 97.5, "mm", "the boot's centre from the face's left: between plug A's and plug B's (Y143: the charger stands "
     "at the rear right, so the two pocket leads never cross)", ""),
    ("BOOT_L", 22.0, "mm", "the printed boot's length behind the case (D-719)", ""),
    ("REAR_ROOM", 29.0, "mm", "the carrier's back edge to the rear wall: the mated plugs (10), the bundles' band to the boot (6) "
     "and the PD charger standing against the wall (12) - D-740 put the charger's lead inside, Y143", ""),
    ("CHARGER", (49.0, 12.0, 18.0), "mm", "the PD charger module (P268) standing against the rear wall at the left: along x, "
     "back to front, up", "the module bought (an SW3518-class listing: about 49 x 18 x 12)"),
    ("UNDER_CABLE_D", 3.0, "mm", "a lead run under the carrier (the driver's USB-C cable, the passenger's six wires): it "
     "must pass the 3.5 between the floor and the carrier", "the cable bought (P267: a thin USB 2.0 C cable)"),
    ("FFC_W", 14.0, "mm", "the 26-way 0.5 mm FFC's width (D-737)", ""),
    ("BUNDLE_D", {"A": 8.0, "B": 7.0, "F": 5.0}, "mm", "inside the case: the pigtail's bundles from plug A, plug B and "
     "the feeds' plug to the boot", "the bundles as made"),
    ("BRACKET_T", 1.6, "mm", "a side bracket's aluminium (D-712), bent", "the stock bought"),
    ("BRACKET_TAB", 18.0, "mm", "the bracket's front tab, bent outward to the dash frame", "the dash frame's place (Y104)"),
    ("HEAD_UNIT_SHOW", True, "", "draw the stereo above the CU as a reference ghost (not a part of the CU)", ""),
    # ------------------------------------------------------------------------- the pigtail --
    ("TRUNK_D", 14.0, "mm", "the pigtail's sleeved trunk: about 45 TXL conductors (D-719), the Teensy's USB lead (D-711: "
     "through the pigtail's grommet) and the stereo's USB-C cable (D-740) in one sleeve", "the bundle as made"),
    ("TRUNK_L", 200.0, "mm", "the trunk behind the boot (housings DP-DCU-A)", "the mock-up at the dash (Y104)"),
    ("LEG_D", 9.0, "mm", "each leg", ""),
    ("HARNESS_FROM", (-140.7, 242.0, -235.8), "mm", "where the harness's tail to the CU's plugs comes from, in the CU's frame: "
     "the distribution panel's drops gland as the app's scene places the two (export_glb) - each leg turns its receptacle to "
     "face it, so the harness plug's wires leave straight toward it", "the dash (Y104)"),
    ("LEG_DX", 34.0, "mm", "each leg's end off the trunk's line, left (A) and right (B): the two 57-wide receptacles side by side "
     "with their legs clear of each other (Y103: leg B ran through receptacle A)", "the dash (Y104)"),
    ("LEG_A_L", 50.0, "mm", "leg A to its DRC14-24PA (housings DP-DCU-A)", "Y104"),
    ("LEG_B_L", 120.0, "mm", "leg B to its DRC14-24PB", "Y104"),
    ("USB_LEAD_D", 4.5, "mm", "the Teensy's shielded USB lead (D-711)", "the lead bought"),
]

P = {name: value for (name, value, unit, what, confirm) in TABLE}
P["CONTROLS"] = CONTROLS
UNIT = {name: unit for (name, value, unit, what, confirm) in TABLE}
WHAT = {name: what for (name, value, unit, what, confirm) in TABLE}
CONFIRM = {name: confirm for (name, value, unit, what, confirm) in TABLE if confirm}
CONFIRM["ENVELOPE"] = "not measured, and not a gate: the dash is rebuilt round the units (D-542)"

# The self-test: the default set and perturbed ones, each with the outcome it must have - "clear" (built, every check
# passes), "fails" (built, a check fails) or "refused" (a fit rule says no, in words).
def _with(**over):
    q = dict(P)
    q.update(over)
    return q


SELFTEST = [
    ("the defaults", _with(), "clear"),
    ("a face wider than the stereo's nose", _with(FACE_W=176.0), "refused"),
    ("a case narrower than the stereo's chassis", _with(CASE_W=176.0), "refused"),
    ("the face board too close to the face for the pockets", _with(PANEL_GAP=7.0), "refused"),
    ("a case too low for the carrier's parts", _with(CASE_H=20.0), "refused"),
    ("a thicker lid: still clear", _with(LID=2.5), "clear"),
    ("a nonsense value", _with(WALL=-2.0), "refused"),
]
