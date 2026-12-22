# Actual source-to-native execution

The public `run.py` is the exact 20,003-byte source executed successfully in entry-v2. Its INPUTS.json has SHA-256 `4380e899acff540939f2d0904b152e362aa9a60cedc65251862457ff9e985ae6`. The execution used a distinct candidate package directory; the seven adjacent files and INPUTS.json are published unchanged here.

| Check | Observed result |
| --- | --- |
| Source transitions | Integration3941, query5, query6, and Node12: all four passed |
| Complete target | 3,941 functions; 40,489 blocks; 182,115 instructions; 41 units |
| Frontend | All 13 modules reconstructed; original 97 decoder checks passed |
| Cold build | 41 compiler processes and one linker completed successfully; all 45 products match the fixed target byte for byte |
| External call relocations | 32,768 in source and actual ELF; zero headroom; all 14 limits unchanged |
| Original native population | 12/12 passed; 2,184 compared fields; 912 native frames and 924 commands |
| Lifetime and complete saved-wire replay | Both passed for the original population |
| Preflight rejection | Incorrect INPUTS.json digest, changed source manifest, changed compiler, and existing output: all four refused before output creation or compiler execution |
| Input and accepted-output stability | Complete bytes and nine physical file fields unchanged; accepted directory membership unchanged |
| Actual process termination | All accepted owned children and supervisors reaped; complete stdout and stderr retained |

The successfully built image is 14,925,824 bytes with SHA-256 `8f2cedd0ccc0ba50d188deaa60d8e209d7651beff557aa0a408a750578bfb5a9`. The [explicit-products binding](evidence/explicit-products.json) supplies the image, runtime, manifests, cold report, and frontend identities for subsequent qualifications. The [entry report](evidence/entry-report.json), [cold report](evidence/cold-report.json), [native report](evidence/native12-report.json), and [decoder report](evidence/frontend97-report.json) are complete original files.

## Retained unsuccessful attempts

Entry-v1 completed all four source phases and then rejected a target census with additional metadata because its comparison demanded whole-object equality with the four-field summary. The published entry checks every fixed summary field, all 3,941 matched complete bodies, the exact target runtime digest, external calls, and unchanged limits. Both the original [source](evidence/failed-entry-v1.py) and [failure report](evidence/failed-entry-v1-report.json) remain available.

The first preflight harness incorrectly required a PASS supervisor status for a deliberately rejected program exiting 1. The actual receipt reported only `program exited nonzero`, with complete cleanup, reaping, and framed receipt EOF. The corrected harness requires that exact FAIL cause, exit 1, no other errors or signals, all process and stream completion checks, the expected diagnostic, and unchanged inputs and existing output. It passed all four actual controls. The [old harness](evidence/failed-preflight-guards-v1.py), [old first-case evidence](evidence/failed-preflight-v1.json), [corrected harness](evidence/preflight-guards-v2.py), and [four-case report](evidence/preflight-report.json) are retained.

All actual outer runtime jobs, including failures, have confirmed final states and both streams at EOF in [actual-runtime-jobs.json](evidence/actual-runtime-jobs.json). Exact per-phase requests, terminal receipts, and full streams are preserved in the source, native, and preflight bundles. Every bundle includes original file byte counts and SHA-256 identities.

## Integration boundary

This entry covers the exact published Node12 target and original 12-case population. The original 2,130-case compatibility suite and 14 protocol controls are separately bound qualifications. Later sum and tracked-view changes require their own source reconstruction, cold build, semantic tests, and integration checks.

All 17 full-rewrite gates remain HOLD. Production defaults are unchanged. This is a reproducible native execution entry, with an explicit fixed baseline and artifacts for continued implementation; it does not establish full upstream PyTorch coverage.
