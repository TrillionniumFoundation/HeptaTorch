# W13 saved-parts continuation — SOURCE only

This independent continuation finishes original files 913–933 from already saved canonical Base64 parts 1120–1143. It never calls the old window receiver, its executor, a job-log API, an original log reader, or a compressed-stream decoder.

The original attempt g16:203 remains FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED. Its 108 part indexes and 70 finished-file receipts are preserved. The unknown CREATE for original receipt c9524ed3a622ea546ef6f0f1388fa8bdac17e171 remains unknown historically; the separate one-read probe is an explicit 404. This continuation never probes or creates that old receipt.

## Exact source and existing evidence

The profile binds all twelve unchanged original host sources, the original Plan and its eight metadata inputs, strict durable IO 4e7c306761895df10954a0fd722e0bfe0b4bb1b6, the complete original return/capture/failure/window result, original GO/START/input, and the explicit 404 capture. The original failure publication is 7041008370e05475f330ed3e0e62220f6f0e0df7.

The original Window.finalizeFile performs every new byte check: original interval order and offsets, each stored Base64 blob identity and canonical roundtrip, every raw-part hash, complete whole-file SHA and EOF. Only Base64 decoding is exposed to this function; stream inflation and log-record capabilities throw.

Before new file hashes, the actual continuation reads all 108 saved index bodies, the five earlier index bodies 1032–1036, and all 70 old whole-file receipt bodies, verifying their complete fields against the original Plan and frozen window. It does not rehash the already qualified 70 whole bodies.

The 21 new files total 2,294,537 original bytes and require 24 stored raw-part reads. Files 919, 923, 926, 929 and 932 are empty and remain complete zero-byte files. File 915 spans four parts. The only outgoing carry is unchanged original part-index 1144.

## New receipt provenance

For each new file, the unchanged finalizer first produces the same complete base receipt as before. The publication adapter appends one complete_independent_continuation object immediately before the final closing brace, preserving every original character before that location. For file 913, the base output must equal the complete original wanted raw captured at tool ordinal 637.

Only the appended receipt is published. Its provenance binds the new GO/START/profile, the original failure publication and complete failure/capture/return/window/404 pins, and the logical identity of the base receipt. No statement claims the old CREATE succeeded.

The new terminal is compatible with the unchanged byte-only CollectionJoin: it references the original saved window result, all 108 original index pins, the 70 original plus 21 new whole-file receipts, and new IO. Its complete_start is the new START. It explicitly retains the failed old execution. There was no old terminal to reconstruct.

Future successful completion would establish 934 original whole files / 211,934,717 bytes / 1,145 parts cumulatively, with numerical and full native/application qualification still false.

## Root invocation

prepareMain3908Window13SavedFinish(input, io) accepts the fixed pending-input.json and:

- io.readSource(pin): complete immutable SOURCE or saved metadata text from a verified cache or full Git read.
- io.tools: only Git fetch_blob and create_blob.
- io.state.get/set: synchronous state; the adapter can access only the new namespace.

Preparation performs no Plan.admit, state writes, payload reads, claim or START. It returns requirements, bare, goValue, startValue, run, and snapshot.

After source publication, Root creates and completely reads back the exact output of prepared.goValue(input, actualSourcePublication). Root places its pin in input.complete_GO, then creates and completely reads back prepared.startValue(input), placing that pin in input.execution_start. Both are independently published metadata; they are not created by this SOURCE package.

The single authorized call is:

    await prepared.run(actualInput, {
      execute_actual_saved_finish: true,
      authorization: "ROOT_REVIEWED_FIXED1071_WINDOW13_SAVED_FINISH_V1"
    })

It first reads the entire new GO and START and verifies every field, then claims main3908-global1071:window13-saved-finish-v1 in the new namespace. Only afterwards does it admit all eight original Plan metadata inputs and begin saved-file verification.

Root must retain the same prepared function object during that actual call and capture its returned value or original thrown value, plus prepared.snapshot(), before any subsequent remote persistence. Use the pinned lossless capture codec for undefined/null or any failure values. Do not replace the original failure with a secondary capture exception.

The strict IO implementation captures pending raw before CREATE, probes exact expected Git SHA before creation, accepts only complete matching readback, and stops after an unknown CREATE and its single readonly probe. A new failure does not publish further diagnostic objects in the catch block. The snapshot retains the complete local pending values and original/secondary capture errors for read-only recovery. Never call run again after any actual invocation.

## Source validation and replay

The published source-review.js entry is reviewMain3908Window13SavedFinishSource(input, readSHA, captureFreshControls). Supply the entire source-review-input.json and a complete immutable-blob text reader. Its own allowlist permits only declared SOURCE and saved metadata.

Observed result: 119 source checks, 228 frozen context checks, and 62 assertions across 16 explicit NON_NATIVE controls. The SOURCE preparation reads 30 complete sources/metadata objects, 5,164,671 bytes. Full review reads 36 distinct objects, 5,516,740 bytes. No actual tool, Plan admission, payload, log, START, stream or ref operation occurred.

The small controls cover empty/arbitrary binary/multipart originals through the unchanged finalizer, missing intervals, bad offsets, bad raw/whole hashes, truncated canonical data, append-only provenance, wrong GO/START, old START, an existing guard, null/undefined read throws and failed external capture. They do not validate any actual original payload.

Compare JSON.stringify(reviewResult, null, 2) + "\n" with complete-source-review.json. Complete original and fresh NON_NATIVE captures are retained. The repeatable review asserts the complete case/assertion projection; it does not normalize or discard recorded stack evidence.

## Preserved author history

Two initial SOURCE-only failures remain complete and reversible: the original capture identities use the pinned capture-envelope serializer rather than plain JSON, and the loader's exact twelve-source name set initially omitted strict12. Neither attempt read actual data or created a START. Their full before/after sources, failures and exact inverse edits are retained.

One later SOURCE review lost its uncommitted outcome during a hosted runtime replacement. It had no CREATE or actual capability. Its UNKNOWN record is retained; the final complete review was performed from immutable sources after restoration.
