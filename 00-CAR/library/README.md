# 00-CAR/library - a document on its way into the record, and a source's own files

Out of git but for this README. No document is kept once read (D-661): a manual, catalogue,
bulletin or datasheet is downloaded here, read page by page into the car's tables (`docs` and
`pages` record every page and the rows it became), and deleted; its `sources` row keeps the link,
and `00-CAR/data/docs.csv` says `gone`. The 200 documents the library project read are all gone
(2026-10-17); their 46 folders under `docs/` and 20 under `datasheets/` went with the deep scan of
2026-10-18, with the OCR text and logs.

What may sit here:

| Folder | What | Named by |
|---|---|---|
| `docs/<folder>/` | a PDF in transit: downloaded for a library round, not yet read (the archived library's `inventory.py` and `run_session.py` read it from here) | its `docs` row's `path` while it exists |
| `docs/commons/`, `docs/epa/`, `docs/nhtsa/` | a source's own non-PDF files kept as data: the Wikimedia photographs of other FBs, the EPA and NHTSA JSON | the `sources` row's `local_path` |
| `research/fb-bay/`, `research/miata-bp/` | the files of web sources the engine project read (the SA bay photo S-632, the BP listing's photos S-631, the BP build article S-628) | the `sources` row's `local_path` |

Nothing else. The research waves' merged JSON (2026-09) is in `99-ARCHIVE/2026-10-18_research-pipeline/`
with the scripts that wrote it; the found 3D models are `02-PROJECTS/03-cad/model/library`; his photos
are `00-CAR/photos`. A new library round starts by copying the archived project back (`rx7.py doc
library`) and downloading from `sources.url`.
