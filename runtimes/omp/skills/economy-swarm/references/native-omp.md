# Native OMP pilot (19.8.14)

Operator-only example overlay; replace placeholders with exact discovered, approved catalog IDs. Do not copy this into a shared project config or replace an existing config. The owner must explicitly opt in to grants; an agent cannot authorize itself. Check for inherited overrides and narrower restrictions first.

```yaml
modelRoles:
  swarmworker: example/worker:medium
task:
  perCallModel: on
  perCallModelAllow:
    - example/worker
  maxConcurrency: 2
  maxRecursionDepth: 1
  batch: true
  steps: false
  isolation:
    enabled: true
    apply: false
worktree:
  clone: false
prewalk:
  enabled: false
  auto: off
```

Launch a fresh run on a synthetic, clean Git checkout without secrets: `omp --config <operator-reviewed-overlay> --model <exact-planner-id>:medium --no-prewalk --max-time <approved-duration> --max-cost <approved-limit>`. The native cost ceiling stops issuing requests after the threshold and in-flight requests can overshoot; it is not a hard invoicing guarantee. Use the existing approved subscription/provider; never add a paid fallback. If a stricter permission, cap or operator model override already exists, preserve it. Check the actual advertised Task schema and roles before submitting a plan. Worktree configuration reduces unintended copying but does not prove process isolation.

The compiler outputs a JSON tool payload. It does not execute tools. In the active parent session, load the skill and say: "Run economy-swarm on this bounded task using this operator-approved worker route; plan, validate the wave, dispatch via native Task, inspect patches, integrate and run acceptance. Remain on planner model. If the route is unavailable, stop and report."

Inspect actual worker model receipts after the run. First native trial should use two independent files, fixed deterministic acceptance and one same-model solo baseline. Do not ship until both routes are verified. Preserve Daily/Deep/Fast presets. This optional skill leaves all normal settings unchanged.
