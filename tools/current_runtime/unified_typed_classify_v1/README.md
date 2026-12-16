# Unified typed classification: common2678

This package composes protocol **60027** into the complete common2671 runtime. The production change adds the six typed-classification functions and the retained command alias from the fixed 2560-function donor. Only the public command wrapper changes; all other 2,670 parent function bodies remain identical.

The exact source and the first complete cold build are:

| Artifact | Bytes / count | SHA-256 |
| --- | ---: | --- |
| common2671 parent source | 8,816,134 / 2,671 functions | `86b3f0c46811e6d310c669276334eb8c5b7090202ab9bef7e44a59cadb46fdc8` |
| standalone donor source | 7,932,635 / 2,560 functions | `ef7434d951eb45054b0d783d2f9444ceabd6a1c9d071784198f49deac3ddf96f` |
| common2678 source | 8,833,448 / 2,678 functions | `828bf589d544ed5a8480402de209ae98d34ff333e16f17682457a84787fb15b7` |
| common2678 ELF | 10,256,384 | `738b48ed5b68539c019540e8bdf890e65c6121ff54389c4c99309d4c014f3c23` |

The observed cold build compiled **51 fresh units**, ran all **52 compiler/linker processes**, and recorded **59 complete portable inputs**. Numerical qualification is a separate, freshly executed gate in [`tests/unified_typed_classify_v1`](../../../tests/unified_typed_classify_v1/README.md).

## Operation and layout contract

The eight-word request is `[60027, 1, action, input_handle, 0, 0, 0, 0]`. Actions 1, 2 and 3 are literal `torch.isnan`, `torch.isinf` and `torch.isfinite`. Supported dtype tags are F32=0, Bool=1, I64=2, F64=4, F16=5 and BF16=6, at ranks 0–64. Every successful call allocates a fresh canonical Bool result with no gradient edge. It preserves the input's storage, version, flags and existing graph.

Integral classification uses the actual per-operation layout contract: Bool/I64 `isnan` uses the unary TensorIterator layout; their `isinf` and `isfinite` use clone Preserve layout. The latter is significant for empty tensors and singleton dimensions with unusual strides. The four floating paths call the existing value helpers and the fixed isfinite layout wrappers. No input dtype conversion or host numerical implementation is introduced.

The fixed actual reference contains 731 inputs and 2,193 calls: 638 noAD arrangements, including 376 Bool/I64 and 262 floating arrangements, plus 93 existing F32 graph arrangements. It covers all 256 raw Bool bytes, all 65,536 F16 and BF16 words, zero-dimensional and empty tensors, ranks through 64, dense permutations, gaps, overlap, zero strides and existing F32 graph inputs. Qualification of common-runtime F64 autograd inputs is outside this population.

## Complete composition proofs

`compose.py` reconstructs the complete standalone donor through its original producer and proves the full 2553-parent inverse. It verifies all seven donor function bodies before composing them onto common2671, then restores every byte of that complete common parent.

`source-lock.json` fixes all 297 inherited donor dependencies. Six common-runtime changes are restored only through aliases already declared by the previous common composer; the other inherited bodies remain exact. The complete actual classification dependency closure contains 323 functions and is pinned independently. All projected readonly roots and complete 60025/60026 bodies remain unchanged.

`routes.py` derives the complete prior u64 route partition and adds one dispatcher, taking the router count from 18 to 19. Existing 60010–60026 routes and every other u64 fallback remain unchanged. Complete source corruption probes and the pinned HIA syntax checker are part of source admission.

`build.py` reversibly specializes the entire common2671 build wrapper and its original portable build driver. Compiler, linker, partition, stack ABI, process, EOF and input-custody predicates are retained.

## Build

From the repository root, with a fresh output directory:

```sh
HEPTA_WORKSPACE=/workspace/scratch/d5c0a953b5f8
python -I -S -B tools/current_runtime/unified_typed_classify_v1/build.py \
  --parent "$HEPTA_WORKSPACE/common2671-source-v1/aggregate.hepta" \
  --donor-parent "$HEPTA_WORKSPACE/logical-not60026-source-v2/aggregate.hepta" \
  --output "$HEPTA_WORKSPACE/common2678-build-new" \
  --compiler "$HEPTA_WORKSPACE/toolchain/hepta-stack-budget/native/stack-module-compiler" \
  --linker-image16 "$HEPTA_WORKSPACE/linker16/generator-session-linker-image16"
```

`--source-only` uses the same full source admission and writes the aggregate without compiling. The completed local source-only build is `common2678-build-source-v1`; the completed cold build is `common2678-build-v1`. Both contain the exact common2678 source above. No standalone 2560 native build is required or credited.

## Preserved open issue

The inherited common2671 retained-view test returned status 7 for its third case, a rank-6 transposed F32 leaf passed to protocol60025 action1. This package preserves that source and failure. The separate retained-leaf-layout successor addresses the issue; neither source inversion nor the new classification gate transfers a passing result to that unclosed inherited case.
