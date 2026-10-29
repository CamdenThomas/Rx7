# Playbook: cad (one CAD session over 03-cad's cad_plan, D-657)

A fresh session that builds the swap's and the electrical boxes' CAD from the record. Its
whole plan is the `cad_plan` table in 02-PROJECTS/03-cad: every job, what it needs, what is
in hand, what is missing, and when it is done. Work only from it and from the rows it names.

## 1. Start (CLAUDE.md §0), then read the plan

```
git pull --rebase
python3 tools/rx7.py status -p 01-engine
python3 tools/rx7.py sql 03-cad "select id,seq,state,owner_row,job,missing from cad_plan order by seq"
python3 tools/rx7.py sql 01-engine "select * from clearances"
python3 tools/rx7.py sql 01-engine "select id,zone,dimension,value_mm,confidence,source from dims"
```

Take the lowest `seq` whose `state` is `ready` or `partial` in the plan the run is named for (`cad_plan.plan`: `swap`, the BP's and the boxes' jobs, or `car`, the car's own model from the car itself, CX24 on; a run that names neither takes `swap` first, as before). Read its `needs` rows (`get` each)
before drawing anything. A `blocked` job is skipped; say what blocks it in the report.

## 2. The frame and the tools

- **One frame**: 03-cad datum DT01 - millimetres, x to the right, y forward, z up, ground at
  z 0, the front axle at y 0, the car's centreline at x 0. Every solid is placed in it.
- **The car's body**: `02-PROJECTS/03-cad/model/unibody` (`params.py` holds each body figure
  with how it is known: factory, found, guess, measured). A measured value replaces a guess
  in `params.py` with `made` measured and its source the 00-CAR specs id (R11).
- **Geometry**: FreeCAD's own Python, `/Applications/FreeCAD.app/Contents/Resources/bin/python`
  (numpy and the OpenCascade kernel; reads STEP and IGES, writes STEP), and `freecadcmd` beside
  it (not on PATH; `FREECADCMD` overrides). Scan meshes (STL) are read with numpy. Plain shapes
  are enough: a box, a cylinder or a swept profile per part, sized from the record. Plain
  `python3` runs rx7.py on the Mac: no `DEVELOPER_DIR=` since 2026-10-18 (`rx7.py doc machine`).
- **The car's model** (03-cad/model, D-518): one assembly per folder (params.py, geometry.py), built
  by `build.py --only NAME` (freecadcmd, see its docstring), then written into model_parts,
  model_dims and model_mates by `sync_record.py NAME [NAME ...]` - never by hand. Every 00-CAR part
  is in it (2026-10-17): drawn by an assembly, or a placeholder from the `details` assembly inside
  its parent until an assembly draws it (declare it in an assembly and the placeholder retires on
  the next details build and sync). `render_check.mjs OUT ASSEMBLY,...` draws only those
  assemblies. A figure another assembly owns is read from its params, never typed again.
- **Fit**: `bp/cad/fit_study.py` places the BP and 5-speed envelopes in the car's assemblies (their
  STEPs in model/out) and prints each clearances row's gap at the two bellhousing positions; the
  rows take its numbers with the car side's uncertainty until M03 is measured.
- **Where files go**: the zone's drawing folder under 02-PROJECTS/01-engine (`bp/cad`,
  `trans/cad`, `mounts/cad`, `radiator/cad`, `exhaust/cad`, `intake/cad`, `fuel/lines/cad`,
  `wiring/cad`), or 02-electrical's box folders for the boxes. The build script sits beside
  its output and says which tables it reads (R6). The record never cites a path inside a
  `cad/` folder (check refuses): a row names the zone's drawing folder instead.

## 3. Inputs already gathered (2026-10-17)

- **The BP**: the NB2 bay scan in mm (00-CAR cad `miata-nb2-engine-bay-scan-sketchfab-alexsmith99`,
  about 35 degrees off-axis, top surfaces only); Mazda's figures in 00-CAR specs SP-1871 to
  SP-1912 (head height 133.8-134.0 mm in the 1994 manual's TD p.1110); forum dims in 01-engine
  `dims` (DM01 and DM03 conflict - resolve them).
- **Scale from photos**: the listing's 15 photos (S-612; image URLs in the product's `.js`
  at jdmalliancela.com) stand on EPAL pallets, 1,200 x 800 x 144 mm - a known scale for the
  engine's and the gearbox's lengths and the pan's depth.
- **The bay**: his readings SP-1913 to SP-1917, more as he sends them (01-engine M03). His
  660 mm firewall-to-radiator disagrees with `params.py` (`firewall_y` -640 against `rad_y`
  720): settle it from M03 before placing anything along y.
- **The FB radiator**: 1979-82 core about 21 x 10.75 x 2.25 in, 1.5 in necks (secondary).
- **The boxes**: the PMU-24 STEP and the EMU Black CAD (00-CAR cad); the EMU Black's pins
  (01-engine `ecu_pins`) and the engine circulars' cavities (02-electrical `cavities`, D-653).

## 4. Writing results

- Every dimension read from a model or photo: a `dims` row (zone, what it spans, value,
  `confidence` measured / factory / secondary / estimate, source).
- Every gap: its `clearances` row - `value_mm`, `uncertainty_mm`, and the verdict against the
  margin (15 mm on forum or scan inputs, 5 mm on measured or Mazda's; D-651). A clash is a
  negative value and `fail`, with the risk's fallback named in the note.
- The job: `cad_plan` state `done`; the owning work row (`owner_row`, a Process row like
  `EN.CD03`, D-878) has its note say what was built, and its `state` goes done only if its gate
  is met. A job's wave is its owning row's.
- A new measurement need goes into 01-engine M03's note, never into chat alone.
- Anything §3 calls big (a cut, a purchase, a change to what the car becomes) is a block.

## 5. End

`check` clean, a `log` row in 01-engine, commits by pathspec (one per job), push, and the §8
report naming the jobs done, the clearances that passed or failed, and the next job.

## Never

- Never buy, cut or rule a design; never edit a decision.
- Never launch subagents or a library session.
- Never invent a dimension to close a job: a missing input leaves the job `partial` with its
  estimate and uncertainty written down.
