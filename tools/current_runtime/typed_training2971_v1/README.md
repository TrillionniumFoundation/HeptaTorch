# Typed training2971: F64 partial backward in the unified native runtime

This profile adds the validated F64 matmul and unary-input implementation to
the existing public partial-backward command58 in the complete training2962
runtime. It retains all other 2,961 existing function bodies byte for byte.
The profile reconstructs and compiles the full HIA program, with the existing
native compiler and linker. Python runs source composition and the protocol
tests; it supplies no numerical implementation to the native executable.

## Runtime change

The original `f64_partial_matmul_ad_v1` donor replaces `partial_command` and
adds nine functions. The integrated version imports all ten complete function
bodies exactly. Its preserved original `partial_command` is identical to the
training2962 function after declaration renaming, so the complete original
runtime can be recovered byte for byte.

Command58 publishes the gradients produced before a saved-value or freed-graph
error and stops subsequent packet commands under its existing error envelope.
The traversal preserves ready-leaf priority and accumulated incoming gradients
in the tested unary, clone, and matmul DAGs. Command57 retains its existing
atomic rollback behavior. Their different error-state contracts are explicit.

The current F64 seed Version correction remains intact. All 25 other directly
called preexisting donor functions match the current implementation exactly.
The imported retained-gradient and root-seed copies operate on nonleaf nodes;
the integrated tests check their actual Version and storage identities.

## Exact source and build

| Item | Identity |
| --- | --- |
| Complete source | 9,709,380 bytes; 2,971 functions |
| Source SHA-256 | `e5678a0dce4cf6c7d7db67fc0b369532eab7b779233ff9f4208365e573a540fa` |
| Parent source SHA-256 | `4836bfe73403e3cbd3e46d7f0310d54a0ccf8853095d59b5b79a25421d329441` |
| Partial donor SHA-256 | `641993b6bb66c198814ef2cd96a6dccf76be2cf0ebff7339a82c89d6133dc786` |
| Native units | 56 |
| Manifest SHA-256 | `32ff93d3a011e6dee9499f8670225b3c5df0c2aa59d75993c04a476067db90cf` |
| Native ELF SHA-256 | `05a02d04d6893899056e81d5b8bd837b662512bac6caf7047cdd30129a8c8806` |

The composer first executes the frozen training2962 composer. That process
rejoins both complete existing source snapshots and executes the original
Half, typed-leaf, and F64 source successors. Its actual reconstructed
`donor2850/aggregate.hepta` then feeds the original partial-backward composer.
The final graft validates both complete source inverses, all function SSA and
block arities, the full native call graph, all direct call arities, and the
unchanged nine external native functions. Every source input is rehashed after
composition. No additional full source snapshot, external parent directory, or
saved executable is used to reconstruct this profile.

Run the complete source composer from the repository:

```sh
python3 -I -S -B tools/current_runtime/typed_training2971_v1/compose.py \
  --output /absolute/fresh/training2971-source
```

The unified builder selector is `typed_training2971`:

```sh
python3 -I -S -B tools/current_runtime/rankn_current/build.py \
  --profile typed_training2971 \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/generator-session-linker-image16 \
  --output /absolute/fresh/training2971-build
```

The build uses the `typed-training2971-v1` partition name and `hiatraining2971`
symbol prefix. Source-only admission and native-build success are recorded
separately from numerical qualification.

## Tests executed on this exact integrated image

All four groups below ran against the same source and ELF identities above.
The runners retain their original test logic and case bytes. Only the expected
source SHA-256, native SHA-256, and function-count identities were adapted;
complete inverse checks prove each original runner is recoverable.

| Group | Cases | Native frames | Complete Owner endpoints | Observed result |
| --- | ---: | ---: | ---: | --- |
| Command58 original unary/matmul graphs | 44 | 4,340 | 8,680 | Strict actual PyTorch comparison passed |
| Command58 errors, retry, shared fork, and ready-leaf ordering | 20 | 1,556 | 3,112 | Strict actual PyTorch comparison passed |
| Command57 unchanged atomic behavior | 44 | 4,288 | 8,576 | Original atomic contract passed |
| Packet boundaries and F32 fallback | 6 | 55 | 110 | All protocol controls passed |

The 64 command58 cases compare logical and physical storage bits, shapes,
strides, offsets, Version values, retained gradients, held gradient aliases,
error-side gradient effects, and complete native Owner lifetimes with actual
fixed PyTorch observations. Their reference runners validate all 11 original
oracle provenance conditions. The 44 command57 cases retain the original
distinction: 36 successful cases match actual PyTorch, while eight failures
exercise the explicit native atomic rollback contract. The new command58 tests
qualify matching partial gradient effects for the corresponding error cases.

These results qualify the recorded graph and protocol scopes. They do not
establish arbitrary transcendental-input bit equivalence, all dtype and rank
combinations, every view or alias topology, or a complete PyTorch rewrite.

## Unified build and F32 application

A second actual cold build through the registered entry reproduces all 174
source/native products of the direct cold build. Original source-profile
controls pass and all 28 previous registry entries remain unchanged.

The same executable also passes a fresh three-step F32 two-layer network with
three scalar backwards, six SGD updates, eighteen forward stages, 234 protocol
frames and 468 complete Owner endpoints. All observed Tensor fields, parameter
identities, held old gradients and physical bytes match actual pinned Torch.
The losses are 8, 3.082275390625 and 1.2521471977233887.

The complete qualification is reports/typed_training2971_v1/qualification.json.
A newly expanded numerical population separately exposes a one-ULP difference
in F64 tanh(0.5); that numerical correction is a following successor.
