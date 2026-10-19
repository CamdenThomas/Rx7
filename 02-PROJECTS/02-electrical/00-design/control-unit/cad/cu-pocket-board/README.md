# CU USB-C pocket board - the KiCad project

*Rev 2026-10-19 (sheet rev 1.00, work row Y99; D-719; parts P279, P267, P268) · owns: what this KiCad project is for.*

One design, built twice: a small board tilted 30 degrees behind each USB-C pocket in the Control Unit's face. Its
front socket, a GCT USB4120 vertical receptacle (00-CAR SP-8274), is the pocket; its back socket, a GCT USB4105
right-angle receptacle, takes a short USB-C cable - on the driver's side to the stereo's rear USB-C port, on the
passenger's to the SW3518-class charger module. Every line passes straight through (CC1 to CC1, CC2 to CC2), so the
stereo or the charger negotiates as if plugged in itself. The data pair has a TPD2E2U06 at the pocket, VBUS a 24 V TVS
(a PD charger may offer 20 V). The pocket's glow LED is fed from the face board (J3 there for the driver's, J4 for the
passenger's; `panel_lights` OUT14 / OUT15).

`cu-pocket-board.kicad_sch` is drawn by `00-design/tools/cu_pocket_sch.py` from `control-unit/data/cu_pocket_board_parts.py`:
edit the list and run the tool, never the sheet. ERC 0; `check.py --board cu-pocket-board` holds the pass-through pin
for pin. **The USB4120's footprint is a PLACEHOLDER** placed from GCT's drawing's figures (sixteen 0.30 pads on 0.50,
four shell tabs, two location holes, a 1.00 mm board) - confirm on GCT's recommended layout before the board is
ordered (R11). There is no board yet: Y102 lays it.
