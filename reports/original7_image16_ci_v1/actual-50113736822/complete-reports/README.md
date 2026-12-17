# Complete original reports and recovered independent replay

These gzip files preserve every byte of the named complete JSON reports. `manifest.json` records both compressed and uncompressed sizes and SHA-256 digests. Each gzip was decoded completely and compared byte for byte before export.

After the temporary filesystem reset, the two original artifacts were rematerialized through the official Library transfer helper. Their complete ZIP identities remained `f00303b7...` and `3c0ab0ee...`. The full 3,996-file archive, every member's mode and bytes, the complete tar and XZ streams, CRCs and EOF were read again. This is a later recovery, so its `remote_Library_materialization_performed` field is true; the earlier upload observation accurately records that no rematerialization had occurred at that time.

The unchanged `replay-original-process-wire-family.py` was executed again on the preserved original inputs and exited 0. The complete 486,442-byte result is now retained here as `independent-process-wire-family-replay.json.gz`. It re-derives all seven birth identities and all 378 original request occurrences from original client records, then executes the unchanged V5 journal consumer and requires equality of every original result field after an explicit copied-file path bijection. No native or Torch process was rerun, and no historical physical identity was reassigned to a restored file.

The original numerical report is 18,569,370 bytes, SHA-256 `62222e60d1c8885feb3292af85aaac435feb155f63d853775da2d894ff1e2a93`. It records all seven cases, 1,060 checks and 378 frames. The original family proof remains seven processes, 393 completed entries and 5,528 write events. The complete original 35 groups / 16,365 cases remain a separate pending qualification.
