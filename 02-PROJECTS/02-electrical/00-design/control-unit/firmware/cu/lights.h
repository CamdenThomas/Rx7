/*
 * lights.h — the panel's and the left plate's lights (D-458, D-492, F-018)
 *
 * Two constant-current I2C LED drivers on the panel's bus (Wire, SDA 18 /
 * SCL 19, the ribbon's PNL_SDA / PNL_SCL, panel_ribbon 22 / 24):
 *   U2 on the panel board  IS31FL3236A, 36 channels, 0x3C (P192, D-458)
 *   the plate's driver     IS31FL3218 class, 18 channels, 0x54 (P199, D-492),
 *                          reached through DP-DCU 44 / 45
 * lights_step() is the rules - which channel glows how much - and is pure;
 * lights_write() turns the result into register writes through one call the
 * host supplies, lights_hal_write() (cu.ino: Wire; tests: a mock).
 *
 * Owns (R6), from 02-PROJECTS/02-electrical/data:
 *   parts            P192 (the panel's driver and its ~24 LEDs), P199 (the plate's
 *                    driver; the CUR's channels are cur_io's, D-753)
 *   panel_ribbon     22 / 24 the I2C pair, 26 +5V_PNL the LED anodes
 *   can_fields       0x100 byte 3 (headlight state), 0x120 O4 (the rear defogger)
 *   dcu_channels     SN31 the dash-light stage's PWM (dash_pwm, D-577)
 *   ideas            I-001, I-004, I-005, I-006 (what glows when), kept by D-492
 *
 * The rules (D-458 as D-492 amends it; I-004, I-005):
 *   - the knob's ring, the four key symbols, the two window symbols and the two
 *     seat symbols glow only with the lights on - 0x100 byte 3 PARK or HEAD on a
 *     live PMU, as the dash is lit (L3-S1 8) - at the backlight level, which
 *     follows the dash-light level the DCU's own stage runs at (D-577);
 *   - a key's symbol is at full whenever its function is on, lights or not:
 *     rear defog (O4 in a fresh 0x120), mirror defog, recirculate, and the
 *     fan-mode key while the centre knob sets the mode;
 *   - the seat level arcs show the level, lights or not, while the seats can run
 *     (the key in RUN, comfort_permitted): n LEDs of the heat (red) or cool (blue)
 *     side for level n, nothing at OFF - in ACC the seat is cold, so its dots are dark;
 *   - the CUR's symbols (cur_io U1, D-721 tags 7-8, D-753) follow the lights;
 *     the release keys, the mirror control and the screen knob go to full while
 *     in use; the wink faces go to full while pressed once the PMU exports A8's
 *     state (F-009) - until then the host passes 0. The hazard's red triangle
 *     (D-586, D-589) is dull by day and soft with the lights on, and flashes full
 *     with the flasher while 0x100 reads TURN_HAZARD.
 *   - "at any time" means the car awake: the PMU alive and the key not OFF.
 *     With the key out, only what follows the lights glows (a parked car with
 *     its park lamps on lights its dash, as the factory did) - confirm.
 *
 * THE FACE'S MAP IS THE RECORD'S: 02-electrical panel_lights (Y98, D-718), the face
 * board's U2 wired to it (cu_face_board_parts.py, check.py --board cu-face-board):
 *
 *   face, IS31FL3236A (OUTn = pwm[n-1])          plate (the CUR), IS31FL3218
 *   OUT1      rear defog key                     OUT1  wink left face
 *   OUT2      mirror defog key                   OUT2  wink right face
 *   OUT3      -                                  OUT3  hatch release symbol
 *   OUT4      fan-mode key                       OUT4  fuel-door release symbol
 *   OUT5      recirculate key                    OUT6  hazard red triangle (D-589)
 *   OUT6-9    the rockers: DRV up, DRV down,     OUT13 mirror control symbol
 *             PASS up, PASS down
 *   OUT10-13  the centre knob's ring
 *   OUT14     the driver's USB-C pocket glow
 *   OUT15     the passenger's USB-C pocket glow
 *   OUT16     -
 *   OUT17     the driver seat knob's lit shaft
 *   OUT18     the passenger seat knob's lit shaft
 *   OUT19-23  -
 *   OUT24-29  the driver's level dots: cool 3, 2, 1, heat 1, 2, 3
 *   OUT30-35  the passenger's, the same order
 *   OUT36     the screen's backlight, through its P-FET (60 mA is not a channel's)
 *
 * D-714 tags 5 and 6: a key's symbol soft with the lamps on, full while its function
 * is on, lamps or not; the ring, the rockers, the shafts and the glows soft with the
 * lamps only. Tag 12: with the climate off the fan-mode and recirculate keys and the
 * screen go dark. D-734: while the die is hot every level is halved.
 */

#ifndef DCU_LIGHTS_H
#define DCU_LIGHTS_H

#include <stdint.h>
#include <string.h>
#include "can_map.h"
#include "climate.h"

/* ------------------------- the drivers ------------------------- */
#define LED_PANEL_ADDR     0x3C   /* IS31FL3236A, AD to GND (P192, panel_ribbon 22) */
#define LED_PLATE_ADDR     0x54   /* IS31FL3218 (P199): fixed address              */
#define LED_PANEL_CH       36
#define LED_PLATE_CH       18

/* IS31FL3236A registers (datasheet, Lumissil; confirm against the fitted part) */
#define IS3236_SHUTDOWN    0x00   /* bit0 1 = normal operation                */
#define IS3236_PWM1        0x01   /* 0x01-0x24: OUT1-OUT36 duty, 0-255        */
#define IS3236_UPDATE      0x25   /* write 0x00: PWM and control take effect  */
#define IS3236_CTRL1       0x26   /* 0x26-0x49: bit0 on, bits 2:1 current     */
#define IS3236_GLOBAL      0x4A   /* bit0 1 = every output off                */
/* IS31FL3218 registers */
#define IS3218_SHUTDOWN    0x00
#define IS3218_PWM1        0x01   /* 0x01-0x12: OUT1-OUT18                    */
#define IS3218_CTRL1       0x13   /* 0x13-0x15: one bit per output, 6 a byte  */
#define IS3218_UPDATE      0x16

/* ------------------------- the channel maps (0-based: OUTn is n - 1) ------------------------- */
#define LP_DEFOG           0      /* OUT1  */
#define LP_MIRROR_DEFOG    1      /* OUT2  */
#define LP_FAN_MODE        3      /* OUT4  */
#define LP_RECIRC          4      /* OUT5  */
#define LP_ROCKER0         5      /* OUT6-OUT9: DRV up, DRV down, PASS up, PASS down */
#define LP_ROCKER_N        4
#define LP_RING0           9      /* OUT10-OUT13 */
#define LP_RING_N          4
#define LP_USB_DRV         13     /* OUT14 */
#define LP_USB_PASS        14     /* OUT15 */
#define LP_SEAT_DRV_SYM    16     /* OUT17: the PEL12S's lit shaft */
#define LP_SEAT_PASS_SYM   17     /* OUT18 */
#define LP_ARC_DRV0        23     /* OUT24-OUT29: cool 3, 2, 1, heat 1, 2, 3 */
#define LP_ARC_PASS0       29     /* OUT30-OUT35 */
#define LP_BACKLIGHT       35     /* OUT36: the screen's backlight switch */

#define LQ_WINK_L          0      /* plate OUT1 */
#define LQ_WINK_R          1
#define LQ_HATCH           2
#define LQ_FUEL_DOOR       3
#define LQ_MIRROR          12     /* plate OUT13 since Y62 (was OUT5): U1's pin on the stick's side */
#define LQ_HAZARD          5      /* plate OUT6: the hazard's red triangle (D-589, Y62) */
#define LQ_KNOB            13     /* plate OUT14: the screen knob's symbol (cur_io U1 OUT14, D-753) */
#define LQ_USED            14     /* OUT1..OUT14 are written; OUT5 and OUT7-12 stay 0 (cur_io's spares) */

/* ------------------------- levels (PWM, 0-255) ------------------------- */
#define LIGHT_FULL         255    /* a function on, a seat level; confirm on the faceplate */
#define LIGHT_DULL          12    /* the hazard's triangle by day, the lights off (D-721 tag 7) - confirm on the face */
#define HAZ_HALF_MS        333    /* the triangle's flash: rules flasher, 1.5 Hz at 50 %, from 0x100's TURN_HAZARD */
#define KNOB_LIT_MS       3000    /* the screen knob's symbol full this long after its last turn or push (D-580's 3 s) */
#define LIGHT_BACK          40    /* the backlight with the dash at full; confirm against
                                   * the dash lamps on the faceplate (D-458, D-462). It
                                   * dims with the dash-light level (D-577): light_back() */

/* The backlight at a dash-light level: LIGHT_BACK scaled by the level, never
 * below 1 while the lights are on - one setting for the lamps and the panel. */
static inline uint8_t light_back(uint8_t dash_pct)
{
    uint16_t v = (uint16_t)((LIGHT_BACK * (uint16_t)dash_clamp(dash_pct) + 50) / 100);
    return (uint8_t)(v ? v : 1);
}

/* The dash-light stage's PWM (SN31): analogWrite's 8-bit value for a level, IN
 * high = the lamps' return sunk = lit. 100 % is 255, held high. */
#define DASH_PWM_HZ        200    /* invisible on filament bulbs, slow beside the
                                   * BTS3011TE's edges (confirm against S-487)     */
static inline uint8_t dash_pwm(uint8_t dash_pct)
{
    return (uint8_t)(((uint16_t)dash_clamp(dash_pct) * 255u + 50u) / 100u);
}

typedef struct {
    uint8_t pmu_alive;             /* 0x100's counter advancing                      */
    uint8_t key_pos;               /* 0x100 byte 0                                   */
    uint8_t headlight;             /* 0x100 byte 3: HL_OFF / HL_PARK / HL_HEAD       */
    uint8_t rear_defog;            /* O4 on in a fresh 0x120                         */
    uint8_t mirror_defog;          /* mirror_defog_t.on (panel.h)                    */
    uint8_t recirc;                /* climate memory                                 */
    uint8_t fan_mode_active;       /* the centre knob sets the mode (KNOB_MODE)      */
    int8_t  seat_drv, seat_pass;   /* -3 .. +3, seat_pos() (panel.h)                 */
    uint8_t wink_l, wink_r;        /* pressed - 0 until the PMU exports A8 (F-009)   */
    uint8_t hazard;                /* 0x100's turn reads TURN_HAZARD (rules flasher) */
    uint32_t hazard_ms;            /* how long it has: the triangle flashes from there */
    uint8_t key_hatch, key_fuel;   /* the CUR's release keys down (0x400's down bits) */
    uint8_t mirror_active;         /* the mirror control pushed or moved (cur_mirror)  */
    uint8_t knob_active;           /* the screen knob turned or pushed in KNOB_LIT_MS */
    uint8_t dash_pct;              /* the dash-light level, climate memory (D-577)  */
    uint8_t climate_off;           /* D-714 tag 12: fan-mode and recirculate dark    */
    uint8_t screen_on;             /* the screen shows a page (screen.h: not SCR_OFF) */
    uint8_t shed;                  /* D-734: the die is hot - every level halved      */
} lights_in_t;

typedef struct {
    uint8_t panel[LED_PANEL_CH];
    uint8_t plate[LED_PLATE_CH];
} lights_out_t;

/* The lights are on as the dash is: PARK or HEAD, on a PMU that is alive.
 * A stale 0x100 is dark - blank, never hold. */
static inline uint8_t lights_on(const lights_in_t *in)
{
    return (uint8_t)(in->pmu_alive && (in->headlight == HL_PARK || in->headlight == HL_HEAD));
}

/* A seat's arc: level n lights n LEDs of its side, counted out from the middle. */
static inline void seat_arc(uint8_t *arc, int8_t pos)
{
    for (int i = 0; i < 6; i++) arc[i] = 0;
    if (pos > 3) pos = 3;
    if (pos < -3) pos = -3;
    for (int n = 1; n <= pos; n++)  arc[2 + n] = LIGHT_FULL;     /* heat 1 is index 3 */
    for (int n = 1; n <= -pos; n++) arc[3 - n] = LIGHT_FULL;     /* cool 1 is index 2 */
}

static inline void lights_step(const lights_in_t *in, lights_out_t *out)
{
    memset(out, 0, sizeof *out);
    uint8_t back  = lights_on(in) ? light_back(in->dash_pct) : 0;
    uint8_t awake = (uint8_t)(in->pmu_alive && in->key_pos != KEY_OFF);
    uint8_t *p = out->panel;

    for (int i = 0; i < LP_RING_N; i++) p[LP_RING0 + i] = back;
    for (int i = 0; i < LP_ROCKER_N; i++) p[LP_ROCKER0 + i] = back;
    p[LP_SEAT_DRV_SYM] = back;   p[LP_SEAT_PASS_SYM] = back;
    p[LP_USB_DRV] = back;        p[LP_USB_PASS] = back;

    p[LP_DEFOG]        = (awake && in->rear_defog)      ? LIGHT_FULL : back;
    p[LP_MIRROR_DEFOG] = (awake && in->mirror_defog)    ? LIGHT_FULL : back;
    if (in->climate_off) {
        p[LP_RECIRC] = 0; p[LP_FAN_MODE] = 0;            /* D-714 tag 12 */
    } else {
        p[LP_RECIRC]   = (awake && in->recirc)          ? LIGHT_FULL : back;
        p[LP_FAN_MODE] = (awake && in->fan_mode_active) ? LIGHT_FULL : back;
    }

    if (in->pmu_alive && in->key_pos == KEY_RUN) {     /* comfort_permitted()'s rule (climate.h) */
        seat_arc(&p[LP_ARC_DRV0],  in->seat_drv);
        seat_arc(&p[LP_ARC_PASS0], in->seat_pass);
    }
    /* the screen's backlight: with the lamps on, one level with the dash (D-577); in
     * daylight at full; dark when the screen shows nothing or the car is asleep */
    if (awake && in->screen_on) p[LP_BACKLIGHT] = lights_on(in) ? dash_pwm(in->dash_pct) : LIGHT_FULL;
    if (in->shed)
        for (int i = 0; i < LED_PANEL_CH; i++) p[i] = (uint8_t)((p[i] + 1) / 2);

    /* the CUR (cur_io U1, D-721 tags 7-8, D-753): every symbol soft with the lights on; a key, the mirror control
     * and the screen knob full while in use; the hazard's triangle dull by day, soft at night, and while the
     * hazards run it flashes full with the flasher's 1.5 Hz from the moment 0x100 reads TURN_HAZARD */
    uint8_t *q = out->plate;
    q[LQ_HATCH]     = (awake && in->key_hatch)     ? LIGHT_FULL : back;
    q[LQ_FUEL_DOOR] = (awake && in->key_fuel)      ? LIGHT_FULL : back;
    q[LQ_MIRROR]    = (awake && in->mirror_active) ? LIGHT_FULL : back;
    q[LQ_KNOB]      = (awake && in->knob_active)   ? LIGHT_FULL : back;
    q[LQ_WINK_L] = in->wink_l ? LIGHT_FULL : back;
    q[LQ_WINK_R] = in->wink_r ? LIGHT_FULL : back;
    uint8_t tri = lights_on(in) ? back : (awake ? LIGHT_DULL : 0);
    q[LQ_HAZARD] = (in->pmu_alive && in->hazard && ((in->hazard_ms / HAZ_HALF_MS) % 2u) == 0) ? LIGHT_FULL : tri;
}

/* ------------------------- the register writes ------------------------- */
/* The one call the host supplies: an I2C write of n bytes, the first the register;
 * 1 on an acknowledge. */
uint8_t lights_hal_write(uint8_t addr, const uint8_t *buf, uint8_t n);

#define LIGHTS_CHUNK      12      /* bytes of data a transaction - inside Wire's 32-byte buffer */
#define LIGHTS_RETRY_MS 1000      /* a silent driver is re-initialised this often */

typedef struct {
    uint8_t  ok_panel, ok_plate;
    uint8_t  sent_panel[LED_PANEL_CH], sent_plate[LED_PLATE_CH];
    uint32_t t_init;
} lights_t;

/* Consecutive registers from reg (both parts auto-increment), in chunks. */
static inline uint8_t is31_write(uint8_t addr, uint8_t reg, const uint8_t *v, uint8_t n)
{
    uint8_t buf[LIGHTS_CHUNK + 1];
    for (uint8_t i = 0; i < n; i = (uint8_t)(i + LIGHTS_CHUNK)) {
        uint8_t m = (uint8_t)((n - i) < LIGHTS_CHUNK ? (n - i) : LIGHTS_CHUNK);
        buf[0] = (uint8_t)(reg + i);
        memcpy(&buf[1], &v[i], m);
        if (!lights_hal_write(addr, buf, (uint8_t)(m + 1))) return 0;
    }
    return 1;
}
static inline uint8_t is31_reg(uint8_t addr, uint8_t reg, uint8_t value)
{
    return is31_write(addr, reg, &value, 1);
}

/* Every channel at 0 PWM, enabled at full current (R_EXT sets IMAX, P192 / R1),
 * the part out of shutdown. */
static inline uint8_t lights_init_panel(lights_t *l)
{
    uint8_t v[LED_PANEL_CH];
    memset(v, 0, sizeof v);
    memset(l->sent_panel, 0, sizeof l->sent_panel);
    uint8_t ok = is31_write(LED_PANEL_ADDR, IS3236_PWM1, v, LED_PANEL_CH);
    memset(v, 0x01, sizeof v);                                 /* on, IMAX */
    ok = (uint8_t)(ok && is31_write(LED_PANEL_ADDR, IS3236_CTRL1, v, LED_PANEL_CH)
                      && is31_reg(LED_PANEL_ADDR, IS3236_GLOBAL, 0x00)
                      && is31_reg(LED_PANEL_ADDR, IS3236_UPDATE, 0x00)
                      && is31_reg(LED_PANEL_ADDR, IS3236_SHUTDOWN, 0x01));
    return l->ok_panel = ok;
}
static inline uint8_t lights_init_plate(lights_t *l)
{
    uint8_t v[LED_PLATE_CH];
    memset(v, 0, sizeof v);
    memset(l->sent_plate, 0, sizeof l->sent_plate);
    const uint8_t ctrl[3] = { 0x3F, 0x3F, 0x3F };
    uint8_t ok = (uint8_t)(is31_write(LED_PLATE_ADDR, IS3218_PWM1, v, LED_PLATE_CH)
                           && is31_write(LED_PLATE_ADDR, IS3218_CTRL1, ctrl, 3)
                           && is31_reg(LED_PLATE_ADDR, IS3218_UPDATE, 0x00)
                           && is31_reg(LED_PLATE_ADDR, IS3218_SHUTDOWN, 0x01));
    return l->ok_plate = ok;
}

/* Writes only what changed since the last acknowledged frame, then latches it
 * with the update register. A driver that does not answer is retried every
 * LIGHTS_RETRY_MS; the other keeps working. Returns the transactions sent. */
static inline int lights_write(lights_t *l, const lights_out_t *o, uint32_t now)
{
    int sent = 0;
    if ((!l->ok_panel || !l->ok_plate) && (uint32_t)(now - l->t_init) >= LIGHTS_RETRY_MS) {
        l->t_init = now;
        if (!l->ok_panel) { lights_init_panel(l); sent++; }
        if (!l->ok_plate) { lights_init_plate(l); sent++; }
    }
    if (l->ok_panel && memcmp(l->sent_panel, o->panel, LED_PANEL_CH)) {
        l->ok_panel = (uint8_t)(is31_write(LED_PANEL_ADDR, IS3236_PWM1, o->panel, LED_PANEL_CH)
                                && is31_reg(LED_PANEL_ADDR, IS3236_UPDATE, 0x00));
        if (l->ok_panel) memcpy(l->sent_panel, o->panel, LED_PANEL_CH);
        else l->t_init = now;                       /* retried a full LIGHTS_RETRY_MS later */
        sent++;
    }
    if (l->ok_plate && memcmp(l->sent_plate, o->plate, LED_PLATE_CH)) {
        l->ok_plate = (uint8_t)(is31_write(LED_PLATE_ADDR, IS3218_PWM1, o->plate, LQ_USED)
                                && is31_reg(LED_PLATE_ADDR, IS3218_UPDATE, 0x00));
        if (l->ok_plate) memcpy(l->sent_plate, o->plate, LED_PLATE_CH);
        else l->t_init = now;
        sent++;
    }
    return sent;
}

#endif /* DCU_LIGHTS_H */
