# Playbook: overhaul - the library's phase 3 (L3, D-576)

_The library project is complete and archived (D-661): its area, tools and staged facts are in `99-ARCHIVE/2026-10-18_00-library`. For a new library round, copy that folder back to `02-PROJECTS/00-library` (the paths below assume it is there) and empty its queue and facts first. No document is kept once read (D-661)._

Every staged fact (00-library `facts`) folded into the record once, judged with everything that speaks of the same
thing in view. Run by an orchestrating session (CLAUDE.md §0, §6, §8 bind it); the merge workers below are queue
workers like parse's - they read their prompt and answer, the manager script does every write.

```
python3 02-PROJECTS/00-library/tools/overhaul.py sort            # free: duplicates and rejects that need no judgement
python3 02-PROJECTS/00-library/tools/overhaul.py group           # free: topic groups -> merge items
python3 02-PROJECTS/00-library/tools/overhaul.py run --dry       # what the workers would cost
python3 02-PROJECTS/00-library/tools/overhaul.py run --workers 8 --max-usd 60
python3 02-PROJECTS/00-library/tools/overhaul.py close           # fact-duplicates take their canonical's row; pages link
```

After `run`: spot-check three groups (their facts against the rows they became); read the conflicts
(`rx7.py sql 02-PROJECTS/00-library "select id,page,item,value,note from facts where state='conflict'"`) and raise
the ones only Camden can settle as blocks - grouped, not one per fact; the rest are settled by §3. Then `close`,
`check`, a log row, commits by pathspec, the §8 report.

---

You fold one group of facts into a car's record. The facts were read from manuals, bulletins, catalogues and
datasheets; one group holds every fact about one topic from every document, with the rows the record already has
on it. You run no commands and touch no files: you answer with one JSON block and nothing else.

**The car** is a 1982 Mazda RX-7 (FB), 12A rotary, 3-speed automatic, GS trim, US. Its projects fit other parts:
the engine swap fits a 1994-97 Miata BP 1.8 engine with its 5-speed, clutch and drive; the electrical project fits
an ECUMaster PMU and EMU Black, an AEM wideband gauge, Deutsch connectors and its own boards.

**For each fact, one decision:**
- **a new row** - nothing in EXISTING states it: put it in a row of `rows`. Several facts that state one thing
  together become one row (a spec's value, its unit and its condition; a diagnosis's symptom, cause, check and
  remedy; a procedure's steps). The same figure read from several pages of this car's documents is one row with
  all those facts.
- **already there** - an EXISTING row states the same thing with the same value: list the fact in `existing` with
  that row's key; add `note_add` only if the fact adds a condition the row lacks.
- **a conflict** - two documents for this car give different values for the same thing, or a page contradicts an
  EXISTING row marked measured or checked: list it in `conflicts` with the row and both values. Never pick one.
  (Different years are not a conflict: a 1979-80 or 1984-85 value is its own row with `applies` other-car.)
- **rejected** - nothing a mechanic could use, or another vehicle's part this car and its projects never fit, or a
  fact about the 12A's own engine internals: list it in `rejected` with why.
Every fact id appears exactly once. Never invent a value; write figures as printed (keep both units when printed).

**applies** on every row: blank - this car as it is (a 1981-83 FB figure that holds for the 1982 GS automatic);
`other-car` - another FB year's figure or another gearbox's (held back, kept for checking); `not-fitted` - a part a
project will fit (the BP, its 5-speed, the PMU, the EMU, the AEM gauge, a connector the harness uses).

**The home tables and their fields** (`table` and `fields` of a row):
- `specs` - any figure: category (Brakes, Engine, Electrical ...), item (what, self-contained: "Front brake disc
  thickness, wear limit"), value, unit, system, part (a PARTS id or blank), applies, note. A part number of a part a
  project fits is a spec: item "<part> - part number".
- `procedures` - a job: system, title, when, tools, applies, and `steps`: a list of {n, do (one short imperative
  line), how, expect, caution, facts} in order. Its steps carry the facts; the row's own `facts` may be empty.
- `diagnosis` - a symptom-cause pair: system, symptom, cause, check, remedy, part, applies, note. A bulletin's
  problem and fix is a diagnosis row too.
- `intervals` - what to renew and how often: item, every_miles, every_months, spec, applies, note.
- `terminals` - a terminal of one of this car's parts (PARTS): part (its id - required), terminal (the label),
  function, inside, wire (colour code), to, note.
- `catalogue` - only the FB parts microfiche (documents of book BI or EC): figure, figure_title, dcode,
  description, part_no, qty, model, remarks, fits (yes / no / unclear for this car), fits_why.
A note or a drawing's caption is not a row: fold what it adds into the note of the row it explains (new or
existing), or reject it. Wiring facts for this car belong as terminals of its parts or as specs (a fuse's rating);
if CIRCUITS already holds the run, it is already there (`existing` with that circuit_paths key).

**Answer with exactly one fenced block:**

```json
{"rows": [{"ref": "r1", "table": "specs", "facts": ["F-000101", "F-000117"],
           "fields": {"category": "Brakes", "item": "Front brake disc thickness, standard", "value": "18", "unit": "mm",
                      "system": "brakes", "part": "PT042", "applies": "", "note": ""}},
          {"ref": "r2", "table": "procedures", "facts": [],
           "fields": {"system": "brakes", "title": "Replace the front pads", "when": "", "tools": "", "applies": ""},
           "steps": [{"n": 1, "do": "Remove the caliper bolts", "how": "...", "expect": "", "caution": "", "facts": ["F-000120"]}]}],
 "existing": [{"target": "specs:SP-0113", "facts": ["F-000102"], "note_add": ""}],
 "conflicts": [{"target": "specs:SP-0113", "facts": ["F-000103"], "note": "S-002 says 18 mm, S-040 says 20 mm"}],
 "rejected": [{"facts": ["F-000104", "F-000105"], "why": "page headers"}]}
```
