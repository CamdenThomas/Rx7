"""Every number of the jump box's drawing - two pass-thru studs through the passenger firewall, a printed cap over their bay
ends (D-824; until then the engine leg's bulkhead too, D-795 / D-823). The ONE place numbers live: `cad/jmp_box.py` and
`tools/box_cad.py` hold no dimension of their own. Each row of TABLE is (NAME, value, unit, what it is, its source or 'estimate').

Nothing here has been measured (R11). The makers' figures are 00-CAR's: the Littelfuse JBPT posts (SP-8361: ratings and the
panel nut's torque, its print not read - the post's shape is tools/cad_shapes.py's POST, estimate), the Blue Sea 2151 dual
MRBF block (SP-8351, SP-8359), the APD12's listing (SP-8262). The Blue Sea 5191 (P317) is drawn from the 2151's figures until
its own drawing is read (Y184). The firewall's spot waits on a look at the car (Y156). Change a value, run

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/jump-box/cad/jmp_box.py

Frame: box_cad's - mm, the doubler's centre at the origin, z up out of it into the engine bay (the doubler's firewall face at
z 0, the gasket, the firewall and the backing plate below it in the cabin), x across the car (+x outboard, toward the
passenger fender; -x inboard, toward the Engine Bulkhead), +y DOWN the firewall. The scene turns it onto the firewall.

The packing (Y187): the + stud inboard, the - stud outboard, STUD_PITCH apart so two jump clamps never bridge. On the bay side
the + stud carries C15's lug (down), then the 5191 pointing up the firewall with F18 and C07's lug (inboard) on its stud; the - stud
C17's lug (down); each stud's end
is the jump point under a flip lid in the cap's front. On the cabin side the + stud carries C04's lug and the 2151 (C03, C10)
with the APD12's + lead under the nut; the - stud C11's and C16's lugs, the EMU Black's grounds and the APD12's - lead; the
APD12 on the backing plate outboard, below the - stud.
"""

TABLE = [
    # --- the sandwich (D-824): the doubler on the bay face, the gasket, the firewall, the backing plate in the cabin
    ("PLATE_W", 160.0, "mm", "the doubler across the car (x): the cap's rim and its screws", "estimate: the parts' packing"),
    ("PLATE_H", 140.0, "mm", "the doubler up the firewall (y)", "estimate: the parts' packing"),
    ("PLATE_T", 3.0, "mm", "the doubler: 5052 aluminium", "D-824 (P318)"),
    ("GASKET_T", 2.0, "mm", "the closed-cell gasket between the doubler and the firewall", "estimate: P318's 2 mm sheet"),
    ("FIREWALL_T", 0.9, "mm", "the firewall's sheet", "estimate - the FB's body steel"),
    ("BACK_T", 3.0, "mm", "the backing plate on the firewall's cabin face: 5052", "D-824 (P318)"),
    ("BACK_H", 210.0, "mm", "the backing plate up the firewall: the studs' stacks and the APD12 below them", "estimate: the APD12's 90 and the 2151's 88.5"),
    ("BACK_Y0", -70.0, "mm", "the backing plate's top edge (y), the doubler's top level with it", "estimate"),
    ("SANDWICH_IN", 5.0, "mm", "the four M5 sandwich screws in from the doubler's corners", "estimate"),
    # --- the studs (P314: Littelfuse JBPT0001Z, the - under a black boot - D-824)
    ("STUD_PITCH", 75.0, "mm", "the + and - studs apart across the car: two clamps never bridge", "D-824: 70 at least"),
    ("STUD_Y", 10.0, "mm", "the studs' line (y)", "estimate: the 5191 above the + stud, the bay lugs below"),
    ("STUD_HOLE", 21.0, "mm", "a stud's hole through the doubler, the firewall and the backing plate", "estimate - the JBPT's print not read (SP-8361), confirm"),
    ("BAY_OUT", 46.0, "mm", "a stud's length past its bay-side locknut: the + stud's C15 lug, the 5191's base and its nut, two threads",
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
    # --- F18 on the 5191 on the + stud's bay end (P317, P055): a 100 A MRBF, C07's lug on its stud
    ("F18_BASE", (60.0, 20.0), "mm", "the 5191's base, up the firewall (y) from the stud x across", "estimate - half a 2151 (Y184 reads its drawing)"),
    ("F18_BASE_BACK", 14.0, "mm", "the 5191's base behind its mounting hole (down the firewall)", "estimate"),
    ("F18_PITCH", 28.25, "mm", "the 5191's fuse stud from its mounting hole, up the firewall", "estimate - the 2151's half pitch"),
    # --- the cap over the bay ends (D-824, P246): printed ASA, a gasket under its rim, a flip lid over each stud's end
    ("CAP_INSET", 8.0, "mm", "the cap's rim in from the doubler's edge", "estimate: the sandwich screws outside it"),
    ("CAP_H", 78.0, "mm", "the cap's depth off the doubler, outside: the studs' ends and the lids", "estimate: BAY_OUT and a clamp's jaw"),
    ("CAP_T", 3.0, "mm", "its walls and front", "the Power Box's (D-794)"),
    ("CAP_R", 6.0, "mm", "its edges rounded", "estimate"),
    ("CAP_SCREW_IN", 7.0, "mm", "its four M5 screws in from its corners, into PEM nuts in the doubler", "estimate"),
    ("LID_R", 19.0, "mm", "a flip lid's opening over a stud's end in the cap's front: a clamp's jaw", "estimate"),
    ("GROMMET_R", (9.0, 6.0), "mm", "the cap's underside grommets: the 1/0 cables' and C07's", "estimate: the cables' outsides"),
    # --- the APD12 (P260) on the backing plate in the cabin, below the studs
    ("APD_W", 90.0, "mm", "the APD12 across", "Sterling's listing (00-CAR SP-8262: 90 x 90 x 60) - confirm"),
    ("APD_D", 90.0, "mm", "the APD12 up the plate", "as APD_W"),
    ("APD_H", 60.0, "mm", "the APD12 off the plate", "as APD_W"),
    ("APD_X", 52.0, "mm", "its centre on the backing plate (x), outboard under the - stud, clear of the 2151's boot", "estimate"),
    ("APD_Y", 85.0, "mm", "its centre on the backing plate (y), below the studs' stacks", "estimate"),
    ("STUB", 150.0, "mm", "each run drawn on past its lug", "the Power Box's"),
]


def values():
    return {n: v for n, v, _u, _w, _c in TABLE}
