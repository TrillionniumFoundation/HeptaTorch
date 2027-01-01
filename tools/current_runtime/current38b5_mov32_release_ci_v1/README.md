# Exact 38b5 MOV32 release: one new four-stage formal CI

This package prepares a separate workflow for runtime/current38b5_mov32_release_v1. Its target is the already published complete release, with the 38b5 source, measured MOV32 compiler and image 0193559b. The older release CI 53158700951 and MOV32 compiler CI 53162950886 remain complete, separate successes and are not rerun.

## Fixed target and original limits

| Role | Bytes | SHA-256 |
| --- | ---: | --- |
| Whole runtime | 15,866,790 | 38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac |
| Complete PROFILE | 118,015 | 9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3 |
| Installed and required fresh image | 16,441,344 | 0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d |
| MOV32 compiler | 716,800 | fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d |
| Original fixed linker | 450,560 | 9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322 |
| Active builder | 18,797 | 6b9d620b5dae4ee5b7ba175018ed5086738dd3d0ee95c063b7e731033e885251 |

The source population is 4,540 functions, 44,504 blocks, 210,332 instructions and 64 units. The exact independent machine population uses 26,768 imported call occurrences and 470,272 bytes of required stack, including the original 4,096-byte reserve. All 14 original caps are unchanged; the image cap remains 16,777,216 bytes.

The source, toolchain, native and machine stages retain their actual systemd service checks, 600-second limit and 4 GiB aggregate memory limit. Their nice values remain 0, 19, 0 and 19. The native stage must produce all 64 new compiler objects and run the original linker once; each tool retains its 120-second limit. The original four-process linker/toolchain stage is unchanged and still uses its fixed original bootstrap compiler. The runtime65 stage uses the separately bound, completely retained MOV32 compiler.

## Complete dependency and derivation chain

CONTROL_INPUTS.json names 88 complete fixed input bodies: the exact release installer, manifest and 47 complete release parts; 31 new and retained control files; and the eight original shared toolchain/readback files. Each has full bytes, SHA-256 and Git blob identity. At execution, the controller reads every file in full and compares it to the actual requested Git commit with git cat-file. It does not infer file presence from an archive inventory.

The release installer restores all 130 members. Preparation reads every released member, verifies the actual installed profile and image, and copies the 113-file package to a fresh physical directory without changing any body. The complete original source gate then runs on that new package. Its result and all original and new physical identities are retained.

The historical before-profile is 118,015 bytes / e36b3a17e0f6aab92e1bf447cb21d31fc664f621c8777a9d40e6b276397160e0. It is retained in full from the published preparation relation; it is not presented as the installed profile. The installed package already contains the new compiler binding. Preparation rechecks the entire before/after profile and builder relation and records the historical body roles separately from the actual installed and copied inputs.

The native supervisor and independent MACHINE64 reader preserve their complete original source82-to-executed-builder relation: one exact linker constant replacement and one exact compiler constant replacement, both full forward and reverse. This is not reduced to a PROFILE-only edit. All other algorithms and checks remain in the complete source bodies. CONTROL_SOURCE_RELATIONS.json preserves the complete before/after texts and precise substitutions for ENTRY, SUPERVISED65, MACHINE64, the CI template and the original complete four-stage admission helper. COMPLETE_DRIVER_DERIVATION.json preserves the entire previous MOV32 driver and the new driver, including the changed preparation and added final stage.

## Final admission

After all four actual stages succeed, the new final entry reads their complete reports and streams, verifies same run, attempt, head and service identities, all original resource properties and EOF/reaping records, all 65 original process records, all 64 objects, the complete machine proof and current stack.

It then reads both the fresh cold-build image and the installed release image as whole byte strings, verifies each exact fixed image pin, compares every byte, and rechecks their physical identities and all watched inputs. The expected result is PASS_CURRENT_RELEASE_FOUR_ORIGINAL_STAGES_AND_FRESH_IMAGE. An installed old compiler image is not accepted as the fresh MOV32 image, and no previous run's service observations are reused.

The final readback retains the original 90 CPU seconds, 120 wall seconds, 2 GiB address-space limit and nice 19. This readback does not execute the native image. Its original missing-stage failure is also preserved as a negative admission check.

## Actual prepublication verification

| Actual process | Unique session | Wait CPU seconds | Wall seconds | Outcome |
| --- | ---: | ---: | ---: | --- |
| Complete control and refusal preflight | 61779 | 1.879442 | 1.9396754199988209 | PASS |
| Local checkout materializer v2 | 33410 | 0.371448 | 0.598371184001735 | FAIL: old local donor lacked one file |
| Local checkout materializer v3 | 18425 | 2.5737769999999998 | 2.5111552810049034 | PASS, all 88 fixed bodies |
| Actual new checkout entry | 22019 | 2.126312 | 1.9790421790021355 | PASS |
| Actual new release preparation entry | 4546 | 10.447251 | 11.418414380998001 | PASS, full 130 restore and 113/source check |
| Actual final entry without four stage reports | 95405 | 2.520651 | 2.2121456549939467 | Expected rejection, original status FAIL and exit 1 |

The control preflight runs 26 metadata refusals, six refusals through the actual producer and reader double-builder-relation blocks, and nine refusals through the actual complete-image-equality helper. It verifies the complete five control derivations, complete driver inverse and ten workflow shell blocks. All cases use actual code; no compiler, linker, HIA model or service is started by this preflight.

The local source-only input commit is 153025f05e5939521dee9bab96837f28f50990cc. This is a new local validation identity, not a remote main commit and not a formal CI qualification. Materializer v2 failed before any model/native work because the selected old temporary root did not contain current110_ci_readback.py. Version 3 changes only that donor-directory literal after independently reading all eight exact old bodies. The source pins are unchanged. A binary-output receipt issue in the earlier prepared v1 helper was corrected before any v1 execution. All full code relations, the real failure and every original request, terminal and stream are retained under validation-v1.

The successful preparation used the original 120 CPU seconds / 180 wall seconds / 2 GiB outer preparation bounds. Its nested original installer used 60 CPU seconds / 90 wall seconds / 512 MiB, actually consuming 1.931362 CPU seconds and 1.9479265030022361 wall seconds. The other ordinary source-only preparatory helpers use the unchanged 60/90/512 MiB wrapper. Wait CPU, complete EOF and reaping are checked in addition to each child's own timing.

The final negative execution preserved its FAIL report rather than synthesizing four successful reports. It refused the first missing actual source/REPORT.json and granted no qualification. Formal source/toolchain/native/machine execution is still pending the one new workflow.

## Publication and trigger

Root installs COMPLETE_DELIVERY.json's exact paths, including:

- .github/workflows/heptatorch-current38b5-mov32-release-four-stage-once-v1.yml
- tools/current_runtime/current38b5_mov32_release_ci_v1/
- The explicit TRIGGER.v1.json within that new prefix.

The workflow listens only to that trigger path on main, has an independent concurrency group with cancel-in-progress false, allows only run_attempt 1, and has no schedule or workflow_dispatch fallback. Later report or evidence additions do not trigger another run. Old workflows and triggers remain unchanged. All outputs and failures are uploaded by the always-run artifact step.

Only root writes main and starts the new formal identity by publishing the trigger. This delivery has not dispatched a workflow, rerun either original CI, rerun native session 88690, or changed the default qualification registry.

## Scope

The exact release is ready for one formal four-stage execution. Local package/source preparation and refusal controls are completed; actual aggregate cgroup observations and full fresh-build acceptance await that execution. Runtime qualification, full SOURCE admission, full PyTorch completion and the unrelated original SOURCE session 11116 remain false, pending or UNKNOWN as explicitly recorded. The newer duplicate-client package and other source candidates are separate versions and are not substituted here.
