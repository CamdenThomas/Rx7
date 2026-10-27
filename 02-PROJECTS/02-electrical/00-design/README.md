# 00-design — drawn and written by hand, outside the record

*Rev 2026-10-15 (D-611: the parts, each holding its own cad, data, diagrams and firmware; every script
in tools/ · D-612: the boxes' part folders, the CAD marked outdated by the overhaul) · owns: the boundary between this folder and the record, what each folder in it is, and the
rules for the drawings and the code. It lives inside `02-electrical`, which owns every part drawn here.*

## Contents

1. The folders · 2. The fence · 3. Version and the bring-up log · 4. The boards · 5. Why a
schematic at all · 6. Checking the sheets against the record · 7. The firmware · 8. Building the
simulator · 9. Building for the Teensy · 10. What the renderer guarantees · 11. The bench
stages · 12. The bench mule · 13. The design in 3D for the app

---

## 1 · The folders (D-496, D-497, D-611)

One folder per part, each holding the same four kinds of thing, and four shared folders. The parts
are the boxes of the record's `boxes` table (D-612): the FRB (the Fuse & Relay Box, D-727), the DU,
the CU (the CUR is a part of the CU and sits inside it), the Power Box (D-787), the jump box and the
Engine Bulkhead (D-824) - and the harness. Paths in this README are from this folder.

> **The boxes are drawn (D-785, D-794, D-801, D-824).** The FRB, the Power Box, the jump box and the Engine Bulkhead are
> drawn by their own scripts on `tools/box_cad.py`; the DU and the CU by their mock-ups. Each part's
> `diagrams/` holds its **plan sheet**, `<box>-plan.svg`, drawn from the record by `rx7.py diagrams`
> (D-613). A drawing older than the record carries an orange OUTDATED banner (`tools/stamp_outdated.py`).
> The plan that perfects them all before anything is bought is D-802 (work Y157-Y183).

```
00-design/
├── control-unit/                 THE CONTROL UNIT (CU)
│   ├── cad/                      cu-carrier (KiCad), cu-face-board (KiCad), cu-assembly (the whole unit, FreeCAD)
│   ├── data/                     the boards' BOMs and fab BOMs, their extracts (*-board.json, *-probe.json),
│   │                             the assembly's and the enclosures' parameter tables (*_params.py)
│   ├── diagrams/                 schematic SVGs, renders, assembly drawings, the assembly's views, the face concept
│   ├── firmware/                 cu
│   └── control-unit-remote/      THE CUR, a part of the CU
│       ├── cad/                  cur-board (KiCad), cur-assembly (FreeCAD)
│       ├── data/                 its BOM, its assembly's parameter table
│       └── diagrams/             its schematic, renders, views, the face concept
├── display-unit/                 THE DISPLAY UNIT (DU)
│   ├── cad/                      du-carrier (KiCad), du-hdmi-bridge (KiCad), du-assembly (FreeCAD)
│   ├── data/                     as the CU's
│   ├── diagrams/                 as the CU's
│   └── firmware/                 du, du_radio, du_sim, tach_simulator
│                                 (Bridgetek's ME817EV datasheet, S-500, was read into the record and deleted, D-661)
├── fuse-relay-box/               THE FUSE & RELAY BOX (box FRB, D-727): a sealed box at the top of the passenger
│   │                             dash, one low-profile board of plug-in fuses and relays with the service point's
│   │                             hub, its power on two booted posts, one DRB plug on a pigtail (D-764, D-797, D-801);
│   │                             the PMU-24 and the EMU Black behind the glovebox. Its own README; plan Y124-Y131
│   ├── cad/                      frb_box.py (the box, on box_cad.py) and frb-board/ (KiCad)
│   ├── data/                     the box's and the board's tables (frb_box_params.py, frb_board_parts.py,
│   │                             frb_board_layout.py), the box's manifest and report
│   ├── diagrams/                 frb-plan.svg, drawn by rx7.py diagrams, and its drawings
│   ├── firmware/                 pmu_sim (the bench stand-in for the PMU), ladder_decode_test
│   └── vendor/                   ECUMaster's PMU-24 STEP (S-029), the one vendor model in git; the manual and
│                                 pinout (S-027, S-028) were read into the record and deleted (D-661)
├── power-box/                    THE POWER BOX round the battery and the amplifier (D-729, D-787): cad (pwr_box.py), data, diagrams - Y133-Y139
├── jump-box/                     THE JUMP BOX on the passenger firewall - two pass-thru studs through a doubler, F18 on a 5191,
│                                 the cap over their bay ends, the APD12 in the cabin (D-824): cad (jmp_box.py), data, diagrams - Y187
├── engine-bulkhead/              THE ENGINE BULKHEAD beside it - the engine leg's DRB 102-way pair through its own hole (box BHD,
│                                 DP-BHD, D-824): cad (bhd_box.py), data, diagrams - Y187
├── harness/
│   ├── cad/connectors/, devices/ what the harness's connectors and devices are drawn from (READMEs; §13)
│   ├── data/                     (reserved)
│   └── diagrams/                 the harness-leg drawings, generated by rx7.py diagrams (D-385)
├── data/                         what the parts share: pin_tables.csv (the vendor pin tables check.py
│                                 holds every symbol to) and the bench order's three cart files
├── diagrams/                     what spans the parts: overhaul-plan.html, the CAD pass's brief (D-612), and
│                                 boxes-plan.svg, the boxes' overview (drawn by rx7.py diagrams, D-613)
├── tools/                        every script (below)
├── tests/                        the host suites and run.sh, which test every part together (tests/README.md)
└── sim/                          the ngspice decks (sim/README.md)
```

**Where a file goes.** A KiCad project or a FreeCAD model, and what is generated from it to be
built (the gerbers and their zip in `cad/<board>/fab/`, STEP, STL, FCStd), is `cad/`. Anything a
tool reads or writes as data - a BOM, a board's extract, a parameter table, a report - is `data/`.
Anything read by eye - SVG, PNG, HTML - is `diagrams/`. No file is in two places: a BOM exported
from a sheet, a fab BOM built from it by `fab_bom.py`, a cart written by `bench_cart.py` each say
in their tool which file they come from.

**The tools** (`tools/`, every one finds a part's files through `parts.py`, where the layout is
written once):

| Script | What it does |
|---|---|
| `parts.py` | the layout: each part's folder, each board's and assembly's files |
| `check.py` | holds every sheet to the record and to `data/pin_tables.csv` (§6) |
| `mockup.py`, `mockup_selftest.py` | build or self-test one unit's mock-up: `freecadcmd tools/mockup.py --pass du-assembly` |
| `du_assembly.py`, `cu_assembly.py`, `cur_assembly.py` | each unit's mock-up geometry, from its `<part>/data/<name>_params.py` |
| `enclosure.py`, `enclosure_lib.py`, `enclosure_extract.py` | a board's enclosure (Y7) from `<part>/data/<board>_enclosure_params.py`; the board extract it reads |
| `du_hdmi_bridge_sch.py` / `_pcb.py`, `cur_board_sch.py` / `_pcb.py` | the two boards drawn by script: the sheet, then the board |
| `fabpack.py`, `assembly.py`, `fab_bom.py`, `bench_cart.py` | a board's fab package, its assembly drawings, its fab BOM against its sheet and the carts, the carts |
| `stamp_outdated.py` | the OUTDATED banner on a CAD drawing the overhaul made stale (D-613); `--clear` takes it off, a re-export drops it |
| `export_glb.py`, `export_glb_fc.py`, `harness_connectors.py`, `harness_devices.py`, `harness_devices_fc.py` | the design in 3D for the app (§13) |

Names (D-611): the DU, CU, CUR and PMU name every folder, project and sketch here; the record's
ids are unchanged (D-496: the module ids ICU and DCU, `icu_channels`, `dcu_channels`, the CAN
senders and the firmware's own identifiers), and only the words a tool prints or a drawing shows
say DU and CU.

## 2 · The fence

**This is not the visual layer.** CLAUDE.md §1 and `rx7.py doc machine` say the tree's only
generated files are the harness-leg drawings and the boxes' plan sheets, and that the visual
layer of the record is the Rx7 app and nothing else. Nothing in the CAD is generated from the
record, nothing in here renders the record, and nothing in the drawings reads a CSV at build time. The CAD is a tool being used to
draw circuit boards, in the same category as the firmware — engineering artefacts for one
component, not a view of the design.

The fence, in full:

- **This folder is not an area.** No `data/_tables.csv`, so `rx7.py` does not see it
  at all: `areas()` cannot find it, `check` never reads it, and nothing here can make the
  record invalid or be made invalid by it. It sits in `02-electrical/`, beside `data/`, and
  never inside it (the CAD moved here 2026-09-23, D-386).
- **The boards live in their parts (D-496, D-497, D-611).** The Control Unit's (`control-unit/cad/`:
  the CU carrier, the face board and the unit's mock-up; the CUR's board and mock-up in
  `control-unit/control-unit-remote/cad/`) and the Display Unit's (`display-unit/cad/`: the DU
  carrier, the HDMI bridge and the unit's mock-up) are drawn under this same fence; `tools/` keeps
  every script and `data/` what the parts share.
- **The record wins, always.** If a schematic and a row disagree, the row is right and the
  drawing is stale. Nothing in `../data/` cites a file in here as evidence.
- **A fact worth keeping is promoted, not linked** — it becomes a row, and the drawing
  becomes an illustration of the row.
- **Who draws (D-453).** Camden ruled on 2026-09-12 that he would draw these himself to learn
  KiCad; D-453 lifts that, and the agent draws, lays out and checks the boards too. They are
  still not a view layer: if one starts to look like it, delete it, don't grow it.
- **The firmware is a source of truth** (R6). `display-unit/firmware/du/cluster_core.h` defines
  the palette, every layout constant, the icon set, unit conversions and sensor-fault rendering
  (D-151…D-158). `display-unit/firmware/du/stats.h` owns the automated trip and lifetime figures
  (D-163). `display-unit/firmware/du/can_map.h` is the machine-readable CAN map. The prose
  documents describe *why*; this code defines *what*. It owns, in code: cluster layout, palette,
  rendering, CAN structs and the automated trip figures.

## 3 · Version and the bring-up log

`ICU_FW_VERSION` in `display-unit/firmware/du/du.ino`, `DCU_FW_VERSION` in
`control-unit/firmware/cu/cu.ino` and `PMU_SIM_VERSION` in `fuse-relay-box/firmware/pmu_sim/pmu_sim.ino`,
printed at boot. Bump it on any behaviour change, log it in `../data/bringup_log.csv`
(`rx7.py add 02-PROJECTS/02-electrical bringup_log …`), tag the commit.

## 4 · The boards

| Project | What | Status |
|---|---|---|
| `control-unit/cad/cu-assembly/` | The Control Unit (D-479, D-480; its box stepping up behind the face, D-604): a parametric FreeCAD mock-up of its insides and its case - face, panel board, DCU carrier, upper connector board, four DT13s in two rows | **OUTDATED by the overhaul (D-612): redrawn at Y70.** **mock-up built, fit check clear, self-test 57 of 57 (2026-10-15)** - one table of numbers (`control-unit/data/cu_assembly_params.py`), built by `tools/mockup.py --pass cu-assembly`, nothing measured (R11); not the print-ready model (F1) |
| `control-unit/control-unit-remote/cad/cur-assembly/` | The Control Unit Remote (D-586, D-602, D-615): the CUR board behind the ruled 43.11 x 32 face in a two-part case - a front shell (faceplate and walls) with a ledge the board rests on, caps with flanges, the encoder's bushing through the face, a rear cover whose posts hold the board and whose grommet takes the pigtail to the inline DRC 24 | **mock-up built, fit check clear, self-test 13 of 13 (Y71, 2026-10-15)** - shell 41.91 x 30.8, 19.6 deep (30.7 with the knob), 7.7 cm3 ASA; one table of numbers (`control-unit/control-unit-remote/data/cur_assembly_params.py`), built by `tools/mockup.py --pass cur-assembly`; nothing measured (R11) |
| `display-unit/cad/du-assembly/` | The ICU as one unit (D-491): a parametric FreeCAD mock-up - the 12.3-inch display behind its bezel, the display plate with the BT817 board and the chain-ii driver boards, the ICU carrier behind (or under) them with the radio's RF window, the page button, DP-ICU-A / -B in the rear plate | **OUTDATED by the overhaul (D-612): redrawn at Y72.** **mock-up built, fit check clear, self-test 34 of 34 (2026-10-15)** - one table of numbers (`display-unit/data/du_assembly_params.py`); 335 x 136.5 face, 206.6 deep with plugs (182.5 carrier below); nothing measured (R11), `C4` / `M-1` the envelope; not the print-ready model (F1) |
| `display-unit/cad/du-carrier/` | The ICU carrier board as a KiCad 10 schematic, plus its Teensy socket footprint | **OUTDATED by the overhaul (D-612): redrawn at Y72.** **provisional board placed, routed, poured and 3D-modelled, DRC clean (F9 / F10, 2026-10-09)** — 110 × 80 mm is `confirm` until `C4` / `F11`; guide step 8 reached, the fit test is `F11`; sheet and board rev 0.04 (`Y42`, 2026-10-13: the two TVS diodes turned to their mark, the tach zener's cathode joined, C1 68 µF 63 V - its README) |
| `display-unit/cad/du-hdmi-bridge/` | The display bridge board (`P119`, Y46, D-550, D-561): a TI TFP410 from the BT817 board's 50-way flat cable (J1 pin k = CN1 pin 51-k, a type-A cable) to an HDMI socket for the panel kit's driver board; 5 V in, AP2112K-3.3; drawn and routed by `tools/du_hdmi_bridge_sch.py` / `tools/du_hdmi_bridge_pcb.py` (freerouting) | **rev 0.01, 62 x 46 mm two layers, ERC 0, DRC 0 / 0 / 0** - its place in the unit and its 5 V source not drawn, confirm; ordered at Y48 |
| `control-unit/cad/cu-carrier/` | The DCU carrier (`H-002`) | **OUTDATED by the overhaul (D-612): redrawn at Y70.** **provisional board placed, routed, poured and 3D-modelled, DRC clean (Y5, 2026-10-09)** — every pin in `dcu_channels.teensy_pin`, the slow lines on a TCA9539-Q1; 180 × 80 mm is `confirm` until `V-102` and luxury `W-332`; `Y11` (2026-10-09) drew the open blocks' worst case DNP: a second expander, the A/C clutch stage and pressure ADC, the radar alert input, the third comfort ground; rev 0.04 carried the 26-way ribbon header (D-458): `Y12` (2026-10-11) re-laid the top-left block for it, H1 now at (4, 15); sheet and board rev 0.05 (`Y42`, 2026-10-13: Q3 on a SOT-23's real pins, the four TVS diodes turned to their mark, C1 / C8 / C29 68 µF 63 V - its README) |
| `control-unit/cad/cu-face-board/` | The Control Unit's face board (`H-008`, D-492; the face itself D-602): the centre encoder with push, the screen's header, four keys and two window switches on a 4 × 3 matrix, two seat encoders, the IS31FL3236A with 24 LEDs, the 26-way ribbon `J1` and the left plate's 2 × 6 header `J3` | **OUTDATED by the overhaul (D-612): redrawn at Y70.** **rev 0.04 provisional board drawn, routed and poured to D-492 (Y20, 2026-10-13)** — ERC 0, DRC 0 / 0 / 0 parity, `check.py --board cu-face-board` 0 mismatches; 180 × 84.76 from the mock-up, `confirm` until `V-113`; the window switches drawn DPDT (the record's DRV up / down share no row or column) and the screen's supply left to `JP1`, both in its README; no processor (D-355), ordered with the DCU's (D-459) |
| `99-ARCHIVE/2026-10-15_upper-board/` | The upper connector board (`P195`), dropped by D-582 when the CU took one header | **archived 2026-10-15 (D-611)** - its sheet, board and fab package kept there as they were |
| `control-unit/control-unit-remote/cad/cur-board/` | The CUR board (`P198`, D-597, D-602, D-604, D-615): 38.11 x 27.0, four layers (In1 GND, In2 +5V_PNL planes), every switch on its cap's centre - the hazard, both winks, the hatch and fuel-door keys, a 4-way mirror switch, a 9 mm encoder; an IS31FL3218 (0x54) and a PCA9555 (0x20) on its AP2112K; the pigtail's nine pads, DP-CUR pin for pin; drawn whole by `tools/cur_board_sch.py` / `_pcb.py` | **rev 1.00 (Y71, 2026-10-15)** - ERC 0, DRC 0 / 0 unconnected / 0 parity, `check.py --board cur-board` 26 checks 0 mismatches; fab package (16 files) in `cad/cur-board/fab/`; every part a class with a placeholder footprint, `confirm` (R11) |
| `tools/enclosure.py`, `tools/enclosure_lib.py`, `tools/enclosure_extract.py` | The three boards' enclosures (cu-carrier, cu-face-board, du-carrier) as parametric FreeCAD builds: `enclosure_extract.py <board>` writes `<part>/data/<board>-board.json` from the board, `freecadcmd tools/enclosure.py --pass <board>` builds base, DT13 plate and lid (ASA, TE 114-151046 cut-outs, lid gasket groove) from `<part>/data/<board>_enclosure_params.py` into `cad/<board>/enclosure/`, caches `<board>-probe.json`, and fit-checks them against the board STEP; rc 0 = clear | **OUTDATED by the overhaul (D-612): redrawn at Y69 to Y72.** **built on the provisional outlines, fit check clean (Y7, 2026-10-09)** — envelopes `C4` / `V-102` / `V-113` are parameters, `confirm`; STEP / STL outputs are generated and ignored; rebuilt at `F11`, printed at `F1` (CK27) |

**Layout is in, as of 2026-09-21 (D-361).** Camden asked for the full PCB and 3D guide for both
boards, which lifts `display-unit/cad/du-carrier/README.md`'s old "schematic yes, PCB not yet"
(ICU layout was already his step `F2`). Board layout and the 3D model are part of the CAD's job
now. **Ordering boards is still his, and still money** (`F2` for the ICU, `F5` for the DCU), and
nothing in here orders anything. Both boards are this build's (D-374): their specs are
`../data/icu_channels.csv` and `../data/dcu_channels.csv`. Only the loads the DCU drives are the
luxury package's.

## 5 · Why a schematic at all

The analog front end is currently only describable in prose. `icu_channels.csv` row IC01
carries, in its stage column, *"100 Ω 1 W pull-up from the carrier's 5 V behind jumper J1
(fitted) → node → 15 kΩ / 10 kΩ divider (×0.4, 5 V → 2.0 V) → 100 nF → BAT54S to 3V3 /
GND"*. That is precise, complete, and unreviewable — nobody can read that sentence and see
that a clamp is on the wrong side of a resistor. Drawn, it is one glance.

That is the whole argument, and it is narrow. It does not extend to the harness: wire
gauge, colour, bundles, cavities and cut lengths are the record's job and KiCad has no
model for any of them.

And it earned that on the first attempt, which belongs here where the argument is made: drawing
IC01 turned up that **every BAT54S clamp on the board was the wrong way round** - anode to +3V3 and
cathode to ground. The sentence above is silent on direction and reads perfectly either way round.
The picture is not.

## 6 · Checking the sheets against the record (`tools/check.py`, Y3)

`python3 tools/check.py` (from this folder, or from anywhere; `-v` for every pass and the walk it took, `--board du-carrier|cu-carrier|cu-face-board|cur-board`, `--netlists DIR` to reuse exports) runs `kicad-cli sch export netlist` on each sheet, one at a time, and holds the drawing to the record: every pin in `icu_channels.teensy_pin` and `dcu_channels.teensy_pin` on its socket pad and named net, reaching the part the record says (the XIAO's TX, the transceiver's STB, the expander's ports); every `at_the_drop` cavity wired on the board-edge connector and walked through the board to that channel's processor pin; the ribbon against `panel_ribbon` on both boards, with the keys, encoders and thumbstick pins that hang off each conductor and the matrix diodes' direction; `CONVENTIONS.md` §5 (the rails never meet, every BAT54S the right way round); and each functional-block symbol's pin numbers against the vendor pin tables in `data/pin_tables.csv` (part, package, pin, name, source URL and page). On the upper connector board (archived 2026-10-15), which had no processor, every cavity of `DP-DCU-D` and `DP-DCU-E` is held to its `state` (wired, or bare behind a plug), to a net of its own, and to what its `src_note` names: the header for the carrier's J6-J8 / J5 / J3 lead pin for pin, or the `panel_ribbon` line, named as that line. It prints one `board:ref:pin expected X got Y` line per disagreement and a summary line per board; exit 0 clean, 1 any mismatch, 3 kicad-cli missing or a sheet unreadable. `tests/run.sh` runs it after the can_map check, so a schematic that disagrees with the record fails the test suite (skipped with a notice when kicad-cli is absent). The record wins: a mismatch is fixed on the sheet, or in `data/pin_tables.csv` from the datasheet, never by editing the check to pass.

**Transistors and diodes are held to a pin table too (Y42, 2026-10-13).** Pricing the bench order turned up three of one kind on the two carriers, each found by hand: the DCU's Q3 drawn gate / drain / source on a SOT-23 (every SOT-23 FET is gate, source, drain), the ICU's zener D20 with its cathode on the package's unused pin, and six one-way TVS diodes drawn with two anodes, the footprint's cathode mark on ground. So a `Q` is checked against `pin_tables.csv` as a `U` is, with a note if it has no table, and a `D` is checked when a table names its value (the one-way TVS: pin 1 the cathode, the end KiCad's footprint marks). Run on the sheets as they were, it refuses all three (the old Q3 only once its part is named). Counts with it, 2026-10-15: du-carrier 105, cu-carrier 172, cu-face-board 79, cur-board 31.

The left plate's wink check (`check_winks`, Y22, D-499 / D-504) is read from the record too: `J2`'s pins against the `L3-S1` cavities that land on J2 (each wink's NC and common on the pin the row names), the commons off the plate's GND and every J1 net, and one resistor from each switch's NO to J2 pin 3 at the value cavity 11's text gives. No number is typed in it; swapped pins and a wrong value were each refused when tried.

First run, 2026-10-09: every record pin on every sheet matched. The 106 mismatches it reports are all pin-table ones on the DCU - U5-U8 BTS3011TE, U9 BTT6050, U10 BTT6200 and U11 DRV8962 still carry functional-block pin numbers (Y5 redraws them on their real packages) - and the ICU's U8 XIAO, whose symbol has EN and BOOT pins the module does not expose as castellations (IC24).

## 7 · The firmware

```
00-design/
├── display-unit/firmware/       THE DISPLAY UNIT (DU, the ICU - D-496)
│   ├── icu/                     THE REAL FIRMWARE
│   │   ├── cluster_core.h       renderer — portable C++, no Arduino headers. OWNS the cluster layout
│   │   ├── stats.h              trip and lifetime accumulators. Volatile-only until Stage 6 (D-162)
│   │   ├── can_map.h            shared CAN structs — THE MASTER COPY; every node's copy is checked against it
│   │   ├── bt817.h              the BT817 display driver (the only display-dependent code)
│   │   ├── radio_link.h         the line protocol from the radio co-processor, 0x220 / 0x221 (F-015)
│   │   ├── log_link.h           the log link's UART frames (log_link LL03-LL14): AA 55 · len · type · payload ·
│   │   │                        CRC-16, beside the $ lines; CRC-32; the phone's six opcodes (D-494, BT3)
│   │   ├── log_store.h          the card (D-493): /RX7/<seq>/ summary · thin · full · pulled.flg, the 1 Hz
│   │   │                        record of log_channels (137 bytes), and the Teensy's side of a pull - list,
│   │   │                        stream under CREDIT, END with the CRC, pulled only on a matching ACK
│   │   └── du.ino              Teensy host. ICU_FW_VERSION lives here. Serial2 at 921600, the SD card
│   │
│   ├── du_radio/               THE RADIO CO-PROCESSOR (XIAO ESP32C3, P116): the Ionic BMS over BLE → one line per
│   │   └── du_radio.ino        second to the Teensy (F-015), and the log link's BLE peripheral "RX7-ICU" - bonded
│   │                            phones only, passkey on the cluster, requests forwarded as frames (BT3).
│   │                            Compiled for its target by tests/run.sh since Y8
│   │
│   ├── du_sim/                 DESKTOP PREVIEW — runs the real firmware, not a mock
│   │   ├── sim_sdl.cpp          SDL2 host (Linux, Mac)
│   │   ├── render_pages.cpp     every cluster page to PNG, headless (render.sh, X-007)
│   │   └── build.sh             builds ./sim (the binary itself is not versioned)
│   │
│   └── tach_simulator/          Stage 5 bench rig (passed) — RPM capture, one jumper. Still the fastest RPM source
│
├── control-unit/firmware/       THE CONTROL UNIT (CU, the DCU - D-496)
│   └── dcu/                     THE DCU (D-374)
│       ├── climate.h            HVAC servos, comfort channels, seat interlock, climate memory
│       ├── panel.h              key matrix, 0x400, wake, release select, knobs, windows, mirrors (F-017).
│       │                        A release only with the car stopped - 0x200's road speed 0 in a frame
│       │                        no older than TMO_ICU_SENSORS, or, with no speed to see, the key OFF
│       │                        on a live PMU (D-484) - and the select dropped 1.5 s after it is
│       │                        raised, key held or not (D-465). F-018 (D-492): the 4 x 3 matrix, the
│       │                        centre knob's modes, the mirror-defog key, the mirror select, the seat knobs
│       ├── lights.h             the panel's (0x3C) and the left plate's (0x54) LED drivers: rules, channel map
│       ├── screen.h             the screen's four pages as content - no display driver yet (P201)
│       ├── pins.h               the pin map - dcu_channels.teensy_pin, every edge pin and expander port (D-452)
│       ├── tca9539.h            the TCA9539-Q1 on Wire: the DRV8962, DEN / DSEL, CAN STB held low, the fault clear
│       ├── can_map.h            a copy of icu/can_map.h - never edited here
│       └── cu.ino              Teensy host on the H-002 pin map. DCU_FW_VERSION lives here
│
├── fuse-relay-box/firmware/     THE PMU's BENCH SIDE (D-497; the folder was pmu/ until D-689, distribution-panel/ until D-727)
│   ├── pmu_sim/                 PMU SIMULATOR — the spare Teensy
│   │   ├── pmu_sim.ino          CAN TX + serial console + scripted drive cycle
│   │   ├── can_map.h            a copy of icu/can_map.h - never edited here (run.sh refuses drift)
│   │   ├── vehicle_model.h      a 1982 RX-7 that behaves like one, its outputs on the PMU's rules: the 3 s
│   │   │                        prime and the oil gate (open sender = zero pressure, D-461), the 10 s shed
│   │   │                        with 0.5 V hysteresis and the ICU / dash lamps kept while running (D-463,
│   │   │                        D-476), O20 the dimmed illumination (D-462), the hazards past the 30 min (D-464)
│   │   └── channels.h           hand-synced to 02-PROJECTS/02-electrical/data/pins.csv — the v2 generator (D-311) is archived; see work F-013
│   └── ladder_decode_test/      Stage 4 bench rig (passed) — ladder windows and fault bands
│
└── tests/                       REGRESSION SUITES and run.sh — see tests/README.md
    (can_map_test, can_loopback_test and cluster_render_test moved to
     99-ARCHIVE/2026-09-26_firmware-superseded-sketches/ on 2026-09-26)
```

**`can_map.h` has two copies** (`display-unit/firmware/du/`, `control-unit/firmware/cu/`) because
the Arduino IDE needs the header beside each sketch. **`icu/can_map.h` is the master.** When it
changes, copy it over `dcu/`. `tests/run.sh` refuses to run the suites while the two differ (plan
P49, 2026-09-26).

**The log link (D-478, D-493, D-494, BT3).** One wire, Teensy Serial2 ↔ C3 Serial1 at 921600,
carries the `$BAT` / `$CELLS` lines and the binary frames of `log_link.h` (a frame starts `0xAA`,
a line `$`). The phone writes one characteristic; the C3 checks the opcode (six of them) and
forwards it as a frame; the Teensy answers from the card (`log_store.h`) and streams `DATA`
only as far as the C3's `CREDIT`. A tier is marked pulled in `pulled.flg` only on an `ACK`
whose CRC-32 matches, and nothing is deleted on the app's word. Nothing over the link reaches
an output, a setting or the flash; `SET_TIME` (unset, or off by more than 2 s) is the one write.
Four frame types (`PAIRING 0x21`, `START 0x85`, `PAIR 0x86`, `UNBOND 0x87`) and `err 7` are
added beside the record's, and named in `log_link.h`'s header. Unproven until BT4: the C3 as
scanner, BMS client and peripheral at once, the rate, and a bonded phone's private address
through the whitelist.

**The DCU's pins are `pins.h`, and `pins.h` is `dcu_channels.teensy_pin`** (D-452). All 42 edge
pins are used, none of the bottom pads. The slow lines go through a TCA9539-Q1 at 0x74 on Wire
(SDA 18, SCL 19, INT 12, RESET 13): the DRV8962's IN1–3, EN1–4 and nSLEEP, its nFAULT, the
PROFETs' DEN / DSEL, the transceiver's STB and the buck's power-good. STB is written low at boot,
before CAN2 starts, and no output word can raise it. The expander's RESET is the boot path and
also the DRV8962's latched over-current clear: every port turns input, nSLEEP falls on its
pull-down, and the driver wakes clean. A clear needs the stick let go and a 1 s rest, three per key
cycle. `test_dcu` sections 14–17 hold the map, the ports, the reset and STB. A pin moved in the
record is moved in `pins.h` and in the test, and `tools/check.py` holds the sheet to the same row.

**`sim_sdl.cpp` includes `../du/cluster_core.h` directly** — one source of
truth, no second copy to drift. **`channels.h` is not generated any more:** the v2 build that rendered it from the electrical pin table (D-311) is archived, so a pin row changed in `02-PROJECTS/02-electrical/data/pins.csv` is copied into `channels.h` by hand (work F-013).

## 8 · Building the simulator

You need `g++` and the SDL2 headers, installed once:

```
sudo dnf install gcc-c++ SDL2-devel          # Fedora
xcode-select --install && brew install sdl2  # Mac
```

Then, from the tree:

```
cd 02-PROJECTS/02-electrical/00-design/display-unit/firmware/du_sim
./build.sh           # or: g++ sim_sdl.cpp -o sim -std=c++17 -O2 $(sdl2-config --cflags --libs)
./sim
```

`sim_sdl.cpp` replaced the Win32 host (`sim_win32.cpp`) on 2026-09-22, when the project
moved to Fedora (it builds on the Mac too, D-454). It is the same program key for key, and the Win32 original
is in git history.

### Simulator controls

| Key | |
|---|---|
| `Q` `A` | rpm |
| `W` `S` | speed |
| `E` `D` | water temp |
| `R` `F` | oil pressure |
| `T` `G` | oil temp |
| `Y` `H` | fuel |
| `U` `J` | volts |
| arrows | G meter, springs back to centre |
| `N` `M` | heading |
| `I` `K` | pitch |
| `1`–`5` | warning lamps |
| `Z X C V` | cycle sensor fault state — water, oil press, fuel, rpm |
| `SPACE` | sweep the tach |
| `L` | background grid |
| `P` | next page |
| `+` `-` | window scale, 1× to 3× |
| `ESC` | quit |

The console prints dirty-pixel cost and trip statistics once a second.

## 9 · Building for the Teensy

Run the suites first (`tests/README.md`). Open `display-unit/firmware/du/du.ino` in the Arduino
IDE. Board: Teensy 4.1, CPU 600 MHz.
Library: **ACAN_T4**, not FlexCAN_T4 — only ACAN_T4 exposes loopback cleanly.

On Linux the upload needs PJRC's udev rule once, or the Teensy loader cannot see the
board (see pjrc.com/teensy/td_download.html for the current file); on the Mac nothing is
needed beyond Teensyduino or the `arduino-cli` Teensy core:

```
sudo curl -o /etc/udev/rules.d/00-teensy.rules https://www.pjrc.com/teensy/00-teensy.rules
sudo udevadm control --reload-rules && sudo udevadm trigger
```

**Do not put the simulator sources in the sketch folder** — the Arduino IDE
compiles every `.cpp` it finds there and will try to build the SDL host for
ARM.

`pushDirtyTiles()` in `du.ino` is **the only display-dependent function in
the project.** It calls `display.pushDirty` (bt817.h), finished against the BT817 eval board on the bench (work F3 and F-008; D-314 → D-374).

## 10 · What the renderer guarantees

**Compose freely, transmit sparingly.** The 614 KB framebuffer lives in the
8 MB PSRAM (D-170 / D-193); only changed 16 × 16 tiles go over QSPI to the
BT817 (D-168). A full-screen push is ~100 ms — fine as a page transition,
fatal inside a 30 fps loop.

**Never call anything that clears the whole screen in a redraw path.** That
single discipline is what makes the design work.

**Every widget diffs its own state.** A digit redraws only the segments that
changed; a bar redraws only the segments that lit or unlit; an unchanged
element costs zero pixels.

**A missing sensor never renders as a real zero** (D-153). Open, short, stale
and out-of-range each have their own look.

## 11 · The bench stages (superseded sketches)

`can_map_test`, `can_loopback_test`, `ladder_decode_test` and `tach_simulator`
were the Stage 2–5 bring-up steps. **All passed.** The full ICU firmware has
absorbed their function. `ladder_decode_test` (Stage 4, `fuse-relay-box/firmware/`, the PMU's ladder windows)
and `tach_simulator` (Stage 5, `display-unit/firmware/`, the display unit's RPM input) are kept
because each is a working, isolated test rig — the tach simulator in particular is still the
fastest way to feed an RPM signal to a board with one jumper wire.

`cluster_render_test` is the first renderer, written against a counting mock
canvas before `cluster_core.h` existed. It is superseded and not maintained;
it stays only as the record of how the pixel budget was first measured.

## 12 · The bench mule — what three Teensys buy you

With the PMU simulator, the ICU can be developed and demonstrated
**completely without the car**:

```
   [Teensy 1: ICU]  <--- CAN2 ---  [Teensy 2: pmu_sim]
        |  ^                        fuel, volts, key state,
        |  |                        24 channels, faults
        |  +--- pulse in ---------  [Teensy 3: tach_simulator]
        |                           RPM, and VSS on a second channel
        |
        +--- analog in ---------->  potentiometer
                                    stands in for a sender
```

**The DCU on this bench refuses every hatch and fuel-door release with the key on** (D-465): it
needs a fresh 0x200 reading 0 km/h, and nothing sends 0x200 yet - not `du.ino`, not `pmu_sim`.
With `pmu_sim` reporting the key OFF it allows them (D-484), which is the key-off case, not a
stand-in for the speed.

**What that covers:** the CAN receive path, message dispatch, timeout and
blanking, the diagnostics page, `stats.h` accumulation, the RPM capture path,
ladder decode, and the whole rendering layer. Needs two SN65HVD230 modules
with their headers soldered, a twisted pair and 120 Ω × 2 — the S0 lines of
`../data/parts.csv` (the 120 Ω are electrical P070's spares).

**What it does not cover — and this is the important limit:** the ICU's
critical gauges are on **its own analog inputs, not CAN** (D-083). The PMU
simulator exercises only the four things that genuinely come from the PMU:
battery voltage, key state and channel telemetry — fuel level is the ICU's
own input since electrical D-249 / D-306. Pull the PMU sim's power and watch:
volts should blank, everything else should carry on. **If the whole cluster goes blank, the failure isolation D-083
promises is not actually there.**

**It is not the PMU.** ECUMaster fixes the real message structure, and
`V-065` still has to happen. **The amp numbers are estimates** — 19 of 22
outputs at the last count; the simulator prints the number at boot.

## 13 · The design in 3D for the app (`tools/export_glb.py`, D-505, Y23)

> **The boxes (D-785, D-794, D-801, D-824).** The FRB, the Power Box, the jump box and the Engine Bulkhead are each drawn by its own
> script on `tools/box_cad.py` - `fuse-relay-box/cad/frb_box.py`, `power-box/cad/pwr_box.py`,
> `jump-box/cad/jmp_box.py` and `engine-bulkhead/cad/bhd_box.py` - each from the parameter table in its part's `data/` (every figure with how
> it is known; all confirm, nothing measured). A script writes the STEP beside itself (git-ignored,
> rebuilt by running it under `freecadcmd`), a report and a manifest entry in `data/`, and the app's
> `boxes/<BOX>.glb` with one glb per part; `tools/harness_boxes.py` gathers the four entries into
> `boxes/manifest.json` (`--draw` runs the scripts first) and builds the EMU Black's stand-in - a box
> with no drawing is an error, the mock-up layout went at Y159. The Display Unit and the Control Unit
> are their FreeCAD mock-ups (`tools/mockup.py`).

The app's Design page (02-APP M3D1) shows this folder in 3D: every unit, every board, the PMU and
one labelled line per housing. It draws nothing itself; one command exports what is drawn here:

```
python3 02-PROJECTS/02-electrical/00-design/tools/export_glb.py               build all (about 1 min)
python3 02-PROJECTS/02-electrical/00-design/tools/export_glb.py --only panel   one asset, then scene.json
python3 02-PROJECTS/02-electrical/00-design/tools/export_glb.py --only scene   scene.json alone, from the record
python3 02-PROJECTS/02-electrical/00-design/tools/export_glb.py --check        are the assets current?
python3 02-PROJECTS/02-electrical/00-design/tools/export_glb.py --selftest     hold scene.json to the contract
```

From the tree's root (`--out DIR` for elsewhere; on the Mac, `env DEVELOPER_DIR=...` as every
python3 call). Exit 0 built / current; 1 a source is inconsistent (a mock-up refuses its
parameters, a board the scene names has no glb, a stale asset under `--check`, a scene that
breaks the contract); 2 under `--check`, assets not built on this machine; 3 a usage error or a
tool crash. It needs `kicad-cli` (KiCad 10) and `freecadcmd` (FreeCAD 1.1); `KICAD_CLI`,
`FREECADCMD` and `KICAD10_3DMODEL_DIR` override where it looks. `RX7_MODELS` is set for it.

**What it writes**, into `02-APP/app/public/design/02-electrical/`:

| File | From | How |
|---|---|---|
| `cu-carrier.glb`, `cu-face-board.glb`, `cur-board.glb`, `du-carrier.glb` | each board's `.kicad_pcb` | `kicad-cli pcb export glb --subst-models` with tracks, pads, zones, silkscreen and soldermask; two nodes, `pcb:board` and `pcb:parts`. DNP parts are drawn (the worst case the mock-ups check). Copper and mask edges under 0.1 mm tall are dropped: invisible, and half the copper's vertices |
| `control-unit.glb`, `display-unit.glb` | the mock-ups, `cu-assembly` and `du-assembly` | `export_glb_fc.py` calls the mock-up's own library `tools/<assembly>.py` (derive, validate, build_insides, build_case - what `tools/mockup.py` calls), so the geometry is the mock-up's and no number is typed twice. One node per solid: `case:<part>` and `inside:<name>`. The solids a board's glb stands for (the carrier and the face board) and the keep-outs are left out |
| `pmu.glb` | `fuse-relay-box/vendor/PMU CAD info/PMU-24.STEP` | read by FreeCAD, each face coloured as the STEP colours it, meshed at 0.03 mm and 0.15 rad (`PMU_LINEAR`, `PMU_ANGULAR`); one node per vendor part, `part:<label>` |
| `scene.json` | the record and the assets | every part, place, connector and link (below) |

Every glb is in **millimetres, z up, in the part's own frame** - not glTF's metres and y up - so
the viewer hangs each file under a node at its `place` and nothing else; `frame.glb` in the scene
says so. The meshes are re-packed: one primitive per material per 65535 vertices, float
positions, 8-bit normals (`KHR_mesh_quantization`, which three.js reads without a decoder).
three.js strips `:` and spaces from node names (`case:lid` becomes `caselid`); the name as
written is in `object.userData.name`.

**The sizes and git.** 47.6 MB the set (2026-10-13, scene version 2): cu-carrier 13.46 MB,
du-carrier 9.21, devices 8.30 (48 files), panel 3.95, pmu 3.55, connectors 3.33 (18 files),
cur-board 1.98, control-unit 0.41, display-unit 0.38, cur 0.26, scene.json
0.34. Over the 20 MB D-505 allowed in git, so the `.glb` files are ignored and rebuilt
with the first command above on each machine before the app is built; `scene.json` is committed.
A board's 3D model that this machine's KiCad library lacks is listed in `missing`, not a failure
(on the Mac: U1 and U11 on the DCU carrier, U2 on the panel, U1 on the ICU carrier).

**scene.json, version 1** (the contract M3D1 is built against; only add fields, never change one):

- `parts[]`: `id` (kebab-case), `name` (the record's words), `kind` (`unit`, `pcb`, `module`, or
  `node` - a place with no model, such as a leg's far end), `glb` (relative, null for a node),
  `bytes`, `parent` (a board inside a unit names it), `place` (x y z mm, rx ry rz degrees, three.js
  Euler XYZ; the car's frame, D-418, for a top-level part, the parent's frame for a child),
  `place_from` (`mock-up report`, `00-CAR zones <id>`, `00-CAR parts <id>`, `02-electrical
  parts <id>` / `02-electrical modules <id>` - his Save place, that row's `place`, D-520 - or
  `provisional`),
  `confirm`, `size_mm` (the glb's box, measured), `origin` (where the glb's origin sits),
  `connectors[]` (`code`, `at` in the part's frame, `face`, `note`), `children`, `source`, `nodes`
  (the named node groups). Added: `place_note`, saying what a provisional place stands for.
- `links[]`: one per housing - `id` and `code` (the housing's code), `from` / `to` (`part`,
  `connector`), `label` (code, family, ways), `ways`, `carries` (the cavities' circuits in cavity
  order), `confirm`.
- `missing[]`: what has no model and why. `notes[]`: what the viewer should say plainly.
- Added: `frame.glb`, `frame.rotation`, `assets` (each asset's build facts and source stamp, what
  `--only` and `--check` read) and `record_stamp`.

**Where things are, and what is judgement.** The children's places come from the mock-up's own
derive(): the carriers by the move the mock-up gives their STEP (a half turn for the DCU's), the
left plate on the CUR's plate block (stood up, top side to the cabin). Since D-582 the upper
board is gone, the DCU carrier's glb leaves out its J1 / J2 / J9 (`BOARD_HIDE`: the Control
Unit's one CMC 48 header is the mock-up's block until Y54 redraws the board) and the panel board
as drawn (84.76 tall) is not placed - the mock-up's block cut to the single-DIN face stands for it
until Y55 (`standing_in`, listed in `missing`). Nothing in the record places the units, the PMU or the dash post (00-CAR parts has no
`model_at_mm` for any of them; D-416), so `TOP` in the script puts each inside 00-CAR's `dash`
zone box by fractions - the centre stack, the binnacle, the dash node, left of the wheel - and
`WHERE` puts each housing's far end inside its zone (one line each). All of those are
`provisional` and `confirm` until the dash is measured (C4, V-102, V-113). The links: a housing on
a unit's rear wall runs to the PMU, which stands for the dash node (modules PMU), unless
`FAR_END` says otherwise (DP-CUR to the Control Unit's DP-DCU, D-521 / D-582); a
housing at the dash post runs from the PMU to its leg's far end; any other receptacle runs from
the PMU to its `where`. The post's receptacles are not modelled; their links start spread along
the PMU's socket face.

**scene.json, version 2** (D-514, Y26; the contract M3D2 is built against). Version 1 stands
whole - every field above, the links unchanged - and version 2 only adds:

- `parts[]` of `kind: "connector"`, two per housings row: `id` `<housing>:plug` or
  `<housing>:receptacle`, `name` (`L3-S1 plug · DT06-12S`), `family` (the variant:
  `housings.leg_side` for the plug, `box_side` for the receptacle), `half`, `housing`, `leg` (the
  housings.leg text), `glb` (`connectors/<variant>.glb`, from connectors/manifest.json), `bytes`,
  `parent` (the unit for a unit's receptacles, else null), `place`, `place_from`, `confirm`
  (always true), `place_note`, `size_mm` (the manifest's), `origin` (`mating face centre; mate
  along +Y; wires along -Y`), `mate` (the other half's id), `cavities[]` (`cav`, `circuit`, `awg`,
  `colour`, `state`, from the cavities table in cavity order, on both halves), `source`. A plug
  shares its receptacle's place turned half a turn about z, so the two faces meet.
- `parts[]` of `kind: "module"` for every device and common part in devices/manifest.json, one
  per piece (`count`, and each place in `also`): `id` `dev-<key>[-n]`, `device` (the manifest's
  key, DVxx or Pxxx), `node` (the node it sits at), `glb`, `standin`, `cad`, the rest as any part.
- three more nodes: `cargo-bin-passenger` (the Power Box, D-449, D-787), `door-driver`,
  `door-passenger`.
- `legs[]`: `id` (`L1`-`L4`, `Audio`), `name`, `path[]` (x y z, car frame, from the dash post
  outward: the trunk's main run), `branches[]` (`kind` `trunk` - a sub-trunk, `to` empty - or
  `breakout` - `to` the part it ends on: a housing's plug, a device, a door's node; `path[]`
  starting on a point of the main path or of an earlier branch; `radius_mm`, `conductors`,
  `housing`), `runs[]` (the trunk, main and subs, cut into pieces of one thickness: `path[]`,
  `radius_mm`, `conductors`), `radius_mm` (at the root), `conductors`, `housings[]`, `routes[]`
  (the routes rows whose `leg` is the leg's; `Sill` is L4's), `wrap`, `place_from:
  "provisional"`, `confirm: true`, `note`. The app draws `runs` and the breakouts, taped; a scene
  with legs draws no straight links (D-583).
- `unplaced[]` (`device`, `why`): a manifest entry not placed, and why (count 0, or drawn inside
  a board's or a unit's glb). `manifests` (the two manifests' paths).

Where version 2 puts things, all judgement and all `confirm`: a unit's receptacles at its
mock-up's cut-outs, at the receptacle's tip, `+Y` out of the rear face; the dash post's
receptacles (every housing whose `where` is Dash post) as a cluster left of the PMU, a row per
leg, L1 at the top, `CLUSTER_GAP` 20 mm apart, facing the cabin; every other housing's pair, and
a device with a `SPOTS` row where it is fitted (judgement, D-583) and a housing named in such a
device's `devices.plug` beside it; every other housing's pair and device on a shelf centred on its
node (`NODE_GAP` 5 mm, devices `DEVICE_GAP` 10 mm, rows wrapping at `ROW_WRAP` 600 mm, kept
inside the cabin's width); the dash node's parts on a shelf right of the PMU. **The harness is
drawn as it will be built (D-583):** each leg's trunk follows `TRUNKS` - the firewall's grommets,
the dash rail behind the dash, down the centre stack to the tunnel's sides, the sills, the inner
wing and the radiator support, up the C-pillar to the hinge loop - every run squared to the car's
axes (down first and then along, or along first and up last, so it lies on the lower surface);
each housing and device its leg feeds gets a breakout from the trunk point nearest it, squared the
same way and taken up the side wall where it climbs far behind the dash (`WALL_X`, `WALL_RISE`),
bent round `BREAKOUT_BEND`. A housing's leg is its cavities' route's, else its device's, else its
`leg`; a unit's plug is L3's. Each piece's thickness is from the wired conductors (LIVE or CAPPED,
a door's RESERVED too) still in it: 1.2 x the root of the sum of their squared diameters,
`AWG_OD` a TXL-class catalogue figure (confirm), never under 3 mm - so the trunk thins as each
breakout leaves it. The connectors and
devices come from their builders, run as steps of this command (`--only connectors`, `--only
devices`); `--selftest` also holds version 2: every connector's glb is its family's in the
manifest, mates name each other, no two parts share a place except a mated pair, every leg and
branch has two points or more and every branch starts on its leg's path or an earlier branch,
every breakout ends on a part, every run and branch has a radius, every manifest entry is placed
or in `unplaced`.

**scene.json, version 3** (D-672, Y77, Y90-Y93; the contract M3D4-M3D6 are built against):
the harness wire by wire. `tools/harness_v3.py` takes version 1's units and boards and replaces
everything after them - the dash post and its PMU are gone, the boxes stand in their place:

- `parts[]` of `kind: "unit"` with `box` (FRB, PWR, JMP; the units carry
  CU, DU, CUR) for each box its CAD script draws (`boxes/<BOX>.glb`, nodes
  `case:walls` and `case:lid`), placed by `TOP_BOX` (judgement in its zone and `boxes.where`);
  its insides as `kind: "module"` children (`ref`: the record row - `fuses F1`, `relays K13`,
  `boxes FRB` for what `holds` names) and its posts and plugs as connectors parented to it.
- the engine leg's far ends are the BP's devices (01-engine `bp_devices`, keys `01-engine:DVnn`)
  at `BP_SPOTS` on the envelope at the fit study's place; the 12A's and the automatic's own
  (`RETIRED`) are listed in `unplaced`, as is every manifest entry now drawn inside a box.
- `wires[]`: one per LIVE and CAPPED cavity (and a door's RESERVED), `id` `<housing>-<cav>`,
  `kind` (`harness`; `splice` - a further branch of a spliced conductor, `<id>-<n>`; `inside` - a
  box's own wiring, one per node_conductors row, `parent` the box), `circuit`, `housing`, `cav`,
  `awg`, `colour` (the record's word) and `hex` (its display colour), `state`, `leg`, `path[]`
  (car frame, or the parent's), `radius_mm` (half `AWG_OD`), `from` / `to` (`part` - a part id
  or null - and `label`), `lands_on`, `src`, `resolved` (how its far end was read). Its far end
  is read from `lands_on` by `resolve()`: a drop's tail ends at the FRB (hard-wired); an
  engine leg's DVnn is the BP's; a factory code (E-03) is the device whose ident or plug names
  it; K9 or F17 a box's inside; a housing code that housing's plug; else the device whose name
  its circuit or lands_on uses; else nothing, and it ends at its leg's far point and says so.
  Each wire follows its leg's trunk from its box and the breakout to its end, at its own place
  in the bundle (rotation-minimising frames, a sunflower of slots), and starts at its cavity on
  its plug's rear face (each variant's cavity layout is in connectors/manifest.json).
- `boxes[]`: `id`, `part`, `name`, `holds`, `joins`, `where`, `items[]`, `ports[]`. `links` is
  empty: the wires say what joins what. `manifests` adds `boxes`.

`--selftest` holds version 3 too: every box's part and items are in the scene, every wire has
two points or more, a radius, a frame that is a part and ends that are parts or null.

It reads the record only through `rx7.py export` and writes nothing to it. It is a view of the
design, never a source of facts: a measurement beats the model (R11).

**The devices and the common parts** (`tools/harness_devices.py`, D-515, Y28) are
built beside it, into `devices/` under the same folder: one glb per model - the five found online
(the Teensy 4.1, the XIAO, the Waveshare 12.3 in display, Pololu's G2 driver and OptiFuse's
BLR-504 block, each a cad row in 00-CAR) and the stand-ins drawn from the parameters in
its STANDINS, every number with its source - and `devices/manifest.json`, which puts each
device (DVxx) and common part (Pxxx, or another area's qualified) at a node of this scene with
its count, size, origin and cad row. Same frame (mm, z up, the part's own), same writer, same
tessellation; every entry `confirm`. The export (Y26) reads the manifest to place them;
`harness/cad/devices/README.md` has the rest.

**The connectors** (`tools/harness_connectors.py`, D-514, D-515, Y24) are built
the same way into `connectors/`: one glb per DEUTSCH variant the housings name (17), and
`connectors/manifest.json` (committed; the glb files are not). The dimensions are 00-CAR's
`connector_dims`, read through `rx7.py sql`; a variant with TE's model on this machine (the three
DT13 headers, on the Mac) is converted from it, the rest are stand-ins drawn from their row
(`standin` in the manifest). Each file's origin is the **mating face's centre** - a plug's front
face, a receptacle's shroud floor - the mate along **+Y**, the wires along **-Y**, z up as the
housing is read, x along the cavity rows; so a mated pair is the receptacle and the plug turned
half a turn about Z, and a housing is placed by putting its origin where it mates. Nodes `body`,
`latch` or `shroud`, `flange`, `cavities`, `wedgelock`. `build_all(out_dir)` returns the manifest
for the export (Y26); `--only`, `--check` and `--selftest` as above.
