# Aggregate-only parser observation V2

This package preserves the complete actual read-only experiment. It is a correctness pass and a measured performance regression; SOURCE V2 does not adopt the cache.

The unchanged original composition produced all 110 identical files. All 85 original parser invocations match except timing. All original 17 parser boundaries and the aggregate-only/unit-bypass scope boundary passed. The actual process used the original 30 CPU seconds / 2 GiB address-space / 60 second alarm limits and exited 0 after 39.084694369 seconds wall and 23.414507745 seconds CPU.

Original assembly CPU was 18.101762936 seconds. The cached version including its mandatory complete reparse seal used 21.406503074 seconds CPU (ratio 0.845619804). The 9 cache hits, 6 aggregate misses, 70 unchanged unit-parser calls, full input identities, complete call records, and original failed SOURCE partial child records are retained. No HIA model, SOURCE gate, compiler, Torch, or native behavior ran in this observation.

`records/PTY_TERMINAL.json` is the complete actual terminal-read response. `records/PTY_OUTPUT.log` is its exact decoded 512-byte stream, including CRLF; its hash is checked against the original response. The tool-runtime reset lost the transient launch-response cache; this package does not reconstruct it or label a new declaration as an original raw launch record. The target daemon retained the original session, whose PID, terminal exit and paths are bound by the original ACTUAL and terminal records.

The prior SOURCE timeout remains separate: ledger ce40c723bec97e9d94170fbb19b6e214892aa6ad. The original uncached observation is ledger 2529518d8e98056d5f0e184d242bf3f176916bbe. All controls and records in this package are complete UTF-8 files verified by Git blob SHA-1, SHA-256 and byte count. No Git reference was changed by the producer.
