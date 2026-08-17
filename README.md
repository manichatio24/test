# SAMD21 weapon card — WiFi101 to Zigbee

This repo converts the original **SAMD21 + WiFi101** weapon-card firmware to **SAMD21 + a UART Zigbee module** (Digi XBee S2C / XBee3, or any transparent-mode UART Zigbee radio).

The IIS application protocol is unchanged:

| Direction | Frame | Meaning |
| --- | --- | --- |
| Card → IIS | `Lane+bullet+fireRate+bulletsFired+BulletsLeft!` | Shot report |
| Card → IIS | `lane+Mag+Ready+TRB+cocking+trg!` | Diagnosis (`Mode == 1`) |
| IIS → Card | 9 or 10 characters ending in `$` | Lane / magazine rewrite |
| IIS → Card | ≥ 72 characters ending in `$` | Per-lane command block (`#` / `W` / `T`) |

## What changed

| WiFi101 sketch | Zigbee sketch |
| --- | --- |
| `WiFi101.h` + `WiFiClient` TCP to `192.168.1.10:1111` | `Serial1` UART to Zigbee module in **transparent mode** |
| `client.connect` / `stop` on every shot | Radio stays joined; only payload bytes are sent |
| Blocking `readStringUntil('$')` | Non-blocking RX until `$` so the trigger loop is not stalled |
| Diagnosis printed every `loop()` | Diagnosis sent every 100 ms (Zigbee cannot sustain WiFi-rate spam) |

Weapon pins, fire-rate logic, laser timing (70 ms / 400 ms burst gap), EEPROM layout, and mode handling are the same as the original sketch.

## Hardware

Use **3.3 V** modules only. SAMD21 I/O is not 5 V tolerant.

```
SAMD21                    Zigbee module (XBee / compatible)
3.3V                   -> VCC
GND                    -> GND
Serial1 TX             -> DIN  (module RX)
Serial1 RX             -> DOUT (module TX)
optional GPIO          -> RESET   (set ZIGBEE_RESET_PIN in Config.h)
```

`Serial1` pin map (Arduino core):

- Arduino Zero and many generic SAMD21 boards: **D0 = RX, D1 = TX**
- Arduino MKR family: **D13 = RX, D14 = TX**

Weapon I/O (unchanged):

| Function | Pin |
| --- | --- |
| Trigger | 2 |
| Mag | 3 |
| TRB / auto | 4 |
| Ready | 5 |
| Aux / enable | 6 |
| Cocking | 11 |
| Laser | 12 |

Edit `firmware/WeaponCard_Zigbee/Config.h` for baud, PAN ID, and UART port.

## Zigbee network (XCTU)

1. **Coordinator** (USB explorer at the IIS PC, or the pass-through board below)
   - CE = 1 (coordinator)
   - ID = `1A2B` (must match `ZIGBEE_PAN_ID`)
   - DH = 0, DL = FFFF (broadcast IIS commands to every card)
   - AP = 0 (transparent)
   - BD = 3 (9600), or match `ZIGBEE_BAUD`
2. **Each weapon card** (router or end device)
   - CE = 0
   - ID = `1A2B`
   - DH = 0, DL = 0 (send shot reports to the coordinator)
   - AP = 0, same baud

Optional: set `ZIGBEE_CONFIGURE_ON_BOOT` to `1` in `Config.h` to apply PAN ID / destination with AT commands on reset. Production cards should be pre-configured and leave this at `0`.

## Firmware

Arduino IDE:

1. Board package: **Arduino SAMD Boards** (or your vendor SAMD21 core)
2. Library: **FlashStorage** by Cristian Maglie (`FlashAsEEPROM.h`)
3. Open `firmware/WeaponCard_Zigbee/WeaponCard_Zigbee.ino` and upload

PlatformIO (from `firmware/WeaponCard_Zigbee`):

```bash
pio run -e mkrzero
```

Board envs in `platformio.ini`: `mkrzero`, `mkr1000`, `zero`. Change the env to match your SAMD21 board.

Coordinator USB pass-through (only if you do not have an XBee USB explorer):

- Flash `firmware/ZigbeeCoordinatorPassThrough/ZigbeeCoordinatorPassThrough.ino`
- USB serial on the PC is then the coordinator UART

## Keep talking to IIS on port 1111

The old card was a TCP **client**. The coordinator now receives every lane on one serial port. Run the bridge on the IIS PC:

```bash
cd gateway
pip install -r requirements.txt
python zigbee_iis_bridge.py --serial /dev/ttyUSB0 --iis 192.168.1.10 --port 1111
```

Windows:

```bash
python zigbee_iis_bridge.py --serial COM5 --iis 192.168.1.10 --port 1111
```

IIS still listens on `192.168.1.10:1111`. The bridge reconnects if IIS restarts.

Because Zigbee is a shared PAN, all lanes share one TCP connection. Shot and diagnosis frames still include the lane id, and the ≥72-character command block is still sliced per lane the same way as WiFi.

## Files

```
firmware/WeaponCard_Zigbee/     SAMD21 weapon-card firmware
firmware/ZigbeeCoordinatorPassThrough/   optional USB coordinator
gateway/zigbee_iis_bridge.py    serial <-> IIS TCP client
```
