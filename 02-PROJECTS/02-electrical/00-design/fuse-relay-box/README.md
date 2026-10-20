# fuse-relay-box - the Fuse & Relay Box (FRB)

*Rev 2026-10-20 (Y124: D-727; D-689, D-719, D-725, D-730, D-731) · owns: what this folder is, what it may claim, and
what in it is still the old distribution panel's. Read `00-design/README.md` first: it is the fence. The FRB's design is
the record's - box `FRB` (`../../data/boxes.csv`), the fuses and relays with box FRB, and the housings it carries; this
folder draws and tests it.*

## What it is

D-727's box: sealed, at the top of the passenger dash under a flush hatch like an airbag panel, with a fine seam. A
push-push touch latch at the hatch's rear edge pops it up on a spring; it lifts from hinge tabs at the windscreen edge.
Under the hatch are every fuse and relay that may need replacing, plugged into one low-profile board we design, and the
service point: the USB-C socket, its hub, the USB-to-CAN adapter and DP-DIAG. The legend on the hatch's underside is
generated from the record. The back is closed, with one Deutsch DRB plug carrying the main feed, the ground and every
circuit, so the FRB comes out by unplugging it. The PMU-24 and the EMU Black are not in it: they sit behind the
glovebox on their own mounts.

The legs (L1-E1 to L4-R1) and the hard-wired dash bundles are set aside until the harness is drawn whole (D-727); their
housings keep box FRB meanwhile, and the app still draws them from it.

## The plan

| Row | Step |
|---|---|
| Y124 | the record brought to D-727 (this folder renamed from `distribution-panel/`, the box from DIST) |
| Y149 | his measurement of the space under the dash top, with photos - plan 6 waits on it |
| Y125 | the parts, with the makers' drawings and models: the DRB, the board's fuse holders and relay sockets, the latch |
| Y126 | the interfaces as tables: every circuit on the DRB, the board's connections, the legend's table |
| Y127 | the board's schematic, a new KiCad project here |
| Y128 | the electronics on paper, the dash top's heat included |
| Y129 | the packaging: the board's outline under the dash top's curve, the hatch, the DRB's room |
| Y130 | the board laid out, DRC 0 with parity, the fab package |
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
