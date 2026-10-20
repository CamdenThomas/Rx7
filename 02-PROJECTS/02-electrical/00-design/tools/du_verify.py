#!/usr/bin/env python3
"""du_verify.py - the Display Unit's electronics verified on paper (work row Y119, DU plan step 6; D-745).

Owns (R6) nothing in the record. Every figure is a maker's (00-CAR specs, cited per row), the record's (02-electrical
icu_channels IC12 / IC13, cavities DP-ICU-B / -C) or the mock-up's (display-unit/data/du_assembly_params.py, the
box's size and its vents); the circuit is display-unit/data/du_carrier_parts.py. It checks, and prints a line each:
  (a) each rail's load against its converter or fuse;
  (b) each loaded connector pin against its maker's rating;
  (c) the heat: what the thin sealed box dissipates, its air rise with the hidden vents (D-720), each bought board's
      rating against that air - running in a 50 C dash, at the kit's worst draw, with and without the firmware's
      thermal dimming (Y120);
  (d) the radio's antenna against the metal round it;
  (e) the buses: CAN2's stub and loading, the BT817's SPI over its ribbon.
The kit's draw (2.5 A, IC13's basis) and the ME817EV's (0.35 A) are not measured: V-084 reads both on the bench.

    python3 du_verify.py        exit 0 every margin held, 1 one failed (named)
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("p", os.path.join(os.path.dirname(HERE), "display-unit", "data",
                                                                "du_assembly_params.py"))
U = importlib.util.module_from_spec(spec)
spec.loader.exec_module(U)
P = U.P
FAIL = []


def line(ok, what, detail):
    print("%s  %-52s %s" % ("ok  " if ok else "FAIL", what, detail))
    if not ok:
        FAIL.append(what)


# ------------------------------------------------------------------ (a) the rails
TEENSY_MA = 100            # Teensy 4.1 at 600 MHz (PJRC)
TCAN_MA = 70               # TCAN1042 VCC dominant, TI's maximum
ME817_MA = 350             # the ME817EV through CN8's 5 V: the BT817, its flash and regulators - confirm (V-084)
BRIDGE_MA = 200            # the HDMI bridge (P119): the TFP410 and the HDMI's 5 V pin, its README
RADIO_MA, RADIO_PEAK = 120, 300   # the XIAO ESP32-C3: BLE scanning, average and peak (IC12)
IMU_MA = 1
V5 = TEENSY_MA + TCAN_MA + ME817_MA + BRIDGE_MA + RADIO_MA + IMU_MA
V5_PEAK = V5 - RADIO_MA + RADIO_PEAK
line(V5 <= 0.6 * 1500, "(a) +5V from the LMR36015 (1.5 A), running", "%.0f mA, %.0f %%" % (V5, V5 / 15.0))
line(V5_PEAK <= 0.8 * 1500, "(a) +5V at the radio's scan peak", "%.0f mA, %.0f %%" % (V5_PEAK, V5_PEAK / 15.0))
L12 = V5 * 5.0 / 0.85 / 12.0
line(L12 <= 0.5 * 3000, "(a) logic 12 V on the O10 tap (3 A of its share)", "%.0f mA" % L12)
KIT_A = 2.5                # the kit's 12 V at full backlight: IC13's basis (the 900-1000-nit bar and its scaler), confirm
F1_HOT = 4.0 * 0.80        # F1 4 A 1206 at 70 C: about 80 % (a thin-film fuse's derating, confirm against the part)
line(KIT_A <= 0.85 * F1_HOT, "(a) the kit's 12 V against F1 (4 A, 70 C)", "%.1f A against %.1f A hot" % (KIT_A, F1_HOT))
line(KIT_A <= 0.8 * 5.0, "(a) the kit's 12 V against F16 (5 A)", "%.1f A" % KIT_A)

# ------------------------------------------------------------------ (b) the connector pins
# Micro-Fit 3.0 with 43030 terminals on 20 AWG: 4.5 A at 24 circuits (Molex PS-43045, 30 C rise) - fewer circuits carry
# more, so 4.5 A holds for the 12-way and the 2-way. DT size 16 13 A. JST XH 3 A. An IDC contact 1 A.
PINS = [
    ("DP-ICU-B 2 / J1 2 the kit's 12 V", KIT_A, 13.0, 4.5, "DT 16 13 A; Micro-Fit 4.5 A"),
    ("DP-ICU-B 3 / J1 3 ground (both feeds return)", KIT_A + L12 / 1000, 13.0, 4.5, "DT 16 13 A; Micro-Fit 4.5 A"),
    ("DP-ICU-B 1 / J1 1 logic 12 V", L12 / 1000, 13.0, 4.5, "DT 16 13 A; Micro-Fit 4.5 A"),
    ("J2 the kit's lead (2-way Micro-Fit)", KIT_A, 4.5, 4.5, "Micro-Fit 4.5 A"),
    ("J6 the bridge's 5 V (JST XH)", BRIDGE_MA / 1000, 3.0, 3.0, "XH 3 A"),
    ("J4 10 the ME817EV's 5 V (one IDC contact)", ME817_MA / 1000, 1.0, 1.0, "IDC 1 A"),
]
for where, amps, outer, inner, basis in PINS:
    r = min(outer, inner)
    line(amps <= 0.8 * r, "(b) " + where, "%.2f A against %s (%.0f %%)" % (amps, basis, amps / r * 100))

# ------------------------------------------------------------------ (c) the heat
LIGHT_OUT = 0.15           # the share of the kit's power that leaves through the glass as light
KIT_W = 12.0 * KIT_A * (1 - LIGHT_OUT)
REST_W = (V5 / 1000) * 5.0 / 0.85 + 0.6 * L12 / 1000      # the 5 V loads, the buck's loss and D23
SWITCH_W = KIT_A ** 2 * (0.020 + 0.020 + 0.015)           # Q5, Q1 (SQD50P06 class, 20 mOhm hot) and F1
total = KIT_W + REST_W + SWITCH_W
case_w = (P["DISP_W"] + 2 * (P["SIDE_ROOM"] + P["WALL"])) / 1000.0
case_h = (P["DISP_H"] + 2 * (P["TOP_ROOM"] + P["WALL"])) / 1000.0
case_d = 0.0426                                         # the mock-up's depth behind the face (Y116)
AREA = 2 * (case_w * case_h + case_w * case_d + case_h * case_d)
H_SKIN = 10.0               # still air with radiation, W/m2K, the box as one uniform skin (as the CU's, Y100)
n, sw, sl = P["VENTS"]
A_V = n * sw * sl * 1e-6    # one wall's slots; the same in the top wall and the bottom (a chimney through the box)
K_V = 0.6 * A_V * math.sqrt(2 * 9.81 * case_h / 330.0) * 1.06 * 1007   # W per K^1.5: buoyant flow through two vents


def rise(watts, vents=True):
    lo, hi = 0.0, 200.0
    for _ in range(60):
        mid = (lo + hi) / 2
        out = H_SKIN * AREA * mid + (K_V * mid ** 1.5 if vents else 0.0)
        lo, hi = (mid, hi) if out < watts else (lo, mid)
    return lo


DIM = 0.6                   # the firmware's thermal step: the backlight to 60 % above 60 C inside (Y120)
dimmed = total - KIT_W * (1 - DIM)
print("     (c) %.1f W inside at the kit's worst draw (%.1f W the kit, %.1f W the rest); the skin %.3f m2, vents %d x %g x %g mm"
      % (total, KIT_W, REST_W + SWITCH_W, AREA, n, sw, sl))
AMB = 50.0                  # running in the dash with the sun on it and the climate off
sealed = AMB + rise(total, False)
vented = AMB + rise(total)
held = AMB + rise(dimmed)
print("     (c) inside air at a 50 C dash: sealed %.0f C; with the vents %.0f C; vents and thermal dimming %.0f C" % (sealed, vented, held))
if sealed > 65.0:
    print("     (c) sealed, the box runs too hot for its consumer boards: D-720's hidden vents are used, and the dimming")
BOUGHT = [("the scaler and the LVDS converter (consumer boards, 0-70 C)", 70), ("the ME817EV (0-70 C, confirm)", 70),
          ("the HDMI bridge (TFP410 0-70 C)", 70), ("the HannStar panel (-30-85 C, SP-8279)", 85),
          ("the XIAO ESP32-C3 (-40-85 C)", 85), ("the Teensy 4.1 (its die 95 C at the air plus 10 K)", 85)]
for name, tmax in BOUGHT:
    line(held <= tmax - 5, "(c) %s" % name.split(" (")[0], "air %.0f C against %d C %s" % (held, tmax, name[name.find("("):]))
line(vented <= 70, "(c) the vents alone at the worst draw, before dimming", "air %.0f C against the consumer boards' 70 C" % vented)

# ------------------------------------------------------------------ (d) the antenna
# 2.4 GHz: keep an FPC antenna 10 mm or more from copper and metal planes (Seeed's note, SP-8282); on the case's right
# wall it stands edge-on to the boards and the panel's back, the LVDS converter's edge the nearest metal
conv = next(b for b in P["BOARDS"] if b[0] == "LVDS converter")
GAP = P["DISP_W"] + P["SIDE_ROOM"] - (conv[6] + conv[2])     # the right wall's inside to the converter's edge
line(GAP >= 10.0, "(d) the antenna's clearance to metal", "%.0f mm (10 mm wanted) - on the right wall, edge-on" % GAP)

# ------------------------------------------------------------------ (e) the buses
STUB = math.dist((0, 0, 0), P["HARNESS_FROM"]) / 1000 + (P["TRUNK_L"] + P["LEG_B_L"]) / 1000
T_RISE = 25e-9              # TCAN1042's fastest bus edge (TI SLLSEZ5: about 25 ns at the dominant edge)
L_CRIT = T_RISE * 2.0e8 / 3.0
line(STUB <= L_CRIT, "(e) CAN2's DU stub (tail and pigtail)", "%.2f m against %.2f m (a third of an edge's travel)" % (STUB, L_CRIT))
line(4 <= 30, "(e) CAN2's nodes: PMU, ECU, CU, DU", "4 nodes; terminated at its two ends, not in the DU (D-346)")
SPI_HZ = 20e6               # bt817.h, 20 MHz single SPI (the BT817 to 30)
RIB = 0.15                  # the 16-way ribbon from the carrier's J4 to CN8, about 150 mm (the mock-up's run)
EDGE = 2.0e-9               # the Teensy's fast-slew edge
line(RIB * 1.4 / 2.0e8 * 2 < 0.1 / SPI_HZ, "(e) the BT817's SPI over its ribbon", "%.1f ns round trip against a %.0f ns bit; "
     "33 R at the Teensy damps the %.0f ns edges" % (RIB * 1.4 / 2.0e8 * 2e9, 1e9 / SPI_HZ, EDGE * 1e9))

print("%d check(s) failed: %s" % (len(FAIL), "; ".join(FAIL)) if FAIL else "electronics verified")
sys.exit(1 if FAIL else 0)
