"""Stage 09 - the empty bay re-measured and the model re-checked before any cut (D-639, D-652); stage 10 - the
car prepared: bay, tunnel, mounts, pedals, fuel, cooling and the leg (D-630). One job per row (D-659).
"""
from common import B, PHOTO, TAPE, close, keep, row, stage

TR = "build"
S9 = stage("09", "Re-measure the empty bay and re-check the model - before any cut")

row("M30", "Photograph the empty bay from above and from each side, a tape in each photo", st=S9, track=TR, zone="mounts", gate="CP01",
    brief=B("The empty bay is on record in photos to scale.", where="The car", time="20 min", tools=["Step ladder", TAPE],
            know=["The 12A hid the bay floor between the rails and the tunnel mouth [D-639]"],
            why="CD09 checks the model against them.", done_when="Photos from above (as M20) and from both sides.", record="Done; photo names.",
            if_skipped="CD09 works from the measurements alone."),
    steps=[("From above", "As M20: tape across the strut towers"), ("Each side", "Through the wheel arch area, a tape on the crossmember")])

row("M02", "Measure the crossmember's mount pads from above: their spacing and their height below the fender line", st=S9, track=TR, zone="mounts", gate="CP01",
    reply="value", unit="mm (pad spacing x height below fender line)",
    note="Every figure replaces the model's estimate (CD08, R11)",
    brief=B("The mount pads the BP's plates bolt to are measured from above.", where="The bay", time="20 min", tools=[TAPE, "Straightedge across the fenders"],
            know=["M16 measured the mount line from the firewall with the 12A in [M16]"],
            why="DS07's plates are cut to these (CP37); CD09 re-runs the proof.", done_when="Two numbers in mm.",
            record="Pad spacing x height below the fender line.", if_skipped="The plates are cut from M16 and the model: a misfit means re-cutting a plate (about $60-120)."),
    steps=[("Pad spacing", "Centre of the left pad's bolt to the right pad's"), ("Height", "Straightedge across the fenders; down to each pad's top"), ("Photograph it", PHOTO)])

row("M31", "Measure the tunnel's mouth at the firewall from the bay side", st=S9, track=TR, zone="trans", gate="CP01", reply="value", unit="mm (width x height)",
    brief=B("The tunnel's opening at the firewall is measured from the empty bay.", where="The bay", time="15 min", tools=[TAPE],
            know=["M23 measured it from inside over the carpet [M23]"],
            why="The bellhousing passes through it (CD09, RK06).", done_when="Width x height in mm.", record="Width x height.",
            if_skipped="M23's inside figure is used."),
    steps=[("Width and height", "Of the tunnel's opening where it meets the firewall"), ("Photograph it", PHOTO)])

row("J4", "Measure the tunnel along the gearbox's length: its width and height at the bellhousing, mid-case and the lever", st=S9, track=TR, zone="trans", gate="CP01",
    reply="value", unit="mm (W x H at bell; W x H mid; W x H at lever)",
    note="D-652: measured once the 12A and the automatic are out, before any cut; the CAD works from the factory body until then (CD01, RK06)",
    brief=B("The tunnel's shape along the gearbox's length is measured from underneath.", where="Under the car, on stands", time="45 min",
            tools=[TAPE, "Flashlight", "A straightedge"], before=["The car on four stands (CP21)"],
            know=["The case fouling the tunnel or the lever landing outside its opening is RK06 (move the opening, about $0-300) [risks RK06]",
                  "The gearbox measured 'bell face to output' and 'bell face to lever' at BD40 and BD41 [BD40, BD41]"],
            why="CD09 places the gearbox in the real tunnel; CP34 marks the new shifter opening from it.",
            done_when="Three width x height pairs, each with its distance back from the firewall.",
            record="Three pairs in mm, and each station's distance from the firewall in the words.",
            if_skipped="The tunnel is cut by trial fitting - slower, and the cut may need enlarging (RK06)."),
    steps=[("Pick three stations", "At the firewall (bell), about 400 mm back, and at the lever's position from BD41"),
           ("Width at each", "Across the tunnel's base from underneath"), ("Height at each", "From the floor's level up into the tunnel's roof"),
           ("Photograph each", PHOTO)])

keep("CD09", st=S9, gate="M02 M30 M31 J4", note_add="D-659: reads M02, M30, M31 and J4")

S10 = stage("10", "Prepare the car: bay, tunnel, mounts, pedals, fuel, cooling, leg")

row("CP02", "Take off the bay brackets nothing needs any more (fb_items out)", st=S10, track=TR, gate="CP01",
    note="The parts that stay or change are fb_items' keep, modify and check rows; the FB's electrical parts in the bay are 02-electrical's",
    brief=B("The bay holds only what the swap keeps.", where="The bay", time="2 h", tools=["Sockets", "Penetrating oil", "Bags and labels"],
            know=["fb_items rules 279 parts out, 32 kept, 2 modified, 24 checked [fb_items]"],
            why="The new mounts, lines and leg need clear room; CP32 cleans after.", done_when="Every bracket fb_items rules out is off the body, bagged.",
            record="Done.", if_skipped="Old brackets stay in the way; some may foul the new parts and come off then."),
    steps=[("Use Claude's list", "fb_items rows with fate out on the body - the app lists them"), ("Unbolt each", "Bag and label")])

row("CP32", "Degrease and wash the empty bay", st=S10, track=TR, gate="CP02",
    brief=B("The bay is clean enough to see rust and to work in.", where="The bay, outside if possible", time="2 h", tools=["Degreaser", "Brushes", "Hose"],
            know=["The bay's paint is the luxury stage's (D-629) [CP02's old note]"],
            why="CP33 finds any rust; every later row is cleaner.", done_when="No old oil film in the bay.", record="Done.",
            if_skipped="Work goes on in a dirty bay; rust is found later."),
    steps=[("Cover the electrics", "Bags over the harness ends and the brake booster"), ("Degrease and rinse", "Low pressure")])

row("CP33", "Treat any rust in the bay and touch up the bare spots", st=S10, track=TR, gate="CP32", reply="choice",
    choices="no rust found|surface rust treated|rust through - photographed",
    brief=B("No rust is left untreated in the bay.", where="The bay", time="1-3 h", tools=["Wire brush", "Rust converter", "Primer"],
            know=["The show finish is luxury's (D-629); this only stops rust [D-629]"],
            why="Stops rust under the new mounts and lines.", done_when="One choice picked.", record="Pick the choice; photo names if rust went through.",
            if_skipped="Rust grows under the new parts until luxury repaints the bay."),
    steps=[("Wire-brush each spot", ""), ("Rust converter, then primer", "Per the can")])

row("SU01", "With the 12A out and the car on stands, fit the front suspension and steering bushings you already have: the lower arm bushings, the tension rod cushions, the stabilizer's mount and link bushings, the strut mounts - and the idler arm's bushings or the arm if M32 said so", st=S10, track=TR, gate="CP01 05-chassis:A01",
    note="05-chassis D-669: the front bushings the engine's weight sits on are the engine's, done while the 12A is out; the rest of the overhaul is the chassis project's. The list of what is in hand comes from 05-chassis H01 and A01; a part not in hand is a parts round there, not a purchase here. Torques from the 1985 manual where the record has them; the rest confirm (R11).",
    brief=B("The front suspension's rubber the engine's weight sits on is new, fitted while the bay is empty and the car is on four stands, and every bolt is torqued.",
            where="Under the front of the car, on four stands, the bay empty", time="A weekend",
            tools=["Sockets, 10 to 19 mm, and a breaker bar", "Torque wrench (BR14)", "A press or a vice with sockets as drifts, for the pressed bushings", "Ball-joint and tie-rod separators", "Lithium grease, NLGI No. 2", "A torch", "Penetrating oil, the day before"],
            before=["The car on four stands (CP21) and the 12A out (CP01) - the crossmember is reachable", "05-chassis A01 has matched his boxes to the parts rows: you know which bushings you have", "M32 answered: whether the idler arm itself is due"],
            know=["Every bushing and suspension part is in hand, none fitted [00-CAR K-005, planned P-003]; which ones, from 05-chassis H01 and A01 [05-chassis A01]",
                  "Lower arm bushings: pressed out toward the front and pressed in from the front; OEM 8173-34-460B or the urethane Energy Suspension 11.3101, which reuses the outer shell [00-CAR PT515]",
                  "Tension rod cushions: two per side, four per car; the flat face against the bracket; retainers 8871-34-137A [00-CAR PT519]",
                  "The tension rod brackets come off and go on together with the stabilizer bar: the bracket bolts are torqued first, then the bar and tension rod hung from it [00-CAR PT520, S-002 13-11 and 13-12]",
                  "Stabilizer mounting bushings go in with the split toward the front [00-CAR PT523]; the link stack per side is bolt, retainer, rubber bushing, bar, bushing, retainer [00-CAR PT524]",
                  "The front strut mount FA01-34-390A: a thin coat of rubber grease on both faces of the thrust bearing [00-CAR PT508]",
                  "The idler arm: bracket bolts 44-55 N·m; revolving torque 20-60 N at 135 mm; worn bushes show as up-and-down play and a clunk; pack the bushes with lithium NLGI No. 2 on assembly [00-CAR PT489, PT490]",
                  "The centre link's joint nuts: pitman arm 30-45, idler arm 25-35, tie-rods 30-45 N·m, new split pins [00-CAR PT488, S-038 T:7]",
                  "The lower arm and ball joint are serviced only as an assembly [00-CAR PT514]",
                  "A bolt tightened with the wheel hanging squeezes the bushing at the wrong angle: the pivot bolts are torqued with the suspension loaded at ride height, a jack under the arm [S-002 section 13, confirm]"],
            why="The bay is empty once; the crossmember, the tension rods and the stabilizer are reachable now and buried under the BP later. W2's alignment and road test (stage 13) sit on this rubber.",
            done_when="Every bushing on the list is new, every bolt torqued to its figure with the arm loaded, and the arm and the stabilizer move without binding.",
            if_not="A bushing that will not press: the shell is rusted to the arm - heat and penetrating oil, not a bigger hammer; say which if it will not come. A torque the record does not hold: snug, mark it, and say so - the figure is confirm until the manual page is in the record.",
            record="Tick; which bushings went in and which did not, with why; any torque you did not have.",
            if_skipped="The old rubber stays under the BP; the front end is done later with the engine in and the crossmember buried - the chassis project's A05 takes it then, at twice the hours."),
    steps=[("Penetrating oil the day before", "Every bolt on the list: lower arm pivots, tension rod ends, stabilizer brackets and links, the strut's top nuts, the idler arm's bracket", "Bolts that move", ""),
           ("Stabilizer bar and tension rod brackets off", "The link bolts' stacks noted as they come off; the bracket bolts; the bar and the tension rods down together", "The bar and rods on the floor", "The bar is heavy and springs when the last link lets go"),
           ("Lower arm bushings", "The lower arm off its pivot and the ball joint separated; the old bushing pressed out toward the front, the new one in from the front", "A new bushing in each arm", "The ball joint is the arm: do not split it"),
           ("Tension rod cushions", "The old cushions and retainers off each rod; the new ones on, flat face to the bracket", "Four new cushions", ""),
           ("Stabilizer bushings", "The mount bushings on the bar, split forward; the link bushings in their stacks", "The bar on its new rubber", ""),
           ("Strut mounts", "The strut's top nuts, the old mount off, rubber grease on the thrust bearing's faces, the new mount on", "A new mount each side", "A spring compressor if the spring must come off; stock springs under compression can kill"),
           ("Idler arm", "Its bushings packed with grease and pressed, or the whole arm if M32 said so; the bracket bolts 44-55 N·m; the centre link nut 25-35 N·m with a new split pin", "The arm pivoting at 20-60 N at 135 mm, no play", ""),
           ("Hang it all and torque at ride height", "Brackets first, then the bar and rods; a jack under each arm to ride height; every pivot bolt to its figure", "Every bolt marked as torqued", "A bolt torqued with the arm hanging is a torn bushing in a year"),
           ("Answer in the app", "Tick; what went in, what did not, and why", "The row done", "")])

row("CP34", "Mark the new shifter opening on the tunnel from CD09's template", st=S10, track=TR, zone="trans", gate="CD09 DS11",
    brief=B("The opening's outline is marked on the tunnel, checked twice.", where="Inside the car, carpet back", time="1 h",
            tools=["CD09's printed template (Claude's)", "Marker", TAPE], before=["The carpet folded back from the tunnel"],
            know=["Where the lever lands is RK06; CD09 settled it against J4's tunnel [risks RK06, CD09]"],
            why="CP03 cuts to this line.", done_when="The outline is on the metal and its distance from the firewall matches the template's.",
            record="Done.", if_skipped="The opening is cut by trial fit after the gearbox is in."),
    steps=[("Print the template", "From CD09's result, at 100 % scale - check its scale bar with a ruler"),
           ("Tape it in place", "Its reference line at the distance from the firewall CD09 gives"), ("Trace it", "Marker round the outline")])

row("CP03", "Cut the new shifter opening and close the old one with a plate", st=S10, track=TR, zone="trans", gate="CP34",
    brief=B("The tunnel has the new opening and the old one is sealed.", where="Inside the car", time="3 h",
            tools=["Cut-off wheel or nibbler", "Drill", "Sheet steel plate", "Rivets or self-tapping screws and seam sealer", "Eye and ear protection", "Fire extinguisher"],
            before=["Fuel lines and wiring under the tunnel checked clear of the cut", "Carpet and insulation away from the cut"],
            know=["This is a cut in the body: irreversible (CLAUDE §3) - only after CD09's re-check [CD09]"],
            why="The Miata lever comes up through it (IN01).", done_when="The new opening cut and deburred; the old one plated and sealed.",
            record="Done.", if_skipped="The lever cannot come through the floor - not skippable unless the old opening fits (CD09 would say so)."),
    steps=[("Cut inside the line", "Small first; enlarge after a trial", "", "Sparks: extinguisher at hand, nothing flammable under the tunnel"),
           ("Deburr", "File every edge"), ("Plate the old opening", "Steel plate riveted or screwed, seam sealer round it")])

row("CP35", "Print the mount plates' and the gearbox crossmember's drawings at full size and cut card templates", st=S10, track=TR, zone="mounts", gate="CD09 DS07",
    brief=B("Card templates of every mount part exist at full size.", where="Desk and garage", time="1 h", tools=["Printer", "Card", "Scissors", "Ruler"],
            know=["DS07 designed the plates and crossmember; CD09 re-checked them [DS07, CD09]"],
            why="CP36 tries them on the car before steel is cut.", done_when="One card template per plate and for the crossmember, scale checked.",
            record="Done.", if_skipped="Steel is cut straight from the drawings; a mistake costs a plate."),
    steps=[("Print at 100 %", "Check the scale bar"), ("Glue to card and cut out", "Holes punched at the bolt centres")])

row("CP36", "Try the card templates on the crossmember and the engine's brackets", st=S10, track=TR, zone="mounts", gate="CP35 M02",
    reply="choice", choices="every hole lines up|a hole is off - photographed",
    brief=B("The templates' holes are proven to line up before steel is cut.", where="The bay and the engine on the stand", time="1 h", tools=["Bolts to hold the card"],
            know=["The mount pads were measured at M02 [M02]"],
            why="CP37 has the steel cut to proven templates.", done_when="One choice picked.", record="Pick the choice.",
            if_skipped="The shop cuts from the drawings unchecked."),
    steps=[("On the crossmember", "Each plate's template on its pad, bolts through the holes"), ("On the engine", "The same on the BP's mount brackets")])

row("CP37", "Have a shop cut and weld the mount plates and the gearbox crossmember", st=S10, track=TR, zone="mounts", gate="CP36 BR25",
    brief=B("The mount plates and the crossmember are made in steel.", where="A local welding shop", time="A week at the shop",
            parts=["MT02"], know=["The plates are cut and welded by a shop (D-649) [parts MT02]"],
            why="CP04 fits them.", done_when="The parts are home, painted or primed.", record="Done; the shop's price.",
            if_skipped="Not possible: the engine needs mounts."),
    steps=[("Take the templates and the drawings", "And the steel (BR25)"), ("Agree the price and date", ""), ("Collect and check against the templates", "")])

row("CP04", "Fit the mount plates and rubbers, and the gearbox crossmember's body brackets", st=S10, track=TR, zone="mounts", gate="CP37 CP02",
    brief=B("The mounts are on the car, ready to take the engine.", where="The bay", time="2 h", tools=["Sockets", "Torque wrench (BR14)"], parts=["MT01"],
            know=["BP mount: bracket to block 37-53 N·m; mount nut 57-78 N·m [00-CAR SP-1893]", "The gearbox crossmember bolts in, so the gearbox can drop out below later (D-640) [DS07]"],
            why="IN01 lowers the engine onto them.", done_when="Plates and rubbers on the crossmember pads; the gearbox crossmember's body brackets on.",
            record="Done.", if_skipped="Not possible."),
    steps=[("Plates to the pads", "Bolts finger tight"), ("Rubbers on the plates", ""), ("Crossmember brackets to the body", "At the FB's transmission-mount points")])

row("CP41", "Fit the manual pedal box (or the clutch pedal on the car's own box)", st=S10, track=TR, zone="trans", gate="BR26 CP01",
    brief=B("A clutch pedal is in the car beside the brake.", where="Driver's footwell", time="2-3 h", tools=["Sockets", "Flashlight"], parts=["CL02"],
            know=["From a 1981-85 FB 5-speed: the bracket or the clutch pedal, the longer pivot bolt and spacers, the clutch switch [parts CL02]",
                  "The space left of the brake was measured at M24 [M24]"],
            why="CP42 mounts the master to it; the start interlock's clutch switch is electrical Y81.",
            done_when="The pedal pivots freely and returns.", record="Done.", if_skipped="Not possible with a manual gearbox."),
    steps=[("Pedal or box in", "As the parts came: the whole box swapped, or the clutch pedal added on the longer pivot bolt"),
           ("Clutch switch on", "Its bracket at the pedal's top")])

row("CP42", "Mount the clutch master cylinder on the firewall", st=S10, track=TR, zone="trans", gate="CP41",
    brief=B("The clutch master is bolted to the firewall, its rod on the pedal.", where="Firewall and footwell", time="1 h", tools=["Sockets"], parts=["CL03"],
            know=["Master bore 15.87 mm for the factory ratio with the Miata slave [00-CAR SP-1911, SP-1912]", "The FB pedal must push the master at least about 19.6 mm (BP10) [BP10]"],
            why="CP05 runs the line from it.", done_when="Bolted on, rod clipped to the pedal, free play present.", record="Done; the measured push in mm, if you checked it.",
            if_skipped="Not possible."),
    steps=[("Bolt it on", "Through the firewall's clutch-master holes (an adapter plate if the Wilwood)"), ("Rod to the pedal", "Clevis pin and clip"),
           ("Check the push", "Pedal floored: the rod moves at least about 19.6 mm")])

row("CP05", "Run the clutch line from the master to where the Miata's slave will sit", st=S10, track=TR, zone="trans", gate="CP42",
    brief=B("The clutch line is routed and clipped, ready to connect at IN11.", where="Bay and under the car", time="1 h", parts=["CL04"],
            know=["DR02 routed every line away from the exhaust [DR02]", "The line's end threads were read off the master and slave [BP10]"],
            why="IN11 connects and bleeds it.", done_when="Line routed and clipped, its end capped at the slave's place.", record="Done.",
            if_skipped="Not possible."),
    steps=[("Fit at the master", "Snug"), ("Route it", "DR02's path, clips every 300 mm"), ("Cap the end", "")])

row("CP46", "Drain the fuel tank and lower it out", st=S10, track=TR, zone="fuel/tank", gate="BR20 CP12",
    brief=B("The tank is out of the car and empty.", where="Under the rear, outside or a ventilated garage", time="2 h",
            tools=["Approved fuel cans", "A fuel transfer pump", "Jack and stands", "Sockets"],
            before=["No flame, no spark, no smoking; ventilation; an extinguisher at hand", "Battery out (CP12)"],
            know=["Drain the fuel; rear up on stands; protectors off; main, return and evaporation hoses off; band bolts out; lower it [00-CAR PR-071]",
                  "63 L (16.4 US gal) when full [00-CAR SP-027]"],
            why="CP43 cuts its top for the pump hanger.", done_when="The tank is on the floor, empty, its openings capped.", record="Done; the tank's depth under the sender opening in the words (for the hanger).",
            if_skipped="Not possible if there is no access cover (M26): the pump goes in from the top."),
    steps=[("Pump the fuel out", "Into approved cans", "", "Fuel vapour explodes: no spark"), ("Rear on stands", ""), ("Hoses off", "Main, return, evaporation"),
           ("Bands off, lower it", "A jack under it"), ("Measure its depth", "Under the sender opening, top to bottom")])

row("CP43", "Fit the pump hanger through the tank's top, cut to the tank's depth", st=S10, track=TR, zone="fuel/pump", gate="CP46",
    brief=B("The Walbro 255 hangs in the tank in its hanger, sealed.", where="Bench, outside", time="2-3 h",
            tools=["Hole saw or the opening as it is", "Drill", "Files", "Fuel-resistant gasket"], parts=["FP01"],
            before=["The tank empty and aired out for a day", "No flame or spark"],
            know=["The tank's top is cut for the hanger (fb_items Fuel tank: modify) [fb_items]", "The opening is DS12's [DS12]",
                  "Before any heat or grinding near a tank, it is steam-cleaned of vapour - the factory's rule [00-CAR PR-071.06]"],
            why="The engine is fed from it (IN08).", done_when="The hanger sealed in the opening, the pump's sock 10-15 mm above the bottom.",
            record="Done.", if_skipped="Not possible."),
    steps=[("Cut the hanger to depth", "The sock 10-15 mm above the floor"), ("Open the tank top if needed", "Hand tools or a hole saw only", "", "Never a grinder or a torch on a fuel tank"),
           ("Seal it in", "Gasket, bolts even")])

row("CP47", "Refit the fuel tank", st=S10, track=TR, zone="fuel/tank", gate="CP43",
    brief=B("The tank is back in, its bands tight, the vent and filler hoses on.", where="Under the rear", time="1 h", tools=["Jack", "Sockets"],
            know=["Refit in reverse: hoses onto the fittings, then the filler hose [00-CAR PR-071.07, PR-071.08]"],
            why="CP44 joins the new lines to it.", done_when="The tank up, bands tight, filler and vent hoses on.", record="Done.",
            if_skipped="Not possible."),
    steps=[("Lift it into place", "A jack under it"), ("Bands on", ""), ("Filler and vent hoses on", "")])

row("CP44", "Run the new feed and return lines along the floor, clipped", st=S10, track=TR, zone="fuel/lines", gate="CP47 BR21 CP01",
    brief=B("The new 3/8 in feed and 5/16 in return run from the tank to the bay, clipped.", where="Under the car", time="3 h", tools=["Line cutter", "Clips"],
            parts=["FP03", "FP04", "FP06"],
            know=["New lines end to end; the FB's steel pipes come out (D-646) [parts FP03, FP04]", "DR02 routed them away from the exhaust, 25 mm minimum from it [DR02, CD06]"],
            why="IN08 joins them at the rail.", done_when="Both lines in, clipped every 300 mm, capped at the bay end.", record="Done.",
            if_skipped="Not possible."),
    steps=[("Old steel pipes out", ""), ("Lay the new lines", "DR02's path"), ("Clip them", "Every 300 mm, cushioned clamps"), ("Join at the tank", "Quick-connects onto the hanger's outlets")])

row("CP48", "Flush the FB radiator and have it pressure-tested", st=S10, track=TR, zone="radiator", gate="CP19",
    brief=B("The radiator is clean inside and holds pressure.", where="Garage or a radiator shop", time="1 h, or a shop's day", parts=["CO01"],
            know=["Cap valve 75-105 kPa (11-15 psi); test the cap, then the radiator; any leak is soldered or the radiator replaced [00-CAR SP-052, PR-041]"],
            why="The FB's radiator is kept for W1 (D-641).", done_when="It holds its test pressure for a minute with no drop.",
            record="Done; the shop's price if used.", if_skipped="An untested radiator: a leak shows at the first runs."),
    steps=[("Flush it", "A hose in the top neck until it runs clear"), ("Pressure test", "A shop's tester, or a rented one"), ("Look at the cap", "Replace it if its gasket is cracked")])

row("CP49", "Fit the radiator and the puller fan, where CD06 places them", st=S10, track=TR, zone="radiator", gate="CP48 BR22 CP02",
    brief=B("The radiator and fan are mounted in the bay.", where="The bay", time="2 h", tools=["Sockets"], parts=["CO02"],
            know=["The radiator may move forward into the 254 mm ahead of it (D-654) [BP07]", "One electric puller on its own relay and fuse (D-468, HO02) [BP07]"],
            why="IN09 connects the hoses.", done_when="Radiator and fan mounted, the fan's plug ready for the leg.", record="Done.",
            if_skipped="Not possible."),
    steps=[("Radiator in", "At CD06's position"), ("Fan on", "On the engine side, pulling")])

row("CP51", "Lay out the BP leg on the bench to its drawing, each wire cut to DR03's length", st=S10, track=TR, zone="wiring", gate="DR03 K8 BR29",
    brief=B("The leg's wires are cut and laid out on a board as the drawing shows.", where="Bench", time="A day", tools=["A board with nails or a harness jig", "Wire cutters", "Labels"],
            know=["The leg's lengths come from DR03; the cavities from K5 and electrical [DR03, K5]", "The pin letters are K8's from the parts [K8]"],
            why="CP52 crimps the bay-end connectors on it.", done_when="Every wire cut, labelled at both ends, laid on the board.", record="Done.",
            if_skipped="Not possible: the BP needs its leg."),
    steps=[("Print the leg drawing", "From DR03's result"), ("Cut each wire", "Its length plus the drawing's margin"), ("Label both ends", "")])

row("CP52", "Crimp and pin the bay-end connectors onto the leg", st=S10, track=TR, zone="wiring", gate="CP51",
    brief=B("Every device's connector is on the leg's bay end, pinned to the letters K8 read.", where="Bench", time="A day", tools=["Crimp tools for each terminal family", "Heat gun"],
            know=["The pigtails from the donor (BI05) or the yard (BR27) give the connector bodies [bp_items BI05]"],
            why="IN03 plugs them in.", done_when="Each connector on, pull-tested, matching K8's letters.", record="Done.",
            if_skipped="Not possible."),
    steps=[("Crimp each terminal", "Pull-test every one"), ("Pin it", "Into the cavity K8 names"), ("Seal and sleeve", "")])

row("CP53", "Pass the leg through the firewall grommet", st=S10, track=TR, zone="wiring", gate="CP52",
    note="The grommet is chosen for a 25 mm bundle and the firewall hole follows its datasheet (confirm the bundle before drilling)",
    brief=B("The leg passes the firewall, sealed.", where="Firewall", time="1 h", tools=["Drill and hole saw for the grommet (if a new hole)"],
            know=["The grommet is chosen for a 25 mm bundle (confirm the bundle before drilling) [CP09's old note]"],
            why="CP09 pins the dash ends inside.", done_when="The leg through, the grommet seated.", record="Done; the bundle's measured diameter.",
            if_skipped="Not possible."),
    steps=[("Measure the bundle", "Its diameter at the grommet"), ("Drill if needed", "To the grommet's datasheet"), ("Pass and seat it", "")])

row("CP09", "Pin the leg's dash ends to their cavities and fit the EMU Black at the dash", st=S10, track=TR, zone="wiring", gate="CP53 K5",
    note="Pin the dash ends to ls_cavities (D-444) after the bundle has passed the grommet",
    brief=B("The leg's dash end is in its receptacles and the ECU is mounted and plugged.", where="Under the dash", time="A day", parts=["EC01", "EL01"],
            know=["Every ECU pin to its cavity is in ecu_pins and electrical's cavities (D-653) [K5]"],
            why="IN03 connects the bay end; TU08's map loads into the ECU.", done_when="Every dash-end conductor pinned; the ECU mounted and plugged.", record="Done.",
            if_skipped="Not possible."),
    steps=[("Pin each conductor", "To its cavity per K5"), ("Mount the ECU", "Where electrical's CAD places it"), ("Plug it in", "")])

close("CP07", "dropped", "Split into CP48 (flush and test), CP49 (radiator and fan) and IN09 (hoses and tank) (D-659)")
