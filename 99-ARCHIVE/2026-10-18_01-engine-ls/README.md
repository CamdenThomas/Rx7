# The engine project's four LS tables (archived 2026-10-18, D-664)

`ls_devices`, `ls_wires`, `ls_cavities` and `ls_lines` were the backwards design of the LS and
CD009 engine leg and the LS's plumbing (D-394, D-444, D-456, D-506, D-507, D-628): every device
on the LS, its wires, the cavity each crossing conductor took on the PMU box's three circulars,
and every fluid line. The engine became the Miata BP on 2026-10-17 (D-629); D-645 kept these as
reference, and the deep scan of 2026-10-18 moved them here on his word (D-664) because nothing
live reads them. Their successors: 01-engine `bp_devices` and `ecu_pins`, and 02-electrical
`cavities` on L1-E1 to L1-E3 (D-653); the BP's lines are planned in DR02's CAD pass.

The rows are as they were, with their schema in `data/_schema.csv`. The engine's `options`,
`yards` and `sightings` stay live in `02-PROJECTS/01-engine` (their axle and ECU rows serve the
turbo stage, 00-CAR planned P-010). Decisions that cite these tables are unchanged and read as
history.
