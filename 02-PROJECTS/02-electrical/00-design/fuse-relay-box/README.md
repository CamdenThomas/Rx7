# fuse-relay-box - the Fuse & Relay Box (FRB)

*Rev 2026-10-21 (Y124-Y131: D-727, D-764 to D-785; D-689, D-719, D-725, D-730, D-731) · owns: what this folder is, what it may claim, and
what in it is still the old distribution panel's. Read `00-design/README.md` first: it is the fence. The FRB's design is
the record's - box `FRB` (`../../data/boxes.csv`), the fuses and relays with box FRB, and the housings it carries; this
folder draws and tests it.*

## What it is

A sealed box that mounts first at the top of the passenger dash, with the rebuilt dash built over it (D-727, D-767).
Its printed face plate points up through an opening in the dash, under the dash's own cover. Its long side runs across
the car (D-768):

- **The face** (D-778), packed with one 1.4 mm gap between every two openings. Every fuse and relay is pulled by hand
  from above (D-771): the fuse tops stand 5 mm proud and the relays stand up out of it. Each position's code and rating
  is moulded under it, and the full legend, generated from the record, goes on the back of the dash's cover.
  - At the inboard end, a block of 7 x 4 slots: the 21 minis in one boxed grid of three rows, and under them F30's MAXI
    lying across five slots with the laptop's USB-C lying across the last two, on the board with the FE1.1 hub behind it
    (D-766, D-777, D-779).
  - Beside it, the 14 relays turned so their width runs along the box, in two rows of seven.
  - Under the relays, on the seat's side, the four blade fuses F41, F39, F17 and F40 lying in a row, and a plain patch
    over the feed and ground terminals.
  - Which code stands in which cell follows the board (D-781): each blade fuse's output under or between the relays it
    feeds, each minis' feed group together, so every heavy path on the board is short and none crosses another.
  - DP-DIAG left the face (D-777): it hangs on a short lead out of the pigtail beside the USB-to-CAN adapter.
- **The plug** is off the box (D-768). The wires leave through one flat sealed grommet in the forward wall, in line
  with the terminals (D-776, D-778), on a short pigtail that turns inboard along the box to a bracket about 200 mm inboard. The
  bracket carries one Deutsch DRB 102-way in a DRBM-3A flange, whose two studs take the 2 AWG feed and the ground
  (D-765). Inside, the feed and the ground are lugged onto two Würth REDCUBE M6 terminals pressed into the board's
  underside (D-775). The FRB comes out by unplugging the plug and undoing the studs' two cable nuts.
- **The links** (D-782): four runs of 10 AWG wire under the board (the strip's doubled) carry what its copper cannot - the always-hot bus from F30
  to the minis' first two rows, the feed from J4's stud (a lug stacked under the pigtail's) to F30 and to the blade
  fuses' strip.
- **The board is bought assembled** (D-783): the factory fits every part; the pigtail's wires, DP-DIAG's lead and the
  links are lap-soldered under it afterwards. Its fab package is in `cad/frb-board/fab`.
- **The size:** the box is 184 x 79 mm on the face and 35 mm deep behind it, with the relays 29 mm proud of the face
  (Y129, `data/frb_box_params.py`). It is designed without measurements; the dash is made round it.
- **The model** (Y131, D-785): `cad/frb_box.py` under FreeCAD draws it whole to its plug - the board as kicad-cli draws
  it, every part from its KiCad or maker's model with its pins soldered under the board, each pigtail wire from its lap
  pad, the DRBM-3A from TE's DRBF-1A lengthened for its studs with the DRB pair mated in it, the lugs on both ends of the
  studs and the harness drawn on 150 mm - into the app's `boxes/FRB.glb` and its parts; DP-FRB is the box's port.
- **What is not in it:** the PMU-24 and the EMU Black sit near it on their own mounts (D-731).

The legs (L1-E1 to L4-R1) and the hard-wired dash bundles are set aside until the harness is drawn whole (D-727); their
housings keep box FRB meanwhile, and the app still draws them from it.

## The plan

| Row | Step |
|---|---|
| Y124 | the record brought to D-727 (this folder renamed from `distribution-panel/`, the box from DIST) |
| Y149 | his measurement of the space under the dash top - put off (D-767): the dash is made round the box |
| Y125 | the parts, with the makers' drawings and models: the DRB, the board's fuse holders and relay sockets, the latch |
| Y126 | the interfaces as tables: every circuit on the DRB, the board's connections, the legend's table |
| Y127 | the board's schematic, a new KiCad project here |
| Y128 | the electronics on paper, the dash top's heat included |
| Y129 | the envelope from the parts alone: `data/frb_box_params.py` (D-767, turned by D-768, D-769) |
| Y130 | the board laid out, DRC 0 with parity, the fab package - done (D-781 to D-784) |
| Y131 | the realistic 3D model, the hatch, the legend; the PMU-24 and the EMU Black each on its own mount (D-731) |

## What is still the old panel's

- `cad/panel.py` and `data/panel_params.py` draw **Y69's plate** (D-689): two Bussmann RTMR blocks, three sockets, the
  feed stud, the big-fuse bank, the ground bar and the small board, with the PMU-24 and the EMU Black beside it. D-727
  supersedes all of it. It runs under the FRB's name only so the app has a stand-in until plan 8 redraws the box:
  `freecadcmd cad/panel.py` writes `cad/panel.step` (out of git), `data/panel-manifest.json` and the app's
  `boxes/FRB.glb`.
- `diagrams/frb-plan.svg` is the box's plan sheet, rebuilt whole by `rx7.py diagrams` from the record.

## What else is here

- `firmware/pmu_sim/` - the PMU's bench stand-in on a spare Teensy, and `firmware/ladder_decode_test/` - the PMU's ladder
  windows (`00-design/README.md` §3 and the bring-up log). `tests/run.sh` builds them from here.
- `vendor/PMU CAD info/PMU-24.STEP` - ECUMaster's PMU-24 model (00-CAR S-029), the app's `pmu.glb`. The EMU Black's
  model is 03-cad's (`model/library/electrical/ecumaster-emu-black-cad-ecumaster`).

## What it may claim

Nothing under the dash top is measured (R11): the FRB's place in the app is a guess until Y149, and every figure in
`panel_params.py` is an estimate or a vendor's.
