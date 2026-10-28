"""Every number of the jump box's drawing - two pass-thru studs through the passenger firewall, a printed cap over their bay
ends, the APD12 in the cabin (D-824, D-826 §6; the layout is the views sheet's, tools/jmp_views.py, Y190). The ONE place
numbers live: `cad/jmp_box.py` and `tools/box_cad.py` hold no dimension of their own. Each row of TABLE is (NAME, value,
unit, what it is, its source or 'estimate').

Nothing here has been measured (R11). The makers' figures are 00-CAR's: the Littelfuse JBPT posts (SP-8361: ratings and the
panel nut's torque, its print not read - the post's shape is tools/cad_shapes.py's POST, estimate), the Blue Sea 2151 dual
MRBF block (SP-8351, SP-8359), the APD12's listing (SP-8262). The firewall's spot waits on a look at the car (Y156). Change
a value, run

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/jump-box/cad/jmp_box.py

Frame: box_cad's - mm, the doubler's centre at the origin, z up out of it into the engine bay (the doubler's firewall face at
z 0, the gasket, the firewall and the backing plate below it in the cabin), x across the car (+x outboard, toward the
passenger fender; -x inboard, toward the Engine Bulkhead), +y DOWN the firewall. The scene turns it onto the firewall.

The packing (the views sheet's rules): the two studs on one line STUD_PITCH apart, the + inboard and the - outboard, the box
mirror-symmetric about the line between them. The bay: C15's lug down off the + stud, C07's lug over it toward the centre
line and down it (F18 is the fusible-link section in C07 itself, 150 mm out, P328), C17's lug down off the - stud - three
grommets in the cap's underside. The cabin: C04 and C11 sideways off their studs, mirrored; the 2151 upright on the + stud
with C03 up and C10 to the centre line and up it; C16 up off the - stud with the EMU Black's grounds; the APD12 centred
under the studs on the backing plate, its + lead through an inline 10 A fuse (P327). The doubler is the cap's own outline;
two pressed-in M5 studs on the studs' line hold the sandwich, so the firewall takes one row of four holes.
"""

TABLE = [
    # --- the sandwich (D-824): the doubler on the bay face, the gasket, the firewall, the backing plate in the cabin
    ("PLATE_W", 131.0, "mm", "the doubler across the car (x) = the cap's outline: the lids' openings and the walls", "the views sheet's rule: the smallest rectangle 6 mm clear of every part"),
    ("PLATE_H", 81.0, "mm", "the doubler up the firewall (y): the lids above the studs, the lugs and the grommets below", "the views sheet's rule"),
    ("PLATE_T", 3.0, "mm", "the doubler: 5052 aluminium", "D-824 (P318)"),
    ("GASKET_T", 2.0, "mm", "the closed-cell gasket between the doubler and the firewall", "estimate: P318's 2 mm sheet"),
    ("FIREWALL_T", 0.9, "mm", "the firewall's sheet", "estimate - the FB's body steel"),
    ("BACK_T", 3.0, "mm", "the backing plate on the firewall's cabin face: 5052", "D-824 (P318)"),
    ("BACK_H", 200.0, "mm", "the backing plate up the firewall: the doubler's outline carried down to take the APD12", "the views sheet's rule"),
    ("BACK_Y0", -40.5, "mm", "the backing plate's top edge (y), level with the doubler's", "PLATE_H / 2"),
    ("PEM_IN", 7.0, "mm", "the two pressed-in M5 studs in from the doubler's sides, on the studs' line", "estimate: clear of the studs' panel nuts"),
    # --- the studs (P314: Littelfuse JBPT0001Z, the - under a black boot - D-824)
    ("STUD_PITCH", 75.0, "mm", "the + and - studs apart across the car: two clamps never bridge", "D-824: 70 at least"),
    ("STUD_Y", -12.7, "mm", "the studs' line (y) on the doubler: the lids' openings above it, the lugs and grommets below", "the views sheet's rule"),
    ("STUD_HOLE", 21.0, "mm", "a stud's hole through the doubler, the firewall and the backing plate", "estimate - the JBPT's print not read (SP-8361), confirm"),
    ("BAY_OUT", 26.0, "mm", "a stud's length past its bay-side panel nut: C15's and C07's lugs, a washer, a nut, three threads for the clamp",
     "estimate - the JBPT's stud length not read (SP-8361), confirm"),
    ("CABIN_OUT", {"+": 30.0, "-": 30.0}, "mm", "each stud's length past its collar in the cabin: C04's lug, the 2151 and a nut on the +; three lugs and a nut on the -",
     "estimate - confirm"),
    # --- the 2151 dual MRBF on the + stud's cabin end (D-803, P313): MRBF-FRB 80 A to C03, MRBF-PMU 150 A to C10
    ("MRBF_BASE", (88.5, 20.0), "mm", "the 2151's base, long up the firewall (y) x across", "Blue Sea's drawing (00-CAR SP-8351)"),
    ("MRBF_BUS_T", 2.5, "mm", "its bus plate", "SP-8351"),
    ("MRBF_INSUL_H", 11.0, "mm", "its insulator under the bus plate", "SP-8351"),
    ("MRBF_PITCH", 56.5, "mm", "its two fuse studs apart, either side of the stud", "SP-8351"),
    ("MRBF_STUD_L", 44.5, "mm", "a fuse stud's length off the bus plate", "SP-8351"),
    ("MRBF_HOLE", 9.525, "mm", "its mounting hole, for the post's 3/8 stud", "SP-8351"),
    ("MRBF_FUSE", (42.0, 19.0, 14.0), "mm", "an MRBF fuse: long (its hole to past its own stud) x across x thick", "estimate - the MRBF class; 19 as Blue Sea draws it (SP-8351)"),
    ("MRBF_REACH", 27.0, "mm", "the fuse's own terminal stud from its mounting hole, outward along the base", "estimate - confirm with the part"),
    # --- F18 in C07 (P328) and the APD12's inline fuse (P327)
    ("LINK", (150.0, 60.0), "mm", "F18, the 10 AWG fusible-link section in C07: out from the lug, its length", "D-826 §6 (P328)"),
    ("APD_FUSE", (8.0, 18.0, 10.0), "mm", "the APD12's inline 10 A fuse holder on its + lead: across, long, tall", "estimate - a sealed ATO inline holder (P327)"),
    # --- the cap over the bay ends (D-824, P246): printed ASA, a gasket under its rim, a flip lid over each stud's end
    ("CAP_H", 40.0, "mm", "the cap's depth off the doubler, outside: the studs' ends and the lids", "BAY_OUT and a clamp's purchase"),
    ("CAP_T", 3.0, "mm", "its walls and front", "the Power Box's (D-794)"),
    ("CAP_R", 6.0, "mm", "its edges rounded", "estimate"),
    ("CAP_SCREW_IN", 7.0, "mm", "its four M5 screws in from its corners, into PEM nuts in the doubler", "estimate"),
    ("LID_R", 19.0, "mm", "a flip lid's opening over a stud's end in the cap's front: a clamp's jaw", "estimate"),
    ("GROMMET_R", (9.0, 6.0), "mm", "the cap's underside grommets: the 1/0 cables' and C07's", "estimate: the cables' outsides"),
    # --- the APD12 (P260) on the backing plate in the cabin, centred under the studs
    ("APD_W", 90.0, "mm", "the APD12 across", "Sterling's listing (00-CAR SP-8262: 90 x 90 x 60) - confirm"),
    ("APD_D", 90.0, "mm", "the APD12 up the plate", "as APD_W"),
    ("APD_H", 60.0, "mm", "the APD12 off the plate", "as APD_W"),
    ("APD_Y", 106.0, "mm", "its centre on the backing plate (y), under the 2151's lower lug with 6 mm to spare", "the views sheet's rule"),
    ("STUB", 150.0, "mm", "each run drawn on past its lug", "the Power Box's"),
]


def values():
    return {n: v for n, v, _u, _w, _c in TABLE}
