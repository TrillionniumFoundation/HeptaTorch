# Complete preservation of failed public-entry attempt 86359

The original entry failed: an additional external total 1200-second supervisor terminated it with exit code -9. Its first cold build completed all 32 tools, while the second build remained at COMPILING after 3 recorded tools. No paired-build, public-entry, numerical, or original35 qualification is granted by this packet.

The archive preserves all 1,138 extant original files (597,273,743 logical bytes), represented by 429 unique byte blobs. The complete 60,981,436-byte gzip is transported by 1,241 canonical base64 parts. Its exact manifest, compressed identity, raw-tar identity, both read-time mutable build snapshots, final build reports, full original control streams, source files, tool inputs and extant products are retained.

Two independent recoveries checked every part, every archive member, all original bytes and modes, the full restored census, both complete original stdout/stderr streams, the failed terminal, the first cold tool products, and the partial second cold report. Recovery v1 completed before an executor reset; its complete SDK output and reports survive. Recovery v2 ran after the reset with its reports and all five process-control files written directly to persistent storage. Both recoveries forbid native processes, Torch, and network operations. Fresh restoration identities are recorded separately from original identities.

Run the independent reader from a checkout with an isolated Python interpreter:

```sh
python3 -I -S -B source/recover.py --archive-root archive --output /path/to/new-restored-files --report-root /path/to/new-recovery-report
```

Both destinations must be absent. The reader reconstructs the gzip from the complete transport. The extra local gzip copy was retired only after all 1,241 parts and an independently reconstructed gzip matched it byte for byte; the retirement record is included. This is storage deduplication after execution. Original compiler invocations and build inputs were not reused or changed by this operation.

The separately completed AD84 and reshape36 finite observations used this first cold image. Their independent packet can reference this complete source and product archive, but cannot acquire paired or public-entry qualification from a failed entry.
