#ifndef ZIGBEE_LINK_H
#define ZIGBEE_LINK_H

#include "Config.h"

/*
 * Thin UART wrapper for a Zigbee module in transparent (AT) mode.
 *
 * Transparent mode is a serial-line replacement: bytes written here are
 * transmitted over the PAN, and received RF payloads appear on Serial1.
 * That maps directly onto the old WiFiClient print/readStringUntil protocol
 * without changing IIS message formats.
 */
class ZigbeeLink {
public:
  void begin();
  bool sendLine(const String &payload);   // fire reports (println equivalent)
  bool sendRaw(const String &payload);    // diagnosis (print equivalent)
  bool pollMessage(String &out);          // non-blocking read until '$'
  bool isReady() const { return ready_; }

private:
  bool enterCommandMode();
  bool atCommand(const char *cmd);
  bool configureNetwork();
  void pulseReset();
  void feedRx();

  bool ready_ = false;
  char rxBuf_[ZIGBEE_RX_BUFFER_SIZE];
  size_t rxLen_ = 0;
  unsigned long lastRxMs_ = 0;
};

extern ZigbeeLink Zigbee;

#endif
