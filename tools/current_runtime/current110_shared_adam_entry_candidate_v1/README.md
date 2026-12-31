# Shared Adam 65 / 66 / 67 entry candidate

This isolated HIA candidate replaces three cloned public entry bodies with three fixed-mode wrappers and one complete shared implementation. Each original public four-buffer signature is retained. Modes 0, 1, and 2 select the original frame validator and optimizer callees for the corresponding original entry. Every other operation and every original control-flow edge is preserved after partial evaluation.

## Actual completed checks

The complete 112-file package passed the unchanged original source checker in 3.057558942 seconds: 4,483 runtime functions, 44,403 blocks, 210,033 instructions, and 64 units. The unit28 function/import limit remains exactly 256: 96 definitions plus 160 imports. Blocks change from 1,413 to 1,322 and instructions from 6,647 to 6,117. All 14 original limits are unchanged.

The independent symbolic checker actually passed in 2.445535081 seconds. For each of the three literal modes it checks all 52 original blocks, including every dynamic branch, loop edge, call, and return. Mode values must remain the same typed constant on every original CFG edge. Only new pure constant/equality operations and mode-only administrative edges are eliminated. The resulting ordered operations and edges match the original, and rendering with the original SSA names reproduces every byte of each complete original function. The complete 156-block relation is retained in `proof/COMPLETE_MODE_BLOCK_RELATIONS.json`.

This proof enumerates the three new literal modes, not runtime inputs. Original input values, all buffer lengths and aliasing patterns, callee returns, traps, and state effects remain unrestricted. Calls to unchanged original callees are opaque ordered operations in the proof. The shared helper is exported because the unchanged source checker requires every core definition to be exported; the complete current source contains exactly the three fixed-mode wrapper callers. No claim is made about an earlier contract for arbitrary calls to this newly introduced helper.

## Keeping the original 256-signature bound

The original unit28 contains 95 definitions and 161 imports, all of which are used. Adding a helper without another change would exceed 256. Two calls to `so_data_base` in `so_state_migrate` are therefore replaced with that exact original one-block body: const 552, wrapping u64 multiply, const 144, and wrapping u64 addition. The original global `so_data_base` definition and public ABI remain byte-identical. Only its now-unused unit28 import declaration is removed.

The full pure callee, both exact inline sites, and an exact whole-caller inverse are retained. These four wrap operations introduce no reads, writes, or checked arithmetic. The all-domain arithmetic relation and the shared-entry relation are checked separately. Ten actual source/control mutants were rejected, including wrong fixed modes, wrong callees, a removed ordered effect, and changed arithmetic constants.

The whole runtime and unit28 reverse exactly to the original bodies. Apart from the three wrappers and the two pure inline sites in migration, all 4,478 other original function bodies remain byte-identical. The complete candidate source can be reconstructed from the fixed original 112-file source capsule and `DERIVE_SHARED_ENTRY.v2.py`.

## Native status and offline boundary

No native compiler process has been started for this candidate. The controller was frozen to Git first. The executor then failed while writing `NATIVE_ONE_UNIT.py`, before the subsequent exec call was dispatched. `OFFLINE_BOUNDARY.json` records that exact boundary. There is no new unit28 object, measured machine-code saving, linked image, stack qualification, original3043 result, or runtime qualification in this delivery.

The prepared `NATIVE_ONE_UNIT.v2.py` will run exactly one original compiler process, inspect the new unit28 and the unchanged original 63 objects with the fixed original inspector, and check every complete stack path against the original limits. It does not run a linker or application. Its explicit frozen-report path arguments allow an exactly restored source package to be bound to the retained source/proof reports while newly emitted restoration reports remain separate. Those changes preserve every strict digest comparison and every original limit; the complete controller inverse is included.

## Reusing the completed work

The fixed original source capsule is at `tools/current_runtime/current110_scalar_result_physical_u8_bulk_io_v1/source-capsule/`. The complete original failed-build recovery controls and exact64 object provenance are already published under `tools/current_runtime/current110_scalar_result_physical_u8_bulk_io_v1/fresh65-link-diagnosis-v1/`. That diagnosis's `ALL99_FIXED_INPUTS.json` contains every source and native transport identity needed to recover the base.

Restore the original112 source with the unchanged `RESTORE_SOURCE.py`, then derive the candidate into a fresh directory:

```
python DERIVE_SHARED_ENTRY.v2.py --parent-package BASE_PACKAGE --original-model CHECK_COMPLETE_ORIGINAL_HEADER.py --output NEW_DERIVED_DIRECTORY
```

Compare every restored body with the fixed 112-file table in `SOURCE_REPORT.json`. The retained source report remains evidence of the original completed check; the new derivation report has its own timing. Do not replace one report's measured timing or physical history with another.

When the executor is available, the prepared one-unit diagnostic can be called with the explicit original reports:

```
python NATIVE_ONE_UNIT.v2.py --derived NEW_DERIVED_DIRECTORY --proof RETAINED_PROOF_DIRECTORY --frozen-source-report RETAINED_SOURCE_REPORT.json --frozen-proof-report RETAINED_PROOF_REPORT.json --recovery RESTORED_ORIGINAL64_ROOT --output NEW_NATIVE_DIAGNOSTIC_DIRECTORY
```

The recovery root supplies `ORIGINAL_FAILED_BUILD.json`, `recovered/objects/`, the original source under `restored-combined-source/package/`, and the exact original compiler under `tools/stack-module-compiler`. Its bytes are retained in the published u8 native capsule. The prepared controller checks the compiler's full original identity before execution.

The original derivation controller's byte-string signature comparison error is preserved as a separate failure. Version2 corrects that host comparison and removes one unused local assignment; generated HIA transformations and limits are unchanged. All bodies, proofs, reports, controllers, and failures are immutable Git blobs. No branch or ref was updated by this agent.
