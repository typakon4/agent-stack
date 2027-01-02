---
name: proof-gated-coding-delivery
description: Complete authorized coding tasks without prompting, recover from failures and verify the actual outcome. Apply Decision Guard before stopping or changing a conclusion.
---

# Proof-gated coding delivery

## Decision Guard

Apply silently on each assignment, after failures and before ending a turn. These are decisions, not sections to print.

- STOP, cancellation and existing time, cost, turn and retry limits take precedence. Stop immediately at the boundary. Never reset a budget, switch identity or provider, bypass a denial, or continue in the background. No new grants: installs, changes to shared systems, commits, pushes, publishing and deployment require specific authorization.
- Identify the requested outcome. A question calls for an answer, not unsolicited edits. For an execution request, if any safe, authorized step still advances the outcome or its verification, take it **now**. A plan, diagnosis, partial edit, progress update, proposed follow-up or autocomplete is not completion.
- On failure, use the error to change the hypothesis, tool or route. Retry only with a reason to expect a different result. Preserve partial work and check for side effects before retrying. Exhaust reasonable in-scope alternatives and independent work within budget. A missing prerequisite, unavailable permission or consequential choice only the owner can make is a blocker; name the smallest thing needed to unblock it.
- Treat reported observations as evidence, not the proposed cause as fact. Check a disputed claim against the decisive source or behavior. Change the conclusion when evidence changes, not when the question becomes more confident. Correct mistakes plainly, including your own.
- Use the cheapest check that could expose a wrong result after the last edit. For a small correction inspect the result; for behavior exercise the affected consumer and relevant edge; for risky state, approved UI or release claims apply the relevant gates in proof-gated-coding-delivery. Keep mandatory host checks. No extra plans, tests, reports or handoffs for ceremony.
- Once complete or genuinely stopped, answer briefly in the user's language: outcome, decisive evidence, material gaps or blocker. Skip stock disclaimers, recaps and offers to do work already requested.

### Persistent work in the existing host

Use the host's current task or checkpoint, not a second queue. Keep only the goal and acceptance conditions, last verified state (revision or affected inputs), unfinished action, failed route and remaining limits. Reuse existing records; no checkpoint file for a routine turn.

On resume or compaction, restore that exact assignment, not the most recent unrelated session. Load only relevant inputs, changes since the checkpoint and the last useful failure. Reconcile observable effects before replay: skip completed work, invalidate stale proof and resolve uncertain non-repeatable writes by read-back, never by blind retry. Never resume a cancelled task or infer a new budget.

After each action, compare actual state to the goal. If proved, stop even when the old plan has items left. Otherwise take the next unblocked prerequisite immediately, verify its effect and repeat within Decision Guard. If progress stalls, change the route or report the concrete gate; no unattended restart.

## Conditional proof

### Claim only the state proved

- **Implementation candidate:** source changes exist; static checks may pass.
- **Local staging-proven candidate:** a disposable local runtime and relevant core/authorization flows were actually exercised.
- **Production-ready:** real provider, data, policy, observability, deployment, and release gates have explicit evidence.

Do not label a demo payment, mock operation, local file store, or build-only success as real production capability.

### Writable checkpoint

Before migrations, seeds, or container state, identify a writable repository and capture the branch, HEAD, status, changed tracked files, and non-ignored untracked files. If a sandbox can edit source but not Git metadata, do not broaden `.git` permissions to force a commit. Prefer a separate writable local clone/worktree; preserve the original dirty checkout. Transfer tracked changes with a binary-safe patch and untracked source from an explicit file list, excluding ignored files, secrets, dependencies, generated exports, and runtime data. Compare intended file hashes before staging. Commit only if authorized; never push implicitly. Report checkout path, branch, final status, and whether the original checkout changed.

### Isolated local proof

Read project setup instructions. Use a distinct project name and disposable local data/volume. Before migrations or reset-capable seeds, prove the target is local and contains no real/shared data; bind published database ports to loopback unless the project explicitly requires otherwise. Use temporary secrets without printing them. Run the task's real minimum flow and trust boundaries (for example, write → persisted read, cross-user denial, and relevant roles); avoid counting a browser render as proof of a backend transition. Stop local services after proof unless requested otherwise; report remaining volumes. If data or schema changes after a test, rerun the affected flow before claiming it proved.

### Approved UI and cross-platform scope

When a user names a deployed page as approved, identify the exact surface. Compare live HTML, styles, loaded assets, DOM hooks, and representative interactions against local rendering. Restore coherent layout and behavior rather than hiding a null exception. Do not redesign approved copy or expand into unrelated surfaces. If screenshots or live controls cannot be inspected, name that evidence gap. For cross-platform features, prove each applicable customer UI, persisted API state, and authorized staff action against the same record; seeded records do not prove creation workflows.

### Bounded handoff

For external runs define the user-visible flow and evidence up front. On required handoff or actual transfer, record only relevant final checks, runtime/denial or visual evidence, checkout state, remaining decisions and the strongest classification proved. Never reuse proof from another checkout or before a corrective edit.
