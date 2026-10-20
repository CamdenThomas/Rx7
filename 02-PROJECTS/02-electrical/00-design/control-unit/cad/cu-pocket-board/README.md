# CU USB-C pocket strip - the KiCad project

*Rev 2026-10-19 (sheet and board rev 2.00, work row Y143; D-738, D-740; part P279) · owns: what this KiCad project is
for and how to rebuild it. Read `../../../README.md` first: it is the fence.*

One design, built twice: a 12 x 7 x 1.0 strip tilted 30 degrees behind each USB-C pocket in the Control Unit's face,
carrying only the pocket's socket - a GCT USB4120 vertical USB 2.0 receptacle (00-CAR SP-8274) on its front. Six pads
on its back (1 VBUS, 2 GND, 3 CC1 at one end; 4 CC2, 5 D+, 6 D- at the other) take six 28 AWG wires, about 15 mm, to
the face board's end (its J3 for the driver's pocket, J4 for the passenger's). Everything else is on the face board
(D-738): the data pair's TPD2E2U06, the 24 V VBUS clamp, the cap, the glow LED, and the soldered lead (D-740) - the
stereo's USB-C cable on the driver's side, the PD charger's lead on the passenger's.

Why a strip: D-719's 12 x 20 board, tipped 30 degrees, spans about 19 mm front to back where the face board leaves 10.5
(block 02.32); the strip reaches 12.0 behind the face's front, 2 short of the face board (the 3D model, Y103).

## Rebuild

```sh
python3 00-design/tools/cu_pocket_sch.py                                  # the sheet, from control-unit/data/cu_pocket_board_parts.py
python3 00-design/tools/check.py --board cu-pocket-board                  # each socket line on its pad, CC1 / CC2 apart
.../KiCad.app/.../python3 00-design/tools/cu_pocket_pcb.py                # placed, routed, DRC (0 / 0 / 0 with parity)
```

The socket's shell tabs come within 0.33 of the strip's long edges, so the board's copper-to-edge rule is 0.3.
`fab/cu-pocket-board-revC-gerbers.zip` and `control-unit/data/cu-pocket-board-revC-bom.csv` are its order (two strips
from one panel). The USB4120's land pattern is a PLACEHOLDER from GCT's drawing's figures - confirm on GCT's
recommended layout before ordering (R11).
