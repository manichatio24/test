/*
 * SAMD21 weapon card — Zigbee edition
 *
 * Converted from the WiFi101 / TCP (192.168.1.10:1111) sketch.
 * Application protocol is unchanged so the existing IIS gateway can keep
 * parsing the same Lane+bullet+rate+fired+left! frames and $ commands.
 *
 * Transport change:
 *   WiFiClient connect / println / readStringUntil('$') / stop
 *     -> UART transparent Zigbee (see ZigbeeLink)
 *
 * Required Arduino libraries:
 *   - FlashStorage (provides FlashAsEEPROM.h) for SAMD21
 *
 * The Zigbee coordinator (USB explorer or pass-through board) plus
 * gateway/zigbee_iis_bridge.py replace the old WiFi TCP client.
 */

#include <Arduino.h>
#include <FlashAsEEPROM.h>
#include "Config.h"
#include "ZigbeeLink.h"

void loadLaneData();
void Fire();
void handleIncomingCommand(const String &DataR);
void sendFireBurst();

bool DataFlag = false;
bool flag = false;
bool Mflag = false;
int Mode = 0;

bool Pressed = false;
int fireRate = 1;
int fireRateMin = 1;
int fireRateMax = 3;
int bulletsFired = 0;
int bullet = 1;
int BulletsLeft = 15;
String Lane = "03";
int lane = 3;

unsigned long lastDiagnosisMs = 0;

void loadLaneData() {
  if (!EEPROM.isValid()) {
    EEPROM.write(1, '0');
    EEPROM.write(2, '3');
    EEPROM.write(3, '2');
    EEPROM.write(4, '3');
    EEPROM.write(5, '0');
    EEPROM.commit();
  }

  Serial.println(Lane);
  char lan = EEPROM.read(1);
  char lan1 = EEPROM.read(2);
  char mod = EEPROM.read(3);
  char bul = EEPROM.read(4);
  char bul1 = EEPROM.read(5);

  Lane = String(lan) + String(lan1);
  if (String(mod) == "3") {
    fireRateMax = 1;
  } else if (String(mod) == "1") {
    fireRateMax = 30;
  } else if (String(mod) == "2") {
    fireRateMax = 3;
  }
  BulletsLeft = (String(bul) + String(bul1)).toInt();
}

void Fire() {
  if (!Pressed && !flag && digitalRead(PIN_TRIGGER) && BulletsLeft > 0) {
    Pressed = true;
    flag = true;
    DataFlag = true;
  }
}

void sendFireBurst() {
  int f = 0;
  while ((digitalRead(PIN_TRIGGER) || DataFlag) && BulletsLeft > 0 && f < fireRate) {
    BulletsLeft--;
    bulletsFired++;

    String Data = String(Lane) + "+" + String(bullet) + "+" + String(fireRate) + "+" +
                  String(bulletsFired) + "+" + String(BulletsLeft) + "!";
    Serial.println(Data);

    // Zigbee stays associated; do not tear the link down per shot the way
    // the WiFi sketch did with client.stop()/connect().
    Zigbee.sendLine(Data);

    digitalWrite(PIN_AUX, HIGH);
    digitalWrite(PIN_LASER, HIGH);
    delay(70);
    if (Mode != 2) {
      digitalWrite(PIN_LASER, LOW);
      digitalWrite(PIN_AUX, LOW);
    }
    f++;
    Serial.println(f);
    if (fireRate > 1) {
      delay(400);
    }
    DataFlag = false;
  }
}

void handleIncomingCommand(const String &DataR) {
  lane = Lane.toInt();

  if (DataR.length() == 9) {
    String oldLane = String(DataR[0]) + String(DataR[1]);
    if (oldLane == Lane) {
      Lane = String(DataR[2]) + String(DataR[3]);
      EEPROM.write(1, DataR[2]);
      EEPROM.write(2, DataR[3]);
      EEPROM.write(3, DataR[5]);
      EEPROM.write(4, '0');
      EEPROM.write(5, DataR[6]);
      EEPROM.commit();
      loadLaneData();
    }
  }

  if (DataR.length() == 10) {
    String oldLane = String(DataR[0]) + String(DataR[1]);
    if (oldLane == Lane) {
      Lane = String(DataR[2]) + String(DataR[3]);
      EEPROM.write(1, DataR[2]);
      EEPROM.write(2, DataR[3]);
      EEPROM.write(3, DataR[5]);
      EEPROM.write(4, DataR[6]);
      EEPROM.write(5, DataR[7]);
      EEPROM.commit();
      loadLaneData();
    }
  }

  if (DataR.length() >= 72) {
    digitalWrite(PIN_LASER, LOW);
    digitalWrite(PIN_AUX, LOW);
    bullet = 1;
    int first = (lane - 1) * 6;
    int last = first + 5;
    if (last >= (int)DataR.length()) {
      return;
    }
    if (DataR[last] == '#') {
      Mode = 0;
    }
    if (DataR[last] == 'W') {
      Mode = 1;
    }
    if (DataR[last] == 'T') {
      Mode = 2;
    }

    bulletsFired = 0;
    BulletsLeft = String(String(DataR[last - 2]) + String(DataR[last - 1])).toInt();
    Mflag = true;
  }
}

void setup() {
  Serial.begin(9600);

  pinMode(PIN_LASER, OUTPUT);
  pinMode(PIN_TRB, INPUT_PULLDOWN);
  pinMode(PIN_READY, INPUT_PULLDOWN);
  pinMode(PIN_MAG, INPUT_PULLDOWN);
  pinMode(PIN_COCKING, INPUT_PULLDOWN);
  pinMode(PIN_AUX, OUTPUT);
  digitalWrite(PIN_AUX, HIGH);
  pinMode(PIN_TRIGGER, INPUT_PULLDOWN);

  Zigbee.begin();
  loadLaneData();
  lane = Lane.toInt();
}

void loop() {
  lane = Lane.toInt();

  int ReadySensor = digitalRead(PIN_READY);
  int TRBSensor = digitalRead(PIN_TRB);
  int MagSensor = digitalRead(PIN_MAG);
  int cockingSensor = digitalRead(PIN_COCKING);

  if (ReadySensor == 0) {
    fireRate = fireRateMin;
  }
  if (ReadySensor == 1) {
    fireRate = fireRateMin;
  }
  if (TRBSensor == 1) {
    fireRate = fireRateMax;
  }
  if (TRBSensor == 0 && ReadySensor == 0) {
    fireRate = 1;
  }

  if (!Pressed && !flag && digitalRead(PIN_TRIGGER) && BulletsLeft > 0 && Mode != 1) {
    Pressed = true;
    flag = true;
    DataFlag = true;
  }

  if (DataFlag) {
    sendFireBurst();
  }

  String DataR;
  if (Zigbee.pollMessage(DataR)) {
    Serial.print(F("RX: "));
    Serial.println(DataR);
    handleIncomingCommand(DataR);
  }

  if (Mode == 1) {
    unsigned long now = millis();
    if (now - lastDiagnosisMs >= DIAGNOSIS_INTERVAL_MS) {
      lastDiagnosisMs = now;
      ReadySensor = digitalRead(PIN_READY);
      TRBSensor = digitalRead(PIN_TRB);
      MagSensor = digitalRead(PIN_MAG);
      cockingSensor = digitalRead(PIN_COCKING);
      int trgSensor = digitalRead(PIN_TRIGGER);
      String Data = String(lane) + "+" + String(MagSensor) + "+" + String(ReadySensor) + "+" +
                    String(TRBSensor) + "+" + String(cockingSensor) + "+" + String(trgSensor) + "!";
      Zigbee.sendRaw(Data);
    }
  }

  if (Mode == 2) {
    digitalWrite(PIN_LASER, HIGH);
    digitalWrite(PIN_AUX, HIGH);
  }

  if (Pressed && flag && !digitalRead(PIN_TRIGGER)) {
    Pressed = false;
    flag = false;
  }
}
