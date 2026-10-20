# du-assembly - the Display Unit in 3D

*Rev 2026-10-19 (Y116, DU plan 3 of 9; to be finished at Y122. D-724, D-725, D-742, D-743, D-721's rule for
fixings) · owns: what this folder is and how to rebuild it. The design is the record's (02-electrical
`icu_channels`, housings DP-ICU-B / DP-ICU-C, parts P103, P116-P119, P282-P285; 00-CAR SP-8279 to SP-8283); this
is a drawing of it. Read `../../../README.md` first: it is the fence.*

## What it is

The Display Unit as it will be built: the 12.3 in HannStar bar (P118) behind a vinyl-wrapped printed bezel, and
every board lying flat behind it in one layer for the thinnest box (D-724). Each part is a **separate solid**
with its own name:

| Group | The solids |
| --- | --- |
| the case | `body` (the tray the boards stand on, its slots and windows, the display's locating ribs, the corner columns, two fixing tabs hidden behind the bezel), `lid` (the rear lid with the plugs' opening), `hood` (the printed hood over the opening, tapering into the pigtail's boot), `face` (the printed bezel 0.6 under the wrap, its window, the skirt and its two M2 screws), `wrap` (plain; stitching waits on his review, as the CU's, D-741) |
| the display | the HannStar HSD123KPW2-D10's glass, frame and LVDS flex (00-CAR SP-8279) |
| the boards | the carrier (P103, rev 1.00) and the HDMI bridge (P119, rev 0.02) from their own STEPs, every part their makers' or `tools/models_gen.py`'s model (D-747); the ME817EV (BT817, P117) at the left from its own figure (SP-8281); the kit's scaler and LVDS converter (P118, SP-8280) above; each on its standoffs and screws |
| on the carrier | the Teensy 4.1, the XIAO ESP32-C3 (SP-8282) and the IMU on low-profile sockets (D-746); the two vertical Micro-Fit 3.0 headers with the pigtail's mated 43025-1200 plugs, their latches and a 20 AWG wire from each live cavity in the record's colours, gathered through the hood into the boot (D-743); the XIAO's FPC antenna on the right wall |
| leads inside | the RGB FFC from the ME817EV to the bridge, the HDMI coupler, the LVDS FFC from the converter to the panel, the 12 V feed, the host ribbon, the Teensy's shielded USB lead into the hood (D-742), the antenna's coax |
| outside | the pigtail: its boot, its sleeved trunk (14 conductors and the USB lead, D-725) and two legs ending in TE's DT04-12PB and DT04-12PC models (03-cad's library), each turned to face the harness's drop; the USB lead's branch with its USB-C plug |

Each STEP is one part: `du-assembly-body.step`, `-lid`, `-hood`, `-face`, `-wrap` are what the printer and the
trimmer take; `du-assembly.step` and `du-assembly.FCStd` hold everything, one named solid each; `parts/` has
every part on its own (99 STEPs); `du-assembly-exploded.step` the exploded view. The line drawings are
`../../diagrams/du-assembly-view-*.svg` (front, back, side, top with the lid off, and the face).

## Rebuild

```sh
RX7_ASSEMBLY=du-assembly /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/tools/mockup.py
RX7_ASSEMBLY=du-assembly RX7_UNIT_SELFTEST=1 freecadcmd .../mockup.py          # the self-test
python3 02-PROJECTS/02-electrical/00-design/tools/export_glb.py --only display-unit   # the app's model
```

Every number is in `display-unit/data/du_assembly_params.py`, including the boards' outlines and places
(`BOARDS`); the geometry is in `tools/du_assembly.py`, which shares the CU's helpers (`tools/cu_assembly.py`).
A build checks every inside solid against every case part and every inside solid against every other (any
common volume over 0.5 mm3 is an interference). It refuses, in words, a parameter set that cannot fit: boards
that overlap or leave the display's outline, a carrier taller than its corner, a hood too shallow for the
plugs, a nonsense wall. The report is `display-unit/data/du-assembly-report.json`.

## What it found (Y116)

- **The box** is 319.1 x 137 and 42.6 deep behind a 325.1 x 143 face, and 76.6 deep at the hood. Its depth
  is the display's deepest point (15.6), plus the tray, the standoffs, the tallest board part (the scaler's and
  the ME817EV's, 13.4), the lid clearance and the lid.
- **The carrier** is 95 x 74 at the bottom right, with a 9 mm notch for the lid's corner column. That outline
  is what Y121 lays out to.
- **The plugs** are vertical under a hood (D-743). A right-angle header's wires need about 20 mm beside the
  board to turn, which would have made the box about 359 wide or about 162 tall.
- **The radio**: the XIAO's FPC antenna stands on the case's right wall inside, edge-on to the boards, 11 mm
  from the LVDS converter (Y119, D-745; on the lid it sat 1 mm over the Teensy).
- **The heat** (Y119, D-745): 31 W inside at the kit's worst draw takes the sealed box to 75 C in a 50 C dash.
  Fifteen hidden slots in the top wall and fifteen in the bottom wall, behind the tray, make a chimney (68 C).
  The firmware's thermal dimming holds it at 63 C.
- **The carrier's small headers**: J2 (the kit's 12 V), J6 (the bridge's 5 V) and J7 (the kit's dimming), with
  their leads under the lid.

## Confirm (R11)

Nothing here is measured. The panel's depth and where its LVDS bump sits, the kit's boards (the scaler, the
converter and the HDMI board's ~107 x 50 x 15 are a listing's figures), and the binnacle's aperture and fixing
points (`ENVELOPE` None, the tabs' slots a guess) all need checking. The kit's boards and the ME817EV are
blocks of their makers' figures. The pigtail's lengths wait on the dash mock-up
(Y104).
