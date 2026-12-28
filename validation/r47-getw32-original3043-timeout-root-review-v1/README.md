# Original 3043-case run: retained timeout evidence

The canonical run reached its original 1200-second RuntimeMax under the observed 4 GiB memory bound. systemd records Result=timeout, ExecMainCode=2, ExecMainStatus=15. The original normal-exit verifier rejected that terminal state, and its failure remains intact. There is no fabricated RECORD_VERIFICATION.json or final numerical report. Matching was not started.

Four complete 128-case batches were persisted: 512 observed, 512 matched, zero differences. The fifth native capture contains cases 512 through 639, but replay stopped with 79,634 complete requests and 79,633 responses. The pending opcode is 57 after the case-623 backward checkpoint. A pending opcode does not establish CPU attribution or an algorithmic defect.

## Preserved records

The unchanged 34-file package carries nine strict Base64/zlib slices containing 39 complete original metadata records, including all 16 original operator records, the entire stop report, and the 11,630-file retained-artifact index. The archive decodes to 9,687,173 bytes. Root read all 34 Git members, all 16 original operator records, the complete stop report, and the complete compressed stream; the original default reader decoded and checked all 39 members with exit 0. All original JSON is retained without reserialization.

The separate read-only collector fully hashed 610,018,790 retained artifact bytes. Selected stop Owner snapshots were decoded. The raw 610 MB corpus remains at its exact pinned original paths and is not embedded in this compact archive. This collector is not the original all-Owner/full3043 behavior gate.

## Next blocker

The original population and budget remain unchanged. A separate 128-case diagnostic will measure native-child CPU ticks around original wire exchanges while retaining full Owner observation and replay. Histograms alone do not justify dropping ownership queries or changing client synchronization. The isolated perf permission probe was rejected by the host; no permission settings were changed.
