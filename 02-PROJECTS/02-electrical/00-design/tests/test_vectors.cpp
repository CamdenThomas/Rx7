/* test_vectors.cpp - the CAN map held to the record (Y8).
 *
 * can_vectors.h is generated from can_messages.csv / can_fields.csv by gen_vectors.py;
 * can_map.h is the firmware's hand-written map. Every static_assert below fails to COMPILE
 * when the two disagree, so a frame id, a timeout or a bit the record moves cannot be built
 * into a Teensy until can_map.h follows it. There is nothing to run: compiling is the test.
 */
#include <cstdint>
#include <cstdio>
#include "../display-unit/firmware/du/can_map.h"
#include "../display-unit/firmware/du/warn_bands.h"
#include "../control-unit/firmware/cu/cur.h"
#include "../control-unit/firmware/cu/lights.h"
#include "can_vectors.h"

/* the CUR's pins and lights are cur_io's (D-753): port 0 bit n is pin 4 + n, port 1 bit n pin 13 + n */
#define CUR_PIN_BIT(pin) ((uint16_t)((pin) <= 11 ? (1u << ((pin) - 4)) : (1u << (8 + (pin) - 13))))
#define SAME_CUR(m) static_assert(m == CUR_PIN_BIT(V_##m##_PIN), #m " is not on cur_io's pin")
SAME_CUR(CUR_MIR_RIGHT); SAME_CUR(CUR_KNOB_B); SAME_CUR(CUR_KNOB_PUSH); SAME_CUR(CUR_MIR_PUSH); SAME_CUR(CUR_KEY_HATCH);
SAME_CUR(CUR_KEY_FUEL); SAME_CUR(CUR_MIR_LEFT); SAME_CUR(CUR_MIR_DOWN); SAME_CUR(CUR_MIR_UP); SAME_CUR(CUR_KNOB_A);
#define SAME_LQ(m) static_assert(m == V_##m, #m " is not on cur_io's channel")
SAME_LQ(LQ_WINK_L); SAME_LQ(LQ_WINK_R); SAME_LQ(LQ_HATCH); SAME_LQ(LQ_FUEL_DOOR); SAME_LQ(LQ_HAZARD); SAME_LQ(LQ_MIRROR); SAME_LQ(LQ_KNOB);

#define SAME_ID(S)  static_assert(ID_##S == V_ID_##S, "frame id " #S " disagrees with the record")
#define SAME_TMO(S) static_assert(TMO_##S == V_TMO_##S, "timeout " #S " disagrees with the record")
#define SAME_BIT(M) static_assert(M == (1u << V_##M), "bit " #M " disagrees with the record")

SAME_ID(PMU_STATE);   SAME_ID(PMU_POWER);   SAME_ID(PMU_OUTPUTS); SAME_ID(PMU_CHANNEL);
SAME_ID(ICU_SENSORS); SAME_ID(ICU_HEALTH);  SAME_ID(ICU_BODY);    SAME_ID(ICU_BATT);
SAME_ID(ICU_CELLS);   SAME_ID(ICU_BATT_EXT); SAME_ID(DCU_CLIMATE); SAME_ID(DCU_COMFORT);
SAME_ID(DCU_RADAR);   SAME_ID(PANEL_KEYS);
SAME_ID(ECU_STREAM0); SAME_ID(ECU_STREAM1); SAME_ID(ECU_STREAM2); SAME_ID(ECU_STREAM3);
SAME_ID(ECU_STREAM4); SAME_ID(ECU_STREAM5); SAME_ID(ECU_STREAM6); SAME_ID(ECU_STREAM7);

SAME_TMO(PMU_STATE);  SAME_TMO(PMU_POWER);  SAME_TMO(PMU_OUTPUTS); SAME_TMO(ICU_SENSORS);
SAME_TMO(ICU_BODY);   SAME_TMO(ICU_BATT);   SAME_TMO(DCU_CLIMATE); SAME_TMO(DCU_COMFORT);
SAME_TMO(PANEL_KEYS); SAME_TMO(ECU_STREAM0); SAME_TMO(ECU_STREAM2); SAME_TMO(ECU_STREAM3);
SAME_TMO(ECU_STREAM4);

SAME_BIT(WAKE_ACC);  SAME_BIT(WAKE_RUN);  SAME_BIT(WAKE_A8);
SAME_BIT(WAKE_SELF); SAME_BIT(WAKE_DCU);   /* b2 / b5 reserved (D-686, D-679) */
SAME_BIT(FAULT_SOFTFUSE); SAME_BIT(FAULT_UNDERVOLT); SAME_BIT(FAULT_OVERVOLT); SAME_BIT(FAULT_OVERTEMP);
SAME_BIT(INFAULT_A1); SAME_BIT(INFAULT_A2); SAME_BIT(INFAULT_A3); SAME_BIT(INFAULT_A4);
SAME_BIT(INFAULT_A8); SAME_BIT(INFAULT_A15);   /* b4 / b5 reserved (D-690, D-686) */
SAME_BIT(SENS_RPM); SAME_BIT(SENS_WATER); SAME_BIT(SENS_OILTEMP); SAME_BIT(SENS_OILPRESS);
SAME_BIT(SENS_VSS); SAME_BIT(SENS_FUEL);
SAME_BIT(SFAULT_OPEN); SAME_BIT(SFAULT_SHORT); SAME_BIT(SFAULT_RANGE); SAME_BIT(SFAULT_IMPLAUSIBLE);
SAME_BIT(CANH_PMU); SAME_BIT(CANH_DCU); SAME_BIT(CANH_ECU);
SAME_BIT(TT_CHARGE); SAME_BIT(TT_BRAKE); SAME_BIT(TT_TURN_L); SAME_BIT(TT_TURN_R); SAME_BIT(TT_HIGH_BEAM);
SAME_BIT(BATT_ADV_FRESH); SAME_BIT(BATT_GATT_CONN); SAME_BIT(BATT_CELLS_FRESH);
SAME_BIT(BATT_CSUM_FAILED); SAME_BIT(BATT_RADIO_LOST);
SAME_BIT(BAND_X); SAME_BIT(BAND_K); SAME_BIT(BAND_KA); SAME_BIT(BAND_LASER);
SAME_BIT(PK_DEFOG); SAME_BIT(PK_HATCH); SAME_BIT(PK_FUEL_DOOR); SAME_BIT(PK_HVAC_MODE);
SAME_BIT(PK_RECIRC); SAME_BIT(PK_WIN_DRV_UP); SAME_BIT(PK_WIN_DRV_DN); SAME_BIT(PK_WIN_PASS_UP);
SAME_BIT(PK_WIN_PASS_DN); SAME_BIT(PK_MIRROR_PRESS); SAME_BIT(PK_MIRROR_DEFOG); SAME_BIT(PK_CENTRE_PUSH);
SAME_BIT(PK_SCREEN_PUSH);

/* the DU's warning bands (D-750, D-751): every figure in warn_bands.h is the record's params du_warn_* */
#define SAME_WARN(M) static_assert(DU_WARN_##M == V_DU_WARN_##M, "band " #M " disagrees with the record (params du_warn_*)")
SAME_WARN(WATER_C_1); SAME_WARN(WATER_C_2); SAME_WARN(WATER_C_3);
SAME_WARN(OIL_TEMP_C_1); SAME_WARN(OIL_TEMP_C_2); SAME_WARN(OIL_TEMP_C_3);
SAME_WARN(FUEL_PCT_1); SAME_WARN(FUEL_PCT_2); SAME_WARN(FUEL_PCT_3);
SAME_WARN(VOLTS_LOW_X10_1); SAME_WARN(VOLTS_LOW_X10_2); SAME_WARN(VOLTS_LOW_X10_3);
SAME_WARN(VOLTS_HIGH_X10_1); SAME_WARN(VOLTS_HIGH_X10_2); SAME_WARN(VOLTS_HIGH_X10_3);
SAME_WARN(BATTERY_PCT_1); SAME_WARN(BATTERY_PCT_2); SAME_WARN(BATTERY_PCT_3);
SAME_WARN(RPM_1); SAME_WARN(RPM_2); SAME_WARN(RPM_3);
SAME_WARN(OIL_PRESS_PCT_1); SAME_WARN(OIL_PRESS_PCT_2); SAME_WARN(OIL_PRESS_PCT_3);
SAME_WARN(OIL_PRESS_MIN_RPM_LO); SAME_WARN(OIL_PRESS_MIN_CBAR_LO); SAME_WARN(OIL_PRESS_MIN_RPM_HI); SAME_WARN(OIL_PRESS_MIN_CBAR_HI);

/* the key-position enum carries the record's FAULT value (0x100 byte 0, R11) */
static_assert(KEY_FAULT == 4, "KEY_FAULT must be 4 (can_fields 0x100/0)");

int main() {
    std::printf("CAN map vectors: every frame id, timeout and bit in can_map.h agrees with the record\n");
    return 0;
}
