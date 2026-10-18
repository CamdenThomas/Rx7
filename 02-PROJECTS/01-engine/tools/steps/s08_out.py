"""Stage 08 - the 12A and the 3N71B automatic come out (D-639: only once the BP is serviced on its stand,
the design frozen and the car-prep parts in hand). One job per row (D-659), in the factory order:
the automatic out from below first (PR-194, 1980 manual), then the 12A lifted out alone (PR-025, the 1985
manual - another year's, so every step there is checked against the car).

CP01 keeps its id for the lift itself, so everything gated on CP01 still waits for the engine to be out.
"""
from common import B, close, row, stage

S = stage("08", "Take out the 12A and the automatic")
TR = "build"
READY = "DB01 DS11 BR20 BR21 BR22 BR23 BR24 BR25 BR26"
SAFE = ["Car on level ground, parking brake on, wheels chocked", "Battery disconnected (CP12) for every row after CP12"]

row("BR31", "Book the hoist and leveler for the day the 12A comes out", st=S, track=TR, gate=READY,
    brief=B("A hoist is at home for the lift (CP01).", where="Phone or the rental desk", time="15 min",
            know=["The hoist is needed for the 12A out and the BP in; bought and resold or rented each time [parts TL01]"],
            why="CP01 lifts the 12A out with it.", done_when="Booked for the day CP27's preparation is done, or the hoist from BR16 is still at home.",
            record="Done.", if_skipped="Not possible: the 12A cannot be lifted by hand."),
    steps=[("Book it", "For the weekend after CP11-CP26")])

row("CP11", "Photograph the bay, and label every connector and hose before anything comes off", st=S, track=TR, gate=READY,
    brief=B("Every connection in the bay is photographed and labelled, so nothing is lost when it comes apart.", where="The car", time="1 h",
            tools=["Masking tape and a marker", "Phone camera"],
            know=["The FB's electrical parts in the bay are electrical's: the engine side is unplugged here, the harness stays for 02-electrical [CP02's note]",
                  "Every part fb_items rules out (279) is photographed, then boxed or sold [fb_items, CP01's old note]"],
            why="The leg and the electrical work later (CP09, 02-electrical) use the photos; nothing in the old harness is cut.",
            done_when="Each connector and hose on the 12A tagged with a word, and a photo of each area of the bay.",
            record="Done; photo names.", if_skipped="Connections are pulled unlabelled: electrical's later work has to trace each one again."),
    steps=[("Photograph the bay", "From above, each side, and each cluster of connectors"),
           ("Label each connector", "Tape flag on both halves: what it is, e.g. 'WATER TEMP'"),
           ("Label each hose", "Tape flag: from - to")])

row("CP12", "Disconnect the battery and take it out of the car", st=S, track=TR, gate="CP11",
    brief=B("The car has no battery connected.", where="The car", time="10 min", tools=["10 mm wrench"],
            know=["The battery is the Ionic S9 lithium [00-CAR SP-231]"],
            why="Every row after this works on wiring and the starter cable; nothing can short.",
            done_when="Both cables off, negative first, the battery out and stored on a shelf.", record="Done.",
            if_skipped="Not safe to skip."),
    steps=[("Negative first", "Then positive"), ("Lift it out", "Store it charged, off the floor")])

row("CP13", "Drain the 12A's engine oil", st=S, track=TR, gate="CP12",
    brief=B("The 12A's oil is out.", where="Under the front of the car", time="20 min", tools=["Drain pan", "Wrench for the plug"], before=SAFE,
            know=["Drain, then refit the plug - the factory order begins this way [00-CAR PR-025.02]"],
            why="The 12A comes out dry, so it can be stored or sold without leaking.", done_when="Drained, plug back in.", record="Done.",
            if_skipped="The 12A leaks oil from every opening when it comes out."),
    steps=[("Drain it", "Plug at the pan's bottom"), ("Plug back in", "Snug")])

row("CP14", "Drain the coolant by taking the radiator's lower hose off", st=S, track=TR, gate="CP12",
    brief=B("The cooling system is empty.", where="The car", time="20 min", tools=["Drain pan, large", "Pliers"], before=SAFE + ["Engine cold"],
            know=["The FB holds 9.5 L (10 US qt) with the heater [00-CAR SP-050]", "Drain by taking the lower hose off the radiator [00-CAR PR-025.16]"],
            why="The radiator and hoses come off next.", done_when="No more coolant runs out.", record="Done.",
            if_skipped="Coolant floods the floor when the radiator comes out."),
    steps=[("Lower hose off", "At the radiator"), ("Let it drain", "Open the radiator cap to speed it"), ("Dispose of it properly", "", "", "Poisonous to pets")])

row("CP15", "Drain the automatic's fluid", st=S, track=TR, gate="CP12",
    brief=B("The automatic is drained.", where="Under the car", time="30 min", tools=["Drain pan", "Sockets"], before=SAFE,
            know=["The 3N71B holds 6.2 L (6.6 US qt) of Type F [00-CAR SP-1753]"],
            why="The gearbox comes out next (CP26) and is sold or stored.", done_when="The pan drained and refitted.", record="Done.",
            if_skipped="It leaks red fluid as it comes out."),
    steps=[("Loosen the pan", "Bolts at one end first, so it drains from one corner"), ("Drain", "Then refit the pan loosely with a few bolts")])

row("CP16", "Take the hood off with a helper, its hinge positions marked", st=S, track=TR, gate="CP12",
    brief=B("The hood is off and stored flat.", where="The car", time="30 min, two people", tools=["Sockets", "Marker", "Blanket"],
            know=["Mark the hinge positions, remove the stay, then the bolts with a helper holding one side [00-CAR PR-141]"],
            why="The hoist lifts the 12A out (CP01) and the BP in (IN01) through the open bay.", done_when="The hood is off, stored flat on a blanket.",
            record="Done.", if_skipped="The engine is lifted with the hood propped fully open - the hoist's boom often hits it."),
    steps=[("Mark the hinges", "Outline each hinge on the hood"), ("Stay off", ""), ("Bolts out, lift off", "Helper holds the other side", "", "The hood swings when the last bolt comes out")])

row("CP17", "Take off the air cleaner, and unhook the Weber's throttle, choke and hot-start cables and the fuel hoses (plugged)", st=S, track=TR, gate="CP16",
    brief=B("Nothing joins the carburettor to the car.", where="The bay", time="45 min", tools=["Screwdrivers, pliers", "Two hose plugs or bolts"],
            know=["Air cleaner off; accelerator, choke and hot start assist cables off; fuel main and return hoses off [00-CAR PR-025.14, PR-025.25, PR-025.27]"],
            why="The 12A comes out with the Weber on it.", done_when="The air cleaner is off and the cables and fuel hoses are free and plugged.",
            record="Done.", if_skipped="Not possible to lift the engine out otherwise."),
    steps=[("Air cleaner off", ""), ("Cables off", "Throttle, choke, hot start: note where each clamps"),
           ("Fuel hoses off and plugged", "A bolt in each hose, a cap on each pipe", "", "Fuel drips: rags, no flame, ventilate")])

row("CP18", "Unplug every engine connector and the engine earth - the harness stays in the car", st=S, track=TR, gate="CP11 CP16",
    brief=B("The 12A has no wire connected to it.", where="The bay", time="45 min",
            know=["The factory list: coil leads, pick-up coils, oil level, water temperature, oil pressure, oil thermo, coolant level, No.2 water temperature switch, choke heater, throttle sensor and solenoids, alternator, the earth [00-CAR PR-025.05 to PR-025.30]"],
            why="The old harness is electrical's to remove or reuse; nothing is cut.", done_when="Every connector on the 12A unplugged and tucked aside, still labelled.",
            record="Done.", if_skipped="Not possible."),
    steps=[("Unplug each labelled connector", "Press the latch; pull the connector, never the wires"),
           ("Undo the engine earth strap", "The strap from the engine to the body"),
           ("Tuck the harness aside", "Tie it back to the firewall")])

row("CP19", "Take out the radiator with its shroud, the fan and fan drive, and the automatic's cooler pipes at the radiator", st=S, track=TR, gate="CP14",
    brief=B("The radiator is out and safe for its flush and test.", where="The bay", time="1 h", tools=["Sockets", "Pliers", "Drain pan"],
            know=["Remove the fan and drive, then the radiator and shroud; the automatic's pipes come off the radiator first [00-CAR PR-025.18 to PR-025.20]",
                  "The FB's radiator is kept, flushed and pressure-tested (D-641) [parts CO01]"],
            why="CP48 flushes and tests it; the lift needs the room.", done_when="Radiator, shroud and fan out, the radiator standing upright.",
            record="Done.", if_skipped="Not possible: the 12A cannot clear the radiator."),
    steps=[("Cooler pipes off at the radiator", "Catch the fluid; cap the openings"), ("Fan and drive off", "Four nuts at the pump pulley"),
           ("Shroud and radiator out", "Lift straight up", "", "Fins bend easily: hold it by the tanks")])

row("CP20", "Disconnect the brake booster's vacuum hose, the heater hoses and the A/C compressor (unbolted and tied aside, lines on)", st=S, track=TR, gate="CP14",
    brief=B("Nothing else joins the 12A to the car.", where="The bay", time="45 min", tools=["Sockets", "Pliers", "Wire ties"],
            know=["Power brake vacuum hose, water hoses, and the A/C compressor unbolted from the engine if fitted [00-CAR PR-025.21, PR-025.31, PR-025.32]"],
            why="Leaves the 12A free to lift (CP01).", done_when="Booster hose and heater hoses off, the compressor (if fitted) hanging on a tie with its lines still connected.",
            record="Done.", if_skipped="Not possible."),
    steps=[("Booster vacuum hose off", "At the intake manifold"), ("Heater hoses off", "At the engine; cap the open necks"),
           ("Compressor unbolted", "If fitted: unbolt it from its bracket and tie it to the inner fender", "", "Never open the A/C lines: the refrigerant is under pressure")])

row("CP21", "Raise the car onto four stands", st=S, track=TR, gate="CP13 CP15",
    brief=B("The car stands securely on four jack stands, high enough to work under.", where="The garage", time="30 min",
            tools=["Floor jack", "Four jack stands, 3 ton"], before=["Level concrete"],
            know=["The car is raised and supported on stands for the propeller shaft and the gearbox [00-CAR PR-093.01, PR-194.03]"],
            why="CP22 to CP26 work from underneath.", done_when="On four stands at the factory lift points, shaken firmly without moving.",
            record="Done.", if_skipped="Not safe to skip.",
            ),
    steps=[("Lift at the front jacking point", "Stands under the front lift points"), ("Lift at the rear", "Stands under the rear points"),
           ("Shake test", "Push the car hard sideways", "It does not move", "Never work under a car held only by a jack")])

row("CP22", "Take the exhaust out from the manifold back", st=S, track=TR, gate="CP21",
    brief=B("The old exhaust is out of the car.", where="Under the car", time="1-2 h", tools=["Penetrating oil", "Sockets, breaker bar", "Support for the converter"],
            know=["Exhaust pipe front cover off, nuts at the exhaust manifold loosened, the converter supported so it cannot drop [00-CAR PR-025.35 to PR-025.37]",
                  "The old exhaust is out (fb_items); some heat protectors are kept if the new exhaust passes them [fb_items]"],
            why="The gearbox and the 12A come out past it; the new exhaust (IN10, IN24) runs differently.", done_when="All of the old exhaust lies on the floor.",
            record="Done.", if_skipped="Not possible."),
    steps=[("Soak the nuts", "Penetrating oil an hour before"), ("Support the converter", "On a jack"), ("Unbolt at the manifold", ""), ("Hangers off", "Lower it out")])

row("CP23", "Take out the propeller shaft, its flange marked, and plug the automatic's tail", st=S, track=TR, gate="CP21",
    brief=B("The propeller shaft is out and marked.", where="Under the car", time="30 min", tools=["Sockets", "Marker", "A plastic bag and a band for the tail"],
            know=["Mark the shaft's flange and the axle's companion flange; draw the shaft out; plug the extension [00-CAR PR-093]",
                  "Yoke to companion flange bolts 3.5-3.8 m-kg (25-27 ft-lb) when the new shaft goes in [00-CAR SP-173]",
                  "The FB's shaft is kept and shortened or lengthened by a shop (D-641) [parts DSF01]"],
            why="The gearbox comes out next; the shaft goes to the shop at CP39.", done_when="The shaft is out, marked, stored; the tail plugged.",
            record="Done.", if_skipped="Not possible."),
    steps=[("Mark the flanges", "One mark across both"), ("Rear flange bolts out", "Four"), ("Slide the shaft back and out", ""),
           ("Plug the tail", "Bag and band over the extension")])

row("CP24", "Unhook the automatic: speedometer cable, select rod, inhibitor switch, vacuum diaphragm tube, cooler pipes", st=S, track=TR, gate="CP23",
    brief=B("Nothing joins the automatic to the car except its bolts.", where="Under the car", time="45 min", tools=["Sockets", "Pliers", "Drain pan"],
            know=["Inhibitor coupler, vacuum diaphragm tube, speedometer cable, the select rod and the fluid pipes [00-CAR PR-194.02, PR-194.08]"],
            why="CP26 lowers it out.", done_when="Each one disconnected and tucked aside.", record="Done.", if_skipped="Not possible."),
    steps=[("Speedometer cable", "Unscrew at the gearbox"), ("Select rod", "Off the select lever"), ("Inhibitor switch coupler", "Unplug"),
           ("Vacuum tube", "Off the diaphragm"), ("Cooler pipes", "Off the gearbox; cap them")])

row("CP25", "Take out the starter", st=S, track=TR, gate="CP21 CP18",
    brief=B("The 12A's starter is out.", where="Under the car", time="20 min", tools=["Sockets"],
            know=["Starter wires off, bracket and starter out [00-CAR PR-194.05]"],
            why="The converter's bolts are reached through the lower cover, and the gearbox's bolts free.", done_when="The starter out and stored.",
            record="Done.", if_skipped="Not possible."),
    steps=[("Wires off", "The battery cable and the solenoid wire"), ("Bolts out", ""), ("Lift it out", "")])

row("CP26", "Lower the automatic out: the converter unbolted from the drive plate, both units supported, the gearbox slid back and down", st=S, track=TR, gate="CP22 CP24 CP25",
    brief=B("The automatic and its converter are out, on the floor.", where="Under the car", time="2 h, two people",
            tools=["Two jacks (a transmission jack is best)", "Sockets with long extensions", "Paint marker"],
            know=["Mark the drive plate and converter; unbolt the converter turning the engine to reach each bolt; a jack under each of engine and gearbox; remaining bolts out; the support's nuts off; slide back until the input shaft clears, then lower the gearbox and converter together [00-CAR PR-194.06 to PR-194.09]",
                  "The 3N71B with converter and fluid weighs about 140-160 lb (estimate) [DS09]"],
            why="The 12A then lifts out alone (CP01).", done_when="The automatic and converter lie on the floor; the engine is held by its mounts and a jack.",
            record="Done.", if_skipped="Not possible.",
            if_not="If the converter starts to slide off the input, stop and strap it to the gearbox before lowering further."),
    steps=[("Converter bolts out", "Through the lower cover, turning the engine by its front bolt to reach each"),
           ("Support both units", "Jack under the 12A's pan with a wood block; the transmission jack under the gearbox"),
           ("Bellhousing bolts and support nuts out", ""),
           ("Slide back and lower", "Back until the input clears, then down", "", "Keep the converter pushed onto the gearbox: it falls off the front")])

row("CP01", "Lift the 12A out with the hoist", st=S, track=TR, gate="CP17 CP18 CP19 CP20 CP26 BR31",
    note="Last possible moment (D-639): the 12A comes out only when the BP is serviced and dressed on its stand (DB01), the design is frozen (DS11) and the car-prep parts are in hand - their rows gate this stage. D-659: the removal is split into CP11-CP26; this row is the lift",
    brief=B("The 12A is out of the car and on the floor or a stand.", where="The bay, the hoist", time="1 h, two people",
            tools=["Hoist and leveler (BR31)", "Lifting chain", "Wood blocks"],
            know=["Remove the mount nuts, hook a sling to the engine hanger brackets, take up the slack, pull forward and lift out [00-CAR PR-025.39 to PR-025.41]",
                  "The 12A dressed with the Weber is about 290-310 lb (estimate) [DS09]",
                  "The 12A is not rebuilt (D-616); it is stored or sold [CP28]"],
            why="Everything in stages 09 and 10 needs the empty bay.", done_when="The 12A sits on blocks on the floor, the bay empty.",
            record="Done.", if_skipped="Not possible: the swap needs the bay empty."),
    steps=[("Hook the hoist", "Chain to both hanger brackets, the leveler between", "", "Every cable, hose and earth off first: check twice"),
           ("Mount nuts off", "Left and right"),
           ("Lift and tilt out", "Up a little, forward, then up and out over the radiator support", "", "Feet clear; a helper guides it"),
           ("Set it down", "On wood blocks")])

row("CP28", "Box, label and store or sell the 12A, the automatic, the Weber and the exhaust", st=S, track=TR, gate="CP01",
    brief=B("The old drivetrain is stored dry or sold.", where="Garage or online", time="A few hours over weeks",
            know=["Every part fb_items rules out is photographed, then boxed or sold [fb_items]", "The 12A screeched on its first crank after the breakdown and is not rebuilt (D-616) [D-616]"],
            why="Space in the garage; any sale offsets the swap's cost.", done_when="Each item stored, boxed and labelled, or sold.",
            record="Done; anything sold and its price, in the words.",
            if_skipped="The parts sit where they lie: nothing in the swap waits on it."),
    steps=[("Photograph each item", "For a listing"), ("Box and label", "Small parts bagged"), ("List or store", "RX7Club, local listings")])
