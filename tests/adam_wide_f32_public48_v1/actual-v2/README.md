# HTOPT066: binary64 Adam options with F32 and F64 parameters

This document records the completed bounded qualification of the reconstructed 3802-function candidate. It is additive to HTOPT065. It does not claim full PyTorch compatibility, original 14-field or 35-case gate completion, or compatibility across all platforms and numeric inputs.

## Exact candidate identity

- Complete source: 12,314,385 bytes, SHA-256 `056985dd75734f12732987b90566c7fb8db2381f30de54e4581847da57467ec9`.
- Projected source: 11,199,153 bytes, SHA-256 `78f027ef393d00b94931ce559d2b226527ec7e1f5c5806e6648ea2b806564a7c`.
- Native image: 13,111,296 bytes, SHA-256 `cb8d7e19620e6dad206a60c5d87ced8a65b6cc66add1632d8f210c4909377211`.
- Both native builds executed the original portable compiler and linker under their original limits. All 66 complete products and modes were identical. See `build-v2/paired.json` and both complete build directories.

The 3786-function parent is reproduced by the inverse in `source-v2/derivation.json`. Of its functions, 3,784 are byte unchanged; the entry and frame validator are wrapped and 16 functions are added. The old pre-reset candidate and review archive are not restored by these new results; see `RECOVERY.md`.

## Fixed Torch public 48 comparison

The independently collected oracle is Torch 2.15.0+cpu at commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2 and one thread. The source bundle retains the complete original 33-file reference and nested 20-file gate, original 11 provenance predicates, original custody coverage of 17,467 private and 12,567 official files, original lock, 1,200-second child and 3,600-second outer limits.

The 48 cases cover Adam and AdamW, AMSGrad off/on, minimize/maximize, F32 lengths 3/15/16/17, a mixed F32/F64 group profile, and coefficients near one that differ from their F32 rounding. Each case includes eight cycles, lazy state, multiple groups, gradient replacement, zeroing, absence, group addition, reuse, parameter dtype transitions and public release. The frozen exact checks were retained.

The actual comparison in `exact48-v1/report.json` passed:

- 48 cases, 384 cycles, 9,312 snapshots and 111,744 public tensor field checks.
- All 37,536 saved request and response frames replayed.
- 51,088 F32 words and 1,224 F64 words compared with zero differences.
- Three negative controls rejected changed request magic, changed reported tensor bytes and a changed response ledger.
- Pure replay attempted zero processes and zero Torch imports.

The complete original oracle output, before and after custody, source gates, launches, failures and terminal evidence were read back from H and reconstructed with all bytes and modes checked: `H-reference-complete-v2`. These copies do not claim the H originals' inode identities. The numerical trace is 7,126,759 bytes, SHA-256 `c2884ab8380dc1fb0030d2fa972c0b93b6703dfd88768f2e910a936be317ac6b`.

## Legacy regression results

The three original frozen checkers changed only four source/image pin literals each. Their full originals and complete inverse records are retained. They passed frozen 9,748-frame byte replay, 256 constructor configurations, and 172 interface cases. See `legacy-regression-run-v1`.

The original HTOPT065 wide8 observer, protocol, plan, reader and exact checker were also executed against the new image, with source/image admission bindings updated. The results passed 8 cases, 64 cycles, 1,552 snapshots, 18,624 fields and 6,252 frames: 3,176 F64 words and 256 F32 words had zero differences. See `legacy65-wide8-exact-v1/report.json`.

## Retained failures

The first H reference launch failed before sampling because it supplied an environment configuration copy rather than the original physical generation3 configuration. The unchanged custody gate rejected it. The fresh v2 launch changed only that argument and output/job identity and succeeded.

The first public48 preparation script failed before native execution because a redundant textual replacement searched for an expression already changed by the earlier replacement. The full original and partial output are retained. The v2 preparer removes only that redundant replacement and retains the 9,312 × 12 assertion.

## Replay commands

The complete workbench is sealed at its actual absolute root. Its native reports retain absolute admission paths. Restore to that root when reusing those reports without modification.

```sh
python3 -I -S -B /run/heptatorch-scalar66-f32-wide-recovery-v2/public48-v2/compare_component.py --native /run/heptatorch-scalar66-f32-wide-recovery-v2/native48-actual-v1 --reference /run/heptatorch-scalar66-f32-wide-recovery-v2/H-reference-complete-v2/originals/actual-reference-v2/actual-provenance/adam-wide-f32-report.json --output /run/heptatorch-scalar66-exact48-replay-fresh
python3 -I -S -B /run/heptatorch-scalar66-f32-wide-recovery-v2/public48-v2/run_native.py --root /run/heptatorch-scalar66-f32-wide-recovery-v2 --output /run/heptatorch-scalar66-native48-replay-fresh
```

A fresh native replay uses the first image after admitting all products from both builds. A fresh source build additionally needs the unchanged root restored-base package and compiler/linker whose complete pins are in `build-v2/paired.json` and which root has already published; `build_candidate.py` accepts explicit source, base and fresh output directories.

## Qualification limits

The new request is HTOPT066, version 1. Its header orders count, total size and version. Opcodes 71, 72 and 79 use this magic; other commands retain HTORCH03. Five options use binary64 encoding; flag order remains AMSGrad, maximize, reserved. HTOPT065 remains separately observable.

The covered native tensor inventory has 12 exact fields. The omitted `is_view` and `storage_hex` fields are not qualified here. The original 14-field and 35-case gates remain HOLD. Four known platform pow differences remain open. Other dtypes, device backends, strides/layouts, optimizer modes and numeric domains require their own actual references and checks. The exact 48-case result does not grant those results.

