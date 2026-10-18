# Playbook: new project

An area is a directory with `data/_project.csv` (name, kind, goal, phase, opened, icon from
the app's icon set, title, and `inherits_blocks` when it takes another area's block history),
`_tables.csv` with a purpose on every line, `_schema.csv`, `decisions.csv`, `blocks.csv`,
`work.csv` (with `reply`, `choices`, `unit`, `result`, `settles`, `later` and `seq` declared,
and `track`, `wave` or `zone` if the project will use them), `briefs.csv` and `steps.csv`
(every row of his gets both, D-533, D-659), `log.csv`, `retired.csv`, and `inbox` declared
with a `.gitkeep` so a fresh clone has the folder. Phase PROPOSED. Copy the declarations from
`02-PROJECTS/01-engine/data/_schema.csv`, the fullest. Read the boundary first — `00-CAR` and
any sibling table that looks like a hand-over — then raise the opening blocks (every call
only he can make, easiest first; never one that depends on research you have not done)
and the first work list, his rows with their briefs and steps, and its opening decision in
its own `decisions.csv` with his words. From the app, "New project" arrives as a run whose prompt carries
his name and goal, or from the phone as an inbox row `kind=project` in `00-CAR` (target =
the name, text = the goal); delete that row once the area exists.
