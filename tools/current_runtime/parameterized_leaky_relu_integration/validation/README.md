# Independent full32 execution readback

This directory verifies a completed 933-function execution with the exact
source, executable, run report and authoritative supervisor terminal receipt
supplied by the caller. The original execution directory remains unchanged.

The reader consumes all32 selected reports, the complete
32→31→30→29→27→19 report chain, both fresh17-object builds, original compiler and
linker admissions, every coordinator stdout/stderr hash and recorded EOF, every
captured native request/response envelope, and a complete physical raw file
manifest. Every bound file is reopened and hashed again before the reader
publishes its result.

## Independently repeated predicates

- **leaky_capture.py** reconstructs the frozen9,672 literal fixtures and their
  wire requests, all retained Torch comparison frames,78 runtime controls,8
  actual resource capture streams, and the separately identified927
  predecessor stream. It records the exact five old-control comparisons whose
  Torch reference bytes were not retained.
- **captures.py** reconstructs all216 broadcast and582 generic-gradient requests
  from the original pinned declarations. It checks every recorded response,
  reference frame, case/index position, seed word, and available output,
  retained-gradient and root-gradient byte comparison.
- **owner_replay.py** invokes the unchanged original140-case
  execute_plan(..., replay=True) entry point. This consumes every original
  request/response, complete owner XZ image, mapping observation, resource
  operation and finish record. The original strict reference reader recomputes
  all eleven custody checks from its raw inputs.
- **execution.py** binds actual source inputs, the complete report chain, both
  cold builds, process logs, and all captured native frame streams.
- **common.py** provides complete regular-file binding, SHA-256, canonical paths,
  stream envelopes and literal layout copies.
- **verify_full32.py** orchestrates these checks and records their precise scope.

The original31 numerical comparators are represented by their complete pinned
execution reports and captured files. The new LeakyReLU and generic observers
did not save every live /proc owner image; their original owner, node, lifetime
and OS-limit assertions remain on-site assertions. These distinctions are
explicit in the resulting JSON. The owner140 evidence does retain the complete
physical observations required to repeat its original predicates.

## Invocation

Use isolated, unoptimized Python and the actual immutable identities from the
completed execution:

~~~sh
python3 -I -B tools/current_runtime/parameterized_leaky_relu_integration/validation/verify_full32.py \
  --repository /absolute/path/to/executed/checkout \
  --execution-root /absolute/path/to/completed/full32 \
  --prepared-runtime /absolute/path/to/fixed858 \
  --terminal-status /absolute/path/to/public-terminal-status.json \
  --expected-terminal-sha256 ACTUAL_TERMINAL_SHA256 \
  --expected-job-id ACTUAL_SUPERVISOR_JOB_ID \
  --expected-run-sha256 ACTUAL_RUN_JSON_SHA256 \
  --expected-source-sha256 ACTUAL_SOURCE_SHA256 \
  --expected-native-sha256 ACTUAL_NATIVE_SHA256 \
  --input-root /absolute/allowed/input/root \
  --output /absolute/path/to/new/readback-output
~~~

The --input-root option may be repeated. Recorded absolute repository, build,
strict reference and input paths must be available inside the explicitly
allowed roots. The output must be new and separate from the checkout and
original execution. The public terminal receipt has schema
heptatorch.public-h-process-terminal.v1, identifies the authoritative
h_process_status observation, binds both complete supervisor log files, and
explicitly omits the internal transport nonce.

The reader starts no compiler, native executable or Torch process. It acquires
no oracle lock. Native numerical failures, original failed runs and historical
raw bytes remain intact.

## Result and publication scope

A successful readback writes report.json, raw-manifest.json, bound-inputs.json,
the complete coordinator and native-stream inventories, the selected numerical
replay results, cold-build identities and whole-source inverse proof. Its
status is PASS_COMPLETE_EXECUTION_READBACK_WITH_EXPLICIT_PREDICATE_SCOPE.

Archive verification is a separate step with its own compressed-file hash,
member manifest, single-XZ EOF and zero-TAR-tail checks. This execution reader
keeps complete_archive_verified=false. It also grants no canonical35+1124
credit and does not claim that the full PyTorch rewrite is complete.
