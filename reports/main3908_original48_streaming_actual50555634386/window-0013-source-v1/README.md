# Fixed original1071 window 13 SOURCE preparation

This package prepares the unchanged original host loader for window 13. It does not read any original job log, compressed or canonical payload part, invoke the original Plan admission, loader, executor run, or codec, or create an actual GO/START.

## Fixed original obligations

The original Plan requires 108 new parts, ordinals 1037 through 1144, containing 15,024,155 raw bytes. There are 274 original data chunks and 3,128,140 encoded data characters. The prepared index adds two chunks and 21,968 encoded characters. The original limits remain unchanged, including both metadata streams inside the full 4 MiB window cap.

Ninety-one complete files, ordinals 843 through 933, may finish after this window. Their full original byte total is 17,724,155. Completing file 843 requires the already received window-11 parts 1032 and 1033 plus window-12 parts 1034 through 1036. Window 13 leaves part 1144, belonging to file 934, for the next window. These are byte obligations; nested archives remain opaque.

The original 12 host source identities, full Plan, profile, loader and all budgets are unchanged. source.js calls only the original executor's pure bare() method. Its metadata checker evaluates the exact 2,265-character official-only block from the unchanged Window source, with no log or codec expression.

## Real metadata and initial HOLD

Root published the six complete raw/response official objects in 7cba5da474cdfe5c1e58524449527a79a10e1b5c. The source program independently checks each whole identity and the exact lossless tool-response envelope, including the unmodified raw API string.

The complete snapshot contains 17 jobs and 16 artifacts. Window 13 is job 155998395309 of run 50555634386, attempt 1, workflow 460868530, head a7453c6b8938297a9565c2a8e888c967635c18e2. All ten source-owned step outcomes and the same-run handoff are checked. Its output artifact is 17367759212, 55,743 bytes, SHA256 e87158f61afa954aedc233265ec0b7a34fc0c31847213087f6abcbfb0cd3fce4.

The real window-11 parent is publication 0a34742476b974c305c07cd7269753beae9cd132 and terminal 1f55483808e09bbc13734a30f878c6a7403a4821. The existing published pure metadata binder verifies its full START/input relationship, saved window metadata, two complete-file receipts and the two outgoing indexes. No body is read.

The initial window-12 parent remains null. loader-input.json contains the two real window-11 index pins and three explicit null window-12 pins. Its original log pin is null, and it has no execution_start property. The strict original executor cannot execute this incomplete template.

## Pure late binding

Evaluate source.js as createMain3908Window13Source(identity, UTF8, GitIdentity, losslessJSONParser). Bootstrap pins are in source-input.json and replay-input.json. GitIdentity is the existing helper object exposing gitBlob(Uint8Array).

    const factory = createMain3908Window13Source(U, UTF8, Git, parseJSON);
    const bound = await factory.bindPublishedW12(parentInput, readBlobRaw);

The frozen parent-input.json starts with W12_parent: null and returns an exact HOLD without reading anything. After Root publishes the real window-12 result, supply only:

    W12_parent = { publication: REAL_COMMIT, complete_terminal: REAL_COMPLETE_PIN }

The binder reads the exact window-12 terminal, its own START, full window metadata, three saved part indexes, and its own complete run/jobs/artifacts. It verifies the parent against the same fixed original run/head/attempt while using that parent's own official pins to reconstruct its original bare input. Window 11, window 12 and the current window-13 source snapshot may legitimately differ; no equality of all parent official snapshot pins is imposed.

The result supplies a complete future original-loader input with all five actual prior pins and a full reversible one-field edit. The original log remains null and no GO/START is generated. Root retains exclusive ownership of the later original log read, authorization, START and actual call.

## Source reproduction

    await replayMain3908Window13Source(replayInput, readBlobRaw)

The first SOURCE preparation passed 360 checks and reused 256 complete saved window-11 metadata checks. A fresh replay read 41 complete immutable objects totaling 3,060,548 bytes. It reproduced the full 202,063-byte preparation and 1,754-byte template exactly, with 137 replay checks.

One pending-parent control and two explicit NON_NATIVE pre-read refusals exercise the absent-parent boundary. No successful window-12 parent was synthesized or executed in this package. The original window-10 execution remains UNKNOWN; its separate byte-completion provenance is not relabeled.

All original SOURCE artifacts and actual byte receipts remain independently identifiable. No numerical, application, native or Torch qualification is granted here.
