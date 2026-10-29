"""Stage 1A - the 12A and the 3N71B automatic come out first (D-671, superseding D-639): set up, sort what is junk, sold,
leaves-and-returns and stays, then the removal in the factory order - the automatic out from below first (PR-194, 1980
manual), then the 12A lifted out alone (PR-025, the 1985 manual - another year's, so every step there is checked against
the car) - then the junk to its disposal. Stage 1B - the empty bay prepared as far as it can be before the BP is bought:
its readings, the strip, the clean, the rust, the old fuel pipes and tank, the front bushings, the cover.

CP01 keeps its id for the lift itself, so everything gated on CP01 still waits for the engine to be out. The sort is read
from fb_items when the stage is loaded (R2): rerun load.py when fb_items changes.
"""
from pathlib import Path

import rx7
from common import B, PHOTO, TAPE, close, keep, row, stage

S = stage("1A", "Take out the 12A and the automatic - first, now (D-671)")
S1B = stage("1B", "The empty bay - strip, clean, treat and cover it, as far as it goes before the BP is bought")
TR = "build"
SAFE = ["Car on level ground, parking brake on, wheels chocked", "Battery disconnected (CP12) for every row after CP12"]

_FB = rx7.read_table(Path(__file__).resolve().parents[2], "fb_items")[1]
# From inside the car, when the new shifter opening is cut (CP03): the selector, its linkage and the indicator
_LATER = {f"FI{n}" for n in (272, 273, 274, 275, 276, 279, 280, 281, 282, 283, 322, 324)}


def _names(pred):
    out = []
    for r in _FB:
        if pred(r) and r["name"] not in out:
            out.append(r["name"])
    return out


def _n(pred):
    return sum(1 for r in _FB if pred(r))


def out(*zones, not_prefix=None, only_prefix=None):
    def p(r):
        if r["fate"] != "out" or r["zone"] not in zones or r["id"] in _LATER:
            return False
        if not_prefix and r["name"].startswith(not_prefix):
            return False
        return not only_prefix or r["name"].startswith(only_prefix)
    return p


def fate(f, *zones):
    return lambda r: r["fate"] == f and (not zones or r["zone"] in zones)


def lst(pred, cap=0):
    names = _names(pred)
    if cap and len(names) > cap:
        return "; ".join(names[:cap]) + f"; and {len(names) - cap} more"
    return "; ".join(names)


J_EXHAUST = out("exhaust")
J_FUEL = out("fuel/lines", "fuel/pump")
J_INTAKE = out("intake", not_prefix="Weber 45")
J_COOL = out("radiator")
SOLD_12A = out("bp", "bp/oil")
SOLD_AUTO = out("trans")
SOLD_WEBER = out("intake", only_prefix="Weber 45")
SORT = [
    f"SELL, whole and never stripped: the 12A with everything bolted to it ({_n(SOLD_12A)} fb_items parts), the 3N71B automatic with its torque converter ({_n(SOLD_AUTO)}), and the Weber 45 DCOE kit with its jets and Pierce manifold ({_n(SOLD_WEBER)}); the 12A is not rebuilt, so it sells as a core or for parts [fb_items zones bp, bp/oil, trans, intake; D-616 → D-667; SL01]",
    f"JUNK, to the scrap yard, the recycler or the bin - the old exhaust, both catalytic converters included ({_n(J_EXHAUST)}): {lst(J_EXHAUST)} [fb_items zone exhaust]",
    f"JUNK - the old fuel parts ({_n(J_FUEL)}): {lst(J_FUEL)}; the BP is fed by new lines and the Walbro (D-646) [fb_items zones fuel/lines, fuel/pump]",
    f"JUNK - the factory carburettor, air cleaner and starting aids ({_n(J_INTAKE)} parts), the 12A's own cooling parts ({_n(J_COOL)}: {lst(J_COOL)}); the BP has its own water pump, thermostat and fan arrangement [fb_items zones intake, radiator; D-641]",
    f"LEAVES AND COMES BACK: the radiator ({lst(lambda r: r['id'] == 'FI020')}, flushed and tested at CP48, refitted at CP49) and the propeller shaft (to a shop to be shortened with the Miata slip yoke, CP39, refitted at CP40) - D-641 reuses both [fb_items FI020, FI284 to FI287; parts CO01, DSF01]",
    f"STAYS IN THE CAR, untouched ({_n(lambda r: fate('keep')(r) and r['id'] != 'FI020')} parts): the whole rear axle and differential, the fuel tank with its filler, vent hoses, bands and sender, the accelerator pedal, the differential's companion flange [fb_items fate keep]",
    f"STAYS UNTIL A DESIGN ROW RULES, so leave it exactly where it is ({_n(fate('check'))} parts): {lst(fate('check'))} [fb_items fate check; DS03, DS07, DR04, BP07]",
    f"STAYS BUT CHANGES: {lst(fate('modify', 'fuel/tank'))} - the tank's top is cut for the Walbro hanger and the fuel hoses are renewed [fb_items fate modify; DS12, CP43]",
    f"COMES OUT LATER, from inside the car, when the new shifter opening is cut (CP03) - leave it for now: {lst(lambda r: r['id'] in _LATER)} [fb_items zone trans]",
    "The old wiring harness stays in the car whole: electrical removes or reuses it, and nothing is cut here [CP18, 02-electrical]",
]

row("BR31", "Rent the hoist and leveler, and the transmission jack, for the day the 12A comes out", st=S, track=TR, gate="",
    brief=B("A hoist and leveler are at the garage on the day of the lift (CP01), and a transmission jack for the automatic (CP26).", where="Phone, or the rental desk", time="15 min",
            know=["The 12A dressed with the Weber is about 290-310 lb and the 3N71B with converter and fluid about 140-160 lb (both estimates) [DS09]",
                  "The BP's own hoist day is BR16, bought or rented separately later [BR16]",
                  "What a hoist rents or sells for is priced at SR06 [SR06]"],
            why="CP26 lowers the automatic on the jack and CP01 lifts the 12A on the hoist; neither can be done by hand.",
            done_when="Both are booked, or borrowed, for the second removal day (CP21 to CP01), with the leveler.",
            record="Done; the daily rate.", if_skipped="Not possible: the 12A cannot be lifted by hand."),
    steps=[("Ask for the hoist, leveler and transmission jack together", "A 2-ton folding hoist with an engine leveler, and a transmission jack that reaches up under the car; ask whether they fit under a car on stands"),
           ("Book the second day", "The day of CP21 to CP01; keep the first day (CP11 to CP20) free of it")])

row("CP54", "Read the sort of what comes off - junk, sold, comes back, stays - and set out four labelled bins", st=S, track=TR, gate="",
    brief=B("You know, before a bolt is turned, where every part that comes off goes, and four labelled places on the garage floor are ready for it.", where="The garage", time="30 min",
            tools=["Masking tape and a marker", "Four crates, boxes or spots on the floor", "Zip bags and a pen for small parts"],
            know=SORT,
            why="Nothing that stays gets cut off, nothing worth money is stripped for nothing, and the junk is not mixed with the parts that come back; CP28 and CP56 empty the bins.",
            done_when="Four places marked JUNK, SELL, COMES BACK, STAYS-AND-CHECK, and the list above read through.",
            record="Done; anything you see on the car that the list does not mention, and anything you want to keep that it calls junk.",
            if_skipped="Parts are put wherever they land; the radiator or a check part can end up scrapped."),
    steps=[("Read the list", "The ten lines above in this brief; the full table is fb_items in the app"),
           ("Label the four places", "JUNK, SELL (the 12A, the automatic and the Weber go on pallets or blocks), COMES BACK (radiator, propeller shaft), STAYS-AND-CHECK (anything you take off by accident that the list says stays)"),
           ("Flag what stays", "A strip of tape marked STAYS on each check part you can see: the engine mount rubbers and crossmember, the exhaust hangers and heat protectors, the accelerator cable, the coolant tank and the radiator shroud", "", "Do not unbolt a flagged part for access without putting it back")])

row("CP55", "The evening before: soak every bolt that will fight with penetrating oil", st=S, track=TR, gate="",
    brief=B("Every nut and bolt the removal needs has had penetrating oil on it for at least a night.", where="The bay and under the car", time="30 min the evening before, then a second coat in the morning",
            tools=["Penetrating oil", "A rag", "A flashlight"],
            know=["The exhaust manifold nuts, the converter and exhaust hangers, the propeller shaft's flange bolts, the converter cover, the bellhousing bolts, the engine mount nuts and the starter bolts are the ones that fight [00-CAR PR-025.35 to PR-025.37, PR-093, PR-194.05 to PR-194.09]",
                  "The 12A and the car are old and have sat since the breakdown [00-CAR K-025]"],
            why="A seized exhaust stud or flange bolt is the one thing that turns a two-day job into a week.",
            done_when="Each listed fastener wet with oil twice, and the day's tools laid out.", record="Done.",
            if_skipped="Bolts shear or round off during the removal; the fix is a drill and an extractor, at your cost in time."),
    steps=[("Under the car", "Exhaust manifold nuts and the flange joints, the hanger bolts, the propeller shaft's rear flange bolts, the converter cover, the starter bolts, the bellhousing bolts, the mount nuts", "Oil running into each thread", "Keep it off the brake discs, hoses and rubber bushings"),
           ("In the bay", "The mount nuts either side, the radiator and fan bolts, the hood hinge bolts"),
           ("A second coat in the morning", "Before the first bolt")])

row("CP11", "Photograph the bay, and label every connector and hose before anything comes off", st=S, track=TR, gate="",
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

row("CP16", "Take the hood off with a helper, its hinge positions marked", st=S, track=TR, gate="CP12 M17 M18 M20",
    brief=B("The hood is off and stored flat.", where="The car", time="30 min, two people", tools=["Sockets", "Marker", "Blanket"], before=["M17, M18 and M20 done: they need the hood closed and the 12A in place (D-671)"],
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
    brief=B("The FB's radiator is out and boxed: the final aluminium radiator replaces it (D-852).", where="The bay", time="1 h", tools=["Sockets", "Pliers", "Drain pan"],
            know=["Remove the fan and drive, then the radiator and shroud; the automatic's pipes come off the radiator first [00-CAR PR-025.18 to PR-025.20]",
                  "The FB's radiator is not reused: the Mishimoto replaces it at W1 (D-852, D-859) [parts CO01]"],
            why="CP49 fits the new radiator; the lift needs the room.", done_when="Radiator, shroud and fan out, the radiator standing upright.",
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

row("CP21", "Raise the car onto four stands", st=S, track=TR, gate="CP13 CP15 M10 M11 M15 M16 M19 M32",
    brief=B("The car stands securely on four jack stands, high enough to work under.", where="The garage", time="30 min",
            tools=["Floor jack", "Four jack stands, 3 ton"], before=["Level concrete", "M10, M11, M15, M16, M19 and M32 done: they need the wheels on the ground and the 12A and automatic in place (D-671)"],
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
    note="D-671 (superseding D-639): the 12A comes out first, now; it no longer waits on the BP, the freeze or the parts. D-659: the removal is split into CP11-CP26; this row is the lift",
    brief=B("The 12A is out of the car and on the floor or a stand.", where="The bay, the hoist", time="1 h, two people",
            tools=["Hoist and leveler (BR31)", "Lifting chain", "Wood blocks"],
            know=["Remove the mount nuts, hook a sling to the engine hanger brackets, take up the slack, pull forward and lift out [00-CAR PR-025.39 to PR-025.41]",
                  "The 12A dressed with the Weber is about 290-310 lb (estimate) [DS09]",
                  "The 12A is not rebuilt (D-616); it is stored or sold [CP28]"],
            why="Everything in stage 1B and the build after it needs the empty bay.", done_when="The 12A sits on blocks on the floor, the bay empty.",
            record="Done.", if_skipped="Not possible: the swap needs the bay empty."),
    steps=[("Hook the hoist", "Chain to both hanger brackets, the leveler between", "", "Every cable, hose and earth off first: check twice"),
           ("Mount nuts off", "Left and right"),
           ("Lift and tilt out", "Up a little, forward, then up and out over the radiator support", "", "Feet clear; a helper guides it"),
           ("Set it down", "On wood blocks")])

row("CP28", "Move the 12A, the automatic, the Weber and the exhaust to their bins: sell, junk, or keep", st=S, track=TR, gate="CP01",
    brief=B("The old drivetrain is on blocks or pallets, photographed, and each part is in the bin the sort gave it.", where="The garage", time="A few hours, then weeks to sell",
            tools=["Camera", "Pallets, blocks or heavy boxes", "Zip bags and a pen"],
            know=SORT[:4] + ["The 12A screeched on its first crank after the breakdown and is not rebuilt [D-616 → D-667]",
                             "What the 12A, the 3N71B, the Weber kit and the exhaust would sell for is priced at SL01 [SL01]"],
            why="The garage floor is needed for the BP (BR10, BR11); any sale offsets the swap's cost.",
            done_when="The 12A and the automatic stand whole on blocks, photographed, with their small parts bagged and labelled; the junk is in its bin; the radiator and shaft in COMES BACK.",
            record="Done; anything sold, and its price, in the words.",
            if_skipped="The parts sit where they lie in the bay and on the floor; nothing in the swap waits on it except the floor space."),
    steps=[("Photograph each unit", "The 12A and the automatic whole, the Weber kit, the exhaust, the radiator: front, back and any plate or number, for a listing"),
           ("Put each in its bin", "SELL: the 12A, the automatic, the Weber kit. JUNK: the exhaust, the carburettor and air cleaner, the old fuel parts. COMES BACK: the radiator (CP48) and the propeller shaft (CP39)"),
           ("Bag the small parts", "Mount bolts, brackets, clamps and hardware into labelled zip bags with the unit they came from"),
           ("List the sale items", "RX7Club classifieds, eBay and local listings; SL01 has the prices", "", "Do not take the 12A or the automatic apart to sell them: a whole core sells for more than its parts and is what the buyer expects")])

row("CP56", "Take the junk to be scrapped, and the fluids to the place that takes them", st=S, track=TR, gate="CP28",
    brief=B("The junk is gone from the garage, and no fluid is left in a loose can.", where="A scrap yard, a recycler and a collection point for used fluids", time="Half a day",
            tools=["A truck or trailer", "Sealed containers for the fluids"],
            before=["The coolant, the 12A's oil and the automatic's fluid drained into sealed containers at CP13, CP14, CP15", "Ring the collection point first to ask what it takes"],
            know=["The JUNK bin is the exhaust (the catalytic converters included), the carburettor and air cleaner, the old fuel parts and the 12A's cooling parts [fb_items]",
                  "Used oil, ATF and coolant are collected, not poured away [CP13, CP14, CP15]"],
            why="The garage floor and the bin return to the project; stale fluids do not sit in the garage for months.",
            done_when="The junk bin and every fluid container are empty.", record="Done; anything the scrap yard paid for, in the words.",
            if_skipped="The garage stays cluttered; nothing waits on it."),
    steps=[("Fluids", "The used oil, the ATF and the coolant, each in its sealed container, to the collection point", "", "Never mix them; coolant is poisonous to pets"),
           ("The metal", "The exhaust and the converters to a scrap yard or a muffler shop; ask what they pay for the converters"),
           ("The rest", "Rubber, plastic and filters to the ordinary waste, bagged")])

row("M30", "Photograph the empty bay from above and from each side, a tape in each photo", st=S1B, track=TR, zone="mounts", gate="CP01",
    brief=B("The empty bay is on record in photos to scale.", where="The car", time="20 min", tools=["Step ladder", TAPE],
            know=["The 12A hid the bay floor between the rails and the tunnel mouth [D-639 → D-671]"],
            why="CD09 checks the model against them.", done_when="Photos from above (as M20) and from both sides.", record="Done; photo names.",
            if_skipped="CD09 works from the measurements alone."),
    steps=[("From above", "As M20: tape across the strut towers"), ("Each side", "Through the wheel arch area, a tape on the crossmember")])

row("M02", "Measure the crossmember's mount pads from above: their spacing and their height below the fender line", st=S1B, track=TR, zone="mounts", gate="CP01",
    reply="value", unit="mm (pad spacing x height below fender line)",
    note="Every figure replaces the model's estimate (CD08, R11)",
    brief=B("The mount pads the BP's plates bolt to are measured from above.", where="The bay", time="20 min", tools=[TAPE, "Straightedge across the fenders"],
            know=["M16 measured the mount line from the firewall with the 12A in [M16]"],
            why="DS07's plates are cut to these (CP37); CD09 re-runs the proof.", done_when="Two numbers in mm.",
            record="Pad spacing x height below the fender line.", if_skipped="The plates are cut from M16 and the model: a misfit means re-cutting a plate (about $60-120)."),
    steps=[("Pad spacing", "Centre of the left pad's bolt to the right pad's"), ("Height", "Straightedge across the fenders; down to each pad's top"), ("Photograph it", PHOTO)])

row("M31", "Measure the tunnel's mouth at the firewall from the bay side", st=S1B, track=TR, zone="trans", gate="CP01", reply="value", unit="mm (width x height)",
    brief=B("The tunnel's opening at the firewall is measured from the empty bay.", where="The bay", time="15 min", tools=[TAPE],
            know=["M23 measured it from inside over the carpet [M23]"],
            why="The bellhousing passes through it (CD09, RK06).", done_when="Width x height in mm.", record="Width x height.",
            if_skipped="M23's inside figure is used."),
    steps=[("Width and height", "Of the tunnel's opening where it meets the firewall"), ("Photograph it", PHOTO)])

row("J4", "Measure the tunnel along the gearbox's length: its width and height at the bellhousing, mid-case and the lever", st=S1B, track=TR, zone="trans", gate="CP01",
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

keep("CD09", st=S1B, gate="M02 M30 M31 J4", note_add="D-659: reads M02, M30, M31 and J4")

_EM = out("bp", "exhaust")
_VAC = lambda r: _EM(r) and any(k in r["name"].lower() for k in ("vacuum", "emission", "air injection", "afterburn", "air control", "three-way", "shutter", "label", "purge", "air pump", "pre-air"))
_IGN = lambda r: _EM(r) and any(k in r["name"].lower() for k in ("coil", "igniter", "distributor", "spark plug", "pick-up"))
_SW = lambda r: _EM(r) and any(k in r["name"].lower() for k in ("switch", "sender", "sensor", "relay", "gauge"))

row("CP02", "Take off whatever fb_items rules out that is still on the body: the emissions and vacuum plumbing, the old ignition, the switches, brackets and clips", st=S1B, track=TR, gate="CP01",
    note="The parts that stay or change are fb_items' keep, modify and check rows (CP54's flags); the FB's electrical parts in the bay are 02-electrical's - unplug at the connector, never cut",
    brief=B("The bay holds only what the swap keeps, and everything that was flagged STAYS (CP54) is still there.", where="The bay, the firewall, the inner fenders", time="2-3 h",
            tools=["Sockets and screwdrivers", "Penetrating oil", "Bags, labels and a marker", "Phone camera"],
            before=["CP11's photographs and labels to hand", "The battery out (CP12)"],
            know=[f"fb_items rules {_n(fate('out'))} parts out, {_n(fate('keep'))} kept, {_n(fate('modify'))} modified and {_n(fate('check'))} checked; most of the {_n(fate('out'))} left with the 12A and the automatic, so what is left to take off here is what was bolted to the body [fb_items]",
                  f"Emissions and vacuum plumbing ({_n(_VAC)}): {lst(_VAC)} [fb_items zones bp, exhaust]",
                  f"Ignition ({_n(_IGN)}): {lst(_IGN)} [fb_items zone bp]",
                  f"Switches, senders, sensors and gauge parts ({_n(_SW)}): {lst(_SW)} [fb_items zone bp]",
                  "The old harness stays whole - unplug each wire's connector, never cut [CP18, 02-electrical]",
                  SORT[6]],
            why="The new mounts, lines and leg need clear room; CP32 cleans the bay after; the BP brings its own versions of all of these.",
            done_when="Every part that fb_items rules out is off the body and in a labelled bag or the JUNK bin; no STAYS-flagged part has moved.",
            record="Done; anything you were unsure of and left on, in the words.",
            if_skipped="Old brackets and plumbing stay in the way; some foul the new parts and come off then, with the BP in the bay."),
    steps=[("Emissions and vacuum plumbing", "Everything in the first list in this brief: the vacuum lines and their manifold, the solenoid valves, the air-injection hoses and pipes, the purge valve, the labels; pull each from its clip", "A clear firewall and inner fenders", "Leave the brake booster's own vacuum line and the EVAP canister and hoses: they are flagged STAYS"),
           ("The old ignition", "Coils, igniters, wires, distributor parts: unplug, unbolt their brackets", "", "Never cut the harness; label the plug before it comes off"),
           ("Switches, senders and relays", "The second and third lists: unplug and unbolt each, bag with its system's name"),
           ("Walk the bay with the list", "Anything else fb_items rules out that you can see; leave every STAYS tag in place", "", "Unsure: leave it on and say so in the answer")])

row("CP32", "Degrease and wash the empty bay", st=S1B, track=TR, gate="CP02",
    brief=B("The bay is clean enough to see rust and to work in.", where="The bay, outside if possible", time="2 h", tools=["Degreaser", "Brushes", "Hose"],
            know=["The bay's paint is the luxury stage's (D-629) [CP02's old note]"],
            why="CP33 finds any rust; every later row is cleaner.", done_when="No old oil film in the bay.", record="Done.",
            if_skipped="Work goes on in a dirty bay; rust is found later."),
    steps=[("Cover the electrics", "Bags over the harness ends and the brake booster"), ("Degrease and rinse the bay", "Low pressure"),
           ("Degrease the underside where the 12A and the automatic were", "The tunnel, the floor under the engine and the crossmember: the oil and ATF film off, then dry", "Bare metal, no wet oil", "Do not pressure-wash into the open tunnel at the firewall or onto the harness ends")])

row("CP33", "Treat any rust in the bay and touch up the bare spots", st=S1B, track=TR, gate="CP32", reply="choice",
    choices="no rust found|surface rust treated|rust through - photographed",
    brief=B("No rust is left untreated in the bay.", where="The bay", time="1-3 h", tools=["Wire brush", "Rust converter", "Primer"],
            know=["The show finish is luxury's (D-629); this only stops rust [D-629]"],
            why="Stops rust under the new mounts and lines.", done_when="One choice picked.", record="Pick the choice; photo names if rust went through.",
            if_skipped="Rust grows under the new parts until luxury repaints the bay."),
    steps=[("Wire-brush each spot", ""), ("Rust converter, then primer", "Per the can")])

row("SU01", "With the 12A out and the car on stands, fit the front suspension and steering bushings you already have: the lower arm bushings, the tension rod cushions, the stabilizer's mount and link bushings, the strut mounts - and the idler arm's bushings or the arm if M32 said so", st=S1B, track=TR, gate="CP01 05-chassis:A01",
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

row("CP46", "Drain the fuel tank and lower it out", st=S1B, track=TR, zone="fuel/tank", gate="CP12 CP21",
    brief=B("The tank is out of the car and empty.", where="Under the rear, outside or a ventilated garage", time="2 h",
            tools=["Approved fuel cans", "A fuel transfer pump", "Jack and stands", "Sockets"],
            before=["No flame, no spark, no smoking; ventilation; an extinguisher at hand", "Battery out (CP12)", "The car on four stands (CP21)"],
            know=["Drain the fuel; rear up on stands; protectors off; main, return and evaporation hoses off; band bolts out; lower it [00-CAR PR-071]",
                  "63 L (16.4 US gal) when full [00-CAR SP-027]"],
            why="CP43 cuts its top for the pump hanger; the old fuel does not sit in the tank for months while the car waits.", done_when="The tank is on the floor, empty, its openings capped.", record="Done; the tank's depth under the sender opening in the words (for the hanger).",
            if_skipped="The tank stays full of stale fuel and the pump goes in later through the access cover (M26)."),
    steps=[("Pump the fuel out", "Into approved cans", "", "Fuel vapour explodes: no spark"), ("Rear on stands", ""), ("Hoses off", "Main, return, evaporation"),
           ("Bands off, lower it", "A jack under it"), ("Measure its depth", "Under the sender opening, top to bottom")])

row("CP57", "Take the old steel fuel pipes, the pump, the filter and the regulator out", st=S1B, track=TR, zone="fuel/lines", gate="CP46",
    brief=B("The 12A's whole fuel system is off the car, and the underside is clear for the new lines.", where="Under the car, and the bay", time="2-3 h",
            tools=["Flare-nut (line) wrenches", "A tubing cutter", "Drain pan and rags", "Caps or bolts for open ends"],
            before=["The tank is out (CP46), the battery off (CP12), the car on four stands (CP21)", "No flame, no spark; ventilate"],
            know=["The old parts are JUNK: " + lst(J_FUEL) + " [fb_items zones fuel/lines, fuel/pump]",
                  "The BP is fed by new nylon lines and a Walbro in the tank, so the steel pipes are not reused [D-646, CP44]",
                  "The fuel pipes run from the tank to the engine bay along the floor, held by clips; the factory lists them in the tank's removal [00-CAR PR-071]"],
            why="CP44 lays the new lines where the old ones were; the old lines in the way are the work of an hour now and an afternoon with the BP in.",
            done_when="No steel fuel pipe, pump, filter or regulator remains on the car; the bay's fuel fittings are capped.", record="Done.",
            if_skipped="CP44 pulls them when it lays the new lines."),
    steps=[("Unclip the pipes", "Along the floor: the main (feed) and the return, tank end first", "", "Fuel left in the lines runs out: a pan under each end"),
           ("Open the unions", "Line wrench on the nut, back-up wrench on the fitting; if a nut will not turn, cut the pipe with the tubing cutter between the clips"),
           ("Pump, filter and regulator off", "Follow the feed pipe to each; unbolt and unplug, noting what each plug is for"),
           ("Cap what is left", "A bolt or cap in each open fitting at the bay end")])

row("CP58", "Cover the bay, close the car's openings and lower it off the stands while it waits", st=S1B, track=TR, gate="CP33 CP57 CP56",
    brief=B("The car is stable, dry and sealed, so it can wait months for the BP without harm.", where="The garage", time="1 h",
            tools=["A fitted car cover or a clean tarp", "Tape", "Rags"],
            before=["If SU01 (the front bushings) is next, leave the car on the stands and do this row after it: SU01 ends with the car at ride height"],
            know=["The car has no engine, no automatic and no tank in the bay or under it from now until IN01 [CP01, CP46]",
                  "The hood is stored flat (CP16)",
                  "The battery is out, stored charged (CP12)"],
            why="The car sits through the design, the buying and the BP's service (stages 02 to 07); rain, rodents and dust get in through an open bay.",
            done_when="The openings taped, the car on its wheels, chocked, covered; the stored parts' locations written down.", record="Done.",
            if_skipped="The bay is left open: rust and animals."),
    steps=[("Close the openings", "Tape or cap the heater hose necks at the firewall, the open fuel fittings, the tunnel's mouth where the automatic was", "", "Leave the brake master cylinder's cap and any vent as they are"),
           ("Car onto its wheels", "Lower it off the stands one end at a time; chock the wheels; parking brake on if it holds", "", "The front is much lighter without the engine"),
           ("Cover it", "A cover or tarp over the bay and the car; the hood stays off and flat indoors"),
           ("Write where each stored part is", "The hood, the radiator, the propeller shaft, the battery, the bagged hardware - in the answer")])
