# Native F64 Saved and retained-gradient corrections

This package preserves the exact previously tested F64 runtime as its parent. Its three corrections address the 47 failures observed by the original 105-case gate. The old result remains **58 passed / 47 failed**. The complete original raw replay reproduced all 105 outcomes, reading 14,488 protocol frames and 40,327 Owner snapshots.

## Corrections

The two modified original functions are `f64ad_backward` and `tensor_row_release`. Seven private functions and full old-body aliases preserve the complete original source inverse.

- A noAD F64 scalar used as the right parent of the new multiply path remains an owned private Tensor after its public handle is released. Eligibility requires the original complete scalar validator and incoming-edge census, plus a complete census proving that every incoming edge is the right operand of a valid F64 multiply node. The child's original validator handles both live and already-released Saved records. All other releases delegate to the entire original body.
- Repeated retained-gradient accumulation uses the existing complete `half_addsub_tensor(old_gradient, new_gradient)` path. The result layout therefore comes from the two actual gradient operands.
- The private F64 leaf accumulation path uses the already established right-addend NaN precedence. The public old accumulator remains unchanged. Only the new negation, square and scalar-multiply backward roots select this private path.

The implementation preserves existing seed and gradient-copy helpers, all Saved/version checks, complete original command handlers, graph collection and all unrelated old fallback bodies. It adds no public opcode or descriptor fields.

## Evidence and current scope

The actual strict source check regenerated the complete parent, restored it byte for byte by inverse, checked all native dependencies and read-only closures, preserved every complete public command body, and rejected five deliberately corrupted candidates. All 29 complete physical inputs were unchanged.

A fresh cold build completed with 54 compilation units and 55 compiler/linker processes. Every compiler and linker exit was zero, compiler stderr was empty, and no object was reused. The full source is 9,219,023 bytes with SHA256 `768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b`. The ELF is 10,633,216 bytes with SHA256 `ec5a2012b9e1ec453d536080d142e3176aaa627264d07eb0667fc25b4e6004f8`.

This is source and compilation evidence. The new fourteen-layer admission and the original full 105-case native/replay gate are separate pending checks. No numerical qualification is inherited from an ancestor, and the structural function count is not a public API coverage claim.

The correction remains scoped to the parent runtime's admitted F64 domain. It does not claim full PyTorch compatibility. All prior failures, reference data, numerical expectations, full Owner models, Saved semantics and original gate resource thresholds remain unchanged.
