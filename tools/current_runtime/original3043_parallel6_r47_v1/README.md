# Original 3043 cases: bounded six-task candidate

This separate controller keeps all 3043 cases, all 24 original contiguous batches, 48 native capture/replay children, the original strict comparer, Owner checks, complete wire replay and terminal input checks. Only the maximum concurrent task processes changes from four to six; the original 1200-second and 4-GiB limits remain.

The four-task canonical run completed with 1244 matching and 1799 differing cases. The matching run produced all 24 task reports with the same aggregate counts but its parent timed out before completing the global gate. Those original outcomes remain unchanged. This candidate has not yet established memory capacity, numerical success or a performance improvement. The original serial gate and full PyTorch qualification remain separate.

Every altered controller and declaration includes complete before/after text and a verified inverse. The original 29175-byte worker is unchanged. SELFTEST exercises all 24 task dispatches and a failure path with six children; it executes no HIA or native binary.
