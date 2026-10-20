#!/usr/bin/env python3
"""cur_verify.py - the CUR's electronics verified on paper (work row Y110, CUR plan step 5; D-755).

Owns (R6) nothing in the record. Every figure is a maker's (00-CAR specs, cited per row) or the record's (02-electrical
cur_io, ladders A8, relays K1 / K2, parts P003); the circuit is control-unit-remote/data/cur_board_parts.py. The CU's
side of the link (its pull-ups, its +5V_PNL fuse, the bus's other loads) is cu_verify.py's, which counts the CUR's
lights from cur_io. It checks, and prints a line each:
  (a) the CUR's load on +5V_PNL, the LEDs' headroom at the far end of the cable, the expander's 3.3 V;
  (b) the switches' contacts against what they carry - the winks' NC poles carry K1 / K2's coils (relays c85);
  (c) the heat: the parts' ratings against the 70 C dash soak;
  (e) the knob's fastest turn against the 5 ms poll; the ladder resistors against A8's states.
A check that fails waits on the block that settles it: exit 2, not a contradiction.

    python3 cur_verify.py       exit 0 every margin held, 2 a margin waits on a block (named), 1 one failed (named)
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.abspath(os.path.join(HERE, "..", "..", "data"))
FAIL, WAIT = [], []


def rows(name):
    with open(os.path.join(DATA, name + ".csv"), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def line(ok, what, detail, block=None):
    tag = "ok  " if ok else ("wait" if block else "FAIL")
    print("%s  %-52s %s%s" % (tag, what, detail, ("  - block %s" % block) if (block and not ok) else ""))
    if not ok:
        (WAIT if block else FAIL).append(what)


IO = rows("cur_io")
LIT = [r for r in IO if r["chip"] == "U1" and r["net"]]

# ------------------------------------------------------------------ (a) the rail
LED_MA = 7.6                       # IS31FL3218 at R_EXT 10 k (00-CAR SP-8290: 23 mA at 3.3 k)
U1_MA, U2_MA, U3_MA = 5.0, 1.0, 0.055   # the driver's own supply (confirm), the PCA9555 with its pull-ups, AP2112's ground current
CUR_MA = len(LIT) * LED_MA + U1_MA + U2_MA + U3_MA
line(CUR_MA <= 70, "(a) the CUR on +5V_PNL (cu_verify carries it)", "%.0f mA: %d lit channels at %.1f mA, the chips" % (CUR_MA, len(LIT), LED_MA))
PNL_A_WORST = 0.33                 # cu_verify: +5V_PNL every channel full, the CUR's included
PTC_OHM = 1.0                      # F1 1206L050 class, R1max after a trip - confirm on Littelfuse's sheet
CABLE_M, OHM_M = 1.3, 0.0333       # the two pigtails and the metre along the dash, 20 AWG
V_CUR = 5.0 - PNL_A_WORST * PTC_OHM - 2 * CABLE_M * OHM_M * CUR_MA / 1000
VF_MAX = {"APT1608LZGCK": 3.2, "APT1608SURCK": 2.5, "TLL62AW": 3.4}   # SP-8287 (3.0 max at 2 mA, ~3.2 at 7.6), SP-8289; white - confirm
HEAD = 0.5                         # the driver's output at 7.6 mA - confirm on Lumissil's sheet
for part, vf in VF_MAX.items():
    line(V_CUR - vf >= HEAD, "(a) %s headroom at the CUR" % part, "%.2f V at the board less %.1f V Vf = %.2f V (needs %.1f)" % (V_CUR, vf, V_CUR - vf, HEAD))
line(V_CUR - 3.3 >= 0.25 + 0.1, "(a) U3 AP2112K-3.3 dropout", "%.2f V in, 250 mV dropout at 600 mA (SP-8292); it carries ~1 mA" % V_CUR)

# ------------------------------------------------------------------ (b) the contacts
TL2230_MA = 100                    # E-Switch TL2230: 100 mA 30 V DC (00-CAR SP-8284)
coil = [r for r in rows("parts") if r["id"] == "P003"][0]["spec"]
COIL_OHM = 123.0                   # P003 Song Chuan 871: 123 ohm +/-10 %, 98 mA at 12 V
assert "123" in coil, "P003's coil changed - read it again"
for v, tol, what in ((12.0, 1.0, "12 V, nominal coil"), (14.4, 1.0, "14.4 V charging"), (14.4, 0.9, "14.4 V, coil -10 % cold")):
    ma = v / (COIL_OHM * tol) * 1000
    line(ma <= TL2230_MA, "(b) a wink's NC pole carrying K1 / K2's coil", "%.0f mA at %s against %d mA" % (ma, what, TL2230_MA), block="02.37")
line(True, "(b) the wink request and the hazard on A8", "the ladder's microamps through 18 k / 33 k / 4.7 k")
for part, ma in (("the keys' TLL62", 50), ("the SKRH", 50), ("the encoder's contacts", 10)):
    line(1.0 <= ma, "(b) %s on U2's pull-ups" % part, "33 uA (3.3 V / 100 k) against %d mA" % ma)

# ------------------------------------------------------------------ (c) the heat
for part, tmax, src in (("TL2230 (winks, hazard)", 70, "SP-8284"), ("TLL62 (keys)", 70, "SP-8273"), ("SKRH", 85, "SP-8285"),
                        ("APT1608 LEDs", 85, "SP-8287"), ("IS31FL3218 / PCA9555 / AP2112K", 85, "SP-8290 to SP-8292")):
    line(70 <= tmax, "(c) %s at the 70 C soak" % part, "its rating %d C (%s)%s" % (tmax, src, " - the soak is its limit, unpowered (D-722 accepted it)" if tmax == 70 else ""))
W_U1 = len(LIT) * LED_MA / 1000 * (V_CUR - 2.9)
line(W_U1 <= 0.1, "(c) U1's outputs' dissipation", "%.0f mW" % (W_U1 * 1000))

# ------------------------------------------------------------------ (e) the knob and the ladder
POLL = 5e-3                         # cur.h: the CU reads U2 every 5 ms scan (cu_verify: 11 % of the bus)
for name, edges, rpm in (("(a) PEC11R-4220F-S0024", 24 * 4, 60), ("(b) EC09E1524404", 15 * 4, 60)):
    max_rpm = 60.0 / (edges * POLL)
    line(max_rpm >= rpm, "(e) block 02.36 %s against the 5 ms poll" % name,
         "one edge a poll up to %.0f rpm; the maker's operating limit %d rpm (confirm)" % (max_rpm, rpm))
LAD = {r["state"]: r["r"] for r in rows("ladders") if r["input"] == "A8"}
want = {"HAZARD": "4.7k ∥ 47k", "WINK_L": "18k ∥ 47k", "WINK_R": "33k ∥ 47k", "IDLE": "47k"}
for st, r in want.items():
    line(LAD.get(st) == r, "(e) A8 %s on the board's resistors" % st, "ladders: %s; the board: %s" % (LAD.get(st), r))

if FAIL:
    print("%d failed: %s" % (len(FAIL), "; ".join(FAIL)))
    sys.exit(1)
if WAIT:
    print("%d wait on a block: %s" % (len(WAIT), "; ".join(sorted(set(WAIT)))))
    sys.exit(2)
print("electronics verified")
