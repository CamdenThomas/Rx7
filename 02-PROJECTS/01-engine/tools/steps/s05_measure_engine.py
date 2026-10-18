"""Stage 05 - the engine and gearbox measured for the CAD and the mounts, the model checked (D-626, R11).

BD15 asked for some twenty measurements in one row: one row per measurement now (D-659); BD15 keeps
the weighing. Reading the bellhousing bolt pattern off a photo on a grid is Claude's (in CD08).
"""
from common import B, PHOTO, TAPE, keep, row, stage

S = stage("05", "Measure the engine and gearbox, check the model, freeze the design")
TR = "build"
CAL = "Vernier calipers, 150 mm"
WHY = "CD08 replaces the envelope's estimate with it and re-runs the clearance proof before the freeze (D-626)"
SKIP = ("The model keeps its estimate (forum and scan figures, 03-cad CX01/CX02) and the proof keeps a 15 mm margin there; "
        "the parts' real size is only found when they go in, where a foul means re-cutting a plate or the tunnel")


def m(id, item, unit, how, know, gate="BD27", zone="bp", record=None, extra=()):
    row(id, item, st=S, track=TR, zone=zone, gate=gate, reply="value", unit=unit,
        brief=B("The measurement is taken off the part in hand: " + item[0].lower() + item[1:] + ".",
                where="Garage, the part on its stand or blocks", time="15 min", tools=[TAPE, CAL] + list(extra),
                know=know, why=WHY, done_when="The number(s) in " + unit + ", with a photo.",
                record=record or ("The number in " + unit + "."), if_skipped=SKIP),
        steps=[("Measure it", how), ("Photograph it", PHOTO)])


m("BD31", "Measure the engine's length: bellhousing face to the front of the crank pulley", "mm",
  "A straightedge across the bellhousing face; measure along the crank's axis to the pulley's front face",
  ["The first envelope estimates about 497 mm from the bellhousing face to the pulley's front (03-cad DM01/DM10) [CD02]",
   "Engine plus fan plus radiator against the bay's 660 mm is RK16 [risks RK16]"])
m("BD32", "Measure the engine's widest point with the manifolds on", "mm",
  "Across the outermost points - usually the exhaust manifold's heat shield to the intake's furthest runner",
  ["The NB2 scan gave a width estimate (03-cad DM12) [CD02]"])
m("BD33", "Measure the engine's height: bottom of the oil pan to the top of the cam cover", "mm",
  "A straightedge across the cam cover's top; measure down to the sump's lowest point, square to the crank",
  ["The hood line comes from M17 and M18 [M17]", "The head or cam cover hitting the hood is RK09 [risks RK09]"])
m("BD34", "Measure the crank centre to the pan's bottom, and where the sump starts and ends from the bellhousing face", "mm (crank to pan bottom x sump start x sump end)",
  "Crank centre (the pulley bolt's centre) straight down to the sump floor; then along the pan, the deep sump's front and rear edges from the bellhousing face",
  ["The sump fouling the crossmember or steering linkage is RK07 [risks RK07]", "The first envelope estimates crank to deck 221 mm [CD02]"],
  zone="bp/oil")
row("BD35", "Measure each engine-mount boss: its place from the bellhousing face and the crank, its bolt size and pitch", st=S, track=TR, zone="mounts", gate="BD27",
    brief=B("The BP's own mount points on the block are measured, so the plates can be drawn to them.",
            where="Garage", time="30 min", tools=[TAPE, CAL, "Thread pitch gauge, metric"],
            know=["The BP's engine-mount brackets are kept (bp_items BI10); bracket-to-block bolts 37-53 N·m, mount nut 57-78 N·m [00-CAR SP-1893]"],
            why="DS07 draws the mount plates to these bosses; " + WHY,
            done_when="For each side: the boss's distance back from the bellhousing face is along the crank, its height above or below the crank centre, its sideways distance from the crank, and its bolt's diameter and pitch.",
            record="In the words, one line per side: along x up x out, bolt M__ x __.", if_skipped=SKIP),
    steps=[("Left boss", "Its bolt holes' centre: along the crank from the bellhousing face, up from the crank centre, out from it"),
           ("Right boss", "The same three numbers"),
           ("Bolt size", "Thread gauge in a bolt or the hole: diameter and pitch"),
           ("Photograph each boss", PHOTO)])
row("BD36", "Photograph the engine's bellhousing bolt pattern square-on against a grid", st=S, track=TR, zone="trans", gate="BD26",
    brief=B("A photo shows the bellhousing face's bolt holes to scale.", where="Garage", time="15 min",
            tools=["Graph paper or a cutting mat with a grid, taped to a board", TAPE],
            know=["The gearbox bolts to this face; the model's bellhousing is an estimate [CD03]"],
            why="Claude measures the hole pattern off the photo for the model (CD08).",
            done_when="A sharp photo taken straight at the face, the grid in the same plane, every hole visible.",
            record="Done; photo names.", if_skipped="The model keeps the estimated bellhousing: only cosmetic in the proof, since the gearbox bolts on in any case."),
    steps=[("Set the grid", "Taped flat against the bellhousing face beside the holes"),
           ("Shoot square", "Phone parallel to the face, about 1 m back, zoomed in to fill the frame", "The grid's squares look square, not trapezoids")])
row("BD37", "Read three threads: the oil filter's, the oil-pressure switch port's and the drain plug's", st=S, track=TR, zone="bp/oil", gate="BD27",
    brief=B("The three threads are known, so the oil-pressure tee (OL01) and a remote filter, if needed, can be bought to fit.",
            where="Garage", time="20 min", tools=["Thread pitch gauge, metric and imperial", CAL, "Wrench for the pressure switch"],
            know=["The oil-pressure switch is replaced by a sensor on a tee with a plugged turbo-feed port; its thread is confirm until read [parts OL01]",
                  "Oil-pressure switch torque 12-17 N·m [00-CAR SP-1887]",
                  "A filter the frame rail blocks is RK14 (a remote mount, about $60-150) [risks RK14]"],
            why="BR28 buys the tee and adapters to these threads.", done_when="Three threads named, each diameter x pitch.",
            record="In the words: filter __, pressure port __, drain plug __.",
            if_skipped="The tee is bought by the published BP thread (1/8 BSPT, confirm) and may need an adapter on the day."),
    steps=[("Pressure switch port", "Unscrew the switch (back of the block near the filter); gauge its thread", "", "Oil drips out - the engine is drained (BD02)"),
           ("Filter thread", "Spin the filter off; gauge the stud"), ("Drain plug", "Gauge its thread"),
           ("Switch back in", "12-17 N·m until RB04")])
m("BD38", "Measure the crank pulley's diameter and how far it stands off the block", "mm (diameter x stand-off)",
  "Across the pulley's outer edge; then from the block's front face to the pulley's front face",
  ["The front drive is checked against the FB's sway bar and crossmember in CAD [BP04]"])
row("BD39", "Measure the alternator's and the A/C compressor's places on the engine", st=S, track=TR, zone="bp", gate="BD27",
    brief=B("The accessories' places are measured for the model.", where="Garage", time="20 min", tools=[TAPE],
            know=["The BP's own 65 A alternator carries W1 [parts AC02]", "The A/C compressor stays on its bracket, unpowered until luxury [bp_items BI08]"],
            why=WHY, done_when="For each: its body's centre along the crank from the bellhousing face, up from the crank, and out to the side.",
            record="In the words: alternator along x up x out; compressor along x up x out.", if_skipped=SKIP),
    steps=[("Alternator", "Its body's centre: three numbers"), ("Compressor", "Its body's centre: three numbers"), ("Photograph both", PHOTO)])
m("BD40", "Measure the gearbox: bellhousing face to the end of the output", "mm",
  "Along the gearbox's axis, from the bellhousing face to the output seal's rear lip",
  ["The first envelope estimates 770 mm (03-cad DM13) [CD03]"], gate="BD26", zone="trans")
m("BD41", "Measure the gear lever's centre from the gearbox's bellhousing face", "mm",
  "Along the gearbox's axis, from the bellhousing face to the lever's centre where it leaves the case",
  ["The envelope's lever is about 724 mm from the bellhousing face (03-cad DM06) [CD03]", "Where it lands against the tunnel is RK06 [risks RK06]"],
  gate="BD26", zone="trans")
row("BD42", "Measure the PPF bosses on the gearbox: their places and bolt sizes", st=S, track=TR, zone="mounts", gate="BD26",
    brief=B("The bosses the fabricated gearbox crossmember bolts to are measured.", where="Garage", time="20 min", tools=[TAPE, CAL, "Thread pitch gauge"],
            know=["The PPF is replaced by a fabricated gearbox crossmember on the PPF bosses [bp_items BI42]", "PPF bolts torque 104-123 N·m [00-CAR SP-1905]"],
            why="DS07 draws the crossmember to them; " + WHY,
            done_when="Each boss's place from the bellhousing face and the gearbox's axis, and its bolt diameter and pitch.",
            record="In the words, one line per boss.", if_skipped=SKIP),
    steps=[("Find the bosses", "On the gearbox's right side and the rear of the bellhousing, where the PPF bolted (confirm with Claude's photo from BD20)"),
           ("Measure each", "Along from the bellhousing face, and up/out from the axis"), ("Bolt size", "Thread gauge"), ("Photograph them", PHOTO)])
row("BD43", "Count the output shaft's splines and measure its diameter", st=S, track=TR, zone="trans", gate="BD26", reply="value", unit="count x mm",
    brief=B("The output spline is known, so the driveshaft's slip yoke can be bought to fit.", where="Garage", time="15 min", tools=[CAL, "A marker"],
            know=["No published spline count for the NA 5-speed's output was found [BP09]", "A yoke that does not fit is RK05 (a new yoke, about $50-120) [risks RK05]"],
            why="BP09 and the driveshaft shop (CP39) need it; J6's yard yoke is checked against it.",
            done_when="The spline count and the outer diameter over the splines.",
            record="Count x diameter, e.g. 21 x 25.0 (confirm).",
            if_skipped="The yard Miata's yoke is used untested; a misfit costs a new yoke (RK05)."),
    steps=[("Mark one spline", "A dot of marker on one tooth inside the output"),
           ("Count all the way round", "Twice, to be sure"),
           ("Measure across", "Calipers over the splines' tips")])
row("BD44", "Photograph where the speedometer drive and the clutch slave sit on the gearbox", st=S, track=TR, zone="trans", gate="BD26",
    brief=B("The speedometer drive and slave places are on record.", where="Garage", time="10 min",
            know=["The speedometer drive is kept (bp_items BI41); the slave and release fork are checked (BI38) [bp_items]"],
            why="DR02 routes the clutch line and DR03 the speed-sensor run to them.",
            done_when="A photo of each with a tape for scale.", record="Done; photo names.",
            if_skipped="The routes are drawn from the listing photos; the line and the wire are cut longer."),
    steps=[("Photograph the speedo drive", "Its socket on the gearbox, with a tape"), ("Photograph the slave", "Its cylinder and line fitting, with a tape")])
row("BD15", "Weigh the engine and the gearbox on the crane scale", st=S, track=TR, zone="bp", gate="BD26 BR15", reply="value", unit="lb (engine x gearbox)",
    brief=B("The engine's and the gearbox's real weights are known.", where="Garage, the hoist", time="20 min", tools=["Hoist", "Crane scale (BR15)", "Lifting chain"],
            know=["Published: the BP dressed 275-320 lb [00-CAR SP-1881]",
                  "Out of the car: the 12A dressed about 290-310 lb, the 3N71B with converter and fluid about 140-160 lb (estimates) [DS09]"],
            why="DS09 rules the front springs from it (D-659, replacing the axle weighing DS13 before the freeze).",
            done_when="Two weights in lb: the engine as it stands (on the hoist, off the stand) and the gearbox.",
            record="Engine x gearbox, in lb.",
            if_skipped="DS09 rules from the published figures; the springs are checked at the W2 corner balance (TU05)."),
    steps=[("Hang the scale", "Between the hoist hook and the leveler, zeroed with the chain on"),
           ("Weigh the engine", "Lift it just clear of the stand (unbolt the stand head first) and read the scale", "", "Lift only an inch; keep clear underneath"),
           ("Weigh the gearbox", "With a chain round the case")])

keep("DS09", st=S, gate="BD15", note_add="D-659: ruled from the weights on the crane scale (BD15); the axle weight (DS13) moves to the W2 corner balance")
keep("CD08", st=S, gate="BD31 BD32 BD33 BD34 BD35 BD36 BD37 BD38 BD39 BD40 BD41 BD42 BD43 BD44 BD15",
     note_add="D-659: reads the single measurements BD31-BD44 and BD15; the bellhousing pattern off BD36's photo")
keep("CD07", st=S)

row("DS11", "Freeze the BP swap design - rule it complete, so buying the rest can start", st=S,
    gate="DS10 K1 K2 BP02 BP05 K5 H-001 DS09 CD06 CD08 DR01 DR02 DR03 01.72",
    note="The same freeze the electrical project uses: nothing past the engine is bought before this",
    brief=B("You rule the swap's design complete: every part to buy and every cut is now known.",
            where="Desk - the app", time="30 min",
            know=["CD08 re-ran the clearance proof with the parts in hand (D-626) [CD08]",
                  "The W1 budget is DS10's query, about $3,600-6,100 for the engine (waves W1) [DS10]"],
            why="Opens stage 07 (buying the car-prep parts) and everything that changes the car.",
            done_when="You have read CD08's re-run proof and DS10's budget, and agree.",
            if_not="Say what is not settled: Claude makes it a row and the freeze waits on it.",
            record="Done, or not done with why.",
            if_skipped="Not worth it means buying and cutting without the frozen design: each part is bought from its design row as it stands, and a later design change can cost a part bought twice."),
    steps=[("Read CD08's result", "The proof with the real engine and gearbox: every clearance and its margin"),
           ("Read the budget", "DS10's result: W1 total, low and high"),
           ("Tick it", "")])
