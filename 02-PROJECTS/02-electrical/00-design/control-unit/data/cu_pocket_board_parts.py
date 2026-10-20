"""The CU's USB-C pocket strip - every part, value, footprint and pin net of cu-pocket-board.kicad_sch (Y143; D-719,
D-738, D-740).

One design, built twice: a 12 x 7 x 1.0 strip tilted 30 degrees behind each USB-C pocket in the face (P279), carrying
only the pocket's socket, a GCT USB4120 vertical receptacle (00-CAR SP-8274). Six pads on its back take six 28 AWG wires
to the face board's end (its J3 / J4), where the protection, the glow light and the soldered lead are (D-738, D-740):
1 VBUS, 2 GND, 3 CC1, 4 CC2, 5 D+, 6 D-. The two rows of each line meet on the strip (A6 / B6 D+, A7 / B7 D-); SBU
is not carried.

Each row: ref -> symbol (cu-pocket-board.kicad_sym), value, footprint, {pin number: net, None = no connection}, note,
dnp, datasheet, group.
"""

USBC = {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS",
        "A5": "CC1", "B5": "CC2", "A6": "DP", "B6": "DP", "A7": "DN", "B7": "DN", "A8": None, "B8": None, "SH": "GND"}

PARTS = {
    "J1": dict(sym="USB_C_Receptacle_USB2.0_16P", value="USB-C front - GCT USB4120-03-C",
               fp="cu-pocket-board:USB_C_Receptacle_GCT_USB4120_Vertical_Placeholder", nets=dict(USBC),
               note="the pocket's socket: USB 2.0 Type-C, vertical, 6.5 tall (00-CAR SP-8274); 5 A on VBUS, 48 V; the land "
                    "pattern a PLACEHOLDER from the drawing's figures - confirm on GCT's recommended layout (board 1.00 thick)",
               dnp=False, ds="https://gct.co/files/drawings/usb4120.pdf", group="1 Socket"),
    "J2": dict(sym="Conn_01x06", value="six wires to the face board's end",
               fp="cu-pocket-board:WirePads_2x3_Strip_Back",
               nets={"1": "VBUS", "2": "GND", "3": "CC1", "4": "CC2", "5": "DP", "6": "DN"},
               note="six SMD pads on the strip's back, three each side of the socket's tabs: 28 AWG wires, about 15 mm, to "
                    "the face board's J3 (driver) or J4 (passenger), pin for pin (D-738)",
               dnp=False, ds="", group="2 Wires"),
}
