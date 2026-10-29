# FRB board — the KiCad project

*Rev 2026-10-28 (sheet rev 1.02, laid out and routed, rev B — Y127, Y130, Y188: D-727, D-758, D-764 to D-784, D-815, D-825, D-826) · owns: what this KiCad
project is for and what it may claim. The FRB's design is the record: box `FRB`, the housing `DP-FRB` and its 102 cavities,
the fuses and relays with box FRB, `wake_stages`, and the board's inside connections in `node_conductors` (box FRB).
Read `00-design/README.md` first: it is the fence.*

## What it is

The Fuse & Relay Box's one board, right under its face plate at the top of the passenger dash (D-727, D-767). It carries:

- **The plug's leads.** The Deutsch DRB 102-way receptacle in its DRBF-1A flange sits on a bracket inboard of the box
  (D-768, stud-less since D-801). Its wires come in on the box's pigtail, through the flat grommet in the forward wall (D-776), and are
  lap-soldered to pads on the board's underside: `J1`–`J3`, pad n = DP-FRB n (J1 the size-16 cavities, J2 size 12, J3
  size 8), each by the pin it serves (`../../data/frb_board_layout.py`). A plugged spare has no pad (D-783); a capped
  spare's pad stands alone on a net of its own, for a future circuit (DP-FRB 4, 9, 18, 96 - D-826 §2). The 2 AWG
  feed and the 4 AWG ground come on short leads from the box's own booted posts in the outboard end wall (D-797, D-801),
  their M6 lugs bolted from below to two Würth REDCUBE press-fit terminals `J4` / `J5` (D-765, D-775).
- **The soldered links** `J8` (D-782): 10 AWG wires under the board, lap-soldered, carrying what the copper cannot - the
  always-hot bus from F30's output to a pad inside each of the minis' first two rows, and the feed from J4's stud (a lug
  under the pigtail's) to F30's input and to the blade fuses' strip. Its pads are numbered by net and declared joined
  (KiCad's duplicate pad numbers as jumpers).
- **Every fuse that may need changing.** Keystone holders: 3555-2 MAXI for F30, 3557-2 for F39 / F40, 3568 for
  the 21 minis (F17, F41, F48 and F49 left with the PMU's outputs, D-815).
- **Every relay.** Song Chuan 871s in Durakool DZ82 sockets.
- **The pop-up coils' switches** `Q1` / `Q2` (D-758): each is on while the CUR's wink line holds its gate low.
- **The old small board's jobs:** the wake strip with its bleed, the A8 wake stage from `wake_stages`, the A15 / A16
  biases and the clutch's 8.2 k.
- **The load-dump backstop** `D1` across the feed.
- **The service point** (D-766):
  - the laptop's USB-C `J7`, a GCT USB4115 standing on the board under the face's circle, with R24 / R25 (D-777);
  - the FE1.1 hub `U4` on its own 5 V `U2`, its ports 1–3 out on DP-FRB 71–82;
  - DP-DIAG's lead `J6`, four lap pads under the board by the grommet (D-777).

The board is bought assembled (D-783): the factory fits every part; the wires, DP-DIAG's lead and the links are
lap-soldered afterwards. `J1`–`J3`, `J6` and `J8` are pads alone, kept out of the BOM and the placement file.

The circuit lives in `../../data/frb_board_parts.py`, which reads the record at import and refuses a cavity whose
source has moved. `00-design/tools/frb_board_sch.py` draws the sheet, the symbols and the footprints from it. Edit
those, never the files here.

## What it may claim

That the sheet carries what the record says: every DP-FRB cavity on the net its source names, every fuse and relay
present with its rating (`check.py --board frb-board`), and ERC 0 errors (its four warnings are the capped spares'
one-pin labels). The footprints come from the makers' drawings read
into 00-CAR:

- the DZ82's holes (SP-8319) with the 871's own terminal map (SP-8337);
- the 3557-2's (SP-8324);
- KiCad's library for the 3568, the 3555-2, the socket and the packages.

That the board passes KiCad's DRC with schematic parity (0 violations, 0 unconnected, 0 parity), and that every power
path carries its protecting fuse's current at a 20 C rise by IPC-2221 on 2 oz outer and 1 oz inner copper (D-775): every
power track sampled every millimetre with its layers summed, the feed's and the bus's pours across their cuts
(`frb_board_route.capacity`, `frb_board_pcb.cuts`). How the copper is laid out (D-783):

- **the plan** (`frb_board_layout.power_plan()`): the heavy paths between the second relay row, the blade fuses and
  the minis drawn from the pins, on the top with In1 under it, and the two mini-fed first-row relays' feeds at full
  width in the top lane (Y188);
- **the hand links** (`frb_board_layout.HAND_LINKS`): the two links the router never closes - the wake stage's Q4 to
  R8, and O1's last millimetre from F37's pin up the lane to its lap pad - drawn locked under the board, their corridors
  kept clear of the power pass (Y188);
- **the power router**: the rest of the power routed first and alone, on the outer layers, each class at the width
  it needs;
- **the signals**: routed last, on F, In2 and B, kept off In1 and off the layer under every power track;
- **the pours**: each power net on every layer along its path, the ground everywhere else, stitched by vias.

`fab/` holds the Gerbers and drills (revision B; revision A's zip stays beside them), the BOM and the placement file; `frb-board.step` is the board's model
(out of git, `kicad-cli pcb export step --subst-models`).

**Not yet:** the hub's heat at the dash top; the USBLC6 and the R-78E checked against their own sheets; the REDCUBE's
fitting confirmed with the assembler (pressed, or the solder-in version). Nothing is measured or in hand (R11).

## Checking it

    <kicad python> 00-design/tools/frb_board_sch.py pro      the project file
    <kicad python> 00-design/tools/frb_board_sch.py sch      the sheet, the symbols, the footprints
    kicad-cli sch erc frb-board.kicad_sch                     0 errors (4 warnings: the capped spares' one-pin labels)
    python3 00-design/tools/check.py --board frb-board       the sheet against the record (0 mismatches)
    <kicad python> 00-design/tools/frb_board_pcb.py --place  the placement only (frb_board_layout.py)
    <kicad python> 00-design/tools/frb_board_pcb.py          placed, the plan drawn, the power then the signals routed,
                                                              poured, DRC with parity and the capacity check; copied here
                                                              only when all are clean (about 15 minutes; freerouting's
                                                              log in 00-design/tools/logs)
    <kicad python> 00-design/tools/frb_board_pcb.py --pour   the last route's board poured afresh and checked again
    python3 00-design/tools/fabpack.py frb-board.kicad_pcb   the Gerbers (FAB_REV=B); kicad-cli's pcb export pos and
                                                              sch export bom write the placement file and the BOM

`<kicad python>` is `/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3`.
The sheet as SVG is `../../diagrams/frb-board.svg`.
