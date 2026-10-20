/*
 * cur.h — the Control Unit Remote's I/O expander: the hatch and fuel-door keys, the
 * mirror control's four directions and push, the screen knob's quadrature and push
 * (Y80; D-604, D-615)
 *
 * The CUR board (00-design/control-unit/control-unit-remote/cad/cur-board, drawn by
 * 00-design/tools/cur_board_sch.py) carries a PCA9555 at 0x20 on its own 3.3 V, with no
 * INT line: the link is four wires (D-604), so the CU polls it on Wire - the bus the
 * carrier's two TCA9539s (tca9539.h) and the LED drivers (lights.h) share. The PCA9555's
 * registers are the TCA9539's (input 0x00 / 0x01, output 0x02 / 0x03, polarity 0x04 /
 * 0x05, configuration 0x06 / 0x07, 1 = input), its inputs carry 100 k pull-ups, so a
 * closed switch reads low and an unused port high. The bus is the exp_hal_write /
 * exp_hal_read pair tca9539.h declares; cu.ino implements them on Wire, the tests mock them.
 *
 * Read every scan (cu.ino's loop, about 5 ms): the knob's quadrature is counted here, so
 * the poll has to see every edge - ENC1 is the ALPS EC09E1524417 (D-759), 15 pulses and 30
 * detents a turn, two steps a detent (CUR_KNOB_STEPS): 200 scans a second keep up with 200 rpm,
 * over its 60 rpm operating limit (cur_verify.py; confirm on the bench). A silent expander (the pigtail unplugged, its regulator down) reads
 * as nothing pressed and is set up again every CUR_RETRY_MS. The winks and the hazard are
 * not here: their lines run to the PMU box on the pigtail (D-615).
 *
 * Owns (R6), from 02-PROJECTS/02-electrical/data:
 *   dcu_channels   SN18 (the mirror control, the CUR's 4-way since D-615), SN32 (the
 *                  screen knob), SN19's hatch and fuel-door keys (the CUR's since D-615)
 *   housings       DP-CUR 1-4, the I2C link (D-604)
 *   parts          P156 (the 4-way), P199 (the two keys), P219 (the encoder), P250 (the
 *                  expander and its regulator)
 *   cur_io         U2's rows: each input's pin (D-753) - tests/gen_vectors.py writes them
 *                  into can_vectors.h and test_vectors.cpp holds every CUR_* below to them
 * Pin map: the PCA9555PW's pins, port 0 bit n is pin 4 + n, port 1 bit n is pin 13 + n.
 * Rulings: D-604 (the link), D-615 (the board), D-492 (the mirror select), D-580 (the knob).
 */

#ifndef CUR_H
#define CUR_H

#include <stdint.h>
#include "panel.h"      /* PK_*, AXIS_*, MIRROR_SIGN_*, enc_t / enc_step */
#include "tca9539.h"    /* exp_hal_*, the register numbers */

#define CUR_ADDR            0x20    /* A0 = A1 = A2 = GND on the sheet (cur_board_sch.py) */
#define CUR_RETRY_MS        1000    /* a silent expander is set up again this often */
#define CUR_P0(bit)         ((uint16_t)(1u << (bit)))
#define CUR_P1(bit)         ((uint16_t)(1u << (8 + (bit))))

/* cur_io U2 (D-753): PCA9555PW pin -> net. Every switch is to GND. */
#define CUR_MIR_RIGHT       CUR_P0(0)   /* pin 4  - SW6, the 4-way's right          */
#define CUR_KNOB_B          CUR_P0(1)   /* pin 5  - ENC1 B                          */
#define CUR_KNOB_PUSH       CUR_P0(2)   /* pin 6  - ENC1's push (PK_SCREEN_PUSH)    */
#define CUR_MIR_PUSH        CUR_P0(3)   /* pin 7  - SW6's centre push (the select)  */
#define CUR_KEY_HATCH       CUR_P0(4)   /* pin 8  - SW1 (PK_HATCH)                  */
#define CUR_KEY_FUEL        CUR_P0(5)   /* pin 9  - SW2 (PK_FUEL_DOOR)              */
#define CUR_MIR_LEFT        CUR_P0(6)   /* pin 10 - SW6 left                        */
#define CUR_MIR_DOWN        CUR_P1(2)   /* pin 15 - SW6 down                        */
#define CUR_MIR_UP          CUR_P1(6)   /* pin 19 - SW6 up                          */
#define CUR_KNOB_A          CUR_P1(7)   /* pin 20 - ENC1 A                          */
#define CUR_USED            (CUR_MIR_RIGHT | CUR_KNOB_B | CUR_KNOB_PUSH | CUR_MIR_PUSH | CUR_KEY_HATCH \
                             | CUR_KEY_FUEL | CUR_MIR_LEFT | CUR_MIR_DOWN | CUR_MIR_UP | CUR_KNOB_A)
#define CUR_IDLE            0xFFFF  /* every port on its pull-up: nothing pressed   */
#define CUR_KEYS_PK         (PK_HATCH | PK_FUEL_DOOR | PK_MIRROR_PRESS | PK_SCREEN_PUSH)

/* Clockwise must step the Display Unit's pages forward (D-580): confirm on the bench, and
 * flip this if the knob reads backwards - A and B are the sheet's, not swapped here. */
#define CUR_KNOB_SIGN       1
#define CUR_KNOB_STEPS      2       /* ENC1, the ALPS EC09E1524417: 15 pulses, 30 detents a turn (D-759, 00-CAR SP-8293) */

typedef struct {
    uint16_t in;        /* the last read; CUR_IDLE while silent               */
    uint8_t  ok;        /* every transaction since the set-up acknowledged     */
    enc_t    knob;      /* ENC1's quadrature state                             */
    int      detents;   /* since cur_knob_take, clockwise positive             */
    uint32_t t_init;    /* the last set-up, or the last failure: the retry runs from it */
} cur_t;

static inline uint8_t cur_knob_ab(uint16_t in)
{
    return (uint8_t)(((in & CUR_KNOB_A) ? 2u : 0u) | ((in & CUR_KNOB_B) ? 1u : 0u));
}

/* Both input ports in one read; the knob's edge counted from the levels. */
static inline uint8_t cur_read(cur_t *c)
{
    uint8_t b[2] = { 0, 0 };
    if (!exp_hal_read(CUR_ADDR, TCA_REG_INPUT0, b, 2)) { c->ok = 0; c->in = CUR_IDLE; return 0; }
    c->in = (uint16_t)(b[0] | (b[1] << 8));
    c->detents += enc_step_n(&c->knob, cur_knob_ab(c->in), CUR_KNOB_STEPS) * CUR_KNOB_SIGN;
    return 1;
}

/* Boot and every retry: polarity plain, every port an input (the power-up state, written
 * so a part that lost its supply comes back the same), then one read that seeds the knob's
 * state so its first edge is not a phantom detent. */
static inline uint8_t cur_init(cur_t *c)
{
    const uint8_t pol[3] = { TCA_REG_POLARITY0, 0x00, 0x00 };
    const uint8_t cfg[3] = { TCA_REG_CONFIG0, 0xFF, 0xFF };
    c->ok = 1;
    c->in = CUR_IDLE;
    c->detents = 0;
    if (!exp_hal_write(CUR_ADDR, pol, 3)) c->ok = 0;
    if (!exp_hal_write(CUR_ADDR, cfg, 3)) c->ok = 0;
    if (c->ok && cur_read(c)) {
        c->knob.ab = cur_knob_ab(c->in);
        c->knob.sub = 0;
        c->detents = 0;
    }
    if (!c->ok) c->in = CUR_IDLE;
    return c->ok;
}

/* One scan: read it, or try to set it up again once CUR_RETRY_MS have passed. */
static inline void cur_service(cur_t *c, uint32_t now)
{
    if (!c->ok) {
        if ((uint32_t)(now - c->t_init) >= CUR_RETRY_MS) { c->t_init = now; cur_init(c); }
        return;
    }
    if (!cur_read(c)) c->t_init = now;
}

/* The CUR's keys as 0x400 bits, for panel_keys_step with the matrix's: debounced, held
 * and masked there like every key. */
static inline uint16_t cur_keys(const cur_t *c)
{
    uint16_t k = 0;
    if (!(c->in & CUR_KEY_HATCH)) k |= PK_HATCH;
    if (!(c->in & CUR_KEY_FUEL))  k |= PK_FUEL_DOOR;
    if (!(c->in & CUR_MIR_PUSH))  k |= PK_MIRROR_PRESS;
    if (!(c->in & CUR_KNOB_PUSH)) k |= PK_SCREEN_PUSH;
    return k;
}

/* The 4-way for mirror_step: one direction closed is that axis and sign; two at once (a
 * hand between positions, or a stuck contact) is nothing - the heads stop rather than
 * guess. The push is the select (PK_MIRROR_PRESS), not a direction. */
static inline void cur_mirror(const cur_t *c, uint8_t *axis, int8_t *dir)
{
    uint8_t up = !(c->in & CUR_MIR_UP), dn = !(c->in & CUR_MIR_DOWN);
    uint8_t lf = !(c->in & CUR_MIR_LEFT), rt = !(c->in & CUR_MIR_RIGHT);
    *axis = AXIS_NONE; *dir = 0;
    if ((uint8_t)(up + dn + lf + rt) != 1) return;
    if (up || dn) { *axis = AXIS_Y; *dir = (int8_t)(up ? MIRROR_SIGN_Y : -MIRROR_SIGN_Y); }
    else          { *axis = AXIS_X; *dir = (int8_t)(rt ? MIRROR_SIGN_X : -MIRROR_SIGN_X); }
}

/* The detents since the last call, clockwise positive (for sknob_step). */
static inline int cur_knob_take(cur_t *c)
{
    int d = c->detents;
    c->detents = 0;
    return d;
}

#endif /* CUR_H */
