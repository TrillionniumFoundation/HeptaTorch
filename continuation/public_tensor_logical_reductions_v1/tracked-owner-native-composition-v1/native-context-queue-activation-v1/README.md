# Reviewed production queue activation

The pre-repair run51509341819 at491934d had only a queued transport job with no steps. Its reviewed replacement51515516341 at93c4ea was pending with no jobs. Both used the same branch-specific concurrency group.

This patch replaces exactly one cancellation header with a condition requiring push plus the explicit commit marker `HIA_REPLAY_QUEUE_0f733c6`. All complete job bodies and1493 other execution paths are byte-for-byte unchanged. Ordinary later pushes and manual workflow dispatch do not satisfy the marker condition. The original two unstarted queue records are retained in the complete proof. Actual cancellation and new run state must be read back; no SOURCE or native pass is inferred.

GitHub documents conditional workflow concurrency at https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#concurrency.
