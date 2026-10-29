"""Stage 02 - the plan proven on paper and in CAD (D-625, D-651): Claude's rows, in working order.

Each is kept as it stands; the gates that named M01 now name the readings that replaced it (D-659).
Two rows are new: the TE drawings (was M03's item 15) and a search for the FB manual pedal box - both
work on a computer, so they are Claude's.
"""
from common import B, close, keep, row, stage

S = stage("02", "Prove the plan on paper and in CAD - Claude's design rows")

BAY = "M10 M11 M12 M15 M16 M17 M18 M19"

keep("CD03", st=S)
keep("CD01", st=S, gate=BAY, note_add="D-659: waits on the single bay readings that replaced M01's open questions")
row("DL01", "Download TE's customer drawings for the five HDP20 parts into 03-cad's library", st=S, owner="agent", zone="wiring",
    note="Was M03's item 15 (D-659): HDP24-24-21PE, HDP26-24-21SE, HDP26-24-29SE, HDP24-24-31PE and HDP26-24-31SE, from te.com (each part's page, Documents, Customer Drawing) into 02-PROJECTS/03-cad/model/library/electrical/deutsch-hdp20-drawings-te - electrical Y79. If te.com refuses a script, a block asks Camden to click the five links")
keep("DS02", st=S)
keep("BP04", st=S)
keep("BP07", st=S)
keep("BP08", st=S)
keep("DS03", st=S)
keep("DS07", st=S, gate="M15 M16 M17 CD01 CD02 CD03 DS14", note_add="D-659: M01 replaced by the readings it needed")
keep("DS14", st=S)
keep("DR04", st=S, gate="M17 M18 CD02 DR01", note_add="D-659: M01 replaced by the readings it needed")
keep("BP10", st=S, gate="CD03 M24", note_add="D-659: also reads the pedal space (M24)")
row("J7", "Find a 1981-85 FB manual car's clutch pedal box and master for sale - yards, RX7Club classifieds, eBay - with prices and photos", st=S, owner="agent", zone="trans",
    gate="BP10",
    note="D-659: the clutch parts CL02 and CL03 come from a manual FB (D-641); finding one is computer work. Each find is a sightings-style lead with its link, price, and whether the pivot bolt and clutch switch come with it")
keep("J6", st=S)
keep("K5", st=S)
keep("K7", st=S)
keep("CD05", st=S)
keep("BP09", st=S, gate="DS14")
keep("DR02", st=S)
keep("DR03", st=S)
keep("CD06", st=S)
keep("CF1", st=S)
keep("SR04", st=S, gate="BP07 DS03 DR04 BP08 BP10 DS07 BP09 J7")
keep("DS10", st=S)
keep("RV1", st=S)

keep("SL01", st=S, note_add="Placed in the stage files 2026-10-18 (D-664's pricing row)")
