# Integrated R53 compatibility source

This source-only composer starts from a complete, explicitly pinned gradient-state candidate. It adds the native F32 multi-axis sum and descriptor-page cursor changes, then composes the published SGD, Adam and canonical Adam client transforms. Tensor and optimizer arithmetic remains in HIA.

## Input and output

Use Python 3.12 or newer with unoptimized `-I -S -B`. The gradient directory must contain `candidate/` with exactly the original 82 + 14 + 14 file names and its complete `STATIC_SOURCE_INDEX.json`. Supply the SHA256 of that exact index explicitly.

```sh
python3 -I -S -B tools/current_runtime/integrated_compat_r53_v1/apply.py \
  --gradient-source /abs/gradient-state/source \
  --gradient-index-sha256 <complete-index-sha256> \
  --output /abs/integrated-source
```

The output must be fresh and outside the repository and input assembly. The resulting complete source is under `candidate/source82`, `candidate/client14` and `candidate/canonical-client14`.

`COMPONENT_PINS.json` binds all fourteen imported code, recipe and guard files. The original R51 archive and index are separately pinned. The composer verifies all 110 gradient input files before composition and reads every input, output, component and index again after validation.

## Exact composition

Relative to the gradient candidate, exactly three existing HIA functions change: `softmin_protocol_previous_command`, `f32_multiaxis_reduce_nograd_r46_v1` and `native_f32_graph_external_owner_r46_v1`. No function is added. All other complete function bodies, function ABIs, and all 64 module import/export sets remain unchanged.

The cursor recipe first performs two reversible R51 bridges: the existing descriptor address calculation is inlined, and the non-lease branch advances its index directly into the loop. These two steps must reach the complete original combined47 cursor preimage. The original twelve cursor edits then reach its exact published endpoint. Every intermediate hash is checked again while reversing all fourteen steps back to the complete R51 function.

The sum client transform changes only each `_tensor.py` `_reduce` body; an AST comparison preserves every other node. The two optimizer modules must still have their exact R51 bytes. The composer invokes the original SGD and Adam pure transforms and the canonical Adam constructor without changing native optimizer arithmetic.

Exactly eight physical files change: the aggregate, manifest, unit 22, unit 27, both tensor modules and both optimizer modules. A complete inverse recovers all 110 input files byte for byte.

## Required source checks

The unchanged original builder verifies the complete aggregate and all 64 source units with all fourteen original limits. The original native SSA checker and its independent declaration inventory scan every aggregate and unit function with the fixed highest-slot limit of 2047. The original declaration uniqueness scanner independently checks every complete function.

The output records are `SOURCE_INDEX.json`, `REPORT.json`, `CUSTODY.json`, `PAGE_CURSOR_PROOF.json`, `NATIVE_SSA.json.gz` and `DECLARATIONS.json.gz`. The compressed files retain the complete per-function checks; their decompressed bytes are read back before success is recorded.

A successful entry reports `PASS_INTEGRATED_SOURCE_ONLY`. It retains no predecessor ELF/object expectation and does not execute a compiler or native runtime. `actual_cold` and `actual_native` remain null. A subsequent cold build must use the unchanged restored builder and original compiler/linker, include all 64 compiler children plus the linker, and stay within the existing image and stack limits. The existing sum, frozen gradient/setter, optimizer and page-cursor suites must then run against that same integrated ELF before publishing a runtime package.

## Recorded source and cold build

The recorded input is gradient source-v6, whose complete source index has SHA256 `7cb457eeafd229c950085a83b7a9ce2380f5ad56433f58a8fd57e070db0afedd`. The integrated 110-file index has SHA256 `d8abaf4192fabfabc9da50497ca83111da6ab50c42678039264acc643f303e8b`, and its aggregate has SHA256 `952a9ba3a9dfb5c38e07acc295d0ffb3a5dc0ae4fcee1749dc3ad0603c1db3b6`.

The complete source checks passed for 4,458 functions, 44,336 blocks and 211,617 instructions across 64 units. The maximum SSA slot remains 2047; all 110 inverse comparisons and all 14 page-cursor forward/reverse steps passed.

A fresh build from those exact sources completed all 64 compiler processes and the linker with exit code zero, complete stdout/stderr and no stderr bytes or reused objects. It took 100.568 seconds. The ELF is 16,769,024 bytes with SHA256 `f2b4a1a55586f9ea7cc0a5714e7457cf871da9f6f3139ba05f71b5d7034c6ad7`; it leaves 8,192 bytes under the unchanged image limit. The static required stack is 464,624 bytes, including the original 4,096-byte reserve. All 110 source inputs were read back after the build.

`evidence/BUILD_EVIDENCE.json` records the identities and totals. `evidence/SOURCE_AND_COLD.tar.xz` contains the complete source, custody, page-cursor, SSA and declaration records, plus the cold-build receipt, stdout/stderr and original 65-process build record. Every member is bound by `ARCHIVE_INDEX.json` and read back against its original bytes. The archive excludes rebuildable native binaries and object files.

This evidence establishes source checks and cold-build success. It does not inherit runtime qualification from any component. The separate `tests/integrated_compat_r53_v1` qualification runner checks the combined suites against this same ELF; its result is recorded separately.
