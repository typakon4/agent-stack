# Changelog

## 1.2.0 — Native delivery rules

- Enable Decision Guard with `profile.py preview` and `apply` using `--delivery` on OMP or Antigravity. Rollback includes the managed rule. Existing personal rules are preserved.
- Resume interrupted work from verified state, change course after a failure and stop when the requested outcome is proved. No new daemon or permission grants.
- Hermes startup fragment and profile-checked Economy Swarm proposals. See [activation and live checks](docs/compatibility.md#native-delivery).

## 1.1.0 — Linux profiles and reversible installs

Try a complete OMP or Antigravity profile without touching your existing configuration. The [quick start](README.md#try-a-linux-profile) needs Python 3.12+ on Linux. No model account is required to build or compare profiles.

### Added

- Four target labels for local and remote Linux hosts. Build 12 core skills or opt into 30 additional design skills with `--design`.
- `installers/parity.py`: inspect tools and skills, generate isolated releases, detect drift and switch back to a verified generation.
- `installers/profile.py`: review a pinned plan, preserve custom and shared skills, promote managed files and undo the last transaction. [Upgrade and rollback](docs/compatibility.md#existing-profiles).
- `installers/swarm.py`: check the Git root, existing OMP policy and exact Astra/Terra catalog entries before launching a fresh coordinator. A [two-file trial](runtimes/omp/skills/economy-swarm/references/native-omp.md#two-file-trial) separates dispatch from patch review and acceptance.

### Compatibility and migration

The existing `installers/install.py` interface for Hermes, OMP and Codex is unchanged. No migration runs automatically. Older unmanaged directories are preserved, not silently adopted. Review differences with `doctor` before replacing anything by hand.

The example preset keeps per-call routing off. Cloud labels do not deploy software, transfer credentials or grant access. Antigravity has its own bounded workflow. The local OMP exercise is not a cost comparison or a remote inference guarantee.

### Distribution

Original code and text are available under MIT. Third-party terms and artwork exclusions are documented in [Licensing](docs/security.md#licensing). The Impeccable notice now includes the MIT text for the platform references.
