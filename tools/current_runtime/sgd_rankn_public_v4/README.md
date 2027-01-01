# Isolated public 61130 version 4: dynamic-rank SGD

This checkpoint implements a separate HIA source profile for Float32 and Float64 SGD through the existing public 61130 record, with explicit version word 4. Its full runtime has 4,501 functions: the fixed 4,483-function parent plus 18 new functions. Exactly one old complete function, `sgd_scalar64_command_v1`, adds a version-4 selection prefix; its entire previous fallback and the other 4,482 old bodies remain byte-for-byte unchanged.

The current source is `source-generation-v3`: 15,746,672 bytes, SHA256 `577bfb1a88e76cf8246364745e6c7273f98ecf5e65da07c51e352e33339a13ec`. This source has not been compiled or installed as a production runtime. Its initial per-unit packaging, fresh 65 processes, complete machine64 admission, original numerical populations and full external Owner transaction gates remain open.

## Implemented source behavior

The new path uses dynamic descriptors for ranks 5 through 64, preserves the old low-rank route, and retains the original SGD arithmetic, NaN-order adjustments, coefficient conversion, overlap refusal, semantic commit, version and cleanup algorithms through complete source derivations. New dynamic descriptor allocation, layout, checked element address, publication and disposal helpers complete the rank-N route. Public versions 1, 2 and 3 are unchanged.

The original source-v2 candidate lacked dynamic descriptor publication: both actual empty and nonempty momentum-first executions reached the original low-rank publication refusal. Their complete failed Owners, buffers, traces, requests, streams and terminals remain under `historical-source-v2`. Source-v3 adds explicit dynamic publication and disposal; no historical failure is rewritten.

## Actual completed observations

The immutable `controls/CASES.json` declares 28 finite fixtures before execution: Float32/Float64, ranks 1/4/5/17/64, and empty/contiguous/transposed/strided layouts. Each full HIA cohort contains 15 public frames: undefined-gradient handling, public-92 gradient assignment, old version-3 behavior, version-4 plain SGD, first and continued momentum, Nesterov, decay plus maximize, and seven protocol/configuration refusals. The original VM is unchanged and no numeric host cut is used.

Current source-v3/model-v4 completed all 15 frames for cases 00, 01 and 02: Float32 rank-5 empty, contiguous and transposed. Actual outer elapsed times were 18.443576687, 61.168026837 and 64.415293362 seconds. Each completed with exit 0, both EOFs, a reaped child, a vanished process group and empty stderr.

Case 09, Float32 rank-64 contiguous, completed seven frames through Nesterov and then exited -9 after 110.634807901 seconds. The outer 150-second timeout did not fire. The final observer REPORT was not written. This checkpoint preserves all 83 physically present files and the actual terminal; it does not assert a specific kill cause or claim this cohort passed. Twenty-four other HIA cases have not run in this checkpoint.

The HIA observer retains the original 90 CPU / 120 alarm / 150 outer seconds, 2 GiB address-space limit, nice 19 and 20,000,000 VM steps per instance. Address-space limits are not aggregate cgroup admission. The HIA `entry` is executed against complete disjoint request, response, trial-Owner and scratch buffers; the external Owner allocation/drop/rollback host is not executed.

## Independent fixed PyTorch observations

All 28 reference fixtures actually completed under CPython 3.12.16, fixed torch 2.15.0+cpu build `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, using foreach=false, fused=false and one thread. The observer first read and matched all 15,548 installed files / 795,766,615 bytes to the frozen manifest. Torch's wheel was locked before installation; dependency versions were recorded and frozen after installation. This is not a claim about the complete system dynamic-library closure.

The reference ran for 18.747546640 seconds (20.695271303 seconds at the outer launcher), exit 0 and complete EOF/reaping, with the original 60 CPU / 90 alarm / 110 outer seconds and 4 GiB address-space limit. It records all six SGD scenarios and two actual Python configuration-error cases per fixture. Five wire-only refusals are explicitly not equated to Python API exceptions.

A separately frozen reader compares the three complete HIA cases to these actual reference reports: 336 shape, stride, rank, dtype, element-count, logical-bit and version observations match exactly. Parameter/gradient version comparisons use actual baseline-relative changes because construction procedures differ; newly created buffer versions are compared directly. This reader compares frozen actual reports, not a newly decoded raw-Owner semantic proof. The original full buffers and traces are separately preserved.

## Complete custody and limits

Every ZIP index covers every original file, whole CRC/SHA256/Git identity, decompressed gzip identity and physical before/after metadata. All complete ZIP bytes are split into base64 JSON transport pieces, and every installed payload was independently read back from Git. The source-v2 and source-v3 archives include their complete runtime bytes, source relationships and original complete bodies.

No new declaration qualification, full SOURCE admission, aggregate resource admission or Core grant is issued. Global default qualification remains 0; the explicit R53/current110 profiles describe the same two existing declarations and are not added together. The original 2,590 / 688 / 17 denominators and all previous profiles stay unchanged. This isolated checkpoint creates no workflow, schedule, CI dispatch or native launch.
