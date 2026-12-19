# Build common3700 with corrected Adam parameter-update order

This successor changes the complete `owned_adam_element` and `owned_amsgrad_element4` parameter-update tails and preserves the other 3,698 function bodies. The complete source is 11,900,931 bytes with SHA256 `3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc`.

## Checkout entry points

Choose an entry point for fresh output directories:

| Make target | Executed dependency chain |
| --- | --- |
| `combined-core3700-adam-order-source` | Original common3700 source chain, then the complete new two-tail source producer |
| `combined-core3700-adam-order-verify` | Source target, then the complete physical native-source verifier |
| `combined-core3700-adam-order-runtime` | Verification target, then the original resource-observed paired native build |

For a complete new build, run:

```sh
make -j4 combined-core3700-adam-order-runtime \
  UNIFIED_COMPILER=/absolute/path/to/stack-module-compiler \
  UNIFIED_LINKER=/absolute/path/to/stack-linker-session
```

The native builder independently reconstructs its own complete source tree before compilation. All existing Make recipes and the default `all` target remain unchanged.

| Setting | Default |
| --- | --- |
| `COMBINED_CORE3700_ADAM_ORDER_SOURCE_OUTPUT` | `build/combined-core3700-adam-order-source` |
| `COMBINED_CORE3700_ADAM_ORDER_NATIVE_OUTPUT` | `build/combined-core3700-adam-order-native` |
| `COMBINED_CORE3700_ADAM_ORDER_BUILDER` | The frozen builder inside `tools/current_runtime/combined_core3692_v6/native-package/source-package/basis-core3692/basis-core3675/basis-core3670/frozen-builder` |

Compiler/linker settings retain the existing `UNIFIED_COMPILER` and `UNIFIED_LINKER` defaults. Ancestor output variables retain the meanings in [the common3700 guide](building-common3700.md).

## Reuse a completed source tree

Outputs are create-only. After the source target has completed, select that existing source explicitly for a new native output:

```sh
make -o combined-core3700-adam-order-source \
  combined-core3700-adam-order-runtime \
  COMBINED_CORE3700_ADAM_ORDER_NATIVE_OUTPUT=build/adam-order-native-second \
  UNIFIED_COMPILER=/absolute/path/to/stack-module-compiler \
  UNIFIED_LINKER=/absolute/path/to/stack-linker-session
```

This still runs the complete physical verifier before the native resource driver. It re-reads the source, inherited packages, whole-source inverses and modes. Keep the ancestor output variables consistent with the existing source tree. To run only that verification, use the same `-o` selection with `combined-core3700-adam-order-verify`.

## Fixed tools and complete checks

The [native tool lock](../tools/current_runtime/combined_core3700_adam_order_v1/native-package/native-builder-lock.json) requires:

| Tool | Bytes | SHA256 |
| --- | ---: | --- |
| Stack module compiler | 729,088 | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Stack session linker | 450,560 | `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68` |

All eight builder inputs are fixed in the same lock; the Make default points to checked-in copies with those exact bytes. The supervisor is the unchanged 9,586-byte `native-basis-process.py` in the new native package.

The source producer closes populations of 5 focused, 16 common-native, 364 basis-native, 12 Adam, 25 MSE and 9 patch files, all at mode 0644. The native verifier also executes the complete inherited 22-file Adam native gate. Both whole parameter-tail inverses, all seventeen direct ancestor inverses, four original patch rejection controls and five new source rejection controls remain required.

The actual source has 32 units and 32,357 external call sites under the original 32,768 limit. The SSA ceiling remains 2,047, with at most 16 block arguments. Both controller adaptations recover their complete original files through nine and six explicit edits. The native route retains the original 1,200-second phases, 3,600-second resource profile, complete process streams, cleanup checks and full paired-product inventories.

## Evidence and numerical qualification

The [actual source phase](../tools/current_runtime/combined_core3700_adam_order_v1/evidence/actual-H-source-v2/publication-manifest.json) passed with the source identity above. The native package adds a complete physical preflight with sixteen build-source inverses, eight proof rejection controls and two directory/mode controls.

The Make integration check expands the complete 20-command dependency graph, matches every new argument against the three actual CLI help outputs, and checks quoted paths and existing-source reuse. This check performs no source or native build.

The original Adam16 baseline retains 72 F32 differences on the separate 3695 image. The corrected source proceeds through its own paired build and unchanged original16 strict comparison. MSE192 and same-parent63 passes in [the common3700 guide](building-common3700.md) remain bound to the earlier `020fe49a...` image. The [full acceptance ledger](../compatibility/full-acceptance.json), original fourteen-field lifetime gate and complete original35 matrix retain their own requirements.
