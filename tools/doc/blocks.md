# Blocks, in full (was CLAUDE.md §4)

A block is **one row in its project's `blocks` table**, and only what is still open is
there. He answers each in chat, put to him as a choice question with every option a click
(CLAUDE.md §4, D-907). A block has exactly these fields, and `check` refuses one missing any:

```
id         01.07                        issued by rx7.py block, never typed
title      A short title
opened     2026-09-21
ask        One sentence, answerable on its own.
why        What changes depending on the answer.
options    (a) … — what it costs, what it forecloses
           (b) … — what it costs, what it forecloses      one per line, lettered in order
recommend  (a), unless <the thing that would flip it>.  name the option first: his
                                                          "follow the recommendation" means it
stops      What cannot proceed until this is answered.
```

Raise it in one go, every field at once (`rx7.py block -p AREA ask=… why=@why.txt
options=@opts.txt recommend=… stops=…`). Long fields go through `@file`. Never raise a block
that asks him to weigh a list the agent has not produced yet: do the research row first.

**Block ids are `<project>.<number>`** (D-356): `02.12` is the twelfth block raised for
`02-PROJECTS/02-electrical`, `04.07` the seventh for `04-luxury` (since 2026-10-16, D-618; before
it electrical's were `01.NN`, `rx7.py doc ids`). The prefix is the project
directory's two-digit number; `00-CAR` and `02-APP` use `CAR` and `APP`, because they are not
numbered projects (the archived `01-REFERENCE` and `00-verify` used `REF` and `VER`). Never
`BLK-`: this car's factory diagrams already use `B-12` and `D-01` as component codes, and an id
family must never share a namespace with the subject matter. And because a bare `13.80` in
prose is a voltage, a block id is only recognised as structure — a `blocks` key, `closes`, a
gate. In prose write it as `block 01.07` or in backticks. The renumberings are `rx7.py doc ids`.

**The clarity bar.** A block must be answerable from its own words alone, with no design in
front of him — the same three-isolated-workers standard as everything else. If he answers
"unclear — <what is missing>", that is a defect in the block: sharpen it, do not rule it.

**His answers (D-907).** He answers in chat. At the end of a run every open block is put to
him as a choice question - the harness's question tool (AskUserQuestion) where it has one -
its lettered options as the choices, the recommended one first and marked, each option's cost
in its description, so he clicks and types only when he picks Other (his rule, 2026-12-07);
where there is no such tool, the lettered list in the report. What he says - a letter,
"follow the recommendation", words, or both - is applied by the apply playbook, his words
quoted in full in the decision's body. Parts picks and his own work rows are answered the same
way. The `inbox` carries what the app still writes: in `00-CAR`, the Manual's Log drive and
Set odo (`kind=drive`: the choice is the odometer, target `drive-<when>` or `odo-<when>`), and
his notes. Until AP.RT1 retires the app's build screens, an answer it still saves there (a
block's, a pick's, a work row's, a request for a run) is applied the same way and never lost
(R3). An inbox row is exit code **2**. It never refuses a commit.

**His notes are not answers (D-426).** A `kind=note` row in `00-CAR`'s inbox (target
`note-<when>`) is a note he made on words he selected in the Manual. Its `context` holds
`where:`, `page:` and `selected:`. It is a log he keeps while the Manual is being dialled in:
no run applies it or deletes it, `inbox` and `status` do not count it as waiting, and only he
removes one, from the Notes page. Read notes as leads when you work on the Manual, and act on
one only when he asks.

**Lifecycle.** You raise it → he answers in chat → `rx7.py inbox` shows his words → you
apply it through the record (the apply playbook) → the ruling becomes a decision whose
`closes` names the block → **you delete the block row, and any inbox row of his for it.** Before deleting,
confirm three things: the decision exists and is `standing`, its `closes` names the block,
and its body carries **his answer in his own words**. If any of those is missing, finish the
job instead of deleting; `rx7.py del` refuses a block no standing decision closes and an inbox
row whose words are saved nowhere. `check` refuses a block that a standing decision already
closes. Ids are never reused — `rx7.py block` derives the next number from the decisions and
the retired terms as well as the table, so a deleted 01.05 can never come back as something
else.

**A block that came back unclear is replaced, not ruled.** Raise the new, plainer block
first, carry his words into its **why** so nothing he typed is lost, then delete the old
block (and any inbox row of his for it) (`rx7.py del AREA blocks OLD --replaced-by NEW` retires the old id).
If his answer contained a question for you, answer it in the new block's why, then ask only
the part that actually needs him.
