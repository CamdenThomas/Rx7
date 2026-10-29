"""Stage 07 - the car-prep parts bought on the frozen design (D-629, D-641): one order per row (D-659).

BR06 was every car-prep part in one row. Each order now has its own row, its parts by id and Claude's
cart (SR04: a primary and a runner-up with links and prices) to buy from.
"""
from common import B, close, row, stage

S = stage("06", "Buy the car-prep parts on the frozen design")
TR = "build"
G = "DS11 SR04"
CART = "Claude's cart: SR04's result lists each part's primary and runner-up with links and prices [SR04]"

close("BR06", "dropped", "Split into one order per row, BR20 to BR29 (D-659)")


def order(id, item, parts, know, why, skip, zone="", gate=G, extra_steps=()):
    row(id, item, st=S, track=TR, zone=zone, gate=gate,
        brief=B("Ordered and paid: " + item[0].lower() + item[1:] + ".", where="Online or by phone", time="30 min",
                parts=parts, know=[CART] + know, why=why,
                done_when="Every part in the list ordered, with an order number or receipt.",
                if_not="If a part is out of stock, order the runner-up from the cart and say so in the words.",
                record="Done; what you paid in the words.", if_skipped=skip),
        steps=[("Open the cart", "SR04's result in the app, this order's lines")] + list(extra_steps) +
              [("Order it", "Primary, or the runner-up if the primary is gone or costs more than the cart says"),
               ("Keep the receipt", "Note the price in your answer")])


order("BR20", "The fuel pump: a Walbro 450 E85 (F90000267) in a universal in-tank hanger", ["FP01"],
      ["The hanger goes through the tank's top opening measured at DS12 [DS12]", "About 14 A at 40 psi, toward 17-20 A at boost pressure (confirm on the bench); its run is 10 AWG (electrical D-862) [parts FP01]"],
      "CP43 fits it in the tank.", "The FB keeps no working pump for the BP's fuel pressure: the engine cannot run (W1 needs 38-46 psi, SP-1897).", zone="fuel/pump")
order("BR21", "The fuel lines: 3/8 in feed and 5/16 in return in nylon EFI line, the fittings and the clips", ["FP03", "FP04", "FP05", "FP06"],
      ["New lines end to end; the FB's steel pipes come out (D-646) [parts FP03, FP04]", "Line length is 1.5 x the route, which is not measured [parts FP03]"],
      "CP44 runs the lines; IN08 connects them at the rail.", "Not possible: the engine needs fuel from the tank.", zone="fuel/lines")
order("BR22", "The cooling parts: the Mishimoto radiator and its black fan shroud (D-859), the green silicone hoses (D-858), the recovery bottle and its level switch, the reroute kit (D-853)", ["CO01", "CO02", "CO04", "CL01", "CO05"],
      ["The final aluminium radiator replaces the FB's at W1 (D-852): Mishimoto MMRAD-MIA-90 with its shroud MMFS-MIA-90 (D-859) [parts CO01, CO02]", "The hoses are a special order matched to the paint; a sample is checked against the spray-out card first (D-858) [parts CO04]", "The reroute kit is chosen at BP07 once CD06 shows which neck clears the firewall [parts CO05]", "The level switch closes to ground with the float up (D-501, D-507) [parts CL01]"],
      "CP49 and IN09 fit them.", "Not possible: the engine needs cooling.", zone="radiator")
order("BR23", "The intake parts: the cone filter and tube, the intake air temperature sensor, the linear throttle sensor and the throttle cable", ["AI01", "AI02", "AI03", "AI05"],
      ["The vane airflow meter is deleted; a separate IAT goes in the tube (bp_items BI19) [parts AI03]", "The M/T throttle sensor is an idle switch only and is replaced by a linear one (D-637) [parts AI02]"],
      "RB06 fits the TPS; IN12 and IN13 fit the cable, the tube and the IAT.", "Without the linear TPS and the IAT the EMU Black cannot fuel the engine properly: not skippable.", zone="intake")
order("BR24", "The W1 exhaust stub: a flange, a short 2.5 in pipe and two M18x1.5 bungs, made by a shop or bought", ["EX02"],
      ["W1 ends the exhaust after the O2 bungs (D-648) [parts EX02]", "Two bungs: the upstream O2 and the AEM's wideband [parts EX02]"],
      "IN10 fits it; the AEM wideband reads through it for the tune (TU01).", "The engine runs without a stub only straight off the manifold, with no wideband: the base tune cannot be done.", zone="exhaust")
order("BR25", "The mount parts: two rubber engine mounts and the steel for the plates and the gearbox crossmember", ["MT01", "MT02"],
      ["The plates are cut and welded by a shop (D-649) [parts MT02]", "Which rubbers - the BP's or the FB's - is DS07's [parts MT01]"],
      "CP37 has the shop make the plates; CP04 fits them.", "Not possible: the engine needs mounts.", zone="mounts", gate=G + " DS14")
order("BR26", "The clutch pedal box, the master cylinder and the line to the Miata's slave", ["CL02", "CL03", "CL04"],
      ["The FB manual's master is 15.87 mm and its release cylinder 19.05 mm - the Miata's pair, so the factory ratio holds (SP-1911, SP-1912) [BP10]",
       "J7 found the yard or classified pedal box [J7]"],
      "CP41, CP42 and CP05 fit them.", "Not possible: the 5-speed needs a clutch pedal.", zone="trans")
row("BR27", "Go to the yard for the Miata small parts: the driveshaft's slip yoke, the PPF as a template, the harness pigtails, the EVAP canister", st=S, track=TR, zone="trans",
    gate="DS11 J6 DS14",
    brief=B("The small parts the package lacks are pulled from a yard Miata and brought home.",
            where="The self-service yard J6 found", time="A morning",
            tools=["Basic hand tools: sockets 10-19 mm, ratchets, breaker bar, screwdrivers, pliers, side cutters", "Penetrating oil", "Gloves, eye protection"],
            parts=["YM01"],
            know=["J6's result names the yard, the car and its row [J6]", "Only what the package lacks (D-649) [parts YM01]",
                  "The output spline counted at BD43 tells whether the yard yoke fits [BD43]"],
            why="BP09 uses the yoke, DS07 the PPF as a template, CP52 the pigtails, IN25 the EVAP canister (W2).",
            done_when="Each listed part is home, or you note which the car no longer had.",
            record="Done; what you got and paid, in the words.",
            if_skipped="Each part is bought new instead: a new slip yoke (about $50-120, RK05), pigtails from a connector supplier (about $5-15 each), the canister new."),
    steps=[("Check BD43's spline count", "Bring the number; count the yard yoke's splines before taking it"),
           ("Pull the driveshaft", "Four bolts at the rear flange; slide it out of the gearbox - keep the yoke end"),
           ("Pull the PPF", "The aluminium beam from gearbox to differential; four or five bolts"),
           ("Cut the pigtails", "Each engine connector with 150 mm of wire, labelled with what it plugged into"),
           ("Take the canister", "With its hoses' ends"),
           ("Pay at the counter", "")])
order("BR28", "The service parts: oil and filter, plugs, thermostat and gasket, coolant, gear oil, and the oil-pressure tee", ["EN04", "EN05", "TR01", "OL01"],
      ["Oil 4.0 US qt with the filter; plugs NGK BKR5E-11 or BKR6E-11 gapped 1.0 mm [00-CAR SP-1886, SP-1894]",
       "Gear oil 2.0 L, 75W-90 GL-4 [00-CAR SP-1908]", "The tee's thread is BD37's reading [BD37]"],
      "Stage 08's service uses every one.", "The engine is run on the delivered oil, plugs and thermostat: cheap parts, the one part that cooks an engine is the thermostat (RB12).", zone="bp")
order("BR29", "The engine computer and its plug: the EMU Black and the seventh plug pair", ["EC01", "EL01"],
      ["The EMU Black with its MAP sensor and its own wideband controller for the LSU 4.9; the AEM gauge retires (D-723, CP59) [parts EC01]",
       "The seventh plug L1-S7 at the FRB carries the optional engine wires (D-500, D-506) [parts EL01]",
       "The rusEFI uaEFI 121 is option OP97, weighed at buying (D-650) [options OP97]"],
      "CP09 fits the ECU; TU08 builds its base map.", "Without an engine computer the BP cannot run.", zone="wiring",
      extra_steps=[("Weigh the option", "Claude's note on OP97 against the EMU Black, in the cart")])
