/*
 * screen_knob.h — the screen knob: the Display Unit's pages and brightness (F-020)
 *
 * D-580 moved the Display Unit's page button onto a knob the DCU reads, and D-581
 * put that knob on the CUR. It is a detented 9 mm encoder with a push on the CUR
 * board (ENC1, D-615), read through the CUR's PCA9555 every scan (cur.h, Y80),
 * which counts the detents. What it does:
 *   PAGES    by default - a detent steps the Display Unit's page, clockwise to
 *            the next; sent as a rolling count (0x400 byte 4), so the Display
 *            Unit steps by the difference and a lost frame loses no step;
 *   BRIGHT   after a click - anticlockwise brighter, clockwise dimmer, DISP_PCT_STEP
 *            a detent, DISP_PCT_MIN..100 (climate.h), kept in the climate memory
 *            and sent in 0x400 byte 5;
 * back to PAGES after SKNOB_REST_MS with no turn, or on a second click. A click is
 * a push let go before KEY_HELD_MS with no turn while it was down: a longer push is
 * a hold (0x400 byte 3 b6) - the Display Unit opens pairing on a 3 s one (D-494 as
 * D-580 amends it) - and changes nothing here. The push itself is PK_SCREEN_PUSH,
 * debounced and held with the other keys (panel.h).
 *
 * Pure, so 00-design/tests/test_dcu.cpp holds it; cu.ino moves the bytes.
 *
 * Owns (R6), from 02-PROJECTS/02-electrical/data:
 *   dcu_channels  SN32 (the knob and its behaviour; cur.h reads it)
 *   can_fields    0x400/1 b6, 0x400/3 b6, 0x400/4 (the count), 0x400/5 (the level)
 *   parts         P219 (the encoder)
 * Rulings: D-580, D-581, D-494 (pairing, its trigger amended).
 */

#ifndef SCREEN_KNOB_H
#define SCREEN_KNOB_H

#include <stdint.h>
#include "can_map.h"
#include "panel.h"      /* KEY_HELD_MS, and climate.h's display level */

/* ------------- the knob itself -------------
 * ENC1 on the CUR board (P219, D-615): its A / B and its push are three ports of the CUR's
 * PCA9555, read every scan by cur.h, which counts the detents (enc_step, as the panel's
 * knobs are counted) and raises PK_SCREEN_PUSH. The Adafruit seesaw board D-581 put there
 * (0x36) went with D-615. */
#define SKNOB_REST_MS       3000   /* D-580: back to pages after 3 s at rest */

/* ------------- what the knob sets ------------- */
enum { SKNOB_PAGES = 0, SKNOB_BRIGHT };

typedef struct {
    uint8_t  mode;          /* SKNOB_*                                   */
    uint8_t  count;         /* the page count, rolling (0x400 byte 4)    */
    uint8_t  push_prev;     /* the push as 0x400 reported it last scan   */
    uint8_t  turned;        /* a detent while the push was down          */
    uint32_t t_press;       /* the push went down                        */
    uint32_t t_last;        /* the last detent, press or release         */
} sknob_t;

/* One scan. down: 0x400's down bits (panel_keys_step), so the push is debounced and
 * masked as every key is; detents: clockwise positive, since the last call; level:
 * the climate memory's display level, stepped in BRIGHT. */
static inline void sknob_step(sknob_t *k, uint8_t *level, uint16_t down, int detents, uint32_t now)
{
    uint8_t push = (uint8_t)((down & PK_SCREEN_PUSH) != 0);
    if (k->mode == SKNOB_BRIGHT && !push && (uint32_t)(now - k->t_last) >= SKNOB_REST_MS)
        k->mode = SKNOB_PAGES;
    if (push && !k->push_prev) { k->t_press = now; k->turned = 0; k->t_last = now; }
    if (!push && k->push_prev) {
        if (!k->turned && (uint32_t)(now - k->t_press) < KEY_HELD_MS)
            k->mode = (uint8_t)(k->mode == SKNOB_PAGES ? SKNOB_BRIGHT : SKNOB_PAGES);
        k->t_last = now;
    }
    if (detents) {
        k->t_last = now;
        if (push) k->turned = 1;
        if (k->mode == SKNOB_PAGES) k->count = (uint8_t)(k->count + detents);
        else *level = disp_clamp((int)disp_clamp(*level ? *level : DISP_PCT_MAX) - detents * DISP_PCT_STEP);
    }
    k->push_prev = push;
}

#endif /* SCREEN_KNOB_H */
