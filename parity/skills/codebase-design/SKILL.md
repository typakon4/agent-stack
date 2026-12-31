---
name: codebase-design
description: Choose a maintainable boundary when different clients implement the same operation.
---

Pick two concrete callers. Describe the request and outcome in each caller’s terms, including failure and cancellation. Mark what must stay identical and what each host owns. Put only the shared decision in the common layer; keep transport, credentials and policy with their owners.

Sketch a change that one client might need next month. Which other files would have to move with it? Compare that answer with the current design before recommending a new interface. Give one migration step, a caller-level check and a way to undo the step.
