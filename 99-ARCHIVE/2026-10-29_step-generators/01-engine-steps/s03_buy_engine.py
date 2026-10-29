"""Stage 03 - the plan ruled proven, the tools in, the engine bought and brought home (D-651, D-658).

BR01 was every tool in one row and BR09 the purchase with the delivery inspection: now one row per
tool and one per step of getting the crate home (D-659). Pricing the tools is computer work - Claude's.
"""
from common import B, keep, row, stage

S = stage("03", "Rule the plan proven, get the tools, buy the engine and bring it home")

row("VL1", "The verification limit: rule the plan proven - when this is ticked, buying the engine (BR09) opens", st=S,
    gate="RV1 M10 M11 M12 M15 M16 M17 M18 M19 M21 M22 M23 M24 DS12",
    note="D-651, D-656, D-658. Tick it only when all of these hold: (1) every W1 and W2 design row is done (RV1's gate); (2) RV1's review left no open Blocker or Major finding; (3) every clearance in CD06 is a number with a margin larger than the uncertainty of its inputs - 15 mm where a dimension is a forum or scan figure, 5 mm where it is measured or Mazda's; (4) nothing that decides a purchase or a cut still says confirm, except what only the parts in hand can settle - and each of those is a risks row with a fallback; (5) the W1 and W2 budget is a query with no unpriced row in the W1 cart (DS10, electrical Y86); (8) your own measurements are in (stage 01)",
    brief=B("You rule that the swap is proven on paper and in CAD well enough to spend about $1,850 plus freight on the engine.",
            where="Desk - the app", time="30 min to read the review",
            know=["The engine is JDM Alliance BP-711698, about 61,000 miles, $1,849 plus freight about $300-450 [parts EN01, EN02]",
                  "Buying comes before the freeze on purpose: the engine in hand makes the CAD exact (D-629) [BR09]",
                  "The risks only the parts can settle each have a fallback and a ceiling; the medium-odds ones total about $1,500, held as contingency (D-656) [risks]"],
            why="Opens BR09 (buy the engine). Everything after stage 03 waits on the engine in hand.",
            done_when="You have read RV1's review summary in the app and agree each of the six criteria holds.",
            if_not="Say which criterion fails in the words and answer 'not done': Claude turns it into a row or a block.",
            record="Done, or not done with which criterion.",
            if_skipped="Not worth it here means buying the engine without the proof (D-651 undone): BR09 opens now, and any clearance problem is found with the engine in hand - the risks' fallbacks (about $1,500) become likely costs, not contingency."),
    steps=[("Open RV1's review", "In the app, TODO, row RV1: its result and the findings it raised"),
           ("Check the six criteria", "Read the note's list (1) to (5) and (8); each should be shown met in RV1's result"),
           ("Tick it", "Done when every criterion holds")])

row("SR06", "Price the tools online: the engine stand, a hoist and leveler (rent and buy), a crane scale, a compression tester with a remote starter switch, two torque wrenches - each a link, a price and the cheapest good option", st=S, owner="agent",
    note="D-659: was BR01's estimate note (no Fort Collins price list was found online; Best Rental and Home Depot's rental desk). Writes the links and prices into parts TL01's note and each tool row's brief before VL1 is ticked · 2026-10-29 done: the prices are on TL01's note with sources S-708 to S-711; the hoist and leveler's prices were not found online - rented when needed")

row("BR01", "Buy an engine stand that holds at least 750 lb, with a four-arm head", st=S, gate="VL1 SR06",
    brief=B("An engine stand is at home, assembled, ready for the BP.",
            where="Online or a parts store (Harbor Freight, Northern Tool)", time="1 h to buy and assemble",
            know=["The BP dressed is about 275-320 lb with flywheel and clutch [00-CAR SP-1881]",
                  "The stand is bought, not rented: it holds the BP for weeks (D-641) [parts TL01]",
                  "Claude's links and prices are in parts TL01's note [SR06]"],
            why="The engine is serviced on it (stage 08) and the gearbox separated from it (BD26, BD27).",
            done_when="The stand is assembled and its head turns and locks.",
            record="Done; the price paid in the words.",
            if_skipped="The engine is serviced on its pallet or a sturdy bench: the belt look (BD03) and the oil-pressure tee (RB04) are harder, and the stand-mounted pre-lube (RB08) is done on the pallet instead."),
    steps=[("Buy it", "750 lb or 1,000 lb rating, four arms, a 360-degree head with a lock pin; about $60-100 (TL01)"),
           ("Assemble it", "Every bolt tight; the casters on", "The head turns and the pin locks it")])

row("BR13", "Buy a compression tester with a 14 mm plug adapter, and a remote starter switch", st=S, gate="VL1 SR06",
    brief=B("You have a compression gauge that threads into the BP's plug holes and a switch to crank the starter from beside the engine.",
            where="Parts store or online", time="30 min",
            know=["The BP's plugs are NGK BKR5E-11 (14 mm thread) [00-CAR SP-1894]",
                  "Compression standard 182 psi, minimum 128 psi, at most 28 psi between cylinders, at 300 rpm [00-CAR SP-1883]"],
            why="BD01's compression test is the first check that the engine is what the listing says (RK01) before money goes into the car.",
            done_when="Both in hand: a screw-in compression gauge reading to at least 300 psi with a 14 mm adapter, and a remote starter switch with two clips.",
            record="Done; prices in the words.",
            if_skipped="BD01 is done by a shop or a friend's tester; without it there is no check of the engine before the car is changed - RK01 (a bad engine found late) becomes much more costly."),
    steps=[("Buy the compression tester", "Screw-in hose type, 0-300 psi, with a 14 mm M14 x 1.25 adapter; about $30-50"),
           ("Buy a remote starter switch", "Two clips, one to the battery positive, one to the starter's small terminal; about $15")])

row("BR14", "Get two torque wrenches - a 3/8 in for 10-60 N·m and a 1/2 in for 40-150 N·m", st=S, gate="VL1", reply="choice",
    choices="bought|already have them|borrowed",
    brief=B("You have torque wrenches covering every torque the swap uses.",
            where="Parts store, or your own toolbox", time="30 min",
            know=["Small torques: plugs 18 N·m, thermostat housing 19-25 N·m, oil pan bolts 7.9-10.7 N·m [00-CAR SP-1894, SP-1892, SP-1888]",
                  "Large torques: engine-to-gearbox bolts 64-89 N·m, flywheel bolts 97-102 N·m, PPF bolts 104-123 N·m [00-CAR SP-1905, SP-1891]"],
            why="Every bolt in stages 08 and 12 is tightened to Mazda's figure.",
            done_when="Both wrenches are in the toolbox.", record="Pick bought, already have them, or borrowed.",
            if_skipped="Bolts are tightened by feel; a stripped aluminium thread (the thermostat housing, the oil pan) is the common result."),
    steps=[("Check your toolbox", "A click-type 3/8 in drive covering about 10-60 N·m and a 1/2 in covering about 40-150 N·m"),
           ("Buy or borrow what is missing", "Parts stores lend them against a deposit")])

row("BR15", "Buy a hanging crane scale, 500 lb or more, to weigh the engine and gearbox on the hoist", st=S, gate="VL1 SR06",
    brief=B("You can weigh the engine and the gearbox hanging from the hoist.", where="Online", time="15 min",
            know=["The BP's dressed weight is a published range, 275-320 lb, not a measurement [00-CAR SP-1881]",
                  "The front springs are ruled from the weights (DS09) [DS09]"],
            why="BD15 weighs the engine and gearbox; DS09 rules the front springs from it.",
            done_when="A crane scale of 500 lb or more is in hand (about $20-35).", record="Done; price in the words.",
            if_skipped="DS09 rules the springs from the published 275-320 lb; the spring check moves to the corner balance in W2 (TU05, DS13), where a wrong guess costs a spring change then (CP10)."),
    steps=[("Buy it", "A hanging digital crane scale, 500 lb (or 300 kg) or more, with a hook at each end")])

row("BR16", "Book a 2-ton folding hoist and an engine leveler for the day the engine comes home", st=S, gate="VL1 SR06",
    brief=B("A hoist and a leveler are at home on the delivery day.",
            where="A rental desk (Home Depot, Best Rental) or bought and resold", time="30 min to book; collect on the day",
            know=["The hoist is needed three times: the BP off the truck, the 12A out, the BP in [BR01's old note]",
                  "Bought (about $200-280, then resold) or rented each time (about $30-120 a day); Claude's prices are in TL01's note [parts TL01, SR06]"],
            why="BR11 unloads the crate with it; BD26 and BD27 separate the gearbox and put the engine on the stand the same day.",
            done_when="The hoist and leveler are booked for the pick-up day (or bought).",
            record="Done; rented or bought, and the price, in the words.",
            if_skipped="The crate is unloaded by hand with helpers (the engine and gearbox together weigh about 350-400 lb - four strong people) and the stand job waits for a hoist."),
    steps=[("Choose rent or buy", "Three uses over months: buying and reselling often costs less than three rentals (TL01)"),
           ("Book it", "For the day after the crate reaches the terminal (BR10)")])

row("BR17", "Line up a pickup truck or a trailer for collecting the crate at the freight terminal", st=S, gate="VL1", reply="choice",
    choices="my own truck|borrowed truck or trailer|rental truck|delivery to the house instead",
    brief=B("You have a way to bring a 400-500 lb crate home from the freight terminal.",
            where="Phone", time="30 min",
            know=["Freight to a terminal is the cheap side; residential delivery with a liftgate costs more (D-649) [parts EN02]",
                  "The engine with its 5-speed bolted on, on a pallet, is about 350-400 lb plus the crate [00-CAR SP-1881, parts EN01]"],
            why="BR10 collects the crate; the terminal's forklift loads it into the truck bed.",
            done_when="A truck or trailer is lined up for the collection day, or you chose house delivery.",
            record="Pick the choice.",
            if_skipped="House delivery with a liftgate is chosen at BR09 instead - about $100-150 more on the freight (EN02)."),
    steps=[("Pick the vehicle", "A full-size pickup bed or a utility trailer rated over 1,000 lb; ratchet straps"),
           ("Fix the day", "After BR09, when the seller gives the ship date")])

row("BR09", "Order the engine package: JDM Alliance BP-711698 (or a cheaper one found), freight to the Fort Collins terminal", st=S,
    gate="VL1",
    note="Bought before the freeze on purpose (D-629). D-651: waits on the verification limit (VL1). D-658: the seller is not called; year, starter, slave, flywheel/clutch, compression and freight type are read at delivery (BD21, BD22, BD01)",
    brief=B("The engine package is paid for and its freight booked to the terminal.",
            where="Phone or the seller's website", time="30 min",
            know=["JDM Alliance LA, (442) 888-0318; serial BP-711698, about 61,000 miles, non-VVT; ECU and harness not included [parts EN01]",
                  "The warranty needs a certified mechanic's install and ASE papers, so a home install has none [BP01]",
                  "Freight is LTL, about $300-450; a terminal pickup is cheaper than a liftgate (D-649) [parts EN02]"],
            why="Every row from stage 04 on waits on the engine in hand.",
            done_when="Paid, with an order confirmation and the freight terminal's name and address.",
            if_not="If the listing is gone, say so: Claude finds the next-best listing (BP-era, 5-speed, with photos) before you buy.",
            record="Done; the price paid, freight cost and the terminal in the words.",
            if_skipped="The swap stops here: no engine, no stage 04 onward."),
    steps=[("Check the listing is live", "jdmalliancela.com, serial BP-711698"),
           ("Order it", "Ask for freight to the nearest Fort Collins terminal (or house delivery if BR17 says so); ask for the tracking number"),
           ("Keep the papers", "The order confirmation and the bill of lading's number")])

row("BR10", "Collect the crate at the terminal: inspect it before signing, and write any damage on the delivery receipt", st=S,
    gate="BR09 BR17",
    brief=B("The crate is home, and any damage is written on the carrier's receipt before you signed.",
            where="The freight terminal", time="2 h with the drive",
            tools=["The truck or trailer (BR17)", "Ratchet straps, four", "Phone camera"],
            know=["The carrier's insurance is the only cover; damage must be noted before signing [BR09's old note]",
                  "The listing photos show the 5-speed bolted on, the exhaust manifold and heat shield, alternator, A/C compressor and power-steering pump on the engine [BP01]"],
            why="Brings the engine home (BR11); a damage note keeps a claim open.",
            done_when="The crate is strapped down in the truck and the receipt is signed with any damage noted.",
            if_not="If anything is broken or missing - a cracked housing, a snapped sensor - photograph it, write it on the receipt in plain words ('cracked bellhousing, left side'), then sign.",
            record="Done; damage or 'no damage' in the words, photo names.",
            if_skipped="Not worth it would mean the crate is delivered to the house instead (BR17's last choice)."),
    steps=[("Look before signing", "Walk round the crate; open a slat if the terminal lets you; look at the bellhousing, the sensors and the oil pan"),
           ("Photograph it", "Each side of the crate and anything damaged"),
           ("Sign with notes", "Damage written on the receipt first, then sign"),
           ("Strap it down", "Four straps over the pallet, not over the engine's sensors", "", "Never ride the crate loose: 400 lb sliding in a bed breaks the tailgate")])

row("BR11", "Unload the crate at home and take the engine and gearbox off the pallet with the hoist", st=S, gate="BR10 BR16",
    brief=B("The engine and gearbox hang safely from the hoist, or sit on the floor on blocks, off the pallet.",
            where="Garage", time="1-2 h, two people",
            tools=["Hoist and leveler (BR16)", "A lifting chain or engine sling rated 1 ton", "Wood blocks", "Pry bar", "Gloves"],
            know=["The BP has two engine hanger brackets, kept for lifting [bp_items BI11]",
                  "Engine and gearbox together about 350-400 lb [00-CAR SP-1881, SP-1879]"],
            why="The checks (stage 04) start from here.",
            done_when="The engine and gearbox rest level on wood blocks on the floor, or hang from the hoist, with nothing holding them to the pallet.",
            if_not="If a hanger bracket is missing, never lift by the manifolds or the intake: stop and say so, and Claude finds the bolt size for two lifting eyes.",
            record="Done.",
            if_skipped="Not possible to skip: nothing after it can start."),
    steps=[("Open the crate", "Take off the top and sides; cut the straps holding the engine to the pallet"),
           ("Hook the hoist", "Chain from the front hanger bracket to the rear one, the leveler between the chain and the hook", "", "Bolts through the brackets fully threaded in, at least 1.5 x the bolt's diameter"),
           ("Lift it clear", "Slowly, the leveler set so the package hangs level; keep feet and hands out from under it", "The pallet slides out"),
           ("Set it down on blocks", "Wood blocks under the oil pan's rails (not the sump) and under the gearbox's case", "It sits steady without the hoist")])
