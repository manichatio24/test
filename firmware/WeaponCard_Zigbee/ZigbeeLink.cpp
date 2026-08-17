#include "ZigbeeLink.h"
#include <string.h>

ZigbeeLink Zigbee;

void ZigbeeLink::pulseReset() {
  if (ZIGBEE_RESET_PIN < 0) {
    return;
  }
  pinMode(ZIGBEE_RESET_PIN, OUTPUT);
  digitalWrite(ZIGBEE_RESET_PIN, LOW);
  delay(10);
  digitalWrite(ZIGBEE_RESET_PIN, HIGH);
  delay(400);
}

bool ZigbeeLink::enterCommandMode() {
  delay(1100);
  ZIGBEE_SERIAL.print(F("+++"));
  delay(1100);

  unsigned long start = millis();
  String resp;
  while (millis() - start < 500) {
    while (ZIGBEE_SERIAL.available()) {
      char c = (char)ZIGBEE_SERIAL.read();
      resp += c;
    }
    if (resp.indexOf("OK") >= 0) {
      return true;
    }
  }
  return resp.indexOf("OK") >= 0;
}

bool ZigbeeLink::atCommand(const char *cmd) {
  ZIGBEE_SERIAL.print(cmd);
  ZIGBEE_SERIAL.print(F("\r"));

  unsigned long start = millis();
  String resp;
  while (millis() - start < 800) {
    while (ZIGBEE_SERIAL.available()) {
      char c = (char)ZIGBEE_SERIAL.read();
      resp += c;
    }
    if (resp.indexOf("OK") >= 0) {
      return true;
    }
  }
  Serial.print(F("Zigbee AT failed: "));
  Serial.println(cmd);
  return false;
}

bool ZigbeeLink::configureNetwork() {
  if (!enterCommandMode()) {
    Serial.println(F("Zigbee: could not enter AT command mode"));
    return false;
  }

  bool ok = true;
  ok = atCommand("ATCE0") && ok;                          // end device / router, not coordinator
  String id = String("ATID") + ZIGBEE_PAN_ID;
  ok = atCommand(id.c_str()) && ok;
  String dh = String("ATDH") + ZIGBEE_DEST_HIGH;
  String dl = String("ATDL") + ZIGBEE_DEST_LOW;
  ok = atCommand(dh.c_str()) && ok;
  ok = atCommand(dl.c_str()) && ok;
  ok = atCommand("ATJV1") && ok;                          // verify join
  ok = atCommand("ATAP0") && ok;                          // transparent mode
  ok = atCommand("ATWR") && ok;                           // persist
  atCommand("ATCN");                                      // exit command mode
  delay(200);
  return ok;
}

void ZigbeeLink::begin() {
  pulseReset();
  ZIGBEE_SERIAL.begin(ZIGBEE_BAUD);
  delay(50);
  while (ZIGBEE_SERIAL.available()) {
    ZIGBEE_SERIAL.read();
  }

#if ZIGBEE_CONFIGURE_ON_BOOT
  ready_ = configureNetwork();
#else
  ready_ = true;
#endif

  if (ready_) {
    Serial.println(F("Zigbee UART link ready"));
  } else {
    Serial.println(F("Zigbee UART link started but AT config failed"));
    ready_ = true; // still allow transparent I/O if the module was pre-configured
  }
}

bool ZigbeeLink::sendLine(const String &payload) {
  ZIGBEE_SERIAL.print(payload);
  ZIGBEE_SERIAL.print(F("\r\n"));
  ZIGBEE_SERIAL.flush();
  return true;
}

bool ZigbeeLink::sendRaw(const String &payload) {
  ZIGBEE_SERIAL.print(payload);
  return true;
}

void ZigbeeLink::feedRx() {
  while (ZIGBEE_SERIAL.available()) {
    if (rxLen_ + 1 >= ZIGBEE_RX_BUFFER_SIZE) {
      rxLen_ = 0;
    }
    rxBuf_[rxLen_++] = (char)ZIGBEE_SERIAL.read();
    lastRxMs_ = millis();
  }
}

bool ZigbeeLink::pollMessage(String &out) {
  feedRx();
  if (rxLen_ == 0) {
    return false;
  }

  for (size_t i = 0; i < rxLen_; i++) {
    if (rxBuf_[i] == ZIGBEE_MSG_TERMINATOR) {
      rxBuf_[i] = '\0';
      out = String(rxBuf_);
      size_t remain = rxLen_ - (i + 1);
      memmove(rxBuf_, rxBuf_ + i + 1, remain);
      rxLen_ = remain;
      return true;
    }
  }

  // Drop a stalled partial frame so a corrupt packet cannot block forever.
  if (millis() - lastRxMs_ > ZIGBEE_RX_STALE_MS) {
    rxLen_ = 0;
  }
  return false;
}
