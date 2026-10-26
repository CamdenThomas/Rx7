/*
 * channels.h — PMU channel table for the simulator
 *
 * ============================================================
 *  HAND-SYNCED from 02-PROJECTS/02-electrical/data/pins.csv (name, est_a,
 *  enable_a, enable_basis, inrush_x, inrush_ms, state) on 2026-10-25, Y144
 *  (D-815: the FRB's relays cut - O5 feeds the pump, O7 / O11 the comfort
 *  feeds, O15 the starter's S, O19 / O20 the releases; O21 spare. D-666:
 *  BP_ECU and FAN_RLY live). The v2 generator is archived (D-311) and v3 has
 *  none: when a pin row changes, change it here by hand and re-run
 *  tests/run.sh - section 14 holds the inrush figures to logic.csv. The pins
 *  table wins over this file.
 * ============================================================
 *
 * Units: 0.01 A, matching CAN 0x130 and cluster_core.h.
 * inrush: multiplier x10 applied for inrushMs after switch-on.
 * limit:  the electrical build's enable-at value for the channel (its soft
 *         fuse — measured where enable_basis says so, else the cap). The real
 *         PMU output stays DISABLED until measured — this table only drives
 *         the simulator and the diagnostics page.
 */

#ifndef CHANNELS_H
#define CHANNELS_H

#include <stdint.h>

enum ChSrc : uint8_t { EST = 0, MEASURED = 1, DEAD = 2, RESERVED = 3 };

struct ChannelSpec {
    const char *name;
    uint16_t    steady;      /* 0.01 A                        */
    uint16_t    limit;       /* 0.01 A soft fuse, provisional */
    uint8_t     inrushX10;   /* multiplier x10 -> 100 = 10.0x */
    uint16_t    inrushMs;
    ChSrc       src;
};

/* ---- O1..O24 ---- */
static const ChannelSpec CH[24] = {
/*  name            steady  limit  inX10   ms   source      */
  { "MOTOR BUS",           950,   2500,   70,  400, EST      }, /* O1  enable-at 25.0 A */
  { "HEAD LOW",            740,   1300,   30,  200, EST      }, /* O2  enable-at 13.0 A */
  { "HEAD HIGH",           890,   1300,   30,  200, EST      }, /* O3  enable-at 13.0 A */
  { "DEFOG",              1150,   2500,   13, 2000, EST      }, /* O4  enable-at 25.0 A */
  { "FUEL PUMP",          1200,   2500,   30,  150, EST      }, /* O5  the Walbro 255 direct (D-683, D-815): est 12 A, enable-at 25 A */
  { "TAIL PARK",           590,    750,  100,  100, MEASURED }, /* O6  meas 4.4 (LD02) + the illumination bus 1.5 (LD06); enable-at 7.5 A */
  { "COMFORT 1",           800,   1000,   20,  200, EST      }, /* O7  D-815: DP-DCU-A 1, soft-fused 10 A (was BRAKE - hardwired on F43 since D-679) */
  { "WIPE LOW",            400,   1300,   70,  300, EST      }, /* O8  enable-at 13.0 A */
  { "WIPE HIGH",           550,   1300,   70,  300, EST      }, /* O9  enable-at 13.0 A */
  { "ACCESSORY",          1000,   1300,   20,  100, EST      }, /* O10 enable-at 13.0 A */
  { "COMFORT 2",           750,   1000,   20,  200, EST      }, /* O11 D-815: DP-DCU-A 3, soft-fused 10 A (was HORN - K17 since D-690) */
  { "IGNITION",           1400,   2500,   20,  100, EST      }, /* O12 the BP coil pack, est 14 A (SP-1895) */
  { "BP ECU",              500,   1000,   20,  100, EST      }, /* O13 D-666: the injectors, the idle and purge valves on DP-JMP 2 */
  { "FAN RLY",              20,    700,   20,   50, EST      }, /* O14 the radiator fan relay's coil (engine HO02) */
  { "STARTER",            1200,   2500,   30,  100, EST      }, /* O15 D-815: the solenoid's S terminal - confirm, CK38 (was COMFORT, K16's coil) */
  { "BLOWER",             1500,   2500,   80,  600, EST      }, /* O16 enable-at 25.0 A - the motor arrives with the luxury package (LP17) */
  { "TURN L",              420,    450,  100,  100, MEASURED }, /* O17 measured */
  { "TURN R",              420,    450,  100,  100, MEASURED }, /* O18 measured */
  { "HATCH REL",           500,    700,   20, 1000, EST      }, /* O19 D-815: the hatch solenoid, a 1.5 s one-shot - confirm, CK20 (was REVERSE - F46 since D-690) */
  { "FUELDOOR REL",        500,    700,   20, 1000, EST      }, /* O20 D-815: the fuel-door solenoid - confirm, CK20 (was INTERIOR - the O6 tap since D-687) */
  { "SPARE 21",              0,    700,   10,    0, RESERVED }, /* O21 CAPPED since D-815 (was START RLY, K9's coil) */
  { "KEEP ALIVE",           20,    700,   20,    0, EST      }, /* O22 enable-at 7.0 A */
  { "A15 IN",                0,    700,   10,    0, RESERVED }, /* A15 occupies O23 */
  { "A16 IN",                0,    700,   10,    0, RESERVED }, /* A16 occupies O24 */
};

/* Channel indices, so the model reads like the schedule rather than
 * like an array of magic numbers. O23/O24 are configured as inputs A15/A16. */
enum {
  O1_MOTOR, O2_HEAD_LO, O3_HEAD_HI, O4_DEFOG, O5_FUEL, O6_TAIL,
  O7_COMFORT1, O8_WIPE_LO, O9_WIPE_HI, O10_ACC, O11_COMFORT2, O12_IGN,
  O13_BP_ECU, O14_FAN_RLY, O15_STARTER, O16_BLOWER,
  O17_TURN_L, O18_TURN_R, O19_HATCH, O20_FUELDOOR,
  O21_SPARE, O22_KEEPALIVE, O23_SPARE, O24_SPARE
};

/* How many channel currents are still guesses. Printed at boot so the
 * number in front of you is never mistaken for measured data. */
inline int estimatedChannelCount() {
    int n = 0;
    for (int i = 0; i < 24; i++) if (CH[i].src == EST) n++;
    return n;
}

#endif /* CHANNELS_H */
