# Architecture

## One task, three kinds of state

1. **Code lives in Git.** I open a checkout in Tern and work in OMP or Codex. For a recurring job, I use a separate Hermes profile. A branch or patch carries the change to the next client.
2. **Working context belongs to the client.** CodeGraph indexes that checkout. LSP resolves exact references. RTK trims supported shell output. None of these needs access to a shared chat history. [OMP setup and checks](../runtimes/omp/README.md#local-toolchain).
3. **Shared decisions live in project memory.** With Personal OS over MCP, I read the project and revision, check ownership, record the accepted work and save a handoff. A useful handoff says *what changed, which checks ran, what is still unknown and who acts next*. It points to the code rather than copying the conversation. A saved task is not a heartbeat.

For a public local exercise, use [kon4-os](https://github.com/typakon4/kon4-os) with two stdio clients and a disposable demo database. It shares notes on one machine; it doesn't connect to my Personal OS service. The [blank handoff](../shared/templates/handoff.md) works without either service.

[Jev](../integrations/jev/README.md) can recommend a tool, a model route or a next step from an observation. The host still checks permissions, executes the action and reports the result. A routing recommendation is not a worker receipt.

## What the repository ships

[The manifest](../manifest.yaml) maps reviewed, optional and manual components to relative destinations. [Shared material](../shared) includes skills, verification rules and a blank handoff. [Hermes](../runtimes/hermes/README.md) has a profile-specific operator skill and a manual SOUL fragment. [Codex](../runtimes/codex/README.md) has a manual AGENTS fragment. [OMP](../runtimes/omp/README.md) adds an optional Economy Swarm skill and a separate example configuration. The installer copies neither the example nor the external Jev integration.

`installers/` previews by default and only installs a named eligible component into an explicitly supplied, existing, absolute runtime root with `--apply`. Selection is per component and runtime; no whole-config replacement, automatic host sync, or upgrade of Hermes/OMP/Codex/Jev. The runtime owns executables, configuration, identity, models, skills outside this manifest, and state. A shared skill may describe a process but never provide authorization for external side effects.

`design/` groups the design workflow documentation, templates, synthetic fixtures, offline checker, provenance lock and tests. All 30 static design skills live in `shared/skills` with optional Hermes/OMP/Codex targets. Host capability boundaries distinguish portable process text from unavailable image/browser/device/subagent tools. The existing installer path rules are unchanged; tools, tests, personal material and reports are not copied into runtime homes. Shared `design-routing-fragment` requires a manual merge. See [design stack](../design/README.md) for source pins and limits.
