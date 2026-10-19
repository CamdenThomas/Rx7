"""The CU's USB-C pocket board - every part, value, footprint and pin net of cu-pocket-board.kicad_sch (Y99, D-719).

One design, built twice: a small board tilted 30 degrees behind each USB-C pocket in the face (P279). Its front socket,
a GCT USB4120 vertical receptacle (00-CAR SP-8274), is the pocket; its back socket, a GCT USB4105 right-angle receptacle,
takes a short USB-C cable - the driver's to the stereo's rear USB-C port (P267), the passenger's to the SW3518-class
charger module (P268, SN33). Every line passes straight through, CC1 to CC1 and CC2 to CC2, so the far end negotiates
power and orientation as if plugged in itself; the data pair carries a TPD2E2U06 at the pocket, VBUS a 24 V TVS (a PD
charger may offer 20 V). The pocket's glow LED (panel_lights OUT14 / OUT15) is fed from the face board on J3.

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
               dnp=False, ds="https://gct.co/files/drawings/usb4120.pdf", group="1 Sockets"),
    "J2": dict(sym="USB_C_Receptacle_USB2.0_16P", value="USB-C back - GCT USB4105-GF-A",
               fp="Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal", nets=dict(USBC),
               note="the cable's socket: the driver's board to the stereo's rear USB-C (P267), the passenger's to the charger "
                    "module (P268) - a short C-to-C lead either way; KiCad's footprint and model from GCT's drawing",
               dnp=False, ds="https://gct.co/files/drawings/usb4105.pdf", group="1 Sockets"),
    "U1": dict(sym="TPD2E2U06", value="TPD2E2U06DCKR", fp="Package_TO_SOT_SMD:SOT-323_SC-70",
               nets={"1": "DP", "2": "DN", "3": "GND"},
               note="the data pair's ESD clamp at the pocket (TI, 00-CAR S-657: 1 IO1, 2 IO2, 3 GND); no VBUS pin, so a 20 V PD "
                    "contract cannot reach it", dnp=False, ds="https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf", group="2 Protection"),
    "D1": dict(sym="D_TVS_Uni", value="SMAJ24A", fp="Diode_SMD:D_SMA", nets={"1": "VBUS", "2": "GND"},
               note="VBUS clamp: 24 V stand-off over a 20 V PD contract, 38.9 V clamping under the sockets' 48 V - confirm the part",
               dnp=False, ds="", group="2 Protection"),
    "C1": dict(sym="C", value="100nF 50V", fp="Capacitor_SMD:C_0603_1608Metric", nets={"1": "VBUS", "2": "GND"},
               note="at the pocket", dnp=False, ds="", group="2 Protection"),
    "LED1": dict(sym="LED", value="APT1608SGC - pocket glow", fp="LED_SMD:LED_0603_1608Metric",
                 nets={"1": "GLOW_K", "2": "GLOW_A"},
                 note="Kingbright APT1608SGC 568 nm, lighting the pocket from inside (panel_lights OUT14 the driver's, OUT15 "
                      "the passenger's)", dnp=False, ds="", group="3 Glow"),
    "J3": dict(sym="Conn_01x02", value="glow lead from the face board",
               fp="Connector_PinHeader_1.27mm:PinHeader_1x02_P1.27mm_Vertical_SMD_Pin1Left",
               nets={"1": "GLOW_A", "2": "GLOW_K"},
               note="two SMD pads (the 1.27 mm SMD header's land pattern, no header fitted): a thin twisted pair soldered here, ending in the JST SH plug of the face board's J3 (driver) or J4 "
                    "(passenger): 1 +5V_PNL, 2 the IS31FL3236A channel's sink (Y102: no room for a connector on this board)",
               dnp=False, ds="", group="3 Glow"),
}
