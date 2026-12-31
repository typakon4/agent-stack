---
name: tdd
description: Build a behavior change from an observable failing example.
---

Start at the narrowest interface a real caller uses. Choose a small input and determine the expected result without running the implementation. For a profile update, for example, install over a pre-existing custom skill and compare its bytes afterwards.

Run the example first. If it passes, refine the case; if setup breaks, fix the setup before counting it as evidence. Make the smallest production change that satisfies the example. Rerun it with neighboring cases, then simplify the code. Record which command failed and which passed. Use disposable storage for stateful examples.
