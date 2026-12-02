# 05 · SWDL: putting software into a car

SWDL = **software download**: flashing new software into ECUs, on a rig, at the factory, at a workshop, or over the air (OTA).

```
 CI build ──► signed software package ──► flash tool ──UDS over CAN / DoIP (Ethernet)──► ECU
                                             1. enter programming session (0x10 02)
                                             2. security access (0x27)
                                             3. erase, download, transfer (0x34/0x36/0x37)
                                             4. verify + reset (0x31, 0x11)
```

## Five ideas
1. **UDS** (ISO 14229) is the diagnostic protocol used for flashing. Each step is a service with a hex ID.
2. **DoIP** (ISO 13400) carries UDS over Ethernet, which is much faster than CAN for big files.
3. **Security access** + **signed packages** make sure only approved software is flashed.
4. **In CI**, SWDL is a step before testing on a rig. It's a common cause of red builds: timeouts, wrong versions, a rig in a bad state.
5. **Fault tracing SWDL:** which ECU, which UDS step failed, what was the negative response code (NRC, e.g. `0x35 invalidKey`).

## Try it (15 min)
```bash
pip install udsoncan
```
Read the udsoncan "client" example (https://udsoncan.readthedocs.io). Write down the 5 services in the picture and what each one does.

## Interview question
*"SWDL fails on 1 in 20 runs on a rig. How do you investigate?"*
Collect the UDS trace, see which service and NRC fails, compare timing between pass/fail runs, check rig power and bus load, and add retries only after you understand the cause.
