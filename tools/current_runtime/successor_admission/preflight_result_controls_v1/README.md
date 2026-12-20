# Explicit source-preflight results

The seven-stage successor preflight now rejects a callback returning `False`, or a dictionary whose explicit `status` is not `PASS` or a `PASS_` status, before recording stage admission. Previously every normal callback return was accepted.

The original exception handling, seven stage calls, case denominators, source and build checks, and final report remain intact. Unlabelled proof objects and void validators retain their existing contracts. This change checks explicit callback outcomes; it does not substitute for the predicates executed by each callback.

Run the controls from a fresh output directory:

```sh
python3 -I -S -B controls.py --output /tmp/heptatorch-preflight-controls-fresh
```

The controls execute the actual stage function extracted from each complete preflight source. They reproduce the previous acceptance of 19 explicitly unsuccessful returns, verify their rejection by the changed stage, preserve eight existing success forms, and check the original exception path. The exact complete source inverse is checked as well.

These controls exercise preflight bookkeeping. They do not execute or qualify the full 33-stage source admission, original35 numerical matrices, a native image, Torch, or default runtime promotion.

