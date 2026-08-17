#!/usr/bin/env python3
"""Bridge a Zigbee coordinator UART to the existing IIS TCP server.

The original weapon card was a WiFi TCP client connecting to 192.168.1.10:1111.
With Zigbee, every lane shares one coordinator. This process:

  1. Opens the coordinator serial port (USB XBee explorer, or the
     ZigbeeCoordinatorPassThrough firmware).
  2. Connects to IIS as a TCP client on the same host:port as before.
  3. Forwards bytes both ways so fire reports ("...!") and IIS commands
     ("...$") keep their original framing.

Example:
  python zigbee_iis_bridge.py --serial /dev/ttyUSB0 --iis 192.168.1.10 --port 1111
  python zigbee_iis_bridge.py --serial COM5 --iis 192.168.1.10
"""

from __future__ import annotations

import argparse
import socket
import sys
import threading
import time

try:
    import serial  # type: ignore
except ImportError:
    sys.stderr.write("Install pyserial: pip install pyserial\n")
    sys.exit(1)


def copy_serial_to_tcp(ser: serial.Serial, sock_holder: dict, stop: threading.Event) -> None:
    while not stop.is_set():
        try:
            data = ser.read(ser.in_waiting or 1)
        except serial.SerialException as exc:
            print(f"serial read error: {exc}")
            stop.set()
            return
        if not data:
            continue
        sock = sock_holder.get("sock")
        if sock is None:
            continue
        try:
            sock.sendall(data)
        except OSError:
            sock_holder["sock"] = None


def copy_tcp_to_serial(sock_holder: dict, ser: serial.Serial, stop: threading.Event) -> None:
    while not stop.is_set():
        sock = sock_holder.get("sock")
        if sock is None:
            time.sleep(0.05)
            continue
        try:
            data = sock.recv(512)
        except OSError:
            sock_holder["sock"] = None
            continue
        if not data:
            sock_holder["sock"] = None
            continue
        try:
            ser.write(data)
            ser.flush()
        except serial.SerialException as exc:
            print(f"serial write error: {exc}")
            stop.set()
            return


def maintain_tcp(host: str, port: int, sock_holder: dict, stop: threading.Event) -> None:
    while not stop.is_set():
        if sock_holder.get("sock") is not None:
            time.sleep(0.2)
            continue
        try:
            sock = socket.create_connection((host, port), timeout=5)
            sock.settimeout(1.0)
            sock_holder["sock"] = sock
            print(f"connected to IIS {host}:{port}")
        except OSError as exc:
            print(f"IIS connect failed: {exc}; retrying")
            time.sleep(1.0)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serial", required=True, help="Coordinator serial port")
    parser.add_argument("--baud", type=int, default=9600)
    parser.add_argument("--iis", default="192.168.1.10", help="IIS gateway host")
    parser.add_argument("--port", type=int, default=1111, help="IIS TCP port")
    args = parser.parse_args()

    ser = serial.Serial(args.serial, args.baud, timeout=0.05)
    print(f"opened {args.serial} @ {args.baud}")

    stop = threading.Event()
    sock_holder: dict = {"sock": None}

    threads = [
        threading.Thread(target=maintain_tcp, args=(args.iis, args.port, sock_holder, stop), daemon=True),
        threading.Thread(target=copy_serial_to_tcp, args=(ser, sock_holder, stop), daemon=True),
        threading.Thread(target=copy_tcp_to_serial, args=(sock_holder, ser, stop), daemon=True),
    ]
    for t in threads:
        t.start()

    try:
        while not stop.is_set():
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("stopping")
    finally:
        stop.set()
        sock = sock_holder.get("sock")
        if sock is not None:
            try:
                sock.close()
            except OSError:
                pass
        ser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
