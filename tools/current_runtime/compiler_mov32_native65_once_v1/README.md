# MOV32 compiler: explicit original four-stage CI

This candidate changes the native compiler used for the exact 88f4 HIA program. The complete HIA runtime remains 15,863,089 bytes with SHA256 88f4da161e3c179e31072d55d199d7c8fec517155cd20f66a85f43c6b8a0ba81; all 4,540 functions, 44,496 blocks, 210,296 instructions, 64 units, and original 14 limits remain bound to the fixed source package.

## The concrete change

The measured new compiler is 716,800 bytes with SHA256 fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d. The source package changes only PROFILE.json and its separately executed tools/current_runtime/build.py. In PROFILE, only toolchain.compiler and builder.sha256 differ from the original. The complete original source82 builder remains unchanged.

The original executed builder already replaced the original linker's fixed hash. This new candidate additionally replaces the compiler's fixed hash. Both SUPERVISED65.py and MACHINE64.py retain and independently reconstruct the entire original source82 builder, the two exact ordered constant edits, the full new builder, and the complete reverse. They do not accept a profile-only substitution.

CONTROL_SOURCE_RELATIONS.json holds every byte of the four original and derived controls and every precise replacement. The existing source checks, all 65 actual process checks, original startup/header checks, instruction decoder, function/call/stack checks, original 14 limits, and refusal predicates remain in those complete controls. ORIGINAL_CI.py is used unchanged for the toolchain stage, so both original HIA linkers are rebuilt through the same four native processes. Its original compiler remains present and verified. The new compiler is copied to a separate inputs/mov32-module-compiler only after that new toolchain stage has passed; the new native stage selects that exact file.

## Input and execution path

CONTROL_INPUTS.json binds all 78 committed inputs: this controller and its frozen controls, the entire self-contained 47-part 88f4 release, all seven original toolchain source/bootstrap files, and the original readback controller. Every input is read in full, checked against its SHA256 and Git blob identity, and compared with git cat-file at the actual checked-out head.

The original release installer verifies all 130 complete members, CRC32, SHA256, and complete archive streams. Preparation copies the 113-file source package to a new physical root, verifies all 111 unchanged non-profile/non-executed-builder bodies, applies the fixed two-field profile relation and one compiler literal replacement in the already linker-bound builder, and runs the original complete 64-unit source check.

The new workflow is .github/workflows/heptatorch-88f4-mov32-native65-once-v1.yml. Only changes to TRIGGER.v1.json trigger it on main. It accepts only run_attempt 1, uses a distinct concurrency group with cancel-in-progress false, and contains no schedule. Its source, toolchain, native and machine stages each retain the original 600-second service boundary, 4 GiB aggregate memory, exact service owner/PID/cgroup checks, unlimited CPU quota, and original stage nice value. Native compilation retains 120 seconds per tool, 64 fresh compile processes and one link. Every stage output and failure prefix is uploaded in full.

The ordinary preparation component uses 120 CPU seconds, 180 wall seconds and 2 GiB address space. Its nested original installer retains 60 CPU seconds, 90 wall seconds and 512 MiB address space. These preparation components do not claim aggregate service qualification. The four formal stages require their actual systemd resource observations.

## Completed local checks

A separate local Git fixture was created from all 78 exact fixed bodies, without changing or publishing any original repository ref. Its commit is a85b1aecf3fee5c0c269282d3b1b6233f3d67500; this is explicitly a local fixture identity, not an official GitHub head.

The actual current driver passed its complete checkout and preparation entry points against that fixture. Preparation restored all 130 original members, produced all 113 new package members, restored the complete fixed compiler with strict gzip CRC32/ISIZE/single-stream EOF, and passed the original full source checker. Its actual wait measured 7.041861 CPU seconds and 7.985612448996108 wall seconds under the stated 120/180/2GiB component limits. The nested original installer has its own complete request, wait and two streams.

CHECK_MOV32_CI_PREFLIGHT.py also ran as an independent bounded source-only process. It compiled the complete Python sources, reassembled all four source derivations in both directions, exercised the real profile-binding function with one positive and 26 updated-metadata negative controls, and executed the exact two real builder-relation source blocks with six meaningful negative controls. Every workflow Bash body passed bash -n. Actual wait: 2.430907 CPU seconds and 3.173273339001753 wall seconds, under 60/90/512MiB. It did not invoke the workflow's main source/native stages, systemd, a compiler, a linker, or an HIA model.

The old unpublished driver used ordinary Python equality for one compiler metadata comparison. Before any execution it was corrected to type-sensitive canonical encoding, with the complete old/new source relation preserved. The preflight includes an actual integer-to-float metadata refusal.

One ancillary report-freezing read initially compared the entire os.stat_result and raised AssertionError. The exact helper and observed failure are retained. Its new version compares the original nine identity fields rather than access time. This correction did not change or rerun any source/native controller; the actual source/native reports remained unchanged.

## Existing measured native result and qualification boundaries

The separately named local native65 component already completed once with this compiler and source: all 64 objects and the link passed in 87.79352827799448 seconds. The complete image is 16,441,344 bytes, SHA256 dce1bb7a93bbba885c22e0c4ec91c3a58c7496e74884ee5678399dd05c83e760. This is an actual 327,680-byte reduction from the old compiler's 16,769,024-byte 88f4 image and leaves 335,872 bytes below the unchanged 16,777,216-byte cap. That component's entire 207-member archive, all 82 parts and all original processes are in ledger e53c0bdd4575a279e7040fefdc1f2bb5f17b0719.

The compiler's separate actual 17-process bootstrap and equal generation1/generation2 producer are in ledger 961456d5a9cb925662f612bf3d70cf47c3126fe1. Those original executions are not rerun to collect this CI preparation.

This delivery prepares a new formal execution identity. Its full aggregate stages have not yet executed locally or on GitHub at the time of delivery. The pending independent old/new machine equivalence proof and new application runs are separate obligations. This delivery grants no runtime/default qualification, no full SOURCE admission, and no complete PyTorch implementation claim. Root remains the only main/ref publisher.
