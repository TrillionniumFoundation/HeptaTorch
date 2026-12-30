# Canonical current110 CI machine readback

This entry verifies all 64 compiled objects and the complete linked image from a new successful canonical CI65 run. It uses a new CI execution identity. The historical H cold-build launch remains unknown.

## Run

Install MACHINE_CURRENT110.py as tools/current_runtime/current110_machine64.py beside the already fixed current110.py. Keep the actual CI65 controller and its original toolchain/header inputs at the paths recorded in its request.

```bash
python3 -I -S -B tools/current_runtime/current110_machine64.py \
  --package /absolute/runtime/current110 \
  --report /absolute/new-ci65-stage/REPORT.json \
  --output /absolute/fresh-machine-stage
```

The output directory must not exist and must be outside the package, cold build and control files. The approved supervisor is read from the actual CI65 request, so its repository basename may be current110_supervised65.py. Its entire21946-byte identity is fixed.

The external CI driver retains the original600-second and4GiB bounds. This reader does not substitute RLIMIT_AS for cgroup MemoryMax, add a CPU quota, or certify its own external cgroup. It records its observed nice value. The original65 resource declaration is checked separately:600 seconds,4GiB,nice0 and no added CPU quota.

## Verification

The exact original2467-byte reader/helpers,2331-byte complete110 source checks,6695-byte complete64 decode/stack/link checks, and962-byte final readback/report tail are preserved. Two complete four-gap forward/reverse artifacts relate the new code to the original23945-byte reader and the later66080-byte compact8 reader.

The new binding checks the exact successful CI65 report, complete120-row watched catalog,70 original builder inputs,65 original records and65 observed executable/argv/cwd/env tuples. It independently reads every current source, object, stderr, tool snapshot, HIACGS01 link payload and complete native image. The original inspector recomputes every call matrix, decoded frame and per-function longest path under all14 unchanged limits.

The fixed4475-byte startup verifier is extracted with its helpers from the approved supervisor without executing its command-line code. Its complete44-function HIA model is rerun on the actual current image. The entire result must match the CI65 startup proof byte for byte.

The proof stores every decoded record and every per-function path. A successful diagnostic readback still grants no full SOURCE or numerical qualification and never executes the application.

## Pure preflight

Keep the checker and all ledger assets under one test directory:

```bash
python3 -I -S -B CHECK_MACHINE_CURRENT110.py \
  --assets /absolute/tests/current110_machine64 \
  --output /absolute/fresh-pure-report.json
```

The checker parses the full production entry, replays both complete inverses, validates every preserved block, exercises the exact adapter functions on explicit metadata fixtures, and runs the original inspector on complete synthetic ELF fixtures and corruptions. Synthetic fixtures are explicitly distinguished from actual machine output.

At delivery, pure JavaScript whole-byte/inverse/static checks have passed. Python AST/checker execution and actual CI machine readback remain pending because the execution environment was offline. No missing local or H process receipts are reconstructed.
