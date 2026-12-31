<img src="assets/rei-ascii.png" alt="agent-stack — ASCII portrait of Rei Ayanami against a red sun." width="100%">

# agent-stack

**English** · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

i switch between **Hermes, OMP, Codex and Antigravity**. i got tired of explaining what “done” means every time i opened a new terminal.

this is the part of my setup i take with me: how to check a change, what to hand off, and when to split the work.

[My setup](#my-setup) · [Quick start](#preview-first) · [Daily and Deep](#daily-and-deep) · [Economy Swarm](#economy-swarm) · [Components](#pick-your-components) · [Security](docs/security.md)

**1.1.0** · [Release notes](CHANGELOG.md) · [Client matrix](docs/compatibility.md) · [MIT for original code and text](docs/security.md#licensing)

## Try a Linux profile

Build a disposable profile with 12 skills. Add `--design` to both commands for 42. No account, model request, package install or change to your working profile. Use Python 3.12+ from the repository root.

```sh
store=$(mktemp -d)
python3 -B installers/parity.py sync agy-local --store "$store"
python3 -B installers/parity.py diff agy-local --store "$store"
```

Look for `"drift": []`. Replace `agy-local` with `omp-local`, `omp-cloud` or `agy-cloud` on the target machine. [Install into an existing profile and roll back](docs/compatibility.md#existing-profiles). For just one skill, [preview first](#preview-first).

## My setup

This is what I use. The [installer](#preview-first) only copies the rules, skills and templates listed in the [manifest](manifest.yaml).

| Layer | What I reach for |
| :--- | :--- |
| Workspace | **Tern** is my terminal. I write code in [OMP](runtimes/omp/README.md), use [Codex](runtimes/codex/README.md) for repo tasks and [Hermes](runtimes/hermes/README.md) for recurring work in separate profiles. |
| Code | [CodeGraph](https://github.com/colbymchenry/codegraph) for call paths, **LSP** for precise references and renames, `rg` for text, `ast-grep` for syntax. |
| Context | [RTK](https://github.com/rtk-ai/rtk) shortens shell output. `jq` selects fields. OMP summarizes long reads. [ECC](shared/skills/ecc-context-budget/SKILL.md) helps me audit what's still too big. |
| Decisions | [Jev](integrations/jev/README.md) suggests a route, a browser action or a review step over MCP. The host decides whether to act. |
| Memory | **Personal OS** keeps project notes, task owners and handoffs across clients. [kon4-os](https://github.com/typakon4/kon4-os) is the local, public edition. Git carries the code. |
| Design | [30 optional skills](design/README.md): one reference workflow plus 29 Taste, Emil and Impeccable adaptations. I pick a few, then check the result in a browser. |
| Delivery | **Git**, `gh`, focused tests and [proof-gated delivery](shared/skills/proof-gated-coding-delivery/SKILL.md). [GitHub Actions](.github/workflows/validate.yml) checks the portable pack on Linux and Windows. |

<details>
<summary>How I keep context small · CodeGraph, RTK and caching</summary>

From **one repository**, not the directory containing all your projects, run `codegraph init` once if it has no index. Keep `.codegraph/` local. For this repo:

```sh
codegraph status
codegraph node destination_root -p .
rtk rewrite 'git status'
```

For one symbol, `node` returned **833 bytes** here. A broader `explore` query for the same name returned **10,897 bytes**, even with one file. For a call chain, use `codegraph serve --mcp` through the client and pass the absolute repo path as `projectPath`. Reuse the source it returns. If the index is stale, use `codegraph sync`.

The RTK extension rewrites supported shell commands, not file reads. The rewrite above prints a command; it doesn't enable the extension. I keep full errors, request specific line ranges and start with 100 lines for ordinary reads. `promptCacheFanout` lets compatible workers reuse a shared prompt prefix. Bytes aren't billed tokens, and a cache hit isn't guaranteed.

</details>

<details>
<summary>What stays local · handoffs, review tools and older experiments</summary>

- **Personal OS** is a separate MCP service. Read the current revision, claim an unowned task, save the checks and next action, then close the task. This doesn't copy chats. For an offline rehearsal, use the [two-client kon4-os demo](https://github.com/typakon4/kon4-os#connect-two-clients) or the [blank handoff](shared/templates/handoff.md).
- **Local OMP** has search, review, security, translation and image-review agents. I use TDD, systematic debugging and code review skills as needed. LoopX skills are available for project and PR workflows; they're not bundled here.
- **Other setups** have tried `checked-work` (hash-bound verification receipts), repeated-read deduplication, `/work-usage`, Graphify, `agent-browser`, `agent-desktop` and Antigravity over ACP. These aren't prerequisites or promises about this install. [Host notes](docs/compatibility.md) · [Jev integration](integrations/jev/README.md).

</details>

## Preview first

From the repository root with **Python 3.12+**. Pick one runtime. These commands show the plan without writing files.

```sh
python installers/install.py omp --dry-run
python installers/install.py hermes --dry-run
python installers/install.py codex --dry-run
```

<details>
<summary>Install one skill without overwriting an existing copy</summary>

Native wrappers: `./installers/install.sh codex`, or `./installers/install.ps1 codex` in PowerShell.

To check a selected skill, supply the existing absolute root of the intended runtime/profile. Set `HERMES_HOME` before running this example:

```sh
./installers/install.sh hermes \
  --component proof-gated-coding-delivery \
  --destination "$HERMES_HOME" \
  --no-clobber \
  --dry-run
```

After reviewing the plan and authorizing installation, replace `--dry-run` with `--apply`.

- Writes require both `--component` and `--destination`.
- The destination is the selected runtime/profile root, outside this repository and the runtime's source checkout.
- `--no-clobber` refuses existing targets. Without a destination, local collisions cannot be checked.
- Intentional replacement without `--no-clobber` preserves the previous target in a backup; restore it manually when needed.
- Select `optional` components explicitly. Merge `manual` fragments into existing instructions yourself; the installer does not apply them.

More examples and rollback details: [portability](docs/portability.md).

</details>

## Daily and Deep

| OMP preset | Default | Small tasks | Planning | Harder work |
| :--- | :--- | :--- | :--- | :--- |
| `Daily` | Luna 6 High | Luna 6 Low | Sol 6.2 High | Sol 6.2 High |
| `Deep` | Astra 6.3 Medium | Luna 6 Medium | Astra 6.3 Medium | Astra 6.3 High |

My default is `Deep`. Review the [example overlay](runtimes/omp/presets.example.yml) and check your signed-in catalog first. From the repo root in a POSIX shell, try a fresh session without replacing your config:

```sh
omp models openai-codex
omp --config "$PWD/runtimes/omp/presets.example.yml" --preset Deep
```

Use `--preset Daily` for the other profile. The example leaves per-call model selection **off**. A preset assigns roles; it doesn't grant permission to dispatch a worker.

## Economy Swarm

<img src="assets/deep.svg" alt="Astra plans, two isolated Terra workers return separate patches, then Astra reviews and tests them together." width="100%">

I stay solo for small or tightly coupled edits. For independent files I use Deep's `swarmworker` role, **Terra 6.1 Medium**, with at most two workers at once. I review each patch before combining them. No automatic application.

```sh
python installers/install.py omp --component economy-swarm --dry-run
python runtimes/omp/skills/economy-swarm/plan.py parity/wave.json \
  --worker-model openai-codex/gpt-6.1-terra:medium --max-workers 2
```

The compiler checks declared file scopes and prints a plan. It does not start workers or grant access. [Run the two-file trial](runtimes/omp/skills/economy-swarm/references/native-omp.md#two-file-trial) from a clean Git root. Two local workers passed the combined check; I haven't measured savings against a solo run. Antigravity uses a [separate workflow](parity/skills/bounded-swarm/SKILL.md), not OMP Task.

## What travels

| In this repo | Stays on your machine |
| --- | --- |
| Verification rules and selected skills | Credentials, model settings and MCP connections |
| Blank handoff templates | Live sessions, logs, schedules and private notes |

The [manifest](manifest.yaml) maps each component to its destinations. Installing a skill doesn't upgrade a runtime or sync sessions. See [compatibility](docs/compatibility.md) and [Codex Cloud](docs/codex-cloud.md) (Russian).

## Pick your components

| Component | Targets | Adoption |
| --- | --- | --- |
| [economy-swarm](#economy-swarm) | OMP | Plan independent tasks and review isolated patches |
| `verification` | Hermes / OMP / Codex | Reviewed instruction text; copying does not automatically load it |
| `proof-gated-coding-delivery` | Hermes / OMP / Codex | Distinguishes implementation, runtime proof and release readiness |
| `knowledge-combine` | Hermes / OMP / Codex | Optional knowledge curation; the user chooses its location |
| `handoff-template` | Hermes / OMP / Codex | Blank handoff template |
| `ecc-context-budget` / `ecc-workflow-eval` | Hermes / OMP | Selective ECC adaptations with separate offline checks |
| `personal-operator-baseline` | Hermes only | Hermes-specific operating rules |
| `hermes-soul-fragment` / `codex-agents-fragment` | Their respective runtime | Manual merge into existing instructions |
| `design-reference-loop` | Hermes / OMP / Codex | Brief → references → concepts → user choice → implementation → checks |
| 29 [design skills](design/README.md) | Hermes / OMP / Codex | Shared static Taste, Emil and Impeccable adaptations; select individually |
| `design-routing-fragment` | Hermes / OMP / Codex | Manual merge of design-skill selection rules |

All **30 design skills** live in `shared/skills` and have `optional` status. Preview the same component for any of the three runtimes:

```sh
python installers/install.py hermes --component impeccable-design --dry-run
python installers/install.py omp --component impeccable-design --dry-run
python installers/install.py codex --component impeccable-design --dry-run
```

Image generation, browsers, subagents and other capabilities come from the host. If a required tool is missing, the skill must report that limit. `prototype`, `pick-ui-library` and `review-animations` remain explicit-only in every runtime. Impeccable includes static guidance only, without its engine or hooks.

The [manifest](manifest.yaml) defines status, destinations, dependencies and `tested_on`. `reviewed` means the material was reviewed, `optional` requires explicit selection, and `manual` requires a manual merge. An empty `tested_on` does not establish runtime verification.

## Installation and agent behavior are separate checks

Tests exercise selected installs in disposable homes and compare file hashes. They do not prove discovery in an already-open chat, model adherence or quality improvement.

ECC has separately recorded discovery/read checks through OMP and Windows Hermes: [results and limitations](docs/portability.md#selective-ecc-adaptations). A fresh OMP process found the resources while an existing conversation did not adopt them. File installation and a running conversation's catalog refresh are separate events.

The optional [native ECC trial for OMP](runtimes/omp/README.md#native-ecc-trial-ecc-safe) uses a pinned Pi adapter in an isolated profile. Its PowerShell launcher keeps additional rules and lifecycle scripts disabled. This is a separate trial that preserves the normal OMP configuration.

## Continue in Codex Cloud

Create a cloud environment for `typakon4/agent-stack`, use the current `master`, and pass the context from the [Codex Cloud guide (Russian)](docs/codex-cloud.md). It includes checks, a selected-skill setup example and a ready-to-copy task handoff. Personal skills and processes from this computer do not transfer to Cloud automatically.

## Security and ownership

Previews and installs check source filenames and obvious credential signatures without printing matched values. This guard does not guarantee detection of every secret; review source and diffs manually as well.

Keep keys, browser profiles, private knowledge, raw conversations and runtime state out of this repository. An authenticated tool does not grant permission to publish, send messages, buy, delete or deploy. See [security boundaries](docs/security.md).

Jev remains an **external dependency**, pinned to `08473a5496864e8c97ee6f8f58980131ae16aed2`. Its source, MCP configuration, credentials and replay are not included. The design checker works offline; no live concept-selection adapter is connected. See [Jev integration](integrations/jev/README.md).

## Validate

```sh
python -B tests/validate_manifest.py
python -B -m unittest discover -s tests -v
python -B -m unittest discover -s design/tests -v
```

GitHub Actions runs checks on Linux and Windows with Python 3.12 and 3.14, plus native installer previews. It checks the manifest, design-skill hashes, selected installation, path boundaries, and obvious secrets in files and Git history. Tests use disposable runtime homes. Model behavior, visual quality and live Jev operation require separate evaluation.

## Add a skill or runtime

Review tool requirements, provenance, licenses and access/publication boundaries. Add the source, explicit targets and status to the manifest, then preview against the agreed destination. Preserve native policy instead of replacing whole configurations. See [architecture](docs/architecture.md).

The five baseline commits remain in history; obsolete Hermes-only files are absent from the current tree.

<sub>ASCII portrait adapted from the [original poster](assets/agent-stack-cover.jpg). Unofficial fan art of Rei Ayanami. No affiliation with Evangelion or the runtime projects.</sub>
