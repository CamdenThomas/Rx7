"""Stage 10 - the car prepared (the removal, the bay's readings and its strip moved up to s01_out.py, D-671): bay, tunnel, mounts, pedals, fuel, cooling and the leg (D-630). One job per row (D-659).
"""
from common import B, PHOTO, TAPE, close, keep, row, stage

TR = "build"
S10 = stage("10", "Prepare the car: bay, tunnel, mounts, pedals, fuel, cooling, leg")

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

row("CP35", "Print the mount plates' and the gearbox crossmember's drawings at full size and cut card templates", st=S10, track=TR, zone="mounts", gate="CD09 DS07 DS14",
    brief=B("Card templates of every mount part exist at full size.", where="Desk and garage", time="1 h", tools=["Printer", "Card", "Scissors", "Ruler"],
            know=["DS07 designed the plates and crossmember; CD09 re-checked them [DS07, CD09]"],
            why="CP36 tries them on the car before steel is cut.", done_when="One card template per plate and for the crossmember, scale checked.",
            record="Done.", if_skipped="Steel is cut straight from the drawings; a mistake costs a plate."),
    steps=[("Print at 100 %", "Check the scale bar"), ("Glue to card and cut out", "Holes punched at the bolt centres")])

row("CP36", "Try the card templates on the crossmember and the engine's brackets", st=S10, track=TR, zone="mounts", gate="CP35 M02 DS14",
    reply="choice", choices="every hole lines up|a hole is off - photographed",
    brief=B("The templates' holes are proven to line up before steel is cut.", where="The bay and the engine on the stand", time="1 h", tools=["Bolts to hold the card"],
            know=["The mount pads were measured at M02 [M02]"],
            why="CP37 has the steel cut to proven templates.", done_when="One choice picked.", record="Pick the choice.",
            if_skipped="The shop cuts from the drawings unchecked."),
    steps=[("On the crossmember", "Each plate's template on its pad, bolts through the holes"), ("On the engine", "The same on the BP's mount brackets")])

row("CP37", "Have a shop cut and weld the mount plates and the gearbox crossmember", st=S10, track=TR, zone="mounts", gate="CP36 BR25 DS14",
    brief=B("The mount plates and the crossmember are made in steel.", where="A local welding shop", time="A week at the shop",
            parts=["MT02"], know=["The plates are cut and welded by a shop (D-649) [parts MT02]"],
            why="CP04 fits them.", done_when="The parts are home, painted or primed.", record="Done; the shop's price.",
            if_skipped="Not possible: the engine needs mounts."),
    steps=[("Take the templates and the drawings", "And the steel (BR25)"), ("Agree the price and date", ""), ("Collect and check against the templates", "")])

row("CP04", "Fit the mount plates and rubbers, and the gearbox crossmember's body brackets", st=S10, track=TR, zone="mounts", gate="CP37 CP02 DS14",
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

row("CP43", "Fit the pump hanger through the tank's top, cut to the tank's depth", st=S10, track=TR, zone="fuel/pump", gate="CP46",
    brief=B("The Walbro 450 E85 (F90000267) hangs in the tank in its hanger, sealed.", where="Bench, outside", time="2-3 h",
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

row("CP44", "Run the new feed and return lines along the floor, clipped", st=S10, track=TR, zone="fuel/lines", gate="CP47 CP57 BR21 CP01",
    brief=B("The new 3/8 in feed and 5/16 in return run from the tank to the bay, clipped.", where="Under the car", time="3 h", tools=["Line cutter", "Clips"],
            parts=["FP03", "FP04", "FP06"],
            know=["New lines end to end; the FB's steel pipes come out (D-646) [parts FP03, FP04]", "DR02 routed them away from the exhaust, 25 mm minimum from it [DR02, CD06]"],
            why="IN08 joins them at the rail.", done_when="Both lines in, clipped every 300 mm, capped at the bay end.", record="Done.",
            if_skipped="Not possible."),
    steps=[("Check the old steel pipes are out", "Taken out at CP57"), ("Lay the new lines", "DR02's path"), ("Clip them", "Every 300 mm, cushioned clamps"), ("Join at the tank", "Quick-connects onto the hanger's outlets")])

close("CP48", "dropped", "D-852 (2026-10-28): the final aluminium radiator replaces the FB's at W1, so the FB's is not flushed; it leaves the car at CP19")

row("CP49", "Fit the Mishimoto radiator and its black shroud with the two fans, where CD06 places them (D-859)", st=S10, track=TR, zone="radiator", gate="CP19 BR22 CP02",
    brief=B("The radiator and its shroud with the fans are mounted in the bay.", where="The bay", time="2 h", tools=["Sockets"], parts=["CO01", "CO02"],
            know=["The radiator may move forward into the 254 mm ahead of it (D-654) [BP07]", "The shroud's two 12 in fans on their own relay and fuse (D-468, HO02, D-859); their current is measured on the bench for the fuse [parts CO02]", "The pressure cap stays on the radiator; the recovery bottle goes in the left bumper corner (D-847, provisional) [BP07]"],
            why="IN09 connects the hoses.", done_when="Radiator and fan mounted, the fan's plug ready for the leg.", record="Done.",
            if_skipped="Not possible."),
    steps=[("Radiator in", "At CD06's position"), ("Shroud on", "The Mishimoto shroud with its two fans on the radiator's engine side")])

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

row('CP53', "Bring the leg's bay side to the Engine Bulkhead on the passenger firewall and mate it with its receptacle (DP-BHD; electrical D-803, D-824)", st=S10, track=TR, zone="wiring", gate='CP52',
    note="The grommet is chosen for a 25 mm bundle and the firewall hole follows its datasheet (confirm the bundle before drilling) · · · 2026-10-23 (electrical D-803): the engine project builds the bay side from the BP's devices to the jump box's bay connector (the firewall bulkhead, electrical D-795); its pinout is written once on electrical's housings (Y162) - CP53's grommet is the jump box · · · · 2026-10-23 (electrical Y159): the grommet is gone - the leg crosses the firewall through the jump box, whose hole and fitting are electrical's (Y156); the connector follows the leg's count (electrical Y162). · · · · 2026-10-23 (electrical Y162, D-808): the engine leg's connector is DP-BHD, one DRB 102-way pair through the jump box's inboard wall - its pinout is electrical's housings / cavities DP-BHD; this side is the plug (DRB16-102SAE). · 2026-10-27 (electrical D-824): the leg's bay side mates the Engine Bulkhead (DP-BHD) on the passenger firewall - its own hole, not the jump box's wall",
    brief=B("The leg's bay side is mated with the Engine Bulkhead's receptacle (DP-BHD), latched.", where='Engine bay, the passenger firewall at the Engine Bulkhead', time='0.5 h', tools=["None: the Engine Bulkhead, its firewall hole and its cabin side are electrical's (Y156)"], parts=[],
            before=[], know=["The leg crosses the firewall through the Engine Bulkhead, not a grommet: its bay side ends in the DRB 102-way plug that mates the bulkhead's receptacle, its count set by electrical Y162 [electrical D-803, D-824]"], why="CP09 pins the leg's ends to the Engine Bulkhead's pinout (DP-BHD).", done_when="The leg's bay connector mated with the Engine Bulkhead's receptacle, its latch home and its lock in.",
            if_not='', record="Done; the leg's length from the Engine Bulkhead to its first breakout.", if_skipped='Not possible.'),
    steps=[('Lay the bay side to the Engine Bulkhead', "Along the firewall to the Engine Bulkhead's flange, clipped, no strain at the connector", 'It reaches with a drip loop below the connector', ''),
           ('Mate the connector', "Its key to the receptacle's, pushed home until the latch clicks", 'It does not pull off by hand', ''),
           ('Lock it', "The connector's secondary lock in; tug-test", 'The lock seated', '')])

row("CP09", "Pin the leg's dash ends to their cavities and fit the EMU Black at the dash", st=S10, track=TR, zone="wiring", gate="CP53 K5",
    note="Pin the dash ends to ls_cavities (D-444) after the bundle has passed the grommet",
    brief=B("The leg's dash end is in its receptacles and the ECU is mounted and plugged.", where="Under the dash", time="A day", parts=["EC01", "EL01"],
            know=["Every ECU pin to its cavity is in ecu_pins and electrical's cavities (D-653) [K5]"],
            why="IN03 connects the bay end; TU08's map loads into the ECU.", done_when="Every dash-end conductor pinned; the ECU mounted and plugged.", record="Done.",
            if_skipped="Not possible."),
    steps=[("Pin each conductor", "To its cavity per K5"), ("Mount the ECU", "Where electrical's CAD places it"), ("Plug it in", "")])

close("CP07", "dropped", "Split into CP48 (flush and test), CP49 (radiator and fan) and IN09 (hoses and tank) (D-659)")
