# 01 · CI basics and fault tracing

```
 commit ─► build ─► unit tests ─► integration ─► rig/HIL ─► report
                         ✗ red
                         │
           fault tracing: WHO broke WHAT, WHEN, and is it REAL?
```

## Five ideas
1. **A red build has four possible causes:** the change, another change, the infrastructure (agent, network, disk), or a **flaky test**. Fault tracing = deciding which, fast.
2. **Bisect.** If the last green and first red are N commits apart, `git bisect` finds the culprit in log₂(N) builds.
3. **Flaky ≠ broken.** Re-run once. Passes? Mark as flaky and track it. Never silently ignore it.
4. **Logs first, then diff.** Read the first error, not the last. Later errors are usually consequences.
5. **The 30/30/40 split** in this assignment means: keep the lights on (30), find root causes (30), improve the chain (40). Each fix to a recurring fault is a "new feature".

## Try it (15 min)
```bash
python -m canlab check --fault stale
```
- Read the output. Which check failed? Which message? What was the gap?
- Now say out loud: "change, other change, infra, or flaky?" Here it's the ECU (= the change).

## Interview question
*"The nightly build is red and five teams merged yesterday. What do you do first?"*
Good answer: read the first failure, check if infra is healthy, re-run once to rule out flakiness, then bisect over the merged changes, and tell the owners early.
