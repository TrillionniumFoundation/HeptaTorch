# Isolated current110 capacity CI, version 2

This integration runs a complete canonical baseline and then the five capacity stages in one GitHub Actions job. It does not modify `runtime/current110/PROFILE.json`, the active source tree, the original native workflow, or the original ten-stage driver.

## Install and trigger

Install the 57 rows from `ASSETS.json` under `tools/current_runtime/current110_capacity_v2/`, preserving each relative name and its complete bytes. That directory is closed: do not add the delivery ledger, extra empty directories, caches, or generated results there. Install the additional files at the exact repository paths listed in the integration delivery ledger. The new `.github/workflows/current110-capacity.yml` supports `workflow_dispatch` and pushes to `main` affecting its declared inputs. The workflow has read-only repository permissions.

The new driver contains the entire 66,111-byte original driver before its final entry guard, plus separate capacity functions. All 12 original function definitions, including the original ten-stage `main`, the systemd resource observer, full machine verifier, and descendant/EOF check, remain byte-for-byte identical. The original final guard dispatches the five additional stage names to the new entry. The separate capacity resource observer differs from the original only in its function name and exact five-name service expression. Full forward and reverse source relations are supplied.

## Same-run sequence

The workflow restores all 110 canonical files, parses all Python and workflow commands, runs the original supervision and machine controls, retains the original entry and transplantation regressions, and runs the new integration boundary tests. It then runs these services sequentially:

| Stage | Work | MemoryMax | RuntimeMaxSec | Nice |
|---|---|---:|---:|---:|
| source | Original complete canonical source admission | 4 GiB | 600 | 0 |
| toolchain | Original four-process exact compiler/linker reconstruction | 4 GiB | 600 | 19 |
| native | Original full 64 compilations and one link | 4 GiB | 600 | 0 |
| machine | Original complete 64-object decode and every stack path | 4 GiB | 600 | 19 |
| capacity-semantics | All 4,271 new semantic cases, ordered reads, trap prefixes and mutants | 4 GiB | 600 | 19 |
| capacity-prepare | Private 110-file derivation and complete baseline machine recheck | 4 GiB | 600 | 19 |
| capacity-native | Fresh compilation of all 64 private units plus link | 4 GiB | 600 | 0 |
| capacity-machine | Complete private machine and stack proof | 4 GiB | 600 | 19 |
| capacity-readback | Full 128-object comparison and complete capacity result | 4 GiB | 600 | 19 |

All services retain `KillMode=control-group`, `LimitCPU=infinity`, and the original observed cgroup checks. No CPU quota or address-space limit substitutes for the aggregate memory limit. The image cap remains 16 MiB and all fourteen source/object/link/stack limits remain unchanged. The baseline build uses `${GITHUB_WORKSPACE}/runtime/current110`; `restored` is its verified reconstruction artifact. The separate four-edit metadata inverse records that precise path correction from the earlier preparation-only contract.

Each stage uses the real checkout head, run ID, run attempt, exact service name, and same-run input paths. Candidate stages re-read the complete canonical native/machine records and proof before proceeding. All 57 fixed assets are checked against complete byte identities, Git blob identities, and the actual commit. The private controls, candidate profile, source index, predecessor reports, streams, and final versions are checked again. The candidate uses its own temporary profile and source tree; it does not inherit a baseline image or historical H execution result.

## Complete artifacts and failures

Every service invocation saves its full original stdout, stderr, and shell exit code in `service-launch-records/` and returns that same code to Actions. The collector and artifact upload both use `always()`. The collector observes all nine exact services before and after collection, requires empty service cgroups, reads every ordinary artifact file to EOF, hashes its original bytes, and compares complete membership and versions again. Hidden files, failed reports, partial output, and missing final-report states are retained explicitly. The only excluded input directory is the fresh collector-owned `_capacity-collection/`; that directory is also included in the uploaded artifact.

`PASS_COMPLETE_QUIESCENT_ARTIFACT_CUSTODY_ONLY` means complete stable custody. It can coexist with a recorded failed or unstarted stage and never promotes that stage to a pass. A failure of the collector still leaves the unconditional full-tree artifact upload in place.

## Actual local validation and remaining execution

The final local boundary run passed 13 groups: 12 positive checks and 61 required refusals. It included actual filesystem and shell tests, exit-zero child rejection when the explicit cgroup fixture still contains a member, source forward/reverse reconstruction, closed 57-file membership, all nine resource declarations, failure-stream preservation, and real create-only collector operation. It also replayed the adapter against 32 complete original CI4 files, including all 64 units, 65 process records and 8,371 function paths. That historical field replay is an interface test, not candidate execution.

The private candidate's fresh compilation, link, machine proof, image savings and numerical/full-SOURCE qualification are still unbound. The workflow supplies the executable path to obtain the new cold-build and machine results. It records actual capacity changes without inventing image savings or reusing the lost version-1 local link attempt.
