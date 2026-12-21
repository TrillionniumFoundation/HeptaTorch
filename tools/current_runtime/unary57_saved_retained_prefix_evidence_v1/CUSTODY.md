# Custody and scope

## Main archive

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Complete CAS XZ | 12,330,800 | 9be83dc1979860a68e2d833ecf2d8b86221501ae1eb2bbf2649b50e6d55b29c2 |
| Uncompressed tar | 155,320,320 | 69e42d21b5fffa6422a686107b6a39f0679888c120d30f100b6e71908859f12f |
| Complete original manifest | 5,647,565 | 9167c414187c39973ab7609e2d1e46fe067d834c3b72d7deeaf390e55354c27c |
| H verification-record gzip | 448,632 | a744107ce5cacf329382fc6b1ebe18ed872c69949d256da2166cac868ca75a78 |
| Primary verification-record gzip | 2,417,805 | 7e1d8b0ff6ed74a04db193c63b4d83136ee9e5296576fd2f778e3977c2e0c428 |

The 5,093 unique CAS chunks each contain at most 64 KiB, totaling 146,127,468 bytes. Each original is reconstructed from its complete ordered chunk sequence and checked against its whole-file size, SHA-256 and mode. Every chunk is required and checked. The portable restore consumes the tar stream without retaining its entire 155-MB uncompressed representation.

The H original tree is frozen at /var/tmp/HeptaTorch-unary57-retained-error-prefix-v2. Restored paths reproduce its relative layout. Absolute paths within reports remain historical source data and do not authorize reading unrelated current files at those paths.

## Retained failure and unknown records

| Record | Preserved conclusion |
| --- | --- |
| Initial source/materializer attempts | Captured versions and development failures remain in the original tree; only frozen candidate-v3 receives the production result |
| boundary36-v1, job 1a2958d75d2-d253-103d | Actual exit 1 during setup from JSON/Python Boolean spelling; no native test result inferred |
| boundary36-owner-v1, job 1a29592a8d9-d253-1063 | Launch/status reconciliation remained UNKNOWN; neither successful completion nor absent execution is inferred |
| Fresh boundary36-owner-v2, job 1a295948da3-d253-1072 | Independent actual execution with its own inputs and complete terminal |
| First Primary input transfer, job 1a295b00463-d253-116a | UNKNOWN after timeout and later missing job-directory observation; never replayed under that key |
| Subsequent binary upload and fresh restore | Separate transport operation; complete size/hash verified; all 72 Primary files restored with new physical identities |
| Four diagnostic images | Explicit injected predicates and sticky-error collision; not real OOM and not production qualification |
| Initial four-file archive read at part 93 | Failed read retained; a readonly retry recovered missing files without rerunning a producer |

The production cold, actual finite tests and four diagnostics have complete collected terminals. The two unknown launches remain unknown. Neither is silently converted into a failed or successful native execution.

## Verification versions

First H restore and boundary replay sources are retained with their actual outputs. The reader-development directory preserves the four pre-guard public reader bodies and their whole-file inverse to current assertion-mode guards. Four -O controls reject before opening inputs. Original predicates, expectations, source inverse, encoders, parsers and observers were not weakened.

The H replay records retain the four guarded sources and all generated reports. The separate Primary records retain the same four executed sources, complete restored identity index, all verification outputs, original control streams, and independent tail-upload ledger.

During offline replay, process-map and owner reads come from preserved complete recorded bytes. They are not new observations of a running native process.

## Qualification boundary

This packet supports the finite e092/7e6f results in the README and complete recovery of captured records. It does not grant strict two-cold admission, source33, original35, an arbitrary-owner theorem, global lifetime/ownership closure, or a new default runtime. The finite Torch reference is retained as captured; no complete installed-distribution qualification is inferred.
