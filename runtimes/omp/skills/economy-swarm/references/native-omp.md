# Native OMP pilot

## Two-file trial

Start in a trusted clone of `agent-stack`. The compiler uses only Python. It does **not** make a model request. The sample worker name must match an approved route, not merely a model listed in a preset.

```sh
stack=$PWD
python3 -B runtimes/omp/skills/economy-swarm/plan.py parity/wave.json \
  --worker-model openai-codex/gpt-6.1-terra:medium --max-workers 2
```

For a reproducible fixture, use a throwaway Git repository containing just `parity/wave.json`. You can create one from a committed release without copying your working directory:

```sh
trial=$(mktemp -d)
git archive HEAD parity/wave.json | tar -x -C "$trial"
git -C "$trial" init -q -b main
git -C "$trial" add parity/wave.json
git -C "$trial" -c user.name=Trial -c user.email=trial@example.invalid commit -qm 'Freeze trial input'
git -C "$trial" rev-parse HEAD
```

Use `git bundle create` from the trial with `main` and clone the bundle with `-b main` to reuse the **same commit** elsewhere. Keep the oracle outside the workers’ checkout. Review tracked files for secrets. Do not initialize Git in a directory containing your other projects.

With OMP installed, check the existing policy. A refusal with the example overlay is expected: it keeps per-call selection off. Only an operator may authorize an external, private overlay. Pass the same `--config /absolute/path` on both calls if needed. Override `--provider` and `--preset` explicitly for a different host. The helper is for the Astra/Terra pair; it never substitutes a model or dispatches work.

```sh
python3 -B installers/swarm.py --repo "$trial"
# After reviewing the returned HEAD, set reviewed_head to that exact SHA:
python3 -B installers/swarm.py --repo "$trial" --launch "$reviewed_head"
```

A shell `cd` inside an existing agent does not move its Task root. In the new session, verify the live Task schema, grant, cost ceiling and time limit. Do not use `--no-tools` for writer jobs. Let the coordinator read the plan first, then supply the validated payload for one native batch. Require two non-empty patches, separate worktrees, the requested model and effort, no fallback, and an unchanged parent. A completed job can still have produced no changes.

Review the two patches before applying them in the trial. Reject extra paths. After integration:

```sh
(cd "$trial" && python3 -B "$stack/parity/accept.py")
```

Measure all attempts, including failed workers and coordinator overhead. Separate cached reads from fresh input, and estimates from actual charges. A model catalog or a zero-valued cost table does not verify availability or free usage.

## Operator policy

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
