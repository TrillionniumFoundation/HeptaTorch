# Complete original76 regression on the common2019 HIA image

This package preserves all four frozen regression suites in their original order:
view26 (26), wrapped scalar32 (32), direct view14 (14), and input4 (4).
The four immutable actual reference records contain 987 events. Their four
reference and four probe files total 33,559,322 bytes and are restored from the
unchanged archived reference packet.

## Source preservation

The executed wrapper is derived from tests/current_runtime_legacy/run.py with
exactly two declared edits: selecting the complete current2019 build profile,
and verifying the whole wrapper inverse before execution. Every other function
is byte and AST identical. All twelve frozen payloads, all six fixed helper
sources, original numeric/Owner/physical-byte/logical-byte/Saved/RNG comparisons,
case order, timeouts and EOF assertions remain unchanged.

profile.py calls the complete current2019 build admission, including all 117
actual artifacts and source ancestry. It returns the actual build receipt
unchanged. The original wrapper still copies that receipt before adding its
explicit stable wire-format metadata to a separate bridge receipt.

original_qualifier.py contains the complete unedited require and qualify_legacy
functions from the fixed tests/qualify_current_runtime.py. Its verifier checks
both complete function text and AST; it does not import the unrelated canonical
runtime module.

## Actual execution

Run source checks:

    python3.12 -I -S -B tests/common2019_original76_v1/validate_source.py

Run all 76 original cases and all retained raw checks:

    python3.12 -I -S -B tests/common2019_original76_v1/suite.py \
      --build-directory /absolute/common2019/native \
      --expected-build-sha256 ACTUAL_BUILD_SHA256 \
      --output /absolute/new-original76-run

The suite requires fresh native execution, all four original terminal child
reports, complete supervised stdout/stderr, and the complete raw reader.
qualify.py reads every request/response frame with the unchanged original
protocol parser, matches every original case and event ordinal, checks every
retained child input copy, reads every compressed and decompressed Owner byte,
and binds snapshots to their recorded frame and digest. It re-admits the complete
current build and rechecks all inputs.

The original readers perform their original Owner semantic comparisons during
live execution. This added raw pass verifies complete recorded bytes and
transport structure; it does not claim an independent complete offline replay
of all Owner semantics. The historical references are fixed actual records;
this package does not claim a new PyTorch execution.

## Qualification state

The published source-validation report is source-only. It records the complete
wrapper/qualifier inverse, all eight exact reference/probe files, actual CLI
entry checks, and rejection of altered timeout, truncated artifact denominator,
and modified original wrapper.

A source check is not a native pass. Actual native qualification and complete
raw publication are separate results. This package alone does not qualify the
35-group / 16,365-case canonical corpus, promote an image, close complete operator
contracts, or complete the PyTorch rewrite.
