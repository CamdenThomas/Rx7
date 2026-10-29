from lib import *

# E13-E18 (the dash node) were dropped by D-697: the distribution panel's rows are phase 5's (E50-E55).

E19_FUSES = 'F44 (ECU-CONST), F23 (WAKE), F22 (CU-CONST), F12 (INTERIOR), F1 (HEAD-UNIT) and the MAXI fuse F30 (BLOCK-A-FEED)'
brief('E19',
      goal='The sleeping current of the whole distribution panel - the PMU asleep, the EMU Black on its constant - in the car on its real feed, is measured and is 50 mA or less.',
      where='in the car: the master disconnect in the cargo bin, and the distribution panel', time='20 min, inside E24 and straight after R6 - confirm',
      tools=['Multimeter with a fused 10 A range and a mA range, with clip leads (P045)', 'Fuse puller', 'Notepad'],
      parts='P045',
      before=['R6 has just been read, inside E24: the meter is across the open master disconnect, the PMU is off, the 5 A guard fuse is still in the Class-T block, no leg is plugged in',
              'E55 - the panel passed continuity and isolation on the bench, relays and fuses fitted', 'The DCU tails are dust-capped',
              'This row and R6 open in the app when E24 is ticked: write the reading in the notepad now and enter it then'],
      know=['Target 30 mA or less; accept 50 mA or less [work E19, loads LD17, D-280]',
            'The acceptance test is taken on the real node in the car at first power, not on a bench rig: where it is taken changed, the figure did not [D-541, D-280]',
            'What should be drawing: the PMU switched off (R6\'s figure), the EMU Black asleep on its constant F44 (its figure is not published: this reading finds it) and the A8 wake stage (under 0.2 mA) on F23. K11 and K16 are open when asleep, so F1 and F41 carry nothing. The Control Unit is not plugged in yet: its 10 mA is read at E26 [loads LD17; relays K11, K16; work R6, E26; D-681]',
            'The PMU is off whenever nothing on the wake strip is high. Before E25 no configuration holds it awake; after E25 the keep-alive drops 30 s after the last change [rules sleep; S-028 p.131]',
            'With the master disconnect OPEN a meter across its two studs carries everything the panel draws; the 5 A guard at the Class-T block is in series behind it [checks CK02; work E24]',
            'On a 40 Ah pack 150 mA is about 11 days and 20 mA about 80 days [checks CK02]',
            'This is the panel\'s share; the whole-car figure, with the legs, the units and the head unit, is read at E29 [checks CK02]',
            'Once the legs are plugged in it cannot be re-taken without unplugging them, and once the dash is closed not without undoing the install: this is the moment [work E19]'],
      done_when='A steady reading of 50 mA or less with the PMU off and every panel fuse in, written down at E24 and entered in the app when the row opens.',
      if_not='Above 50 mA: pull ' + E19_FUSES + ' one at a time, watching the reading, to find the branch; F44 is the EMU Black and the likeliest. Do not plug a leg in and do not close the dash on a failing number: raise a note with the readings.',
      record='Enter the reading in mA (this row takes a value). In words: the battery voltage and which fuses were in.')
step('E19', 'Start where R6 left the meter', 'Master disconnect OFF, meter on its 10 A range clipped across the disconnect\'s two studs, the wake jumper\'s fuse out, the five fuses R6 pulled lying on the panel.',
     'The meter shows the PMU\'s own small draw.', 'Back on the 10 A range before any fuse goes in.')
step('E19', 'Refit the five fuses one at a time', ['In this order, watching the meter after each: F23 (WAKE, 3 A), F22 (CU-CONST, 3 A), F12 (INTERIOR, 5 A), F1 (HEAD-UNIT, 10 A), then F44 (ECU-CONST, 5 A) last.',
                                                'F23 adds the A8 wake stage, a fraction of a milliamp. F22, F12 and F1 feed a capped tail, an empty receptacle and an open relay: nothing. F44 is the EMU Black asleep: its figure is the one nobody has published - write it down on its own.'],
     'The reading barely moves as each goes in.', 'A jump as a fuse goes in is that branch: pull it again and find out why before going on.')
step('E19', 'Let it settle and read it', 'Wait a full minute. If the reading is under the mA range\'s limit, move the red lead to the mA socket and switch to mA. Read for a full minute more.',
     '30 mA or less is the target; 50 mA or less is accepted.', 'A mA range is fused low: the wake jumper\'s fuse stays out while the meter is on it.')
step('E19', 'If it is high, find the branch', 'Pull ' + E19_FUSES + ' one at a time, watching the meter. Put each back before the next.',
     'The reading drops when the offending branch is lifted.')
step('E19', 'Take the meter off and go back to E24', 'Write the mA figure down. Unclip the meter from the disconnect, leads out of the current sockets, meter back to volts. The disconnect stays OFF: E24\'s next step swaps the 5 A guard for the Class-T fuse. Enter the figure in the app when E24 is ticked.',
     'The reading on the pad; the meter put away; the disconnect open.')
