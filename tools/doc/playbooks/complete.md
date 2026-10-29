# Playbook: complete (phase BUILDING, everything done)

As-built facts and service instructions fold into `00-CAR`; all process — decisions,
blocks, work, logs, carts — moves to `99-ARCHIVE/<date>_<project>/`; the project's area
is removed. `00-CAR` states what _is_, never how it was decided: it never cites a `D-` or
a block id.

The library's completion (D-661, 2026-10-17) is the worked example; do the same, in this order:

1. The last decision, in the project's own `decisions.csv`, with his words: what is complete,
   what folded where, what was dropped.
2. `git mv` the whole area folder - `data/` with its tables, `inbox/.gitkeep`, and the
   project's `tools/` - to `99-ARCHIVE/<date>_<project>/`. Its decisions stay in the archive
   (`rx7.py get -` and the id deriver read them there; a gate on one of them does not resolve,
   so no live row may gate on an archived decision - re-gate on the row that carried its work).
3. A row in `99-ARCHIVE/README.md`: what it was, what replaced it.
4. Every doc and playbook that assumed the project gets a dated banner at its top saying so
   and where the folder is now; CLAUDE.md's project list names it as archived.
5. Every live row that pointed at the project (gates, notes, `planned.project`) is re-pointed
   or closed; its rows in the Process (`01-PROCESS` work with `project` = the area, D-878), with
   their briefs and steps, are all done or dropped and move to the archive folder as a
   `work.csv` of their own, taken out of the Process in the same commit; `rx7.py check` clean,
   `rx7.py cites` read.
6. The memory file that described the project's exception (if any) is closed.
7. One commit: `<Project> complete: ... (D-xxx)`; push; the §8 report.
