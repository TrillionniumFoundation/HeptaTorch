# Independent custody review of the original two16/full3043 results

The sibling `validation/r47-half-query-ssa-two16-full3043-actual-v1` is the exact 60-file publication, including its unchanged runnable `VERIFY.py`. Root read all 60 Git blobs completely, checked their object identities, manifest and lock, decoded all 53 base64 chunks and independently checked the entire 34,832,699-byte compressed stream.

The original default reader actually reconstructed and verified the 467,238,146-byte archive, with all 360 original paths and 317 unique byte payloads. It exited 0 in 5.580236056994181 seconds under a 600-second, 4-GiB POSIX address-space limit. Its original request, result and complete stdout/stderr are retained here. This was record verification; no native workload was rerun.

Both original 16-case tests matched all 16 cases. The original full 3,043-case test remains **544 matched / 2,499 mismatched**, with 4,543 differing fields. All 179 prior matches were retained, 365 additional cases matched, and no prior matched case regressed. These results belong to source index 41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0 and native image 4966179e8b54e5fe2dd1911e70288b6a5a34b7933fdfba7babef754fe6e0bca6.

## Exact original records for the next repairs

`selected32/` contains a new read-only extraction of four float8 source cases and all 28 post-forward field-difference cases. The extractor read and hashed the complete original plan, fixed reference, observations and differences, then retained each selected JSON value's exact original UTF-8 bytes. It also checked every selected difference against the corresponding plan, expected and actual record. The actual extraction exited 0 in 7.4651009810040705 seconds with no Torch or native execution.

The single base64/zlib file reconstructs 3,637,350 bytes. Each row includes the complete original plan, reference, observed and difference values as original text. The exact four source-file identities and all 32 IDs are in REPORT.json. INPUT_CONFIG.json records the original invocation configuration and extractor source; a rerun requires a fresh output directory.

No archived failure was discarded and no original test budget, reference, comparer or case population was changed. Raw Owner heaps and wire payloads remain at their original host paths; this compact repository archive carries their complete verified identities and reader records. The newer 11000d source candidate requires its own cold build and native tests.
