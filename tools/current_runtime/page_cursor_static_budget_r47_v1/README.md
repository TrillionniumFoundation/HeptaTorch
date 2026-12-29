# Complete static verification under its original CPU limit

Both original complete static runs ended with exit -9, with no supervisor timeout and no completed static result. The original 60 CPU-second, 90 wall-second and 2-GiB limits remain unchanged. The full launch/status/stream texts, first diagnostic attempts, three exact profiling edits and whole inverse are retained in the two complete bundles.

The instrumented run reaches the end of the full original physical gate at 69.354686853 wall seconds and 53.746538185 CPU seconds. Its peak cgroup memory at that point is 877,486,080 bytes; both OOM counters are zero. The next recorded stage starts complete semantic construction. The service journal subsequently records 60.262177 and 60.273593 CPU seconds for the two failed units. These records are consistent with exhaustion of the fixed 60-second hard CPU limit.

`ROOT_REVIEW.json` verifies every stdout byte and byte cursor, the original journal stream, and all three complete forward/reverse instrumentation edits. `controls/` contains the complete executed drivers, request and unchanged shared helper. The original 11,744-byte profile stdout and 11,967-byte journal stdout are separately readable under `actual/`.

The next implementation removes repeated calls to the same pure source parser within one invocation and releases verified intermediate byte buffers sooner. Every physical gate and model predicate, complete population and resource limit remains required. These two executions provide no completed static, SOURCE or native qualification.
