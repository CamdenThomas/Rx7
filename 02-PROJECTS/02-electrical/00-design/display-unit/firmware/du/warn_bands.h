/*
 * warn_bands.h - when each of the DU's gauges fades yellow - orange - red (D-750, D-751): the record's params du_warn_*,
 * each yellow / orange / red. tests/test_vectors.cpp holds every figure here to the record (gen_vectors.py emits
 * them), so a band moved in the record fails the build until this follows.
 */
#ifndef DU_WARN_BANDS_H
#define DU_WARN_BANDS_H

#define DU_WARN_WATER_C_1        100     /* C, at or above                       */
#define DU_WARN_WATER_C_2        103
#define DU_WARN_WATER_C_3        105
/* oil pressure (D-751): the BP's factory hot minimum at the rpm (00-CAR SP-1885) - a straight line between the two
 * points, flat beyond - and the gauge yellow, orange, red at or below these % of it, engine running only */
#define DU_WARN_OIL_PRESS_MIN_RPM_LO   1000
#define DU_WARN_OIL_PRESS_MIN_CBAR_LO   100
#define DU_WARN_OIL_PRESS_MIN_RPM_HI   3000
#define DU_WARN_OIL_PRESS_MIN_CBAR_HI   295
#define DU_WARN_OIL_PRESS_PCT_1         100
#define DU_WARN_OIL_PRESS_PCT_2          85
#define DU_WARN_OIL_PRESS_PCT_3          70
#define DU_WARN_OIL_TEMP_C_1     120     /* C, at or above                       */
#define DU_WARN_OIL_TEMP_C_2     130
#define DU_WARN_OIL_TEMP_C_3     140
#define DU_WARN_FUEL_PCT_1        25     /* %, at or below                       */
#define DU_WARN_FUEL_PCT_2        15
#define DU_WARN_FUEL_PCT_3         8
#define DU_WARN_VOLTS_LOW_X10_1  124     /* 0.1 V, at or below                   */
#define DU_WARN_VOLTS_LOW_X10_2  120
#define DU_WARN_VOLTS_LOW_X10_3  115
#define DU_WARN_VOLTS_HIGH_X10_1 146     /* 0.1 V, at or above                   */
#define DU_WARN_VOLTS_HIGH_X10_2 150
#define DU_WARN_VOLTS_HIGH_X10_3 155
#define DU_WARN_BATTERY_PCT_1     40     /* %, at or below (state of charge)     */
#define DU_WARN_BATTERY_PCT_2     25
#define DU_WARN_BATTERY_PCT_3     15
#define DU_WARN_RPM_1           6000     /* the tach fades from here ...         */
#define DU_WARN_RPM_2           6500
#define DU_WARN_RPM_3           7000     /* ... red at the BP's redline (D-751)   */

/* the BP's minimum oil pressure at an rpm, 0.01 bar */
static inline float du_oil_min_cbar(int rpm)
{
    if (rpm <= DU_WARN_OIL_PRESS_MIN_RPM_LO) return DU_WARN_OIL_PRESS_MIN_CBAR_LO;
    if (rpm >= DU_WARN_OIL_PRESS_MIN_RPM_HI) return DU_WARN_OIL_PRESS_MIN_CBAR_HI;
    return DU_WARN_OIL_PRESS_MIN_CBAR_LO + (float)(rpm - DU_WARN_OIL_PRESS_MIN_RPM_LO) *
           (DU_WARN_OIL_PRESS_MIN_CBAR_HI - DU_WARN_OIL_PRESS_MIN_CBAR_LO) / (DU_WARN_OIL_PRESS_MIN_RPM_HI - DU_WARN_OIL_PRESS_MIN_RPM_LO);
}

#endif /* DU_WARN_BANDS_H */
