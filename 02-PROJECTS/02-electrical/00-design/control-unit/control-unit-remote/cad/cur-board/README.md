# CUR board — the KiCad project

*Rev 2026-10-20 (sheet and board rev 2.00, fab revision B - Y109 / Y112: D-721, D-722, D-752 to D-754, D-759) · owns:
what this KiCad project is for and what it may claim. The CUR's design is the record: the cavities of `DP-CUR` 1-9
(`../../../../../data/cavities.csv`), the CUR board's two chips in `cur_io`, devices `DV21`, `DV24` and `DV62`, parts
P156, P198, P199, P200, P204, P219, P226, P249, P250 and P274, and the box `CUR` (`boxes.csv`). Read
`00-design/README.md` first: it is the fence.*

## What it is

The Control Unit Remote's board (D-586, D-597): the controls right of the steering wheel behind the face D-602 rules,
43.11 x 32.0 mm: the screen knob over the mirror control on the wheel side, the hazard across the top row, the two
winks, then the fuel-door and hatch keys, one 1.6 mm gap everywhere. The board is **39.11 x 28.0 mm**, four layers,
its edge 2.0 inside the face's and 0.2 clear of the shell's inner wall (D-759); every switch sits on its cap's centre.
It is drawn as seen from the driver: F.Cu faces the face. Its circuit is `../../data/cur_board_parts.py`, which reads
the record's `cur_io` and DP-CUR rows; `00-design/tools/cur_board_sch.py` draws the sheet and the footprints from it
(each footprint from its maker's drawing, with its 3D model) and `cur_board_pcb.py` lays out the board: edit those,
never the files here.

Front (toward the driver, F.Cu):

| Ref | What | Under |
|---|---|---|
| `ENC1` | the screen knob, ALPS EC09E1524417, 9.5 mm vertical with push, 30 clicks (P219, D-759; 00-CAR SP-8293) | the 12.7 mm knob, on its 20 mm shaft through the face - no nut |
| `SW6` | the mirror control, ALPS SKRHABE010, 4-way with push, turned 45 degrees so A reads up (P156, D-754; SP-8285) | a 7.1 mm knob in the face's 12.7 mm well |
| `SW5` | the hazard, E-Switch TL2230EEF140, DPDT latching (P226, D-722; SP-8284) | the top row's 23.8 x 7.9 red-triangle cap |
| `SW3` / `SW4` | the winks, E-Switch TL2230OAF140, DPDT momentary, one pole used (P204, D-499, D-754, D-758) | 11.1 x 7.9 caps |
| `SW2` / `SW1` | the fuel-door and hatch keys, APEM TLL62AW, lit 6 x 6 tacts, white LED behind an emerald window (P199, D-752; SP-8273) | 11.1 x 7.9 caps |
| `LED1`, `LED2` | the wink arrows, Kingbright APT1608LZGCK true green (P274, D-752) | inside their caps, 4.6 from the switch |
| `LED6` | the hazard's red triangle, APT1608SURCK (P274) | inside the wide cap |
| `LED5`, `LED7` | the mirror and the screen-knob symbols, APT1608LZGCK, in the 1.6 gap beside the knob column | light pipes up to the well and the knob's rim |
| `J1` | the pigtail's nine 1.1 mm plated holes, between the wink row and the key row | the wires soldered from the back |

Back (B.Cu): `U1` IS31FL3218 (the lights, 0x54) with `C1`, `C2`, `R1`, `R2`; `U2` PCA9555PW (the inputs, 0x20) with
`C3`; `U3` AP2112K-3.3 with `C4`, `C5`; the winks' `R3` 18 k / `R4` 33 k, the hazard's `R5` 4.7 k / `R6` 47 k; `U4` /
`U5` (TPD2E2U06) clamping the I2C pair and +5V_PNL at J1, `C6` 10 uF on +5V_PNL. No fixing holes: the board sits on
the shell's ledge, held by the cover's posts (D-721).

## What it may claim

That the sheet carries exactly what the record says - DP-CUR cavity by cavity, `cur_io` pin by pin (`check.py`) -
that the board is the sheet (DRC with schematic parity), that every switch is on its cap's centre on the ruled face,
and that every switch's footprint and model are its maker's (00-CAR SP-8273, SP-8284, SP-8285, SP-8293). Nothing
right of the wheel is measured, and no part is in hand (R11).

## The pins: J1, the pigtail (D-615, D-721)

Nine 20 AWG conductors soldered into J1 from the back, out through the rear cover's grommet, about 150 mm to an inline
Deutsch DT 12 key A - a DT04-12P receptacle mating the harness's DT06-12S, `DP-CUR`; 10-12 sealing plugs. Pad n =
DP-CUR n.

| J1 | DP-CUR | Net | Far end |
|---|---|---|---|
| 1 | 1 | `PNL_SDA` | the CU, DP-DCU-B 15 |
| 2 | 2 | `PNL_SCL` | the CU, DP-DCU-B 16 |
| 3 | 3 | `GND` | the CU, DP-DCU-B 17 - the board's own return |
| 4 | 4 | `+5V_PNL` | the CU, DP-DCU-B 18 - the LEDs, and U3 for the 3.3 V |
| 5 | 5 | `WINK_L_NC` | K2's coil transistor in the Fuse & Relay Box - a signal (D-758) |
| 6 | 6 | `WINK_R_NC` | K1's coil transistor (D-758) |
| 7 | 7 | `WINK_REQ` | A8 - wink L NO through 18 k, wink R NO through 33 k |
| 8 | 8 | `WINK_COM` | the distribution panel's ground star - never the board's `GND` |
| 9 | 9 | `HAZ_LADDER` | A8 - the hazard through 4.7 k, 47 k baseline across (D-368) |

The winks and the hazard keep their own lines to the distribution panel because they wake the car while the CU
sleeps; everything else rides the I2C bus (D-604).

## The inputs and the lights: `cur_io` (D-753)

U2's inputs close to `GND` against its own 100 k pull-ups; address 0x20, VDD 3.3 V from `U3` so they read the CU's
3.3 V bus; no INT wire - the CU polls it every 5 ms (Y80). The pins: IO0_0 mirror right, IO0_1 knob B, IO0_2 knob
push, IO0_3 mirror push, IO0_4 hatch, IO0_5 fuel door, IO0_6 mirror left, IO1_2 mirror down, IO1_6 mirror up, IO1_7
knob A; the rest spare. U1's channels: OUT1 / OUT2 the wink arrows, OUT3 / OUT4 the keys' own white LEDs, OUT6 the
hazard's triangle, OUT13 the mirror symbol, OUT14 the knob's symbol; R_EXT 10 k = 7.6 mA a channel; SDB held high by
`R2`. The firmware's names for each are held to the table by `tests/test_vectors.cpp`.

## Confirm

- The TLL62AW's packing letter and which of its LED leads is the cathode (the red mark), at the cart and on the part.
- The pigtail's length and grommet; the DT 12 pair's part numbers (P200, P249).
- The SKRH's A-D against up / right / left / down, and the knob's sense, on the bench.
- U1's QFN-24 exposed pad against Lumissil's package drawing (the land is KiCad's 2.6 x 2.6).

## Checking it

    <kicad python> 00-design/tools/cur_board_sch.py sch     the sheet, the footprints, the project
    <kicad python> 00-design/tools/cur_board_pcb.py         placement, routing (freerouting), the GND pour, DRC
    <kicad python> 00-design/tools/cur_board_pcb.py --finish   then what the router left, by board_gen's grid router
    kicad-cli sch erc cur-board.kicad_sch                    0 violations
    kicad-cli pcb drc --schematic-parity cur-board.kicad_pcb 0 violations, 0 unconnected, 0 parity
    python3 00-design/tools/check.py --board cur-board      the sheet against DP-CUR and cur_io (0 mismatches)
    python3 00-design/tools/cur_verify.py                   the electronics on paper (exit 0)
    FAB_REV=B python3 00-design/tools/fabpack.py cur-board.kicad_pcb    the fab package
    python3 00-design/tools/cur_bom.py                      the BOM, ../../data/cur-board-revB-bom.csv

`<kicad python>` is `/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3`.
The 3D models are `${RX7_MODELS}` (03-cad's `model/library/electrical`): `rx7-drawn/` from `tools/models_gen.py`.

## Opening it

KiCad 10: **File → Open Project** → `cur-board.kicad_pro`. For the 3D view set `RX7_MODELS` in KiCad's
**Preferences → Configure Paths** to 03-cad's `model/library/electrical`. The whole box - board, caps, knobs, face,
shell and cover - is `../cur-assembly/` (FreeCAD) and the app's CUR in 3D.

## Files

`cur-board.kicad_pro` / `.kicad_sch` / `.kicad_pcb` the project; `cur-board.kicad_sym`, `sym-lib-table`,
`cur-board.pretty`, `fp-lib-table` its own symbols and footprints; `cur-board-erc.rpt`, `cur-board-drc.rpt` the
last checks; `fab/` the fab package (`cur-board-revB-gerbers.zip`; revision A, Y71's, beside it). The schematic as
SVG, the assembly drawings and the board's pictures are in `../../diagrams/`.
