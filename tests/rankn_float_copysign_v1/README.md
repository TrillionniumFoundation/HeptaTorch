# Copysign1603 finite qualification

This directory tests rank-N CPU F32/F64 tensor/tensor `copysign`. The completed qualification binds source `3dd1877bddfb1f4d6b45ca06f2dd8a5b0e1e508643ffc8fc5d10a601ec4e7e23`, profile `54aa8b3b1fa7f57f5769b365bc1228e89d4def7b43ef1ac28cbba21f9aca5ea1`, and ELF `d3b05761790fc0cfea925da56b002f3f7e63109239f8b02ce94e7d9003689e27`.

## Completed evidence

| Check | Actual result |
|---|---|
| Complete parent inverse | 10 added functions, dispatcher replaced, 1,592 other parent functions unchanged |
| Two separate cold builds | 30 newly compiled objects each, 97 byte-identical files, 31 separate compiler/linker process observations |
| Fixed Torch reference | 1,030 tensor pairs/calls and 13,336 result elements |
| Native comparison | All 11 literal Torch metadata and physical/logical-byte fields agree |
| Matrix physical replay | All 5,215 frames and 5,150 whole Owner observations consumed, 65 native children |
| Invalid requests | 94 transactions, exact rollback and retained source witnesses |
| Retained views | 40 calls, independently live outputs, input-root lifetime and complete reclamation |
| Allocation failures | Six actual failures under a 24 MiB address-space limit, followed by six smaller same-process successes |
| Control physical replay | All 280 frames and 324 whole Owner observations consumed, four native children |

All successful executions have authoritative durable exit-0 receipts. Each native child records EOF and complete response consumption. Replay reopens original wire captures and whole Owner CAS blocks with independent wire/physical decoders. It shares semantic predicates with the native controller; it is not a second independent numerical oracle. The separately written integer sign-mask/OR oracle is independent of HIA's XOR/AND implementation.

The population covers ranks 0 through 64, scalars, broadcasting, same handles, zero strides, overlapping and non-contiguous views, output permutation/channels-last layouts, vector boundary/tail lengths, arbitrary words and single-bit patterns, and 32-by-32 special-word Cartesian pairs per dtype. Signed zeros, subnormals, infinities and signed/signaling NaN payloads are included. Eighteen huge-empty broadcast cases exercise zero dimensions with large prefix/suffix extents.

## Fixed reference provenance

The actual reference is Torch `2.15.0+cpu`, commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, wheel SHA `0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`. It ran in a genuinely independent Python installation with a separate lock. The unchanged original custodian's immutable-member and installed-mode rules check all 12,567 immutable files (751,277,549 bytes) against the fixed wheel. Complete SHA checks also cover every copied Python/support file. The installation has 20,966 copied ordinary files plus its private lock, unique inodes, single links and no bytecode. Pip-rewritten RECORD is verified as copied installation metadata.

`reference_environment.py` checked the complete installation before and after collection; the receipts were equal. The collector separately checks package core/wheel/source identities and its nonblocking lock, using one Torch thread and one interop thread. Exact reports and the environment binding are in `reports`. The full copied-file inventory remains at the recorded durable path.

## Reproduction

Use fresh output directories and the pinned compiler/linker and verified Torch installation. Non-Torch helpers use `python3 -I -S -B`; the fixed Torch interpreter uses `-I -B`.

1. Run `tools/current_runtime/rankn_float_copysign_v1/build.py --compiler COMPILER --linker LINKER --output BUILD` twice with separate fresh build directories. Omitting `--parent` reconstructs the entire ancestry. The unchanged original pair-reader predicates are exposed by `check_build.py`.
2. Run `reference_environment.py --prefix ORACLE --wheel WHEEL --copied-manifest MANIFEST --output ENV_BEFORE`.
3. Run `reference.py --wheel WHEEL --lock PRIVATE_LOCK --output REFERENCE` with the fixed Torch interpreter.
4. Run the environment checker again into ENV_AFTER and require equality. Bind both receipts to the actual reference report and observations SHA, as recorded here.
5. Run `native.py --binary BUILD/native/heptatorch --build-report BUILD/native/build.json --reference REFERENCE --output NATIVE_RUN`, without `--limit`.
6. Run `replay.py --execution NATIVE_RUN --build-report BUILD/native/build.json --reference REFERENCE --output NATIVE_REPLAY`.
7. Run `controls.py --binary BUILD/native/heptatorch --build-report BUILD/native/build.json --output CONTROLS`.
8. Run `controls.py --replay CONTROLS --build-report BUILD/native/build.json --output CONTROL_REPLAY`.

## Retained failures and limits

Reference attempt 1 completed 506 cases, then raised MemoryError because the inherited snapshot helper materialized huge Cartesian pools for an empty tensor. The new collector preserves its fields/address checks and skips those pools only when actual Torch numel is zero. The shared helper was not edited. Attempt 2 completed zero cases and correctly rejected an occupied public lock. Both failures and exact source identities remain in `reference-failure-history.json`. A complete private installation then supplied the successful new reference.

The first private-environment checker draft incorrectly compared raw ZIP modes and wheel RECORD to pip-installed metadata. The unchanged original custodian's immutable-member/installed-mode predicates corrected this new draft. Installed files and the old custodian were not changed. The failed draft remains at its recorded durable path. Two remote launch attempts had unknown historical outcomes and were formally fenced before new keys were used; neither counts as a successful build/test.

These results qualify the stated finite copysign matrix and controls on this new ELF. Parent-image runtime qualification is not inherited. The build profile retains `runtime_qualified: false`; mixed-dtype promotion, autograd, other devices/dtypes, unrelated operators and full PyTorch rewrite completion remain outside this claim.
