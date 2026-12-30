# Compatibility and ownership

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

The [design stack](../design/README.md) supplies 30 optional shared static skills for Hermes/OMP/Codex, including the adapted Taste/Emil/Impeccable library. Full selected file installation is exercised for each target in disposable homes; actual native discovery and model behavior remain untested (`tested_on: []`). Image generation, browser/device interaction, document rendering and subagents must be supplied and authorized by the selected host. Codex-specific hints and `agents/openai.yaml` apply to Codex; explicit-only rules also remain in skill text for other hosts. Shared `design-routing-fragment` is manual. The Jev concept-selection contract remains offline. See [Codex Cloud handoff](codex-cloud.md) for cloud setup and its separately documented capability limits.
