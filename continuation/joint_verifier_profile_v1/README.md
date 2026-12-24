# One complete original verifier profile

This is an independent SOURCE-only profiling entry. It preserves the existing original joint SOURCE generation step, its complete input contract, every control, the original 600-second apply limit, and the original retained-source recovery. The new phase supervises exactly one complete original `verify_candidate` invocation under the existing 2040-second allowance.

## Why this entry exists

The original joint truth79 SOURCE report completed all 79 cases and 395 truth operations, but its supervised child timed out at 600 seconds. The saved evidence does not identify the instruction executing at termination.

The earlier aggregate-parser reuse experiment passed complete SOURCE equivalence. It measured 278.204368918 seconds for the original verifier and 278.3294988120001 seconds for the candidate, with 5578 complete reads and 1,427,471,276 bytes on both sides. That experiment did not demonstrate a speedup. This entry profiles the original verifier without enabling the candidate cache or changing its computation.

## Runtime and evidence

The workflow uses Python 3.12 with `-I -S -B` on ARM. Its current checkout contains 127 exact paths: 125 runtime files, this workflow input, and the workflow. The fixed retained checkout contains the same original 68 paths. The runtime census is 125 files, 64 Python files, and 6,006,398 bytes. The profiling child has a separately bound 110-file, 53-Python input.

The profiler makes one library call to the fixed original verifier. It checks the complete returned report against the same-job original SOURCE report, including all five family control reports. Every original custody read still executes; the observer only records its order, expected identity, limit, complete identity, and nine physical fields. The original file stability checks remain.

On success the profiling directory contains exactly six complete files:

- `REPORT.json`
- `profile-summary.json`
- `original-verifier-report.json`
- `profile.pstats`
- `complete-statistics.json`
- `complete-read-trace.json`

The statistics preserve every function and caller edge. The parent independently decodes the complete pstats data, reconstructs the complete JSON rows, checks the original verifier call count, validates every full file and physical read, and compares the original SOURCE state before and after. A partial or failed invocation remains a failure.

The console keeps the original single 2 MiB budget and all 19 original SOURCE roles, adding the complete profiling roles for a total of 35. Summary and statistics allocation is tested using a competing 800,000-byte file and 900,000/400,000-byte priority files. All output files, streams, failure reports, and full binary pstats are retained by the always-run artifact step even when the console emits an index.

## Review and replay

`review_complete.js` exports `reviewCompleteVerifierProfile(input, read, identity)`. Read the complete fixed `review-input.json`, provide a whole-file reader and the exact Git/SHA-256/byte identity helper, then compare the entire returned JSON with `complete-hosted-review.json`. The hosted construction review performed 827 checks over 135 whole inputs totaling 6,358,792 bytes. It verifies complete runtime closure, full literal forward/inverse routes, unchanged SOURCE generation steps, both exact sparse checkouts, the original supervisor boundaries, complete statistics/readback interfaces, and console retention.

The hosted review is source construction evidence. Actual CPython profiling, HIA execution, Torch execution, native qualification, and a measured performance improvement are not claimed. Root owns publication, CI execution, and the single capture of actual results.
