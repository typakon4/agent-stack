---
name: systematic-debugging
description: Separate a client, configuration or provider failure using evidence from the failing boundary.
---

Capture the smallest failing request and the first unexpected observation. Keep identifiers, tokens and raw request bodies out of the report. Compare with a known working path using the same inputs. List the differences in execution order.

Test one explanation at a time. Predict an observation that would rule it out, then use a read-only probe or a disposable reproduction. For example, a successful tool listing does not prove a particular read is authorized. Stop before changing credentials, permissions or production state. Verify the original scenario after a fix and state which alternatives remain untested.
