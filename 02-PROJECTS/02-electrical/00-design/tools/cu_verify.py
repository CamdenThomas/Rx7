#!/usr/bin/env python3
"""cu_verify.py - the Control Unit's electronics verified on paper (work row Y100, CU plan step 5; D-733).

Owns (R6) nothing in the record: every figure below is a part's maker's (00-CAR specs / sources, cited per row) or
the record's (02-electrical loads LD18, panel_lights, panel_ribbon, cavities, cur_io), and the circuit is the part lists the
sheets are drawn from (control-unit/data/cu_*_parts.py). It checks, and prints a line per check:
  (a) each rail's worst load against its converter or fuse, with margin;
  (b) each loaded connector pin's worst current against its maker's derating at the circuit count;
  (c) the heat: each part's dissipation at its worst load, the sealed case's air rise, each part's temperature
      against its rating - at a 70 C soak with nothing on, and running in a 50 C stack;
  (e) the buses: I2C rise time, sink current and per-scan load; the screen's SPI and its frame time.
(d), the load dump and the feeds, is the ngspice deck sim/cu_comfort_feeds.cir; (f), the review against the rulings,
is the decision that closes Y100.

    python3 cu_verify.py        exit 0 every margin held, 1 one failed (named)
"""
import sys

FAIL = []


def line(ok, what, detail):
    print("%s  %-46s %s" % ("ok  " if ok else "FAIL", what, detail))
    if not ok:
        FAIL.append(what)


# ------------------------------------------------------------------ (a) the rails
# 5 V logic: the LMR36015-Q1 (1.5 A, S-479) from logic 12 V (F22 3 A)
TEENSY_MA = 100            # Teensy 4.1 at 600 MHz, PJRC's figure (~100 mA), its own 3.3 V loads inside it
TCAN_MA = 70               # TCAN1042 VCC dominant, TI's maximum
LED_MA = 7.6               # IS31FL3236A / IS31FL3218 at R_EXT 10 k (P192, the face board's R1)
FACE_LIT_ALL = 28          # panel_lights: 28 lit channels
FACE_LIT_REAL = 22         # a seat's dots are heat or cool, never both (D-073): 3 of its 6 at most
BACKLIGHT_MA = (5.0 - 3.0) / 47.0 * 1000   # the screen's LEDs through R4 47 R (SP-8276: 3.0 V typical)
U2_MA = 9                  # the face's driver's own supply
import csv as _csv
import os as _os
with open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "..", "data", "cur_io.csv"), newline="", encoding="utf-8") as _f:
    CUR_LIT = sum(1 for r in _csv.DictReader(_f) if r["chip"] == "U1" and r["net"])
CUR_MA = CUR_LIT * LED_MA + 6   # the CUR board: its lit channels (cur_io, D-753), its driver and expander (cur_verify.py)
PNL_ALL = FACE_LIT_ALL * LED_MA + BACKLIGHT_MA + U2_MA + CUR_MA
PNL_REAL = FACE_LIT_REAL * LED_MA + BACKLIGHT_MA + U2_MA + CUR_MA
PTC_HOLD_70C = 0.5 * 0.70  # F1 1206L050 class: 0.5 A hold at 23 C, about 70 % at 70 C (Littelfuse's derating curve, confirm)
line(PNL_REAL / 1000 <= 0.85 * PTC_HOLD_70C, "(a) +5V_PNL against F1 at 70 C",
     "%.0f mA real (%.0f every channel full) against %.0f mA hold" % (PNL_REAL, PNL_ALL, PTC_HOLD_70C * 1000))
V5 = TEENSY_MA + TCAN_MA + PNL_ALL
line(V5 <= 0.6 * 1500, "(a) +5V from the LMR36015 (1.5 A)", "%.0f mA worst, %.0f %%" % (V5, V5 / 15.0))
SCREEN_VDD_MA, EXP_MA, ADC_MA = 10, 2, 0.3     # SP-8276; TCA9539 x2; ADS1115
V33 = SCREEN_VDD_MA + EXP_MA + ADC_MA + 5
line(V33 <= 0.5 * 250, "(a) +3V3 from the Teensy's regulator (250 mA)", "%.0f mA beyond the Teensy itself" % V33)
L12 = V5 * 5.0 / 0.85 / 12.0 + 2 * 100        # the buck's input at 85 %, plus one window pair's two coils (0.1 A each)
line(L12 <= 0.5 * 3000, "(a) logic 12 V against F22 (3 A)", "%.0f mA" % L12)
SERVO_A = 2.5 + 3 * 0.01   # one servo stalled (servo_stall 1-2.5 A), three idle (F-017: one moves at a time)
line(SERVO_A <= 0.6 * 5.0, "(a) +5V_SERVO from the TPS54560B (5 A)", "%.2f A, %.0f %%" % (SERVO_A, SERVO_A / 5 * 100))
SEAT_A, MH_A, MIR_A = 5.0, 3.0, 1.0           # LD18: a seat 5 A heat or cool; the mirror heat 3 A; the mirror drive under 1 A
SERVO_IN_A = SERVO_A * 5.0 / 0.9 / 11.0       # at 11 V, the engine off
FEED1 = SEAT_A + MH_A
FEED2 = SEAT_A + SERVO_IN_A + MIR_A
line(FEED1 <= 0.8 * 10, "(a) comfort feed 1 against F48 (10 A)", "%.1f A, %.0f %%" % (FEED1, FEED1 * 10))
line(FEED2 <= 0.8 * 10, "(a) comfort feed 2 against F49 (10 A)", "%.1f A, %.0f %%" % (FEED2, FEED2 * 10))
D3_A = SERVO_IN_A + MIR_A
line(D3_A <= 0.6 * 5.0, "(a) D3 B560C (5 A) - the servo buck and the mirror drive", "%.2f A" % D3_A)
CHG_A = 30.0 / 0.90 / 11.0                    # P268: a 30 W PD module at 90 % from 11 V
line(CHG_A <= 0.8 * 5, "(a) the charger against F47 (5 A)", "%.2f A" % CHG_A)

# ------------------------------------------------------------------ (b) the connector pins
# DRC size-16 contacts 13 A (Deutsch DRC, P275). Micro-Fit 3.0 24-circuit wire-to-board, 30 C rise (Molex PS-43045
# rev N 4.2): 20 AWG 4.5 A. Mini-Fit Jr with 45750 HCS terminals on 16 AWG: 13 A a circuit (Molex's housing drawings).
PINS = [  # (where, worst amps, rating, what rating)
    ("DP-DCU-A 1 / J3 1 feed 1", FEED1, 13.0, "DRC 16 13 A; Mini-Fit HCS 13 A"),
    ("DP-DCU-A 3 / J3 3 feed 2", FEED2, 13.0, "DRC 16 13 A; Mini-Fit HCS 13 A"),
    ("DP-DCU-A 2 / 4 the returns", max(FEED1, FEED2), 13.0, "as the feeds"),
    ("DP-DCU-A 5-8 a seat line on its DRC 16", SEAT_A, 13.0, "DRC 16 13 A"),
    ("J1 5-8 + 1-4 a seat line on two Micro-Fit pins", SEAT_A / 2, 4.5, "Micro-Fit 24-way 20 AWG 4.5 A"),
    ("DP-DCU-A 9 / J1 9 the mirror heat", MH_A, 4.5, "Micro-Fit 4.5 A"),
    ("DP-DCU-A 10-13 / J1 the mirror lines", MIR_A, 4.5, "Micro-Fit 4.5 A"),
    ("DP-DCU-B 5 / 6 the servo rail", SERVO_A, 4.5, "Micro-Fit 4.5 A"),
    ("DP-DCU-B 19 / 20 the charger", CHG_A, 4.5, "Micro-Fit 4.5 A"),
    ("DP-DCU-B 11 the dash lamps' return", 1.5, 4.5, "Micro-Fit 4.5 A (SN31 1.5 A)"),
    ("DP-DCU-A 18 / 19 logic 12 V and ground", L12 / 1000, 4.5, "Micro-Fit 4.5 A"),
]
for where, amps, rating, basis in PINS:
    line(amps <= 0.8 * rating, "(b) " + where, "%.2f A against %s (%.0f %%)" % (amps, basis, amps / rating * 100))

# ------------------------------------------------------------------ (c) the heat
# Dissipation at the worst continuous load, W. Rds and Vf at a hot junction.
PARTS_W = [
    ("U18 / U19 BTS7008-2EPA (a seat 5 A, 16 mOhm at 150 C, SP-8277)", 2 * SEAT_A ** 2 * 0.016, 150, 30.9),
    ("U9 BTT6050-1ERA (the mirror heat 3 A, 100 mOhm hot)", MH_A ** 2 * 0.100, 150, 40.0),
    ("U1 LMR36015 (the 5 V rail at 85 %)", V5 / 1000 * 5.0 * (1 / 0.85 - 1), 150, 60.0),
    ("U2 TPS54560B (the servo rail idle, 30 mA)", 0.05, 150, 40.0),
    ("D1 SL310A (the logic feed)", 0.5 * L12 / 1000, 150, 75.0),
    ("Teensy 4.1 (100 mA at 5 V)", 0.5, 95, 20.0),
    ("U2 IS31FL3236A on the face (22 lit at 7.6 mA, 3 V across)", FACE_LIT_REAL * LED_MA / 1000 * 3.0, 125, 35.0),
    ("R4 the backlight's 47 R", (BACKLIGHT_MA / 1000) ** 2 * 47, 155, 0.0),
    ("the charger module at 30 W, 90 %", 30.0 * (1 / 0.90 - 1), 85, 0.0),
    ("U17 BTS3011TE the dash lamps 1.5 A, 22 mOhm hot", 1.5 ** 2 * 0.022, 150, 50.0),
    ("U11, U10, U12, U13, U15, U3 and the passives", 0.3, 125, 0.0),
]
total = sum(p[1] for p in PARTS_W)
# the case: 178 x 25.4 x about 110 deep (CARRIER_D 80 plus the face and the rear), black plastic, still air:
# h about 10 W/m2K with radiation - the whole box's surface as one uniform skin
W, H, D = 0.178, 0.0254, 0.110
AREA = 2 * (W * H + W * D + H * D)
RISE = total / (10.0 * AREA)
print("     (c) %.2f W inside the case at the worst continuous load; its %.3f m2 skin rises %.1f K" % (total, AREA, RISE))
# parked in a 70 C soak the logic stays alive (SN24: constant 12 V, to see a key and wake the PMU): the Teensy and
# its buck only; running, in a 50 C stack (the cabin with its climate off), everything at its worst at once
ALIVE = {"Teensy 4.1 (100 mA at 5 V)": 0.5, "U1 LMR36015 (the 5 V rail at 85 %)": 0.5 * (1 / 0.85 - 1)}
SOAK_RISE = sum(ALIVE.values()) / (10.0 * AREA)
for ambient, rise, alive, label in ((70.0, SOAK_RISE, ALIVE, "a 70 C soak, the logic alive"), (50.0, RISE, None, "running in a 50 C stack")):
    air = ambient + rise
    for name, w, tmax, rth in PARTS_W:
        if alive is not None:
            w = alive.get(name, 0.0)
        tj = air + w * rth
        line(tj <= tmax - 10, "(c) %s - %s" % (label, name.split(" (")[0]), "%.0f C against %d C" % (tj, tmax))
# leaving a soak with everything on, before the cabin cools: the Teensy's die is the part nearest its limit - the
# firmware reads its own die temperature (tempmon) and sheds the face's lights and steps the seats down above 85 C (Y101)
HOT = 70.0 + RISE + 0.5 * 20.0
print("     (c) leaving a 70 C soak with everything on, before the cabin cools: the Teensy's die toward %.0f C (95 C) - "
      "the firmware sheds load above 85 C (Y101)" % HOT)
# the parts rated 70 C on the face (the IPS panel -20..70 operating, SP-8276; the PEL12S -10..70, SP-8271; the
# TLL62 -25..70, SP-8273) see the cabin through the face: held to the cabin, not the case's air
for name, tmax in (("the IPS panel", 70), ("the PEL12S", 70), ("the TLL62", 70)):
    line(70 <= tmax, "(c) %s at the 70 C soak" % name, "its rating %d C - the soak is its limit, unpowered" % tmax)

# ------------------------------------------------------------------ (e) the buses
R_PULL = 1 / (1 / 4700.0 + 1 / 2200.0)          # R51 / R52 4.7 k on the carrier's bus, R102 / R103 2.2 k on the link
C_BUS = 60e-12 + 1.3 * 80e-12 + 4 * 10e-12 + 2 * 3e-12   # the carrier, the link with both pigtails (1.3 m at 80 pF/m), four parts' pins, the CUR's ESD clamp (Y110)
T_RISE = 0.8473 * R_PULL * C_BUS
line(T_RISE <= 1e-6, "(e) I2C rise time at 100 kHz (1000 ns)", "%.0f ns with %.0f ohm and %.0f pF" % (T_RISE * 1e9, R_PULL, C_BUS * 1e12))
I_SINK = 3.3 / R_PULL
line(I_SINK <= 3e-3, "(e) I2C sink current (3 mA)", "%.2f mA" % (I_SINK * 1000))
SCAN = 5e-3
CUR_POLL = 6 * 9 / 100e3                        # the CUR's PCA9555: address + register, restart, address, two bytes
line(CUR_POLL / SCAN <= 0.25, "(e) the CUR's poll each 5 ms scan", "%.2f ms, %.0f %% of the bus" % (CUR_POLL * 1000, CUR_POLL / SCAN * 100))
LIGHTS = (3 + 36 + 3) * 9 / 100e3                # every PWM register and the update register, rarely
line(LIGHTS < 25e-3, "(e) a full lights update against a knob's edge (25 ms)", "%.1f ms" % (LIGHTS * 1000))
SPI_HZ = 30e6                                    # SPI1 at 30 MHz; ST7789's serial write cycle 16 ns minimum (62.5 MHz)
FRAME = 172 * 320 * 16 / SPI_HZ
line(SPI_HZ <= 0.6 * 62.5e6, "(e) the screen's SPI clock", "%.0f MHz against the ST7789's 62.5" % (SPI_HZ / 1e6))
line(FRAME <= 0.05, "(e) a full 172 x 320 frame at 16 bits", "%.1f ms (%.0f frames a second)" % (FRAME * 1000, 1 / FRAME))

print("%d check(s) failed: %s" % (len(FAIL), "; ".join(FAIL)) if FAIL else "electronics verified")
sys.exit(1 if FAIL else 0)
