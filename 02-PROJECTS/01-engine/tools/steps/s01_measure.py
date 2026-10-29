"""Stage 01 - the car measured as it stands, the 12A still in because the removal (stage 1A) waits for the readings that need it (D-671): one reading per row (D-659).

Was M01's remaining questions and M03's fifteen items. Every reading goes to 00-CAR specs as measured and
replaces an estimate in the CAD (CD01, CD06); nothing here needs the car apart.
"""
from common import B, PHOTO, TAPE, close, row, stage

S = stage("01", "Measure the car as it stands - before the 12A comes out")

CAD_WHY = "CD01 puts it in the FB's model; the clearance proof (CD06) and the verification limit (VL1) wait on the bay readings"
SKIP_CAD = ("The CAD keeps 03-cad's factory-body figure with a 15 mm margin (D-652). The proof still runs, but every "
            "clearance near this one needs 15 mm more room, which can push the engine back or down")

close("M01", "done", "First readings taken 2026-10-17 (00-CAR SP-1913 to SP-1917); its five open questions are rows M15, M16, M17, M18 and M19 (D-659)")
close("M03", "dropped", "Split into one row per reading (M10 to M29, DS12) and the TE drawings (DL01, Claude's) (D-659)")

row("M10", "Measure the front wheel's centre to the firewall's face, along the car", st=S, zone="mounts", reply="value", unit="mm",
    brief=B("The distance from the front hub's centre back to the firewall's face is known to the millimetre.",
            where="Beside the car, hood open, on level ground", time="10 min",
            tools=[TAPE, "A straightedge or level about 1 m long", "Masking tape and a marker"],
            before=["Car on level ground, wheels straight, parking brake on"],
            know=["The bay is 660 mm from the firewall to the radiator's front and 914 mm to the bay's front end [00-CAR SP-1914, SP-1915]",
                  "The model places the front axle from 03-cad's factory body; this reading checks it [CD01]"],
            why="It ties the engine's place to the front axle: the axle line is where the model's every other bay figure starts. " + CAD_WHY,
            done_when="One number in mm, hub centre to the firewall's face, taken at the wheel's height.",
            if_not="If the firewall is hidden by hoses at hub height, measure to the lowest flat point of the firewall you can reach and say how high above the floor it was.",
            record="The distance in mm; the photo's file name in the words.",
            if_skipped=SKIP_CAD),
    steps=[("Mark the hub's centre", "A strip of masking tape on the fender lip straight above the hub centre; hold the straightedge vertical against the hub's centre cap to find it", "A mark on the fender exactly above the hub centre"),
           ("Find the firewall at the same height", "Open the hood; look down past the strut tower to the firewall's face behind the engine at about hub height (the flat steel, not the insulation)", "A spot on bare firewall steel"),
           ("Measure along the car, level", "Tape from the fender mark straight back to the firewall spot, held level and parallel to the car's side", "One reading, about 600-800 mm (confirm - the model's figure is an estimate)"),
           ("Photograph it", PHOTO)])

row("M11", "Measure the front wheel's centre to the radiator support's front face", st=S, zone="radiator", reply="value", unit="mm",
    brief=B("The distance from the front hub's centre forward to the radiator support's front face is known.",
            where="Beside the car, hood open", time="5 min", tools=[TAPE, "The mark on the fender from M10"],
            know=["The radiator may move forward into the 254 mm of bay ahead of it (D-654) [00-CAR SP-1915]",
                  "Engine length plus radiator plus fan against the 660 mm firewall-to-radiator is risk RK16 [risks RK16]"],
            why="With M10 it gives the whole bay along the car from one reference, so the radiator and fan can be placed. " + CAD_WHY,
            done_when="One number in mm, hub centre forward to the radiator support's front face.",
            record="The distance in mm.", if_skipped=SKIP_CAD),
    steps=[("Use M10's mark", "The masking-tape mark above the hub centre"),
           ("Measure forward, level", "To the front face of the radiator support (the steel panel the radiator bolts to), parallel to the car's side", "One reading, likely 300-500 mm (confirm)"),
           ("Photograph it", PHOTO)])

row("M12", "Measure the radiator's thickness with its shroud, front to back", st=S, zone="radiator", reply="value", unit="mm",
    brief=B("The depth the radiator and shroud take up along the car is known.",
            where="In front of the engine, hood open", time="5 min", tools=[TAPE, "A thin ruler that slides between fins and shroud"],
            know=["The 1979-82 FB core is about 533 x 273 x 57 mm with 1.5 in necks (a parts listing, confirm on the car) [00-CAR SP-1918]",
                  "The final aluminium radiator replaces it at W1 (D-852); this measurement places the support it goes in [parts CO01]"],
            why="The engine's length is settled by the radiator, not the engine (D-654): this depth is in the stack firewall-engine-fan-radiator. " + CAD_WHY,
            done_when="One number in mm: the front face of the core to the back edge of the shroud.",
            record="The depth in mm.", if_skipped=SKIP_CAD),
    steps=[("Find the front face of the core", "Look through the grille opening; the fins' front face"),
           ("Measure to the shroud's rear edge", "From the top, a ruler held level from the core's front face back to the shroud's rearmost edge", "About 57 mm of core plus the shroud (confirm)"),
           ("Photograph it", PHOTO)])

row("M13", "Measure the radiator's overall width and height, tanks included", st=S, zone="radiator", reply="value", unit="mm (width x height)",
    brief=B("The radiator's outside size is known, so the new radiator and its shroud can be placed in the support.",
            where="In front of the engine, hood open", time="5 min", tools=[TAPE],
            know=["The core is about 533 wide x 273 high (confirm) [00-CAR SP-1918]", "The fans are the Mishimoto shroud's two 12 in slim fans on the new radiator (D-859) [parts CO02]"],
            why="Places the radiator support in the model for the new radiator and its shroud (BP07, CD05).",
            done_when="Two numbers: overall width including the side tanks, and overall height, in mm.",
            record="Width x height, e.g. 610 x 330.", if_skipped="BP07 places the new radiator from the parts-listing core size; the Mishimoto's fit in the support is then checked only in the CAD (CX47)."),
    steps=[("Width", "Outside edge of one side tank to the outside edge of the other"),
           ("Height", "Top of the top bracket or tank to the bottom of the lowest tank"),
           ("Photograph it", PHOTO)])

row("M14", "Note which side the radiator's two hoses join it", st=S, zone="radiator", reply="choice",
    choices="upper left, lower right|upper right, lower left|both on the left|both on the right",
    brief=B("Where the upper and lower hoses join the radiator is known (left and right as you sit in the car).",
            where="In front of the engine", time="2 min",
            know=["The BP's water outlet and pump inlet sit on its own sides; adapters or reducers join them to the FB's necks [parts CO01, CO04]"],
            why="The hose plan (BP07) and the hose kit (CO04) depend on which side each neck is.",
            done_when="One choice picked.", record="Pick the choice.",
            if_skipped="BP07 plans the hoses from photos of FB radiators; a hose cut wrong is a few dollars, so the cost is small."),
    steps=[("Follow the upper hose", "From the engine's top outlet to the radiator: left or right side of the car (as you sit in it)"),
           ("Follow the lower hose", "From the radiator's lower neck to the engine")])

row("M15", "Measure where the 12A's bellhousing joint sits against the firewall", st=S, zone="mounts", reply="value", unit="mm (+ ahead of the firewall, - behind it)",
    brief=B("How far the joint between the 12A and its automatic sits ahead of (or behind) the firewall is known.",
            where="Above the engine, hood open; a flashlight", time="15 min", tools=[TAPE, "Flashlight", "A thin rod or wooden dowel"],
            know=["The BP model's origin is its bellhousing face on the crank (03-cad CX01) [CD02]",
                  "The swap preview puts the BP's bellhousing face where the 12A's drive plate is (fit study position A) - an estimate [CD02]"],
            why="This is the anchor for where the BP goes: its bellhousing face sits near the 12A's. Every length forward of it - engine, fan, radiator - is checked from here (RK16). " + CAD_WHY,
            done_when="One number in mm: positive if the joint is ahead of the firewall's face, negative if behind.",
            if_not="If the joint cannot be seen from above, reach from the side with the rod held level against the joint and measure from the rod's end to the firewall.",
            record="The number in mm.", if_skipped=SKIP_CAD),
    steps=[("Find the joint", "Follow the 12A's rear housing back to where the transmission's bellhousing bolts to it; the ring of bolts marks it"),
           ("Measure along the car", "From the joint face straight back to the firewall's face, level", "Likely within 100 mm of the firewall (confirm)"),
           ("Photograph it", PHOTO)])

row("M16", "Measure the firewall to the 12A's front engine-mount bolts", st=S, zone="mounts", reply="value", unit="mm",
    brief=B("The distance from the firewall forward to the engine-mount line on the crossmember is known.",
            where="Above the engine, hood open", time="10 min", tools=[TAPE, "Flashlight"],
            know=["The mounts are fabricated plates to the FB crossmember's mount positions on rubber mounts [DS07]",
                  "Whether the FB crossmember's brackets carry the BP's plates is fb_items' check, ruled by DS07 [fb_items Engine mounting bracket]"],
            why="DS07 designs the mount plates from the crossmember's mount line; " + CAD_WHY,
            done_when="One number in mm, firewall face to the centre of the mount's through-bolt.",
            record="The number in mm; which side you measured (left or right).", if_skipped=SKIP_CAD),
    steps=[("Find the mount bolt", "Each side of the engine, low down: the big through-bolt or nut where the engine bracket meets the rubber mount"),
           ("Measure back to the firewall", "Level and parallel to the car's side", "One reading per side; either side is enough if the other is hidden"),
           ("Photograph it", PHOTO)])

row("M17", "Hood clearance by clay: how thin the clay gets on the 12A's top at the front and back", st=S, zone="mounts", reply="value", unit="mm (front x back)",
    brief=B("The gap between the top of the engine and the closed hood is known at the front and the back.",
            where="At the car, hood open then closed gently", time="15 min",
            tools=["Two lumps of modelling clay or play-dough, each about a walnut", "Cling film", "Ruler or calipers"],
            know=["The BP is taller than the 12A; the hood's underside height is part of the bay measurements [risks RK09]",
                  "The bay's lowest height at the front is 559 mm (what it runs between is unconfirmed) [00-CAR SP-1917]"],
            why="The hood line is the ceiling of the clearance proof: head and cam cover to hood (CD06, RK09). " + CAD_WHY,
            done_when="Two numbers: the clay's squashed thickness at the front point and the back point, in mm.",
            if_not="If the clay is not touched at all, the gap is more than the lump's height: measure the lump's height and say 'not touched'.",
            record="Front x back, in mm, and which part of the engine each lump sat on.",
            if_skipped="CD06 takes the hood's height from 03-cad's body with a 15 mm margin: the engine may be modelled lower than it needs to sit."),
    steps=[("Place two lumps", "Cling film on the engine's highest point near the front and near the back (the air cleaner off if it is the highest), a lump on each", "Two lumps standing proud", "Keep hands clear of the hood's edge"),
           ("Close the hood gently", "Lower it to the latch without slamming, then open it"),
           ("Measure each lump's thickness", "Cut each lump with a thin blade or press a ruler through it", "Two thicknesses in mm"),
           ("Photograph both lumps", PHOTO)])

row("M18", "Measure how far the two clay points sit below the fender's top edge", st=S, zone="mounts", reply="value", unit="mm (front x back)",
    gate="M17",
    brief=B("The height of M17's two points is tied to the body, so the model can place the hood line.",
            where="At the car, hood open", time="10 min", tools=[TAPE, "A straightedge long enough to bridge the bay, or a level"],
            know=["M17 gave the gap to the hood; this gives the points' height so the gap can be placed [M17]"],
            why="Turns M17's gaps into a hood line in the model's frame (CD01).",
            done_when="Two numbers in mm: the front point and the back point, each below a straightedge laid across the fender tops.",
            record="Front x back in mm.", if_skipped=SKIP_CAD),
    steps=[("Bridge the bay", "Lay the straightedge across both fenders' top edges, square to the car, over the front clay point"),
           ("Measure down", "From the straightedge's underside down to the point the clay sat on", "One reading"),
           ("Repeat at the back point", "Move the straightedge over the back point", "A second reading")])

row("M19", "Measure the steering box's position: from the firewall and from the inner fender", st=S, zone="exhaust", reply="value", unit="mm (from firewall x from fender)",
    brief=B("Where the steering box sits in the bay is known in two directions.",
            where="Above the bay, driver's side, flashlight", time="15 min", tools=[TAPE, "Flashlight"],
            know=["The BP's stock exhaust manifold may foul the FB's steering box; a 4-2-1 header is the fallback, about $150-450 [risks RK08]",
                  "The FB has a recirculating-ball steering box with a centre link [DS03]"],
            why="DS03 decides between the BP's own manifold and a header from this; CD06 proves it. A wrong guess costs a header.",
            done_when="Two numbers: the box's centre from the firewall's face, and from the inner fender, in mm.",
            record="The two numbers; and the box's lowest point's height above the ground if you can see it (in the words).",
            if_skipped="DS03 assumes the manifold may foul and keeps the header in the plan; risk RK08's $150-450 stays held as contingency."),
    steps=[("Find the steering box", "Where the steering shaft from the column meets a box bolted to the frame rail, driver's side, low and near the front"),
           ("From the firewall", "Box centre back to the firewall face, level"),
           ("From the inner fender", "Box centre across to the inner fender's face"),
           ("Photograph it from above", PHOTO)])

row("M20", "Photograph the bay straight down from a ladder, a tape laid across between the strut towers", st=S, zone="mounts",
    brief=B("One photo from straight above shows the whole bay to scale.",
            where="A step ladder at the front of the car", time="10 min", tools=["Step ladder", TAPE],
            know=["The CAD is drawn from the factory body and corrected with the bay readings [CD01]"],
            why="Claude scales the photo by the tape and checks every reading in this stage against it (CD01).",
            done_when="A sharp photo, camera level, the whole bay and the tape in it.",
            record="The photo's file name in the words.", if_skipped="The readings are used without a cross-check; a misread number is only caught at the parts-in-hand check (CD08)."),
    steps=[("Lay the tape", "Across the bay from one strut tower's top to the other, pulled tight, numbers facing up"),
           ("Shoot from above", "Ladder at the bumper, phone held level over the bay's middle, as high as you safely can", "The tape's numbers readable in the photo", "Ladder on firm ground; someone holding it")])

row("M21", "Measure inside: the firewall (at the carpet) to the base of the automatic's shifter, along the tunnel", st=S, zone="trans", reply="value", unit="mm",
    brief=B("Where today's shifter sits along the tunnel is known from the firewall.",
            where="Inside the car, driver's seat back", time="10 min", tools=[TAPE],
            know=["The tunnel is measured properly (J4) when the automatic is out; the CAD uses the factory body with a 15 mm margin until then (D-652) [risks RK06]",
                  "The Miata lever's position in the first envelope is an estimate, 724 mm from the bellhousing face (03-cad DM06) [CD03]"],
            why="Places the shifter opening in the model; where the Miata lever lands against it is RK06 (CD03, CD06).",
            done_when="One number in mm along the tunnel's top, carpet at the firewall to the shifter's base.",
            record="The number in mm.", if_skipped="The model keeps the factory-body figure; RK06's fallback (moving the opening, about $0-300) stays in the contingency."),
    steps=[("Find the firewall at the tunnel", "Where the tunnel's carpet meets the firewall under the dash"),
           ("Measure along the tunnel's top", "Follow the tunnel's top surface back to the base of the shifter's boot", "One reading"),
           ("Photograph it", PHOTO)])

row("M22", "Measure the tunnel's width and height over the carpet at the shifter", st=S, zone="trans", reply="value", unit="mm (width x height)",
    brief=B("The tunnel's size at the shifter is known.", where="Inside the car", time="10 min", tools=[TAPE, "A straightedge"],
            know=["The case clearing the tunnel is risk RK06, settled at J4 [risks RK06]"],
            why="CD03 and CD06 check the Miata case against the tunnel here.",
            done_when="Width at the tunnel's base (floor to floor across it) and height from the floor beside it to the top, in mm.",
            record="Width x height.", if_skipped="As M21: the factory figure with a margin."),
    steps=[("Width", "Across the tunnel's base where its sides meet the floor, at the shifter"),
           ("Height", "A straightedge across the tunnel's top; measure from the floor beside it up to the straightedge"),
           ("Photograph it", PHOTO)])

row("M23", "Measure the tunnel's width and height over the carpet at the firewall", st=S, zone="trans", reply="value", unit="mm (width x height)",
    brief=B("The tunnel's size where it meets the firewall is known.", where="Inside the car, under the dash", time="10 min", tools=[TAPE, "A straightedge", "Flashlight"],
            know=["The Miata bellhousing is the widest part of the gearbox, sized round its 215 mm clutch [00-CAR SP-1906]"],
            why="The bellhousing and the tunnel mouth are the tightest pair (CD06).",
            done_when="Width x height at the firewall end, in mm.", record="Width x height.",
            if_skipped="As M21: the factory figure with a margin."),
    steps=[("Width", "Across the tunnel's base at the firewall"), ("Height", "Floor to the straightedge across the top"), ("Photograph it", PHOTO)])

row("M24", "Measure the space left of the brake pedal for a clutch pedal", st=S, zone="trans", reply="value", unit="mm (to column x to kick panel x pad height)",
    brief=B("There is a number for whether a clutch pedal fits left of the brake pedal.",
            where="Driver's footwell", time="10 min", tools=[TAPE, "Flashlight"],
            know=["The clutch pedal comes from a 1981-85 FB manual car's pedal box, or a manual FB's clutch pedal on the car's own box with a longer pivot bolt [parts CL02]",
                  "The Miata's pedal height is 175-185 mm (its own pedal - the FB's figure comes from the box bought) [00-CAR SP-1907]"],
            why="Decides whether the car's own box takes a clutch pedal or a whole manual box is bought (BP10, CL02).",
            done_when="Three numbers: brake pedal pad centre to the steering column's side, brake pad centre to the left kick panel, brake pad height above the carpet.",
            record="The three numbers in mm.", if_skipped="BP10 plans a whole manual pedal box (about $50-100) in case the car's own cannot take one."),
    steps=[("To the column", "Brake pad's centre across to the steering column's left side"),
           ("To the kick panel", "Brake pad's centre to the left kick panel"),
           ("Pad height", "Carpet to the pad's top surface, pedal at rest"),
           ("Photograph it", PHOTO)])

row('M25', "Measure the space under the dash in the driver's footwell for the distribution panel", st=S, zone="wiring", gate='',
    note="· · · 2026-10-23 (electrical Y159): dropped - the FRB does not go under the driver's dash; it sits at the top of the passenger dash (electrical D-727, D-767) and its place is measured with electrical's car day (Y149, Y171).", reply='value', unit='mm (width x height x depth)',
    brief=B("The space the distribution panel can use under the driver's dash is roughly known.", where="Driver's footwell, lying on your back", time='10 min', tools=['Steel tape measure, 5 m / 16 ft, reading in millimetres', 'Flashlight'], parts=[],
            before=[], know=["The distribution panel is electrical's; its CAD is 02-electrical's (Y69) [K5]"], why="The ECU's receptacle tails and their lengths run to the distribution panel (K5); electrical's CAD places the box from this.", done_when='Width, height and depth of the clear space you can see, roughly, in mm.',
            if_not='', record='Width x height x depth.', if_skipped="Electrical's CAD places the box from the factory dash; the tails are cut longer to be safe."),
    steps=[('Width', "Kick panel to the steering column's bracket, at the height the box would hang", '', ''),
           ('Height', 'Dash underside down to where your feet would hit', '', ''),
           ('Depth', "Firewall forward to the dash's lower edge", '', ''),
           ('Photograph it', "Photo with the tape in frame and its numbers readable; copy the photos to the computer (Downloads or 00-CAR/photos) and give their file names in your answer's words", '', '')])

row("M26", "Open the fuel sender's access in the cargo floor and photograph it", st=S, zone="fuel/tank",
    brief=B("It is known whether the sender can be reached from inside the car, and what it looks like.",
            where="Cargo area, the floor mat lifted", time="15 min", tools=["Screwdriver set", "Flashlight"],
            before=["No smoking, no flame nearby; the fuel cap on"],
            know=["The Walbro 450 E85 (F90000267) goes in a universal in-tank hanger through the tank's top [parts FP01]",
                  "The tank's top opening not taking the hanger is risk RK13 (a sender plate made to the opening, about $50-150) [risks RK13]"],
            why="DS12 measures the opening next; if there is no access cover, the tank has to come out for the pump (CP46), which changes the job's size.",
            done_when="Either the access cover is open and photographed, or you have found there is none.",
            record="In the words: 'cover found' or 'no cover'; photo file names.",
            if_skipped="DS12 cannot be measured from inside: the tank comes out at CP46 anyway, so the opening is measured then and the pump bought after - it moves the pump purchase later."),
    steps=[("Lift the cargo mat", "Over the rear axle area; look for a round or square cover held by screws"),
           ("Open the cover", "Unscrew it; keep the screws in a cup", "The sender's round plate and its wires and hoses", "Do not undo the sender itself - fuel is under it"),
           ("Photograph it", "Straight down, a tape across the plate"),
           ("Close the cover", "Screws back in")])

row("DS12", "Measure the fuel sender's opening: its diameter, its bolt ring and the flat area round it", st=S, zone="fuel/tank", reply="value", unit="mm (opening x bolt circle x flat area)",
    gate="M26",
    brief=B("The tank's top opening is measured, so the pump hanger can be checked to fit before it is bought.",
            where="Cargo area, access cover open (M26)", time="15 min", tools=[TAPE, "A ruler", "Flashlight"],
            before=["M26 done: the cover is off", "No flame or spark near the opening"],
            know=["The universal hanger fits through the tank's top [parts FP01]",
                  "The tank holds 63 L (16.4 US gal) [00-CAR SP-027]",
                  "The tank's depth under the opening is measured when the tank is out (CP46); universal hangers are cut to length at fitting"],
            why="VL1 waits on it (criterion 8); the pump (BR20) is bought on it; RK13 is settled by it.",
            done_when="Three numbers: the sender plate's diameter, the bolt circle's diameter (centre of one bolt to the centre of the opposite one), and the size of flat tank top around it.",
            if_not="If the plate is not round, give its length x width instead and say so.",
            record="Opening x bolt circle x flat area, in mm; how many bolts.",
            if_skipped="The pump is bought after the tank is out (CP46); a hanger that does not fit costs a sender plate (RK13, about $50-150)."),
    steps=[("Plate diameter", "Across the sender's round plate, edge to edge"),
           ("Bolt circle", "Centre of one bolt to the centre of the bolt opposite; count the bolts"),
           ("Flat area", "How far the flat tank top extends past the plate before it curves away, the smallest side"),
           ("Photograph it", PHOTO)])

row("M28", "Measure the inside of the passenger-side cargo bin", st=S, zone="wiring", reply="value", unit="mm (length x width x depth)",
    brief=B("The bin's inside size is known.", where="Cargo area", time="5 min", tools=[TAPE],
            know=["The CAD of the car's interior uses it (03-cad) [CD01]"],
            why="03-cad's model of the cargo area, where electrical's rear parts may sit.",
            done_when="Length, width, depth in mm.", record="L x W x D.",
            if_skipped="The model keeps an estimate; nothing in the engine plan waits on it."),
    steps=[("Measure the three sides", "Inside faces, at the bin's widest"), ("Photograph it", PHOTO)])

row("M29", "Measure the Ionic S9 battery and where its two posts sit", st=S, zone="wiring", reply="value", unit="mm (length x width x height)",
    brief=B("The battery's size and post positions are known for the CAD.", where="At the bench, battery on the floor", time="10 min", tools=[TAPE],
            know=["The battery is a lithium Ionic S9 with a 14.6 V charge ceiling [00-CAR SP-231]"],
            why="Electrical's and 03-cad's models place the battery and its cables from it.",
            done_when="Length x width x height, and each post's distance from the nearest two edges.",
            record="L x W x H; posts in the words.", if_skipped="The model uses Ionic's catalogue size."),
    steps=[("Outside size", "Length, width, height of the case"),
           ("Posts", "Each post's centre from the nearest long and short edge; which is positive"),
           ("Photograph it", "From above, a tape along the long side")])

row("M32", "Check the steering idler arm for play, a torn boot or rust - the 1985 recall (00-CAR K-027) - with the wheels on the ground", st=S, reply="choice",
    choices="sound|play or knock|torn boot or rust|already replaced",
    note="00-CAR D-663 (2026-10-18): CAR.03 is his own look at the arm, not a ruling. A play or torn answer raises the replacement as a W1 parts row (apply playbook); a sound answer closes K-027 in the Manual. The bushings and the arm are the chassis project's parts list (05-chassis H01); the arm goes in with SU01 if it is due.",
    brief=B("You know whether the steering idler arm is sound - no knock, no play, its dust boot whole, its pin not rusted - or that it is due for replacement.",
            where="Beside the car's front right wheel, wheels on the ground", time="20 min",
            tools=["A helper to rock the steering wheel", "A torch", "A rag to wipe the arm's boot"],
            before=["Car on level ground, front wheels pointing straight ahead, parking brake on, engine off",
                    "The helper rocks the steering wheel gently, a few centimetres either way - never with the wheels lifted"],
            know=["In 1985 Mazda recalled 1981-83 RX-7s for the idler arm (NHTSA 85V108000): once its dust seal fails the pin corrodes, can seize and can break, and the steering is lost [00-CAR K-027]",
                  "The idler arm bolts to the frame rail on the passenger side and holds the far end of the centre link; the steering box pushes the other end [00-CAR K-027]",
                  "The fix was a corrosion-resistant pin; a 40-year-old arm may have been replaced already, and the VIN alone does not settle it [00-CAR K-027]",
                  "The front suspension's rubber is age-degraded throughout; every bushing and suspension part is bought and in hand, none fitted [00-CAR K-005, planned P-003]"],
            why="A safety check on the car as it is driven today and before the BP's first off-road drive (W1). A play or torn answer raises the replacement as a parts row in W1 (apply playbook) and the arm goes in with SU01; a sound answer closes 00-CAR issue K-027 in the Manual.",
            done_when="One answer chosen in the app - sound, play or knock, torn boot or rust, or already replaced - with the photos' names in your words.",
            if_not="If you cannot tell play from the normal give of the rubber bushings, hold the arm's pin housing with one hand and the centre link with the other while the wheel is rocked: a knock you feel between the two is play; both moving together is the linkage working.",
            record="Your answer; the photos' file names; anything else you saw at the arm (oil, a loose nut, a bent link).",
            if_skipped="The Manual keeps K-027 as an open known fault, and the recall is checked when the front suspension's bushings are done (SU01) with the car on stands - later, with the steering apart anyway."),
    steps=[("Find the idler arm", "Passenger side, behind the front wheel at the frame rail: a short arm on a vertical pin in a cast housing bolted to the rail, its outer end on the centre link that runs across to the steering box's pitman arm", "The arm, its pin housing and its rubber dust boot in view", "Engine off; nobody under the car - this is done from the wheel arch"),
           ("Look at the boot and the pin", "Wipe the boot; look for splits, a missing boot, rust weeping from the pin housing, a loose nut on the pin", "A whole boot and a dry housing; or a split boot or rust - note which"),
           ("Rock the wheel and feel the arm", "Helper rocks the steering wheel a few centimetres each way while you hold the pin housing with one hand and the centre link with the other", "The link moves with the wheel and the arm pivots smoothly; any knock, free play before the link moves, or a stiff, notchy pivot is the fault", "Keep fingers clear of the link's joints"),
           ("Photograph the arm", "One photo of the arm and boot, one close on the pin housing, with the torch; copy them to the computer and name them in your answer", "Two photos"),
           ("Answer in the app", "Pick the one that fits: sound, play or knock, torn boot or rust, already replaced; put the photo names and anything else you saw in the words", "The row done; a play or torn answer makes a parts row in W1")])
