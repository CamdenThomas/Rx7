"""Every number of the Display Unit's 3D model (DU plan, Y116 / Y122; D-724, D-725, D-721, D-741's rule for faces is
the CU's - the DU's face is ruled when he reviews it). The ONE place numbers live: tools/du_assembly.py holds none.

Each row of TABLE is (NAME, value, unit, what it is, confirm). `confirm` empty = from a drawing, a ruling or the record;
else why it is a guess. Nothing of the car is measured (R11): the binnacle's aperture and its fixing points are not
known (ENVELOPE None), so the face's size is the display's plus its border.

Frame: X across the face from its left edge seen from the driver's seat, Y back from the bezel's front surface (Y = 0),
Z up from the face's bottom edge. mm.

The arrangement (D-724: the boards lie flat behind the display, in one layer, for the thinnest box), in the display's
outline frame - x from the display's left edge, z from its bottom edge, each board seen from behind as it is placed:
  ME817EV (the BT817 board, P117)   165 x 100 at the left, its parts facing back
  the HDMI bridge (P119)            62 x 46 turned upright, right of it at the bottom
  the carrier (P103)                CARRIER_W x CARRIER_H at the bottom right: two Micro-Fit 3.0 VERTICAL headers
                                    near its right edge, the pigtail's plugs mating from behind through the rear lid's
                                    opening under a printed hood, the pigtail leaving the hood straight back (Y116: a
                                    right-angle plug's wires need about 20 mm beside the board to turn)
  the scaler (P118's controller)    107 x 50 above the bridge and the carrier
  the LVDS converter (P118's)       at the top right
"""

ENVELOPE = None                      # the binnacle aperture (C4, M-1) - not measured, not a gate (D-542)

# The boards behind the display: (name, part, w across, h up, board thickness, tallest part's height off the board,
# x0, z0 in the display's outline frame, its standoffs' holes as (x, z) from its own bottom-left, its colour)
BOARDS = [
    ("ME817EV", "P117", 165.0, 100.0, 1.6, 13.4, 0.0, 15.0, [(8.0, 8.0), (157.0, 8.0), (8.0, 88.5), (157.0, 88.5)], "bt817"),
    ("HDMI bridge", "P119", 46.0, 62.0, 1.6, 7.0, 167.0, 2.0, [(3.5, 3.5), (42.5, 3.5), (3.5, 58.5), (42.5, 58.5)], "board"),
    ("scaler", "P118", 107.0, 50.0, 1.6, 13.4, 167.0, 78.0, [(4.0, 4.0), (103.0, 4.0), (4.0, 46.0), (103.0, 46.0)], "scaler"),
    ("LVDS converter", "P118", 20.0, 40.0, 1.6, 6.0, 280.0, 85.0, [(2.5, 2.5), (17.5, 37.5)], "scaler"),
]

TABLE = [
    # ---------------------------------------------------------------------------- the display (P118) --
    ("DISP_W", 308.1, "mm", "the HannStar HSD123KPW2-D10's outline across (00-CAR SP-8279)", "the panel bought"),
    ("DISP_H", 130.0, "mm", "its outline up", "the panel bought"),
    ("DISP_T", 7.6, "mm", "its depth, glass to back (a listing's typical)", "the panel bought"),
    ("DISP_T_MAX", 15.6, "mm", "its deepest (another listing's figure: its LVDS board's bump) - the tray clears it everywhere",
     "where the bump is on the panel bought"),
    ("ACTIVE_W", 292.032, "mm", "the active area across (1920 px)", ""),
    ("ACTIVE_H", 109.512, "mm", "the active area up (720 px)", ""),
    ("ACTIVE_DZ", 2.25, "mm", "the active area's centre above the outline's: the flex's border (below) the wider", "the panel bought"),
    ("LVDS_X", 40.0, "mm", "the panel's 50-pin LVDS connector on its back, from its left edge", "the panel bought"),
    # ------------------------------------------------------------------------------ the face (bezel) --
    ("FACE_PRINT_T", 2.4, "mm", "the printed bezel's face in front of the glass's border, under the wrap", "a trial print"),
    ("WRAP_T", 0.6, "mm", "the vinyl wrap (D-724: as the CU's, D-707)", "the vinyl bought"),
    ("BORDER", 3.0, "mm", "the face's border beyond the case's sides, top and bottom", "taste - his review"),
    ("WINDOW_MARGIN", 0.5, "mm", "the bezel's window: the active area plus this each side", ""),
    ("FACE_R", 3.0, "mm", "the face's corner radius", "taste"),
    ("STITCH", False, "", "stitching on the DU's vinyl: none until he rules (D-741 ruled the CU's plain)", "his review"),
    # --------------------------------------------------------------------------------- the stack --
    ("DISP_CLR", 0.5, "mm", "play round the display in the bezel's pocket, each side", ""),
    ("TAPE", 0.5, "mm", "the foam tape between the bezel's back and the glass's border", "the tape bought"),
    ("TRAY_T", 2.0, "mm", "the printed tray behind the display that the boards stand on", "a trial print"),
    ("TRAY_GAP", 0.5, "mm", "the display's deepest point to the tray", ""),
    ("STANDOFF", 3.0, "mm", "the tray to a board's underside (its standoffs, with M2.5 / M3 inserts in the tray)", ""),
    ("BOARD_T", 1.6, "mm", "the boards' thickness", ""),
    ("LID_CLR", 1.0, "mm", "the tallest part to the rear lid", ""),
    ("WALL", 2.0, "mm", "the case's side walls", "ASA at 2: a trial print"),
    ("LID", 2.0, "mm", "the rear lid", ""),
    ("SIDE_ROOM", 3.0, "mm", "room beyond the display's sides inside the case: its locating ribs", ""),
    ("TOP_ROOM", 1.0, "mm", "room above and below the display's outline inside the case", ""),
    # ------------------------------------------------------------------------------- the carrier --
    ("CARRIER_W", 95.0, "mm", "the carrier across - laid out at Y121 to this outline", "Y121"),
    ("CARRIER_H", 74.0, "mm", "the carrier up", "Y121"),
    ("CARRIER_X", 213.0, "mm", "its left edge in the display's frame", ""),
    ("CARRIER_Z", 2.0, "mm", "its bottom edge in the display's frame", ""),
    ("CARRIER_PARTS_H", 10.6, "mm", "its tallest part: the Teensy 4.1 on the low-profile kit (P277's class)", ""),
    ("CARRIER_NOTCH", 9.0, "mm", "the carrier's bottom-right corner notched for the lid's corner column", ""),
    ("CARRIER_HOLES", ((4.0, 4.0), (82.0, 4.0), (4.0, 45.5), (91.0, 70.0)), "mm", "its four M3 standoffs (from its "
     "bottom-left): the top-left one down the left edge, between the Teensy and the box header (Y121: in the corner it "
     "sat under the Teensy's socket)", "Y121"),
    ("HEADERS", ((88.0, 22.0), (88.0, 50.0)), "mm", "the two vertical Micro-Fit 43045-1212 headers' centres on the carrier "
     "(from its bottom-left): B (power and the bus) lower, C (the signals) upper, the six columns running up", "Y121"),
    ("HEADER_H", 9.4, "mm", "a vertical header's body over the board", "Molex's drawing"),
    ("PLUG_H", 11.0, "mm", "its mated 43025-1200 plug beyond the header", "Molex's drawing"),
    ("PIGTAIL_COLOURS", {"B": ("RED", "RED", "BLK", "YEL", "GRN", "RED"), "C": ("GRY", "GRY", "GRY", "GRY", "GRY", "RED", "RED", "RED")},
     "", "the pigtail's conductors, cavity by cavity from 1, in the record's colours (02-electrical cavities DP-ICU-B / -C; "
     "C 5 the capped phase-2 spare); the plugs' other cavities sealed", ""),
    ("WIRE_D", 1.6, "mm", "a 20 AWG conductor over its insulation (the pigtail, Y117)", "the wire bought"),
    ("HOOD", (34.0, 64.0, 16.0), "mm", "the printed hood over the lid's opening for the two plugs and the USB lead: across, "
     "up, back from the lid - it tapers into the pigtail's boot", "a trial print"),
    # ------------------------------------------------------------------------------- the pigtail --
    ("BOOT_L", 18.0, "mm", "the boot's taper from the hood to the trunk", ""),
    ("TRUNK_D", 10.0, "mm", "the pigtail's sleeve: 14 conductors and the Teensy's shielded USB lead (D-725, D-742)", "as made"),
    ("TRUNK_L", 120.0, "mm", "the trunk behind the boot", "the dash (Y104)"),
    ("LEG_D", 7.0, "mm", "each leg", ""),
    ("LEG_B_L", 40.0, "mm", "leg B (power and the bus) to its DT04-12PB", "the dash"),
    ("LEG_C_L", 90.0, "mm", "leg C (the signals) to its DT04-12PC", "the dash"),
    ("LEG_DX", 22.0, "mm", "each leg's end off the trunk's line", ""),
    ("USB_LEAD_D", 4.5, "mm", "the Teensy's shielded USB lead (micro-B to USB-C, D-742)", "the lead bought"),
    ("HARNESS_FROM", (297.1, 251.0, -355.2), "mm", "where the harness's tail to the DU's plugs comes from, in the DU's "
     "frame: the distribution panel's drops gland as the app's scene places the two (export_glb) - to the DU's right, "
     "behind and below it; each leg turns its receptacle to face it",
     "the dash (Y104)"),
    # ------------------------------------------------------------------------------ the fixing --
    ("TAB_W", 20.0, "mm", "the two printed fixing tabs on the case's sides, hidden behind the bezel (D-721's rule)", "the "
     "binnacle's own fixing points, not measured"),
    ("TAB_SLOT", (5.5, 9.0), "mm", "each tab's slot for an M5 screw into the binnacle's frame", "the binnacle"),
    ("INSERT_D", 4.0, "mm", "an M3 heat-set insert's bore (P179)", ""),
    ("INSERT_L", 5.7, "mm", "its length", ""),
    # ------------------------------------------------------------------------------- the radio --
    ("ANTENNA", (24.0, 14.0), "mm", "the XIAO ESP32-C3's FPC antenna, stuck to the case's right wall inside above the "
     "carrier, edge-on to the boards and the panel's back (Y119: over the Teensy it sat 1 mm from metal)", "the antenna bought"),
    ("ANTENNA_Z", 104.0, "mm", "its centre up the right wall, in the display's frame", ""),
    # ------------------------------------------------------------------------------- the vents --
    ("VENTS", (15, 2.5, 50.0), "mm", "slots in the case's top wall and the same in its bottom wall, a chimney through the "
     "boards' compartment behind the tray (D-720): count (three rows of five), width, length - hidden in the binnacle's "
     "surround, nothing shows (Y119)", "a trial print"),
    ("CARRIER_PLUGS", (("J2", 54.0, 18.0, 6.6, 9.6, 9.4), ("J6", 66.0, 20.0, 7.5, 5.75, 7.0), ("J7", 34.0, 42.0, 10.0, 5.75, 7.0)),
     "mm", "the carrier's three small headers (Y118, Y119): ref, x0, z0 from its bottom-left, across, up, height - J2 the "
     "kit's 12 V (2-way Micro-Fit), J6 the bridge's 5 V and J7 the kit's dimming (JST XH)", "Y121"),
]

P = {name: value for (name, value, unit, what, confirm) in TABLE}
P["BOARDS"] = BOARDS
UNIT = {name: unit for (name, value, unit, what, confirm) in TABLE}
WHAT = {name: what for (name, value, unit, what, confirm) in TABLE}
CONFIRM = {name: confirm for (name, value, unit, what, confirm) in TABLE if confirm}
CONFIRM["ENVELOPE"] = "not measured, and not a gate: the dash is rebuilt round the units (D-542)"


def _with(**over):
    q = dict(P)
    q.update(over)
    return q


# The self-test: each set and the outcome it must have - "clear" (built, every check passes) or "refused" (a fit rule
# says no, in words).
SELFTEST = [
    ("the defaults", _with(), "clear"),
    ("a carrier taller than its corner", _with(CARRIER_H=80.0), "refused"),
    ("a lid too near for the plugs' hood", _with(HOOD=(34.0, 64.0, 2.0)), "refused"),
    ("a nonsense wall", _with(WALL=-1.0), "refused"),
]
