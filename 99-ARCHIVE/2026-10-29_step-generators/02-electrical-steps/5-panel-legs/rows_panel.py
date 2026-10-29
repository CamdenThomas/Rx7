from lib5 import *

PANEL_TOOLS = ['Soldering iron and solder (P044)', 'Multimeter: ohms, continuity beeper, DC volts (P045)', 'Wire strippers 10-22 AWG, flush cutters, needle-nose (P043)',
               'Heat gun (P042)', 'Label printer with flexible-ID tape (P041)', 'Paint pen and cavity wax (P082)', 'Magnifier (P218)']
DIST = BOXES['DIST']

# ------------------------------------------------------------------ E6 labels
brief('E6', goal='The label printer is set up, one test label has survived wrap, shrink and tug, and a printed label exists for every fuse and relay position of the distribution panel.',
      where='bench', time='1.5 h - confirm', tools=['Label printer, Brother PT-D220 (P041)', 'Heat gun (P042)', 'Scissors'], parts='P041 P075 P076 P008',
      before=['E5 is done'],
      know=['Every wire is labelled at both ends with printed laminated tape, never tape-and-marker, the moment it is cut; a capped far end reads <cavity> / CAPPED; the spare conductors read SPARE / SPARE with their cavity number [rules label-format]',
            'The panel labels go beside each position on the blocks\' covers and the sockets, from relays.label and fuses.label [rules label-format]',
            'The distribution panel has %d fuse positions and %d relay positions, in two Bussmann RTMR blocks, three single sockets and the big-fuse bank [boxes DIST, D-689]' % (len([f for f in FUS if f.get('box') == 'DIST']), len([r for r in REL if r.get('box') == 'DIST']))],
      done_when='A TEST / L0-X0 label wrapped on a 16 AWG offcut, under clear shrink, that stays put when tugged; and one printed label for each relay and each fuse position, kept in order on a card.',
      if_not='A label that slides or unwraps after shrinking: wrap it tighter with more overlap and rub it down before the shrink. Tape that is not TZe-FX231 (the flexible one) lifts off round wire: do not use it.',
      record='Tick the row.')
step('E6', 'Load the tape', 'Brother PT-D220 (P041) with a TZe-FX231 cassette (P075): 12 mm black on white, the flexible-ID tape. Set the font to its smallest clear size and the cut to half-cut if the printer offers it.', 'The printer feeds and cuts a blank cleanly')
step('E6', 'Print the test label', 'Type TEST / L0-X0 and print it; print a second copy.', 'Two labels')
step('E6', 'Wrap it on a 16 AWG offcut', 'A 150 mm offcut of 16 AWG BLACK (P008). Wrap the label about 45 mm from one end, text outward, the overlap on itself, and rub it down hard with a thumbnail.', 'The label lies flat with no lifted corner')
step('E6', 'Shrink clear tube over it', 'A 60 mm piece of clear 3/16 in 2:1 heat-shrink (P076) over the label; heat gun on low, turning the wire until it is tight.', 'The label reads through the clear shrink')
step('E6', 'Tug it', 'Pull the shrink and the label along the wire as hard as a loom pull would; twist it.', 'Nothing moves', 'If it moves, the wrap was loose: more overlap, rub it down harder, shrink again')
step('E6', 'Print the relay labels', ['One label per relay position, its id and label as the relays table has them:'] + [relay_line(r) for r in sorted([r for r in REL if r.get('box') == 'DIST'], key=lambda r: int(re.sub(r'\D', '', r['id'])))], 'One label per line, in order')
step('E6', 'Print the fuse labels', ['One label per fuse position: its id, label and rating, block A first, then block B, then the big-fuse bank:', 'BLOCK A (RTMR 15305-5-6-4, the always-hot bus):'] + [fuse_line(f) for f in fuses_in('block A')] + ['BLOCK B (RTMR 15305-4-0-4, each fuse fed on its own cavity):'] + [fuse_line(f) for f in fuses_in('block B')] + ['THE BIG-FUSE BANK at the feed stud:'] + [fuse_line(f) for f in fuses_in('big-fuse bank')], 'One label per line, in order')
step('E6', 'Keep them in order', 'Stick them in rows on a card: relays, block A, block B, the bank. They go on the panel at E51.', 'A card with every label, nothing missing against the two lists')
step('E6', 'Tick the row')

# ------------------------------------------------------------------ E7 the switches' pigtails
def lad(inp, title):
    return [title + ':'] + ['  ' + l for l in ladder_lines(inp)]

brief('E7', goal="Every resistor and diode that sits at a switch - the ladders' values at the column switches and the clutch switch's baseline - is soldered to 4 in leads, heat-shrunk, measured, labelled with its switch and position, and bagged; the small board's own parts are E50's.",
      where='bench', time='an evening, about 3 h - confirm', tools=['Soldering iron and solder (P044)', 'Multimeter on ohms (P045)', 'Heat gun (P042)', 'Wire strippers and flush cutters (P043)', 'Label printer (P041)', 'Potting compound (P252)', 'Small bags and a marker'],
      parts='P069 P161 P077 P010 P075 P252',
      before=['E6 is done: the label printer works', 'Eye protection when cutting leads'],
      know=['A switch\'s series resistor goes onto the distribution panel\'s small board wherever the switch has its own wire; a part that must stay at the far end is potted into a short sealed pigtail at its switch, so the pigtail is part of the switch [D-610]',
            'The far-end parts are the 47 kΩ baselines, which let the PMU see a broken wire as a fault, and the ladders at the column switches, whose contacts share one wire [D-368, D-610]',
            'The key ladder A16: ACC 33 kΩ, IG 15 kΩ, ST 6.8 kΩ, all summed onto L3-COL 1 [ladders A16, devices DV18]',
            'The light switch ladder A15: PARK 33 kΩ, HEAD 15 kΩ, DIMMER-HI 8.2 kΩ, PASS 3.3 kΩ onto L3-COL 2 [ladders A15, devices DV19]',
            'The turn stalk A1: LEFT 1.8 kΩ, RIGHT 10 kΩ, OFF 47 kΩ onto L3-COL 3 [ladders A1, devices DV20]',
            'The wiper stalk A2: HIGH 4.7 kΩ, LOW 10 kΩ, INT 18 kΩ, OFF 47 kΩ, WASH 470 Ω + 1N4148 onto L3-COL 4 [ladders A2, devices DV22]',
            'The clutch pedal switch A4: 8.2 kΩ on the panel\'s small board (E50), only the 47 kΩ baseline potted at the switch [N40, devices DV70]',
            'The wiper park sense A3: 12 kΩ on the panel\'s small board (E50), the 47 kΩ baseline potted at the wiper motor\'s park pigtail [grounds G13, devices DV15]',
            'The brake pedal switch, the horn pad, the door jambs and the reverse switch carry no resistor any more: they are hardwired [D-679, D-686, D-690]',
            'The hazard and the winks\' resistors are on the CUR board, not pigtails [devices DV21, DV24]',
            'Every part is measured within 1 % of its value; the in-car check allows 2 % in all [D-142]'],
      done_when='One labelled bag per switch position in the lists above, each with a resistor (and its diode where named) on two 4 in leads under heat-shrink, each measured within 1 % of its value and the reading written on the bag; the two 47 kΩ baselines bagged for the clutch switch and the wiper park.',
      if_not='A part that reads outside 1 % of its marked value: bin it and make another. A diode that reads open both ways or short both ways: bin it. A value the E24 kit (P069) does not hold: make it from two in series and write both on the bag.',
      record='Tick the row. Note any value you could not make in the app.')
step('E7', 'Lay out the kit and print the labels', 'The E24 resistor kit (P069), the 1N4148s (P161), 4 in offcuts of 16 AWG GRAY (P010), 3:1 adhesive heat-shrink (P077). Print one label per line of the lists below.', 'Labels in a row, parts in reach')
step('E7', 'Make one part, the pattern for all', 'Strip 6 mm from two 4 in gray leads; solder one to each resistor lead, close to the body; slide 3:1 shrink over the whole part and both joints; shrink until it grips.', 'A sealed part with two leads, no bare metal', 'The iron burns; hold the lead with pliers, not fingers')
step('E7', 'Measure it and bag it', 'Meter on ohms across the two leads; write the reading and the position on the bag.', 'Within 1 % of the value')
step('E7', 'Key switch (A16): three parts', lad('A16', 'Three parts, one per position - the ladder sums them onto L3-COL 1'), 'Three bags: ACC, RUN, START')
step('E7', 'Light switch (A15): four parts', lad('A15', 'Four parts - PARK, HEAD, DIMMER-HI (fed from the HEAD side) and PASS'), 'Four bags')
step('E7', 'Turn stalk (A1): three parts', lad('A1', 'Three parts'), 'Three bags')
step('E7', 'Wiper stalk (A2): five parts', lad('A2', 'Five parts; the WASH leg is 470 Ω in series with a 1N4148, band toward the contact'), 'Five bags; the WASH part reads about 470 Ω one way through the diode and open the other')
step('E7', 'The two baselines', 'Two 47 kΩ parts: one for the clutch pedal switch (across its two terminals, potted into its pigtail at E20), one for the wiper park contact (potted at the wiper motor\'s pigtail at E21).', 'Two bags marked A4 BASELINE and A3 BASELINE')
step('E7', 'Check each diode part with the meter', 'Diode mode: forward about 0.6 V, reverse open, on the WASH part.', 'Forward one way only')
step('E7', 'Count the bags against the list', 'Key 3, light 4, turn 3, wiper 5, baselines 2 = 17 bags.', '17 bags')
step('E7', 'Tick and note')

# ------------------------------------------------------------------ E50 the small board
brief('E50', goal="The distribution panel's small board is built and measured: the A8 wake stage, the wake strip's five diodes and their bleed, the A15 / A16 bias resistors, the clutch switch's series resistor, the wiper park's series resistor, the pop-up coils' two diodes and the main-feed TVS, each on a labelled terminal.",
      where='bench', time='an evening, about 4 h - confirm', tools=PANEL_TOOLS + ['The E24 resistor kit (P069)', 'A small terminal strip or the drawn board (P244)'],
      parts='P244 P069 P071 P072 P158 P160 P136 P161 P212 P077 P252',
      before=['E7 is done: the switches\' pigtails are bagged', 'The board drawn at Y69 (P244) is in hand, or a perfboard laid out to the same list if the board is not yet made', 'Eye protection when clipping leads'],
      know=['The small board is the only electronics the panel carries since the smart switches and the bridges went: no power device on it [D-689]',
            'The wake strip: five 1N5819 diodes, band (cathode) toward the common rail, one per wake source - the key\'s ACC and RUN, the A8 stage, O22\'s latch and the CU\'s request - and a 10 kΩ bleed from the rail to the ground bar [N38, D-056]',
            'The A8 wake stage: %s [wake_stages]' % '; '.join(ws_lines()),
            'The bias resistors: 100 kΩ from PMU pin 15 (+5 V) to pin 35 (A15) and 100 kΩ to pin 22 (A16), so a broken ladder wire reads 0, not OFF [N39, D-167]',
            'The clutch switch\'s series resistor: 8.2 kΩ in the A4 line between pin 17 and L3-COL 14 [N40, ladders A4]',
            'The wiper park\'s series resistor: 12 kΩ in the A3 line between pin 30 and L2-F1 15 [N42, ladders A3]',
            'The pop-up coils\' command: two 1N5819, anode to O2 (pin 39) and to O3 (pin 26), cathodes joined to K1 86 and K2 86 [N09, D-482]',
            'The main-feed TVS P136 across the PMU\'s feed stud and the ground bar: 18-20 V standoff, 5 kW class [parts P136]',
            'Nothing on this board is powered on the bench: first power is E24 [D-541]'],
      done_when='Every part of the lists is on the board on its own labelled terminals; each resistor reads within 1 % of its value; each diode reads forward one way only; the TVS reads open both ways on the ohms range; the board\'s terminals are labelled with the node conductor ids they take.',
      if_not='A diode in backwards: the band is the cathode, it faces the rail on the wake strip and faces K1 / K2 on the pop-up pair. A value you cannot make from the kit: two in series, both on the label.',
      record='Tick the row.')
step('E50', 'Lay the board out to its list', ['Mark a terminal for each conductor that lands on the board:', '  N38 - the wake strip\'s five inputs and its common rail to PMU pin 7', '  N39 - pin 15 in, A15 out, A16 out', '  N40 - A4 in, L3-COL 14 out', '  N42 - A3 in, L2-F1 15 / 16 out', '  N09 - O2 in, O3 in, K1 86 / K2 86 out', '  N87 - F23 in (the A8 stage\'s rail)', '  N43 - A8 in, DP-CUR 7 / 9 out; N36 - the stage\'s output to wake input 4', '  the ground bar', '  P136 - the feed stud and the ground bar'], 'Every terminal marked before a part is fitted')
step('E50', 'The wake strip', 'Five 1N5819 (P071): anodes to the five input terminals (ACC, RUN, the A8 stage, O22, the CU request), bands joined on the rail terminal; 10 kΩ (P069) from the rail to the ground terminal.', 'Each diode forward from its input to the rail, open the other way', 'The band is the cathode and faces the rail')
step('E50', 'The A8 wake stage', ['Build it part for part:'] + ws_lines() + ['The LM2903 (P160): pin 8 V+ to the F23 rail terminal, pin 4 to ground, U1B\'s pins 5 / 6 / 7 as WS23-WS25 say; U1A\'s pins 2 and 3 tied to ground and pin 1 left open (unused since the door stage went).'], 'Every part placed as its row says; 100 nF (P212) at the LM2903\'s supply pins')
step('E50', 'The bias resistors and the two series resistors', 'Two 100 kΩ from the pin 15 terminal to the A15 and A16 terminals (N39); 8.2 kΩ between the A4 terminal and the L3-COL 14 terminal (N40); 12 kΩ between the A3 terminal and the L2-F1 15 / 16 terminal (N42). All from P069.', 'Four resistors, each measured within 1 %')
step('E50', 'The pop-up diodes', 'Two 1N5819: anode to the O2 terminal and anode to the O3 terminal, both cathodes to the K1 86 / K2 86 terminal (N09).', 'Forward from each output terminal to the coil terminal; open from one output terminal to the other')
step('E50', 'The TVS', 'P136 between the feed-stud terminal and the ground terminal, its band (cathode) to the feed stud.', 'Open both ways on the ohms range (it conducts only above its standoff)', 'The band faces the feed stud: backwards it shorts the feed')
step('E50', 'Measure every part in place', 'Ohms across each resistor; diode mode across each diode; the capacitor charges on the ohms range.', 'Every value on the list, within 1 %')
step('E50', 'Label and pot', 'Label each terminal with its node conductor id (N38, N39, N40, N42, N09, N87, N43, N36, GND, TVS). Pot the stage\'s small parts if the board is a perfboard (P252); leave the terminals bare.', 'A labelled board that nothing can short on')
step('E50', 'Tick the row')

# ------------------------------------------------------------------ E51 the plate
brief('E51', goal="The distribution panel's plate carries its two RTMR blocks, three relay sockets, the big-fuse bank, the feed stud and the ground bar, each fixed and labelled, the blocks' covers on and off freely, nothing wired yet.",
      where='bench', time='half a day - confirm', tools=['Drill and bits, the M6 and #10-32 hardware the parts need', 'Torque wrench 1/4 in drive (P046)', 'Paint pen (P082)', 'The labels from E6'],
      parts='P243 P262 P006 P241 P050 P058 P059 P082',
      before=['E50 is done: the small board exists', 'Y69 done: the plate\'s layout is drawn - where each block, socket, the bank, the stud and the bar sit, and the cover\'s outline (the plate P243 is made to it)', 'Eye protection for drilling'],
      know=['The panel is one plate with two zones: the front zone (the blocks and sockets) faces the footwell under a removable cover so every relay and fuse comes out by hand; the back zone (the feed stud, the big-fuse bank, the ground bar, the TVS and the small board) sits behind on the same plate [boxes DIST, D-689]',
            'Block A is a Bussmann RTMR 15305-5-6-4: fuse bus only, 5 micro relays, 10 mini fuses; block B a 15305-4-0-4: no bus, 5 micro relays, 10 mini fuses; each about 105 x 86 mm and 113 mm tall with its deep cover [00-CAR SP-8258, SP-8260]',
            'The blocks mount on #10-32 threaded inserts (M5 optional); the bussed block\'s M6 stud takes 80 A; 30 A per output terminal [00-CAR SP-8259]',
            'Three single sockets (P006) take K11, K13 and K16 [relays K11, K13, K16]',
            'The big-fuse bank holds F30, F39, F40 and F41 at the feed stud [fuses F30, F39, F40, F41]',
            'The feed stud takes the 2 AWG feed C03 and the short 2 AWG link C10 to the PMU\'s stud, both lugged [cables C03, C10]',
            'The ground bar takes PMU pin 25\'s 10 AWG (N57), the 4 AWG lead to the chassis ground point (N58) and every dash return [N57, N58, D-677]',
            'The RTMR blocks sit with their covers on and their cavity plugs in, facing down or sideways, never up [rules water-ingress]'],
      done_when='Both blocks, the three sockets, the bank, the stud and the bar are fixed to the plate as Y69 drew them; each block\'s cover goes on and comes off by hand; every relay and fuse position carries its label from E6; the small board is fixed in the back zone with its terminals reachable.',
      if_not='A block that does not sit flat: check the plate for a burr. A label that will not stay on a cover: clean the cover with alcohol first.',
      record='Tick the row. Note the fixings used (not in the record) in the app.')
step('E51', 'Fix the two blocks', 'Block A (the bussed one, its M6 stud underneath) and block B side by side in the front zone as Y69 drew them, #10-32 screws into their inserts; their covers\' tethers free.', 'Both blocks fixed, covers off and on by hand')
step('E51', 'Fix the three sockets', 'K11, K13, K16 (P006) beside the blocks in the front zone, their terminals facing the back zone.', 'Three sockets fixed')
step('E51', 'Fix the bank, the stud and the bar', 'The big-fuse bank (P241) at the back zone beside the feed stud (P050, insulated); the ground bar on its standoffs within reach of PMU pin 25\'s lead; the small board (E50) in the back zone.', 'Nothing live can touch the plate: the stud insulated, the bar on standoffs')
step('E51', 'Label every position', ['From the E6 card: each relay\'s label on its block cover or socket, each fuse\'s on its block cover or the bank:', 'block A relays: ' + ', '.join(r['id'] for r in relays_in('block A')), 'block B relays: ' + ', '.join(r['id'] for r in relays_in('block B')), 'sockets: K11, K13, K16', 'block A fuses: ' + ', '.join(f['id'] for f in fuses_in('block A')), 'block B fuses: ' + ', '.join(f['id'] for f in fuses_in('block B')), 'the bank: ' + ', '.join(f['id'] for f in fuses_in('big-fuse bank'))], 'Every position labelled; no position without a label and no label without a position')
step('E51', 'Tick and note')

# ------------------------------------------------------------------ E52 wire the blocks and the bank
inpanel = lambda n: any(k in (n['src'] + n['dst']) for k in ('block A', 'block B', 'K1 ', 'K2 ', 'K3 ', 'K4 ', 'K5', 'K6', 'K7', 'K8', 'K11', 'K12', 'K13', 'K16', 'K17', 'F30', 'F39', 'F40', 'F41', 'feed stud', 'ground bar', 'small board', 'Wake strip', 'wake strip')) and not any(k in n['dst'] for k in ('Receptacle', 'receptacle'))
brief('E52', goal="Every conductor between the feed stud, the big-fuse bank, the two blocks' fuse inputs and relay terminals, the sockets, the small board and the ground bar is made, terminated and seated: Metri-Pack 280 terminals and seals in every used block cavity, a plug in every empty one.",
      where='bench', time='a weekend - confirm', tools=PANEL_TOOLS + ['Metri-Pack 280 crimp tool and the 12094429 removal tool (P264)', 'Hydraulic lug crimper for the 4 AWG and 2 AWG (P037)', 'Ratchet crimper for ring terminals (P171)', 'Torque wrench (P046)'],
      parts='P263 P264 P262 P003 P006 P241 P190 P191 P015 P016 P017 P018 P012 P013 P014 P009 P010 P011 P008 P019 P079 P077 P075 P261 P070',
      before=['E51 is done: everything is fixed to the plate', 'D4 passed on the Metri-Pack tool (P264) as on the Deutsch crimper: three practice crimps pulled at 16 and 14 AWG [rules crimp]', 'Eye protection for crimping and clipping'],
      know=['Block A\'s ten fuses are fed by its internal bus from its M6 stud; block B has no bus - every fuse input is its own cavity, fed by its own wire [00-CAR SP-8258, D-689]',
            'The relay bus is not used: every relay\'s 86, 85, 30, 87 and 87a is its own wire into its own cavity [00-CAR SP-8258]',
            'Every cavity takes a Delphi Metri-Pack 280 tangless sealed female terminal with its silicone seal sized to the wire: 12110847 for 16-18 AWG, 12129409 for 14-16, 12110845 for 12-14; a 12010300 plug in every empty cavity or the block is not sealed [00-CAR SP-8261, parts P263]',
            'Strip the wire to the terminal\'s window, crimp the wire wings then the seal wings, tug, push in from the rear until it clicks [rules crimp]',
            'A wire whose cavity is the only thing behind the Class-T: the feed stud to F30 (N03), F39 / F40 (N16) and F41 (N126) are short and 10-12 AWG [N03, N16, N126, D-467]',
            'The ground bar carries PMU pin 25 on 10 AWG (N57) and the 4 AWG chassis lead (N58) - both lugged, torqued, paint-marked [N57, N58, rules torque]',
            'The block\'s conductors, one row each: see the steps; every one is a node_conductors row [node_conductors]'],
      done_when='Every row of the lists below is made, both ends labelled, seated and tugged; every empty block cavity plugged; the ground bar\'s lugs torqued and marked; a meter on the beeper confirms each conductor end to end and nothing else.',
      if_not='A terminal that will not click in: the wrong size for the cavity, or the seal not seated - pull it with the removal tool, never the wire. A conductor that beeps to a neighbour: a strand outside a wing - redo the crimp.',
      record='Tick the row.')
step('E52', 'The feed side: the stud, the bank and block A\'s bus', ['The feed stud to the bank and block A, one row each:'] + nc_lines(lambda n: n['id'] in ('N01', 'N03', 'N16', 'N126', 'N134', 'N128', 'N130')), 'Each row made; F30 feeds block A\'s stud, F39 / F40 and F41 their relays', 'The feed stud is live the moment the battery is in the car: nothing is in the car yet, but build it as if it were')
step('E52', 'Block B\'s fuse inputs', ['Each fuse of block B is fed on its own input cavity:'] + nc_lines(lambda n: n['id'] in ('N19', 'N20', 'N61', 'N78', 'N137', 'N127', 'N85', 'N08', 'N122', 'N79')), 'Nine feeds, each into its own cavity')
step('E52', 'The relays\' coils and contacts', ['Every relay terminal, from the relays table (86 and 85 the coil, 30 the common, 87 and 87a the contacts):'] + sum([[relay_line(r)] + relay_terms(r) for r in sorted([r for r in REL if r.get('box') == 'DIST'], key=lambda r: int(re.sub(r'\D', '', r['id'])))], []), 'Every terminal wired as its row says; a relay plugged in only at E55', 'K1 and K2 are changeovers: 87 is up (R), 87a is down (RY) - do not swap them')
step('E52', 'The ground bar', ['Every conductor that lands on the bar from inside the panel:'] + nc_lines(lambda n: 'ground bar' in n['dst'].lower() and 'Receptacle' not in n['dst']) + ['Then the two lugs: N57 (PMU pin 25, 10 AWG, 6 in or less) and N58 (the 4 AWG chassis lead, P261) - lugs, heavy-wall shrink, torque, paint.'], 'Every return on the bar; the two lugs torqued and marked')
step('E52', 'The small board\'s conductors', ['From the board\'s labelled terminals (E50) to the PMU\'s pins and the panel:'] + nc_lines(lambda n: n['id'] in ('N38', 'N39', 'N40', 'N42', 'N09', 'N87', 'N43', 'N36', 'N06', 'N110', 'N24')), 'Each row made')
step('E52', 'Plug every empty cavity', 'A 12010300 silicone plug in every block cavity with no terminal; the covers on.', 'No open cavity on either block')
step('E52', 'Beep every conductor', 'Meter on the beeper: each row of the lists from its one end to its other, and to one neighbour it must not reach.', 'Beeps where the row says, silent elsewhere')
step('E52', 'Tick the row')

# ------------------------------------------------------------------ E53 the PMU's and the ECU's leads
ecu_used = [p for p in ECU if p['use'].strip()]
brief('E53', goal="The PMU-24's 39-way lead and the EMU Black's black 39-way and grey 24-way leads are terminated: every pin the tables use lands on its panel conductor through the glands, labelled at both ends, and the three leads are proven pin to conductor.",
      where='bench', time='a weekend - confirm', tools=PANEL_TOOLS + ['Open-barrel ratchet crimper with 1.5 mm and 2.8 mm dies for the PMU\'s SICMA terminals (P039)', 'The ECU\'s own terminals and the crimper that fits them - confirm with the terminals in hand'],
      parts='P039 P009 P010 P011 P008 P015 P019 P020 P021 P074 P077 P075 P070',
      before=['E52 is done: the blocks and the bank are wired', 'D3 done: the two spare 39-way housings carry full terminal sets', 'D4 passed on the SICMA dies (P039)', 'The EMU Black\'s connectors and terminals in hand (00-CAR SP-2318 to SP-2321): confirm the crimper before the first crimp'],
      know=['The PMU-24 and the EMU Black sit outside the panel, beside it, each on its own short lead through a gland, hard-wired inside; nothing is between the units and the panel but the lead\'s length [D-674]',
            'The 39-way is 3 rows of 13, numbered left to right, top to bottom; cavity 1 marked with the paint pen first; LARGE cavities take the 2.8 mm die, small the 1.5 mm [D-045, pins cav_size]',
            'The 120 Ω CAN1 terminator is soldered across the CAN1 pair 50 mm back from the 39-way, its two joints 20 mm apart under heat-shrink [N56]',
            'The EMU Black\'s pins in use: %d of them, listed in the steps from 01-engine ecu_pins; its black 39-way is custom and its grey 24-way a Sicma FCI 211PC249S8033 [01-engine ecu_pins, 00-CAR SP-2318]' % len(ecu_used),
            'The ECU\'s CAN pair joins the panel\'s CAN2 splice with its terminator switched off in its software [N140, D-682]',
            'The ECU\'s three power grounds go to L1-E1 14 / 15 / 16 and the block, its ECU ground to the bar [N132, N133, D-681]',
            'The leads enter through the panel\'s glands and are sealed with neutral-cure RTV [rules harness-support]'],
      done_when='Every pin of the three leads that a table names is crimped, seated and labelled with its conductor id; every unused cavity is empty and noted; a meter from each pin to its panel conductor beeps and to its neighbours does not.',
      if_not='A SICMA terminal that will not latch: wrong die or a bent lock tang - cut it off and crimp another from the spare housings\' sets. An ECU pin whose use you cannot find: it is spare - leave it empty, do not guess.',
      record='Tick the row.')
step('E53', 'The PMU\'s 39-way: every pin to its conductor', ['Cavity order from the pins table; mark cavity 1 first. Each pin: strip, crimp the SICMA terminal in its die, push in until it latches, tug, label the wire PIN n / <conductor>:'] + ['%s · %s%s · %s %s AWG · %s%s' % (p['pin'], p['name'], (' (' + p['ch'] + ')') if p['ch'] and p['ch'] != p['name'] else '', p['colour'], p['awg'], 'CAPPED - pinned, capped at the panel' if p['state'] == 'CAPPED' else short(p['goes_to_fixed'] or p['circuit'], 110), '') for p in sorted(PINS, key=lambda p: int(p['pin']) if p['pin'].isdigit() else 0)], 'Thirty-nine pins done, the spares pinned and capped; the lead through its gland')
step('E53', 'The CAN1 terminator', 'One 120 Ω (P070) soldered across the CAN1 pair 50 mm back from the 39-way, the two joints 20 mm apart, each under adhesive shrink, one sleeve over all (N56).', 'About 120 Ω across pins 23 / 36 with the DP-DIAG plug off')
step('E53', 'The EMU Black\'s black 39-way', ['Every pin in use, from 01-engine ecu_pins (the rest stay empty):'] + ['%s pin %s · %s → %s' % (p['connector'], p['pin'], p['function'], short(p['use'], 120)) for p in ecu_used if p['connector'] == 'black39'], 'Each pin crimped with the ECU\'s own terminal, seated, labelled with its cavity or conductor')
step('E53', 'The EMU Black\'s grey 24-way', ['Every pin in use:'] + ['%s pin %s · %s → %s' % (p['connector'], p['pin'], p['function'], short(p['use'], 120)) for p in ecu_used if p['connector'] == 'grey24'], 'As the black lead')
step('E53', 'The ECU\'s power, grounds and CAN at the panel', ['The ECU\'s own supply and grounds and its CAN pair, one row each:'] + nc_lines(lambda n: n['id'] in ('N130', 'N131', 'N132', 'N133', 'N140', 'N72')), 'Each row made; the CAN pair twisted to the splice')
step('E53', 'The engine cavities\' conductors to the ECU', ['Every L1-E1, L1-E2 and L1-E3 cavity whose note names an EMU Black pin gets one 16 AWG conductor from the receptacle\'s box side to that pin (N141) - the list is the cavities table for the three housings; the contacts go in at E54. Lay them now, labelled <cavity> / <ECU pin>:'] + ['%s %s · %s' % (r['housing'], r['cav'], short(r['src_note'].split(' - ')[-1], 60)) for h in ('L1-E1', 'L1-E2', 'L1-E3') for r in cavs(h) if 'EMU Black' in r['src_note'] and r['state'] != 'PLUG'], 'One labelled conductor per line, the ECU end crimped, the receptacle end bare for E54')
step('E53', 'Prove each lead pin to conductor', 'Meter on the beeper from each pin to the far end of its conductor; then to each neighbouring pin.', 'Beeps to its own conductor only')
step('E53', 'Tick the row')

# ------------------------------------------------------------------ E54 the circulars and the dash tails
def circ_lines(h):
    out = []
    for r in cavs(h):
        if r['state'] == 'PLUG':
            continue
        out.append('%s %s · #%s pin %s · %s%s · %s' % (h, r['cav'], r['contact'] or '16', contact_part(r['contact'] or '16', 'pin').split('(')[-1].rstrip(')'), r['state'], (' · from ' + r['src']) if r['src'] else '', short(r['circuit'], 80)))
    return out
hw = ['L3-COL', 'L3-DASH', 'L3-HU']
tails = ['DP-ICU', 'DP-DCU', 'DP-DCU-P', 'DP-CUR', 'L3-SD', 'L3-SP', 'D1', 'D2', 'DP-DIAG', 'L3-BLW', 'L3-MOD']
brief('E54', goal="The box side of the five circulars (L1-E1, L1-E2, L1-E3, L2-F1, L4-R1) is pinned - every used cavity a crimped pin on its panel conductor, every spare a sealing plug - and the hard-wired dash bundles and unit tails leave the panel cut to length, labelled, their panel ends landed.",
      where='bench', time='a weekend - confirm', tools=PANEL_TOOLS + ['Deutsch solid-contact 4-indent crimper, sizes 12 / 16 / 20 (P038) - the size-20 die confirmed', 'Contact removal tools, size 16 (P031, P032), size 12 (P033), size 20 (P253)'],
      parts='P230 P232 P228 P234 P235 P236 P237 P238 P015 P012 P013 P009 P010 P011 P008 P019 P020 P021 P075 P076 P077',
      before=['E53 is done: the leads are terminated', 'Y79 done: which cavity number of each HDP20 insert is which contact size is confirmed against TE\'s drawing - do not pin a circular before it', 'G13: the dash tails\' cut lengths are derived from the measured routes (C1, M-2)', 'Eye protection for crimping'],
      know=['The five circulars are Deutsch HDP20 shell-24 receptacles on the panel\'s edge: L1-E1 insert 24-29 (4 #12, 19 #16, 6 #20), L1-E2 and L1-E3 insert 24-31 (31 #16, keyed apart), L2-F1 and L4-R1 insert 24-21 (4 #12, 17 #16, keyed apart); box side pins, leg side sockets [housings L1-E1, L1-E2, L1-E3, L2-F1, L4-R1]',
            'A cavity number is the one moulded into the housing: read it off the part, never from a drawing [rules cavity-numbers]',
            'Size-12 contacts take 10-14 AWG (25 A), size-16 14-20 AWG (13 A), size-20 16-20 AWG (7.5 A) [series HD12, HD16, HD20]',
            'A spare cavity gets sealing plugs in both halves, never a capped wire - except the five spare conductors of the front and rear legs, which are the leg side\'s work (E21, E22) [D-218, D-692]',
            'The dash bundles L3-COL, L3-DASH and L3-HU are hard-wired at the panel: no plug here, each far end its switch\'s own plug [housings L3-COL, D-600]',
            'The unit tails leave the panel hard-wired too: DP-ICU to the DU, DP-DCU and DP-DCU-P to the CU, DP-CUR to the CUR, L3-SD / L3-SP to the seats, D1 / D2 to the doors, DP-DIAG to the glovebox, L3-BLW to the HVAC case, L3-MOD behind the dash; the plug is at the far end only [D-600, D-612]',
            'The cut length of every tail is 1.5 x its route\'s measured length; no service loop is added [rules cut-list]',
            'Every wire is labelled at both ends the moment it is cut [rules label-format]'],
      done_when='Every used cavity of the five circulars holds a crimped pin on its conductor and every spare a plug; the dust caps are on; every dash bundle and unit tail leaves the panel labelled, its panel end landed on its conductor or terminal; a meter from each cavity to its panel conductor beeps.',
      if_not='A contact in the wrong cavity: release it with its removal tool, never pull the wire. A number you cannot read on the insert: stop; Y79\'s drawing says which is which. A tail that comes up short against its route: stop and re-measure.',
      record='Tick the row.')
for h in ('L1-E1', 'L1-E2', 'L1-E3', 'L2-F1', 'L4-R1'):
    n_plugs = len(plugs_of(h))
    step('E54', 'Pin the %s receptacle, box side' % h, ['%s is an %s receptacle, %d cavities (%s). Each used cavity: strip, crimp the pin in the 4-indent crimper at its size, push in from the wire side until it clicks, tug. Then the sealing plugs. One line per cavity:' % (h, HOU[h]['box_side'], int(HOU[h]['cavs']), short(HOU[h]['note'].split('.')[0], 120))] + circ_lines(h), 'Every used contact clicked and tugged; %d sealing plug%s fitted; the dust cap on; the code %s on the shell' % (n_plugs, '' if n_plugs == 1 else 's', h), 'Read the moulded number on the insert for every cavity')
for h in hw:
    step('E54', 'Start the %s bundle at the panel' % h, ['%s: %s. Each conductor cut to 1.5 x its route, labelled, its panel end landed on its conductor or terminal:' % (h, short(HOU[h]['note'], 140))] + ['%s %s · %s%s · %s → %s' % (h, r['cav'], wire(r), (' · from ' + r['src']) if r['src'] else '', short(r['circuit'], 70), short(r['lands_on'], 70)) for r in cavs(h) if r['state'] != 'PLUG'], 'Every conductor of the bundle leaves the panel labelled; the far ends bare for E20')
for h in tails:
    rows = [r for r in cavs(h) if r['state'] != 'PLUG']
    step('E54', 'Start the %s tail at the panel' % h, ['%s - %s. Its conductors from the panel, labelled, far ends bare for E20:' % (h, short(HOU[h]['note'].split('.')[0], 140))] + ['%s %s · %s%s · %s' % (h, r['cav'], wire(r), (' · from ' + r['src']) if r['src'] else '', short(r['circuit'] or r['lands_on'], 80)) for r in rows], 'Every conductor of the tail leaves the panel labelled')
step('E54', 'Beep every cavity and tail', 'Meter on the beeper: each circular cavity to its panel conductor; each bundle and tail conductor from its bare far end to its panel end.', 'Beeps to its own conductor only')
step('E54', 'Tick the row')

# ------------------------------------------------------------------ E55 prove the panel
brief('E55', goal="The distribution panel is proven on the bench, unpowered: every circular cavity and every tail reaches what the tables say and nothing else, every relay and fuse is in, the leads are through their glands, and the whole panel is photographed before it goes in the car.",
      where='bench', time='half a day - confirm', tools=['Multimeter: continuity beeper, ohms (P045)', 'Long meter lead (P208)', 'Camera', 'The E6 label card'],
      parts='P003 P190 P191 P141 P213',
      before=['E54 is done', 'The panel is NOT powered on the bench: first power is E24 in the car (D-541)'],
      know=['Continuity: each of the 39 PMU cavities reaches every receptacle cavity, relay terminal, fuse or strip position the tables say, and nothing else [pins, node_conductors]',
            'Isolation: the feed stud to the ground bar reads open (the TVS conducts only above its standoff); each relay coil reads its coil resistance (123 Ω for P003) [parts P003]',
            'The relays: %s [relays]' % ', '.join(r['id'] for r in sorted([r for r in REL if r.get('box') == 'DIST'], key=lambda r: int(re.sub(r'\D', '', r['id'])))),
            'The fuses, with their ratings: %s [fuses]' % ', '.join('%s %s' % (f['id'], f['rating'] or 'empty') for f in fuses_in('block A') + fuses_in('block B') + fuses_in('big-fuse bank')),
            'Every gland sealed with neutral-cure RTV, never acetic [rules harness-support]'],
      done_when='Every continuity line beeps and every isolation line is open; every relay and every fuse is in, each under its label; the glands are sealed; the photographs are in the app.',
      if_not='A short between the feed stud and the bar: pull the TVS and test again - backwards it shorts; then each block\'s bus. A relay coil reading open: the relay or a coil wire - swap the relay with a spare first.',
      record='Tick the row. Photographs: the front zone with covers off, the back zone, each lead at its gland.')
step('E55', 'Continuity from the PMU\'s pins', 'For each of the 39 cavities, meter from the cavity (a spare SICMA terminal on the probe) to each place its pins row and its node conductor rows name; then to one place it must not reach.', 'Beeps where the rows say, silent elsewhere')
step('E55', 'Continuity from the ECU\'s pins', 'For each used pin of the black and grey leads (E53\'s lists): to its cavity or conductor.', 'As above')
step('E55', 'Isolation', 'Ohms: feed stud to ground bar (open); each block\'s fuse bus to the bar (open); each relay coil 86 to 85 (about 123 Ω with the relay in, open with it out).', 'Open where it should be; the coils read their resistance')
step('E55', 'Fuses and relays in', 'Every relay into its labelled position (P003), every fuse at its rating (P190 / P191 for the bank, P141 blades for the blocks); F13 and F42 stay empty; the covers on.', 'Every position filled as its label says')
step('E55', 'Seal the glands', 'The PMU\'s lead, the ECU\'s two leads and each bundle at its gland: neutral-cure black RTV (P213) round the lead; let it cure.', 'No gap at any gland')
step('E55', 'Photograph it', 'Front zone with covers off, back zone, each gland, the five circulars.', 'Photographs in the app as notes on this row')
step('E55', 'Tick the row')
