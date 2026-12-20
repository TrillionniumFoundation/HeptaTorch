# Functional shape APIs on the clone-release HIA candidate

This package binds the eight public function forms to the native image published in
commit 459878df79e2d939ff218672edb62c0ebdbcd3eb. The source is
36e91ef9c68841ced1b990c5408b280c41ecede770f32f0314c5f42daf7081f5.
The executable is 13,815,808 bytes, SHA256
b8c3ff762d47bb62ea0c4240f0bb5de10b9e1bae6aff9acbbf2fd3b1ad5b6933.

## Actual integration result

All 72 value, view and gradient cases pass, and all 18 argument probes pass.
The native execution completed 90 sessions and 776 complete wire frames with
exit 0, complete streams and empty stderr. The supervising process took
44.83077627499733 seconds. The complete case-result and argument-result files
are byte-identical to the previous native observations in
tests/python_functional_shapes_v1.

Every case result also equals the preserved actual Torch result: complete
value and gradient words, dtype, shape, strides, offset, leaf/gradient flags
and storage-sharing relations. Argument outcomes and exception types match;
exception message text is not part of the Torch comparison.

The unchanged fixture covers as_strided, flatten, permute, reshape, squeeze,
t, transpose and unsqueeze. The runner's only change is the exact native
byte-length and SHA256 literal. Its full before/after source and inverse check
are retained. All seven executed Python binding sources, the runner, fixture,
both complete result files, every request/response frame, all transport
terminals and the selected input ledgers are included.

## Reference and source boundaries

The nine reference files are exact copies of the previously published actual
Torch observations in commit 5a7bc28fe840cc40cd63a747eed655820d7db977.
This run did not start Torch. The original remote job's authoritative terminal
was not confirmed, although its complete numerical observations and streams
were retrieved. That limitation remains unchanged.

This is an integration test of the Python API and a specific HIA candidate.
Source33, original35, the complete subsystem contracts and default-runtime
promotion remain open. The 90 cases do not establish full PyTorch coverage.

## Complete restoration and replay

Restore and verify all records without executing the native image:

    python3 -I -S -B tests/python_functional_shapes_clone_v1/verify.py --output NEW_RECORD_DIRECTORY

The image is already preserved in the complete clone-release archive at the
fixed commit above. Restore that archive using its original reader:

    python3 -I -S -B reports/f64_clone_view_public_release_v1/restore.py --output NEW_CLONE_DIRECTORY --report NEW_CLONE_REPORT.json

Then replay these same 90 sessions:

    python3 -I -S -B tests/python_functional_shapes_clone_v1/verify.py --output NEW_REPLAY_DIRECTORY --replay --binary NEW_CLONE_DIRECTORY/native-second-v1/heptatorch

Each output directory must be new. The reader validates the full encoded
parts, single gzip stream, raw tar, manifest and every original file's bytes
and mode. Replay requires the exact pinned image and reconstructs all seven
bindings from their executed source copies. It checks complete frame bodies
and both whole result files, and verifies that the external native image
remains physically unchanged. Historical physical identities remain
historical; restoring bytes does not recreate an old execution identity.

