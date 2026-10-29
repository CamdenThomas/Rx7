"""Stage 11 - the engine in and connected; stage 12 - the first start and the base tune (W1's proof, D-648);
stage 13 - road legal (W2). One job per row (D-659): IN01-IN06 and TU01 each bundled several.
Building the base map and reading the logs is computer work - Claude's (TU08, TU09).
"""
from common import B, close, keep, row, stage

TR = "build"
S11 = stage("11", "Put the engine in and connect it")

close("IN02", "dropped", "Split into IN08 (fuel), IN09 (cooling), IN10 (exhaust stub), IN11 (clutch) (D-659)")
close("IN04", "dropped", "Split into IN16 (oil), IN17 (coolant), IN18 (gearbox); the clutch fluid is IN11's (D-659)")
close("CP06", "dropped", "Split: the pump is fitted at CP43 and the lines at CP44; its current is measured at IN21 (D-659)")

row("BR32", "Book the hoist and leveler for the day the engine goes in", st=S11, track=TR,
    gate="CP04 CP03 CP05 CP44 CP49 CP09 RB15 RB06 RB11 RB12 RB13 RB14 RB07 PO01",
    brief=B("A hoist and leveler are at home for IN07 and IN01.", where="Phone", time="15 min",
            know=["The third of the hoist's three uses [parts TL01]"],
            why="IN07 and IN01 need it.", done_when="Booked.", record="Done.", if_skipped="Not possible."),
    steps=[("Book it", "For the weekend the bay is ready")])

row("IN07", "Take the engine off the stand on the hoist", st=S11, track=TR, zone="bp", gate="BR32",
    brief=B("The engine hangs from the hoist, the stand head off its bellhousing face.", where="Garage", time="30 min", tools=["Hoist and leveler", "Sockets"],
            know=["The stand's arms bolt to the bellhousing holes [BD27]"],
            why="RB16 bolts the gearbox onto the freed face.", done_when="The engine on the hoist, the stand head unbolted.", record="Done.",
            if_skipped="Not possible."),
    steps=[("Hoist on", "Chain to both hanger brackets, slight tension"), ("Stand pin out, head off", "Unbolt the arms from the block"), ("Lower to blocks", "")])

row("RB16", "Bolt the gearbox back onto the engine, then the starter", st=S11, track=TR, zone="trans", gate="IN07",
    brief=B("Engine and gearbox are one unit again, the starter on.", where="Garage", time="1 h, two people", tools=["Torque wrench (BR14)", "Jack for the gearbox"],
            know=["Engine-to-gearbox bolts 64-89 N·m [00-CAR SP-1905]", "The clutch was never disturbed (D-640): the input shaft slides straight into it [BD26]"],
            why="IN01 lowers them in together.", done_when="Every bellhousing bolt torqued; starter on.", record="Done.",
            if_skipped="Not possible."),
    steps=[("Align and slide on", "Gearbox level, input into the clutch, turn the output gently to mesh the splines", "", "Never pull it in with the bolts"),
           ("Bolts in", "In their bagged places, 64-89 N·m"), ("Starter on", "")])

row("IN01", "Lower the engine and gearbox into the car onto their mounts", st=S11, track=TR, zone="mounts", gate="RB16 CP04 CP03",
    brief=B("The BP and its 5-speed sit on their mounts in the FB, the lever through the floor.", where="The bay, the hoist", time="2-3 h, two or three people",
            tools=["Hoist and leveler", "Jack under the gearbox", "Torque wrench"],
            know=["Mount nut 57-78 N·m; bracket to block 37-53 N·m [00-CAR SP-1893]", "The clearance proof set where it sits (CD06, CD09) [CD09]"],
            why="Every connection after this; the driveshaft is measured from it (CP08).",
            done_when="Both mounts bolted and torqued, the lever through its opening, nothing touching the body.",
            if_not="If anything touches, stop with it hanging and photograph where: Claude checks it against CD09.",
            record="Done.", if_skipped="Not possible."),
    steps=[("Tilt it steeply", "The leveler wound so the gearbox points down"), ("Lower and roll back", "The gearbox into the tunnel, the lever up through the opening", "", "Hands clear; one person watching the firewall"),
           ("Seat on the mounts", "Bolts in finger tight"), ("Torque", "57-78 N·m mount nuts")])

row("IN26", "Bolt the gearbox crossmember to the PPF bosses and to its body brackets", st=S11, track=TR, zone="mounts", gate="IN01 DS14",
    brief=B("The gearbox is held by its crossmember.", where="Under the car", time="1 h", tools=["Torque wrench"],
            know=["PPF bolts 104-123 N·m [00-CAR SP-1905]", "Bolted, not welded, so the gearbox drops out below later (D-640) [DS07]"],
            why="The jack under the gearbox can come away.", done_when="All bolts torqued.", record="Done.", if_skipped="Not possible."),
    steps=[("Crossmember up", "Onto the bosses"), ("Bolts in and torqued", "104-123 N·m at the bosses")])

row("CP08", "Measure the driveshaft's length on the car: the gearbox's output to the axle's companion flange", st=S11, track=TR, zone="trans", gate="IN26 DS14",
    reply="value", unit="mm", note="D-113. D-659: measured on the car with the engine and gearbox in their place (IN26)",
    brief=B("The length the new driveshaft must be is measured with everything in place.", where="Under the car, on stands, wheels hanging", time="30 min", tools=["Tape measure", "The yard Miata yoke (BR27)"],
            know=["The Miata's own shaft is 1,001 mm for reference; the FB's is shortened or lengthened to fit (D-641) [00-CAR SP-1909, parts DSF01]",
                  "The slip yoke must sit about 20-25 mm out from fully home so it can slide both ways (confirm with the shop)"],
            why="CP39's shop makes the shaft to it.", done_when="One length in mm, from the yoke's centre (pushed fully home, then pulled out 20 mm) to the companion flange's face.",
            record="The length in mm, and how you measured it in the words.", if_skipped="Not possible: the shaft must be made to length."),
    steps=[("Fit the yoke on the output", "Push fully home, then pull out 20 mm"), ("Measure", "Yoke's ear centre to the companion flange's face, along the shaft's line"), ("Photograph it", "With the tape")])
row("CP39", "Have a shop shorten or lengthen the FB's driveshaft with the Miata slip yoke, and balance it", st=S11, track=TR, zone="trans", gate="CP08 BR27 DS14",
    brief=B("The driveshaft is made to length and balanced.", where="A driveshaft shop (Denver or national)", time="A week", parts=["DSF01"],
            know=["The FB's shaft is kept with a yard Miata's slip yoke welded on (D-641) [parts DSF01]", "Run-out limit 0.4 mm [00-CAR SP-1393]",
                  "No Fort Collins shop was found online; ask a local performance shop or use a national builder [SR04]"],
            why="CP40 fits it.", done_when="The shaft is home, balanced, with the shop's paperwork.", record="Done; the shop and price.",
            if_skipped="Not possible."),
    steps=[("Take the shaft, the yoke and CP08's length", ""), ("Collect it", "Check the yoke slides on the gearbox's output")])

row("CP40", "Fit the driveshaft: the yoke into the gearbox, the flange to the companion flange", st=S11, track=TR, zone="trans", gate="CP39 DS14",
    brief=B("The driveshaft is in.", where="Under the car", time="30 min", tools=["Torque wrench"],
            know=["Yoke to companion flange 3.5-3.8 m-kg (25-27 ft-lb, 34-37 N·m) [00-CAR SP-173]"],
            why="The car can drive (TU11).", done_when="Bolted and torqued.", record="Done.", if_skipped="Not possible."),
    steps=[("Yoke in", "Slide onto the output"), ("Flange bolts", "25-27 ft-lb")])

row("IN08", "Connect the fuel feed and return at the rail and regulator", st=S11, track=TR, zone="fuel/lines", gate="IN01 CP44",
    brief=B("The fuel lines are joined to the engine.", where="The bay", time="45 min", parts=["FP05"],
            know=["Fittings sized against the rail in hand and the pump's top plate [parts FP05]"],
            why="IN21 pressurises them.", done_when="Feed to the rail, return from the regulator, each clicked and pulled.", record="Done.",
            if_skipped="Not possible."),
    steps=[("Feed on", "Quick-connect onto the rail's inlet; pull to test"), ("Return on", "From the regulator's outlet"), ("Clip both", "")])

row("IN09", "Fit the radiator hoses, the heater hoses and the recovery bottle with its level switch", st=S11, track=TR, zone="radiator", gate="IN01 CP49",
    brief=B("The cooling circuit is closed.", where="The bay", time="2 h", tools=["Hose clamps", "Knife"], parts=["CO04", "CL01"],
            know=["Heater hoses go to the FB core; the hoses are the green silicone set made to the Mishimoto and the reroute (D-858, D-853) [parts CO04]", "The level switch is LD30 / LW49 on L1-S2 11 into the cluster (D-507) [parts CL01]"],
            why="IN17 fills it.", done_when="Every hose on and clamped; the tank mounted.", record="Done.", if_skipped="Not possible."),
    steps=[("Radiator hoses", "Upper and lower, cut to fit"), ("Heater hoses", "Engine to the FB's core"), ("Recovery bottle", "In the left bumper corner (D-847), its hose from the radiator neck's overflow; the level switch plugged; the pressure cap stays on the radiator (D-859)")])

row("IN27", "Plumb the power steering: the pump's hoses to the power box, the remote reservoir, the fluid bled, the belt on", st=S11, track=TR, zone="bp", gate="IN01 05-chassis:A05 DS14",
    brief=B("The hydraulic steering works: the pump feeds the power box, the reservoir is full and the air is out.", where="The bay and under the front", time="2 h",
            tools=["Wrenches and AN wrenches", "Drain pan", "A helper to turn the wheel"], parts=["PS01"],
            before=["The power box fitted at the chassis overhaul (05-chassis D-856)", "The front wheels off the ground"],
            know=["The BP pump drives the power box chosen for the feel (luxury D-835, chassis D-856) [parts PS01]",
                  "The remote reservoir sits under the cowl with the brake and clutch reservoirs (luxury D-837, D-847) [parts PS01]",
                  "Belt deflection 8-9 mm new; tension 110-132 lb new, 95-110 used [00-CAR SP-7329, SP-7332, SP-7333]",
                  "The steering pump's pressure switch is DV32 on B07 through DP-BHD 89, for idle-up when parking (D-861) [ecu_pins B07]"],
            why="The car steers with assist from the first drive; the idle-up switch tells the ECU when the pump is loaded.",
            done_when="Lock to lock with no groan or foam, the reservoir level steady, no weep at any fitting after a 10-minute idle.",
            if_not="If it groans, air is left: turn lock to lock slowly with the engine off a dozen times, then again at idle.",
            record="Done.", if_skipped="The steering runs heavy on the power box with no assist, and the pump must not spin dry: its belt stays off."),
    steps=[("Hoses on", "Pressure from the pump to the box, return from the box to the reservoir, the reservoir to the pump's inlet", "", "Low along the rail, away from the exhaust (DR02)"),
           ("Plug in the switch", "DV32's lead on the pump's pressure line"),
           ("Fill", "The fluid the parts row names, to the reservoir's mark"),
           ("Bleed engine off", "Wheels up, lock to lock slowly a dozen times, topping up"),
           ("Belt on", "Deflection 8-9 mm on a new belt [SP-7329]"),
           ("Bleed at idle", "Lock to lock again, the reservoir watched", "No foam, no groan")])

row("IN10", "Bolt on the W1 exhaust stub with its O2 and wideband sensors", st=S11, track=TR, zone="exhaust", gate="IN01 BR24",
    brief=B("The stub is on the manifold, the LSU 4.9 wideband in the upstream bung (D-723, D-861) and the downstream bung plugged or holding a 1996-97 engine's O2.", where="Under the car", time="1 h", parts=["EX02"],
            know=["W1 runs off the road with the exhaust ending after the O2 bungs (D-648) [parts EX02]"],
            why="TU01's tune reads the wideband.", done_when="Stub on with a new gasket; both sensors in, their wires clear of the pipe.", record="Done.",
            if_skipped="No wideband reading: the base tune cannot be done."),
    steps=[("Gasket and stub on", "To the manifold's flange"), ("Sensors in", "Anti-seize on the threads"), ("Wires clear", "Tied away from the pipe")])

row("IN11", "Connect the clutch line to the slave and bleed the clutch", st=S11, track=TR, zone="trans", gate="IN01 CP05",
    brief=B("The clutch pedal moves the slave its full stroke, with no air in the line.", where="Under the car and the footwell", time="1 h, two people",
            tools=["DOT 3 brake fluid", "A clear hose and a bottle", "Wrench for the bleed nipple"],
            know=["DOT 3 fluid [BP10]", "Miata pedal free play 0.6-3.1 mm, for reference [00-CAR SP-1907]"],
            why="The car can be put in gear (TU11).", done_when="Firm pedal; the fork moves fully; no leak.", record="Done.", if_skipped="Not possible."),
    steps=[("Line onto the slave", ""), ("Fill the master", "DOT 3"), ("Bleed", "Pedal down, open the nipple, close, pedal up - until no bubbles"), ("Top up", "")])

row("IN12", "Connect and adjust the throttle cable", st=S11, track=TR, zone="intake", gate="IN01 BR23",
    brief=B("The pedal opens the throttle fully and it closes fully when released.", where="Bay and footwell", time="45 min", parts=["AI05"],
            know=["An adjustable universal cable or the FB cable re-ended, length from DR04 [parts AI05]"],
            why="The engine is driven (TU11).", done_when="Wide open at the floor, fully closed at rest, a little slack.", record="Done.",
            if_skipped="Not possible."),
    steps=[("Cable to the pedal and the throttle", ""), ("Adjust", "Slight slack at rest"), ("Check", "A helper presses the pedal: wide open")])

row("IN13", "Fit the intake tube with its filter and the IAT sensor", st=S11, track=TR, zone="intake", gate="IN01 BR23",
    brief=B("Air reaches the throttle through the filter, past the IAT.", where="The bay", time="30 min", parts=["AI01", "AI03"],
            know=["A filter on a short tube in W1 (D-648) [parts AI01]", "The IAT reads 2.21-2.69 kOhm at 20 C - for a check with a meter [00-CAR SP-1900]",
                  "The PCV fresh-air port is on the tube (DR04) [DR04]"],
            why="The ECU fuels from the IAT (TU08).", done_when="Tube and filter on, IAT in its boss, the PCV hose on.", record="Done.",
            if_skipped="Not possible."),
    steps=[("Tube on the throttle body", "Clamp"), ("Filter on", ""), ("IAT in", "Into its boss"), ("PCV hose", "To the tube's port")])

row("IN14", "Fit the engine's ground straps: the block strap and the cranking return", st=S11, track=TR, zone="wiring", gate="IN01",
    brief=B("The engine is grounded to the body and the battery.", where="The bay", time="30 min", tools=["Wire brush", "Sockets"],
            know=["The block strap B6 and the cranking return B7 are electrical's planned grounds [IN03's old note]"],
            why="Without them nothing on the engine works and the starter cannot crank.", done_when="Both straps on bright metal, tight.", record="Done.",
            if_skipped="Not possible."),
    steps=[("Clean the faces", "Bright metal under each lug"), ("Fit B6 and B7", "Tight")])

row("IN15", "Connect the battery cable and the solenoid wire to the starter", st=S11, track=TR, zone="wiring", gate="IN01",
    brief=B("The starter is wired.", where="Under the bay", time="20 min",
            know=["The starter's cable and solenoid wire are electrical's (bp_items BI09) [bp_items]", "No-load current at most 60 A at 11.5 V [00-CAR SP-1904]"],
            why="IN20 cranks it.", done_when="Cable and wire on, the boot over the terminal.", record="Done.", if_skipped="Not possible."),
    steps=[("Cable on the big terminal", "Nut tight, boot over it"), ("Solenoid wire", "On the small terminal")])

row("IN03", "Plug the leg into every engine device", st=S11, track=TR, zone="wiring", gate="IN01 CP09 IN14 IN15",
    brief=B("Every engine device is plugged into the leg.", where="The bay", time="1 h",
            know=["The connectors were pinned to K8's letters at CP52 [CP52]", "The devices are bp_devices DV01-DV24 [BP05]"],
            why="IN20, IN21 and IN05 need every sensor and actuator live.", done_when="Every connector clicked home and its latch locked; the leg tied away from the exhaust and pulleys.",
            record="Done.", if_skipped="Not possible."),
    steps=[("Plug each device", "Match the labels; push until the latch clicks"), ("Tie the leg", "DR03's path, clear of heat and belts")])

row("IN16", "Check the engine oil level", st=S11, track=TR, zone="bp/oil", gate="IN01",
    brief=B("The oil is at the full mark with the engine in the car.", where="The bay", time="5 min",
            know=["4.0 US qt with the filter [00-CAR SP-1886]"], why="IN20 cranks it.", done_when="At the full mark.", record="Done.",
            if_skipped="Not safe to skip."),
    steps=[("Read the dipstick", "Car level"), ("Top up", "If below the mark")])

row("IN17", "Fill the coolant and bleed the air out", st=S11, track=TR, zone="radiator", gate="IN09",
    brief=B("The cooling circuit is full and bled.", where="The bay", time="1 h", tools=["Funnel", "Coolant (BR28)"],
            know=["The BP holds about 6.3 US qt plus the FB's longer hoses and heater [00-CAR SP-1877]",
                  "Bleed by running it with the cap off and the heater on, topping up [00-CAR PR-009.03]"],
            why="IN06's first start needs it.", done_when="Full at the radiator and the tank's line, no bubbles at idle (finished at IN06).", record="Done.",
            if_skipped="Not possible."),
    steps=[("Fill slowly", "50/50 mix, the heater valve open"), ("Squeeze the hoses", "To push air out"), ("Finish at the first start", "IN06 tops it up as it warms")])

row("IN18", "Check the gearbox oil level at its filler hole", st=S11, track=TR, zone="trans", gate="IN01",
    brief=B("The gearbox is full in the car.", where="Under the car", time="10 min", know=["2.0 L, to the filler hole's lip [00-CAR SP-1908]"],
            why="The drives (TU11).", done_when="Oil at the hole's lip.", record="Done.", if_skipped="Not safe to skip."),
    steps=[("Filler plug out", "Car level"), ("Feel the level", "At the lip"), ("Plug in", "")])

row("IN20", "Crank the engine with fuel and spark off until oil pressure shows", st=S11, track=TR, zone="bp/oil", gate="IN03 IN16", reply="value", unit="psi",
    brief=B("Oil pressure is seen before the engine fires.", where="Driver's seat and laptop", time="20 min",
            tools=["Laptop with the EMU Black's client", "A mechanical gauge on the tee's spare port (optional)"],
            before=["The injectors and coils disabled in the EMU Black's client (or the fuel pump fuse out)"],
            know=["Hot pressure is 15-28 psi at 1,000 rpm; cranking pressure is lower [00-CAR SP-1885]"],
            why="Proves the oil pump primes before the first start (IN06).", done_when="A pressure reading while cranking in 10-second bursts.",
            if_not="No pressure after three 10-second bursts: stop and say so.", record="The pressure in psi.",
            if_skipped="The first start runs without the proof: a dry engine for a few seconds."),
    steps=[("Disable fuel and spark", "In the EMU client, or the pump fuse out"), ("Crank in 10-second bursts", "Rest 30 s between", "Pressure rising", "Never more than 10 s at a time - the starter overheats")])

row("IN21", "Key on: the pump runs, the fuel pressure reads right, no leaks anywhere; measure the pump's current", st=S11, track=TR, zone="fuel/pump", gate="IN08 IN03",
    reply="value", unit="psi x A",
    note="D-659: the pump's current at pressure sets electrical's O5 soft fuse (was CP06)",
    brief=B("The fuel system holds pressure with no leak, and the pump's current is known.", where="The car", time="30 min",
            tools=["A fuel pressure gauge on the rail's test port", "A clamp meter on the pump's wire"], before=["An extinguisher at hand", "No spark nearby"],
            know=["Regulated pressure 38-46 psi without vacuum, 31-38 psi with it [00-CAR SP-1897]", "About 10-13 A at the BP's pressure (confirm) [parts FP01]"],
            why="IN06 can start it; electrical sets O5's soft fuse from the current (D-173).", done_when="Pressure in range for two minutes, no drop and no drip; the current read.",
            if_not="Any drip: key off at once, fix the joint, try again.", record="Pressure x current, e.g. 43 x 11.5.",
            if_skipped="Not safe to skip: a fuel leak at the first start is a fire."),
    steps=[("Gauge on the rail", ""), ("Key on", "The pump primes"), ("Read and look", "Pressure 38-46 psi; every joint dry", "", "Fuel spray ignites: one person watching with the extinguisher"),
           ("Clamp the pump wire", "Read the amps")])

row("TU08", "Build the EMU Black base map for the BP from Mazda's figures and the parts' data", st=S11, owner="agent", track=TR, zone="wiring", gate="K8 BD21 CP09",
    note="D-659: computer work. The injector size and resistance (SP-1898), the coil (passive, SP-1895), the trigger for the year read at BD21, the IAT and coolant curves (SP-1899, SP-1900), the linear TPS, MAP, idle valve, base timing 10 BTDC at 850 rpm (SP-1896) and the firing order 1-3-4-2 (SP-1880); a conservative fuel table to start on the wideband; the LSU 4.9 selected in the lambda setup and its free-air calibration done before the first start (CP59)")

row("IN05", "Before the first start: load TU08's base map and see the crank and cam signals in the ECU while cranking", st=S11, track=TR, zone="wiring",
    gate="IN20 IN21 TU08 IN17 IN18 IN11 IN12 IN13 IN10",
    brief=B("The ECU has its base map and reads the engine's position.", where="Driver's seat, laptop", time="30 min", tools=["Laptop with the EMU client"],
            know=["TU08 built the base map [TU08]", "The trigger is the year read at BD21 [BD21]"],
            why="IN06 starts the engine only when the ECU sees it turning.", done_when="The map loaded, and rpm and the sync shown in the client while cranking.",
            if_not="No rpm or no sync: stop, save a log, and say so - Claude reads it.", record="Done.", if_skipped="Not possible."),
    steps=[("Load the map", "TU08's file, in the EMU client"), ("Crank with fuel and spark off", "Watch rpm and the trigger's sync in the client", "Steady rpm, sync gained"),
           ("Turn fuel and spark back on", "In the client")])

S12 = stage("12", "First start and base tune - the W1 proof")
row("IN06", "First start: run it to temperature, watching oil pressure, leaks and temperature", st=S12, track=TR, zone="bp", gate="IN05",
    brief=B("The BP has started in the FB and run to full temperature with oil pressure, no leaks and steady temperature.", where="The car, outside or the garage door open", time="1 h, two people",
            tools=["Laptop logging", "Extinguisher", "Coolant to top up"],
            know=["Hot oil pressure 15-28 psi at 1,000 rpm [00-CAR SP-1885]", "Base idle 850 rpm, 10 BTDC (factory ECU, for reference) [00-CAR SP-1896]",
                  "The thermostat opens 86.5-89.5 C [00-CAR SP-1901]"],
            why="The W1 proof starts here: IN22, IN23 and the tune follow.", done_when="Running at full temperature with the fan cycling, pressure normal, no leak.",
            if_not="Shut it off at once for no oil pressure in 5 seconds, any fuel smell or drip, or temperature past 105 C.", record="Done; anything odd in the words.",
            if_skipped="Not possible."),
    steps=[("Start logging", ""), ("Start it", "A helper watching the bay", "Oil pressure within 5 s", "Exhaust fumes: doors open"),
           ("Hold a fast idle", "About 1,500 rpm for the first minutes"), ("Watch temperature and leaks", "Top up the coolant as air bleeds out"), ("Let the fan cycle", "Then shut off")])
row("IN22", "Read the charging voltage at idle and at 2,000 rpm", st=S12, track=TR, zone="bp", gate="IN06", reply="value", unit="V (idle x 2000 rpm)",
    brief=B("The alternator charges, and its voltage is known against the battery's limit.", where="The car, engine running", time="10 min", tools=["Multimeter"],
            know=["The BP's alternator is 65 A, regulating 14.3-14.9 V [00-CAR SP-1903]", "The Ionic's ceiling is 14.6 V; the PMU guards it on the excitation (HO11) [00-CAR SP-231]"],
            why="Proves charging (W1 rule D-655).", done_when="Two readings at the battery posts.", record="Idle x 2000 rpm, in V.",
            if_skipped="Charging is unproven; the PMU still guards the voltage."),
    steps=[("Meter on the battery posts", ""), ("Read at idle", ""), ("Read at 2,000 rpm", "A helper holds it")])
row("IN23", "Heat-cycle it, let it cool, then look for leaks and re-check the mount and exhaust bolts", st=S12, track=TR, zone="bp", gate="IN06",
    reply="choice", choices="no leaks, bolts tight|a leak or loose bolt - fixed|a leak I cannot fix",
    brief=B("After its first heat cycle the engine is dry and every bolt still tight.", where="The car", time="1 h plus cooling", tools=["Flashlight", "Torque wrench"],
            know=["The engine's outside was cleaned so a new leak shows (PO01) [PO01]"],
            why="TU01 and the drives start from a sound engine.", done_when="One choice picked.", record="Pick the choice; where, in the words.",
            if_skipped="A slow leak is found on the drives instead."),
    steps=[("Run to full temperature", "The fan cycles once"), ("Cool fully", "Hours"), ("Look everywhere", "Oil, coolant, fuel joints"), ("Re-torque", "Mounts and the exhaust stub")])
row("TU01", "Record a 10-minute idle and warm-up log in the EMU Black's client and copy it to the computer", st=S12, track=TR, gate="IN23",
    note="D-659: the base tune is a loop - he records, Claude reads the log and adjusts the map (TU09), he loads it and records again",
    brief=B("A log of a cold start to full temperature is on the computer.", where="The car, laptop connected", time="30 min",
            tools=["Laptop with the EMU client"], know=["The AEM wideband feeds the EMU Black (D-650) [parts EC01]"],
            why="TU09 adjusts the fuel and idle from it.", done_when="A log file of at least 10 minutes from a cold start.", record="Done; the log's file name.",
            if_skipped="The engine idles on the base map; the drives (TU11) are rougher and the dyno (TU04) does the work."),
    steps=[("Connect the laptop", "USB to the EMU Black"), ("Start logging", "Then start the engine from cold"), ("Let it reach temperature", "Hands off"), ("Save and copy the log", "To Downloads")])
row("TU09", "Read his logs and adjust the fuel, idle and timing tables; hand back a new map", st=S12, owner="agent", track=TR, gate="TU01",
    note="D-659: computer work, repeated for each log he records (TU01, TU11)")
row("TU11", "Drive it off the road - a driveway or private lot - with logging, and copy the log", st=S12, track=TR, gate="TU09 CP40",
    note="W1's proof (D-648): the car runs and drives, off the road",
    brief=B("The car has driven under its own power, and a log of it is on the computer.", where="A private lot or driveway - not a public road (W1 is not road legal)", time="1 h",
            tools=["Laptop logging"], before=["Brakes checked: the pedal is firm", "The clutch bites (IN11)"],
            know=["W1 is the proof: run and drive off the road (D-648) [waves W1]"],
            why="Proves W1; TU09 refines the map from the log.", done_when="First gear and second used, stopped and started several times, log saved.",
            record="Done; the log's file name; anything odd in the words.", if_skipped="W1's proof is not done; W2 starts with the car unproven."),
    steps=[("Start logging", ""), ("Pull away gently", "First, second, stop"), ("Repeat a few times", "Listen for noises"), ("Save and copy the log", "")])
keep("TU02", st=S12)

S13 = stage("13", "Road legal - W2")
row("BR33", "Buy the W2 exhaust: the downpipe with flex, 2.5 in pipe, muffler, converter, hangers - and the EVAP parts", st=S13, track=TR, zone="exhaust", wave="W2", gate="TU11 SR04",
    brief=B("The road-legal exhaust and EVAP parts are ordered.", where="Online", time="30 min", parts=["EX01", "EM01", "EM02"],
            know=["One named-brand 2.5 in EPA converter: Flowmaster 223 or 225, or MagnaFlow 54306 [parts EM01]", "The BP must pass as its engine's year (D-635) [D-635]"],
            why="IN24 and IN25 fit them; TU06 tests them.", done_when="Ordered.", record="Done; what you paid.",
            if_skipped="The car cannot pass emissions or be registered."),
    steps=[("Open the cart", "SR04's W2 lines"), ("Order", "")])
row("IN24", "Fit the exhaust from the stub back, with the converter", st=S13, track=TR, zone="exhaust", wave="W2", gate="BR33",
    brief=B("The full exhaust is on the car.", where="Under the car, or an exhaust shop", time="A day, or a shop's hour", parts=["EX01", "EM01"],
            know=["Everything after the downpipe joint is kept for the turbo (D-630) [parts EX01]", "25 mm from the exhaust to fuel, brake lines and wiring (CD06) [CD06]"],
            why="TU03 and TU06 need it.", done_when="Exhaust on, hangers in, no leak at idle.", record="Done; the shop's price if used.",
            if_skipped="Not road legal."),
    steps=[("Fit downpipe, converter, pipe, muffler", "From the stub back"), ("Hangers", ""), ("Leak check", "At idle")])
row("IN25", "Fit the downstream O2 (1996-97) and the EVAP canister and purge hoses", st=S13, track=TR, zone="exhaust", wave="W2", gate="IN24",
    brief=B("The emissions parts the test looks for are fitted.", where="The car", time="1-2 h", parts=["EM02"],
            know=["A 1996-97 engine has a downstream O2 (BD21) [bp_items BI31]", "The canister is the FB's or a yard Miata's [bp_items BI33]"],
            why="TU06's test.", done_when="Each part fitted and plugged.", record="Done.", if_skipped="The test may fail (RK15)."),
    steps=[("Downstream O2", "Into its bung if 1996-97"), ("Canister", "Mounted, hoses to the purge solenoid and the tank's vent")])
row("TU03", "Road test with logging, after electrical W2's road circuits: a hot-day cooling check and a charging check with the loads on", st=S13, track=TR, wave="W2",
    gate="TU01 02-electrical:E29 IN24",
    brief=B("The car is proven on the road: it stays cool on a hot day and charges with every load on.", where="Public roads, once registered for testing or with a trip permit", time="2 h",
            tools=["Laptop logging"], before=["Electrical's W2 road circuits and full check done (E29)", "The full exhaust on (IN24)"],
            know=["The W2 alternator is the BP's 65 A until the final 160 A (D-655) [parts AC02]"],
            why="TU04's dyno and TU06's test follow.", done_when="A log of 30 minutes of driving including a long idle with the fan running and the lights, blower and wipers on.",
            record="Done; the log's name.", if_skipped="The dyno and the test go ahead unproven."),
    steps=[("Log a drive", "Town and highway"), ("Long hot idle", "Every load on, watch temperature and voltage"), ("Copy the log", "")])
keep("TU13", st=S13)
row("TU04", "Tune the engine yourself on the road: the EMU Black's logs and the wideband refine the base map (D-854)", st=S13, track=TR, wave="W2", gate="TU03",
    brief=B("The map runs the stock BP cleanly everywhere you drive it, refined from your own logs; the dyno waits for the turbo (D-854).",
            where="Quiet roads you know, the laptop on the passenger seat", time="Three or four evenings",
            tools=["Laptop with the EMU client and its log", "A helper to watch the screen, or the logs read afterwards"],
            before=["The car passes TU03's checks: no leaks, steady temperature, the charging good", "A road where 4,000-6,000 rpm in third is legal and safe"],
            know=["The base map was built from Mazda's figures at TU08 [TU08]",
                  "Closed loop runs on the LSU 4.9 through the EMU Black's own controller (D-723, D-861) [CP59]",
                  "Base timing 10 BTDC at 850 rpm; firing order 1-3-4-2 [00-CAR SP-1896, SP-1880]",
                  "The rev limit stays at 7,000 rpm from the first start (dream DRM02) [dream DRM02]",
                  "At about 5,000 ft the BP makes roughly 15% less than its rating [D-630]"],
            why="TU06's emissions test is taken on this map; the turbo's dyno tune at W3 starts from it.",
            done_when="Logged lambda within about 2% of target at idle, cruise and part throttle, and full-throttle pulls in third holding the target with no knock count.",
            if_not="If the corrections stay above about 5% in a cell, or anything knocks, stop pulling and send the log - Claude reads it and the cell is changed before the next drive.",
            record="Done; the log files' names in the words.",
            if_skipped="The emissions test is taken on the base map: it may pass, but idle and cruise are rougher than they need be."),
    steps=[("Log idle and cruise", "Ten minutes warm idle, then steady 40 and 60 mph in fourth and fifth, the log running", "Lambda near 1.00 at idle and cruise"),
           ("Let the corrections learn", "The EMU client's lambda correction table filled from the log, applied a little at a time", "", "Never apply more than half a correction in one pass"),
           ("Part-throttle sweeps", "Third gear, gentle throttle from 2,000 to 5,000 rpm, several passes"),
           ("Full-throttle pulls", "Third gear, 3,000 to 6,500 rpm, one pull, then look at the log before the next", "Lambda about 0.86-0.88 at full throttle (a safe naturally aspirated target, confirm with the base map's notes)", "Lift at once on any knock count or a lean reading"),
           ("Save the map", "Copy the final map and the logs to the computer and name them in your answer")])
row("TU05", "Have the car aligned and corner-balanced", st=S13, track=TR, wave="W2", gate="TU03",
    brief=B("The wheels are aligned and the corner weights known.", where="An alignment shop with corner scales", time="Half a day",
            know=["The springs were ruled from the weights (DS09); the corner scales check them [DS09]"],
            why="DS13 reads the front axle weight there; CP10 changes springs only if needed.", done_when="The shop's printout of the alignment and the four corner weights.",
            record="Done; the four corner weights in the words.", if_skipped="The car drives unaligned after the swap; the springs are not checked."),
    steps=[("Book it", "A shop with corner scales"), ("Keep the printout", "")])
row("DS13", "Read the front axle's weight off TU05's corner scales", st=S13, track=TR, wave="W2", gate="TU05", reply="value", unit="lb (left x right front)",
    note="2026-10-17: moved after the purchase; D-659: read off the corner balance, the springs ruled before the freeze from the crane-scale weights (DS09)",
    brief=B("The front corners' weights with the BP in are known.", where="The shop's printout", time="5 min", know=["TU05's printout [TU05]"],
            why="CP10 decides from it whether the springs change.", done_when="Two numbers.", record="Left x right, in lb.",
            if_skipped="The springs stay as DS09 ruled."),
    steps=[("Read the printout", "Front left and front right")])
row("CP10", "Front springs and ride height - only if DS09 and DS13 call for a change", st=S13, track=TR, wave="W2", gate="DS13",
    brief=B("The front springs suit the BP's weight - changed only if needed.", where="The car or a shop", time="Half a day if needed",
            know=["The car loses about 60-110 lb, mostly behind the front axle; a spring change is unlikely [DS09]"],
            why="Ride height and handling.", done_when="Springs changed if called for, or this row done with nothing changed.", record="Done; what was changed.",
            if_skipped="The springs stay as they are."),
    steps=[("Read DS09's and DS13's result", ""), ("Change the springs only if they call for it", "")])
row("TU10", "Prepare the emissions paperwork: form DR2365 filled from the record, the referee station's details and what to bring", st=S13, owner="agent", wave="W2", gate="TU03",
    note="D-659: computer work. D-622 / D-635: tested as the engine's year at a referee station with DR2365")
row("TU06", "Take the car to the emissions referee station with DR2365 and pass the test", st=S13, track=TR, wave="W2", gate="TU10 IN25 TU04",
    note="D-622: at a referee station with form DR2365 - tested as a car of the engine's year",
    brief=B("The car has passed Colorado's emissions test as its engine's year.", where="The referee station TU10 names", time="Half a day",
            know=["After an engine change the newer of car and engine is tested (5 CCR 1001-13 Regulation 11, rule 407.0) [BP02]", "A 1994-97 engine gets a tailpipe test, not OBD [BP02]"],
            why="TU12 registers the car with the pass.", done_when="A passing test report.", if_not="Bring the failure sheet home; Claude reads it.",
            record="Done; the report's result.", if_skipped="The car cannot be registered: it stays off the road."),
    steps=[("Bring DR2365 and the papers", "TU10's list"), ("Take the test", ""), ("Keep the report", "")])
row("TU12", "Register the car with the passed emissions report", st=S13, track=TR, wave="W2", gate="TU06",
    brief=B("The car is registered and plated.", where="Larimer County motor vehicle office", time="1-2 h", know=["Larimer County is in the testing program [K2]"],
            why="W2's end: road legal.", done_when="Registration and plates in hand.", record="Done.", if_skipped="The car stays off public roads."),
    steps=[("Bring the papers", "Title, insurance, the passed report"), ("Register", "")])
keep("TU07", st=S13, gate="TU12 TU05")
keep("DR08", st=S13)
