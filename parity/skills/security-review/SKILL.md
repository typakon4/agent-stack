---
name: security-review
description: Review the permissions and data handling of a proposed change.
---

Identify the least privileged caller and the resources the operation can reach. Follow one untrusted value from entry to the point where a file, process or network request is created. Check who selects the destination and who can change it between validation and use.

For installers, inspect symlinks, archive members, backup visibility and partial failures. For integrations, check whether failure triggers a different identity, a retry with broader scope, or sensitive logging. Use synthetic values and authorized local fixtures. Report the concrete exposure, a narrow mitigation and a negative test; do not include sensitive output.
