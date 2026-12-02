# 03 · CAN bus in one hour

```
  ECU A        ECU B        ECU C          every node hears every frame
    │            │            │
 ═══╪════════════╪════════════╪═══  CAN_H
 ═══╪════════════╪════════════╪═══  CAN_L      120 Ω at each end
                                              (60 Ω measured across the bus)

 frame:  [ ID 11 bit ][ DLC ][ data 0–8 bytes ][ CRC ][ ACK ]
           lower ID = higher priority (wins arbitration)
```

## Five ideas
1. **Broadcast, no addresses.** A frame has an ID that says *what* it is (e.g. 0x101 = engine data), not *who* it's for.
2. **Arbitration:** if two nodes send at once, the lower ID wins, without lost time. That's why safety messages get low IDs.
3. **DBC file = the dictionary.** It turns `0x101: 20 03 46 ...` into `EngineSpeed = 800 rpm`. See `dbc/demo_car.dbc`.
4. **Cyclic messages + alive counters + timeouts** are how cars detect a dead or hung ECU. That's exactly the `heartbeat_period` and `alive_counter` checks in canlab.
5. **CAN FD** (up to 64 bytes, faster data phase) and **automotive Ethernet** are taking over, but the ideas are the same.

## Try it (30 min)
```bash
python -c "import cantools; db=cantools.database.load_file('dbc/demo_car.dbc'); m=db.get_message_by_name('EngineData'); d=m.encode({'EngineSpeed':800,'CoolantTemp':90,'ThrottlePos':10}); print(d.hex(), m.decode(d))"
```
- Encode a frame by hand and decode it back. Change the scale in the DBC and see what happens.
- On Linux: `sudo modprobe vcan && sudo ip link add vcan0 type vcan && sudo ip link set vcan0 up`, then `python -m canlab sim --interface socketcan --channel vcan0` and `candump vcan0` in another terminal.

## Interview question
*"How would you detect that an ECU has stopped working, just by listening to the bus?"*
Message timeout (no frame within N × cycle time) and a frozen alive counter.
