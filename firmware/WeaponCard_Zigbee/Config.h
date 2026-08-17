#ifndef WEAPON_CARD_CONFIG_H
#define WEAPON_CARD_CONFIG_H

/*
 * Hardware and network settings for the SAMD21 weapon card + UART Zigbee module.
 *
 * Default wiring assumes a 3.3 V Digi XBee S2C / XBee3 (or any transparent UART
 * Zigbee module) on Serial1. Change ZIGBEE_SERIAL if your board maps UART elsewhere.
 *
 *   SAMD21                Zigbee module
 *   3.3V               -> VCC
 *   GND                -> GND
 *   Serial1 TX         -> DIN  (module RX)
 *   Serial1 RX         -> DOUT (module TX)
 *   ZIGBEE_RESET_PIN   -> RESET (optional)
 *
 * Serial1 pins:
 *   Arduino Zero / many SAMD21 cores : D0 = RX, D1 = TX
 *   Arduino MKR family               : D13 = RX, D14 = TX
 */

#include <Arduino.h>

// --- Weapon I/O (unchanged from the WiFi sketch) ---
#define PIN_LASER     12
#define PIN_READY     5
#define PIN_TRB       4
#define PIN_MAG       3
#define PIN_COCKING   11
#define PIN_TRIGGER   2
#define PIN_AUX       6   // original pin 6 enable / laser companion output

// --- Zigbee UART ---
#define ZIGBEE_SERIAL            Serial1
#define ZIGBEE_BAUD              9600
#define ZIGBEE_RESET_PIN         -1     // set to a GPIO (e.g. 7) if RESET is wired
#define ZIGBEE_RX_BUFFER_SIZE    512
#define ZIGBEE_RX_STALE_MS       1000   // drop a partial frame after this idle time
#define ZIGBEE_MSG_TERMINATOR    '$'    // IIS command frames end with '$'

// Optional AT-command programming of a Digi XBee on boot.
// Leave 0 if the module is already configured in XCTU / a production jig.
#ifndef ZIGBEE_CONFIGURE_ON_BOOT
#define ZIGBEE_CONFIGURE_ON_BOOT 0
#endif

#define ZIGBEE_PAN_ID            "1A2B" // must match the coordinator
#define ZIGBEE_DEST_HIGH         "0"    // 0 + 0 = coordinator
#define ZIGBEE_DEST_LOW          "0"

// Diagnosis mode used to spam TCP every loop iteration. Zigbee cannot sustain
// that rate; send sensor telemetry on this interval instead.
#define DIAGNOSIS_INTERVAL_MS    100

#endif
