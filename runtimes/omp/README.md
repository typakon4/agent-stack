# OMP mapping

I run OMP in Tern. OMP owns the model catalog, profile, extension code and permissions. This pack adds selected instructions and skills; it does not replace local or project policy. See [host-specific tools](../../docs/compatibility.md#host-tools-and-experiments) for earlier experiments.

Keep OMP's existing Jev **stdio MCP** integration. Do not copy/overwrite its MCP config, extensions, model roles, local subagents, LSP paths, credentials, or replay. Jev's MCP decisions are advisory: no automatic provider/model/thinking changes or context deletion. Avoid a duplicate Jev extension or second server instance. Select the existing OMP runtime root explicitly and preview before installation; do not install a Hermes SOUL or operator skill here.

## Local toolchain

Start in one trusted checkout. My three MCP connections are **CodeGraph**, **Jev** and **Personal OS**. Each is optional. If you already have one, don't register it again.

| Need | First move | Check |
| --- | --- | --- |
| Find one function | [CodeGraph](https://github.com/colbymchenry/codegraph): `codegraph init` once per repo, then `codegraph node destination_root -p .` in this repo | Expect `installers/install.py` and the function body. If stale, run `codegraph sync`. Keep the index out of Git. |
| Follow a call path | Set the client's stdio command to `codegraph` with arguments `serve`, `--mcp`. Ask `codegraph_explore` for the relevant symbols, using the absolute repo root as `projectPath` and 1–3 files. | Reuse the returned source. Prefer LSP for exact references or renames, `ast-grep` for syntax and `rg` for literals. |
| Shorten shell output | Install [RTK](https://github.com/rtk-ai/rtk) separately and review its Pi extension before enabling it in OMP. | `rtk rewrite 'git status'` should print `rtk git status`. This checks the CLI, not hook activation. Inspect full output on errors. |
| Ask for a recommendation | Connect the separately reviewed [Jev adapter](../../integrations/jev/README.md) over stdio (`jev mcp`). | Check the recommendation against the real tool result. Shadow routing and compaction do not switch models or delete context. |
| Resume work | Use an existing Personal OS connection or follow the [kon4-os quick start](https://github.com/typakon4/kon4-os#start-in-5-minutes) for a local exercise. | Two clients should see the same saved task, not each other's live conversations. |

For a fresh setup, merge only the entries you need into the client's **private** MCP settings. This example assumes the reviewed CodeGraph and Jev executables are already available to the client. No shared-memory endpoint is required.

```json
{
  "mcpServers": {
    "codegraph": { "type": "stdio", "command": "codegraph", "args": ["serve", "--mcp"] },
    "jev": { "type": "stdio", "command": "jev", "args": ["mcp"] }
  }
}
```

### Daily and Deep

[The example overlay](presets.example.yml) contains role assignments and context settings, not secrets or a provider login. OMP replaces a same-named preset as a unit for that run. Use a fresh session; a resumed one can keep its own model. Check `omp models openai-codex` before using **either** preset. If a route is missing, stop and choose an available model explicitly.

```sh
# POSIX shell, from this repository's root
omp config get task.perCallModel --config "$PWD/runtimes/omp/presets.example.yml"
omp --config "$PWD/runtimes/omp/presets.example.yml" --preset Daily
```

The example keeps explicit per-call model selection **off**. For the opt-in Deep pilot only, the operator reviews a private copy, changes `task.perCallModel` to `"on"` and keeps the exact Terra allowlist. Use `--preset Deep` with that copy. The role supplies a model grant; the allowlist only narrows it. Task settings apply across the run, not just to a named preset. `maxConcurrency` limits simultaneous workers, not total batch size. Pass `--max-workers 2` to the [plan compiler](skills/economy-swarm/plan.py) as well.

The `smol` role is for mechanical work. `scout`, `local-search`, `reviewer`, `security-reviewer`, `image-review` and `translation` are specialized agents on my setup, not six more models. I load codebase design, test-driven development, systematic debugging and review skills when the work calls for them.

### What the pilot proved

On Linux with OMP 19.9.1, one Astra 6.3 Medium coordinator dispatched the [two-file trial](../../parity/wave.json) to two Terra 6.1 Medium workers. They returned separate patches, the parent stayed clean and the [combined check](../../parity/accept.py) passed after review. This is not a solo comparison or a guarantee of remote provider access. See the [reproduction steps](skills/economy-swarm/references/native-omp.md#two-file-trial).

- `isolated: true` is required on **each** task. `apply: false` retains the patches for review. Use a clean, secret-free fixture; checkout isolation is not a security sandbox.
- The example starts ordinary reads at 100 lines and enables structural summaries for code and prose. Ask for exact ranges when evidence is missing.
- `promptCacheFanout` can share a prefix on supported models. Speculative dispatch and completion probes are off. For a fair comparison use the [workflow evaluation skill](../../shared/skills/ecc-workflow-eval/SKILL.md) with the same base, tests and budget. Include retries and review; separate cache reads, actual quota and estimated cost.

## Native ECC trial: `ecc-safe`

The ready upstream Pi adapter is exercised in a separate local OMP profile, not installed into the default profile. Source: `~/Documents/ECC-ef648e01899b`, detached at ECC commit `ef648e01899ba3e8dc6371642deaaf64b4477775` (2.2.3). Keep this trusted checkout unchanged; the launcher checks HEAD, not every working-tree file. The extension remains unsandboxed code.

### Start

PowerShell 7, existing Node and Git are required:

```powershell
pwsh -NoProfile -File "$HOME\Documents\agent-stack\runtimes\omp\ecc-safe.ps1"
```

`-Workspace <existing-directory>` selects a project. `-Model <native-selector>` selects a model for that session only, including native `:thinkingLevel`/`@upstream` syntax. The default `openai/gpt-5.2` is a catalog choice used for credential-free loader smoke, not a model recommendation or a copied model role. `-Check` previews validated paths/pin/arguments without starting OMP; `-Rpc -NoSession` exposes the actual JSONL runtime for no-model diagnostics.

The isolated profile has no copied credentials. Authenticate through OMP's own provider flow in that profile before real model work; never paste credentials into a handoff or copy the default profile's auth file. First-run setup can be canceled with its documented Ctrl+C action. Our TUI smoke canceled it without entering credentials; OMP recorded `setupVersion: 2` only in the trial profile.

### Selected capabilities

| Resource | Added behavior |
|---|---|
| `search-first` | Compare existing tools/libraries before deciding to adopt, extend or build. |
| `security-review` | Focused auth, input validation, secrets and data-exposure checklist. |
| `/ecc-code-review` | Explicit local code-review prompt with severity, locations and proposed fixes. |
| `/ecc-doctor` | Actual upstream adapter diagnostic: source root/version, rules and hook status. |

Ponytail, proof-gated delivery, `ecc-context-budget` and `ecc-workflow-eval` remain available on demand: six skill commands total. Only the two selected upstream skill bodies are eligible from the ECC catalog. The review template is local-only: do not supply a PR number/URL or publish a review implicitly. Upstream install/audit-fix/pseudo-agent examples do not override host/project policy or authorize dependency/config changes.

### Isolation

`ecc-safe.ps1` starts the fixed named profile/config and exact `.pi/extensions/index.ts` with `--trusted-extension`; package-directory sibling MCP/hooks/rules/agents are not authorized. It disables ambient extension/rule loading, keeps foreign discovery and MCP JSON discovery disabled in this profile, and supplies existing verification instructions. This is not a whole-process sandbox; selected project instructions and native tools retain their authority.

ECC rules and lifecycle scripts are disabled through child-only environment variables. ECC data-home/homunculus overrides point inside the trial profile as an additional boundary. Two lightweight Node runner processes still occur at startup/shutdown; their gate skips the lifecycle scripts. No global environment/settings were changed. Direct `omp --profile ecc-safe` loads resources only: the adapter is deliberately absent from profile extension configuration, so use the launcher for adapter diagnostics.

Doctor's 293 skills/94 commands are raw canonical source counts, not enabled-resource counts. Its optional Pi-companion suggestions do not detect OMP's native todos/subagents/MCP; do not install those companions on that basis.

### Exercised proof — 2026-10-06

Actual OMP 18.6.0/PowerShell 7 RPC startup discovered the adapter command, local review template and exactly six skills. `/ecc-doctor` completed locally; the actual `prompt_result` reported `agentInvoked: false`. Diagnostic history, Unicode/space-containing workspace and native `:high` selector were verified. Real Node lifecycle receipts showed both runners exiting 0 with scripts disabled; no ECC memory directories were created. Default config/auth file metadata was unchanged during the final smoke.

The actual TUI also rendered `/ecc-doctor`; both RPC EOF and TUI double-Ctrl+C shutdown exited 0. Temporary tracing was removed. No model inference task, semantic skill/template adherence, review publication, token savings or quality gain was tested. Hermes/VPS/default OMP/Jev/Mnemopi were not migrated or configured by this trial.


## Optional economy swarm

Install only the selected `economy-swarm` skill into the operator's chosen profile. It compiles a bounded wave to the native Task batch schema, not a separate execution service. The operator must choose actual catalog selectors and authorize exact worker models; no model, authentication, permission or global routing settings are installed.

```sh
python installers/install.py omp --component economy-swarm --dry-run
python -B runtimes/omp/skills/economy-swarm/plan.py runtimes/omp/skills/economy-swarm/example.json --worker-model example/worker:medium --max-workers 2
```

The example is synthetic; it does not call an LLM. See the skill for runtime preflight, integration and paired evaluation. Native OMP per-call model grants are the enforcement mechanism; the plan compiler validates declared paths but is not a sandbox or cost gate.
