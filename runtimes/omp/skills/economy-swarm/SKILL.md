---
name: economy-swarm
description: Explicit opt-in OMP coding workflow for a strong planning and integration model plus bounded, cheaper native Task workers; validate independent write scopes and compare accepted-work cost.
---

# Economy swarm

Use only when the operator explicitly wants economic delegation. Small or tightly coupled work stays with one owner. This is a workflow over OMP's native Task tool, not a second scheduler or a model router. Preserve all host and project permissions.

## Before dispatch

Start the coordinator at the actual Git root, not its parent. Check that the selected workers can read, write and run scoped checks. A successful Task status without a non-empty, in-scope patch is not acceptance. See the [two-file trial](references/native-omp.md#two-file-trial) for a reproducible example in the source repository.

1. Inspect the actual runtime's tool schema, active parent model and effort, available exact model IDs, operator model grants, per-task overrides, max concurrency and isolation settings. Default experiment: strong parent at medium effort; economical coding worker at its validated medium effort (e.g. Terra), lightweight worker only for strictly mechanical work. The operator chooses exact selectors; never guess or silently substitute. If unavailable, stop delegation and report, not auto-run on the expensive parent.
2. Prefer native exact per-call `model` with `task.perCallModel: on` set by the operator. Require an exact operator-approved allowlist and an available model grant. Do not write config to grant yourself access. Per-call model conflicts with agentModelOverrides, and pins the route against retry fallback and prewalk on OMP 19.8.14. Confirm current behavior on newer versions. Do not loosen a narrower project/host grant.
3. One stable contract and one integration owner. Freeze test oracle and baseline commit; group genuinely independent paths by shared dependency and avoid shared files, generated outputs and lockfiles. Do not delegate slices whose interfaces are unresolved. If dependencies exist, resolve them first in consecutive waves; never start a dependent wave before its predecessor is accepted. Choose 1, 2, 4 or 8 workers only if useful; do not force the maximum.
4. Require isolated worker workspaces with auto-apply disabled, plus explicit scope, no secret-bearing worktree copies, and scoped tools. Native worktree isolation is not a security sandbox. If safe isolation cannot be verified, stay solo rather than distributing writes. Do not enable new permissions, services or billable fallback.

## Plan, execute, accept

- Produce a compact JSON wave plan using `example.json` as a format reference. Use the actual operator-selected exact worker model (including effort) and approved worker count with `python -B plan.py PLAN --worker-model PROVIDER/ID:LEVEL --max-workers N` from this skill directory. It returns a native Task batch payload, or rejects invalid/overlapping write scopes. This only validates declared scope; it cannot constrain actual edits. For a heterogeneous workload, use separate waves with separately approved workers.
- Dispatch the resulting payload only if the live schema accepts its fields (including `isolated: true`, `model`, batch and `wake`). Shared context once, each task has exact paths, change and acceptance. No nested agent fan-out; no broad repeated repo dumps. Workers do not run the full suite, install new dependencies, push, deploy or approve their own work.
- Wait for actual results; verify actual model/effort, per-worker patches and base revisions, and compare changed paths to each allowlist before integrating. Reject out-of-scope, stale, conflicting or wrong-model outputs. Review at the join and run the complete frozen acceptance tests from the integrated candidate. Retry only failed bounded slices once if the budget allows; escalate actual ambiguity to the parent rather than repeating the entire swarm. Report blocks, not success based on a worker's assertion.
- Use existing checked-work receipts if available; keep compact accepted decisions and handoffs in the authorized project memory, never raw conversations, credentials or private runtime paths. Do not create a second memory store.

## Compare

Use the existing ecc-workflow-eval discipline. Same fixture, base commit, oracle, tools, paid/allowed routes and time/usage cap; solo Astra Medium vs 1/2/4/8 cheap workers with Astra Medium parent, three repetitions per arm if approved. Include independent and coupled tasks separately. Record first-pass and final pass, elapsed total, parent/worker/review/retry input/output/reasoning/cache counters (don't double-count), cost at dated tariffs and actual quota separately, changed files, conflicts and corrections. Cold/warm cache is a separate condition. Missing usage is unknown, not zero. Include failed runs in totals. Prefer the least expensive passing route; if confidence is limited, keep the old default. No automatic global activation from isolated tests.

Operator pilot setup: `references/native-omp.md`.

Native references: [Task tool](https://github.com/can1357/oh-my-pi/blob/v19.8.14/docs/tools/task.md), [per-call model](https://github.com/can1357/oh-my-pi/blob/v19.8.14/docs/task-agent-discovery.md#per-call-model), [prewalk](https://github.com/can1357/oh-my-pi/blob/v19.8.14/docs/prewalk.md). Prewalk is a distinct single-session handoff and can skip an unavailable target; it is not the strict swarm route. Do not use prewalk on the coordinator if it must remain on the planning model for acceptance.
