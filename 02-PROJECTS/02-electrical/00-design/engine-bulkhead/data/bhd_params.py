"""Every number of the Engine Bulkhead's drawing - the engine leg's one DRB 102-way pair through its own hole in the passenger
firewall (box BHD, housing DP-BHD; D-824). The ONE place its numbers live: `cad/bhd_box.py` and `tools/box_cad.py` hold no
dimension of their own. Each row of TABLE is (NAME, value, unit, what it is, its source or 'estimate').

Nothing here has been measured (R11). TE's figures are 00-CAR's (the DRBF-1A flange SP-8315 / SP-8316, the DRB 102-way pair
SP-8307 to SP-8314) and their STEP models are in 03-cad's library; the FRB's reading of those models (frb_box_params.py) sets
where the receptacle's collar and the plug's front sit on the flange's sleeve. The firewall's spot and its cutout wait on a
look at the car (Y156). Change a value, run

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/engine-bulkhead/cad/bhd_box.py

Frame: box_cad's - mm, the flange's panel face (the gasket's bay face) at z 0, its centre at the origin, z out of the firewall
into the engine bay, x across the car (+x outboard, toward the jump box), +y DOWN the firewall. The scene turns it onto the
firewall (harness_v3.py's TOP_BOX BHD).
"""

TABLE = [
    # --- TE's DRBF-1A flange (P316), its sleeve through the firewall's cutout
    ("FLANGE_L", 148.41, "mm", "the DRBF-1A's outline across the car (x)", "TE's drawing (00-CAR SP-8315)"),
    ("FLANGE_W", 98.55, "mm", "its outline up the firewall (y)", "SP-8315"),
    ("FLANGE_T", 46.56, "mm", "its depth, sleeve and plate", "SP-8315"),
    ("FLANGE_SCREWS", (128.65, 79.50, 6.35), "mm", "its four screw holes: apart across, apart up; their diameter (10-14 thread-forming, 2.26 N-m)", "SP-8315, SP-8316"),
    ("CUTOUT", (121.03, 71.17, 12.07), "mm", "the firewall's cutout for the sleeve: across x up, its corner radius", "SP-8316 (its R4.32 key notch not drawn)"),
    ("DRBF_PANEL_Z", -19.3, "mm", "the flange's panel face in TE's frame (its sleeve's back end at 0, its front at -46.56)", "the FRB's reading of TE's model (frb_box_params.py)"),
    ("RECEPT_COLLAR", 33.7, "mm", "the DRB12's collar face from its own origin (TE's model)", "frb_box_params.py"),
    ("PLUG_FRONT", 37.1, "mm", "the DRB16's front from the sleeve's back end, its collar on the sleeve's front end", "frb_box_params.py"),
    # --- the seal and the backing (D-824, P318)
    ("GASKET_T", 2.0, "mm", "the closed-cell gasket between the flange and the firewall's bay face", "estimate: P318's 2 mm sheet"),
    ("FIREWALL_T", 0.9, "mm", "the firewall's sheet", "estimate - the FB's body steel"),
    ("RING_T", 3.0, "mm", "the 5052 backing ring on the firewall's cabin face, the flange's screws threading into it", "D-824 (P318)"),
    ("RING_MARGIN", 0.0, "mm", "the ring's outline past the flange's", "a choice: the flange's own outline"),
    ("SCREW_L", 15.9, "mm", "a flange screw's shank (10-14 x 5/8 in): the flange's plate, the gasket, the firewall, the ring", "estimate - confirm with the flange's plate thickness"),
    ("SCREW_HEAD", (9.5, 3.2), "mm", "its pan head, across and tall", "estimate - a #10 pan head"),
    # --- the harness at its two halves (D-812: the harness's, drawn on a little)
    ("LEG_D", 26.0, "mm", "the leg's bundle, about 90 conductors", "estimate - L1's count (Y162)"),
    ("BOOT_RECT", (118.0, 66.0, 10.0), "mm", "a DRB boot's mouth on the housing's back: across, up, its corner radius", "estimate - the DRB102-BT class"),
    ("BOOT_L", 34.0, "mm", "a boot's length off the housing's back", "estimate"),
    ("STUB", 150.0, "mm", "each bundle drawn on past its boot", "the jump box's"),
]


def values():
    return {n: v for n, v, _u, _w, _c in TABLE}
