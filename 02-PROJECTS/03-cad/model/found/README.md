# The found models: the bought SA body (S-037) and the free CAD library (D-418)

The scripts are here, in 03-cad (06-intake T2); the files they read and build stay on this PC,
out of git, in the two folders `paths.py` names: `SA` (today `02-PROJECTS/03-cad/model/sa/`, the bought
model and what is built from it) and `LIBRARY` (today `02-PROJECTS/03-cad/model/library/`). Every
"this folder" below is `SA`.

A bought artist's model of a **1978 RX-7 (SA)**, not the FB. The body shell, glass, lamps
and wheels are right to within about 1 % overall. The bumpers, tail lamps, front lip and
dash differ from the FB, and there is no engine bay, underbody or chassis. Nothing about
the car is measured from it (CLAUDE.md R11).

**The model stays on this machine.** It is a bought file whose licence does not allow passing
it on, so the zip and everything built from it are in `.gitignore`. To restore it, put
`1978-mazda-rx-7-mk1-sa.zip` back in this folder and build. The two Blender scripts here run
where Blender is installed - the Fedora PC; the Mac has none (`rx7.py doc machine`).

| File | In git | What it is |
| --- | --- | --- |
| `1978-mazda-rx-7-mk1-sa.zip` | no | the download, three zips deep, one OBJ inside |
| `build.py` | yes | Blender script: builds everything below |
| `rx7.glb` | no | a lighter copy (about 280k triangles, 5 MB) for the app's 3D view (D-415) |
| `landmarks.json` | no | each part's centre and size in mm, for `estimate.py` |
| `estimate.py` | yes | rough route lengths into `routes.model_ft` (D-416) |
| `02-APP/app/public/car/*.webp` | yes | the app's renders: pictures, not the model. Written by `blend.py` from the FB since D-420 (`build.py --renders` still makes the SA's) |

## Build

```
blender -b --factory-startup -P 02-PROJECTS/03-cad/model/found/build.py     # about a minute
python3 02-PROJECTS/03-cad/model/found/estimate.py --write                  # sets routes.model_ft
```

Run both from the tree root. Axes in `landmarks.json` and `estimate.py`: millimetres, x to
the car's right, y toward the front, z up, ground at z = 0. The car's centreline is x = 47.
The node positions in `estimate.py` are assumptions, one line each. When the car is apart
and a node is placed, correct its line and run the estimate again.

## The free CAD library and the combined FB model (D-418)

Every free model, scan and drawing found for the car and the projects' parts is a row in
`00-CAR` table `cad` (what it is, where from, its licence, its size, whether it is here).
The files are in `LIBRARY/<category>/` and, like the SA model, never go in git: the
licences vary (CC-BY, CC-BY-NC, 3D Warehouse, manufacturer terms). A row with `login=yes` needs
an account to download; its `url` is kept so it can be fetched by hand into
`LIBRARY/<category>/<id>/`, and a row with `obtained=no` is one whose file is not on this
machine (never downloaded, or deleted as reference nobody reads - the LS models, D-664).

| File | In git | What it is |
| --- | --- | --- |
| `LIBRARY/` | no | the downloads, one folder per `cad` row, and each search's `manifest.jsonl` |
| `catalog.py` | yes | imports new manifest lines into `cad` (never overwrites a row) |
| `blend.py` | yes | Blender script: builds the one combined model |
| `out/rx7-fb.blend`, `.glb` | no | the combined model: one collection per `blend` row |
| `rx7-fb.glb` | no | the app's 3D view (D-420): the FB body, the SA's wheels and the tail-lamp scans, in cm, centred |
| `out/checks.json`, `*.png` | no | every check against the factory figures, and the renders |
| `out/locations.json` | no | a box per zone and a point per part the models can place (D-421) |
| `locate.py` | yes | writes those into 00-CAR `zones.model_box_mm` and `parts.model_at_mm` |
| `02-APP/app/public/car/views.json` | yes | each app render's camera: frame (mm) to picture (D-421) |

```
python3 02-PROJECTS/03-cad/model/found/catalog.py --write              # after a new search
blender -b --factory-startup -P 02-PROJECTS/03-cad/model/found/blend.py  # about a minute (the app renders)
python3 02-PROJECTS/03-cad/model/found/locate.py --write                  # zone boxes and part points into 00-CAR
```

The combined model's frame: millimetres, x to the car's right, y forward, z up, ground at
z = 0, **the front axle at y = 0**, centreline x = 0 (not the SA model's x = 47). Each
piece, its source, how it was scaled and placed, and its error against the factory is a
`blend` row. The factory figures are 00-CAR specs, named beside each constant in
`blend.py`; every other number there is an assumption and says so. Nothing about the car
is measured from any model (R11).
