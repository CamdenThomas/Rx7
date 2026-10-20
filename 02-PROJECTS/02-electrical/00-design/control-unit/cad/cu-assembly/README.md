# cu-assembly - the Control Unit in 3D

*Rev 2026-10-19 (Y103, CU plan 8 of 10; D-705, D-706, D-707, D-709, D-711, D-712, D-713, D-714, D-717, D-718,
D-719, D-721, D-727) · owns: what this folder is and how to rebuild it. The design is the record's (02-electrical
`dcu_channels`, `panel_ribbon`, `panel_lights`, housings DP-DCU-A / -B, parts P270-P280); this is a drawing of it.
Read `../../../README.md` first: it is the fence.*

## What it is

The Control Unit as built: the flat 178 x 25.4 case under the stereo (D-709), its 171 x 22 face wrapped in vinyl
plain (no stitching, D-741), and everything inside it, each a **separate solid** with its own name:

| Group | The solids |
| --- | --- |
| the case | `body` (floor, sides, rear wall, the carrier's four bosses, the lid's two rear columns, the side M5 inserts' bosses), `lid`, `face` (the printed face 0.6 under the wrap, its holes, the nut counterbores, the encoders' spacers, the two lugs on the floor), `wrap` (no stitching on the CU, D-741) |
| the boards | the carrier and the face board from their own STEPs (KiCad, Y102), placed as the boards are laid out |
| bought parts | the Teensy 4.1 on its low-profile kit, the three encoders (their shafts cut, D-739) with nuts, twelve TLL62 switches (their white-LED version behind emerald windows, D-751), the 1.47 in screen and its flex, the two USB4120 sockets on their strips (the strips from their own STEP, D-738), the three mated plugs (Micro-Fit 43025 x 2, Mini-Fit 5557), the PD charger module standing at the rear right (P268), every screw and heat-set insert |
| leads inside | the pigtail's three bundles from their plugs to the boot, the face ribbon (26-way FFC, D-737), each strip's six wires to the face board, the charger's feed from J5, the passenger's soldered lead (charger to J6) along the carrier's right edge under it, the driver's soldered USB-C cable (J5 to the boot) under the carrier, the Teensy's USB lead into the boot (D-711, D-740) |
| printed parts | three knobs (flutes, the bore over the bushing, the D bore, the symbol and ring), four key caps on stems and their bezel, two rockers with pivot pins, four trim rings, the centre knob's light ring and its four legs, twelve level-dot light pipes, the pigtail's boot |
| outside | the pigtail's trunk (one sleeve: the 45 conductors, the Teensy's lead, the stereo's cable) and its two legs ending in TE's own DRC14-24PA and DRC14-24PB models (03-cad's library); the USB lead's and the stereo cable's branches with their plugs; the shared side brackets (D-712) with their M5 screws; the stereo above as a ghost, for reference only |

Each STEP is one part: `cu-assembly-body.step`, `-lid`, `-face`, `-wrap` are what the printer and the trimmer take;
`cu-assembly.step` and `cu-assembly.FCStd` hold everything, one named solid each; `parts/` has every part on its own
(109 STEPs); `cu-assembly-exploded.step` the exploded view. The line drawings are `../../diagrams/cu-assembly-view-*.svg`
(front, back, side, top with the lid off, and the face at twice full size).

## Rebuild

```sh
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/tools/mockup.py --pass cu-assembly
RX7_ASSEMBLY=cu-assembly RX7_UNIT_SELFTEST=1 freecadcmd .../mockup.py          # the self-test
python3 02-PROJECTS/02-electrical/00-design/tools/export_glb.py --only control-unit   # the app's model
```

Every number is `control-unit/data/cu_assembly_params.py`'s; the geometry is `tools/cu_assembly.py`'s. A build checks
every inside solid against every case part and every inside solid against every other (a common volume over 0.5 mm3
is an interference) and refuses, in words, a parameter set that cannot fit: a face not the stereo's nose, a case not
its chassis, a pocket socket reaching the face board, a case too low for the carrier's tallest part, a bushing too
short for its nut. The report is `control-unit/data/cu-assembly-report.json`.

## What it found

- **The pocket boards** (D-719, 12 x 20) do not fit behind the 30-degree pockets: block 02.32. The model draws
  option (a), the socket alone on a 7 x 12 strip, which reaches 12.0 behind the face's front, 2 short of the face
  board.
- **The knobs' shafts** are 25 from the encoders' mounting surface and would stand 6 past a 12 mm knob: block 02.33.
  The model draws them cut (7.6 off the PEL12S, 8.1 off the PEC11R).
- **The encoders' nuts** sit in 2.5 deep counterbores under the knobs, and the face carries a printed spacer behind
  each hole down to the encoder's mounting surface, so the nut clamps the face to the encoder.
- **The dot light pipes** at 55 degrees pass the encoder bodies' edges: each pipe carries a flat where it does.
- **The lid** rests at the front on a ledge behind the face's top and is held by two screws in the rear corners (the
  front pair met the pockets' leads, Y143).
- **The charger** (P268) stands at the rear right and the boot sits between plugs A and B, so the two pocket leads
  never cross: the driver's runs under the carrier to the boot, the passenger's along the carrier's right edge. The
  Teensy's USB lead leaves through the boot (D-711), no hole of its own. The case is 134.7 deep (29 behind the carrier).
- **The pocket strips** carry their socket alone (D-738); their leads are soldered at the face board's ends (D-740).

## Confirm (R11)

Every bought part is drawn from its maker's figures, not from the part in hand: the encoders' bodies and mounting
heights, the nuts (`NUT_CB_D_*`), the TLL62's stem, the plugs' bodies, the screen's flex. The case's walls,
bosses and the printed parts' fits are a trial print's. The side M5 inserts are on the stereo's published frame
until the stereo is measured (`SIDE_INSERTS`). The pigtail's lengths wait on the dash mock-up (Y104).
