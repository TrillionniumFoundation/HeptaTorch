# Stage result consumption and write completion

The source-admission stage wrapper marked a row PASS_SOURCE_ADMISSION_ONLY
before serializing or writing the result. An unconsumed context manager or
generator could therefore receive a successful row without running its body.
A result-file write exception also left a successful row, although the failure
list correctly recorded the exception. The old wrapper did not check a short
write.

This source successor inspects returned work without entering, advancing,
calling or awaiting it. It rejects generators, coroutines, async generators,
awaitables, iterators, context managers and callable results. It recursively
checks exact builtin dictionaries, tuples, lists, sets and frozen sets, with
an identity set to terminate cycles. The successful row is assigned after the
result handling completes; a JSON result must be written in full.

The existing synchronous non-JSON contract is preserved. In particular,
already-computed tuples containing source bytes and sets remain accepted with
return_value_serialized=False. This matters for existing synchronous source
readers. Arbitrary object attributes and custom container subclasses are
outside the recursive check.

## Complete source boundary

The baseline is the complete 16,271-byte runner already published in
public192_context_entry_source_v1/source/after.py:

- Before: ae86d59839b3b55ba84ef24c2095c742fe36bb663ba1ff14556efb564f6e8b72.
- After, 17,519 bytes: c3d62ca369f7715944ec1ec2143ce08f6e425ba57588a55dc2fa1744bfbbf7ff.

The change adds standard-library imports and one return-value helper, and
changes the stage wrapper. All 26 original assertion ASTs, every other main
statement and every callback remain unchanged. The earlier public192 with
fix is retained. source-change.json contains every exact forward edit;
apply.py checks both complete file identities and performs the whole inverse.

An independent complete-source review checked the helper against the frozen
33-entry return-chain inventory. Its full observations and remaining scope
limits are in peer-review.json. The final report save remains outside the
callback try block, so a failure writing that report still propagates to the
outer process.

## Actual control execution

cases.json was fixed before executing the candidate. Seventeen synthetic
return and I/O controls were run against both exact stage functions:

| Control family | Cases per version | Old rows | New rows |
| --- | ---: | --- | --- |
| Completed synchronous results, including bytes tuple | 5 | 5 PASS | 5 PASS |
| Deferred work, including nested and cyclic containers | 9 | 9 PASS | 9 FAIL |
| Callback exception | 1 | FAIL | FAIL |
| Actual result path is a directory | 1 | PASS row plus failure ledger | FAIL row plus failure ledger |
| Explicit short-write fault injection | 1 | PASS with truncated file | FAIL |

Every callback was called once. No deferred body was entered. The short-write
case deliberately writes half of the JSON result and returns that byte count;
it is a fault injection, not an observation of physical disk exhaustion.

The selected recorded process completed all 34 callback executions with exit
0, 3,514 stdout bytes, zero stderr and both EOFs. The full request, captured
streams, terminal, input identities, per-case files and master report are
included in records/. The earlier exploratory execution's output files are
also retained. The recorded run's semantic results matched those outputs.
The original interpreter identity is recorded; this packet does not include
or qualify its complete installed distribution.

## Public verification and replay

From a checkout, use a fresh output directory:

    python3 -I -S -B \
      tools/current_runtime/successor_admission/stage_result_consumption_v1/verify.py \
      --output /absolute/path/to/new-stage-verification \
      --replay-controls

The reader checks every public file, the complete single-stream gzip
transport, all retained original bytes and modes, the complete source inverse,
all original assertions and other callbacks, the recorded terminal and both
streams. It runs the 34 synthetic controls again and compares their complete
stated semantics. Original and fresh tracebacks remain separate; the actual
directory-error path changes with the output directory.

The exact source transform can also be used independently:

    python3 -I -S -B \
      tools/current_runtime/successor_admission/stage_result_consumption_v1/apply.py \
      --input /absolute/path/to/fixed-before.py \
      --output /absolute/path/to/new-after.py

This packet changes no default runtime and executes no native numerical test,
Torch test or full 33-entry preflight. It grants no original35, source33 or
full PyTorch rewrite qualification. A successful synchronous return is still
subject to that callback's own original predicates; the helper is not a proof
about arbitrary callback semantics.
