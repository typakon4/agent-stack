---
name: code-review
description: Check a proposed change for observable regressions before integration.
---

Agree on the base and head. Read the patch alongside the public behavior it changes. For each changed output, locate one real consumer and work backwards from what it expects. Include migrations, error responses and old data in that walk.

For each finding give the triggering input, the first incorrect result, its impact, and the smallest check that would demonstrate it. Cite the changed line. Distinguish an existing defect from a regression. If a concern depends on an assumption, state how to resolve it. A review is not permission to change files or post comments.
