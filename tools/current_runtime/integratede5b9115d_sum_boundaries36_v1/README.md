# D5 sum boundaries: complete 36-case execution evidence

The fixed Torch reference completed 36 cases and 108 observation stages. D5 native completed the same cases and stages: 34 passed every bit and metadata comparison; two adjacent cases failed. Each cohort kept 90 CPU / 120 worker wall / 150 outer wall / 2 GiB / nice19. No execution was retried.

| Cohort | Cases / stages | Native result | Actual child CPU | Frames / public53 |
| --- | ---: | --- | ---: | ---: |
| short | 20 / 60 | 20 PASS | 11.382671 s | 1960 / 60 |
| layout | 12 / 36 | 10 PASS, 2 FAIL | 5.978473 s | 1217 / 36 |
| long | 4 / 12 | 4 PASS | 7.977896 s | 395 / 12 |

The literal plan includes 0, 1, 7/8/9, 15/16/17, 31/32/33, 63/64/65, 511/512/513 and 8191/8192/8193 elements. It covers finite cancellation, mixed magnitudes, signed zero, subnormals, dense transposes, size-one strides, offsets and limited nondense/mean/F64 neighbors. Full base/input/output/base-gradient values, storage, dtype, geometry, version and autograd metadata are compared at initial, forward and backward stages.

## Preserved failures

Case 30: F32 sum, shape `[4,8]`, strides `[0,1]`, offset 2. Native output is `0x3f800000` (1.0); fixed Torch is `0x40800000` (4.0). Logical/storage words differ at forward and backward observations. Complete gradient words and other fields match.

Case 31: F32 mean of 33 elements. All values and gradient words match. The new base gradient has version 1; the reference has version 0. Both failed cases complete three observations and successful public53. No tolerance, oracle or old result was changed.

## Fixed identities

Image: 16,359,424 bytes / SHA256 `f7c09dba7f30bfdb654ab9da2accd2fe8513bb1861d6a03f0e34d50337cf25e4`. Runtime: `e5b9115d6d3a8bccdcbc108ba9c4932361804274a3568a2dda4ae809934f9fc2`. Unified MultiStep client16 manifest: `68d76949fc233796ce469681e3a5e05a69d043325872f9a1cba11d8329838ced`. Complete source/native bindings and MACHINE64 are checked before and after each native cohort.

Reference: Torch 2.15.0+cpu, fixed upstream `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, actual AVX2/thread1. Each reference run completely audits all 15,400 files / 794,430,212 bytes and their new physical identities before and after. The original complete site manifest is separately preserved at Git `67d823b20da6cc84e15861fc740108d9f0c79266`.

## Complete execution streams; incomplete original ZIP

Custody process 73581 completed 382 originals / 383 ZIP members with whole-byte and CRC verification. A later temporary-filesystem reset occurred after only 9 of 22 transport parts reached immutable Git. The original ZIP tail, central directory and full INDEX/MEMBERS were not frozen remotely and are not claimed recovered.

Those nine parts contain 350 complete members / 35,249,556 bytes. A fresh reader verifies each local header, complete compressed stream, EOF, length and CRC. All six original execution directories precede the cut: every REPORT, terminal, case result and raw request/response/transport stream is recovered. The incomplete next member is the later `inputs/LOCALIZED_SITE_MANIFEST.json`; none of its partial bytes is published.

`RECOVERED_EXECUTIONS_JOIN.json` independently joins all 36 raw sessions to the separately frozen reports, replays the original wire reader, verifies saved-file hashes and all 3,572 frames / 108 successful public53 calls, and recomputes the five original field differences. Execution-I/O custody is complete. Recovery of the original full ZIP remains incomplete. Original physical identities stay in exact raw records and are not inherited by restored entities.

Later source repairs and executions use independent identities. This finite evidence does not grant whole-Owner, full PyTorch, compiler, SOURCE or aggregate-cgroup qualification.
