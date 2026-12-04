# Current800 composer recovery

Status: **SOURCE_RECONSTRUCTED_NOT_EXECUTED**.

This change reconstructs `compose_current800.py` after the original execution host became unavailable. The recovered Python file is newly authored. Its digest is `b49678d52b98782fe783af97e802bfd8cd406c30dbe88470c7022086368a3d08`. It has not been asserted to match the lost composer file. This commit has not executed this Python projector, compiled an aggregate, or run a native or PyTorch qualification.

The recovery starts from commit `da17cd0a8e28b4286039cfd3f150326326cdd5b9` and tree `81d753f9965fc5570b35749cb491907dff67b95e`. It adds an opt-in projector and this note. The canonical source, manifest, frozen assertions, and historical receipts are unchanged.

## Bound inputs and historical identities

| Input or observation | SHA-256 |
| --- | --- |
| Frozen775 source | `0b000b51288af20490162efd8e525b86359a32cdd6d2521df97ecd9cddbd7b43` |
| Canonical800 source | `aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c` |
| Original spatial predicate after normalizing its function name | `92a2a31f01692f7b95c6a50d931d7bd6175b2a54e8a14a7f70b521ab0e8d7957` |
| Recorded previous-host 836 source | `19974aca83f1b0bbdcc1983be56296199faacf5253bbdb2b745921b02bf46c17` |
| Recorded previous-host 836 ELF | `f420b1e83b85b76f3cbe54fef57aef11849ba06e0d2c742b6cd2def28fbb00f0` |

The two 836 identities are comparison targets from the previous execution record. They grant no qualification to this reconstruction. A later source projection reports whether its actual bytes equal the recorded source; a matching source still requires its own build and runtime evidence.

The third source input is an explicitly supplied spatial CPU candidate and mandatory SHA-256. Its original function definition order must remain intact. This permits separately bound axis wrappers while preserving the original spatial dispatcher by its complete normalized body digest.

## Composition

The 800 source has 20 changed base functions and 25 added functions. The projector verifies the complete input hashes and both exact inventories.

It copies these 16 noncompeting functions directly from 800, requiring their candidate counterparts still to equal frozen 775: linear, reduce_axis, softmax, layernorm, batchnorm_eval, matmul, index_select, gather, tensor_join, indexed_add, bind_alias, so_tensor_live, to_command, to_strided_view, f64_dtype_audit, and predicate_bits.

Two added 800 helpers, pool_point_forward and pool_no_grad_forward, must already be byte identical in the spatial candidate. The remaining 23 helpers are appended in 800 definition order. Spatial conv2d, pool2d, square/adjoint bodies, unsqueeze bodies, FMA functions, and all surrounding axis wrappers remain byte identical to the supplied candidate.

| Dispatch | Result |
| --- | --- |
| Signbit | Opcode 126 enters the original 800 predicate implementation through the spatial inner predicate. |
| Bias-first convolution | Both command selectors, first_opcode and pre_code, move 126 to 133. The generic response writer echoes the physical 133 request. |
| Spatial unsqueeze | Existing 129 selection and body remain unchanged. |
| Existing axis dispatch | Wrapper bodies and their prior selections remain unchanged. |
| Unknown controls | 134 and 135 are reserved for later native refusal tests; this source projection does not claim their runtime status. |

The entry change explicitly adds 126 to the candidate's existing predicate route. The inner change retains the spatial 129 branch and adds signbit to the original 120..124 predicate condition. The projector identifies the original spatial predicate by complete normalized bytes, so it does not replace an axis wrapper or infer its role from a function name.

The output check verifies every unchanged candidate body, all 16 copied functions, all 25 added 800 helper bodies, the exact appended order, and both changed bias-first selectors. An inverse removes only the 23 appended helpers and restores the exact edited bodies; the result must equal the complete candidate source byte for byte.

## Interface

`compose(base775, current800, candidate, candidate_sha256)` returns aggregate bytes and a source-only details dictionary. All three source arguments are bytes.

The command line accepts:

```text
python3 -I -S -B tools/current_runtime/unified_cpu/compose_current800.py \
  --base-source build/frozen 775.hepta \
  --current800-source tools/current_runtime/source/runtime.hepta \
  --candidate-source build/spatial-cpu/aggregate.hepta \
  --candidate-sha256 CANDIDATE_SHA256 \
  --output build/recovered-current800
```

The output directory must be new. It receives aggregate.hepta and projection.json. This tool does not partition, compile, alter the canonical manifest, or promote historical results.

## Static checks performed for this recovery

The complete 775 and 800 GitHub source bytes were independently SHA-256 checked in a JavaScript execution environment; both matched the pinned digests. The hash implementation first passed the empty-string and abc known vectors.

The same read-only analysis verified 775/800 function inventories, the 20/25 differences, the exact canonical entry and predicate signbit insertions, and the unique spatial entry/predicate anchors in the published overlay. Forward and inverse string checks restored both original spatial dispatchers and preserved the 129 branch. Published bias-first projector source contains the two distinct 126 selectors; the frozen 775 command contains neither 126 selector.

These are source and string checks. They are not Python syntax execution, an aggregate reconstruction, a native build, a numerical oracle comparison, an owner/AD qualification, the 800 complete 35 gate, or full PyTorch qualification. Actual execution remains required and must retain any original failed gates and packet-domain conflicts.
