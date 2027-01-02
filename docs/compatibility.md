# Compatibility and ownership

## Linux profiles

Use Python 3.12+ from a trusted checkout. The installer uses only the standard library. `local` and `cloud` name independent targets on the machine **where you run the command**. The installer does not connect to a remote host. The manifest's 41 catalog entries include manual items. A Linux profile contains 12 skills (including one client-specific workflow) plus two companion documents, with 30 additional skills under `--design`. The documents are not auto-loaded rules.

| Target | Reference CLI | Profile relative to HOME | Evidence and limits |
| --- | --- | --- | --- |
| `omp-local` | OMP 19.9.1 | `.omp/agent` | Fresh system prompt; two isolated workers passed a local [trial](../runtimes/omp/skills/economy-swarm/references/native-omp.md#two-file-trial). |
| `omp-cloud` | OMP 19.8.14 | `.omp/agent` | Fresh system prompt on a second Linux host. No successful remote worker comparison. |
| `agy-local` | Antigravity CLI 1.6.7 | `.gemini/config` | Fresh client opened skill files; verify selection in `/skills`. |
| `agy-cloud` | Antigravity CLI 1.6.7 | `.gemini/config` | Same file layout on remote Linux; [bounded-swarm](../parity/skills/bounded-swarm/SKILL.md) is guidance, not an OMP adapter. |

These observations describe reference runs, not guarantees about every model, provider or version. Do not mix local and cloud targets in the same working HOME. Use independent homes for independent profiles. On Windows use the [selective installer](portability.md), not the Linux profile tools.

### Isolated releases

```sh
store=$(mktemp -d)
client=omp-local
stack() { python3 -B installers/parity.py "$@"; }
stack sync "$client" --store "$store"
stack diff "$client" --store "$store"
previous=$(readlink "$store/$client/current")
stack sync "$client" --store "$store" --design
stack rollback "$client" --store "$store" --to "$previous"
stack diff "$client" --store "$store"
```

`diff` is read-only: exit 0 means matching bytes, 1 means missing or changed files, 2 means an error. Add `--expect` with the reviewed `candidate` digest to pin a sync. Repeating the same sync is a no-op. A changed generation blocks sync until you inspect the diff and explicitly request `--repair`, which creates a new generation and retains the old one. Rollback verifies the requested generation. Never launch a client directly inside `current`: it can write state there. For a disposable session, copy `current/.` to a new empty private HOME and isolate client and XDG environment variables. A different HOME is not a security sandbox.

### Existing profiles

First run the client normally to create its configuration directory, then close it. Back up your profile with your usual private backup tool. Run the following as the profile owner, not root. The preview needs no model access.

```sh
client=agy-local
profile() { python3 -B installers/profile.py "$1" "$client" --home "$HOME" "${@:2}"; }
profile preview --design
```

This function uses Bash. Inspect `change`, `preserve` and `matched`. If acceptable, set `pin` to the exact preview digest. Keep the **same flags** and save the returned transaction `id`. Omit `--design` throughout for the smaller profile.

```sh
profile apply --design --expect "$pin"
profile preview --design
python3 -B installers/parity.py doctor "$client" --home "$HOME" --design
```

Expect `change: []`. `preserve` includes unmanaged directories, shared skills and local edits, even when they differ from the bundle. `doctor` compares installed files and reports versions from trusted executables on PATH. It reads standard JSON MCP configuration, not JSON with comments. A configured server still needs a real read test. In a fresh client check `stack-delivery` and the relevant swarm skill with `omp render-system --no-project` or `/skills` in Antigravity.

To undo the latest transaction, stop the client and run `profile rollback --id "$id"` with the saved ID. Roll back in reverse order. Interrupted changes report a recovery ID on preview. The private `.agent-stack-history` journal backs up managed directories, not your personal configuration. Do not remove it or edit managed files during a transaction. The installer refuses to overwrite an edited rollback target. It does not prune previously installed optional skills when you omit `--design`.

### Native delivery

Use the existing profile workflow above with `--delivery` on both preview and apply. This adds `rules/agent-stack-delivery.md` for new OMP or Antigravity sessions. A managed rule stays managed on subsequent updates. An existing unowned rule is preserved, not silently activated or replaced. Review the rendered content with `python3 -B installers/decision_guard.py omp --startup` (or `agy`). Roll back using the saved transaction ID.

For [Hermes](../runtimes/hermes/README.md), dry-run and install the delivery skill into the selected profile, then review `python3 -B installers/decision_guard.py hermes --startup` and merge that fragment once into the profile's `SOUL.md`. Back up the original first. Do not copy a profile, restart a live gateway or change routing.

Opt-in check: `python3 -B tests/live_delivery.py omp resume --installed` (also `agy`, `hermes`; cases `recover`, `resume`, `stop`). Each call uses normal inference and a fresh disposable workspace, not a sandbox. The installed check supplies no startup instructions. Resume tests an interrupted checkpoint, not process supervision. A condensed command summary is not a failure trace. Agentation and Agent Device remain optional; browser viewport tests do not certify a physical device.

### Optional integrations

`profile.py` never replaces your MCP config, provider, credentials, extensions, presets or sessions. For **disposable** `parity.py` releases only, repeat `--mcp NAME` to generate stdio entries. `codegraph` uses `codegraph serve --mcp`. `personal-os` and `jev` require your own executable named `agent-stack-CLIENT-NAME` on trusted PATH. No wrappers or tokens are supplied. Check `doctor` with the same flags for unresolved commands. With no flags the generated MCP map is empty. The bundled `agent-stack/mise.toml` is an optional tool recipe, not an automatic download or a requirement to downgrade tools.

Use `agy mcp list` or the [OMP example](../runtimes/omp/README.md#local-toolchain) and verify one permitted read. Do not borrow a more privileged client's connection. A client label is not an access boundary. For an optional offline handoff exercise with an independently installed compatible Node 24+ server, run `python3 -B tests/parity_handoff.py /absolute/path/to/trusted/server.js`. Use only a server that honors `MCP_DB_PATH`; the test terminates its own child and checks recovery on temporary data.

## Selective installation

| Runtime | Portable components | Local integration and boundaries |
| --- | --- | --- |
| Hermes | Shared verification and proof-gated skill; optional knowledge-combine and handoff; Hermes-only operator skill; manual SOUL fragment | Existing selected profile owns its SOUL, gateway, credentials, and local state. Jev uses a thin manually configured plugin plus MCP where supported. No PC Hermes install or VPS service change here. |
| OMP | Shared verification and proof-gated skill; optional knowledge-combine, handoff and [Economy Swarm](../runtimes/omp/skills/economy-swarm/SKILL.md) | [Daily and Deep](../runtimes/omp/presets.example.yml) are a separate example. The installer does not grant model access, index repositories, enable extensions or configure MCP. |
| Codex | Shared verification and proof-gated skill; optional knowledge-combine and handoff; manual AGENTS fragment | Jev integration is MCP configured in Codex's own runtime, not by this repository. Merge only the ten portable AGENTS rules in the appropriate local scope; leave project rules and absolute imports local. |

`reviewed` means selected portable content has been reviewed for that target, **not** that every profile, version, host, or UI has been exercised. `optional` requires an explicit named use case; `manual` is for a human merge, never an installer overwrite. Check `manifest.yaml` for authoritative component status, dependencies, and `tested_on`; do not turn an empty or limited test record into a support claim. Verify the actual local installation/behavior after an authorized apply.

## Host tools and experiments

The [current stack](../README.md#my-setup) is a snapshot, not an installer dependency list. The local OMP toolchain used for the Deep pilot was OMP 19.9.0, CodeGraph 1.6.0 and RTK 0.48.0. Other machines can differ.

| Outside the manifest | What it does | Limit |
| --- | --- | --- |
| `checked-work` | Seal inputs, outputs and check arguments; verify the result and validate file hashes again before reuse. | Separate OMP setup. A changed input invalidates the receipt. This isn't a sandbox or an automatic commit gate. |
| Read deduplication / `/work-usage` | Replace a repeated successful text result with a reference; report available parent and worker usage. | The read still runs. Missing usage is unknown, not zero. Neither feature is part of the stock read limits. |
| Graphify, Ponytail, i-have-adhd, diff-shrink | Earlier profile tools or policy references. | Not assumed present. Check the actual profile before relying on them. |
| [agent-browser](https://github.com/vercel-labs/agent-browser) / [agent-desktop](https://github.com/vercel-labs/agent-desktop) | Separate browser and desktop automation trials. | A browser snapshot does not prove that a desktop action ran. Use an authorized disposable target. |
| Antigravity / ACP | A separate client can run a whole agent over stdio. | Not a model endpoint for OMP, and not a grant for another account. |
| LoopX skills | Project tracking, review queues and experiment workflows where the matching CLI and project are connected. | Seeing a skill does not establish a live integration. |

For local work I also use `fd` and `rg` for files and text, `jq` for JSON, `uv` for isolated Python tooling and Node.js for MCP clients. Browser checks use rendered pages. Pillow, ImageMagick and FFmpeg are useful for inspecting artwork and animation. None is needed just to preview a manifest component with Python.

The [design stack](../design/README.md) supplies 30 optional shared static skills for Hermes/OMP/Codex and the Linux profiles. File installation and discovery do not prove model behavior (`tested_on: []`). Image generation, browser/device interaction, document rendering and subagents must be supplied and authorized by the selected host. Codex-specific hints and `agents/openai.yaml` apply to Codex; explicit-only rules also remain in skill text for other hosts. Shared `design-routing-fragment` is manual. The Jev concept-selection contract remains offline. See [Codex Cloud handoff](codex-cloud.md) for cloud setup and its separately documented capability limits.
