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
  `CP21`; inside its project that is `EN.CP21`, and read so.
- **A project's TODO is the Process filtered to its rows**; `rx7.py status` prints READY across
  the whole list with each row's project named.

**The waves** (`01-PROCESS waves`, D-879, D-885) are fourteen outcomes in order and a tools
lane, read in the row order of `waves`: W1 Measure (the car whole); then **stage 1, running
first** (D-885): S1 Swap prep and bench (every design stage 1 needs, the electrical design frozen,
the engine bought, checked and serviced on its stand, the leg and the stage-1 bridge built), S2
Swap (the 12A out and the BP in, on the FB's own running gear, on the lot), S3 Prove (first start,
the base map, logged lot drives, and the drive into the covered space); then W2 Teardown (once a
covered floor and the body money are in hand: the stage-1 install out and boxed, then down to the
bare shell), W3 Design (the bare-shell scan, every body, chassis and luxury design proven and
frozen for the metal, route (b)'s running gear bought), W4 Mock-up and metal (route (b)'s running
gear hung in the shell, every mount, hole and weld, the rust and the reshape), W5 Paint and the
bench (the shop paints while the engine's finish, running gear, seats, tail lights and Control
Unit are done at the bench), W6 Rolling chassis (the engine back in on its stage-1 mounts), W7
Runs and drives (the final wiring, the engine started again), W8 Road legal (the glass, seals,
lighting, Control Unit and interior, once), W9 Turbo, W10 Margin and power, W11 Finished (the
bolt-on custom interior, audio, tint), and TL Tools. Each row names one (`work.wave`, required).
**A row never waits on an open row of a later wave** (`check` refuses it; TL is outside the
order): an outcome cannot depend on one that comes after it. A row that needs something of a
later wave belongs to that wave, or its gate is wrong. Each wave has a preparation row, `PR.Pnn`
(`PR.PS1`-`PR.PS3` for stage 1): every part, tool, rental and booking its briefs name in hand, its
confirms settled, its rows rewritten from what came before; it gates the wave's first rows of
his and waits on the last rows of the wave before. Each wave that changes the car ends with a
**fold row** (`PR.AB1` stage 1, `AB2` W2, `AB3` W6 with the shell W3-W5 left, `AB4`-`AB8`
W7-W11, D-909) that brings its as-built into `00-CAR`: it waits on the wave's last rows of his,
and the next wave's preparation waits on it, so the car is recorded before the next wave changes
it. `check` holds all of this (`flow_problems`): his open row not behind its wave's preparation
(the row whose item begins "Prepare"), a fold (item begins "Fold") not waiting on a row of his in
its wave, or a preparation not waiting on the fold before it, is refused. The engine's, electrical's and luxury's data
(`parts.wave`, `bp_items`, `ecu_pins`, `dream`, luxury's `interior.wave`) name the same waves; luxury's own
install stages S0-S11 are retired (D-911). Decisions before D-879 use
older numbers: D-878's table maps the projects' own waves to its nine, D-879's maps those nine to
the eleven W-waves; D-885 inserted S1-S3 without renumbering them.

**Done once, and the repeats chosen.** Running first (D-885) means the engine goes in twice - at
S2 in the car as it stands, and for good at W6 on the painted shell - so a task sits where it is
done once at its final spec wherever that is possible: the engine's service, the shifter hole,
the mount plates and the gearbox brackets, the leg, the radiator, the alternator, the power box
and the exhaust's front at stage 1, carried over; every other hole and weld before the paint
(CD.H01); the interior, door internals, lighting and Control Unit at the assembly; the brakes,
wheels, tyres and the final driveshaft bought at their final spec. The repeats are named: a
stage-1 install row (`EN.ST..`) sits beside the final row it precedes, the temporary parts
(hoses, exhaust tail, driveshaft, the bridge) are listed in engine D-892 and electrical D-893,
and EN.CP62 takes the stage-1 install out at W2. Where doing it once costs money sooner, it is
his block (PRO.01-PRO.08 were the first).

**The working order is `work.seq`**, one sequence across every project, wave by wave:
`status` and every project's TODO read in it, and READY lists in it, so the planner's first row
is the first in the order. It is a reading order, never a gate - but it never contradicts one:
`check` refuses an open row whose seq is below that of an open row it waits on. A new row takes
the seq of the place it belongs, after every row it waits on, and the rows after it move up by
one, in the same pass.

**Gates** in the Process name its rows by their full id (`EN.CP12`), decisions, blocks, and
phases as `phase:<area>:<PHASE>` - `phase:02-electrical:SOURCING` is electrical's freeze.

**Tracks.** Electrical's and the engine's rows keep `track` - design or build (D-386 → D-405,
D-625) - as a filter in their TODO. Electrical's build rows still gate on its freeze. The car
coming apart is a wave, not a split of one project's list: the interior comes out at W1 after
every look that needs it, the 12A at S2 (D-885), and the whole factory harness at W2.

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
same pass; change a table a step quotes and you rewrite that step. The brief and the steps are
what you walk him through in chat at the job (D-907). He answers in chat - done, a value or a
choice, or **Later** (`work.later` stamps the day; bringing it back clears it) or **Not worth
it** (the row is dropped, his words kept in the note) - and the build playbook sets the row,
his words in its note. Until AP.RT1 retires the app's Process screen, an answer it still saves
to the Process's inbox is set by `rx7.py apply` by rule.

Rows are edited with `rx7.py get` / `set` / `add` like any other. The per-stage Python writers
the engine and electrical used before the Process are archived
(`99-ARCHIVE/2026-10-29_step-generators`) and write nothing now.
