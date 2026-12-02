# Lessons: CI for cars, one idea at a time

Each lesson = **one picture, five ideas, one thing to try (≤ 20 min), one interview question.**
Do them in order. The "try" steps use this repo (`canlab`) wherever possible.

```
            ┌──────────── 01 CI basics + fault tracing ────────────┐
            │                                                       │
 code change ──► 02 Zuul (check → gate) ──► build ──► 05 SWDL ──► test rig ──► 04 CANoe / HIL
                                              │                       │
                                         06 AMI images           03 CAN bus
                                              │                       │
                                              └──► 07 logs, Grafana, reports, Cosmos DB ◄──┘
```

| # | Lesson | Time | You already know (CV) |
|---|---|---|---|
| 01 | [CI basics and fault tracing](01-ci-fault-tracing.md) | 30 min | Jenkins, Bamboo, SonarQube, Artifactory |
| 02 | [Zuul: gating CI](02-zuul.md) | 60 min | Gerrit, Ansible |
| 03 | [CAN bus in one hour](03-can-bus.md) | 60 min | embedded (Hemocue), assembler |
| 04 | [CANoe, HIL and SIL](04-canoe-hil.md) | 30 min | test levels, ISTQB |
| 05 | [SWDL: putting software into a car](05-swdl.md) | 30 min | release management |
| 06 | [AMI build: images with Packer](06-ami-packer.md) | 45 min | Docker, AWS |
| 07 | [Logs, Grafana, HTML reports, Cosmos DB](07-observability.md) | 45 min | java-lab (Prometheus + Grafana) |

**Client-internal tool names** (from the wish list) are not public, so there are no lessons for
them. Use the questions in [08-questions-to-ask.md](08-questions-to-ask.md) instead.
Asking good questions about their tools is itself a strong signal in an interview.
