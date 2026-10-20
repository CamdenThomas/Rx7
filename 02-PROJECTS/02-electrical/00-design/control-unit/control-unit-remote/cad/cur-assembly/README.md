# cur-assembly - the Control Unit Remote (CUR) in 3D

*Rev 2026-10-20 (Y113: D-602, D-707, D-713, D-717, D-721, D-722, D-727, D-752 to D-754, D-759 to D-762) · owns: what this
folder is, what it may claim, and how to rebuild it. Read `00-design/README.md` first: it is the fence. The design is
the record's (box `CUR`, housing `DP-CUR`, `cur_io`, devices `DV21` / `DV24` / `DV62`, parts P156, P198-P200, P204,
P219, P226, P249, P250, P274); this is a drawing of it.*

## What it is

The CUR as built, right of the steering wheel in a cut-out of the rebuilt dash with nothing showing but its face
(D-721):

- **The face**, 43.11 x 32: printed 2.5 thick and 0.6 under on every edge, wrapped in the CU's black vinyl glued round
  its edges (D-707, D-717), plain - no stitching, as the CU's (D-741, D-761) - a printed trim ring over the vinyl's cut
  edge at every opening.
- **The controls**: a cap per key, printed clear and painted, its symbol left clear (D-713) and lit from behind. The
  symbols are one set of clean strokes (D-762, `tools/cur_symbols.py`): the winks' faces each winking its own eye, the
  hazard's red double triangle, the car with its hatch lifted, the fuel pump; the hazard's 23.8 cap rides its TL2230 with
  two guide pins in sleeves glued to the board (D-760) so it presses evenly; the screen knob, 10 across and 5.5 tall
  (D-761: near the floor of 9 x 5), fluted and painted as the CU's with its bulb drawn round, on the ALPS EC09E's shaft
  cut to end inside it (D-739) - no nut (D-759); the mirror
  control's knob in a 1.5 deep well in the face on a stem to the SKRH, the door mirror drawn horizontal on its dished
  top (D-762).
- **The light**: a clear printed pipe from each board LED to its symbol - straight up under the wink and hazard caps,
  bent across to under each knob's rim from the LEDs in the gap beside them, lighting the knob through its clear back; the keys' own
  white LEDs shine up their stems (D-752).
- **The shell**: the face and four walls one print (ASA), a ledge under the board's free edges, the board (Y112) about
  17 behind the face's front - its TL2230s' plungers under their caps - the rear cover plugged in on a lip with four
  posts on the board's corners and two M2 screws through the walls, the pigtail through a grommet in its middle.
- **The mounting** (D-721): no ear, screw or bracket outside the face. Two M2 heat-set inserts in the cover's back take a
  printed bracket whose arms reach forward past the cut-out to the dash's back, a screw in each foot.
- **The pigtail**: nine 20 AWG, about 150 mm to its DT04-12P (TE's model), DP-CUR (D-721).

The box is **41.91 x 30.8 behind a 43.11 x 32 face, 27.9 deep; 39.4 with its bracket and the knob**, in a dash cut-out
42.31 x 31.2. Every switch, the encoder and the parts behind are the board's own STEP (Y112, the makers' models).

It is **parametric**: one table of numbers (`../../data/cur_assembly_params.py`) rebuilds the whole unit and says in
words what no longer fits. **R11: nothing here is measured or bought** - the dash, the opening right of the wheel, the
dash's back the bracket meets, the caps, knobs, pipes and the pigtail. Each number carries its `confirm`.

## Building it

    freecadcmd 00-design/tools/mockup.py --pass cur-assembly                         the model, the STEPs, the views
    RX7_UNIT_SELFTEST=1 freecadcmd 00-design/tools/mockup.py --pass cur-assembly     19 parameter sets, each held to its outcome
    python3 00-design/tools/export_glb.py --only cur                                  the app's CUR (its board from cur-board's glb)

`freecadcmd` on the Mac is `/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd`. The geometry is
`00-design/tools/cur_assembly.py`; the board's place in the face is `cur_board_sch.py`'s, its parts its STEP's.

What it checks: every inside part against the body, the wrap, the stitching and the cover; the caps, knobs, pipes,
rings and sleeves against the board's parts and each other; every lit LED reaching its symbol; and before anything is
drawn, the fit rules - the caps' flanges and trim rings clear of the walls and of each other, the stitching clear of
the rings, the board's depth enough for every cap's stem, the shaft reaching into the knob, the mirror in its knob's dish and its pipe under the knob, the ledge on the board's
free edges, the cover's posts clear of the parts behind, the back's room, the grommet, the inserts, the opening.

## Opening it

**FreeCAD 1.0**: File → Open → `cur-assembly.FCStd`. Each case part is a STEP of its own for the slicer
(`cur-assembly-body.step`, `-lid.step`, `-wrap.step` the vinyl's pattern), `cur-assembly.step`
is the whole unit with the dash's skin round the cut-out as a reference (the app leaves that out), `cur-assembly-exploded.step`
the same pulled apart, and `parts/` every part alone in its place.

## Files

The symbols' etch artwork, every one at 1:1 in mm and again at 10x, is `../../diagrams/cur-symbols.svg`.
`cur-assembly.FCStd`, `cur-assembly*.step` and `parts/` (out of git: rebuild them). The four views are
`../../diagrams/cur-assembly-view-*.svg`, the report `../../data/cur-assembly-report.json`.
