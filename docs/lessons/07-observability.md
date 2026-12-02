# 07 · Logs, Grafana, HTML reports, Cosmos DB

```
 task runner ──► metrics (/metrics) ──► Prometheus ──► Grafana panels    "how much, how often"
      │
      ├────────► logs (text/JSON) ────► Loki ───────► Grafana Explore    "what exactly happened"
      │
      ├────────► HTML report ─────────► CI artifact                      "for humans"
      │
      └────────► results JSON ────────► Cosmos DB ──► trends, dashboards "history over months"
```

## Five ideas
1. **Metrics vs logs:** metrics answer "is it bad, how often?", logs answer "why?". You need both for fault tracing.
2. **Loki** is Grafana's log store. "Serve task-runner Grafana logs" most likely means sending task-runner logs to Loki (or similar) so people click from a red panel straight into the logs.
3. **Structured logs** (JSON with `job_id`, `rig`, `ecu`, `step`) make searching easy. Free text doesn't.
4. **HTML reports** must be readable by non-developers: verdict first, then failures, then details. See `canlab/checks.py::html_report`.
5. **Cosmos DB** (Azure NoSQL): store one JSON document per test run, partitioned by e.g. project or date. Good for "how often did test X fail last month?"

## Try it (30 min)
1. Run java-lab's monitoring pattern for canlab: `./monitoring/monitoring.sh` and open the Grafana dashboard.
2. Stretch: add Loki to the pod and log every failed check as one JSON line.
3. Cosmos DB: the **Cosmos DB emulator** runs in a container. Write one canlab result as a document with the `azure-cosmos` Python package.

## Interview question
*"Developers complain the CI reports are useless. What would you change?"*
Verdict at the top, first failure with a link to the exact log lines, a trend (is this new or flaky?), and an owner.
