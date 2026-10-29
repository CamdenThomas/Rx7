# The Process: every task in one place (was CLAUDE.md §1)

**Every task of every project lives in one area, `01-PROCESS`** (D-878, from 00-CAR D-877). Its
`work`, `briefs` and `steps` are the only ones in the tree; `check` refuses a work, briefs or
steps table anywhere else. The projects keep their data - what the car will be - and the
Process keeps the work - how it gets there - so a task has one home and is done once.

- **A row's id** is its project's prefix and the project's own id: `EN.CP21`. The prefix is
  the project's `_project.work_prefix` (EN engine, EL electrical, CD cad, LX luxury, CH chassis,
  AP app, and PR the Process's own rows); a new project takes a new one. `work.project` names the area whose data the row
  serves, and `check` holds the id's prefix to it. A step is `<work id>.<nn>`: `EN.CP21.03`.
- **Prose keeps the project's own ids.** A note, brief or step written before 2026-10-29 says
  `CP21`; inside its project that is `EN.CP21`, and the app reads it so.
- **A project's TODO is the Process filtered to its rows**; the app's Process page is the whole
  list with each row's project named.

**The waves** (`01-PROCESS waves`, D-879) are eleven outcomes in order and a tools lane: W1
Measure (the car whole), W2 Teardown (to the bare shell), W3 Design (the pro scan, every design
proven and frozen for the metal, the engine and the donor running gear bought), W4 Mock-up and
metal (the subframes and engine hung in the shell, every mount, hole and weld, the rust and the
reshape), W5 Paint and the bench (the shop paints while the engine, running gear, seats, tail
lights and Control Unit are done at the bench), W6 Rolling chassis, W7 Runs and drives, W8 Road
legal (the glass, seals, lighting, Control Unit and interior, once), W9 Turbo, W10 Margin and
power, W11 Finished (the bolt-on custom interior, audio, tint), and TL Tools. Each row names one
(`work.wave`, required). **A row never waits on an open row of a later wave** (`check` refuses
it; TL is outside the order): an outcome cannot depend on one that comes after it. A row that
needs something of a later wave belongs to that wave, or its gate is wrong. Each wave has a
preparation row, `PR.Pnn`: every part, tool, rental and booking its briefs name in hand, its
confirms settled, its rows rewritten from what came before; it gates the wave's first rows of
his and waits on the last rows of the wave before. The engine's and electrical's data
(`parts.wave`, `bp_items`, `ecu_pins`, `dream`) name the same waves. Decisions before D-879 use
older numbers: D-878's table maps the projects' own waves to its nine, D-879's maps those nine to
these eleven.

**Done once.** The car is apart once (D-877), so a task sits where it is done once at its final
spec: every hole and weld before the paint (CD.H01); the interior, door internals, lighting and
Control Unit at the assembly; the brakes, wheels, tyres and driveshaft bought at their final
spec. Where doing it once costs money sooner, it is his block (PRO.01-PRO.06 were the first).

**The working order is `work.seq`**, one sequence across every project, wave by wave: the
Process page and every TODO tab read in it, and READY lists in it, so the planner's first row
is the first in the order. It is a reading order, never a gate. A new row takes the seq of the
place it belongs and the rows after it move up by one, in the same pass.

**Gates** in the Process name its rows by their full id (`EN.CP12`), decisions, blocks, and
phases as `phase:<area>:<PHASE>` - `phase:02-electrical:SOURCING` is electrical's freeze.

**Tracks.** Electrical's and the engine's rows keep `track` - design or build (D-386 → D-405,
D-625) - as a filter in their TODO. Electrical's build rows still gate on its freeze. The car
coming apart is now W1's teardown, not a split of one project's list: the interior, the 12A and
the whole factory harness come out in W1, after every measurement that needs them (D-878).

**His rows are a manual, not a list** (D-533, D-659). For every open row of his the Process
holds:

- one `briefs` row keyed by the work id: `goal` (what is true when it is done), `where`,
  `time`, `tools` (one per line), `parts` (ids of the row's project's `parts`, or 00-CAR's -
  `check` resolves them), `before` (one per line, safety included), `know` (one fact per line,
  each ending with its source in square brackets - `[cavities L3-S1 9]`, `[00-CAR PT025]`,
  `[S-002 p.15-12]`, `[D-280]` - and an unmeasured one says confirm), `done_when`, `if_not`,
  `record`, `why` (what the row feeds and what waits on it, by id) and `if_skipped` (what the
  plan does without it);
- its `steps` rows: `do` (one imperative line), `how` (the actual housing, cavity, colour,
  gauge, torque, order - never "see the table"; a compact list uses ` · ` between items or one
  numbered item per line), `expect`, `caution`.

`check` refuses an open row of his without both. Add a row of his and you write both in the
same pass; change a table a step quotes and you rewrite that step. The app shows the brief and
the steps, ticks each step on the device only, and takes his answer - done, a value or a
choice, or **Later** (`work.later` stamps the day; Bring back clears it) or **Not worth it**
(the row is dropped, his words kept in the note). His answers to work rows land in the
Process's inbox, and `rx7.py apply` sets all of these by rule.

Rows are edited with `rx7.py get` / `set` / `add` like any other. The per-stage Python writers
the engine and electrical used before the Process are archived
(`99-ARCHIVE/2026-10-29_step-generators`) and write nothing now.
