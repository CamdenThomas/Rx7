from lib5 import *

LEG_TOOLS = ['Deutsch solid-contact 4-indent crimper, sizes 12 / 16 / 20 (P038)', 'Wire strippers 10-22 AWG, flush cutters (P043)',
             'Ratchet crimper for heat-shrink butt splices, rings and spades (P171)', 'Heat gun (P042)', 'Soldering iron and solder (P044)',
             'Multimeter: continuity beeper, ohms (P045)', 'Label printer with flexible-ID tape (P041)',
             'Contact removal tools, size 16 (P031, P032), size 12 (P033), size 20 (P253)', 'Tape measure, and a board or floor long enough to lay the leg full-scale', 'Paint pen (P082)']
LOOP = ['Cut length is 1.5 x the measured route; the margin is that factor, no extra loop is added [rules cut-list, D-202]',
        'Every wire is labelled at both ends the moment it is cut, printed tape, the same pair read in opposite order; a capped far end reads <cavity> / CAPPED; a spare reads SPARE / SPARE with its cavity number [rules label-format]',
        'The leg side of a circular is the PLUG (HDP26, socket contacts); the panel side is the receptacle (HDP24, pin contacts); a branch-end receptacle (DT04 / DTP04) takes PIN contacts and the device\'s lead takes the DT06 / DTP06 plug [housings, series HD, DT]',
        'A CAPPED wire is cut, labelled and terminated exactly like a LIVE one [D-218]',
        'Cavity marks are the ones moulded into the housing: read them off the part. The front and rear plugs\' 24-21 inserts are LETTERED A to X (no I, O, Q): a step writes the letter with the record\'s number in brackets, like R (15), and the label carries the letter [rules cavity-numbers; 00-CAR SP-8265; D-704]',
        'Size-12 contacts take 10-14 AWG and carry 25 A; size-16 14-20 AWG and 13 A; size-20 16-20 AWG and 7.5 A [series HD12, HD16, HD20]',
        'Every run ends in the plug its part needs: the device rows name that plug and how the end is made - the factory plug cut from the boxed harness with 150 mm of lead and spliced on, a new mating connector, a ring or spade, or one of our own Deutsch pairs [devices plug, leg_end; D-543]',
        'The factory harness comes out whole in W1 and is boxed; a device that keeps its factory plug gets it cut from the boxed harness with 150 mm of lead and joined with a sealed butt splice, staggered and sleeved, when that circuit is connected (E27 for the run-and-drive circuits, E28 for the road) [D-537, D-647, rules device-end]',
        'No plug named here has been seen yet unless its line says seen: it is the 1982 diagram\'s wire count or a maker\'s sheet. Your looks at the car (S1, V-115, V-116) come first [devices plug_seen; R11]']


def plug_lines(h):
    out = []
    for r in cavs(h):
        if r['state'] == 'PLUG':
            continue
        out.append('%s %s · #%s socket · %s · %s%s → %s' % (h, mark(r), r['contact'] or '16', wire(r), r['state'], (' · ' + short(r['circuit'], 60)) if r['circuit'] else '', short(r['lands_on'], 110)))
    return out


def dev_end(did, extra=''):
    d = DEV[did]
    return '%s - %s. Terminals: %s. Plug: %s (%s; leg end: %s).%s' % (d['device'], short(d['ident'], 120), short(d['terminals'], 400), short(d['plug'], 220), d['plug_from'], d['leg_end'], (' ' + extra) if extra else '')


def route_lines(ids):
    out = []
    for i in ids:
        r = ROUTES[i]
        ft = ('%s ft measured' % r['ft']) if r['ft'] else (('about %s ft from the model - NOT measured, confirm' % r['model_ft']) if r['model_ft'] else 'NOT measured - confirm')
        out.append('%s %s → %s, %s: %s' % (i, r['from_node'], r['to_node'], r['via'], ft))
    return out


def gnd_lines(zone):
    return ['%s · %s · %s AWG x%s · about %s ft - %s' % (g['id'], short(g['return'], 90), g['awg'], g['qty'], g['ft'], short(g['note'], 60)) for g in GND if g['zone'] == zone]


# ================================================================ E9 the bin box
brief('E9', goal="The bin box is built beside the battery: the master disconnect with its knob through the lid, the Class-T block, the 2151 dual MRBF block on the disconnect's output stud, F38's holder, the negative bus and the four studs under the lid; the rear ground stud is made on bare metal; the three short battery cables are made, booted and bolted - with the fuses out, the switch OFF and the negative lug still off the battery.",
      where='passenger-side cargo bin', time='a weekend - confirm',
      tools=['Hydraulic lug crimper, 8 AWG to 1/0, with dies (P037), at the dies that passed at D4', 'Heat gun (P042)', 'Torque wrench 1/4 in drive (P046) and the 3/8 in drive one (P207) where a figure is above 20 N·m', 'Cable cutter or fine hacksaw for 1/0', 'Knife for stripping heavy cable', 'Drill and bits for the box and the studs', 'Grinder or abrasive for the ground stud\'s bare metal', 'Paint pen and cavity wax (P082)'],
      parts='P245 P049 P047 P048 P051 P052 P002 P058 P059 P082 P095 P096 P097 P061 P098 P064 P066 P077 P075 P094',
      before=['E8 is done: the Ionic is held down, booted, unconnected', 'Y73 done: the bin box is drawn packed round the battery (his words: snug like tetris) and its enclosure picked (P245)', 'The torque figures read at D1 are in front of you', 'Rings and watch off; both battery terminals booted whenever you are not on them', 'Eye protection for grinding and crimping', 'The Class-T and MRBF fuses stay OUT all weekend'],
      know=['The bin box holds the master disconnect (its knob through the lid), the Class-T 150 A, the 2151 dual MRBF block with the starter\'s 250 A and the amplifier\'s F34, F38 and a negative bus; it joins the battery by two booted leads and leaves on four bolted studs under the lid: the 2 AWG PMU feed (C03), the 1/0 starter feed (C04), the 1/0 cranking return (C11), the chassis bond (C05) [boxes BIN-BOX, D-608, D-609]',
            'The master disconnect is on the POSITIVE and carries both legs: one switch that genuinely kills the car [backbone B1, D-319]',
            'The cable between the post and the disconnect (C12) is the one length that can never be protected: keep it inches long [cables C12, backbone B1]',
            'C01: the disconnect\'s output stud to the Class-T, 2 AWG, about 1 ft; C12: the + post to the disconnect\'s input, 1/0, about 1 ft; C05: the - post to the negative bus, the bond stud and the rear ground stud, 1/0, about 3 ft - none measured, confirm [cables C01, C12, C05]',
            'The MRBF holder bolts straight onto the disconnect\'s output stud with C01\'s lug under it; no cable (C02 is 0 ft) [cables C02, D-560]',
            'Torque: the Class-T block 8.1 N·m, the disconnect 15.8 N·m, the MRBF holder 8.5 N·m - makers\' maximums, confirm against the sheet in the box; the 3/8 ground studs never above 26.7 N·m [rules torque]',
            'Every heavy joint is torqued to its figure and paint-marked; cavity wax over the ground stud [rules torque]'],
      done_when='The bin box is built and fixed in the tray beside the battery as Y73 drew it; the rear ground stud is on bare metal, waxed; C12, C01 and C05 made with a lug, heavy-wall shrink and a boot at each end, labelled; C12 and C01 bolted and torqued; C05 bolted at the bus and the stud with its battery end off and insulated; switch OFF, both fuses out; the meter shows continuity through the switch ON and none OFF.',
      if_not='A lug that turns on its cable or shows strands: cut it off and crimp a new one. A hole that does not match its stud: stop, note the sizes, do not drill a lug out. No continuity through the switch when ON: check each nut before suspecting the switch.',
      record='Tick the row. Note the three cables\' real cut lengths (C12, C01, C05) and the torque at each stud in the app.')
step('E9', 'Make the bin safe', 'Both battery terminals booted; nothing on them. Lay a cloth over the battery while you drill.', 'No bare terminal')
step('E9', 'Build the bin box to Y73\'s drawing', 'In the enclosure (P245): the disconnect (P049) with its knob through the lid; the Class-T block (P047) beside it; the 2151 MRBF block (P051) on the disconnect\'s output stud with the holder\'s base under C01\'s lug; the F38 inline holder (P002) on a tap of the amplifier feed\'s position (empty until the amplifier); the negative bus; the four studs through the lid, labelled C03, C04, C11, C05. Pack it as drawn: nothing loose, nothing rattling.', 'Every part fixed, the knob turns, the lid closes', 'The MRBF and the Class-T fuses stay OUT')
step('E9', 'Make the rear ground stud', 'A 3/8 stainless stud (P058) through bare metal in the cargo bin where Y73 drew it: grind the paint off both faces, star washers (P059), torque, cavity wax (P082).', 'Bare metal under the washer both sides; the stud does not turn')
step('E9', 'Make C12', 'The + post\'s brass terminal (P095) with its 3/8 take-off to the disconnect\'s input stud: 1/0 RED (P096), two 1/0 lugs (P098), heavy-wall shrink (P077), a red boot each end (P066). As short as it can be bolted - inches.', 'A booted cable a few inches long', 'This length is unprotected: nothing can touch it')
step('E9', 'Make C01', 'The disconnect\'s output stud to the Class-T block\'s input: 2 AWG RED (P061), two 2 AWG lugs (P064), shrink, boots.', 'Lugged both ends')
step('E9', 'Make C05', 'The - post\'s brass terminal to the negative bus, on to the bond stud under the lid, then to the rear ground stud: 1/0 BLACK (P097), lugs (P098), shrink, black boots.', 'Lugged, labelled C05')
step('E9', 'Bolt C12 and C01 on', 'C12 at the disconnect\'s input stud, C01 at the output stud under the MRBF holder\'s base; torque each (the disconnect 15.8 N·m, the Class-T 8.1 N·m, the holder 8.5 N·m - confirm on the sheets); paint-mark. C12\'s battery end stays OFF the post.', 'Torqued and marked')
step('E9', 'Bolt C05 at the bus and the stud only', 'C05 on the negative bus and on the rear ground stud; torque the stud; its battery end stays off and taped.', 'The battery still has nothing on it')
step('E9', 'Check through the switch with the meter', 'Ohms from the disconnect\'s input stud to the Class-T block\'s input with the switch ON, then OFF.', 'Near 0 Ω ON, open OFF')
step('E9', 'Leave it safe', 'Switch OFF, both fuses out, the battery\'s posts booted and bare of cables.', 'As it says')
step('E9', 'Tick and note')

# ================================================================ E10 the tunnel runs and the bay junction
brief('E10', goal="The starter feed, the cranking return and the PMU feed run from the bin box through the tunnel to the engine bay and the dash; the bay junction is built - the jump post, the ground post, F17 and F18, K9 in its socket and the load-dump clamp - and its short leads made; the front star stud and the engine strap are in; everything still dead, fuses out.",
      where='cargo bin, the tunnel, under the car, engine bay and the distribution panel\'s place', time='a weekend - confirm',
      tools=['Hydraulic lug crimper, 8 AWG to 1/0, with dies (P037)', 'Ratchet crimper for insulated and heat-shrink terminals (P171)', 'Heat gun (P042)', 'Torque wrench 1/4 in drive (P046) and the 3/8 in drive one (P207)', 'Cable cutter, knife, string for laying routes', 'Grinder or abrasive for the star stud', 'Drill for the bay junction plate', 'Jack stands and wheel chocks', 'Paint pen and cavity wax (P082)'],
      parts='P246 P050 P053 P054 P055 P004 P005 P210 P211 P260 P058 P059 P082 P081 P096 P097 P061 P062 P063 P098 P064 P065 P066 P077 P017 P079 P075',
      before=['E9 is done: the bin box built, switch OFF, both fuses out, the negative lug off the battery', 'Y74 done: the bay junction is drawn with the clamp and the ECU grounds\' landing', 'The console and tunnel trim are out (S1) and the tunnel was measured for three heavy cables (C1, M-2)', 'Car on jack stands, wheels chocked, for the starter and the block', 'Engine cold', 'Eye protection for grinding and crimping'],
      know=['The bay junction is one plate with a 10 mm lip: a covered positive jump post where the 1/0 starter feed arrives, a ground post beside it bonded to the block, F17 and F18 in a MIDI block, K9 in its weatherproof socket, and the Sterling APD12 clamp across the post and the ground post [boxes BAY-JCT, D-609, D-676]',
            'C04: the MRBF to the bin box\'s starter stud to the jump post, 1/0 RED, about 18 ft; C11: the negative bus to the ground post at the bay junction, 1/0 BLACK, about 18 ft; C03: the Class-T to the bin box\'s PMU stud to the panel\'s feed stud through the tunnel, 2 AWG RED, about 16 ft - none measured, confirm; the tunnel carries all three beside the L4 bundle [cables C03, C04, C11, routes RT15]',
            'C15: the jump post to the starter\'s B+ stud, 1/0, about 4.2 ft; C07: the alternator B+ to F18 to the jump post, 6 AWG, about 4 ft; C08 / C09: F17 to K9 30 and K9 87 to the starter S, 10 AWG [cables C15, C07, C08, C09]',
            'F17 30 A and F18 100 A are MIDI fuses in the block at the jump post; F18 serves the BP\'s 65 A alternator and is replaced with the 160 A unit at W2 [fuses F17, F18]',
            'K9 is a sealed mini ISO relay in a Chief 75340 socket: 30 from F17, 87 to the starter S, 86 from L1-E1 5 (O21), 85 to the block ground [relays K9]',
            'The clamp P260 carries no main current: two light leads, + to the jump post, - to the ground post; it is the backstop for the day the pack\'s protection opens while the alternator charges [devices DV72, D-676]',
            'The engine\'s power grounds (the ECU\'s three 16 AWG) land on the ground post too, with the BP leg at E27 [grounds G43, D-681]',
            'The front star stud is 3/8 stainless on the radiator support with a 10 AWG ring to a bare-metal bolt; the block strap C06 is 2 AWG, 24 in or less [devices DV17, cables C06]',
            'Every run is P-clipped at most every 300 mm and within 75 mm of every connector and each side of every grommet; grommets sealed with neutral-cure RTV [rules harness-support]'],
      done_when='C04, C11 and C03 lie loomed and clipped through the tunnel with every end lugged, shrunk, booted and labelled; the bay junction is built and fixed on the left inner fender as Y74 drew it, C04 on the jump post, C11 on the ground post, C15 to the starter, F18 and C07 to the alternator, K9 in its socket wired, the clamp across the posts; C03 reaches the panel\'s place and is taped and labelled; the front star stud and C06 are in; a meter shows nothing live and each run continuous.',
      if_not='A cable that comes up short: do not join heavy cable - re-run it from the reel and note the real length. A cable that cannot be clipped clear of the exhaust or a moving part: stop and re-route. No continuity where a run should be continuous: a lug not crimped through - cut and redo.',
      record='Tick the row. Note the real lengths of C03, C04, C11, C15, C06 and C07, the bolts used, and the torques, in the app.')
step('E10', 'Make it safe', 'Switch OFF in the bin box, both fuses out, the negative lug off the battery, the car on stands, wheels chocked.', 'Dead at every stud')
step('E10', 'Lay the three tunnel routes with string', 'From the bin box\'s studs along RT15\'s path through the tunnel to the firewall and the panel\'s place, clear of the exhaust and the driveshaft; measure the string for each.', 'Three measured strings; the lengths on the pad')
step('E10', 'Pull C04, the starter feed', '1/0 RED (P096) from the bin box\'s C04 stud through the tunnel to the engine bay, loomed (P081), its bin end lugged (P098), booted, labelled C04 at both ends.', 'Lugged and bolted at the bin box stud; the bay end bare', 'Nothing live yet, but build it as if it were')
step('E10', 'Pull C11, the cranking return, beside it', '1/0 BLACK (P097) from the negative bus\'s C11 stud through the tunnel to the bay, loomed with C04, lugged at the bin end, labelled.', 'As C04')
step('E10', 'Pull C03, the PMU feed, with its pull string', '2 AWG RED (P061) from the Class-T\'s C03 stud through the tunnel to the panel\'s place under the dash, a pull string (P081) beside it for the future; lugged at the bin end; its dash end taped and labelled C03 until E24.', 'C03 reaches the panel\'s place with slack for its lug')
step('E10', 'P-clip all three every 300 mm', 'P-clips (P081) to the body through the tunnel and under the floor; a clip within 75 mm of each grommet and each stud; the floor grommets sealed with RTV.', 'Nothing moves when pulled; nothing touches an edge')
step('E10', 'Build the bay junction', 'The plate (P246) on the left inner fender as Y74 drew it: the covered jump post (P050 class), the ground post (a 3/8 stud, P058) beside it, the MIDI block (P053) with F17 30 A (P054) and F18 100 A (P055) out, K9\'s socket (P005) with its five terminals and seals (P210, P211) and the relay (P004) left out, the clamp P260 fixed beside the posts.', 'Everything fixed; the posts covered')
step('E10', 'Land C04 and C11 at the junction', 'C04\'s bay end lugged onto the jump post; C11\'s onto the ground post; torque, paint.', 'Torqued and marked')
step('E10', 'Make C15 and C07', 'C15: the jump post to the starter\'s B+ stud, 1/0 RED, lugs (P098), booted; C07: the alternator\'s B+ ring to F18\'s far side, 6 AWG RED (P063), lugs (P065), through the MIDI block\'s F18 position to the jump post. The starter\'s and the alternator\'s stud threads are CK24\'s reading - confirm the lug holes against them.', 'Both bolted and torqued at both ends; F18 still out')
step('E10', 'Wire K9', 'F17\'s far side to K9\'s socket terminal 30 on 10 AWG RED (C08, P018 class); 87 to the starter\'s S terminal on 10 AWG (C09); 85 to the ground post on 16 AWG BLACK; 86 is L1-E1 5\'s wire, which arrives with the BP leg at E27 - leave its socket terminal empty and labelled. The relay stays out until E27.', 'Three terminals wired, 86 empty, the relay out')
step('E10', 'Wire the clamp', 'P260\'s + lead to the jump post, its - lead to the ground post, ring terminals (P079), the leads clipped.', 'Both leads on; the clamp\'s indicator (if it has one) unlit with nothing live')
step('E10', 'Bond the ground post to the block', 'A short 1/0 BLACK from the ground post to a clean bolt on the engine block, lugs both ends, torqued; cavity wax. This is where C11\'s cranking current and the ECU\'s power grounds reach the block.', 'Near 0 Ω from the ground post to the block')
step('E10', 'Make the front star stud', 'A 3/8 stainless stud (P058) on the radiator support where Y74 and the front leg\'s drawing put it, bare metal, star washers, torque, wax; a 10 AWG BLACK ring (P017, P079) from the stud to a bare-metal bolt on the body.', 'The stud bonded; nothing on it yet')
step('E10', 'Fit the engine block to chassis strap, C06', '2 AWG BLACK (P062), 24 in or less, lugs (P064), from a clean block bolt to a clean chassis bolt at the firewall; torque, wax.', 'Near 0 Ω block to chassis')
step('E10', 'Check with the meter, everything dead', 'Ohms: each run end to end (C03, C04, C11, C15, C07); DC volts: 0 at every stud.', 'Continuous runs, no volts')
step('E10', 'Tick and note')

# ================================================================ E11 power the backbone
brief('E11', goal="The backbone is powered for the first time: the Class-T and MRBF fuses in, the battery connected negative last, the disconnect ON, the jump post and the bin box's studs at the pack's voltage, nothing else connected - and the Ionic app's three readings taken.",
      where='the cargo bin and the engine bay', time='an afternoon - confirm',
      tools=['Spanners for the studs and the battery clamps', 'Torque wrench (P046)', 'Multimeter on DC volts (P045)', 'Phone with the Ionic app', 'Paint pen (P082)'],
      parts='P048 P052 P066 P094',
      before=['E10 is done and its meter checks passed', 'Disconnect OFF, both big fuses out, the negative lug still off the battery, until the steps say otherwise', 'C03\'s dash end taped and clear of everything (the panel is not in yet, E24)', 'Rings and watch off; extinguisher within reach', 'The factory harness is out or disconnected from every stud: nothing but the backbone is on the battery (D-647)'],
      know=['With the fuses in and the disconnect ON, the jump post, the bin box\'s four studs and C03\'s taped end are live at the pack\'s voltage; C03 feeds nothing until E24 [backbone B1, B2]',
            'The pack: charge to 14.6 V at most, cut-off at 8.0 V; a LiFePO4 gives no slow-crank warning [00-CAR SP-231, SP-232]',
            'The Ionic app pairs over Bluetooth LE from the cargo bin and beyond [D-318]',
            'The three readings have their own rows: E45 (V), E46 (%), E47 (C) [work E45, E46, E47]'],
      done_when='Both fuses in with covers on; the battery connected, negative last, boots on; with the disconnect ON the jump post and C03\'s end read the pack\'s voltage and the bin box\'s studs read 0 V to the body on the negative side; the app paired and its three readings entered.',
      if_not='A spark or a blown fuse when the disconnect goes ON: switch OFF at once, pull the negative lug, find the short before trying again - do not fit the spare fuse to see. The app does not pair: the battery\'s own button (a long press) wakes its BMS.',
      record='Tick the row. Then enter the three readings in their own rows: E45 (V), E46 (%), E47 (C).')
step('E11', 'Check the car is still dead', 'DC volts at the jump post and the bin box\'s studs: 0 V; the disconnect OFF; the fuses out.', '0 V everywhere')
step('E11', 'Go round every heavy joint once more', 'Every lug of E9 and E10 by hand: tight, booted, paint-marked.', 'Nothing turns')
step('E11', 'Fit the Class-T fuse', 'The 150 A (P048) in its block, the block\'s cover on, torque per the sheet.', 'Cover on')
step('E11', 'Fit the MRBF fuse', 'The 250 A (P052) in the 2151 block\'s first position; the second (F34, the amplifier) stays empty; its cover on.', 'Cover on')
step('E11', 'Connect the battery, negative last', 'C12 onto the + post terminal, torque, red boot; then C05 onto the - post terminal, torque, black boot (P094).', 'Both posts booted')
step('E11', 'Turn the disconnect ON', 'Stand clear of the posts; turn the knob through the lid to ON.', 'No spark, no smell')
step('E11', 'Read the posts with the meter', 'DC volts: the jump post to the ground post; C03\'s taped end to the body; the bin box\'s C04 stud to the negative bus.', 'The pack\'s voltage at each, about 13.3 V at rest')
step('E11', 'Pair the Ionic app', 'The phone beside the bin; the app finds the pack; if not, the battery\'s button.', 'Pack voltage shown in the app')
step('E11', 'Take the three readings', 'Voltage, state of charge, pack temperature from the app, written down.', 'Three numbers')
step('E11', 'Leave it safe and tick', 'Disconnect OFF until E24; the posts covered.', 'OFF')

# ================================================================ E12 the first start
brief('E12', goal="The BP starts and runs on the new wiring (the engine's IN06), the alternator charges the Ionic at or under 14.4 V with the clamp in place (CK03, CK30), both cranking voltage drops are entered with every joint at 0.1 V or less (D-539), and the key stops it.",
      where='the garage with the door open; the cargo bin and the engine bay; the car stationary', time='a day - confirm',
      tools=['Multimeter on DC volts (P045), with min/max hold if it has it', 'Long meter lead (P208)', 'The Windows laptop on DP-DIAG (the PMU client) and on the glovebox USB (the EMU Black client)', 'An assistant on the key', 'Wheel chocks', 'Extinguisher within reach'],
      parts='P208',
      before=['E27 done: the panel, L3, L4 and the BP leg are in; the fuel pump and key-on connected; the ECU alive', 'The engine project\'s IN05 done: the base map loaded and the crank and cam signals seen while cranking', 'Garage door open; belt and fan clear of leads, sleeves and tools', 'Clutch down for every crank - the crank interlock is the clutch pedal switch (A4)', 'Neutral; wheels chocked: the seats are out and it is not driven', 'Extinguisher within reach'],
      know=['The fuel pump is the engine computer\'s: it primes for a few seconds at key-on and runs while the engine turns, through K13; the key kills it [logic FUEL_PUMP, D-683]',
            'The regulator P259 holds the alternator at 14.4 V or lower; above it the regulator is the wrong part, not the battery; the PMU shows CHARGE HIGH above 14.5 V [checks CK03, rules voltage]',
            'The clamp P260 is insurance, never exercised on purpose: never open the disconnect or a battery terminal with the engine running [checks CK30]',
            'Each single joint read while cranking must be 0.1 V or less; the two end-to-end readings fail by themselves only above 1.0 V [D-539]',
            'The readings have their own rows: E42 (charge V), E43 (+ side drop), E44 (- side drop) [work E42, E43, E44]',
            'An engine that starts and dies after a few seconds is the ECU\'s pump logic cutting on low oil pressure: read its codes over the glovebox USB [recovery RC02]'],
      done_when='The engine starts and idles; the battery reads 14.4 V or under at 2,000 rpm, lights on and off, with no CHARGE HIGH; each cranking drop is 1.0 V or under end to end with every joint 0.1 V or less; the key stops the engine; the three readings are entered in E42, E43 and E44.',
      if_not='It does not crank: clutch down? disconnect ON? MRBF in? K9 in and its 86 wired (E27)? It cranks but does not charge (the voltage does not rise above the resting figure): stop running it - the excitation on F15 or the alternator; the ECU shows no rpm: the engine project\'s IN05 again.',
      record='Tick the row. Then enter E42 (V, both readings), E43 (V) and E44 (V) in their own rows.')
step('E12', 'Make the garage safe to run an engine', 'Door open, chocks in, clutch down and neutral, extinguisher out, nothing loose near the belt.', 'Safe')
step('E12', 'Switch on and look', 'Key to RUN: the PMU wakes (its LEDs), the ECU boots on the glovebox USB client, the pump primes for a few seconds and stops. Nothing warm, nothing smells.', 'Prime heard; both clients alive')
step('E12', 'Rig the long meter lead', 'The long lead (P208) from the cargo bin to the engine bay so one meter reads the battery posts while the engine runs.', 'The meter reads the pack at the posts')
step('E12', 'Start the engine', 'Clutch down, key to START; the PMU closes K9 on A16 == START and A4 == CRANK_OK (logic START_RLY). Idle until warm, watching oil pressure on the ECU client.', 'It starts and idles')
step('E12', 'Read the charging voltage at 2,000 rpm - this is E42', 'Headlights off, then headlights and blower on (if connected): the meter at the posts.', '14.4 V or under both ways; no CHARGE HIGH on the PMU')
step('E12', 'If it charges above 14.4 V, stop here', 'Shut down. The regulator P259 is wrong or not fitted; do not run the engine on the pack until it reads right.', 'Stopped')
step('E12', 'Shut the engine down with the key', 'Key to OFF: the pump stops through K13 and the engine dies within seconds.', 'The key stops it')
step('E12', 'Cranking drop, positive side - this is E43', 'Meter min/max across each joint in turn while cranking (the clutch down): the post to C12\'s lug, the disconnect in to out, the MRBF, each stud, the jump post, C15 at the starter; then end to end, the + post to the starter\'s B+ stud.', 'Each joint 0.1 V or less; end to end 1.0 V or less')
step('E12', 'Cranking drop, negative side - this is E44', 'The same across the - post to the bus, the bus to the ground post, the ground post to the block; then end to end.', 'As above')
step('E12', 'Tick and enter the readings')

# ================================================================ E20 L3 dash
brief('E20', goal="The dash leg L3 is finished: the hard-wired bundles L3-COL, L3-DASH and L3-HU and the unit and seat tails from the panel are cut to their measured routes, pinned into their far-end plugs and receptacles, ended at the column switches, the pedals and the lamps with the potted pigtails from E7, and tested end to end.",
      where='bench - a board or floor long enough for the full-scale layout, with the panel on it', time='a weekend - confirm', tools=LEG_TOOLS,
      parts='P227 P248 P249 P133 P100 P129 P124 P127 P101 P130 P123 P125 P036 P102 P235 P236 P234 P028 P029 P237 P078 P079 P069 P252 P084 P085 P086 P015 P016 P012 P013 P009 P010 P011 P008 P019 P020 P021 P075 P076 P077',
      before=['E55 - the panel passed continuity and isolation', 'G13 - the cut lengths are derived from the measured routes (C1, M-2)', 'E7 - the switches\' potted pigtails are built and bagged', 'CK10 read: the ignition switch IG contact holds through START', 'CK17 and CK18 read: the light switch and stalk contact tables - the ladders are built to what they found', 'V-117 and Y45 done: the DRC receptacles\' numbering read against the boards', 'Eye protection for crimping and clipping'] ,
      know=LOOP + ['The L3 bundles have no plug at the panel (hard-wired): L3-COL to the column, the pedals and the key; L3-DASH the dash lamps and the glovebox lamp; L3-HU the head unit [housings L3-COL, L3-DASH, L3-HU]',
                   'The unit tails end in their plugs: DP-ICU a DRC16-24SA (size-16 sockets) at the DU, DP-DCU a DRC26-24SA and a DRC26-40SA (size-20 sockets) at the CU, DP-DCU-P a DTP06-2S, DP-CUR a DT06-12S (size-16 sockets, key A) at the CUR\'s pigtail, L3-SD / L3-SP DT04-4P receptacles under the seats, D1 / D2 DT04-8P receptacles at the A-pillar boots, DP-DIAG DT04-4P in the glovebox, L3-BLW DTP04-2P at the HVAC case, L3-MOD DT04-2P behind the dash [housings]',
                   'The routes: ' + '; '.join(route_lines(['RT10', 'RT11', 'RT12', 'RT13', 'RT14', 'RT22', 'RT27', 'RT28', 'RT19'])) + ' [routes]',
                   'The column switches keep their factory plugs, cut from the boxed harness; the ignition switch (P086), the brake pedal switch (P085) and the clutch pedal switch are new [devices DV18, DV19, DV20, DV22, DV25, DV70, D-543]'],
      done_when='Every L3 conductor is continuous from its panel end to its own far end and to nothing else, isolation is open, each ladder state fitted reads within 2 % of its value, every end is labelled, the receptacles are dust-capped, and the bundles are taped every 150 mm but not wrapped.',
      if_not='A contact in the wrong cavity: release it with the removal tool, never pull the wire. A ladder state off by more than 2 %: measure the pigtail alone, then the joint. A length that comes up short on the layout: stop, re-measure the route, raise a note.',
      record='Tick the row.')
step('E20', 'Lay the leg out full-scale', ['On the board, the panel at one end and each far end along its measured run:'] + route_lines(['RT10', 'RT11', 'RT12', 'RT13', 'RT14', 'RT22', 'RT27', 'RT28', 'RT19']), 'Every run has a measured length written beside it, or is marked WAIT', 'A wire cut short cannot be stretched: no measured route, no cut')
step('E20', 'Cut every bundle and tail to its route', 'Each conductor left bare at E54 is cut at 1.5 x its run and its far-end label printed and wrapped (the panel end was labelled at E54).', 'Every conductor at its length, labelled both ends')
for h in ('DP-ICU', 'DP-DCU', 'DP-DCU-P', 'DP-CUR'):
    step('E20', 'Pin the %s plug at the tail\'s end' % h, ['%s: %s. Contacts by cavity (sockets):' % (h, short(HOU[h]['note'], 160))] + plug_lines(h) + ['Each wire: strip, crimp the socket at its size, push in from the wire side until it clicks, tug; sealing plugs in the spares; the wedgelock or the jackscrew\'s plug body closed.'], 'Every contact clicked and tugged; the spares plugged; the code %s on the shell' % h, 'DRC size-20 sockets take 16-20 AWG: a 16 AWG strand outside the barrel will not seal')
for h in ('L3-SD', 'L3-SP', 'D1', 'D2', 'DP-DIAG', 'L3-BLW', 'L3-MOD'):
    step('E20', 'Pin the %s receptacle at the tail\'s end' % h, ['%s is a %s (pin contacts) at %s. By cavity:' % (h, HOU[h]['box_side'], HOU[h]['where'])] + plug_lines(h).__class__([l.replace('socket', 'pin') for l in plug_lines(h)]) + ['Then the sealing plugs, the wedgelock, the dust cap; a mounting clip (P030) where it fixes to the body.'], 'Every contact clicked and tugged; capped; the code %s on the shell' % h)
step('E20', 'End L3-COL at the column switches', ['Each switch keeps its factory plug (cut from the boxed harness with 150 mm of lead) or takes its new one; the E7 pigtail is potted into the lead between the switch and the bundle:',
     dev_end('DV18', 'The new switch\'s outputs: B from L3-COL 10; ACC to L3-COL 8 and through 33 kΩ to L3-COL 1; IG to L3-COL 9 and through 15 kΩ to L3-COL 1; ST through 6.8 kΩ to L3-COL 1.'),
     dev_end('DV19', 'Common from L3-COL 11 (F24); PARK, HEAD, DIMMER-HI and PASS through their resistors onto L3-COL 2.'),
     dev_end('DV20'), dev_end('DV22'), dev_end('DV23', 'The pad\'s contact to L3-COL 7 and nothing else: it grounds K17\'s coil.')], 'Each switch\'s plug on its lead, the pigtail potted (P252), the bundle\'s conductor spliced on with a sealed butt splice (P078), labelled', 'The resistors go at the switch, not at the panel: a pigtail is part of the switch')
step('E20', 'End L3-COL at the pedals', [dev_end('DV25', 'L3-COL 5 to one terminal, L3-COL 6 to the other - no resistor.'), dev_end('DV70', 'L3-COL 14 to one terminal through nothing (the 8.2 kΩ is on the panel\'s board); the 47 kΩ baseline potted across the two terminals at the switch; the other terminal to the column ground.'), dev_end('DV26', 'L3-COL 13 and the tap to L3-HU 3.')], 'Three ends made and labelled')
step('E20', 'End L3-DASH and L3-HU', [dev_end('DV30', 'L3-DASH 1 to the lamps\' RL; their B to one splice back to DP-DCU 35 (the dimmer\'s return).'), dev_end('DV31'), dev_end('DV28'), 'The USB-C module of the old plan is gone from L3-HU 1: it is the CU\'s port (DP-DCU 55 / 56).'], 'Each end made; the head unit\'s leads left cut to length and insulated until the unit is in (W2)')
step('E20', 'Make the column and dash returns', ['Every L3 return comes back to the panel\'s ground bar:'] + gnd_lines('L3'), 'One return per line, lugged or pinned, labelled')
step('E20', 'Test: continuity end to end, every conductor', 'Meter on the beeper from each far end to its panel end (E54\'s labels), then to one neighbour.', 'Beeps to its own panel end only')
step('E20', 'Test: isolation', 'Ohms from each conductor to the ground bar with everything unplugged: open, except the returns.', 'Open')
step('E20', 'Test: the ladders', ['At the panel end of each ladder wire, ohms to the column ground with the switch in each position:'] + sum([['%s on L3-COL %s:' % (inp, c)] + ['  ' + l for l in ladder_lines(inp)] for inp, c in (('A16', '1'), ('A15', '2'), ('A1', '3'), ('A2', '4'), ('A4', '14'))], []), 'Each state within 2 % of its value')
step('E20', 'Tug, tape, cap', 'A tug on every contact; cloth tape (P080) every 150 mm, no full wrap yet; dust caps on every receptacle.', 'Bundled, capped, labelled')
step('E20', 'Tick the row')

# ================================================================ E21 L2 front
brief('E21', goal="Harness leg L2, the front leg, is cut, labelled, pinned into its HDP20 plug L2-F1, spliced at the nose, ended at every front device, its two spare conductors capped and labelled, and tested.",
      where='bench - a board or floor long enough for the full-scale layout', time='a weekend - confirm', tools=LEG_TOOLS,
      parts='P229 P234 P235 P237 P238 P129 P124 P130 P123 P125 P036 P078 P079 P069 P252 P015 P013 P012 P014 P009 P010 P008 P075 P076 P077',
      before=['E20 - leg L3 is built', 'CK08 read (V-114): the pop-up motor matches the 1982 diagram - do NOT pin the pop-up cavities before that reading', 'CK09 read: which wiper motor terminal is the park contact', 'CK23 read: which headlamp wire is low beam', 'CK22: the washer pump runs on 12 V', 'G13 - the cut lengths are derived from the measured routes', 'Eye protection'],
      know=LOOP + ['L2-F1 is an HDP26-24-21SE plug, insert 24-21 (4 #12, 17 #16), keyed apart from L4-R1; which number is which size is Y79\'s confirmed reading [housings L2-F1]',
                   'The routes: ' + '; '.join(route_lines(['RT06', 'RT07', 'RT08', 'RT09', 'RT29'])) + ' [routes]',
                   'The horns are fed by the horn relay K17 on F45 through L2-F1 7: no PMU output [D-690, cavities L2-F1 7]',
                   'The two spare conductors ' + mk('L2-F1', 18) + ' and ' + mk('L2-F1', 19) + ' run with the leg to the nose splice, capped and labelled SPARE at both ends [D-692]',
                   'The wiper park contact\'s 47 kΩ baseline is potted into the motor\'s park pigtail (E7\'s bag A3 BASELINE); the 12 kΩ is on the panel\'s board [grounds G13, N42]'],
      done_when='Every L2 cavity is continuous to its own far end and nothing else, isolation is open, ' + mk('L2-F1', 15) + ' reads 47 kΩ to the front star ring with the park contact open, the nose splices are sealed, the branch receptacles are dust-capped, the two spares are capped and labelled, and the leg is bundled but not wrapped.',
      if_not='If CK08 did not match the diagram, stop: the pop-up cavities are redrawn first (raise a note). A splice that fails a tug: cut it out and redo it. A short length: stop and re-measure the route.',
      record='Tick the row.')
step('E21', 'Lay the leg out full-scale', ['The panel\'s L2-F1 receptacle at one end and each device along its run:'] + route_lines(['RT06', 'RT07', 'RT08', 'RT09', 'RT29']), 'Every run measured or marked WAIT', 'No measured route, no cut')
step('E21', 'Cut and label every wire', ['Cut each wire to 1.5 x its run; print and wrap both labels before the next wire is cut:'] + plug_lines('L2-F1'), 'One labelled wire per line, laid along its run')
step('E21', 'Pin the L2-F1 plug', ['L2-F1 is an %s, insert 24-21 (4 #12, 17 #16): socket contacts at each cavity\'s size, pushed in from the wire side until they click; read the moulded number for every one:' % HOU['L2-F1']['leg_side']] + plug_lines('L2-F1') + ['Then sealing plugs in %s and %s (P237), the shell closed, the dust cap (P238) on.' % (mk('L2-F1', 20), mk('L2-F1', 21))], 'Every contact clicked and tugged; two plugs; the code L2-F1 on the shell', 'The #12 and #16 cavities look alike from the wire side: the contact must match the cavity')
step('E21', 'Make the nose splices', 'Sealed crimp splices (P078) at the nose for the shared feeds: L2-F1 1 (low beam) to two 14 AWG branches; L2-F1 2 (high beam) to two; L2-F1 3 (the pop-ups\' WR) to two 12 AWG branches; L2-F1 7 (the horns) to two; L2-F1 11 (park and markers) to four. Each splice under adhesive shrink, staggered.', 'Each splice tugged and sealed')
step('E21', 'End the leg at the pop-up motors', [dev_end('DV11'), 'CK08\'s powered test proved the four terminals before this was pinned.'], 'Each motor\'s plug on its lead; YG capped at the motor; the case strap to the front star')
step('E21', 'End the leg at the headlamps', [dev_end('DV10')], 'Each lamp\'s socket on its lead; B to the front star')
step('E21', 'End the leg at the wiper motor and the washer pump', [dev_end('DV15', 'The 47 kΩ baseline (E7\'s bag) potted into the park contact\'s pigtail to the motor\'s ground.'), dev_end('DV16')], 'Both ends made; LB capped')
step('E21', 'End the leg at the front lamps and the horns', [dev_end('DV12'), dev_end('DV13'), dev_end('DV14')], 'Every lamp and horn end made')
step('E21', 'Fit the branch-end receptacles L2-OAT and L2-RDR', 'L2-OAT (DT04-2P, P130) at the nose ahead of the radiator: cavity 1 the thermistor\'s signal to DP-DCU 10, cavity 2 a plug; L2-RDR (DT04-4P, P129) behind the bumper: 1-3 to DP-DCU 49-51, 4 a plug. Pin contacts, wedgelocks, dust caps (P125, P036).', 'Both receptacles capped')
step('E21', 'Cap the two spares', mk('L2-F1', 18) + ' and ' + mk('L2-F1', 19) + ' end at the nose splice\'s bundle, each sealed under adhesive shrink and labelled SPARE / SPARE with its moulded letter.', 'Two capped, labelled spares')
step('E21', 'Make the ground returns to the front star', ['Every L2 return goes to the front star stud on a ring:'] + gnd_lines('L2'), 'One ring per line, labelled')
step('E21', 'Test: continuity end to end, every cavity', 'Meter on the beeper from each L2-F1 socket (a spare pin in the probe) to its far end, then to one neighbour.', 'Beeps to its own far end only')
step('E21', 'Test: isolation', 'Ohms from each cavity to the front star ring: open, except the returns.', 'Open')
step('E21', 'Test: the park baseline', 'Ohms from ' + mk('L2-F1', 15) + ' to the front star ring with the park contact open.', 'About 47 kΩ')
step('E21', 'Tug, bundle, cap', 'A tug on every contact and splice; cloth tape every 150 mm; dust caps on.', 'Bundled, capped')
step('E21', 'Tick the row')

# ================================================================ E22 L4 rear
brief('E22', goal="Harness leg L4, the rear leg, is cut, labelled, pinned into its HDP20 plug L4-R1, ended at every rear device, its three spare conductors capped and labelled, the door plugs D1 / D2 pinned on the harness side (their runs come from the panel's tails, E20), and tested.",
      where='bench - a board or floor long enough for the full-scale layout', time='a weekend - confirm', tools=LEG_TOOLS,
      parts='P229 P234 P235 P237 P238 P129 P124 P101 P127 P125 P036 P162 P078 P079 P084 P015 P016 P012 P013 P014 P009 P010 P011 P008 P075 P076 P077',
      before=['E21 - leg L2 is built', 'G13 - the cut lengths are derived from the measured routes', 'CK20 read: the hatch and fuel-door solenoid currents', 'CK21 read: the defog grid', 'E9 - the rear ground stud is in the cargo bin', 'Eye protection'],
      know=LOOP + ['L4-R1 is an HDP26-24-21SE plug, insert 24-21 (4 #12, 17 #16), keyed apart from L2-F1 [housings L4-R1]',
                   'The routes: ' + '; '.join(route_lines(['RT15', 'RT16', 'RT17', 'RT18', 'RT21', 'RT23', 'RT24', 'RT25', 'RT19'])) + ' [routes]',
                   'The brake lamps are fed from the pedal switch through L4-R1 6 and the reverse lamps from the gearbox switch through L4-R1 11: no PMU output on either [D-679, D-690]',
                   'The door jamb switches are plain: one wire each, the dome lamp\'s RY, no resistor, no diode [devices DV41, D-686]',
                   'The three spares L4-R1 16, 17, 18 run with the leg: 16 and 17 capped at the rear node, 18 on through the hinge loop into the hatch [D-692]',
                   'The fuel pump is the Walbro 255 in its in-tank hanger; its two terminals are the hanger\'s plate [devices DV34]'],
      done_when='Every L4 cavity is continuous to its own far end and nothing else, isolation is open, each solenoid\'s ground is proved, the three spares are capped and labelled, D1 / D2 are pinned on the harness side with sealing plugs in the door halves, and the leg is bundled but not wrapped.',
      if_not='A solenoid with no continuity to the body: do not add a ground wire on your own - raise a note with the reading. A short length: stop and re-measure the route.',
      record='Tick the row.')
step('E22', 'Lay the leg out full-scale', ['The panel\'s L4-R1 receptacle at one end and each device along its run:'] + route_lines(['RT15', 'RT16', 'RT17', 'RT18', 'RT21', 'RT23', 'RT24', 'RT25']), 'Every run measured or marked WAIT', 'No measured route, no cut')
step('E22', 'Cut and label every wire', ['Cut each wire to 1.5 x its run; both labels on before the next cut:'] + plug_lines('L4-R1'), 'One labelled wire per line')
step('E22', 'Pin the L4-R1 plug', ['L4-R1 is an %s, insert 24-21: socket contacts at each cavity\'s size, read off the moulding:' % HOU['L4-R1']['leg_side']] + plug_lines('L4-R1') + ['Sealing plugs in %s (P237); the dust cap (P238) on.' % ', '.join(mk('L4-R1', n) for n in (3, 4, 13, 19, 20, 21))], 'Every contact clicked and tugged; six plugs; the code L4-R1 on the shell')
step('E22', 'Pin the door plugs D1 and D2 on the harness side', ['The door runs come from the panel\'s tails (E20) and end in DT04-8P receptacles at the A-pillar boots; the door halves (DT06-8S, P101) are pinned here with sealing plugs in every cavity and go on the shelf for the door harness (A12):'] + plug_lines('D1') + plug_lines('D2'), 'Both receptacles pinned and capped; both door plugs full of sealing plugs, bagged')
step('E22', 'End the leg at the tank', [dev_end('DV34'), dev_end('DV36')], 'The pump\'s two leads and the sender\'s two leads made, labelled')
step('E22', 'End the leg at the rear lamps', [dev_end('DV37'), dev_end('DV38'), dev_end('DV33')], 'Every lamp end made; the grid\'s B on a 12 AWG to the rear star')
step('E22', 'End the leg at the hatch, the roof and the quarter', [dev_end('DV48'), dev_end('DV49'), dev_end('DV40'), dev_end('DV39')], 'Each end made; the solenoids\' + leads through the hinge loop and behind the quarter trim')
step('E22', 'Make the jamb switch ends', [dev_end('DV41')], 'One wire per switch, the lamp\'s RY; nothing else')
step('E22', 'End the tunnel run', [dev_end('DV47')], 'The road-speed sensor\'s three leads made (Y82 decides whether the sensor or the ECU\'s stream serves W2)')
step('E22', 'Fit the branch-end receptacles L4-RDR and L4-HRD', 'L4-RDR (DT04-4P) at the rear node and L4-HRD (DT04-4P) in the hatch behind the trim: 1-3 the radar pass-through to DP-DCU 52-54, 4 a plug; pin contacts, wedgelocks, dust caps.', 'Both capped')
step('E22', 'Cap the three spares', mk('L4-R1', 16) + ' and ' + mk('L4-R1', 17) + ' end at the rear node in the cargo bin, ' + mk('L4-R1', 18) + ' in the hatch after the hinge loop, each sealed and labelled SPARE / SPARE with its moulded letter.', 'Three capped, labelled spares')
step('E22', 'Make the ground returns', ['Every L4 return goes to the rear star stud on a ring, except the roof-rail ground:'] + gnd_lines('L4'), 'One ring per line, labelled')
step('E22', 'Test: continuity end to end, every cavity', 'Meter on the beeper from each L4-R1 socket to its far end, then to one neighbour.', 'Beeps to its own far end only')
step('E22', 'Test: isolation', 'Ohms from each cavity to the rear star ring: open, except the returns.', 'Open')
step('E22', 'Test: the solenoids\' grounds', 'Ohms from each solenoid\'s - terminal to the body at its mount (the car, at install) - noted here as the check to make at E27.', 'Near 0 Ω, or a note')
step('E22', 'Tug, bundle, cap', 'A tug on every contact; cloth tape every 150 mm; dust caps on.', 'Bundled, capped')
step('E22', 'Tick the row')

# ================================================================ E24 mount and first power
brief('E24', goal="The distribution panel, the PMU-24 and the EMU Black are fixed under the dash and grounded; the panel is powered for the first time from the Class-T through the 2 AWG feed, through a 5 A guard; the PMU shows in the laptop client with every output disabled and the EMU Black in its client over the glovebox USB; the panel's sleeping-current readings are taken.",
      where='under the dash where Y69 placed the panel; the cargo bin for the fuses and the disconnect; the glovebox for the laptop ports', time='a day - confirm',
      tools=['Camden\'s Windows laptop with ECUMaster\'s PMU client and EMU Black client (D-376)', 'USB-to-CAN interface cable (P138) and the glovebox USB extension (P266)', 'An inline ATC fuse holder with a 5 A blade fuse on two short 16 AWG leads with ring terminals (P073): the first-power guard', 'A wake jumper: the second holder of the pair (P073) with a 3 A fuse (P141), from the guarded bus to L3-COL 9\'s panel end', 'Multimeter: DC volts, ohms, mA range, clip leads (P045)', 'Torque wrench 1/4 in drive (P046)', 'Hydraulic lug crimper (P037) for the 4 AWG and 2 AWG lugs', 'Paint pen (P082)'],
      parts='P073 P141 P045 P261 P064 P079 P059 P082 P066 P266 P138',
      before=['E55 done: the panel proven on the bench', 'E22 done: the legs built', 'The interior is out (S1) and the panel\'s place under the dash is bare; Y69\'s CAD says where it sits', 'Master disconnect OPEN before any lug is touched', 'Rings and watch off; boots on the battery terminals', 'No leg plugged into the panel', 'The fire extinguisher within reach of the driver\'s door'],
      know=['The panel is one plate: the blocks and sockets face the footwell under their cover, the back zone behind; the PMU-24 and the EMU Black sit beside it on their own leads through the glands [boxes DIST, D-674, D-689]',
            'The PMU is powered, configured and proven here in the car, on its real wiring; never on a bench rig. The order keeps a fault small: the 5 A guard in place of the Class-T fuse, then the panel with every block fuse out, then the client with every output disabled, then the fuses back a group at a time, then the 150 A fuse [D-541]',
            'The 2 AWG feed C03 lands on the panel\'s feed stud; the short 2 AWG link C10 goes from the stud to the PMU\'s own stud, 8 in or less [cables C03, C10]',
            'The panel\'s ground bar to the chassis ground point on 4 AWG within 300 mm, bare metal, star washer, torque, wax; PMU pin 25 to the bar on 10 AWG, 6 in or less [N58, N57, D-677]',
            'The PMU wakes on pin 7: with no leg plugged in, a jumper from the guarded bus to L3-COL 9\'s panel end feeds the RUN wake input (N34), K13\'s coil (N71) and the EMU Black\'s ignition signal (N131) at once [N34, N71, N131]',
            'The EMU Black\'s constant comes from F44 and its ignition signal from the key\'s IG wire, so it boots on the jumper too; its USB-C reaches the glovebox on P266 [D-681, D-691]',
            'Water enters from below or not at all: the PMU\'s 39-way and the ECU\'s two plugs face down or sideways; the blocks\' covers on [rules water-ingress]',
            'The sleeping current: the PMU\'s own (R6) and the panel\'s with the ECU on F44 (E19), read here before the dash closes; target 30 mA, accept 50 mA [D-280, LD17]'],
      done_when='The panel, the PMU and the ECU do not move when pushed; the PMU showed in the client through the 5 A guard with every output disabled and the ECU in its client; R6\'s and E19\'s readings are on the pad and E19\'s is 50 mA or less; with the 150 A Class-T back in and the disconnect closed both units still answer; nothing is warm, nothing smells.',
      if_not='The 5 A fuse blows: open the disconnect and find the short at the panel with E55\'s isolation test before another fuse goes in. Never fit the Class-T fuse to find out. The PMU stays dark with the jumper in: 12 V at the PMU stud, then at pin 7 (RC06). The ECU dark: 12 V at F44\'s output and at G18\'s branch. E19 over 50 mA: find the branch before going on.',
      record='Tick E24 in the app. No value on this row: R6 and E19 open when it is ticked and take the two readings. A note with what the wake rail drew (CK12 ii).')
step('E24', 'Open the master disconnect and prove the feed is dead', 'Cargo bin: the disconnect OFF. Under the dash: DC volts between C03\'s taped lug and bare body metal.', '0 V', 'Lithium battery: a dropped tool across a live stud welds')
step('E24', 'Offer the panel up and check reach before fixing it', 'Hold the plate where Y69 placed it: the blocks\' covers come off by hand; every relay and fuse can be reached; the five circulars\' plugs can be pushed on and pulled off; the PMU\'s 39-way and the ECU\'s plugs face down or sideways; 60 mm clear behind every receptacle.', 'Everything reachable and the plugs facing down', 'If a cover or a plug cannot be reached now, it never will be with the dash in')
step('E24', 'Fix the panel, the PMU and the ECU', 'The plate on its fixings (not in the record: note what you used); the PMU-24 and the EMU Black beside it on their own brackets, their leads into the panel\'s glands with slack for a plug to be pulled. No bare aluminium against a live stud.', 'No movement when pushed hard each way')
step('E24', 'Ground the panel', 'The 4 AWG lead (P261) from the ground bar to the chassis ground point: bare metal, star washer, torque, cavity wax. PMU pin 25\'s 10 AWG to the bar, 6 in or less. Meter on continuity from the bar to a bare body bolt somewhere else.', 'The meter beeps')
step('E24', 'Land the 2 AWG feed on the feed stud', 'C03\'s lug onto the panel\'s feed stud with C10\'s lug (the short 2 AWG to the PMU\'s stud); torque both to the figure written at D1 (confirm); red boots; paint-mark.', 'Both lugs tight and booted')
step('E24', 'Fit the 5 A guard in place of the Class-T fuse', 'Cargo bin: the Class-T fuse out; the inline 5 A holder (P073) bridging the Class-T block\'s two terminals on its ring leads. Every block fuse on the panel out; F30 in.', 'A 5 A fuse is the only thing between the battery and the panel')
step('E24', 'Fit the wake jumper', 'The second holder (3 A) from the feed stud to L3-COL 9\'s panel end: RUN wake, K13\'s coil and the ECU\'s ignition signal.', 'Jumper on')
step('E24', 'First power', 'Disconnect ON. Watch, smell, touch: the PMU\'s LEDs, the panel cool.', 'The PMU lights; the 5 A fuse holds; nothing warm', 'A blown 5 A fuse is a short: find it, never fit a bigger fuse to see')
step('E24', 'The PMU in its client', 'Laptop on DP-DIAG through P138: the PMU shows, firmware read, every output disabled (a fresh unit has nothing enabled - check anyway).', 'The client sees the PMU')
step('E24', 'The ECU in its client', 'The laptop on the glovebox USB socket (P266): the EMU Black client connects over USB-C; its CANBUS state read.', 'The ECU boots and answers; CANBUS state BUS OK once the terminator question is settled (CK29)')
step('E24', 'The block fuses back in, a group at a time', 'Block A\'s fuses, then block B\'s, then F39 / F40 / F41, watching the 5 A guard and the mA range on the feed each time.', 'Every fuse in; the guard holds')
step('E24', 'The panel\'s sleeping current - R6 and E19', 'Jumper out; the PMU sleeps (30 s); meter on mA in series with the 5 A guard\'s lead: the whole panel asleep with the ECU on F44 (E19); then the ECU\'s F44 out for the PMU alone (R6).', 'E19 50 mA or less; R6 on the pad')
step('E24', 'The Class-T fuse back in', 'Disconnect OFF; the guard out; the 150 A fuse in, cover on; disconnect ON; both clients again.', 'Both units answer on the real fuse')
step('E24', 'Tick and note')

# ================================================================ E25 configuration
brief('E25', goal="The whole PMU configuration from the record is entered in the client and saved as RevA-01, with every output still disabled and no current limit set.",
      where='in the car: laptop on the passenger side, plugged into DP-DIAG in the glovebox', time='3 to 4 h - confirm',
      tools=['Camden\'s Windows laptop with ECUMaster\'s PMU client (D-376)', 'USB-to-CAN interface cable (P138)', 'The record open on the Mac beside it: rx7.py sql over pins, inputs, ladders, logic, rules, can_messages, can_fields'],
      parts='P138',
      before=['E24 done: the PMU answers over DP-DIAG in the car', 'V-118 done: CK06, CK13 and CK15 answered at the desk', 'F-009 done in this same sitting: what the client can build is known', 'The wake jumper from E24 in: with no leg plugged in it is what keeps the PMU awake', 'No harness leg plugged in'],
      know=['Every configuration saved to the PMU is named Rev<letter>-<two digits>; the first is RevA-01 [rules config-revision]',
            'The outputs, from the pins table: %s; the spares (O7, O11, O19, O20) are named SPARE and left disabled [pins]' % '; '.join('%s %s' % (p['ch'], p['name']) for p in sorted(PINS, key=lambda p: int(p['pin']) if p['pin'].isdigit() else 0) if p['type'] == 'output' and p['state'] == 'LIVE'),
            'The inputs: A1 the turn stalk, A2 the wiper stalk, A3 the wiper park, A4 the clutch pedal switch, A7 the alternator\'s L line (engine_running), A8 the hazard and winks, A15 the light switch, A16 the key; A5 and A6 spare [inputs]',
            'The ladders\' states are entered by name without windows; the windows come from live readings at E26 [D-142, ladders]',
            'The logic rows, one per output: %s [logic]' % '; '.join(l['id'] for l in T('logic')),
            'The rules the logic refers to: flasher, pop-up-cycle, wiper-park, washer, crank, motor-bus, voltage, retry, sleep, health-band, retry-class, ladder-decode [rules]',
            'The frames the PMU sends (0x100-0x130) and reads (the ICU\'s 0x200-0x222, the CU\'s 0x300-0x400, the gauge\'s 0x180 ext, the ECU\'s 0x600-0x607) [can_messages]',
            'The charge warning: above 14.5 V at the battery CHARGE HIGH and a logged flag, a fault above 15.0 V; nothing cut [rules voltage, D-676]',
            'The stuck-on warning: for O2, O3, O5, O12 and O13 a function against o.voltage and o.active that annunciates only [checks CK07]'],
      done_when='RevA-01 is saved in the PMU and on the laptop; every output is named, has its expression and retry setting, and is disabled; no Max Current limit is entered; the client reports no error on any function.',
      if_not='The client refuses a function as written: use the fallback its check names - CK15 for the division, CK13 for timeouts, CK06 for the keep-alive timer - and say which in a note. An expression the record has that the client cannot hold: a note, never a guess.',
      record='Tick E25 in the app. No value. A note for every place the client forced a different form than the record\'s expression.')
step('E25', 'Connect and carry on in F-009\'s project', 'The laptop on DP-DIAG; the project F-009 started, or a new one named RevA-01 in progress.', 'The PMU connected, outputs disabled')
step('E25', 'Set the two buses', 'CAN1 1 Mbps (the laptop port, 120 Ω both ends); CAN2 500 kbps with the PMU\'s software termination ON (the other end is the CU\'s resistor; the ECU\'s is off).', 'Both buses set')
step('E25', 'Name every output and leave it disabled', ['One per pins row, its channel, name and the pin it sits on; the spares named SPARE:'] + ['pin %s · %s · %s%s' % (p['pin'], p['ch'], p['name'], ' · disabled, spare' if p['state'] == 'CAPPED' else '') for p in sorted(PINS, key=lambda p: int(p['pin']) if p['pin'].isdigit() else 0) if p['type'] == 'output'], 'Every output named, none enabled')
step('E25', 'Name the inputs and set their pull-ups', ['From inputs: kind, decode and pull:'] + ['%s · %s · %s · decode %s · pull %s' % (i['id'], i['title'], i['kind'], i['decode'], i['pull']) for i in T('inputs') if i['kind'] != 'output'], 'Every input named; A5 and A6 spare with their pull-ups off')
step('E25', 'Create each ladder\'s states, without windows', ['By name only; the windows come at E26:'] + ['%s: %s' % (inp, ', '.join(r['state'] for r in LAD if r['input'] == inp)) for inp in ('A1', 'A2', 'A3', 'A4', 'A8', 'A15', 'A16')], 'Every state exists')
step('E25', 'Enter the fault rules', 'From inputs.fault_rule: short below 50, open above 990 on the ground-type ladders; 0 = disconnected and the supply-dead rule on A15 / A16 (rules ladder-decode); A7: the L line dead with engine_running expected is a logged charge fault.', 'Each input has its fault rule')
step('E25', 'Build the conductance decode for A15 and A16', 'As rules ladder-decode: g = (0.110 x v - 0.050) / (V - v), the boundaries 0.015, 0.055, 0.150 and 0.340 on A15; or the 2-D table, or fixed windows, as V-118\'s CK15 answered.', 'Both decodes built in the form the client takes')
step('E25', 'Enter the logic, one output at a time', ['From logic, each row\'s expression, inrush window and retry class:'] + ['%s: %s · inrush %s · %s' % (l['id'], short(l['expression'], 200), l['inrush'], l['retry_class']) for l in T('logic')], 'Every expression entered; the client reports no error')
step('E25', 'Enter the voltage rules and the charge warning', 'rules voltage: warn below 12.0 V; shed COMFORT, ACCESSORY and DEFOG after about 10 s below 11.5 V, never in START, restore above 12.0 V; ACCESSORY never shed while ignition_on and engine_running; CHARGE HIGH above 14.5 V at the battery for about 2 s, cleared 0.3 V lower (logged, nothing cut); fault above 15.0 V after the same 2 s (Y89).', 'The rules entered')
step('E25', 'Set each output\'s retry behaviour', 'From rules retry-class: lamp 3 at 5 s then latch and annunciate; motor 5 at 15 s no latch; critical 1 at 2 s then off until the key leaves RUN; guarded 1 then off and flag (O1); none.', 'Each output on its class')
step('E25', 'Build the four frames the PMU sends on CAN2', 'From can_messages and can_fields: 0x100 at 20 Hz, 0x110 at 10 Hz, 0x120 and 0x130 at 5 Hz, byte by byte as the fields say (0x100/1 the wake source bits, 0x100/2 the global fault with b2 the charge warning, 0x100/6 the input faults).', 'Four frames built in the client\'s CANbus Export')
step('E25', 'Enter the frames the PMU reads on CAN2', 'The ICU\'s 0x200, 0x210, 0x218, 0x220, 0x221; the CU\'s 0x300, 0x310, 0x320, 0x400; the gauge\'s 0x180 extended; the ECU\'s 0x600-0x607, with the timeouts can_messages gives (CK13\'s answer decides fractions). Telemetry only, except the ECU\'s coolant-fan state for FAN_RLY (fail-on on timeout).', 'Every received frame entered')
step('E25', 'Add the stuck-on warning for the five safety outputs', 'For O2, O3, O5, O12 and O13: a function that raises a flag when o.voltage reads battery volts with o.active = 0 (CK07); it annunciates only.', 'Five warnings')
step('E25', 'Save as RevA-01 and check nothing is enabled', 'Save in the PMU and on the laptop as RevA-01; walk the output list once: every one disabled, no Max Current set.', 'RevA-01 saved; nothing enabled')

# ================================================================ E26 plug in L3
brief('E26', goal="The dash leg L3 is plugged in - the column switches, the pedals, the key and the dash lamps on their bundles - and every switch position that W1 carries lands in its own decode window; the DU's and the CU's plugs stay blanked (W2, W3); the enable-at limits and inrush settings are entered; still no output is enabled.",
      where='the distribution panel, the steering column, the pedal box and the glovebox', time='half a day - confirm',
      tools=['Camden\'s Windows laptop with ECUMaster\'s PMU client (D-376)', 'USB-to-CAN interface cable (P138)', 'Multimeter: DC volts, ohms (P045)', 'Fuse puller'],
      parts='P138 P141',
      before=['E25 done: RevA-01 saved', 'E24\'s wake jumper still in until the key is wired', 'R6 and E19 entered: the panel\'s sleeping current passed', 'V-114\'s column checks done (CK10, CK17, CK18) and the plugs of the column switches seen', 'The factory harness out whole (E30) and boxed: the column switches\' plugs cut from it with 150 mm of lead (D-537)', 'Master disconnect OPEN while a bundle end is joined'],
      know=['L3 has no plug at the panel: its bundles were started at E54 and ended at E20; this row joins the switches and lamps and reads the inputs [housings L3-COL, D-600]',
            'The key ladder A16 and the light switch A15 are 12 V-type ladders read on conductance against the measured supply; the stalks A1 / A2, the wiper park A3, the clutch switch A4 and the hazard / winks A8 are ground-type ladders with their 47 kΩ baselines [rules ladder-decode, inputs]',
            'In W1 the CUR is not fitted, so A8 reads only its baseline (IDLE); the hazard and the winks are read at W3 [D-647, housings DP-CUR]',
            'The wiper park A3 is read at E28 with the wiper motor (L2 is W2) [cavities L2-F1 15]',
            'A dead switch feed must read as a FAULT: pull F3 with the key at ACC, and F24 with the lights at PARK, and read both [D-410, rules ladder-decode]',
            'The enable-at limits are pins.enable_a, one per output; inrush pins.inrush_x and inrush_ms [pins]',
            'The DU\'s and the CU\'s plugs stay blanked until their waves; the seats\' and doors\' receptacles capped [D-643]'],
      done_when='Every position of the key, the light switch, the dimmer, pass, the turn stalk, the wiper stalk, wash and the clutch pedal shows its own named state in the client with no overlap and no FAULT; A8 reads IDLE; pulling F3 and F24 each gives a FAULT; the enable-at and inrush settings are entered; a new revision is saved; nothing is enabled.',
      if_not='A reading between two windows, or two positions reading the same: a wiring fault at that switch - a resistor on the wrong contact or a missing ground. Unplug the switch, measure ohms from the bundle\'s panel end to the column ground in each position, compare with the ladders table.',
      record='Tick E26 in the app. No value. The readings live in the configuration; save it as a new revision and note the revision name.')
step('E26', 'Open the disconnect and join the column switches', 'Each switch\'s plug (cut from the boxed harness, or the new switch\'s) onto its L3-COL end as E20 left it: the ignition switch, the light switch, the turn stalk, the wiper stalk, the horn pad; sealed butt splices, staggered, sleeved.', 'Every column switch on the new leg')
step('E26', 'Join the pedals and the glovebox', 'The brake pedal switch (P085) on L3-COL 5 / 6; the clutch pedal switch on L3-COL 14 with its baseline; the parking-brake switch on L3-COL 13; DP-DIAG\'s plug in the glovebox with the USB socket beside it.', 'Three switches on; the glovebox ports in')
step('E26', 'Take the wake jumper out and close the disconnect', 'The jumper off L3-COL 9; disconnect ON; key to RUN: the PMU wakes on the key\'s own RUN wire and the ECU boots on it.', 'Both units alive on the key alone')
step('E26', 'Read the key: OFF first, then every position', 'In the client, A16 raw and the decode: OFF (bias only), ACC, RUN, START (the clutch down and the engine not connected: O21 is disabled). Refit k2 so OFF reads g = 0 (rules ladder-decode).', 'Four distinct readings; the decode names each')
step('E26', 'Read the light switch', 'A15: OFF, PARK, HEAD LOW, HEAD HIGH, and the stalk pulled to PASS in each.', 'Five distinct states; PASS the superstate')
step('E26', 'Prove a dead feed reads as a fault', 'Pull F3 with the key at ACC: A16 reads FAULT, not OFF. Pull F24 with the lights at PARK: A15 reads FAULT. Refit both.', 'FAULT both times')
step('E26', 'Read the turn stalk and the wiper stalk', 'A1: LEFT, OFF, RIGHT. A2: OFF, INT, LOW, HIGH, and WASH held.', 'Every state distinct')
step('E26', 'Read the clutch pedal', 'A4: pedal up (IDLE, the baseline), pedal down (CRANK_OK).', 'Two states')
step('E26', 'Read A8 at rest', 'With no CUR fitted A8 reads its baseline: IDLE. The hazard and the winks are W3\'s reading.', 'IDLE')
step('E26', 'Enter the windows and check for overlap', 'Each ladder\'s live readings into its states with inputs.window as the half-width (upward on A3; conductance boundaries on A15 / A16).', 'No two windows overlap')
step('E26', 'Enter the enable-at limits and the inrush settings', ['From pins, per output:'] + ['%s %s · enable %s A · inrush %sx for %s ms' % (p['ch'], p['name'], p['enable_a'], p['inrush_x'], p['inrush_ms']) for p in sorted(PINS, key=lambda p: int(p['pin']) if p['pin'].isdigit() else 0) if p['type'] == 'output' and p['enable_a']], 'Every live output has its limit and its inrush; nothing enabled')
step('E26', 'Save a new revision, leave everything disabled', 'RevA-02 in the PMU and on the laptop.', 'Saved')

# ================================================================ E27 L4 and the engine leg in
brief('E27', goal="The rear leg L4 and the doors' runs are routed, clipped, grommeted and plugged into the panel, every far end capped and labelled; the engine project's BP leg is plugged into L1-E1, L1-E2 and L1-E3; the fuel pump, its relay and key-on are connected and proven; nothing else is connected (W1 is headless, off the road).",
      where='the tunnel, the cargo area, the doors\' A-pillar boots, the firewall and the engine bay; the distribution panel', time='a weekend - confirm',
      tools=['Camden\'s Windows laptop on DP-DIAG and on the glovebox USB', 'Multimeter (P045)', 'Jack stands and wheel chocks', 'Grommet kit, P-clips, cloth tape (P081, P080)', 'Neutral-cure RTV (P213)', 'Torque wrench (P046)'],
      parts='P081 P080 P213 P004 P079 P059 P082 P078 P075',
      before=['E26 done: L3 in and its inputs read', 'E30 done: the factory harness out whole', 'The engine project\'s CP53 and CP09: the BP leg through the firewall grommet and its dash ends pinned; its bay ends on their devices (IN03)', 'Master disconnect OPEN for all routing and for anything at the starter stud', 'Jack stands under the car and wheels chocked before going underneath', 'No sparks near the tank; extinguisher within reach', 'The car does not start during this row: E12 is the first start'],
      know=['L4-R1 plugs into the panel\'s L4-R1 receptacle: 21 cavities, keyed apart from L2-F1; the doors\' runs come from the panel\'s tails and end in D1 / D2 at the A-pillar boots, capped [housings L4-R1, D1, D2]',
            'The tunnel carries the L4 bundle beside C03, C04 and C11; the hinge loop is a flex point [routes RT15, RT18]',
            'The engine leg is the engine project\'s: it plugs into L1-E1 (24-29), L1-E2 and L1-E3 (24-31, keyed apart); K9\'s coil wire L1-E1 5 lands on K9\'s socket terminal 86 at the bay junction, and the ECU\'s three power grounds L1-E1 14-16 on the ground post [housings L1-E1, L1-E2, L1-E3, N133, 01-engine HO14]',
            'W1 connects the fuel pump, the engine leg and key-on, nothing else: every other far end stays capped and labelled [D-647, D-648]',
            'The fuel pump: O5 feeds K13\'s 30 on with IGNITION; the ECU\'s AUX fuel-pump output grounds K13\'s coil; the key\'s IG feeds its 86 [logic FUEL_PUMP, relays K13, D-683]',
            'A7 reads the alternator\'s L line: engine_running [inputs A7, D-683]',
            'Every run P-clipped at most every 300 mm and within 75 mm of every connector and grommet; every grommet sealed with neutral-cure RTV [rules harness-support]'],
      done_when='L4-R1 and the door runs are clipped, grommeted, capped at every far end but the pump\'s and plugged into the panel; the BP leg is latched in all three circulars and K9 is in with its 86 wired; with the key in RUN the pump primes on the ECU\'s command and stops; O5 and O12 / O13 are enabled with their limits; a new revision is saved; everything else stays disabled.',
      if_not='A leg that will not reach: do not stretch or re-splice it - note the shortfall in the app; the cut length was 1.5 times the measured route. The pump does not prime: 12 V at K13 30 with the key in RUN (O5 enabled)? the ECU\'s AUX output grounding 85 (its client shows the fuel pump state)? the key on 86?',
      record='Tick E27 in the app. No value. Note the revision name.')
step('E27', 'Open the disconnect and lay L4 along the car', 'From the panel down the tunnel side to the cargo bin, then along the quarters, through the hinge loop and under the floor to the tank, as routes RT15-RT18, RT21, RT23-RT25 say.', 'The leg lies on its route, no twist')
step('E27', 'Route the door runs', 'From the panel\'s tails under the dash to each A-pillar boot (RT19); D1 / D2 fixed at the boots, capped.', 'Both door receptacles capped at their boots')
step('E27', 'Clip, grommet and tape', 'P-clips every 300 mm and within 75 mm of each connector and grommet; every grommet sealed with RTV; cloth tape over the runs that lie on metal.', 'Nothing moves; nothing on an edge')
step('E27', 'Land the rear grounds', 'Every L4 return ring on the rear star stud (E22\'s list); the grid\'s 12 AWG; torque, wax.', 'All on, torqued')
step('E27', 'Plug L4-R1 into the panel', 'The HDP20 plug onto its receptacle until it latches; the key engages one way only.', 'Latched')
step('E27', 'The BP leg into the three circulars', 'The engine project\'s leg (CP09): L1-E1, L1-E2 and L1-E3 onto their receptacles, each keyed apart; K9 (P004) into its socket at the bay junction with L1-E1 5\'s wire on terminal 86; the ECU\'s three grounds (L1-E1 14-16) on the ground post with the bay junction\'s lugs.', 'Three plugs latched; K9 in; the grounds torqued')
step('E27', 'Connect the fuel pump and the sender', 'At the tank: the Walbro\'s + from L4-R1 2 and its own 12 AWG return to the rear star; the sender\'s two leads to DP-ICU 9\'s run and the rear star. Every other L4 far end stays capped.', 'The pump and the sender joined')
step('E27', 'Close the disconnect; enable O5, O12 and O13 with their limits', 'In the client: O5 FUEL_PUMP (its enable 25 A, the soft fuse re-set from the Walbro\'s measured draw after the first run), O12 IGNITION and O13 BP_ECU enabled with pins.enable_a; nothing else.', 'Three outputs enabled')
step('E27', 'Key to RUN: the prime', 'The PMU wakes, the ECU boots, the ECU\'s fuel-pump output grounds K13 for its prime: the pump runs a few seconds and stops; the ECU client shows the fuel pump state.', 'A prime, then silence')
step('E27', 'Key OFF: the pump cannot run', 'With the key OFF, K13\'s 86 is dead: the ECU cannot run the pump; prove it in its client (force the output: nothing runs).', 'Silence with the key off')
step('E27', 'Save a new revision', 'RevA-03.', 'Saved')
step('E27', 'Tick and note')

# ================================================================ E28 W2 migration
def mig_steps():
    for m in MIG:
        step('E28', '%s - %s' % (m['id'], short(m['circuit'], 90)), 'Channel: %s. Open the disconnect; join the device\'s plug (cut from the boxed harness with 150 mm of lead, or its new one) to the leg\'s end as the device rows say; close the disconnect; enable the channel with its limit from pins.enable_a; work it from its switch; read the current in the client and the voltage at the device under load; enter them in migration.measured_a, drop_v and return_v. %s' % (m['ch'], short(m['circuit'], 300)), 'The circuit works from its switch; the current is near its loads row\'s design figure; drop 0.5 V or under, return 0.3 V or under', 'A circuit that does not come up: stop there - the fault is in what you just joined')
brief('E28', goal="Every road circuit in the migration table is connected on the new harness, one at a time and each proven alone, in the table's order: the lamps, the hardwired brake, horn and reverse circuits, the turns, the wipers and the washer, the pop-ups, the illumination, the display's own senders and the wideband - the car becomes road-legal on the new wiring (W2).",
      where='the whole car, one device at a time; the laptop stays on DP-DIAG in the glovebox', time='two to three full days in one stretch - confirm',
      tools=['Camden\'s Windows laptop with the PMU client (D-376)', 'USB-to-CAN interface cable (P138)', 'Multimeter: DC volts, with clip leads (P045)', 'Long meter lead (P208)', 'Ratchet crimper for sealed butt splices (P171), heat gun (P042)', 'Fuse puller'],
      parts='P078 P079 P141 P113 P076 P075 P138',
      before=['E27 done: the car ran at E12 on the new wiring', 'E21 done: the front leg built and, in this row, routed and plugged in first', 'F3 done before MG22: the display proven on the bench', 'Enable-at limits and inrush settings entered (E26)', 'Master disconnect OPEN each time a splice or terminal is made; closed to test', 'Wheels chocked, car on its wheels or on stands. Hands clear of the pop-ups when O1 is enabled'],
      know=['The order is the migration table\'s seq: least to most consequential [migration, D-023]',
            'A device that keeps its factory plug gets it cut from the boxed harness with 150 mm of lead and joined with a sealed butt splice, staggered and sleeved; a new part takes its new mating connector [rules device-end, D-537, D-543]',
            'Each circuit\'s current is read live in the client and entered in migration.measured_a; it seeds loads.measured_a and the baseline at CK01 [migration measured_a, checks CK01]',
            'The brake lamps (F43 through the pedal switch), the horn (K17 on F45) and the reverse lamps (F46 through the gearbox switch) have no PMU channel: their fuse is the test [D-679, D-690]',
            'The illumination bus is the O6 tap: the dash lamps\' return through the CU\'s dimmer stage is W3\'s; until then their B goes to the ground bar direct and they run at full [D-687, N22]',
            'The pop-ups: both motors in one session (MG15 / MG16), the window term gone; O1\'s current threshold is entered at commissioning from CK08\'s reading [rules pop-up-cycle, checks CK16]',
            'The display\'s senders: the fuel level and the road speed direct, the charge line and the brake warning; rpm, water and oil pressure arrive from the ECU\'s stream [migration MG22, D-683]',
            'A soft fuse is set only from current measured live; the deliberate trip test is a required step [D-025, D-143]'],
      done_when='Every migration row is done and each works on its own; every factory end is labelled MIGRATED with its date; the measured currents and drops are entered; CK16 is logged; a new revision is saved.',
      if_not='A circuit does not come up: stop there - the fault is in what you just moved. Read that output\'s status in the client: 3 means a shorted wire - find it, do not raise the limit; 2 means an open load or a dead bulb. A hardwired circuit dead: its fuse first, then the switch.',
      record='Tick E28 in the app. The per-circuit currents and voltages go in the migration rows; CK16\'s log in a note.')
step('E28', 'Route and plug in the front leg L2 first', 'The front leg (E21) along RT06-RT09 and RT29: cowl grommet, inner wing, radiator support; clipped, grommeted, taped; its grounds on the front star; L2-F1 plugged into the panel and latched.', 'L2 in and latched; every far end still unjoined')
step('E28', 'Learn the loop on paper before the first circuit', 'Open the disconnect; join the device; close; enable the channel with its limit; work it; read the current and the voltages; enter them; label the factory end MIGRATED and the date.', 'The loop understood')
mig_steps()
step('E28', 'The deliberate soft-fuse trip', 'On one lamp channel (O6): set its Max Current just under its measured figure, switch on, see it trip and retry as its class says, then put the limit back.', 'The trip seen and understood (D-143)')
step('E28', 'Save a new revision', 'RevA-04.', 'Saved')

# ================================================================ E29 function check
brief('E29', goal="Every circuit has been worked in one pass - key out, ACC, RUN and engine running - on the new harness alone, the limp-home procedure has been proven once, the configuration is saved as a new revision, and the whole car draws 50 mA or less asleep.",
      where='the whole car, in the garage with the door open; the distribution panel for the limp-home test; the cargo bin for the sleep reading', time='half a day, plus an hour\'s wait for the sleep reading - confirm',
      tools=['The laptop on DP-DIAG and on the glovebox USB', 'Multimeter with a mA range (P045)', 'The limp-home kit (P139)', 'Wheel chocks'],
      parts='P139 P138',
      before=['E28 done: every migration row moved', 'Wheels chocked; the car is not driven (the interior is out until E35)', 'Garage door open whenever the engine runs; belt and fan clear', 'For the limp-home test: engine stopped first, then master disconnect OPEN before the PMU\'s connector is touched'],
      know=['Key out: the brake lamps (hardwired), the horn (hardwired), the courtesy and interior lamps on their fuses, and the car going back to sleep after 30 s [D-679, D-690, rules sleep]',
            'ACC: the head unit, the wipers and the washer (A16 >= ACC) [logic ACCESSORY, WIPE_LOW]',
            'RUN: the pump\'s prime on the ECU, the lamps, the turns (A16 >= RUN), the reverse lamps (an O12 branch), the defog from the CU\'s key (W3) [logic, D-538]',
            'Crank: only with the clutch down - A4 == CRANK_OK [rules crank]',
            'Engine running: ACCESSORY never shed; the charge warning silent under 14.5 V [rules voltage]',
            'The limp-home: four jumpers from the kit - the O12 splice, the O13 conductor, K13 30 and K9 86 - with the PMU\'s 39-way unplugged; the ECU alive on F44 and the key; the brake lamps, horn and reverse work with the PMU dead [recovery RC07, RC09]',
            'The whole-car sleeping current, one hour after key-off: 50 mA or under [checks CK02]'],
      done_when='Every function in the steps works first time in its key state and nothing works in a state where it should not; the engine starts and runs on the limp-home jumpers and everything is restored after; the new revision is saved in the PMU, on the laptop and on the copy for the car; one hour after key-off the clamp meter reads 50 mA or less.',
      if_not='A function fails: it is that circuit\'s migration row again - status in the client, then the ladder state, then the voltage at the device. Limp-home does not start the engine: the procedure is wrong, and now is when you find out (CK11).',
      record='Tick E29 in the app. The sleep reading in mA and the limp-home time in minutes in a note.')
step('E29', 'Key out: brake, horn, the lamps on their own fuses', 'Press the brake: the stop lamps light at once. Press the horn pad: the horns sound at once. The interior lamp on its switch, the courtesy lamps on their lids. The car asleep: nothing else.', 'All four as they should, the PMU asleep')
step('E29', 'Key out: confirm it goes back to sleep', 'Turn the key to ACC and back to OFF; 30 s later the PMU\'s LEDs go out.', 'Asleep in 30 s')
step('E29', 'ACC', 'The head unit comes up (if fitted); the wipers run on the stalk; the washer on WASH; the turns do nothing.', 'As it says')
step('E29', 'RUN, engine off: the prime, the lamps, the turns, reverse', 'The pump primes once and stops; park, head, high, pass, dim; left, right, hazard (W3); reverse lamps with the lever in reverse; the pop-ups up with the lights and down with them off; a wink each side.', 'Every function as it should')
step('E29', 'Crank interlock', 'Key to START with the clutch up: nothing. Clutch down: it cranks.', 'Only with the clutch down')
step('E29', 'Engine running: one more pass', 'With it idling: every lamp, the wipers, the horn; the PMU shows no CHARGE HIGH; switch the lights on and off and watch the voltage.', 'All good; under 14.5 V')
step('E29', 'Prove the limp-home procedure once', 'Engine off, disconnect OPEN, the PMU\'s 39-way unplugged; the kit\'s jumpers as RC07 says; disconnect ON; clutch down, the start jumper: it starts and runs; the key stops it. Time it.', 'It runs on the jumpers; the time on the pad')
step('E29', 'Restore everything and re-check', 'Jumpers out, the 39-way back on, every fuse checked; key to RUN: everything as before.', 'Restored')
step('E29', 'Save the configuration as a new revision', 'RevA-05 in the PMU, on the laptop and on the copy that lives in the glovebox with the USB-to-CAN cable.', 'Three copies, one name')
step('E29', 'Take the whole-car sleeping current, one hour after key-off', 'Clamp meter on the battery negative, or the meter in series at the disconnect; everything shut; an hour later read it.', '50 mA or under')

# ================================================================ E36 releases
brief('E36', goal="The hatch and the fuel door each open from their key on the CUR: relays K3 and K4 are in their blocks, fuse F33 is in, both solenoids are on the new harness with a proven ground, and each solenoid's current has been read.",
      where='the distribution panel (K3, K4, F33); the hatch latch; behind the driver-side rear quarter trim (the fuel-door solenoid)', time='2 to 3 h - confirm',
      tools=['Multimeter with a 10 A range (P045)', 'Ratchet crimper for sealed butt splices (P171), heat gun (P042)', 'Fuse puller'],
      parts='P003 P141 P078 P079 P165',
      before=['E22 done: the rear leg built, with L4-R1 7 and L4-R1 8 run to the two solenoids', 'A11 done: the release design, including the hatch latch switch', 'The CU and the CUR plugged in (W3) and O10 live', 'Master disconnect OPEN while relays, the fuse and the solenoid ends are fitted'],
      know=['K3 (block A) and K4 (block B) are micro relays: 86 and 30 from F33 (10 A, an O10 branch), 85 grounded by the CU\'s select transistor (DP-DCU 24 / 25), 87 to L4-R1 7 / 8 [relays K3, K4, fuses F33, D-465]',
            'The CU refuses a release unless the car is stopped and drops the select after 1.5 s; with the key off, the key reading OFF counts as stopped [D-465, D-484]',
            'The solenoids\' current is CK20\'s reading and may change F33\'s rating [checks CK20]',
            'The hatch latch switch is broken (K-016) and replaced with A11\'s part (P165) [00-CAR K-016, parts P165]'],
      done_when='Pressing the hatch key opens the hatch and pressing the fuel-door key opens the fuel door, key at ACC and with the key out; neither opens by itself when the key is turned on; each solenoid\'s current is known; F33 is still intact after ten releases of each.',
      if_not='A solenoid does not pull: 12 V at its + during the press? If yes, its ground or the solenoid itself; if no, listen for the relay - a click with no voltage is F33 or the 87 wire, no click is the select line or the CU.',
      record='Tick E36 in the app. The two solenoid currents in amps go in a note: they are CK20\'s reading and may change F33.')
step('E36', 'Open the disconnect and check K3 and K4', 'K3 in block A and K4 in block B (fitted at E55); F33 out for now.', 'Both relays in, F33 out')
step('E36', 'Join the hatch solenoid', 'L4-R1 7\'s end to the solenoid\'s + (its factory plug cut from the boxed harness, D-537); its - stays on its factory ground at the latch.', 'Joined')
step('E36', 'Prove the hatch solenoid\'s ground', 'Ohms from the solenoid\'s - terminal to bare body metal.', 'Near 0 Ω', 'No continuity: raise a note, do not add a ground on your own')
step('E36', 'Join the fuel-door solenoid and prove its ground', 'L4-R1 8\'s end to its +; ohms from its - to the body.', 'Joined; near 0 Ω')
step('E36', 'Read each solenoid\'s current', 'Meter on the 10 A range in series with the + lead, 12 V for half a second from the panel\'s feed through a 10 A fused jumper (P139).', 'Two figures on the pad (CK20)')
step('E36', 'Fit the hatch latch switch', 'The replacement (P165) in the latch, its two wires to the hatch\'s run as A11 drew.', 'Fitted')
step('E36', 'Fit F33 and close the disconnect', 'F33 10 A into block B; disconnect ON.', 'Live')
step('E36', 'Release the hatch and the fuel door from their keys', 'Key at ACC: the hatch key on the CUR, then the fuel-door key.', 'Each opens')
step('E36', 'Try both with the key out', 'Key out, the car asleep: a release key wakes the CU, the PMU wakes, the release goes through (D-484).', 'Each opens')
step('E36', 'Ten releases each, then check F33', 'Ten of each; F33 whole.', 'F33 intact')

# ================================================================ E41 audio
brief('E41', goal="All the audio wiring is in the car and capped: the amplifier's 4 AWG feed and return at the bin box, the pre-amp cable from the head unit to the upmix board (balanced in), the remote and the microphone lead, and the speaker cables from the amplifier dock's plug L4-AMP to eight capped Deutsch receptacles.",
      where='the passenger-side cargo bin and the bin box, both sills and the tunnel side under the carpet line, both kick panels, both A-pillar bases, the console, both rear quarters, the driver-side cargo bin, and behind the head unit', time='one day - confirm',
      tools=['Hydraulic lug crimper for the 4 AWG (P037)', 'Deutsch crimper (P038)', 'Heat gun (P042)', 'Multimeter (P045)', 'Torque wrench (P046)'],
      parts='P167 P168 P231 P234 P235 P237 P123 P130 P124 P129 P125 P036 P188 P066 P080 P081 P075 P002',
      before=['E22 done: the rear leg and the rear star stud in', 'A17 done: the audio wiring designed', 'Carpet, sill trim, kick panels, console and cargo trim still out', 'Master disconnect OPEN for the whole row: the amplifier feed starts at the disconnect\'s output stud in the bin box'],
      know=['The amplifier is fed from the disconnect\'s output stud through F34, the second fuse of the 2151 block in the bin box, on 4 AWG (C13); its return C14 to the bin box\'s negative bus, never the body; F34\'s rating waits on the amplifier\'s pick [backbone B8, fuses F34, cables C13, C14]',
            'The amplifier dock carries one HDP20 24-29 plug, L4-AMP: the subs on #12, every other speaker, the head unit\'s line-level pair with its drain and the remote on #16 [housings L4-AMP]',
            'The upmix board takes the head unit\'s pre-amp pair on balanced inputs or an isolation transformer, so the dash-to-rear ground difference never reaches the speakers [luxury D-700]',
            'Each speaker position ends in a capped DT receptacle: L3-SPF-L, L3-SPF-R, L3-TW-L, L3-TW-R, L3-CTR (2-way), L4-SPR-L, L4-SPR-R (2-way), L4-SUB (4-way) [housings]',
            'The pre-amp multicore and the microphone lead run along the passenger sill apart from the L4 bundle (RT30); the sub pairs across the cargo floor (RT31); the speaker cables along both sills and the tunnel side (RT32) [routes RT30, RT31, RT32]'],
      done_when='In the bin box: F34\'s position empty, C13 and C14 lugged, booted and labelled; at the dock\'s place: L4-AMP\'s plug pinned, its cables coiled and labelled; at the far ends: eight capped receptacles, each pair reading through on its own two cavities and to nothing else; the pre-amp, remote and microphone leads coiled and labelled behind the head unit.',
      if_not='A speaker pair reads to the body or to another pair: a pinched cable under a sill edge - find it before the carpet covers it. The 4 AWG return will not reach the bus: do not land it on a body bolt - re-run it.',
      record='Tick E41 in the app. No value.')
step('E41', 'Open the disconnect and check it is dead at the output stud', 'DC volts at the disconnect\'s output stud in the bin box: 0 V.', '0 V')
step('E41', 'Make C13 and C14', 'C13: the 2151 block\'s second fuse position (F34, empty) to the dock\'s + lead, 4 AWG RED (P167), lugs, boot; C14: the dock\'s - lead to the bin box\'s negative bus, 4 AWG BLACK. Both labelled; F38\'s holder (P002) tapped off C13 for the upmix board.', 'Both made and bolted; F34 empty')
step('E41', 'Pin the dock\'s plug L4-AMP', ['L4-AMP is an %s on the dock; its cables by cavity:' % HOU['L4-AMP']['leg_side']] + plug_lines('L4-AMP'), 'Every cavity pinned; the spares plugged; the dust cap on')
step('E41', 'Run the pre-amp cable, the remote and the microphone lead', 'The multicore (P168) from behind the head unit along the passenger sill (RT30) to the dock, its drain grounded at the upmix board only; the remote lead with it; the microphone lead from the A-pillar.', 'Three leads coiled and labelled at each end')
step('E41', 'Run the speaker pairs', 'From L4-AMP\'s cavities along RT32 to the kick panels, the A-pillar bases and the console; along RT31 to the driver-side bin for the subs; along the quarters for the surrounds; each pair twisted, clipped, away from the L4 bundle.', 'Eight pairs in place')
step('E41', 'Pin and cap the receptacles', 'Seven DT04-2P (P130) and one DT04-4P (P129): pin contacts, wedgelocks, dust caps (P125, P036), a clip at each.', 'Eight capped receptacles')
step('E41', 'Test every pair', 'Ohms from each L4-AMP cavity to its receptacle cavity: continuous; to the body and to every other cavity: open.', 'Each pair on its own')
step('E41', 'Coil, label and tidy the bin end', 'Everything at the dock\'s place coiled and labelled until the amplifier is picked (luxury X-012).', 'Tidy')
step('E41', 'Close the disconnect and check nothing changed', 'Disconnect ON; the car as before.', 'As before')
