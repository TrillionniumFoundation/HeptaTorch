# Original318 controls for the half/complex candidate

This package prepares two separate executions of the complete frozen 318-case low-rank float16/bfloat16 population. It contains a source draft for the control layer. Python AST validation, the new source/cold binding, and both native executions are still pending. The old half18 result of 158/318 is not a result of either new execution.

## Fixed observations and behavior

The original population contains 159 float16 and 159 bfloat16 cases, selected from the fixed 3,043-case plan by the original predicate: the source is float16/bfloat16, the base rank is at most four, and requires_grad is true. Population bytes, the original reference report, the full reference observation identity, and the strict comparer identity are fixed in FIXED_INPUTS.json. The 93,185,648-byte reference observation file is read in full at preparation/runtime; it is not regenerated.

NATIVE_LOW_RANK_HALF318.py preserves all 14 original complete functions/classes, including NativeAPI, audit, read, authority, open_batch, release_since, close_batch, terminal, and replay. The original observation/comparison/finalization tail is byte-for-byte unchanged. CONTROLLER_INVERSE.json contains the entire old and new controllers and six unique reversible edits. CONTROL_TEXT_VERIFICATION.json records actual JavaScript byte comparisons, not Python or native execution.

The new control edits replace the historical source-selection block with an explicit current source/cold/native binding. The old block remains whole in the inverse; its old source-selection chain is not rerun or reported as current admission. The original historical controller/request inverses and the original reference/eleven-check guards remain in the controller. Exact read relocations may change only a path; the original and current byte length and SHA256 must agree. Owner observer dependencies retain their original module paths.

## Fixed resources

Each role independently runs all 318 cases with the original 1,200-second outer limit, 4 GiB memory limit, original working directory and PYTHONHASHSEED=0. The original batches are 128, 128, and 62. Every native session retains its 30-second request timeout; full replay retains 10 seconds. Each role expects three observation sessions and three replay sessions. Canonical and matching results are reported separately.

The control keeps the original per-case fields, exceptions, warning capture, complete Owner snapshots, release/audit conditions, request and response bytes, clean terminal checks, and full replay. No field normalization, ignored differences, test selection, or fallback implementation is added.

## Complete endpoint requirement

PENDING_ENDPOINT.json is a non-executable template. It cannot be used to produce runnable requests. Fill it only from the actual completed new source check and original64+link cold records; keep their raw report/request/authority bytes. Mark the resulting immutable endpoint FROZEN_ACTUAL_SOURCE_COLD_NOT_318 only after these identities exist.

SOURCE_COLD_BINDING.py reads all 82 source files and both 14-file clients. It invokes the original builder on complete source envelopes, retains all 14 limits, rereads all 64 ELF objects, reconstructs the whole linker frame, recomputes the original stack paths, and binds the executable to the actual 65-process cold result and outer six files. Cold resources stay at their original 600 seconds/4 GiB.

The binder also requires the published complex17 product specification and both complete final frontend hashes. It checks the eleven complete replacements, seven helpers, five shared predicate calls, format functions, safe F64/half scatter and cast-header parents, and the frozen BF16/complex32 fill variant. Cast's later generic-fill increment is deliberately not admitted by this version. A different final source requires a separately recorded control revision.

The currently supported cold-record schema is the pinned original64+link report and six-file authority schema. No endpoint has been substituted for it. If a new operator/CI transport uses a different schema, retain its raw records and make an explicit reversible adapter before freezing requests.

## Preparation CLI

Run with assertions enabled:

    python3 -I -S -B PREPARE_CONTROLS.py \
      --endpoint /absolute/FROZEN_ENDPOINT.json \
      --endpoint-sha256 <complete-endpoint-SHA256> \
      --python /absolute/original-byte-identical/python3.12 \
      --output /absolute/fresh-controls \
      --idempotency-prefix r47-half-complex318-actual-v1

If original record files were restored at other locations, add both --read-map /absolute/READ_MAP.json and --read-map-sha256 <SHA256>. The JSON map uses original absolute paths as keys, each containing exactly original and current pin objects with path, bytes, and sha256. It never suppresses a missing or mismatched input.

Preparation creates separate matching/LAUNCH.json and canonical/LAUNCH.json, their exact stdin requests, the current read-bound source/cold fact, and complete request/launch forward and inverse records. It does not start a compiler, linker, native process, Torch, or any subprocess. Require REPORT.json status PREPARED_ORIGINAL318_REQUESTS_NATIVE_NOT_RUN before dispatching either immutable launch.

## Actual result collection

No jobs are requested by this package. After explicit dispatch, retain each role's exact request/stdin/stdout/stderr/exit/witness plus authoritative API terminal/stream records. Preserve non-empty outer stderr without rewriting it. Keep every case observation and difference, every batch Owner/read/replay artifact, all failures, and incomplete output if a process exits or times out before all 318 cases finish.

A completed run with mismatches remains a failure, even if its cleanup and replay pass. Only a new zero-difference 318-case run can establish that role's result on the new endpoint. The other role and any other native image receive no transferred result.

The original large reference and historical artifacts remain in their pinned locations or in the published half18 record archive. This control package does not republish a native image or claim to duplicate those large artifacts.
