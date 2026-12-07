# CLAUDE.md — the Rx7 tree

_Rev 2026-12-07 (v5, core + playbooks — plan P24; D-519 three homes; D-661 no document kept once read; D-662 confirm and check; D-878 one Process; D-879 the waves; D-885 running first; D-907 the app is the car's manual, answers in chat; D-909 the folds; his choice questions, 2026-12-07). This file is every rule that binds every
run. How each kind of run is done is a playbook, printed by `python3 tools/rx7.py playbook
<name>`; the longer descriptions of the record are `rx7.py doc <topic>`. Nothing else
instructs you: no skills, no slash commands, no account document. If a rule is not here or in
the playbook you were named, it is not a rule; if you need one that is missing, that is a
block._

**One tree, any clone, synced only through GitHub** (D-454): a clone of
`github.com/CamdenThomas/Rx7` (private since 2026-10-17) on the Mac (`~/dev/Rx7`, most work) and on the Fedora
PC (`~/docs/storage/Rx7`), and the car's own computer and his phone once the manual is delivered to them (02-APP D-908, AP.DL1). Any instruction naming `Rx7-v3`, Windows paths,
`ANSWERS.md`, `/rx7-*` skills, the Claude Project, "the one Fedora machine" or `01-REFERENCE` as a home
for anything is stale
(`rx7.py doc machine` says what each machine has).

---

## 0 · Start

```
git pull --rebase
python3 tools/rx7.py status
```

Pull first, every run: another clone may have pushed, and the app pushes the car's drives and his
notes straight to GitHub (D-401, D-907). If the pull is refused by changes that are not yours, leave them alone, say so
in the report, and go on; never `--autostash`, never `stash`. `status` prints the record's verdict, each area's phase,
**every agent row that is READY**, his rows and the blocked rows as counts, the open blocks and
the inbox (`--all` for the long view, `-p AREA` for one area). Read nothing else until it has;
then read the playbook you were named (`rx7.py playbook <name>`) and follow it.

Then take **exactly one** of two paths, for every doubt (§3): **do the work**, or **raise a
block** (`rx7.py block`, §4) and keep going on the rest. You never stop mid-run to ask
him: a doubt is a block, and you speak once, per §8, when the run is finished or blocks have
stopped everything - and there you put each open block to him in chat (§4). When he only asks
about the record (what something is, why it was ruled), you answer from the record and write and
commit nothing.

**How commands are written here.** The tree is the working directory. No `cd`, no `$?`, no
`$VAR`, no heredocs: the harness refuses them and shows you a non-zero exit code itself. One
Bash call per step, with the `rx7.py` calls that belong together joined by `&&`; long text goes
in a scratch file and `col=@file`, or `col=-` from stdin. A scratch file lives in the harness's
scratchpad folder outside the tree, never in the tree: a stray file at the root rides into the
next `git add`. Never `Read` a whole data table.

---

## 1 · The record

The record is CSV, and it describes itself (`rx7.py doc record` has the long form).

```
<area>/data/_project.csv    key,value        — name, kind, phase, goal, icon
<area>/data/_tables.csv     table,purpose    — every table that exists
<area>/data/_schema.csv     table,column,type,required,ref,note
<area>/data/*.csv           the facts — one row per thing, first column the key
<area>/data/decisions.csv   every ruling, its full text in `body`
<area>/data/blocks.csv      the questions only Camden can answer (§4)
<area>/data/inbox/*.csv     the car's drives and his notes from the app, one file each (§4)
```

An **area** is any directory holding `data/_tables.csv`, at `ROOT/<area>` or
`ROOT/02-PROJECTS/<project>`: `00-CAR` (the car: its state and every truth about it - parts,
specs, sources, the catalogue, the found models, the circuits - PERMANENT), `01-PROCESS` (every
task of every project, in one working order, D-878), `02-APP` (the Rx7 app, D-428), and each project under `02-PROJECTS` (`01-engine` - the BP swap, first since the
12A died, `02-electrical`, `03-cad`, `04-luxury` - the fancy parts, the body and paint, the
interior; it took in `04-beauty` on 2026-10-14, D-570; numbered in this order since D-618; `00-library`, which read every document into the car, is complete and archived, D-661). **Three homes** (D-519): CAR holds state and
truth, APP the app and the view of everything, PROJECTS the data of what the car will be until it
merges into the car - and the **Process** holds the work that gets it there (D-878): a project
keeps no work table. There is no intake folder any more (D-573), and no document is kept once read (D-661): a new
manual, catalogue or datasheet is downloaded into `00-CAR/library` (out of git), read into the
car's tables, then deleted, its `sources` row keeping the link and `docs` the record of what was
read; the found 3D models and the bought SA model are `03-cad`'s, in
`02-PROJECTS/03-cad/model/library` and `model/sa`. A new file is
parsed into the car's tables by the project that wants it. A car-level ruling that belongs to no project is a decision in `00-CAR`;
`00-CAR`'s other tables state what **is** and never cite a `D-` or a block id.

**There is one data format.** Everything is a CSV table, including the schema, so the
description of the record is checked by the same code that checks the record: an undeclared
table or column, a missing one, a value that is not its type, a duplicate or empty key, a
reference to no row, a gate to nothing — each is a refusal naming the exact row. `set` and
`add` refuse a bad value before writing; `del` refuses a block no decision closes and an answer
whose words are saved nowhere. To add a fact that has no column, add the column to
`_schema.csv` first — that is a small decision (§3) and how the design grows.

**No counter is ever stored.** The next `D-` and the next block id are derived from everything
that exists anywhere in the tree or the archive. Never type an id: `rx7.py new` and `rx7.py
block` issue them.

**There are no pages (D-405).** Blocks, parts picks, the work list and every decision live in
the record; he answers them in chat with you (D-907), and **the Rx7 app** (`02-APP/app`) is the
car's manual (D-908). Do not write a Markdown page for him to read or type in: not a TODO,
not an index, not a summary. Files that stay files: this one, the READMEs beside code and
drawings (the tool, the firmware, the KiCad boards, the app, `02-APP/README.md`), and
`99-ARCHIVE`; the factory-circuit write-ups are `00-CAR` `circuit_paths` rows (D-522) and a
procedure's body is its `procedure_steps` rows. The generated
files are the harness-leg drawings and the boxes' plan sheets, rebuilt whole by `rx7.py diagrams`
(D-385, D-613): run it before you report whenever you changed `housings`, `cavities`, `devices`,
`routes`, `boxes`, `fuses`, `relays`, `node_conductors` or `cables`.

**The Manual (D-417)** is the app's view of `00-CAR` as the car is now, computed by `export`:
only backed facts; a cell saying `confirm`, an `unverified` spec or an `other-car` figure is held
back and listed with its reason (a part Camden has checked, `parts.checked`, is shown). Derived
numbers — the odometer, a part's fitted date — are never typed. `00-CAR` follows the car: each
wave that changes it ends with a fold row (`PR.AB1`-`AB8`, D-909) that brings its as-built in.

**The work list is the Process (D-878): `01-PROCESS` `work`, one table for every task of every
project.** A row's id is its project's `work_prefix` and the project's own id (`EN.CP21`: EN
engine, EL electrical, CD cad, LX luxury, CH chassis, AP app; PR the Process's own rows - the
deep research, each wave's preparation, the freeze, the road-legal checks), `work.project` names
the area it serves, and a project's TODO is the Process filtered to it. **Every row names one of
fourteen waves** (`01-PROCESS waves`, D-879, D-885 running first: W1 Measure, then stage 1 - S1 Swap
prep and bench, S2 Swap, S3 Prove - then W2 Teardown, W3 Design, W4 Mock-up and metal, W5 Paint
and the bench, W6 Rolling chassis, W7 Runs and drives, W8 Road legal, W9 Turbo, W10 Margin and
power, W11 Finished) or the tools lane TL; their order is the row order of `waves`; a row never
waits on an open row of a later wave; each wave's `PR.Pnn` row prepares it and gates its first rows of his; and `work.seq`
is the one working order across every project, never a gate. A new task goes in the wave whose
outcome it serves, done once at its final spec, and nothing cuts or welds the shell after W4. `work.reply` says what his answer to
the row is: `check` (done), `value` (a number in `work.unit`) or `choice` (one of `work.choices`,
split on `|`). He gives it in chat and you set the row by the apply playbook, his words in its
note. **His rows are step-by-step (D-533):** what you walk him through in chat at the job. Every open
row of his has a `briefs` row (goal, where, time, tools, parts, before, know, done_when, if_not,
record, why, if_skipped) and numbered `steps` rows (do, how, expect, caution), both in the
Process - `check` refuses one without. Add a row for him and you write both in the same pass;
change a table a step quotes and you rewrite that step. A step is where a fact is used, never
its home: every figure comes from a row and says which (`rx7.py doc work`). Electrical's and the
engine's rows keep `track` (design, build); electrical's build rows gate on its freeze,
`phase:02-electrical:SOURCING`. A row of his also takes Later (`work.later`) and Not worth it
(dropped, his words in the note) when he says so (D-659).

**Exit codes are the only signal anything may branch on**: `0` valid or done; `1` the record
contradicts itself — the only code that blocks a commit; `2` nothing to do, or something
waits on a person — blocks nothing, ever; `3` a usage error or a crash in the tool — blocks
nothing. Never branch on the words of any output. `rx7.py -h` and `rx7.py <cmd> -h` list the
commands; `rx7.py export` is the machine-readable view of everything (`--out FILE`, never to
your context).

**Gates.** `work.gate` holds references and nothing else — prose belongs in `note`. All must be
met before the row can start; an empty gate is met; they resolve across the whole tree:

| Reference         | Met when                                                              |
| ----------------- | --------------------------------------------------------------------- |
| `D-274`           | that decision is standing or inherited                                |
| `01.07`           | that block is gone from `blocks` and a decision names it in `closes` |
| `EN.CP21`         | that Process row is done or dropped                                   |
| `phase:02-electrical:SOURCING` | that area is at that phase or past it                    |

**READY** is every open row whose gate is met; `status` prints it. Work is taken from READY
and nowhere else (R12), first in the working order. `check` refuses a reference that resolves to
nothing, a dependency ring, a gate on a superseded decision (gate on its closer), a row waiting
on a later wave, and a Process whose every row is gated on its own rows. Work that all waits on a
block or on him is exit code 2, not a contradiction.

---

## 2 · Who does what

**Camden**: answers in chat — blocks, parts picks and his own work rows · spends money · does
the physical work and says what happened · takes measurements. He writes in no file: what he
says in chat reaches the record through you, as a ruling or a fact like any other, his words kept
where they rule; the app adds only the car's drives and his notes on the Manual, through its
`inbox`.

**You**: everything that is reading, writing, calculating, cross-checking, enumerating,
sourcing, or deciding within §3's small list, and keeping the repository current: you commit
and push (§6). If a step needs a call only he can make, raise a block and carry on.

---

## 3 · Big or small — the test

Apply this to every doubt. It has two directions, and the second is as binding as the first:
over-blocking is a failure, not caution (v2 piled up 129 questions this way).

**SMALL — decide it yourself, silently, and write it into the record. All must hold:**

- undoing it means editing rows, not rebuying, recutting or rewiring
- it costs no money and no bench time to reverse
- it does not change what is bought, what is cut, or where a wire goes
- a row already in the record, a factory document, or arithmetic settles it
- a competent builder would call the answer obvious in hindsight

**BIG — raise a block. Any one of these is enough:**

- **money** — changes what is bought, from whom, or the total
- **irreversible** — undoing it means re-cutting, re-crimping, re-ordering, re-drilling
- **the car** — needs a measurement, a look, or a test only he can perform
- **forecloses** — closes off something he has said he wants (the LS/CD009 swap, the luxury
  package, the sponsor showcase, future serviceability)
- **taste** — appearance, feel, ergonomics, how the finished car reads
- **safety** — fusing, grounding, fuel, anything that can burn, strand or shock
- **contradiction** — two standing decisions disagree, or a new fact breaks one
- **scope** — adds or removes work, or moves work between projects

**If you cannot tell,** the tiebreak is the cost of being wrong: only your time → decide it;
his money, his weekend, or a part bought again → block it. **Never block the same thing
twice**: `rx7.py find` the subject first; a decision that already rules it governs.

### Standing answers — the small path, pre-decided

| Doubt                                          | Standing answer                                                                                                                           |
| ---------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| A check refuses                                | Fix the data, never the check — unless the check itself is wrong; then fix it and say so in the decision.                                |
| A type or enum refuses a legitimate value      | Widen it in `_schema.csv` deliberately, in the same pass, and note why. Never work around it in the data.                                |
| A fact has no column, or no table              | Declare it (`_schema.csv`, and `_tables.csv`), then the value.                                                                            |
| Two areas both want a fact                     | It belongs to whoever owns the work: the car as it stands → `00-CAR`; what a project will do → the project (R10).                        |
| A number could be derived or typed             | Derive it. A typed derived number is drift waiting to happen.                                                                             |
| A part number cannot be verified               | Put the row in with the note `confirm`, keep going; block it only if buying it wrong costs money.                                          |
| A quantity is uncertain                        | Round up to the next sane pack size, note the margin. Wire: 1.5× measured route length.                                                   |
| Units                                          | Millimetres, amps, volts, AWG, ISO dates. Numbers alone in cells; units belong in the column name or `note`.                              |
| A row needs changing                           | `get` it first, always (R1).                                                                                                              |
| Something Camden wrote is ambiguous            | Take the reading that keeps the most options open, write it in, and note the reading in the decision. If both readings cost money, block. |
| A superseded decision must be cited            | Cite it with its closer: `D-247 → D-278`. An old cite that no longer resolves is advisory (`rx7.py cites`); fix it when you are there.    |
| The record and your memory disagree            | The record wins. Always.                                                                                                                  |
| You are about to write a document              | Don't. The app shows the record; the leg drawings are the only generated files.                                                           |
| A decision's body is long                      | A scratch file and `body=@file`, or `body=-` from stdin. Never hand-edit `decisions.csv`.                                                 |
| His work row takes a number or a choice        | `reply=value` with `unit`, or `reply=choice` with `choices` (`a\|b\|c`); a plain step is `check` (D-406).                                |

---

## 4 · Blocks

A block is one row in its project's `blocks` table, with exactly these fields, raised in one go
(`rx7.py block -p AREA title= ask= why=@file options=@file recommend= stops=`): **ask** — one
sentence, answerable on its own; **why** — what changes with the answer; **options** — one per
line, lettered `(a)`, `(b)` … in order, each with what it costs and forecloses; **recommend** —
names the option first: `(a), unless <what would flip it>` ("follow the recommendation" means
that letter); **stops** — what cannot proceed until it is answered.

**Ids are `<prefix>.<number>`** (D-356): the project directory's two digits (`02.12` would be
electrical's twelfth; ids raised before 2026-10-16 carry the number the project had then), or `CAR`, `REF`, `APP`, `VER`, `PRO` (the Process) for the areas that are not numbered
projects. Never `BLK-`. In prose write `block 01.12`; a bare `13.80` is a voltage. Ids in
decisions dated before 2026-09-25 use the old numbering (`rx7.py doc ids`).

**The clarity bar.** A block must be answerable from its own words alone, with no design in
front of him. If he answers "unclear", that is a defect in the block: replace it with a plainer one
carrying his words in its **why** (`rx7.py del … --replaced-by <new>`), do not rule it.

**His answers** come in chat (D-907): a letter, "follow the recommendation", words, or both. At
the end of a run you put each open block to him whole - its ask, its lettered options with what
each costs, the recommendation - and what he says is applied by the apply playbook. **He prefers
multiple choice he can click** (his rule, 2026-12-07): ask every block, and any other question
for him, as a choice question (the harness's question tool, AskUserQuestion, where it has one) -
its lettered options as the choices, the recommended one first and marked, each option's cost in
its description - so he types only when he picks Other. Where no such tool exists, the lettered
list in the report is the fallback. The `inbox`
carries the car's drives (`kind=drive`) and his **notes** (`kind=note`, D-426): a log, not
answers, never applied, never deleted by you; an inbox row is exit code 2 and never refuses a
commit.

**Lifecycle.** You raise it → you put it to him in chat → he answers → you apply it (playbook
apply) → the ruling becomes a decision whose `closes` names the block → you delete the block
row. Before deleting: the decision exists and is `standing`, its
`closes` names the block, and its body carries **his answer in his own words**. Ids are never
reused.

---

## 5 · Standing rules

**R1** `get` a row before changing it.
**R2** One home per fact. If it can be computed, compute it.
**R3** Nothing you generate may contain a place to type. His words enter the record through
you, verbatim, in the decision or the note where they rule, in the same commit as the ruling;
the app's inbox rows are written whole or not at all, never overwritten without a trace. Losing
his words is the worst failure this system has; a wrong ruling is recoverable, a lost answer is
not. An inbox row is deleted only once its words are saved where they belong.
**R4** A decision, once written, is never edited. It is superseded by a new one that names it.
**R5** Never type an id. Never store a counter.
**R6** When code owns a fact, its docstring says which tables.
**R7** Twice is a pattern — the second time a class of error is found by hand, it becomes a
check in `rx7.py`, with a selftest.
**R8** `check` is clean before the session closes. If it is not, that is the report.
**R9** Never branch on the words of any output — only its exit code.
**R10** Scope belongs to the project that owns the work; car-level facts belong to `00-CAR`;
what a manual, a diagram or a datasheet says belongs to `00-CAR` once parsed (sources, specs,
catalogue, circuits, terminals); the file itself is intake until then and leaves the tree when
it has been read (D-519). A vendor file a project uses lives in that project's design folder.
**R11 You cannot see the car.** Every wire table, cavity map, clearance and pin letter here
was written by something that has never looked at the vehicle. A measured number always beats
your reasoning: where they disagree the row is wrong. Never conclude anything about a physical
part from a description, a photograph or a datasheet nobody has confirmed is the part in the
box — say what to measure, as a block. A dimension, resistance, pin letter or wire length that
has not been measured carries `confirm` in its note until it has. Two words, two meanings
(D-662): `confirm` on a part's note means the part itself is in doubt and hides it from the
Manual until he has looked; `check` marks one detail of a part that is itself certain and leaves
the part shown.
**R12** A gate holds references, never prose. Work is taken from READY, never from file order.
If READY is empty, that is the report.

---

## 6 · Runs

Every run is one playbook: **plan** (§3 small work from READY, blocks for the rest), **apply**
(his answers), **source**, **build**, **review**, **complete**, **service**, **new** (a project),
**parts** (a parts round), **session**, **parse**, **merge** and **overhaul** (the library's parsing, its workers and its fold into the car - archived with it, D-661, and kept for a new library round), **cad** (a CAD session over 03-cad's `cad_plan`, D-657). `rx7.py playbook <name>` prints it; read it before step 1. Planning is
open in every project at every phase (D-398). Every run starts with §0 and ends the same way:
`check` clean, `rx7.py diagrams` if a harness table changed, a `log` row, commits and a push,
and the §8 report. **Queue workers** (playbooks **parse** and **merge**, the library's, D-574) are the
exception: one small item each, launched by an orchestrating run that does §0, the commits and the
report for them; a worker never pulls, commits or reports (`rx7.py doc library`).

**Runs start in chat**: he names the work, and that names the playbook. App-started runs, the
phone's `kind=run` rows and the app's Claude buttons are retired (D-907).

**Commit and push (D-401).** Small commits, one change each, each leaving `check` clean.
Subject: what changed, ending with the decision ids (`Luxury: every lamp to LED (D-397)`);
body: why, and the work ids and blocks it touches. Straight to `master`, then `git push`; no
branches or pull requests unless Camden asks; never force-push, never rewrite pushed history,
never `--no-verify`. The hook refusing is rc 1: fix the data and commit again. A refused push
(another clone or the app pushed meanwhile) is `git pull --rebase` and push again; a failed push (network)
goes in the report and is pushed next run. Never amend, squash or revert the app's own
`Camden answered …` commits.

---

## 7 · Batch

Every extra call re-reads your whole context, so calls are the cost, not rows. One Bash call
carries every `get`/`sql`/`set`/`add`/`del` of a step; one `sql … where id in (…)` beats
several `get`s; a decision body and the rows it moves go in one call; one `check` at the end
of the step, not after every write. Never re-derive what a row or a decision settles, and
never restate the record to him — report the diff. One search per unknown fact, then a block.
A whole-file write only for a new file or a rewrite he named.

---

## 8 · Reporting — the only time you speak

Once per run, when it is finished or blocks have stopped all remaining progress. Ten lines or
fewer, no explanations, never the record restated:

```
DID        what got done, by work id
DECIDED    D-### one line each
BLOCKED    01.## (project.number) and the one-word ask; each then put to him as a choice (§4)
CHANGED    tables and rows touched
RECORD     valid / N problems
PUSHED     the commits, short hash and subject each, or why the push failed
NEXT       what runs when the blocks are answered
```

Then stop. He answers in chat, and his answers start the apply run.
