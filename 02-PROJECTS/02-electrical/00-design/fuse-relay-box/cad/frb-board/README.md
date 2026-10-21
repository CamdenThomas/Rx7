# FRB board — the KiCad project

*Rev 2026-10-20 (sheet rev 1.01, placed, routing in work — Y127, Y130: D-727, D-758, D-764 to D-777) · owns: what this KiCad project
is for and what it may claim. The FRB's design is the record: box `FRB`, the housing `DP-FRB` and its 102 cavities,
the fuses and relays with box FRB, `wake_stages`, and the board's inside connections in `node_conductors` (box FRB).
Read `00-design/README.md` first: it is the fence.*

## What it is

The Fuse & Relay Box's one board, right under its face plate at the top of the passenger dash (D-727, D-767). It carries:

- **The plug's leads.** The Deutsch DRB 102-way receptacle and its DRBM-3A flange sit on a bracket inboard of the box
  (D-768). Its wires come in on the box's pigtail, through the flat grommet in the forward wall (D-776), and are
  lap-soldered to pads on the board's underside: `J1`–`J3`, pad n = DP-FRB n (J1 the size-16 cavities, J2 size 12, J3
  size 8), each in the clear band beside the part it serves (`../../data/frb_board_layout.py`). The 2 AWG feed and the
  4 AWG ground come on the same pigtail from the flange's M8 and M10 studs, their M6 lugs bolted from below to two
  Würth REDCUBE press-fit terminals `J4` / `J5` (D-765, D-775).
- **Every fuse that may need changing.** Keystone holders: 3555-2 MAXI for F30, 3557-2 for F17 and F39–F41, 3568 for
  the minis.
- **Every relay.** Song Chuan 871s in Durakool DZ82 sockets.
- **The pop-up coils' switches** `Q1` / `Q2` (D-758): each is on while the CUR's wink line holds its gate low.
- **The old small board's jobs:** the wake strip with its bleed, the A8 wake stage from `wake_stages`, the A15 / A16
  biases and the clutch's 8.2 k.
- **The load-dump backstop** `D1` across the feed.
- **The service point** (D-766):
  - the laptop's USB-C `J7`, a GCT USB4115 standing on the board under the face's circle, with R24 / R25 (D-777);
  - the FE1.1 hub `U4` on its own 5 V `U2`, its ports 1–3 out on DP-FRB 71–82;
  - DP-DIAG's lead `J6`, four lap pads under the board by the grommet (D-777).

The circuit lives in `../../data/frb_board_parts.py`, which reads the record at import and refuses a cavity whose
source has moved. `00-design/tools/frb_board_sch.py` draws the sheet, the symbols and the footprints from it. Edit
those, never the files here.

## What it may claim

That the sheet carries what the record says: every DP-FRB cavity on the net its source names, every fuse and relay
present with its rating (`check.py --board frb-board`), and ERC 0. The footprints come from the makers' drawings read
into 00-CAR:

- the DZ82's holes (SP-8319) with the 871's own terminal map (SP-8337);
- the 3557-2's (SP-8324);
- KiCad's library for the 3568, the 3555-2, the socket and the packages.

**Not yet:**

- the layout, the copper's weight and the board's outline (plans 5–7: Y128–Y130);
- the hub's heat at the dash top;
- the USBLC6 and the R-78E checked against their own sheets.

Nothing is measured or in hand (R11).

## Checking it

    <kicad python> 00-design/tools/frb_board_sch.py pro      the project file
    <kicad python> 00-design/tools/frb_board_sch.py sch      the sheet, the symbols, the footprints
    kicad-cli sch erc frb-board.kicad_sch                     0 violations
    python3 00-design/tools/check.py --board frb-board       the sheet against the record (0 mismatches)
    <kicad python> 00-design/tools/frb_board_pcb.py --place  the placement (frb_board_layout.py); without --place, the copper
                                                              (frb_board_route.py) and DRC with parity - Y130, in work

`<kicad python>` is `/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3`.
The sheet as SVG is `../../diagrams/frb-board.svg`.
