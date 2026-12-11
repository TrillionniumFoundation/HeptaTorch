# Expm1 preserve: actual native and complete pure replay results

These results bind source `649ecc98f4077218d774096e7860e5e7669db6ade4c4a55d2478d9b01177ffdb` and ELF `4c79b883cd0b5ac52540c14dc6f5e9154718de296a51c39969affde81ee1a831`. They do not qualify the Expm1186 or common1217 sources.

| Actual stage | Complete report |
| --- | --- |
| Two independent cold builds | [cold.json](cold.json): identical full ELF bytes, 23 physical units, no object reuse, original111 controls once |
| Original cases 4,080–4,095 | [Native](target-native.json) and [pure replay](target-pure.json): all 16 cases and both backward passes |
| Original full matrix and lifecycle | [Controller](main-controller.json): 6,394 cases, 42 lifecycle cases, 401 native processes, 12,705 backward commands |
| Complete physical replay | [main-pure.json](main-pure.json): 6,436 matrix/lifecycle rows, 320,971 frames, 63,986 complete Owner images and 44,727,050,640 decompressed Owner bytes |
| Supplemental fixed C/F resources | [Native](resource-native.json), [controller](resource-controller.json), [pure replay](resource-pure.json): four forward/backward resource cases with actual allocation refusals, whole-Owner rollback and same-graph recovery |

The [original failure](old-failure.json) completed 4,082 cases before failing on the next backward with status 9; it remains a failure. The repair adds graph82 to the preservation allocation marker and preserves the original reference matrix and numerical comparisons.

The four resource cases use their separately frozen capacity formula, retain the bounded allocation loop and successful pressure requirement, and require status-3 refusal plus complete rollback/recovery. They do not reclassify the older 65,536-byte-only pressure window as passing.

## Actual process records and limits

The [cold](cold-actual-terminal.json), [main](main-actual-terminal.json) and [resource](resources-actual-terminal.json) terminals record exit 0 and complete durable output. Their entire original paginated coordinator outputs are included. [Root readback](root-readback.json) verifies all stream bytes, offsets, hashes and job identities.

The native matrix child emitted the preserved [558-byte Torch gradient-layout performance warning](main-native-original-warning.stderr) and exited 0. The [original controller](original-main-controller.py) requires successful exit and complete streams; it does not require that child's stderr to be empty.

Pure readers consume original requests, responses and whole Owner bytes without executing Torch or native code. They reuse the original numerical predicates rather than independently reimplementing every predicate. Public input/seed/output/leaf aliases are observed; direct gradient metadata/object alias observation remains outside these results, as recorded in the reports.

## Publication boundary

This directory contains complete summaries, the entire main pure report, original16 native report, actual terminals and full coordinator outputs. The 26,348,884-byte main native report and all raw request/response/Owner/reference files remain in the verified complete archive. Its 49 raw volumes and two compressed catalog parts still await publication; this directory is not the full raw archive.

The separate archive/recovery job restored all 139,946 original files and checked their bytes and modes. Packaging adds no numerical qualification. Default800 and the fixed whole-PyTorch target remain unchanged.
