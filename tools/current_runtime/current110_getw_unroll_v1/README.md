# Fixed eight-byte getw candidate

This independent candidate changes only the complete global `getw` body. It keeps one call to the original `object_address`, then performs the original eight byte loads in offsets 0 through 7 order, with the original wrapping address arithmetic, byte-to-word casts, checked shifts and OR combination. The private rng03 word reader, `so_uget`, `so_data_base`, all Owner entry/sync functions and all clients remain unchanged. It is not combined with the separate journal page-cache candidate.

## Complete source and model evidence

The source relation contains all 110 members. Only runtime.hepta, scan3920v1_00.hepta and manifest.json change; the other 107 are byte-identical. Every complete before/after file is retained in the 12-part gzip inverse envelope. The original 64-unit parser and all 14 limits pass. All 4470 signatures, definition names and call targets remain identical. Source counts change from 44441 blocks / 210404 instructions to 44438 / 210456.

The full model executes the original four-body addressing closure. All 9918 cases pass, including 5134 first-trap outcomes, all ordered byte reads, unchanged state, high-bit mappings, wrapping extremes, and four actual mutated HIA refusals. The whole 8,031,923-byte proof is in COMPLETE_MODEL_PROOF.envelope.json.

## Actual bounded native diagnostic

The separately fixed v10 baseline uses native 16,773,120 bytes / 7c60440b5b1fb8fba57a57e2da13eba49ed725a7c178dc9f0a7b0693213246fc. The candidate compiles the changed provider once and relinks all 64 objects; the other 63 objects have exact existing custody. This is deliberately a two-process diagnostic, not a fresh65 build.

The real compiler and linker both returned zero with complete empty stderr. The new image is 16,773,120 bytes / d371caaa1256ce85105228a1a84b23f917311f36ca396656ade59f1daf84c876, retaining 4096 bytes of image headroom. All 64 inspected objects produce a 467920-byte maximum stack path and 472016 required bytes including the original 4096 reserve.

Both actual native sessions replayed the same unfiltered 11812 archived frames and 140 complete Owner checkpoints. With 128 repetitions for each of three available inspection operations and all 24 original boundary controls, each completed 12220 frames, exit zero and complete EOF. The independent full-byte reader found every request, response and event stream identical across the two executions; every reported complete Owner comparison and original boundary result also matched.

One sequential pair measured total wall 32.225365291 to 28.762510985 seconds and child CPU 17.609945 to 15.891226 seconds. The 7024 action2 requests had median 0.912232 to 0.738336 ms, but cumulative time 11.559692046 to 11.604108321 seconds retained long-tail noise. The fixed 424-descriptor 128-repeat action2 cut had median 2.671788 to 1.540786 ms. These observations are not a full3043 performance guarantee.

## Retention limit after the environment reset

The complete source/model evidence and the complete actual 250560-byte build report were Git-frozen before reset. The complete 80903-byte independent actual readback report survived in the workspace and is also Git-frozen.

The local 31-file / 101,383,566-byte actual archive was fully packed and restored before reset. Its subsequent XZ transport process returned 137; the environment disconnected and its /tmp and /dev/shm contents disappeared. The two original bounded-run reports, raw wire trees and full archive were not uploaded before that reset. They are not reconstructed or represented as included. OBSERVED_RECOVERY_STATE.json records this boundary explicitly. The retained independent readback contains complete stream hashes, all frame/header/response checks, all original Owner checkpoint pins, and complete timing measurements; it does not replace the missing raw streams.

The first preparer inventory failure and its exact correction are preserved. The two native diagnostic successes remain observed actual outcomes. Fresh65, full3043 and canonical-adoption qualifications remain null.

## Reuse

All Python controllers and their complete forward/reverse source relations are included. PREPARE_GETW_FIXED8.py derives from the exact 38eeb canonical runtime; CHECK_GETW_FIXED8.py reruns the complete source model. The full native controllers retain their original bounded resources and fixed input identities. Historical local paths in the original actual records are preserved. New executions must use explicitly derived fresh roots and new actual records rather than pretending those old paths are still live.
