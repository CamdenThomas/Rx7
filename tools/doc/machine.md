# One tree, any clone — the machines, and what is left of the old one (was CLAUDE.md §9)

**One tree, two desks and a phone, synced only through GitHub (D-454, 2026-10-08).** The
tree is a clone of `github.com/CamdenThomas/Rx7` (private since 2026-10-17; the phone's token reads and writes) on each machine; nothing moves
between them any other way, which is why every run starts with `git pull --rebase` (§0) and
ends with a push. The remote is the backup and the app's way in for the drives and his notes (D-403, D-907). Any
instruction, script or path that assumes Windows (`C:\…`, `.bat`, `.ps1`, `.exe`,
w64devkit) is stale; so is "the one Fedora machine" — that was true from 2026-09-22 to
2026-10-08.

| | **The Mac** — most work, since 2026-10-08 | **The Fedora PC** — `/home/crash/docs/storage/Rx7` |
|---|---|---|
| Tree | `/Users/crash/dev/Rx7` (arm64, macOS 26) | `~/docs/storage/Rx7` |
| `rx7.py` | Apple's `python3` **3.9** — keep the tool 3.9-clean (CI runs 3.14) | `python3` 3.14 |
| Hook | `git config core.hooksPath .githooks` — set 2026-10-08 | set |
| KiCad | 10.0.6 (`/Applications/KiCad`, `kicad-cli` via Homebrew); global library tables copied from the app's template 2026-10-08 | 10.0.6 system-wide |
| ngspice | 47 (`brew install ngspice`) | `sudo dnf install ngspice` (D-453's setup line) |
| Firmware tests, `icu_sim` | Xcode CLT `g++`, `brew install sdl2`; the build scripts pin `SDKROOT` while CLT 26.6 sits beside a 27.0 SDK it cannot link against | `sudo dnf install gcc-c++ SDL2-devel` |
| Xcode 27.1 beside the CLT (since 2026-10-12, for Unreal) | `xcode-select -p` points at Xcode.app and its licence is accepted (checked 2026-10-18: `xcodebuild -version` answers, `/usr/bin/python3` and `git` run plain), so no `DEVELOPER_DIR=` is needed on any python3 call any more; `env SDKROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk g++ …` still for the firmware tests and cargo | — |
| FreeCAD | 1.1 at `/Applications/FreeCAD.app`; `freecadcmd` is not on PATH - the model's build.py and the cad playbook name `/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd` (`FREECADCMD` overrides) | — |
| Blender | **not installed** - `03-cad/model/found/build.py` and `blend.py` (the home-page renders, the combined model) run only on the Fedora PC until it is, or until the renders come from the car's model through three.js (tidy.md §8) | installed |
| freerouting | 1.9 at `~/.local/share/freerouting/freerouting.jar`, Java 17 (memory: kicad-scripting-pitfalls) | — |
| Teensy upload | Teensyduino or `arduino-cli` with the Teensy core; no udev | the same, plus PJRC's udev rule (`00-design/README.md`, building for the Teensy) |
| Diagrams | Pillow (`python3 -m pip install --user pillow`); the font is in the tree, `tools/fonts/` | Pillow (`python3-pillow`); same font |
| The Rx7 app | **built and installed 2026-10-09 (`F3`)**: Rust 1.99 through rustup in `~/.cargo` (its env line in `~/.zshenv`), Node 24 via fnm, `npm install`, `npx tauri build --bundles app` with `SDKROOT` pinned to the 26.5 SDK (the pin applies to cargo too); ad hoc signed, not notarized, at `/Applications/Rx7.app`. `tauri-driver` (the desktop e2e) is Linux/Windows only — the browser tests run | installed (RPM); Node 22, Rust in `~/.cargo`, the Tauri libraries, JDK 21 in `~/.local/jdk`, the Android SDK/NDK in `~/Android/Sdk` (app README) |
| Only here | his photos (`00-CAR/photos`, 113 HEIC, backed up elsewhere by his word 2026-10-18); `00-CAR/library/research` (the research waves' JSON and the BP listing's photos); the engine zone folders' STEP envelopes are in git | the bought SA model (`02-PROJECTS/03-cad/model/sa/1978-mazda-rx-7-mk1-sa.zip`, its `rx7.glb` and `landmarks.json`; a copy is on the Mac too since 2026-10-13; the raw copy it came in was deleted from the Mac on 2026-10-18, D-665), the Android signing key if one is ever made (none exists on 2026-10-18 - the phone runs the debug build). The 3.8 GB free model library (`02-PROJECTS/03-cad/model/library`) is on both machines since 2026-10-13 (merged by hand, 2796 files, 22 duplicates identical); `P55` names its second home - Google Drive, his answer of 2026-10-18 |
| Claude Code | `~/.local/bin/claude` | `~/.local/bin/claude` |

The car's diagnostic port `DP-DIAG` takes Camden's Windows laptop, which runs ECUMaster's PMU
client and nothing else for this project (D-376). It holds no clone.

**The v2 working tree is gone.** On 2026-09-12 the v3 record replaced it, after a
file-by-file check that nothing needed had been left behind: every open question carried
into a block, a work row or a decision; the firmware byte-identical; the v2 tools, the
eleven skills and `WORKFLOWS.md` preserved under `99-ARCHIVE/2026-09-11_v2-view-and-tools/`.
The only rows that vanished were `L2-NZL` and its two cavities, which is D-329 doing its
job. If you need to know how something used to read, the archive is where it lives now.
v2's rendered pages, its Stop hook that grepped its own output, and its picky answer regex
that once lost a whole answering session are why R3 and R9 read the way they do.

**The visual layer is the Rx7 app, `02-APP`** (D-399 → D-405; not a project since D-428): since
D-907 the car's own manual and nothing else - the build side (blocks, picks, the work list, runs)
is answered in chat. It is a view over the record that keeps no fact of its own; its only input
is the car's drives and his notes. Nothing else grows a view.
The generated files are only the harness-leg drawings in
`02-PROJECTS/02-electrical/00-design/harness/diagrams/` and the boxes' plan sheets (D-385, D-613). The one hand-drawn exception is the
CAD under `02-PROJECTS/02-electrical/00-design/`: the KiCad projects for the DU and CU carriers
and the control panel, in their units' `control-unit/cad/` and `display-unit/cad/` (D-496), with
the shared `tools/` holding the check and the library (D-497) — schematic, board layout and 3D model, with
the method once written as a PCB guide (deleted by Camden on 2026-10-13, the boards drawn) — ruled in by Camden on 2026-09-12, widened on 2026-09-21
(layout, both boards, D-361), and since D-453 drawn by the agent as well. It is not an area — no
`data/`, so `rx7.py` cannot see it — nothing in the record cites it, and if the record and a
drawing ever disagree the record is right. `00-design/README.md` is the fence.

There is no Claude Project and no account skill for this tree (the pointer document and the
`rx7-system-v2` skill went with 02-APP work P27): CLAUDE.md and the playbooks are the whole
instruction.
