# Rx7

The record of one 1982 Mazda RX-7: every fact about the car and every project on it, as
self-describing CSV, checked by one tool; the work is done and answered in chat with Claude, and
the app is the car's manual (D-907).

```
python tools/rx7.py status
```

- **`CLAUDE.md`** — the entire instruction set for any agent working here. No skills,
  no slash commands, no second document.
- **`tools/rx7.py`** — the one tool that reads and writes the record. Stdlib Python, one
  file (the phone runs the same file in WebAssembly). `check` is the gate: exit 1 means the
  record contradicts itself, and it is the only thing that can stop a commit. `status` prints
  READY and BLOCKED per area — what can be started now, and what each waiting row waits on.
  `export` is the whole record as JSON for the app; `answer` is the one writer of Camden's
  answers; `set`, `add` and `del` refuse a bad value before writing; `cites`, `dups` and
  `paths` are the advisories (exit 2, never a refusal). `selftest` (174 tests) covers the gate
  resolver, the checker, the id deriver and that writer. Beside it:
  `diagrams.py` and `box_sheets.py` draw the harness legs and the boxes' plan sheets for
  `rx7.py diagrams`; `hook_check.py` is the editor hook. The scripts that build drawings,
  boards, models and step-by-step briefs live beside what they build (`02-electrical/00-design/tools`,
  `03-cad/model`, each project's `tools/steps`) and read the record only through `rx7.py`.
- **The Rx7 app** (`02-APP/app/`) — the car's manual (D-907, D-908): every spec, procedure,
  part, wire and circuit of the car as built, with 3D views, read from the record and never a copy
  of its own. Today a desktop app on the Mac and Fedora; it is to be hosted by the car and mirrored
  on his phone (02-APP DL1, CC1, CC3). The build screens it still carries (blocks, picks, the work
  lists) leave it at AP.RT1: Camden's answers are taken in chat. Its README says how to build and
  install it.
- **`.github/workflows/rx7.yml`** — CI backstop, `selftest` + `check`, for the clone where the
  hook was never installed; on master it then publishes the export the phone reads (D-511).
  `app.yml` types and tests the app when its code changes.

Areas: `00-CAR` (the car as it stands, and every truth about it), `01-PROCESS` (every task of
every project in one working order, D-878), `02-APP` (the app),
`02-PROJECTS/*` (work in flight), `99-ARCHIVE` (finished process, and the v2 view layer this
version replaced). No document is kept once read (D-661): a manual, catalogue or datasheet is
downloaded into `00-CAR/library` (out of git), read into the car's tables and deleted, its
`sources` row keeping the link. The found 3D models and the bought body model stay out of git
in `02-PROJECTS/03-cad/model` (D-573); his photos in `00-CAR/photos`.

There are no Markdown pages to read or to write in (D-405): blocks, answers, picks, the
work lists and every decision's text live in the record; Claude puts blocks and picks to him in
chat and records his answers there (D-907). The only
generated files are the harness-leg drawings and the boxes' plan sheets (`rx7.py diagrams`,
D-385, D-613).

One-time per clone: `git config core.hooksPath .githooks`
