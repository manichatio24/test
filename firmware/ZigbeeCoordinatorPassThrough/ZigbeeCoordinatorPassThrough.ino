/*
 * USB <-> Zigbee coordinator pass-through
 *
 * Flash this to a second SAMD21 (or any 3.3 V Arduino) that has a Zigbee
 * coordinator module on Serial1. The PC then talks to this board over USB
 * serial, and gateway/zigbee_iis_bridge.py forwards that stream to IIS.
 *
 * If you already have a Digi USB explorer / XCTU stick as coordinator,
 * you do not need this sketch — point the Python bridge at that COM port.
 */

#include <Arduino.h>

#ifndef ZIGBEE_BAUD
#define ZIGBEE_BAUD 9600
#endif

void setup() {
  Serial.begin(115200);
  Serial1.begin(ZIGBEE_BAUD);
}

void loop() {
  while (Serial.available()) {
    Serial1.write(Serial.read());
  }
  while (Serial1.available()) {
    Serial.write(Serial1.read());
  }
}
