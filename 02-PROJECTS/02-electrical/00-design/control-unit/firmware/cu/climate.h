/*
 * climate.h — DCU climate + comfort state and logic
 *
 * Mirrors the ICU pattern: all logic lives here, testable off-target;
 * cu.ino is only the Teensy host. Uses the shared can_map.h (copied
 * beside this file, same rule as the ICU — when it changes, both bump).
 *
 * Scope (D-011, D-073, D-081): HVAC door servos + comfort bus switching.
 * D-728 (supersedes D-012's factory switch): the CU asks for the A/C over CAN
 * (0x300 byte 4) whenever the set temperature is below the outside air, the
 * climate is on and the blower runs - ac_request() - or, in DEF and heat + defrost, whenever
 * the outside air is above 2 C (D-821) - and drives the heater's
 * water valve as a fourth servo, closed at full cold and with the A/C.
 * D-714 tag 12: the climate can be switched off from the centre knob (panel.h):
 * the blower and the A/C request stop, the doors stay; seats, defoggers and
 * windows keep working. D-734: the Teensy's own die temperature sheds load.
 *
 * Climate memory: restored on wake from the Teensy's flash (Y101: the SD card is
 * out of reach once the CU is built) - the DCU needs NO constant keep-alive.
 */

#ifndef CLIMATE_H
#define CLIMATE_H

#include <stdint.h>
#include <string.h>
#include "can_map.h"

/* ------------- servo channels (H-002 carrier pin map) -------------
 * Hobby servos pulling the existing HVAC door cables. Pulse in
 * microseconds; travel calibrated per door at commissioning, endpoints
 * stored on SD with the climate memory.                               */
enum servo_ch { SRV_MODE = 0, SRV_BLEND, SRV_RECIRC, SRV_VALVE, SRV_COUNT };   /* SRV_VALVE: the heater's
                                                                                * water valve (D-728, Y98) */

typedef struct {
    uint16_t us_min;      /* calibrated endpoint             */
    uint16_t us_max;
    uint16_t us_now;      /* commanded position              */
} servo_cal_t;

/* ------------- comfort switching (F10/F11 branches) ------------- */
enum comfort_ch {
    CMF_SEAT_HEAT_DRV = 0, CMF_SEAT_HEAT_PASS,
    CMF_SEAT_COOL_DRV,     CMF_SEAT_COOL_PASS,
    CMF_MIRROR_HEAT,
    CMF_COUNT              /* 5: the nozzles and de-icer are cancelled (D-329) */
};

/* Blower level -> the duty % the final stage is commanded to, and what 0x300
 * byte 1 reports (D-308). The centre knob, after a push, moves one level per
 * detent, 0-3 (panel.h, D-492). 0 is off, always. */
static inline uint8_t blower_duty_pct(uint8_t level)
{
    if (level > 3) level = 3;
    return (uint8_t)((level * 100u + 1u) / 3u);   /* 0, 33, 67, 100 */
}

/* ------------- the dash-light level (SN31, D-577, D-578) -------------
 * One level for the dash lamps (the stage on pin 11), the panel's own lights
 * (lights.h) and the Display Unit (0x300 byte 6). Set from the centre knob
 * after a one-second hold of its push (panel.h); kept in the climate memory,
 * so it survives a sleep and a key cycle. Never below DASH_PCT_MIN: the knob
 * cannot put the dash out at night. */
#define DASH_PCT_MAX     100      /* full - the default and what a reset gives (D-577) */
#define DASH_PCT_MIN      10      /* confirm on the car: the dimmest still readable    */
#define DASH_PCT_STEP      5      /* a detent; 19 detents from dimmest to full         */

static inline uint8_t dash_clamp(int pct)
{
    return (uint8_t)(pct < DASH_PCT_MIN ? DASH_PCT_MIN : (pct > DASH_PCT_MAX ? DASH_PCT_MAX : pct));
}

/* ------------- the display level (SN32, D-580) -------------
 * The Display Unit's own brightness, set from the screen knob after a click
 * (screen_knob.h) and sent in 0x400 byte 5; the display runs at its day level
 * times this. Kept in the climate memory beside the dash level. */
#define DISP_PCT_MAX     100      /* full - the default (D-580) */
#define DISP_PCT_MIN      10      /* D-580: 10-100 %            */
#define DISP_PCT_STEP      5      /* a detent                   */

static inline uint8_t disp_clamp(int pct)
{
    return (uint8_t)(pct < DISP_PCT_MIN ? DISP_PCT_MIN : (pct > DISP_PCT_MAX ? DISP_PCT_MAX : pct));
}

/* ------------- persistent state (mirrors the SD file) ------------- */
typedef struct {
    uint8_t  mode;         /* climate_mode_t                  */
    uint8_t  blower;       /* level 0..3; sent as duty % (D-308) */
    uint8_t  target_c;
    uint8_t  recirc;       /* 0 fresh, 1 recirc               */
    uint8_t  seat_heat;    /* b0-1 drv level, b2-3 pass       */
    uint8_t  seat_cool;    /* b0-1 drv, b2-3 pass             */
    uint8_t  dash_pct;     /* the dash-light level, DASH_PCT_MIN..100 (D-578); a file
                            * from before it is the wrong size and loads the defaults */
    uint8_t  disp_pct;     /* the Display Unit's level, DISP_PCT_MIN..100, from the screen
                            * knob (D-580); was padding, so 0 reads as full (disp_level) */
    uint8_t  climate_off;  /* D-714 tag 12: the climate switched off from the centre knob -
                            * kept across a sleep; a click or a hold turns it back on      */
    uint8_t  spare[3];
    servo_cal_t cal[SRV_COUNT];
    uint32_t crc;
} climate_mem_t;

/* ------------- live state ------------- */
typedef struct {
    climate_mem_t mem;
    int8_t   cabin_c;      /* cabin sensor; TEMP_INVALID until read */
    int8_t   outside_c;    /* SN12; TEMP_INVALID when blank - the A/C request's reference */
    uint8_t  comfort_on[CMF_COUNT];
    uint8_t  key_pos;      /* from 0x100                      */
    uint8_t  pmu_alive;    /* counter watchdog                */
    uint8_t  shed;         /* D-734: the die is hot - seats held at level 1, the face dimmed */
    uint8_t  ac_cool;      /* ac_cooling()'s latch: the hysteresis' memory */
    uint8_t  ac_dry;       /* ac_request()'s defrost latch                */
    uint16_t bus_current_ca;   /* 0x310: the comfort loads' current from the PROFETs' sense
                                * (sense.h; SN13's shunt retired at Y99)                    */
} dcu_state_t;

/* ------------- the one hard rule (D-073) -------------
 * A seat is never heated and cooled at once. Enforced HERE, at the
 * lowest level, so no command path can bypass it.                     */
static inline void enforce_seat_interlock(dcu_state_t *s)
{
    uint8_t h = s->mem.seat_heat, c = s->mem.seat_cool;
    if ((h & 0x03) && (c & 0x03)) c &= (uint8_t)~0x03;  /* driver: heat wins */
    if ((h & 0x0C) && (c & 0x0C)) c &= (uint8_t)~0x0C;  /* passenger         */
    s->mem.seat_cool = c;
    s->comfort_on[CMF_SEAT_HEAT_DRV]  = (h & 0x03) != 0;
    s->comfort_on[CMF_SEAT_HEAT_PASS] = (h & 0x0C) != 0;
    s->comfort_on[CMF_SEAT_COOL_DRV]  = (c & 0x03) != 0;
    s->comfort_on[CMF_SEAT_COOL_PASS] = (c & 0x0C) != 0;
}

/* The blower's duty %: the knob's level, nothing while the climate is off (D-714 tag 12). */
static inline uint8_t blower_out_pct(const climate_mem_t *m)
{
    return m->climate_off ? 0 : blower_duty_pct(m->blower);
}

/* Comfort loads only with the engine running and the PMU alive — the bus
 * is 14 A of mostly resistive heat and the alternator question is real
 * (D-179).                                                             */
static inline uint8_t comfort_permitted(const dcu_state_t *s)
{
    return (uint8_t)(s->key_pos == KEY_RUN && s->pmu_alive);
}

/* The A/C request (D-728, 0x300 byte 4): the set temperature below the outside
 * air, the climate on, and the blower running - a compressor with no air over
 * the evaporator ices it. Never with the outside sensor blank. The ECU owns the
 * clutch and may still refuse (engine D-489).
 * Hysteresis: on once outside is above the set number, off only once it is AC_HYST_C
 * below it, so a sensor flickering between two degrees never cycles the clutch (it
 * did, 140 times a minute). The latch is in dcu_state_t; asking twice changes nothing. */
#define AC_HYST_C 1

static inline uint8_t ac_cooling(dcu_state_t *s)
{
    const climate_mem_t *m = &s->mem;
    if (m->climate_off || m->blower == 0 || s->outside_c == TEMP_INVALID) return s->ac_cool = 0;
    int above = (int)s->outside_c - (int)m->target_c;
    if (above > 0) s->ac_cool = 1;
    else if (above <= -AC_HYST_C) s->ac_cool = 0;
    return s->ac_cool;
}

/* Block 02.46, D-821: in DEF and heat + defrost the request is also on whenever the outside
 * air is above DEF_AC_MIN_C (SN12's reading; the evaporator's icing floor), whatever the set
 * temperature - the evaporator dries the air the screen is cleared with. Every other mode is
 * D-728's rule alone (ac_cooling). The water valve follows ac_cooling, not this: the dried air
 * is still warmed by the heater core. The same hysteresis, on the warm side of the floor:
 * it starts a degree above it and stops at it, so it never runs at or below DEF_AC_MIN_C. */
#define DEF_AC_MIN_C 2

static inline uint8_t ac_request(dcu_state_t *s)
{
    const climate_mem_t *m = &s->mem;
    uint8_t cool = ac_cooling(s);
    if (m->climate_off || m->blower == 0 || s->outside_c == TEMP_INVALID ||
        !(m->mode == CLIM_DEFROST || m->mode == CLIM_HEATDEF)) s->ac_dry = 0;
    else if ((int)s->outside_c > DEF_AC_MIN_C + AC_HYST_C) s->ac_dry = 1;
    else if ((int)s->outside_c <= DEF_AC_MIN_C) s->ac_dry = 0;
    return (uint8_t)(cool || s->ac_dry);
}

/* Map climate mode to servo targets. Real geometry is calibrated; these
 * are the logical positions. The heater's water valve (D-728): closed at full
 * cold and whenever the A/C is asked for, else opening with the blend.  */
static inline void mode_to_servos(dcu_state_t *s)
{
    climate_mem_t *m = &s->mem;
    servo_cal_t   *v = m->cal;
    uint16_t span = (uint16_t)(v[SRV_MODE].us_max - v[SRV_MODE].us_min);
    switch (m->mode) {   /* the mode rack's stops VENT / BI-LEVEL / HEAT / DEF (00-CAR SP-3905) at quarter points of the
                          * calibrated travel; heat + defrost between HEAT and DEF, a position the rack has no stop for -
                          * commissioning says what air it gives, and the calibration moves it (D-820, Y132) */
        case CLIM_VENT:    v[SRV_MODE].us_now = v[SRV_MODE].us_min;                                        break;
        case CLIM_BILEVEL: v[SRV_MODE].us_now = (uint16_t)(v[SRV_MODE].us_min + span / 4);                 break;
        case CLIM_HEAT:    v[SRV_MODE].us_now = (uint16_t)(v[SRV_MODE].us_min + span / 2);                 break;
        case CLIM_HEATDEF: v[SRV_MODE].us_now = (uint16_t)(v[SRV_MODE].us_min + (uint32_t)span * 3u / 4u); break;
        case CLIM_DEFROST: v[SRV_MODE].us_now = v[SRV_MODE].us_max;                                        break;
        default:           /* OFF / AC: leave the door where it is */                                       break;
    }
    uint8_t t = m->target_c < 16 ? 16 : (m->target_c > 30 ? 30 : m->target_c);
    span = (uint16_t)(v[SRV_BLEND].us_max - v[SRV_BLEND].us_min);
    v[SRV_BLEND].us_now = (uint16_t)(v[SRV_BLEND].us_min + (uint32_t)span * (uint8_t)(t - 16) / 14u);
    v[SRV_RECIRC].us_now = m->recirc ? v[SRV_RECIRC].us_max : v[SRV_RECIRC].us_min;
    span = (uint16_t)(v[SRV_VALVE].us_max - v[SRV_VALVE].us_min);
    if (t <= 16 || ac_cooling(s)) v[SRV_VALVE].us_now = v[SRV_VALVE].us_min;     /* closed */
    else v[SRV_VALVE].us_now = (uint16_t)(v[SRV_VALVE].us_min + (uint32_t)span * (uint8_t)(t - 16) / 14u);
}

/* ------------- the seats' levels as slow duty (D-073, D-492; Y101) -------------
 * A seat level n of 3 runs its heater or cooler n thirds of each SEAT_PERIOD_MS -
 * resistive pads, so a slow cycle, far from the BTS7008's switching limits. While
 * the die is hot (s->shed, D-734) every seat is held at level 1. */
#define SEAT_PERIOD_MS 3000u

static inline uint8_t seat_level_of(const climate_mem_t *m, uint8_t ch)
{
    switch (ch) {
    case CMF_SEAT_HEAT_DRV:  return (uint8_t)(m->seat_heat & 0x03);
    case CMF_SEAT_HEAT_PASS: return (uint8_t)((m->seat_heat >> 2) & 0x03);
    case CMF_SEAT_COOL_DRV:  return (uint8_t)(m->seat_cool & 0x03);
    case CMF_SEAT_COOL_PASS: return (uint8_t)((m->seat_cool >> 2) & 0x03);
    default:                 return 0;
    }
}

/* What each comfort pin is this instant: off unless permitted and on; a seat its
 * level's share of the period (the passenger's half a period behind, so the two
 * pads' inrush never coincide); the mirror heat on while on. */
static inline void comfort_drive(const dcu_state_t *s, uint32_t now, uint8_t out[CMF_COUNT])
{
    uint8_t ok = comfort_permitted(s);
    for (uint8_t i = 0; i < CMF_COUNT; i++) {
        out[i] = 0;
        if (!ok || !s->comfort_on[i]) continue;
        if (i == CMF_MIRROR_HEAT) { out[i] = 1; continue; }
        uint8_t lvl = seat_level_of(&s->mem, i);
        if (s->shed && lvl > 1) lvl = 1;
        uint32_t phase = (uint32_t)((now + ((i == CMF_SEAT_HEAT_PASS || i == CMF_SEAT_COOL_PASS) ? SEAT_PERIOD_MS / 2 : 0))
                                    % SEAT_PERIOD_MS);
        out[i] = (uint8_t)(phase < (uint32_t)lvl * (SEAT_PERIOD_MS / 3u));
    }
}

/* ------------- the die's temperature (D-734) -------------
 * Leaving a 70 C soak with everything on drives the Teensy's die toward its 95 C:
 * above SHED_ON_C the seats are held at level 1 and the face's lights dimmed, back
 * below SHED_OFF_C. die_c from the Teensy's tempmon; NaN-safe: an absurd reading
 * changes nothing. */
#define SHED_ON_C   85.0f
#define SHED_OFF_C  80.0f
static inline void thermal_step(dcu_state_t *s, float die_c)
{
    if (!(die_c > -40.0f && die_c < 150.0f)) return;
    if (die_c >= SHED_ON_C) s->shed = 1;
    else if (die_c <= SHED_OFF_C) s->shed = 0;
}

/* Local climate edges. NOT the 0x400 bit map (that is PK_* in can_map.h,
 * F-016). Since D-492 panel.h's panel_apply() sets the climate memory from
 * the centre knob's modes itself and no longer comes through here; these
 * stay for any other caller and are held by test_dcu section 3. Hatch /
 * fuel-door / defog are the PMU's (D-180) and never reach here.        */
#define KP_MODE     (1u << 0)
#define KP_TEMP_UP  (1u << 1)
#define KP_TEMP_DN  (1u << 2)
#define KP_RECIRC   (1u << 3)

static inline void apply_keypad(dcu_state_t *s, uint8_t pressed_edges)
{
    if (pressed_edges & KP_MODE)   /* VENT -> BI-LEVEL -> HEAT -> HEAT+DEF -> DEFROST -> VENT
                                    * (D-820); any out-of-cycle value (OFF, AC, corrupt)
                                    * lands safely on VENT               */
        s->mem.mode = (uint8_t)((s->mem.mode >= CLIM_VENT && s->mem.mode < CLIM_DEFROST)
                                ? s->mem.mode + 1 : CLIM_VENT);
    if ((pressed_edges & KP_TEMP_UP) && s->mem.target_c < 30) s->mem.target_c++;
    if ((pressed_edges & KP_TEMP_DN) && s->mem.target_c > 16) s->mem.target_c--;
    if (pressed_edges & KP_RECIRC) s->mem.recirc ^= 1u;
    mode_to_servos(s);
}

/* ------------- climate memory integrity (the Teensy's flash, Y101) -------------
 * Pure logic, so it lives here and gets covered by 00-design/tests/test_cu.cpp;
 * cu.ino only does the EEPROM-emulation I/O around it.                */
/* CRC-32 (IEEE, reflected, 0xEDB88320) of every byte before the crc field - Y101: the
 * shift-and-xor sum it replaces lost a flipped bit once the struct passed 32 bytes. */
static inline uint32_t mem_crc(const climate_mem_t *m)
{
    const uint8_t *p = (const uint8_t *)m; uint32_t c = 0xFFFFFFFFu;
    for (size_t i = 0; i < sizeof *m - sizeof m->crc; i++) {
        c ^= p[i];
        for (int b = 0; b < 8; b++) c = (c >> 1) ^ (0xEDB88320u & (0u - (c & 1u)));
    }
    return ~c;
}

static inline void mem_defaults(climate_mem_t *m)
{
    memset(m, 0, sizeof *m);
    m->mode = CLIM_VENT; m->target_c = 21; m->dash_pct = DASH_PCT_MAX; m->disp_pct = DISP_PCT_MAX;
    for (int i = 0; i < SRV_COUNT; i++) { m->cal[i].us_min = 1000; m->cal[i].us_max = 2000; }
}

/* The level the memory holds; 0 is a file written before the field (its padding) - full. */
static inline uint8_t disp_level(const climate_mem_t *m)
{
    return m->disp_pct ? disp_clamp(m->disp_pct) : (uint8_t)DISP_PCT_MAX;
}

#endif /* CLIMATE_H */
