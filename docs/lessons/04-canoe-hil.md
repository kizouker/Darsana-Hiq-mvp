# 04 · CANoe, HIL and SIL

```
  MIL ──► SIL ──────────► HIL ──────────────────► vehicle
 model   software on PC   real ECU + simulated     real car
                          rest of car (rig)
                              ▲
                          CANoe: simulates the other ECUs,
                          sends/receives CAN, runs test modules,
                          writes a report
```

## Five ideas
1. **CANoe** (Vector) is the industry-standard tool for simulating and testing ECU networks. It runs on Windows and needs Vector hardware for real buses.
2. **Restbus simulation:** CANoe pretends to be all the ECUs that aren't on the rig, so the real ECU thinks it's in a car.
3. **Test modules** (CAPL scripts, or Python via CANoe's COM/Python API) run test cases and produce a report (often XML/HTML).
4. **"CANoe integration" in CI** usually means: CI flashes the ECU, starts CANoe on the rig machine headless, runs a test configuration, collects the report, and turns it into pass/fail.
5. **Your canlab is a toy version of the same loop:** simulator = restbus, checks = test module, `/report` = test report, CI gate = verdict.

## Try it (10 min)
Draw the loop above on paper with *your* words for each box from canlab. That's your interview whiteboard.

## Interview question
*"How would you run CANoe tests from CI?"*
A rig agent (Windows) gets a job, flashes the build, launches CANoe with a test config via its automation API, waits, collects the report, parses it to JUnit, and uploads logs. Watch out for rig locking (one job per rig), timeouts and flaky hardware.
