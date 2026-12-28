# Getter32 original full3043 canonical timeout

The original canonical 3043-case run failed its unchanged 1200-second, 4-GiB gate. systemd terminated it with `Result=timeout`, `ExecMainCode=2`, and signal 15. The outer supervisor preserved complete streams and correctly rejected the non-normal exit. Matching was not started.

Four complete batches produced 512 matched observations and zero differences. These are partial observations, not full3043 qualification. The fifth 128-case capture finished all 91,692 frames, but its replay stopped after 79,634 complete requests and 79,633 responses. The unmatched request is opcode 57 after the original `case-623-backward-0-before` checkpoint. No final numerical REPORT, OBSERVATIONS, DIFFERENCES, or checkpoint report was written. The stopping opcode alone does not establish a performance cause.

## Preserved evidence

The nine base64 parts contain one strict zlib stream and 39 complete raw metadata files. Original JSON bytes, including nanosecond fields, were retained without parse/re-encoding. These include all 16 actual operator records, the original controller and launch/stdin, the complete 1,178,348-byte stopping-point report, the 7,232,216-byte retained-file index, original transport/Owner sources, process/CPU snapshots, and the bounded read-only collector's controls and execution records. The normal-exit RECORD_VERIFICATION file was never produced and is not invented.

The separate read-only collector actually read and SHA-verified all 11,630 retained files (610,018,790 bytes), checked every original and replay wire frame, and verified complete first-four replay equality and the exact fifth replay prefix. The 610-MB raw Owner/wire corpus remains at its fixed original host paths and is indexed here; it is not embedded in this compact package. Only the selected stopping-point Owner payloads are included and decoded in this metadata scope.

The default reader `python3 -I -S -B VERIFY.py` requires no old host path and validates all nine parts, the single compressed stream, all 39 raw member identities, the complete retained-file index, terminal timeout, and preserved packet identities. Its actual original execution passed in 0.102787562 seconds. The producer passed in 0.519230976 seconds under its separate 600-second/4-GiB POSIX limit. Neither executed native code.

## Performance evidence and limits

The original transport hashes the full native image at session initialization and close, not per frame. Each exchange hashes its packet and flushes capture streams, with no per-frame fsync in the two original transports. Owner capture performs complete memory reads, hashing, compression and table checks; those checks remain intact.

At the preserved 918.7557-second process snapshot, native capture/replay child CPU accounts for approximately 86 percent of the recorded parent-plus-child ticks. The final service CPU was 1,095.118454 seconds. Those identities locate CPU in the native processes, not in a particular HIA function. Existing frame counts show roughly two-thirds of capture frames are opcode 96 / subtype 7 / action 2; counts do not measure their CPU share.

`OWNER_HIGH_WATER.json` projects the original Owner word-8 descriptor upper bound, distinct from live descriptors. It is 2,591 before case 623's cast, 2,595 before its first backward call, and 2,982 after case 639 release and final descriptor-only cleanup.

A separate harmless `perf stat ... /usr/bin/true` capability check failed because performance events are unavailable under perf_event_paranoid=4. No native profiling occurred and no permission setting was changed. Any later instrumented same-batch run is a new diagnostic, not a retry or a replacement of this failed qualification.
