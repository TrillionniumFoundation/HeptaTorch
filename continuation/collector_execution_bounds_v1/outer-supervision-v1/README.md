# Bounded execution of the original collectors

This isolated wrapper runs the unchanged original Arg164, Mean100, Mean151, or Optimizer collector once. It does not supply a Tensor engine, replace any case, reinterpret a numerical difference, or weaken the original private-reference, stderr, EOF, cleanup, or comparison gates.

## Actual execution interface

```
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py --repository "$GITHUB_WORKSPACE/.frontend" --input continuation/collector_execution_bounds_v1/outer-supervision-v1/fixed-input.json --input-sha256 e50e8f2fc7dbeea16bc2e96fab01357bdb59f8c1cef12ba37f70c555b92bfff9 --output "$SCOPE/collector-supervision" --cwd "$GITHUB_WORKSPACE/.frontend" -- <complete original collector argv>
```

The workflow's working directory remains `.frontend`. The original collector output remains `$SCOPE/qualification`; the wrapper output must be a disjoint sibling. The original argv and inherited environment are passed unchanged. The input uses explicit complete driver/fixture identities and actual fixture flag names. A separately pinned input may list a new collector without changing the wrapper; it must still bind this wrapper, the original d434 supervisor, and the same budgets. No wrapper or input is inserted into an original fixture, avoiding an input/fixture identity cycle.

## Boundaries and retained files

The 3600-second collector budget starts before fixed-input validation and includes original loading, staging, all three original 600-second children, complete custody and source rechecks, report serialization, and original output emission. It allocates three times 600 seconds plus 1800 seconds for original parent work; this is an explicit execution budget, not a measured performance claim.

Cleanup has an independent 30-second budget. The entire original `tests/current_runtime_process.py` is loaded under its complete fixed identity. Its ProcessTree methods, exact PID/starttime checks, pidfd signals, and refusal to signal the supervisor's own session are unchanged. The outer process additionally becomes a Linux child subreaper and records only kernel-reparented direct children outside its own session. This closes the short-lived parent/nested-setsid discovery gap when regular files replace live pipes.

The outer collector stdout and stderr go directly to fresh regular files. There is no live console mirroring, no stream truncation, and no console flush on exit. A separate quiet worker has a share of the fixed 60-second sealing budget to read both original streams to EOF, fsync them, verify stable physical identity, and compute full identities. Its cleanup and the final small receipt remain inside that budget. The initial and completed phase receipts are saved before expensive complete-stream reads. Failed sealing remains failure; unsealed original files remain available.

The wrapper retains complete original wrapper/input/d434 bytes under `actual-execution-sources/`. Original collector progress, cases, runtime and Owner files remain in the untouched original collector output. The existing whole-scope artifact therefore contains both scopes.

A successful outer receipt means that the original collector returned zero, exact owned-process cleanup was clean, and complete raw-stream sealing succeeded. It is not an independent numerical qualification. Original collector failure, timeout, remaining processes, cleanup errors, and incomplete seal remain failure. Kernel or machine failures that prevent execution of Python alarm handlers are not claimed to have a hard real-time proof.

## SOURCE controls and evidence

The separate SOURCE workflow executes twelve actual short-process controls: fixed source identities and no live console; both binary streams and inherited environment; nonzero exit with original progress; timeout with original progress; quick parent exit with a nested-session orphan; non-destructive rejection of pre-existing output; actual quiet stream sealing; a complete two-megabyte stream plus empty stderr; changed-file and symlink rejection; seal-request identity rejection; and an actual production CLI preflight rejection with a durable complete error.

The current author has run only hosted JavaScript source checks. The saved evidence generator returns 174 finite checks, 17 complete original basis definitions, and a full four-edit forward/inverse for the unpublished preflight-retention refinement. Its 212,825-byte return was replayed from the saved program and input byte-for-byte. Actual CPython/pidfd/subreaper/control results remain pending the SOURCE workflow. No native or Torch result is asserted.

The four original collector bodies and all three inner 600-second limits remain unchanged. The evidence identifies parent work outside the inner timers; it does not infer the cause of any historical cancellation.

## Frozen artifacts

- Wrapper: e26b64faca1c56f4129ba2081fb6e6256c2c93dc, 30228 bytes, SHA256 19104685dc2501289ea252c687e39f60439470ebdfd92e43ba5769b8bd295b14.
- Runtime input: 5cd850d2de6755fe2baa4548cc3d5536f8cb1b43, 4241 bytes, SHA256 e50e8f2fc7dbeea16bc2e96fab01357bdb59f8c1cef12ba37f70c555b92bfff9.
- Controls: 090f995edf4b317f5e3bbdc4ac2466f4218a248f, 17015 bytes, SHA256 b5ab06aeb1b220a8a68c6dbd4cb1ac4d41b7a54e828a9162cc353c866e092eb7.
- SOURCE workflow: 6792545908f8f919c2c9f93b7502dc16f0f08173, 8665 bytes, SHA256 3dd5d979eeb9c3f7e8d20851e0ff87d35743132e61c328a480af6b87d1027785.
