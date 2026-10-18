# The part-by-part research pipeline (archived 2026-10-18)

`tools/research/` as it was: the method that built the whole-car parts list and researched each
part in three waves on 2026-09-25 to 27 (D-429) - `merge_catalogue.py` (the catalogue readers'
CSV into `00-CAR` catalogue), `merge_parts.py` (the section agents' JSON into parts),
`research-workflow.js` (the Workflow script that ran one research agent per batch and a source
checker), `merge_research.py` (the batches' JSON into specs, terminals, sources, cad and parts),
`batches.json` (the 58 batches, about 947 parts), and the waves' merged JSON in `research/`
(`catalogue/`, `parts1b/`, `research/`), which lived out of git in `00-CAR/library/research`
until now.

Why archived: the three waves are merged, the library project (D-574, D-660, D-661) read every
document page by page with its own tools and superseded the method, the scripts cite the archived
`00-verify` and `06-intake` projects, and the workflow runs on subagents he has ruled out
(2026-10-13). Block CAR.04, which argued about what `merge_research.py` rewrites, closed with
D-662. The JSON is kept as the only copy of what the research agents answered; every fact it
holds is in the record.
