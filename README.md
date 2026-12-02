# CAN Lab: a walking skeleton for CI on CAN signals

*A thin, working slice of "car signals → checks → CI gate → dashboards" in Python.
Runs with no hardware (a virtual CAN bus), and on a real bus with a USB-CAN adapter.*

![dashboard](docs/dashboard.png)

## The picture

```
 ┌──────────── pretend car (sim.py) ─────────────┐        or a real bus:
 │ ECM: heartbeat 100 ms, engine 50 ms, speed     │        USB-CAN adapter, listen-only
 │ BCM: doors, trunk, lights 500 ms               │        (Waveshare / CANable, docs/hardware.md)
 │ faults: overheat · stale · counter · spike     │
 └──────────────────────┬────────────────────────┘
                        │ CAN frames (virtual bus | socketcan | waveshare)
                        ▼
 ┌──────────── recorder.py + gateway.py ─────────┐
 │ decode with DBC (cantools) → 30 s window       │──► /metrics ──► Prometheus ──► Grafana
 │ checks.py = task runner: 5 signal checks       │──► /report  (HTML)
 │ dashboard: car picture + PASS/FAIL             │──► /        (browser)
 └──────────────────────┬────────────────────────┘
                        │ same checks, headless
                        ▼
   python -m canlab check  →  JUnit XML + HTML report, exit 1 on FAIL
        ├── GitHub Actions (.github/workflows/ci.yml)  : runs today
        └── Zuul (zuul/zuul.yaml, check + gate)        : same job, written but not run
                        │
                        ▼
   Containerfile → Azure Container Apps (deploy/azure.sh)  : written, not run yet
```

## Run it (2 minutes)

```bash
git clone https://github.com/kizouker/darsana-hiq-mvp && cd darsana-hiq-mvp
```

```bash
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
```

```bash
python -m canlab demo
```

Open http://127.0.0.1:8080, press **overheat**, and watch the coolant check turn red.

```bash
python -m canlab check --seconds 5
```

This is the CI gate: exit 0 when all checks pass, exit 1 on any FAIL. Reports go to `reports/`.

```bash
pytest -q
```

## The five checks (`canlab/checks.py`)

| Check | Catches | Fault that trips it |
|---|---|---|
| all_messages_seen | a whole ECU missing from the bus | – |
| heartbeat_period | ECU died, or a message is late (> 150 ms) | `stale` |
| alive_counter | ECU hung but still sending the same frame | `counter` |
| coolant_range | signal out of physical range | `overheat` |
| speed_plausible | impossible jump between two frames | `spike` |

Adding a check means adding one function to `CHECKS`. That makes a good live-coding moment.

## Mapping to the assignment

| Asked for | Here | Status |
|---|---|---|
| Python, Linux | everything | ✅ runs |
| task runner + HTML report | `canlab check`, `/report` | ✅ runs |
| Grafana logs / dashboards | `monitoring/` | ✅ written (same Podman pattern as java-lab) |
| CI maintenance + fault tracing | GitHub Actions gate; a "broken car" step proves the gate catches faults | ✅ runs |
| Zuul flows | `zuul/zuul.yaml` (check + gate pipelines) | 📝 written, not run |
| Azure | `Containerfile`, `deploy/azure.sh` | 📝 written, not run |
| CANoe integration | a CANoe test unit would replace the simulator; the checks/report/CI layers stay the same | 💬 talking point |
| SWDL, Cosmos DB, AMI build, client-internal tools | lessons in `docs/lessons/` | 📚 study + questions to ask |

## Lessons

Seven short lessons (Zuul, CAN, CANoe/HIL, SWDL, AMI, observability) in [docs/lessons](docs/lessons/README.md).

## Five-minute demo script

1. **Picture** (30 s): show the diagram above. "One thin slice from signal to CI gate."
2. **Live** (1 min): `python -m canlab demo`. Car on screen, all green.
3. **Break it** (1 min): press `stale`. The heartbeat check goes red, and so does the Grafana "seconds since last message" panel. "This is fault tracing: which ECU, which message, when."
4. **CI** (1 min): `python -m canlab check --fault counter` exits 1 with a JUnit file. Show the GitHub Actions run and its HTML report.
5. **Live code** (1–2 min): add a check, e.g. "RPM must be 0 when speed is 0 and the door is open". Run `pytest`.

## What's honest to say

- The signal database is **made up**. Volvo's real DBC is not public.
- `canlab/waveshare.py` is written from the vendor's serial protocol and unit-tested against that protocol, **but not on a real device yet**.
- Zuul and Azure files are **not run yet**.
