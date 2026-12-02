# 02 · Zuul: gating CI

Zuul is an open-source CI system (from the OpenStack project). Its big idea: **nothing merges
unless it has been tested together with everything ahead of it in the queue.**

```
 Gerrit/GitHub change ──► Zuul scheduler ──► pipeline "check"  (test the change alone, vote +1/-1)
                                        └──► pipeline "gate"   (test it ON TOP of the queue, then merge)

 gate queue:   A ──► A+B ──► A+B+C        (speculative: all three test in parallel)
                      ✗ B fails  →  B kicked out, C re-tested as A+C
```

## Five ideas
1. **Pipelines** (`check`, `gate`, `post`, `periodic`) decide *when* jobs run.
2. **Jobs** decide *what* runs. A job = a nodeset (which machines) + **Ansible playbooks**. You already know Ansible.
3. **Config lives in the repo** (`.zuul.yaml`), so CI changes are reviewed like code. A change to `.zuul.yaml` is tested by itself before merge.
4. **Speculative merging:** the gate tests A+B+C in parallel and assumes all pass. If B fails, it is removed and C is re-tested without it. Main branch is never broken.
5. **Job inheritance:** jobs have parents (`parent: base`), so a team can override only what's different. The client's own "flows" are most likely sets of such jobs and pipelines (ask!).

## Try it (45 min)
1. Read `zuul/zuul.yaml` in this repo. Point at: the job, its playbook, the two pipelines.
2. Do the official **Zuul quick-start** (runs Gerrit + Zuul in containers on your laptop):
   https://zuul-ci.org/docs/zuul/latest/tutorials/quick-start.html
   Run it on hp15 or mx13 (Linux, Podman/Docker, ~4 GB RAM).
3. In the quick-start, add the `canlab-signal-checks` job from this repo and push a change that injects `--fault overheat`. Watch Zuul vote -1.

## Words to use
check / gate / post pipeline · speculative merge · nodeset · job inheritance · project-template · Zuul vote (Verified +1/-1) · Nodepool (machine pool)

## Interview question
*"Why use a gate pipeline when you already have a check pipeline?"*
Because a change can pass alone but break together with another change merged at the same time. The gate tests the exact order things will merge in.
