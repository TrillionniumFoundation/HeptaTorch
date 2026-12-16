# Rank-N logical binary operations

This isolated HIA source extension adds `logical_and`, `logical_or` and `logical_xor` at opcode **60024**. It preserves the entire qualified 2537-function parent through an exact inverse. Source-only composition and the pinned HIA parser have passed; a cold native build and the complete native numerical/Owner gate are still pending.

## Protocol and intended domain

```text
[60024, 1, action, left_tensor, right_tensor, 0, 0, 0]
```

| Action | Operation |
| --- | --- |
| 1 | `torch.logical_and` |
| 2 | `torch.logical_or` |
| 3 | `torch.logical_xor` |

The inputs are Tensor handles of the existing six dtypes: F32 (0), Bool (1), I64 (2), F64 (4), F16 (5) and BF16 (6), ranks 0–64. The existing broadcast and rank-zero Tensor type-promotion rules apply. Each result is an independent Bool tensor without an autograd edge. Existing admitted F32 differentiable inputs retain their original flags and graph ownership. This protocol does not add Python scalar overloads, an `out=` destination or in-place logical operations.

The complete previous 60023 dispatcher is retained as `rankn_logical_binary_previous_command`. Every prior comparison, minimum/maximum and other command keeps its original body. Only the new command accepts actions 1–3; its version, reserved-word and handle checks preserve the existing admission order.

## Actual fixed-Torch observations

The exploratory producer executed **916 fixtures, 2748 original logical queries and 5496 diagnostic logical queries**, for 8244 actual operator calls. It used Torch `2.15.0+cpu`, git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2 and one intra-op/inter-op thread. The full original process exited 0 with complete stdout/stderr EOF and empty stderr; captured source and loaded-library identities were unchanged.

The inputs cover all 36 ordered dtype pairs and rank-zero categories; every raw Bool byte with vector/tail lengths through 257 and dense/stride-2/gapped layouts; all 65,536 raw Bool pairs in three layouts; NaN, signed zero and conversion boundaries; mixed broadcast geometry; and 93 existing F32 leaf/view/clone input cases.

All 2748 original results were Bool/noAD with physical bytes 0 or 1. Their complete output snapshots matched actual calls after both inputs were converted to the actual `torch.result_type`. **72 queries differed from separately converting the original inputs directly to Bool.** For example, an F32 rank-zero minimum subnormal becomes zero when promoted with a dimensioned F16 tensor; taking its truth value before that conversion gives a different answer. Common-dtype conversion must therefore precede truth evaluation.

The complete observations SHA256 is `f917cc26cf21ea96749c39d7d251c496e6003d8a8682b96bc17a119470d7c11a`. These are exploratory actual-reference observations, not native execution or transferred runtime qualification.

## Native implementation

The module reuses the exact qualified 2537 admission, typed-copy, type-promotion and two-input layout paths. Five complete native body specializations preserve all original allocation, broadcast, input lookup, publication, release and rollback statements through byte-for-byte inverses.

The one new value function evaluates `ne(word, 0)` through the original six-dtype comparison kernel for each already converted operand. The original I64 bitwise combiner then combines these canonical 0/1 values with AND, OR or XOR. This retains noncanonical Bool normalization and the established NaN/positive-zero/negative-zero truth behavior. No host or Torch calculation occurs in the HIA implementation.

Six implementation functions plus one retained dispatcher alias produce **2544 functions**, adding 16,508 source bytes. All other 2536 parent function bodies remain unchanged. The source lock pins 39 complete inherited bodies and the original native emitter. The composer and native builder also retain complete byte-level inverses to their frozen 60023 counterparts.

| Artifact | SHA256 |
| --- | --- |
| Complete fixed 2537 parent | `a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a` |
| Complete source-only 2544 aggregate, 7,899,749 bytes | `7d753bcc23893c884c6a1ffc38a533808037e7b8ec74ba2e854dcb502087f97e` |
| Pinned HIA diagnostic parser | `e37095496bf159ad573a31214d4d73e916648b4f0664edb541014f54681fbc03` |

The actual parser accepted all eight new/replaced functions with exact callee-signature stubs. Those stubs validate assembly structure and signatures; they are never linked as an implementation and do not establish numerical behavior.

## Reproduce source composition

```sh
python -I -S -B tools/current_runtime/rankn_logical_binary_v1/build.py \
  --source-only \
  --parent /absolute/path/to/extensions2537/native/runtime.hepta \
  --output /absolute/path/to/fresh-logical-source
```

The local source-only proof is `/tmp/HeptaTorch-logical-binary2544-source-v1`; the separate parser proof is `/tmp/HeptaTorch-logical-binary2544-parser-v1`. `compose.py` restores the exact complete parent through `inverse()`. A future native build uses the same fixed stack module compiler and image16 linker as the 2537 parent, without object reuse. Native qualification remains pending until that actual image executes its own full differential gate.

## Primary semantic sources

- [Binary operators](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/BinaryOps.cpp): logical operators enter the comparison iterator path.
- [CPU logical kernels](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/BinaryOpsKernel.cpp): Bool-result scalar kernels operate on the common input dtype.
- [TensorIterator](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/TensorIterator.cpp) and [type properties](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TypeProperties.cpp): type-category promotion, input conversion and iterator geometry.

The preserved upstream files match their actual Git blob identities. This CPU extension does not claim additional dtypes, CUDA support or a complete PyTorch rewrite.
