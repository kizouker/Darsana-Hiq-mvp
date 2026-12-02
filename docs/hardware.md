# Hardware: what to buy, and how to plug into the S60 safely

## Short answer

| Question | Answer |
|---|---|
| Do I need hardware for Friday? | **No.** `python -m canlab demo` runs the whole chain on a virtual bus. |
| Which adapter? | The **Waveshare USB-CAN-A** from the screenshot is fine for learning (cheap, has listen-only mode). `canlab` has a driver for it (`--interface waveshare`). That driver is **not tested on a real device yet**. |
| Better long-term? | A **CANable 2.0 / candleLight** adapter. On Linux it shows up as `can0` (SocketCAN), so `candump` and every Linux CAN tool works straight away. |
| Buy a Jetson? | **No.** Nothing in this assignment needs a GPU. A laptop (hp15/mx13) or a Raspberry Pi with a CAN HAT does the same job. Only buy a Jetson later if you add a camera or AI on the car. |
| Can I use it with CANoe? | **No.** CANoe only talks to Vector's own hardware. This adapter teaches you CAN, not CANoe. |

## Shopping list (Electrokit or similar, about 500–900 SEK)

1. USB-CAN adapter (Waveshare USB-CAN-A, or a CANable).
2. **OBD-II to open wires / DB9 cable** for the car. Without this you can't reach the car's bus.
3. 2 × 120 Ω resistors and jumper wires, for a bench bus.
4. Optional, so a real bus works on your desk: **Arduino Uno + MCP2515 CAN module**. One adapter alone can only do loopback; a real bus needs two nodes.

## Bench bus (do this before the car)

```
 laptop ──USB── [adapter] ──CAN_H/CAN_L──┬──────────────┬── [Arduino + MCP2515]
                  120 Ω switch ON        │   twisted    │       120 Ω jumper ON
                                         └──── pair ────┘
```

Both ends need 120 Ω. In the middle of the bus you should measure 60 Ω between CAN_H and CAN_L when everything is powered off.

```bash
# Linux + CANable (SocketCAN)
sudo ip link set can0 type can bitrate 500000 listen-only on
sudo ip link set can0 up
python -m canlab gateway --interface socketcan --channel can0
```

```bash
# Mac or Linux + Waveshare (serial). Find the port with: ls /dev/tty.usb*
python -m canlab gateway --interface waveshare --channel /dev/tty.usbmodemXXXX --listen-only
```

## The S60: what to expect

- The OBD-II port is under the dashboard on the driver's side. **Pins 6 (CAN_H) and 14 (CAN_L)** carry the standard high-speed diagnostic CAN, normally 500 kbit/s. Pin 4/5 is ground.
- **The model year matters.** Newer Volvos (S60 from model year 2019) have a central gateway, so the OBD port mostly shows **diagnostic answers only**, not the car's internal traffic. Older S60s (2010–2018) may show more traffic. Plan for "diagnostics only" and count anything more as a bonus.
- Volvo's real signal database (DBC) is not public. `dbc/demo_car.dbc` is **made up**. On the real car you'd see frame IDs and raw bytes, plus standard OBD-II answers (speed, RPM, coolant via mode 01) if you ask for them.

## Safety rules for the real car

1. **Always use listen-only** (`--listen-only`, or `listen-only on` for SocketCAN). Never transmit on the car's bus.
2. Park the car, apply the handbrake, ignition on, engine off or idling. Never test while driving.
3. Connect the cable before switching the ignition on, and disconnect it after switching off.
4. If a warning light comes on, unplug and stop.
