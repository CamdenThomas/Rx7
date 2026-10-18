"""Stage 07 - the engine serviced and dressed for the FB on its stand (D-640: fluids, filter, thermostat,
plugs if worn, sensors, the oil-pressure tee - nothing more unless a check calls for it).

RB05 bundled the oil, filter, coolant, plugs and thermostat; RB06 the sensors and the PCV; RB07 the slave
and the gearbox oil; DB01 the whole dressing: one job per row now (D-659).
"""
from common import B, close, row, stage

S = stage("07", "Service and dress the engine on the stand")
TR = "build"

close("RB05", "dropped", "Split into RB09 (filter), RB10 (oil), RB11 (plugs) and RB12 (thermostat); the coolant goes in at IN17 (D-659)")

row("BR05", "Buy only what BD08's ruling calls for: the belt kit, the clutch slave, a starter", st=S, track=TR, zone="bp", gate="BD08",
    brief=B("Whatever the home checks found missing or worn is ordered - and nothing else.", where="Online", time="20 min",
            parts=["EN03", "CL07"],
            know=["The belt kit with water pump is about $46-117 [parts EN03]", "The Dorman slave CS37904 is about $45, only if missing or leaking [parts CL07]",
                  "A missing starter is RK11: a remanufactured Miata starter (direct drive, 0.95 kW) [risks RK11, 00-CAR SP-1904]"],
            why="RB02 (belt) and RB07 (slave) use them.",
            done_when="Each part BD08 named is ordered; if BD08 named none, this row is done with nothing bought.",
            record="Done; what you bought and paid.", if_skipped="The fix BD08 chose is not done: the risk it answered stays (RK02 belt, RK11 starter or slave)."),
    steps=[("Read BD08's ruling", "Which fix it chose"), ("Order those parts", "From the cart's lines for EN03, CL07 or a starter")])

row("PO01", "Clean the engine's outside enough to see any leak, and nothing more", st=S, track=TR, zone="bp", gate="BD27",
    brief=B("The outside is clean enough that a new leak would show.", where="Garage, outside if you can", time="1 h",
            tools=["Degreaser (water-based)", "Brushes", "Rags", "Plastic bags and tape"],
            know=["Cleaning is only to see leaks; the show finish is the luxury stage's (D-640) [D-629]"],
            why="After the first start (IN06, IN23) a fresh leak is visible against clean metal.",
            done_when="The block, pan and gearbox joint wiped clean of old oil.", record="Done.",
            if_skipped="A leak after the first start is harder to trace, but nothing breaks."),
    steps=[("Cover the electrics", "Bags over the alternator, the coil pack and the sensors' plugs"),
           ("Degrease and wipe", "Brush on, rinse lightly or wipe off; no pressure washer on the electrics"),
           ("Let it dry", "Then take the bags off")])

row("RB02", "Only if BD08 calls for it: fit the new timing belt (and the water pump only if it weeps)", st=S, track=TR, zone="bp", gate="BD08 BR05",
    brief=B("A new belt is on, timed and tensioned - only if BD08 ruled it.", where="Garage, the engine on the stand", time="3-4 h",
            tools=["Socket set, breaker bar", "Torque wrench (BR14)", "A crank pulley holder", "Paint marker"],
            parts=["EN03"],
            know=["Belt deflection 9.0-11.5 mm at 98 N between pulleys; tensioner lock bolt 38-51 N·m [00-CAR SP-1889]",
                  "Crank pulley bolts 13-17 N·m; water pump pulley bolts 7.9-10.7 N·m [00-CAR SP-1890]",
                  "Valve timing for checking: IN opens 5 BTDC, EX closes 14 ATDC [00-CAR SP-1884]"],
            why="Settles RK02 when the belt is old.",
            done_when="The marks line up after turning the crank two full turns by hand, and the deflection is in range.",
            if_not="If the marks do not line up after two turns, the belt is a tooth off: loosen the tensioner and set it again. Never crank with the starter until they line up.",
            record="Done; or 'not needed' if BD08 did not call for it.",
            if_skipped="The old belt stays (RK02): the BP is commonly called non-interference (confirm), so a snapped belt strands the car rather than wrecking the engine."),
    steps=[("Set cylinder 1 to top dead centre", "Turn the crank clockwise until the crank pulley's mark meets the timing cover's TDC mark and the cam pulleys' marks align with the head's"),
           ("Mark everything", "Paint marks across belt and pulleys before removal"),
           ("Remove the old belt", "Crank pulley off (four bolts), lower cover off, loosen the tensioner, belt off", "", "Never turn a cam or the crank with the belt off"),
           ("Fit the new belt", "Crank, idler, exhaust cam, intake cam, tensioner - no slack on the tension-free side"),
           ("Tension it", "Release the tensioner onto the belt, turn the crank two turns, check the marks and the deflection, lock the bolt 38-51 N·m", "9.0-11.5 mm deflection at 98 N"),
           ("Refit the covers and pulley", "13-17 N·m on the pulley bolts")])

row("RB04", "Fit the oil-pressure sensor on its tee, the plugged turbo-feed port on the other side", st=S, track=TR, zone="bp/oil", gate="BD08 BR28",
    brief=B("The oil-pressure sensor sits on a tee in place of the switch, with the spare port plugged.", where="Garage", time="30 min",
            tools=["Wrenches", "Thread sealant for tapered pipe threads"], parts=["OL01"],
            know=["The switch is replaced by a sensor on a tee with a plugged turbo-feed port (D-630) [bp_items BI13, parts OL01]",
                  "The port's thread was read at BD37 [BD37]", "The original switch torque is 12-17 N·m [00-CAR SP-1887]"],
            why="The ECU and the cluster read oil pressure through it (electrical HO04-HO11); the turbo stage feeds from the plugged port.",
            done_when="Tee, sensor and plug fitted, sealed, and pointing where the leg's connector can reach.",
            record="Done.", if_skipped="The engine runs on the original switch: only a warning light, no pressure reading for the tune or the cluster."),
    steps=[("Remove the switch", "Back of the block near the filter"),
           ("Fit the tee", "Sealant on the tapered threads only, snug then aligned - not over-tight in aluminium"),
           ("Fit the sensor and the plug", "Sensor on one outlet, the plug on the other")])

row("RB09", "Fit a new oil filter", st=S, track=TR, zone="bp/oil", gate="BD08 BR28",
    brief=B("A new filter is on.", where="Garage", time="10 min", tools=["Filter wrench, band type"], parts=["EN05"],
            know=["Oil the new filter's gasket, hand tight then about 1/8 turn more - the FB's rule, the same practice [00-CAR PR-005]"],
            why="RB10 fills the oil next.", done_when="The filter is on, hand tight plus a little.", record="Done.",
            if_skipped="The old filter stays with unknown miles on it."),
    steps=[("Oil the gasket", "A smear of new oil on the filter's rubber ring"),
           ("Spin it on", "Hand tight, then about 1/8 turn more", "", "Never a chain-type wrench")])

row("RB10", "Fill the engine with 4.0 US qt of new oil, the engine upright on the stand", st=S, track=TR, zone="bp/oil", gate="RB09 RB04",
    brief=B("The engine holds the right oil to the full mark.", where="Garage", time="15 min", tools=["Funnel"], parts=["EN05"],
            before=["The drain plug is in at 30-41 N·m (BD02)", "The stand is locked upright - oil leaks out of a tilted engine"],
            know=["Capacity 4.0 US qt (3.75 L) with the filter [00-CAR SP-1886]"],
            why="RB08's pre-lube and the first start need it.",
            done_when="The dipstick reads at the full mark after five minutes' settling.", record="Done; the oil's grade in the words.",
            if_skipped="Not possible: an engine cannot be turned with no oil."),
    steps=[("Pour it in", "Through the cam cover's filler cap, about 3.5 qt first"),
           ("Check the dipstick", "Wait five minutes; top up to the full mark", "Between the marks, at the top", "Keep the stand locked upright from now on")])

row("RB11", "Take the plugs out, look at them, gap them to 1.0 mm and refit at 18 N·m", st=S, track=TR, zone="bp", gate="BD08 BR28", reply="choice",
    choices="reused, gapped|replaced with new",
    brief=B("Four good plugs are in at the right gap and torque.", where="Garage", time="30 min",
            tools=["Spark plug socket 5/8 in", "Gap gauge", "Torque wrench (BR14)"], parts=["EN05"],
            know=["NGK BKR5E-11 or BKR6E-11, gap 1.0 mm, torque 18 N·m (13 ft-lb) [00-CAR SP-1894]"],
            why="The first start (IN06) and the tune need a clean spark.",
            done_when="Four plugs in, each gapped and torqued.",
            if_not="A plug that is oily, white-blistered or has a cracked insulator: replace all four and photograph the bad one.",
            record="Pick the choice; the plugs' look in the words.",
            if_skipped="The old plugs stay; a fouled one shows as a misfire at the first start."),
    steps=[("Plugs out", "Coil wires off by the boots"), ("Look", "Tan or grey tips are normal"),
           ("Gap", "1.0 mm"), ("Refit", "Hand-start the thread, then 18 N·m", "", "Cross-threading an aluminium head is a costly repair: start by hand")])

row("RB12", "Fit a new thermostat with a new gasket", st=S, track=TR, zone="radiator", gate="BD08 BR28",
    brief=B("A new thermostat is in.", where="Garage", time="30 min", tools=["Sockets", "Torque wrench (BR14)", "Gasket scraper (plastic)"], parts=["EN04", "EN05"],
            know=["Thermostat opens 86.5-89.5 C, sub valve 83.5-86.5 C, full open 100 C [00-CAR SP-1901]",
                  "Thermostat housing bolts 19-25 N·m [00-CAR SP-1892]"],
            why="The thermostat is the cheap part that cooks an engine (RB05's old note); its age is unknown.",
            done_when="The new thermostat in, the housing torqued.", record="Done.",
            if_skipped="The old thermostat stays: if it sticks shut, the engine overheats on the first runs - watch the temperature at IN06."),
    steps=[("Housing off", "Two or three bolts on the thermostat housing"), ("Clean the faces", "Plastic scraper; no gouges"),
           ("New thermostat and gasket in", "The jiggle valve at the top, the spring into the engine"), ("Housing back on", "19-25 N·m")])

row("RB13", "Clean every sensor's and injector's connector and look for broken latches", st=S, track=TR, zone="wiring", gate="BD08",
    brief=B("Every connector on the engine is clean and its latch works.", where="Garage", time="45 min",
            tools=["Electrical contact cleaner", "A small brush", "Dielectric grease"],
            know=["Sensors are cleaned, not replaced (D-640) [D-640]", "The devices are bp_devices DV01-DV24 [BP05]"],
            why="The leg's connectors (CP52) plug onto these; a corroded pin is a fault the tune chases for hours.",
            done_when="Each device's socket is clean and dry, latches intact.",
            record="Done; any broken latch in the words.", if_skipped="Old connectors are used as they are; a bad contact shows as a fault code later."),
    steps=[("Spray and brush each socket", "Injectors, coil, cam and crank sensors, coolant sensors, idle valve, TPS, O2"),
           ("Look at each latch", "Press it: it should spring back"), ("A dab of dielectric grease", "On the seal, not in the pins")])

row("RB14", "Check the PCV valve and the breather hoses", st=S, track=TR, zone="intake", gate="BD08", reply="choice",
    choices="valve rattles, hoses good|replaced the valve or a hose",
    brief=B("The crankcase ventilation works.", where="Garage", time="15 min",
            know=["The PCV and breather hoses are kept and re-routed to the new intake tube (DR04) [bp_items BI34]"],
            why="A stuck PCV makes oil leaks and a bad idle the tune would chase.", done_when="One choice picked.", record="Pick the choice.",
            if_skipped="The PCV is used as it is."),
    steps=[("Pull the PCV valve", "From the intake side of the cam cover"), ("Shake it", "It should rattle"), ("Look at the hoses", "Soft, not cracked")])

row("RB06", "Fit the linear throttle position sensor in place of the idle switch", st=S, track=TR, zone="intake", gate="BD08 BR23",
    brief=B("The linear TPS is on the throttle body, reading the full travel.", where="Garage", time="30 min",
            tools=["Screwdrivers", "A multimeter"], parts=["AI02"],
            know=["The M/T throttle sensor is an idle switch only; it is replaced by a linear one (D-637) [bp_items BI22]",
                  "A yard Miata automatic's linear TP sensor, or the Flyin' Miata kit with the BMW sensor [parts AI02]"],
            why="The EMU Black fuels from throttle position at transients; without a linear signal it cannot (TU08).",
            done_when="The sensor is on and its signal sweeps smoothly from closed to wide open on the meter.",
            if_not="If the signal jumps or dead-spots, the sensor or its adapter is wrong: say so; Claude finds the fix.",
            record="Done; the closed and open voltages in the words if you measured them.",
            if_skipped="The engine cannot be tuned properly: not skippable for W1."),
    steps=[("Remove the idle switch", "Two screws on the throttle body's side"),
           ("Fit the linear sensor", "On its adapter if it needs one, the shaft's flat aligned"),
           ("Check the sweep", "Meter on the signal pin with 5 V fed (or ohms across the track): smooth change from closed to open")])

row("RB07", "Press the clutch slave by hand on the bench and watch the release fork move", st=S, track=TR, zone="trans", gate="BD08", reply="choice",
    choices="moves smoothly, no leak|sticks or leaks|slave was missing",
    note="D-640: the clutch and flywheel are kept; this is the gearbox's last home check",
    brief=B("The slave and release fork are known to work.", where="Garage", time="15 min",
            know=["The slave cylinder bore is 19.05 mm (0.750 in) [00-CAR SP-1907]", "A leaking or missing slave is renewed: Dorman CS37904 [parts CL07]"],
            why="BR05 buys a new slave if this fails.", done_when="One choice picked.", record="Pick the choice.",
            if_skipped="A bad slave is found when the clutch pedal is first pressed (IN11), with the gearbox in the car."),
    steps=[("Push the slave's rod", "By hand, steady pressure", "The fork moves and returns; no fluid weeps at the rod"),
           ("Look at the boot", "Wet inside the boot means a leak")])

row("RB15", "Refill the gearbox with 2.0 L of 75W-90 GL-4 gear oil", st=S, track=TR, zone="trans", gate="BD06 BR28",
    brief=B("The gearbox holds new oil to the filler hole.", where="Garage", time="20 min", tools=["A gear oil pump or squeeze bottle"], parts=["TR01"],
            know=["2.0 L (2.1 US qt), SAE 75W-90 GL-4; 80W-90 above 10 C [00-CAR SP-1908]"],
            why="The gearbox runs on it from the first start.", done_when="Oil runs out of the filler hole when the gearbox sits level; filler plug in.",
            record="Done; the oil's brand in the words.", if_skipped="Not possible: it was drained at BD06."),
    steps=[("Gearbox level", "On blocks so the case is level"), ("Pump it in", "Through the filler hole until it starts to run out"), ("Filler plug in", "Snug")])

row("RB08", "Pre-lube the engine on the stand: turn it by hand until the oil pressure builds", st=S, track=TR, zone="bp/oil", gate="RB10 RB02",
    brief=B("Oil has reached the bearings and the cam before the engine first cranks.", where="Garage", time="30 min",
            tools=["Breaker bar and crank socket", "A mechanical oil pressure gauge on the tee's spare port (optional)"],
            know=["Hot oil pressure is 15-28 psi at 1,000 rpm and 43-56 psi at 3,000 rpm - hand turning makes only a little [00-CAR SP-1885]"],
            why="An engine that sat dry for months is spared a dry start (IN06).",
            done_when="About twenty turns by hand, smooth, no new noise.",
            record="Done.", if_skipped="The engine's first crank (IN20) pre-lubes it instead - IN20 cranks with fuel and spark off until pressure shows, which does the same job."),
    steps=[("Turn it slowly by hand", "Clockwise from the front, twenty full turns"),
           ("Watch for oil", "At the cam journals with the oil filler cap off, a little oil appears", "", "Never backwards")])

row("DB01", "Take off the Miata-only parts the plan deletes, and leave the power-steering pump bolted on with its belt off", st=S, track=TR, zone="bp",
    gate="RB08 DR02 DR03",
    note="D-628. This is the engine as it goes in: nothing is added to it in the car but the connections. D-659: the power-steering pump stays (bp_items BI07, provision) with its belt off - a dry pump must not spin",
    brief=B("The engine is dressed for the FB: every part bp_items deletes is off, its port plugged.", where="Garage", time="2 h",
            tools=["Sockets, wrenches, screwdrivers", "Port plugs and caps to fit (from the cart)", "Bags and labels"],
            know=["Deleted: the vane airflow meter (BI19), the radiator fan thermo-switch with its port plugged (BI18), the cruise cable bracket (BI27), the PRC solenoid with the regulator's vacuum line straight to the manifold (BI29) [bp_items]",
                  "Kept: the power-steering pump (BI07) and the A/C compressor (BI08), unloaded until luxury [bp_items]"],
            why="DB01 is the engine as it goes in (IN07); DR02 and DR03 set where the lines and wires go first.",
            done_when="Each deleted part off and bagged, its port plugged, and the power-steering belt off.",
            record="Done; anything that would not come off, in the words.",
            if_skipped="The deleted parts stay on and in the way: the airflow meter cannot stay (the intake tube replaces it), so at least that step is needed."),
    steps=[("Airflow meter off", "If it came with the package: the intake hose and the meter between the filter box and the throttle body - bag and label it"),
           ("Fan thermo-switch out, port plugged", "On the coolant outlet; a plug of the same thread with sealant"),
           ("Cruise bracket off", "On the intake, where the cruise cable mounted"),
           ("PRC solenoid off", "Its vacuum line from the regulator now goes straight to the intake manifold's vacuum port"),
           ("Power-steering belt off", "Loosen the pump's adjuster and slip the belt off; the pump stays bolted on", "", "A pump with no fluid must not spin")])
