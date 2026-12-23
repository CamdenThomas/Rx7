/*
 * vehicle_model.h — a 1982 RX-7 that behaves like one
 *
 * Not random numbers. Every value follows the real relationship:
 *   - water temp warms on a curve and holds at thermostat
 *   - oil pressure falls with heat and rises with rpm
 *   - voltage dips on crank, recovers with the alternator
 *   - fuel burns proportional to rpm and load
 *   - turn signal current pulses with the flash
 *   - pop-ups take real time to travel
 *
 * And it switches its outputs by the PMU's rules, held to the record (logic, rules, inputs),
 * as they stand after D-683 / D-686 / D-815 (Y144, 2026-10-25):
 *   - FUEL_PUMP: ignition_on && A5 == PUMP_CMD - the pump is the engine computer's (D-683,
 *     D-815). The model's ECU puts its command on A5: a 3 s prime from ignition_on rising,
 *     while cranking, and while its own oil sender reads pressure; an open or shorted sender
 *     releases it after 5 s continuously (the ECU's OILP, the D-461 / D-485 rules that moved
 *     with it). The PMU only follows A5 while ignition_on; the key kills the pump through that.
 *   - IGNITION: off only after 200 ms of a clean OFF / ACC (D-410)
 *   - ACCESSORY: A16 >= ACC, or ignition_on && engine_running - engine_running is A7, the
 *     alternator's L line live (D-683, D-463)
 *   - COMFORT_1 / COMFORT_2 on O7 / O11: A16 >= RUN, shed with the comfort loads (D-815)
 *   - STARTER on O15: A16 == START && A4 == CRANK_OK, the clutch pedal (D-653, D-815)
 *   - BP_ECU: ignition_on (D-666); FAN_RLY: ignition_on && (ecu_fan_request || ecu_stream_timeout)
 *   - HATCH_REL / FUELDOOR_REL on O19 / O20: the CU's key on 0x400 && vehicle_stopped, a
 *     1.5 s one-shot, refused while moving (D-465's interlock, in the PMU since D-815); with
 *     the key OFF and no speed on the bus the car counts as standing (D-484)
 *   - the voltage shed: COMFORT_1, COMFORT_2, ACCESSORY, DEFOG off after 10 s continuously
 *     below 11.5 V, never counted during START, back above 12.0 V; ACCESSORY never shed
 *     while the engine runs (rules voltage, D-463, D-476)
 *   - KEEP_ALIVE: awake on any wake (the key's ACC or RUN, the A8 stage); off 30 s after the
 *     last change with the key OFF and A8 idle; the hazards hold it awake with no limit
 *     (D-464). The door term and the 30-minute forced sleep are gone (D-686).
 *   - the illumination is the O6 tap (D-687): no channel of its own any more
 * tests/test_suite.cpp sections 14 (the generated vectors) and 15 (the timers) hold it there.
 *
 * That matters because the ICU is meant to display a car, and a display
 * fed by noise proves nothing about whether it reads well.
 *
 * Portable C++. No Arduino headers.
 */

#ifndef VEHICLE_MODEL_H
#define VEHICLE_MODEL_H

#include <stdint.h>
#include "channels.h"

enum KeyPos : uint8_t { K_OFF = 0, K_ACC, K_RUN, K_START };
/* The A15 ladder's five states (ladders A15): HEAD is HEAD_LO. 0x100 byte 3 carries only
 * OFF / PARK / HEAD, so pmu_sim sends HIGH and PASS as HEAD (can_fields 0x100/3). */
enum HeadPos: uint8_t { H_OFF = 0, H_PARK, H_HEAD, H_HIGH, H_PASS };
enum TurnPos: uint8_t { T_OFF = 0, T_LEFT, T_RIGHT, T_HAZARD };
enum WipePos: uint8_t { W_OFF = 0, W_INT, W_LOW, W_HIGH };
enum PopPos : uint8_t { P_DOWN = 0, P_RAISING, P_UP, P_LOWERING };

class Vehicle {
public:
    /* ---- driver inputs ---- */
    KeyPos  key   = K_OFF;
    HeadPos head  = H_OFF;
    TurnPos turn  = T_OFF;
    WipePos wipe  = W_OFF;
    bool    brake = false;         /* the stop lamps are hardwired on F43 (D-679): no channel, only the car's motion */
    bool    horn  = false;         /* K17 from the pad (D-690): no channel, no wake */
    bool    reverse = false;       /* the reverse lamps on F46 from the gearbox switch (D-690): no channel */
    bool    defog = false;         /* the panel key over CAN (logic DEFOG: panel_defog) */
    bool    door  = false;         /* a door open: the dome lamp's own wire, nothing to the PMU (D-686) */
    bool    clutch = true;         /* A4 CRANK_OK - the pedal down; the model's car has it down for a start */
    bool    hatchKey = false;      /* the CU's hatch key held, 0x400 byte 0 b1 (logic HATCH_REL) */
    bool    fueldoorKey = false;   /* the CU's fuel-door key held, 0x400 byte 0 b2 (logic FUELDOOR_REL) */
    bool    ecuFanRequest = false; /* the EMU Black's coolant-fan state, 0x606 (logic FAN_RLY) */
    bool    ecuStreamTimeout = false; /* the ECU's stream gone 500 ms: FAN_RLY reads it as a request */
    int     throttle = 0;          /* 0..100, drives target rpm */

    /* ---- bench injection, as the ladder rig would put it on the pin ---- */
    int     oilInject = -1;        /* a raw count on the ECU's oil sender (B04, bp_devices DV14); -1 = the model's
                                    * own sender. 1023 = an open sender or a broken wire */
    int     a7Inject = -1;         /* a raw count on A7, the alternator's L line; -1 = the model's alternator */
    int     a5Inject = -1;         /* a raw count on A5, the ECU's pump command; -1 = the model's ECU */
    int     voltsInjectX10 = 0;    /* hold the supply here (x10 V); 0 = the model's own */

    /* ---- engine and drivetrain ---- */
    int  rpm = 0;
    int  speedMph = 0;
    bool running = false;
    uint32_t crankMs = 0;

    /* ---- thermal, 0.1 units for resolution ---- */
    int waterCx10  = 180;          /* 18.0 C ambient */
    int oilTempCx10 = 180;
    int oilPressCbar = 0;

    /* ---- electrical ---- */
    int voltsX10 = 124;            /* rested lithium */
    int fuelPctX10 = 720;

    /* ---- attitude ---- */
    int latGx100 = 0, lonGx100 = 0;
    int headingDeg = 0, pitchDeg = 0;

    /* ---- pop-ups ---- */
    PopPos popup = P_DOWN;
    int    popupTravelMs = 0;
    static const int POPUP_TRAVEL = 900;

    /* ---- channel state ---- */
    bool     chOn[24]      = {false};
    uint32_t chOnAtMs[24]  = {0};
    uint16_t chCurrent[24] = {0};
    uint8_t  chState[24]   = {0};      /* 0 off 1 on 2 tripped 3 retry */
    uint32_t chTripAtMs[24]= {0};

    /* ---- the PMU's rules (logic FUEL_PUMP / IGNITION, rules voltage / sleep) and the ECU's ---- */
    static const int OIL_OPEN  = 1000;         /* above: an open sender = ZERO oil pressure (the ECU's rule, was D-461) */
    static const int OIL_SHORT = 20;           /* below: a short = a sender fault, never oil pressure (was D-485) */
    static const int OIL_MIN_COUNT = 700;      /* SIMULATOR PLACEHOLDER, ~217 ohm under a 100 ohm pull-up -
                                                * above SP-787's first mark (196.7 ohm, other-car). The real
                                                * OILP threshold is the ECU's (01-engine TU rows), never entered here */
    static const int A7_LIVE  = 500;           /* at or above: the L line live, the alternator charging (inputs A7) */
    static const int A5_CMD   = 100;           /* below: the ECU's low-side output on = PUMP_CMD (ladders A5) */
    static const uint32_t PRIME_MS      = 3000;    /* the ECU's prime at key-on */
    static const uint32_t OIL_CLEAR_MS  = 5000;    /* the ECU releases the pump after 5 s continuously outside pressure */
    static const uint32_t IGN_OFF_MS    = 200;     /* logic IGNITION: a clean OFF / ACC for 200 ms */
    static const uint32_t RELEASE_MS    = 1500;    /* logic HATCH_REL / FUELDOOR_REL: the one-shot (D-465) */
    static const uint32_t SHED_DELAY_MS = 10000;   /* rules voltage: about 10 s below 11.5 V (D-463) */
    static const int SHED_BELOW_X10   = 115;       /* below 11.5 V */
    static const int SHED_RESTORE_X10 = 120;       /* back above 12.0 V - 0.5 V of hysteresis */
    static const uint32_t SLEEP_QUIET_MS  = 30000;            /* rules sleep: 30 s after the last change */
    static const uint32_t STARVE_MS = 1500;    /* MODEL FIGURE, not a record fact: the engine dies this
                                                * long after the pump stops */

    bool     ignitionOn = false;   /* the IGNITION channel's own state - logic's ignition_on */
    bool     oilOk      = false;   /* the ECU's oil gate: its sender reads pressure */
    bool     ecuPumpCmd = false;   /* what the ECU puts on A5 */
    bool     engineRuns = false;   /* ignition_on && A7 live - logic's engine_running (D-683) */
    bool     shed       = false;   /* the low-voltage shed is in force */
    bool     awake      = false;   /* KEEP_ALIVE (O22) */
    uint32_t primeMs = 0, oilHighMs = 0, ignOffMs = 0, lowVoltMs = 0;
    uint32_t quietMs = 0, starveMs = 0, hatchMs = 0, fueldoorMs = 0;

    /* the count the ECU reads on its oil sender: the injected one, or the model's sender - open
     * below 5 psi, then SP-787's 60 / 110 psi marks on a straight line (other-car, a model only) */
    int oilCount() const {
        if (oilInject >= 0) return oilInject;
        int psi = oilPressCbar * 145 / 1000;               /* 1 bar = 14.5 psi */
        if (psi < 5) return 1023;
        int ohm = 188 - (psi * 772) / 1000;
        if (ohm < 60) ohm = 60;
        return 1023 * ohm / (ohm + 100);
    }
    /* A7, the alternator's L line (D-683): pulled low by the regulator until the alternator
     * charges, then at the supply. The injected count wins. */
    int a7Count() const {
        if (a7Inject >= 0) return a7Inject;
        return running ? 900 : 15;
    }
    /* A5, the ECU's fuel-pump output (D-815): a low-side output, near 0 when on, the 47 k
     * baseline under the pull-up when off. The injected count wins. */
    int a5Count() const {
        if (a5Inject >= 0) return a5Inject;
        return ecuPumpCmd ? 0 : 850;
    }
    /* logic's vehicle_stopped (D-484 in the PMU since 2026-12-23): the ECU's speed on 0x602 while the
     * ignition feeds it, the Display Unit's on 0x200 while the key is ACC or past it; with both silent
     * the key reading OFF is standing. The model used to read its own speed with the ECU off, which hid
     * that the PMU refused every key-off release. */
    bool speedSeen() const { return ignitionOn || key >= K_ACC; }
    bool vehicleStopped() const { return speedSeen() ? speedMph == 0 : key == K_OFF; }

    /* ---- flags ---- */
    bool wOil=false, wTemp=false, wBatt=false, wBrake=false, wFuel=false;
    uint32_t nowMs = 0;
    bool turnPhase = false;            /* flasher on-phase */
    uint32_t lastFlashMs = 0;

    /* ============ the tick ============ */
    void update(uint32_t ms, uint32_t dtMs) {
        nowMs = ms;
        engine(dtMs);
        thermal(dtMs);
        electrical(dtMs);
        motion(dtMs);
        flasher();
        popups(dtMs);
        setChannels(dtMs);
        currents();
        warnings();
    }

private:
    bool     ignWant = false, ignPrev = false;
    bool     hatchPrev = false, fueldoorPrev = false;
    uint8_t  wakePrev = 0;

    /* ---------------- engine ---------------- */
    void engine(uint32_t dt) {
        if (key == K_START) {
            crankMs += dt;
            rpm = 250;                                  /* cranking */
            if (crankMs > 900) running = true;          /* catches */
        } else if (key < K_RUN) {
            crankMs = 0;
        }
        /* it runs on the IGNITION channel (the key, its 200 ms off-delay, a trip) and on fuel:
         * the pump stopped by the ECU's oil gate starves it */
        if (running && key != K_START && chState[O12_IGN] != 1) running = false;
        if (running && chState[O5_FUEL] != 1) {
            starveMs += dt;
            if (starveMs >= STARVE_MS) running = false;
        } else {
            starveMs = 0;
        }

        if (!running) {
            if (key != K_START) rpm -= (int)(dt * 3);
            if (rpm < 0) rpm = 0;
            return;
        }

        /* idle rises when cold - a real cold-idle cam would do this */
        int idle = (waterCx10 < 500) ? 1400 : 850;
        int target = idle + (throttle * 68);
        if (target > 8200) target = 8200;

        /* spin up faster than it spins down, as an engine does */
        int gain = (target > rpm) ? 9 : 5;
        rpm += ((target - rpm) * (int)dt * gain) / 1000;
        if (rpm < 0) rpm = 0;
    }

    /* ---------------- thermal ----------------
     * Fractional accumulators. At 10 ms ticks the per-tick change is far
     * below 1, so plain integer maths truncates it to zero and nothing ever
     * warms up. The regression suite caught exactly that. */
    int32_t accWater = 0, accOil = 0, accVolts = 0, accSpeed = 0;

    void thermal(uint32_t dt) {
        if (running) {
            int heat = 6 + (rpm / 400);
            int cool = 3 + (speedMph / 6) + (waterCx10 > 880 ? 40 : 0);
            accWater += (heat - cool) * (int)dt;
            waterCx10 += accWater / 900;
            accWater %= 900;

            int oilTarget = waterCx10 + 60 + (rpm / 90);
            accOil += (oilTarget - oilTempCx10) * (int)dt;
            oilTempCx10 += accOil / 6000;
            accOil %= 6000;
        } else {
            accWater -= (int)dt;
            if (waterCx10 > 180 && accWater < -60) { waterCx10--; accWater = 0; }
            accOil -= (int)dt;
            if (oilTempCx10 > 180 && accOil < -80) { oilTempCx10--; accOil = 0; }
        }
        if (waterCx10 < 180) waterCx10 = 180;
        if (waterCx10 > 1300) waterCx10 = 1300;

        if (!running) {
            oilPressCbar -= (int)dt / 2;
            if (oilPressCbar < 0) oilPressCbar = 0;
        } else {
            int visc = 1000 - (oilTempCx10 - 800) / 2;
            if (visc < 500) visc = 500;
            if (visc > 1200) visc = 1200;
            int target = (80 + (rpm * 62) / 100) * visc / 1000;
            if (target > 700) target = 700;
            int delta = ((target - oilPressCbar) * (int)dt) / 400;
            if (delta == 0 && target != oilPressCbar)
                delta = (target > oilPressCbar) ? 1 : -1;
            oilPressCbar += delta;
            if (oilPressCbar < 0)   oilPressCbar = 0;
            if (oilPressCbar > 800) oilPressCbar = 800;
        }
    }

    /* ---------------- electrical ---------------- */
    void electrical(uint32_t dt) {
        int target;
        if (key == K_START)      target = 98;
        else if (running)        target = 142;
        else if (key >= K_ACC)   target = 126;
        else                     target = 128;

        uint32_t total = 0;
        for (int i = 0; i < 24; i++) total += chCurrent[i];
        target -= (int)(total / 3000);                 /* MODEL FIGURE: the 160 A alternator (D-468) sags about
                                                        * 0.1 V per 30 A; the pump and the coil pack alone are 26 A */

        accVolts += (target - voltsX10) * (int)dt;
        voltsX10 += accVolts / 250;
        accVolts %= 250;
        if (voltsX10 < 80)  voltsX10 = 80;
        if (voltsX10 > 160) voltsX10 = 160;
        if (voltsInjectX10 > 0) { voltsX10 = voltsInjectX10; accVolts = 0; }

        if (running) {
            uint32_t burn = 2 + (uint32_t)(rpm / 900) + (uint32_t)(throttle / 25);
            static uint32_t acc = 0;
            acc += burn * dt;
            while (acc > 900000) { acc -= 900000; if (fuelPctX10 > 0) fuelPctX10--; }
        }
    }

    /* ---------------- motion ---------------- */
    void motion(uint32_t dt) {
        int target = running ? (rpm / 62) : 0;
        if (!running) target = 0;
        int prev = speedMph;
        /* a fractional accumulator, as thermal's: plain integer maths stalls a few mph above
         * zero and the car never stops - vehicle_stopped (D-465) needs it to */
        accSpeed += (target - speedMph) * (int)dt;
        speedMph += accSpeed / 700;
        accSpeed %= 700;
        if (speedMph < 0) speedMph = 0;

        /* longitudinal g from actual acceleration */
        int accel = (speedMph - prev) * 40;
        lonGx100 += ((accel - lonGx100) * (int)dt) / 200;
        if (brake && speedMph > 0) lonGx100 -= (int)dt / 3;
        if (lonGx100 >  100) lonGx100 =  100;
        if (lonGx100 < -100) lonGx100 = -100;

        /* lateral g from steering, implied by the turn stalk */
        int latTarget = 0;
        if (turn == T_LEFT)  latTarget = -(speedMph / 2);
        if (turn == T_RIGHT) latTarget =  (speedMph / 2);
        if (latTarget >  90) latTarget =  90;
        if (latTarget < -90) latTarget = -90;
        latGx100 += ((latTarget - latGx100) * (int)dt) / 400;

        /* heading follows the turn */
        if (turn == T_LEFT)  headingDeg -= (int)(dt * speedMph) / 900;
        if (turn == T_RIGHT) headingDeg += (int)(dt * speedMph) / 900;
        headingDeg = ((headingDeg % 360) + 360) % 360;
    }

    /* ---------------- flasher ---------------- */
    void flasher() {
        if (turn == T_OFF) { turnPhase = false; return; }
        if (nowMs - lastFlashMs > 333) {          /* 1.5 Hz */
            turnPhase = !turnPhase;
            lastFlashMs = nowMs;
        }
    }

    /* ---------------- pop-ups ---------------- */
    void popups(uint32_t dt) {
        /* HEAD is HEAD_LO or HEAD_HI; a PASS flash moves nothing - the pop-ups stay where
         * they are (rules pop-up-cycle names HEAD only) */
        if (head == H_PASS) { popupTravel(dt); return; }
        bool want = (head == H_HEAD || head == H_HIGH);
        if (want && popup == P_DOWN)   { popup = P_RAISING;  popupTravelMs = 0; }
        if (!want && popup == P_UP)    { popup = P_LOWERING; popupTravelMs = 0; }
        popupTravel(dt);
    }

    void popupTravel(uint32_t dt) {
        if (popup == P_RAISING || popup == P_LOWERING) {
            popupTravelMs += (int)dt;
            if (popupTravelMs >= POPUP_TRAVEL)
                popup = (popup == P_RAISING) ? P_UP : P_DOWN;
        }
    }

    /* ---------------- which channels are commanded ----------------
     * Held to the record's logic rows by tests/test_suite.cpp section 14 (logic_vectors.h,
     * generated from logic.csv): what this model has an input for must agree. The clauses
     * the generator leaves to hand-testing - the ECU's prime and oil gate on A5, the
     * off-delay, the shed, the sleep, the one-shots - are section 15. */
    static uint32_t upTo(uint32_t t, uint32_t dt, uint32_t cap) { return (t + dt > cap) ? cap : t + dt; }

    void setChannels(uint32_t dt) {
        bool acc   = (key >= K_ACC);
        bool run   = (key >= K_RUN);
        bool start = (key == K_START);
        bool hazard = (turn == T_HAZARD);

        /* IGNITION: on at A16 >= RUN, off only after a clean OFF / ACC for 200 ms (D-410).
         * ignition_on is the channel's own state, so a tripped O12 reads false. */
        if (run) { ignWant = true; ignOffMs = 0; }
        else     { ignOffMs = upTo(ignOffMs, dt, IGN_OFF_MS); if (ignOffMs >= IGN_OFF_MS) ignWant = false; }
        ignitionOn = ignWant && chState[O12_IGN] != 2;

        /* ---- the ECU (D-683): its pump command, which the PMU reads on A5 (D-815) ----
         * the prime: 3 s from ignition_on rising */
        if (ignitionOn && !ignPrev) primeMs = 0;
        else if (ignitionOn)        primeMs = upTo(primeMs, dt, PRIME_MS);
        ignPrev = ignitionOn;
        bool prime = ignitionOn && primeMs < PRIME_MS;

        /* the ECU's oil gate: pressure is a count BELOW OIL_MIN and above OIL_SHORT - a real
         * sender never reads a dead short. It latches there, and clears after 5 s continuously
         * outside it - an open sender (above OIL_OPEN) or a shorted one among them - or at
         * once with ignition. Both faults stop the pump. */
        int oil = oilCount();
        if (!ignitionOn)            { oilOk = false; oilHighMs = 0; }
        else if (oil < OIL_MIN_COUNT && oil >= OIL_SHORT) { oilOk = true;  oilHighMs = 0; }
        else {
            oilHighMs = upTo(oilHighMs, dt, OIL_CLEAR_MS);
            if (oilHighMs >= OIL_CLEAR_MS) oilOk = false;
        }
        ecuPumpCmd = start || prime || (ignitionOn && oilOk);

        /* engine_running (D-683): the alternator's L line on A7 */
        engineRuns = ignitionOn && a7Count() >= A7_LIVE;

        /* the voltage shed (rules voltage, D-463): 10 s continuously below 11.5 V, never
         * counted during START; restored only above 12.0 V */
        if (start || voltsX10 >= SHED_BELOW_X10) lowVoltMs = 0;
        else lowVoltMs = upTo(lowVoltMs, dt, SHED_DELAY_MS);
        if (!shed && lowVoltMs >= SHED_DELAY_MS) shed = true;
        if (shed && voltsX10 > SHED_RESTORE_X10)  shed = false;

        /* KEEP_ALIVE (rules sleep, D-248, D-464, D-686). A wake is a wake-strip input going
         * high: the key's ACC or RUN, the A8 stage (the hazard or a wink). The 30 s runs from
         * the last change with the key OFF and A8 idle; the hazards hold it awake with no
         * limit. No door term, no forced sleep (D-686). */
        uint8_t wake = (uint8_t)((acc ? 1 : 0) | (run ? 2 : 0) | (hazard ? 8 : 0));
        uint8_t rose = (uint8_t)(wake & ~wakePrev);
        quietMs  = (wake != wakePrev) ? 0 : upTo(quietMs, dt, SLEEP_QUIET_MS);
        wakePrev = wake;
        if (rose) awake = true;
        else if (awake) {
            bool still = (key == K_OFF) && !hazard;
            if (still && quietMs >= SLEEP_QUIET_MS) awake = false;
        }

        /* the releases (D-465, D-815): a 1.5 s one-shot on the key's rising edge, only with
         * the car stopped; a press while moving does nothing */
        if (hatchKey && !hatchPrev && vehicleStopped()) hatchMs = RELEASE_MS;
        if (fueldoorKey && !fueldoorPrev && vehicleStopped()) fueldoorMs = RELEASE_MS;
        hatchPrev = hatchKey; fueldoorPrev = fueldoorKey;
        hatchMs    = (hatchMs    > dt) ? hatchMs    - dt : 0;
        fueldoorMs = (fueldoorMs > dt) ? fueldoorMs - dt : 0;

        bool want[24] = {false};
        want[O1_MOTOR]     = (popup == P_RAISING || popup == P_LOWERING);
        want[O2_HEAD_LO]   = (head == H_HEAD);
        want[O3_HEAD_HI]   = (head == H_HIGH || head == H_PASS);   /* logic HEAD_HIGH */
        want[O4_DEFOG]     = defog && acc;                         /* logic DEFOG: the A16 floor is ACC (D-350) */
        want[O5_FUEL]      = ignitionOn && a5Count() < A5_CMD;     /* logic FUEL_PUMP (D-815) */
        want[O6_TAIL]      = (head == H_PASS) ? chOn[O6_TAIL] : (head >= H_PARK);   /* PASS holds */
        want[O7_COMFORT1]  = run;                                  /* logic COMFORT_1 (D-815) */
        want[O8_WIPE_LO]   = acc && (wipe == W_LOW || wipe == W_INT);   /* the key term (D-538) */
        want[O9_WIPE_HI]   = acc && (wipe == W_HIGH);
        want[O10_ACC]      = acc || engineRuns;                    /* logic ACCESSORY (D-463) */
        want[O11_COMFORT2] = run;                                  /* logic COMFORT_2 (D-815) */
        want[O12_IGN]      = ignWant;
        want[O13_BP_ECU]   = ignitionOn;                           /* logic BP_ECU (D-666) */
        want[O14_FAN_RLY]  = ignitionOn && (ecuFanRequest || ecuStreamTimeout);   /* logic FAN_RLY */
        want[O15_STARTER]  = start && clutch;                      /* logic STARTER (D-815) */
        want[O16_BLOWER]   = false;                    /* motor is dead */
        want[O17_TURN_L]   = turnPhase && ((run && turn == T_LEFT)  || hazard);   /* the stalk needs RUN, */
        want[O18_TURN_R]   = turnPhase && ((run && turn == T_RIGHT) || hazard);   /* the hazard never (D-538) */
        want[O19_HATCH]    = hatchMs > 0;                          /* logic HATCH_REL */
        want[O20_FUELDOOR] = fueldoorMs > 0;                       /* logic FUELDOOR_REL */
        want[O21_SPARE]    = false;                                /* capped (D-815) */
        want[O22_KEEPALIVE]= awake;

        if (shed) {                                    /* rules voltage (D-463, D-476) */
            want[O7_COMFORT1]  = false;
            want[O11_COMFORT2] = false;
            want[O4_DEFOG]     = false;
            if (!engineRuns) want[O10_ACC] = false;
        }

        for (int i = 0; i < 24; i++) {
            if (chState[i] == 2) {                     /* tripped, latched */
                if (nowMs - chTripAtMs[i] > 5000) chState[i] = 3;   /* retry */
                continue;
            }
            if (chState[i] == 3) {                     /* retry succeeds */
                chState[i] = want[i] ? 1 : 0;
                chOn[i] = want[i];
                if (want[i]) chOnAtMs[i] = nowMs;
                continue;
            }
            if (want[i] && !chOn[i]) chOnAtMs[i] = nowMs;
            chOn[i]   = want[i];
            chState[i] = want[i] ? 1 : 0;
        }
    }

    /* ---------------- current per channel ---------------- */
    void currents() {
        for (int i = 0; i < 24; i++) {
            if (chState[i] == 2) { chCurrent[i] = CH[i].limit; continue; }
            if (!chOn[i] || CH[i].src == DEAD || CH[i].src == RESERVED) {
                chCurrent[i] = 0; continue;
            }

            uint32_t base = CH[i].steady;

            /* channels whose draw actually varies */
            if (i == O1_MOTOR)   base = 950;                   /* two pop-ups  */
            if (i == O5_FUEL)    base = 1000 + (uint32_t)(rpm / 40);   /* the Walbro at the BP's pressure (LD11) */
            if (i == O12_IGN)    base = 380 + (uint32_t)(rpm / 45);
            if (i == O4_DEFOG) {                               /* grid warms   */
                uint32_t on = nowMs - chOnAtMs[i];
                base = (on < 120000) ? 1150 - (on / 900) : 1020;
            }

            /* inrush window */
            uint32_t since = nowMs - chOnAtMs[i];
            if (since < CH[i].inrushMs) {
                uint32_t k = CH[i].inrushX10;
                uint32_t decay = CH[i].inrushMs ? (CH[i].inrushMs - since) : 0;
                uint32_t mul = 10 + ((k - 10) * decay) / (CH[i].inrushMs ? CH[i].inrushMs : 1);
                base = base * mul / 10;
            }

            if (base > 65535u) base = 65535u;
            chCurrent[i] = (uint16_t)base;
        }
    }

    /* ---------------- warning lamps ---------------- */
    void warnings() {
        wOil   = running && oilPressCbar < 100;
        wTemp  = waterCx10 > 1050;
        wBatt  = running && voltsX10 < 130;
        wBrake = brake;
        wFuel  = fuelPctX10 < 120;
    }

public:
    /* Force a soft-fuse trip, so fault rendering can be exercised. */
    void tripChannel(int i) {
        if (i < 0 || i >= 24) return;
        chState[i] = 2;
        chTripAtMs[i] = nowMs;
    }
    void clearTrips() {
        for (int i = 0; i < 24; i++) if (chState[i] >= 2) chState[i] = 0;
    }
    uint32_t totalCurrent() const {
        uint32_t t = 0;
        for (int i = 0; i < 24; i++) t += chCurrent[i];
        return t;
    }
};

#endif /* VEHICLE_MODEL_H */
