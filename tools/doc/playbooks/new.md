# Playbook: new project

An area is a directory with `data/_project.csv` (name, kind, goal, phase, opened, icon from
the app's icon set, title, `work_prefix` - two capital letters no other project has - and
`inherits_blocks` when it takes another area's block history), `_tables.csv` with a purpose on
every line, `_schema.csv`, `decisions.csv`, `blocks.csv`, `log.csv`, `retired.csv`, and `inbox`
declared with a `.gitkeep` so a fresh clone has the folder. Phase PROPOSED. Copy the
declarations from `02-PROJECTS/01-engine/data/_schema.csv`, the fullest. **A project keeps data,
not work** (D-878): its tasks are rows of `01-PROCESS` `work`, `project` set to the new area, ids
`<prefix>.<id>`, each in the wave that delivers it, with their briefs and steps there too, and
each given the `seq` of its place in the one working order. Read the boundary first — `00-CAR` and
any sibling table that looks like a hand-over — then raise the opening blocks (every call
only he can make, easiest first; never one that depends on research you have not done)
and the first work rows in the Process, his with their briefs and steps, and its opening decision in
its own `decisions.csv` with his words. A new project is asked for in chat, with its name and
goal; one the app still saved as an inbox row `kind=project` in `00-CAR` (target = the name,
text = the goal) is done the same way, and that row deleted once the area exists.
