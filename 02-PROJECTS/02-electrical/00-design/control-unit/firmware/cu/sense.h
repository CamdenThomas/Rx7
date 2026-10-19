/*
 * sense.h — the four PROFETs' current sense on the ADS1115-Q1 (U15): the seats, the
 * mirror heat, the windows (Y101; D-733, D-734)
 *
 * Each PROFET's IS pin sources a current proportional to its load (IL / kILIS) into a
 * 1.2 k RSENSE, read through 4.7 k and 100 nF by U15 at 0x48, single-shot, one input a
 * conversion, round-robin. A fault (over-current, over-temperature, a short to VS) drives
 * IS to IIS(FAULT), at least 6 mA - 7.2 V on the resistor, held at the ADC's clamp - so a
 * reading at SENSE_FAULT_V or above is a fault, not a current. The seat switches report
 * only while their DEN is high, the channel their DSEL selects: the host raises DEN for a
 * seat that is driving and points DSEL at the channel that is on (sense_select).
 *
 * Owns (R6), from 02-PROJECTS/02-electrical/data and 00-CAR:
 *   dcu_channels   SN16 (the seats' sense on U15 AIN0 / AIN1, the mirror heat's AIN2), SN22
 *                  (the windows' AIN3); the 0x310 bus current (can_fields)
 *   00-CAR specs   SP-8277 (BTS7008-2EPA kILIS 5450), SP-8278 (BTT6050 1500, BTT6200 300;
 *                  IIS(FAULT) 6 mA minimum)
 * The bus is one call the host supplies, exp_hal_write / exp_hal_read (tca9539.h's).
 */

#ifndef DCU_SENSE_H
#define DCU_SENSE_H

#include <stdint.h>
#include "pins.h"
#include "tca9539.h"

#define ADS_REG_CONV        0x00
#define ADS_REG_CONFIG      0x01
#define ADS_CONV_MS         9           /* 128 SPS: 7.8 ms a conversion, and a margin */
#define ADS_LSB_UV          125         /* PGA +-4.096 V: 125 uV a count             */
#define SENSE_RSENSE_OHM    1200.0f     /* R86 / R87 / R24 / R33 (D-733)              */
#define SENSE_FAULT_V       3.0f        /* above any healthy current at RSENSE 1.2 k: a fault */

/* kILIS per input (00-CAR SP-8277, SP-8278), the order of ADS_* in pins.h */
static const float SENSE_KILIS[ADS_COUNT] = { 5450.0f, 5450.0f, 1500.0f, 300.0f };

/* Single-shot, AINn against GND, +-4.096 V, 128 SPS, the comparator off (TI ADS1115 table 8-3). */
static inline uint16_t ads_config(uint8_t ch)
{
    return (uint16_t)(0x8000u | ((uint16_t)(4u + (ch & 3u)) << 12) | (1u << 9) | (1u << 8) | (4u << 5) | 3u);
}

typedef struct {
    uint8_t  ok;                    /* the last transaction acknowledged          */
    uint8_t  ch;                    /* the input converting now                   */
    uint32_t t_start;               /* when it was started                        */
    float    volts[ADS_COUNT];      /* the last reading of each, V                */
    uint8_t  fault[ADS_COUNT];      /* the last reading was a fault level         */
} sense_t;

static inline uint8_t sense_start(sense_t *s, uint32_t now)
{
    uint16_t c = ads_config(s->ch);
    uint8_t b[3] = { ADS_REG_CONFIG, (uint8_t)(c >> 8), (uint8_t)c };
    s->t_start = now;
    return s->ok = exp_hal_write(ADS_ADDR, b, 3);
}

/* Each scan: once a conversion has had ADS_CONV_MS, read it and start the next input.
 * Returns 1 when a reading landed. A silent ADC is retried each time. */
static inline uint8_t sense_service(sense_t *s, uint32_t now)
{
    if ((uint32_t)(now - s->t_start) < ADS_CONV_MS) return 0;
    uint8_t got = 0;
    if (s->ok) {
        uint8_t b[2];
        if (exp_hal_read(ADS_ADDR, ADS_REG_CONV, b, 2)) {
            int16_t raw = (int16_t)((b[0] << 8) | b[1]);
            float v = raw <= 0 ? 0.0f : (float)raw * (float)ADS_LSB_UV * 1e-6f;
            s->volts[s->ch] = v;
            s->fault[s->ch] = (uint8_t)(v >= SENSE_FAULT_V);
            got = 1;
        } else s->ok = 0;
    }
    s->ch = (uint8_t)((s->ch + 1) % ADS_COUNT);
    sense_start(s, now);
    return got;
}

/* The load current an input reports, A: IL = V / RSENSE x kILIS; 0 on a fault level. */
static inline float sense_amps(const sense_t *s, uint8_t ch)
{
    if (ch >= ADS_COUNT || s->fault[ch]) return 0.0f;
    return s->volts[ch] / SENSE_RSENSE_OHM * SENSE_KILIS[ch];
}

/* 0x310's bus current, 0.01 A counts: the two seats and the mirror heat (the windows'
 * coils are logic 12 V, not the comfort feeds). */
static inline uint16_t sense_bus_ca(const sense_t *s)
{
    float a = sense_amps(s, ADS_SEAT_DRV) + sense_amps(s, ADS_SEAT_PASS) + sense_amps(s, ADS_MIRROR_HEAT);
    float ca = a * 100.0f + 0.5f;
    return (uint16_t)(ca > 65535.0f ? 65535.0f : ca);
}

/* U13's seat-switch diagnosis lines for this scan: a seat's DEN high while either of its
 * channels drives, DSEL on the one that does (heat OUT0 = 0, cool OUT1 = 1; never both,
 * D-073). on: comfort_drive()'s outputs, CMF_* order. */
static inline uint16_t sense_select(const uint8_t on[5])
{
    uint16_t w = 0;
    if (on[0] || on[2]) { w |= EXP2_SEAT_DEN_DRV;  if (on[2]) w |= EXP2_SEAT_DSEL_DRV; }
    if (on[1] || on[3]) { w |= EXP2_SEAT_DEN_PASS; if (on[3]) w |= EXP2_SEAT_DSEL_PASS; }
    return w;
}

#endif /* DCU_SENSE_H */
