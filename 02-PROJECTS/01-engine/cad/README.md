# 01-engine/cad - a vendor drawing or a copy in transit, nothing else

Git-ignored but for this README (D-625). Until 2026-10-18 it held 385 MB of copies of the LS
swap's found models (the LS3 blocks and heads, the LS7 engineering CAD, the EMU PRO, the 350Z
clutch section, Holley's pan sheets); the swap is the Miata BP (D-629) and the copies were deleted
with the LS models in the library (D-664) - every one is a free download whose link its `00-CAR`
`cad` row keeps.

**Where the BP's CAD inputs are:**

| What | Where |
|---|---|
| The BP and 5-speed envelopes, the fit study, the scan alignment, the swap scene | `02-PROJECTS/01-engine/bp/cad/` and `trans/cad/` (in git: `envelope.py`, `fit_study.py`, `scan_align.py`, `scan_crop.py`, `swap_scene.py`, `bp_envelope.step`, `m15m_envelope.step`) |
| The found Miata models - the 1995 Miata (GrabCAD), the NB2 bay scan, the NA bay, the block-deck scan, the 1990 NA | `02-PROJECTS/03-cad/model/library/swap-bp/` (out of git; `00-CAR` `cad` rows, category swap) |
| The EMU Black's CAD | `02-PROJECTS/03-cad/model/library/electrical/ecumaster-emu-black-cad-ecumaster/` |
| The FB's own model and every assembly | `02-PROJECTS/03-cad/model/` (D-518; `out/*.step` rebuilt by `build.py`) |
| Mazda's figures for the BP and the 5-speed | `00-CAR` specs SP-1871 to SP-1912 and `01-engine` dims |
| TE's HDP20 drawings, when downloaded (DL01) | `02-PROJECTS/03-cad/model/library/electrical/deutsch-hdp20-drawings-te/` |

A file lands here only on its way somewhere: a vendor's dimensioned drawing until it is read into
`dims` (then it goes, D-661), or a model until its `cad` row and library folder exist. The zone
folders (`bp`, `trans`, `radiator`, `exhaust`, `intake`, `mounts`, `fuel/*`, `wiring`) hold what the
swap draws itself (D-631).
