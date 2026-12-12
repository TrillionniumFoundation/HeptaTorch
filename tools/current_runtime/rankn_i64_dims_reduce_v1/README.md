# Native I64 dimension-list reductions

This layer adds opcode 152 for CPU, no-gradient, signed-I64 `sum`, `amin` and `amax` over dimension lists, with `keepdim`. It is implemented in HIA and compiled directly by the fixed native HIA toolchain. Python files compose and inspect source, drive the tools and observe execution; they do not calculate the runtime's tensor results.

## Implementation

The layer adds 13 functions to the complete unified1396 parent. Only the outer `command` dispatcher changes; all other 1,395 parent bodies remain byte-identical. The previous dispatcher is retained under an added name. Removing the added suffix and restoring the one dispatcher recovers the complete parent byte-for-byte.

Dimension selection is normalized once into a 64-bit mask. Duplicate axes, including a positive/negative alias for the same axis, are rejected before tensor allocation. The implementation allocates one result Tensor with its own Storage, Version and private geometry where needed. It initializes the result and accumulates directly into that result without intermediate reduction Tensors. This is not a claim of a single physical allocation.

Each input logical coordinate is translated through its actual checked rank-N strides and live storage capacity. The coordinate maps directly to a canonical C-order output position. Addition wraps modulo 2^64 and extrema compare signed I64 values. Empty sums use zero; extrema reject a selected zero-size dimension. Scalar outputs remain rank zero.

## Recorded validation at this increment

- Exact HIA dimension-list preflight: 9,674 cases, including 4,682 rejected inputs, plus 67 axis-bit boundary cases and four detected semantic mutations.
- Full candidate source admission: 1,409 functions, complete parent inverses, six altered-source variants rejected by both source checkers, all 27 original partition units admitted.
- Actual cold build: all 27 objects compiled afresh and linked by the unchanged compiler and linker. No object was reused. The maximum native stack path was 165,488 bytes under the unchanged 8 MiB stack budget.
- Complete candidate source: 4,594,947 bytes, SHA256 `5c43e415e0a83df16c35dadba1f205bb2417db9fdd47d5a9db3d1eda44d73642`.
- Native image: 5,963,776 bytes, SHA256 `18df12592d3f4cde6070f1bb2e1813fd58ec82fce6027ac5e5e50e3d0362cff7`.

The cold build did not execute the resulting image. Native numerical, ownership, protocol and resource qualifications for this new image remain separate gates. Earlier results on other runtime images do not transfer.

The independently frozen PyTorch reference has observed all 135,318 planned cases: 83,672 successful results and 51,646 rejections. That reference result alone does not establish HIA compatibility. Full API/schema, derivative and system-contract closure counts remain unchanged.

See [PROTOCOL.md](PROTOCOL.md), [source-contract.json](source-contract.json), and the recorded source/cold evidence.
