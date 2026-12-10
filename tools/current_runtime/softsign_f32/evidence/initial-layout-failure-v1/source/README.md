# Native F32 Softsign over the integrated 1027 runtime

This candidate adds command 3 / unary selector **65551** and first-order graph
operation **72** to the exact integrated 1027-function parent. It preserves the
SiLU, Softplus and LeakyReLU repairs in that parent. Six original functions change
at declared routing and ownership sites; six native function names are added.
The result contains 1033 functions and has a full byte inverse to the parent,
followed by the parent's independently checked original800 ancestry.

The native forward is `x / (abs(x) + 1)`. The backward follows the actual
PyTorch composite graph: with `d = abs(x) + 1`, it computes `dy / d` and
`(-dy) * ((x / d) / d) * sgn(x)`, then adds the contributions. It deliberately
preserves the F32 operation order and nonfinite behavior. The formulas execute
in HIA without Torch, Python, libm or a host arithmetic fallback.

The full 2376-case input matrix includes 1192 seeded backwards, 928 direct-leaf
cases, the existing 720 input/seed geometries under both gradient modes, signed
zeros, subnormals, infinities, signaling and quiet NaNs, cancellation around
unit inputs, large-magnitude reciprocal cancellation and overlapping views.
All logical values, full output and retained-gradient storage, metadata, input
immutability and terminal Owner state are checked against actual Torch.
Direct leaves remain direct leaves in both implementations.

Finite tolerance is frozen before native measurement at relative 2e-6 plus
absolute 2e-7. NaN class, infinity sign, zero classification and zero sign are
separate exact checks; tolerance cannot turn a zero/nonzero discrepancy into
success. NaN payload bitwise equality, other dtypes, higher-order AD and full
PyTorch declaration equivalence are outside this candidate's contract.

Source integrity controls, two actual cold builds, the strict numerical
matrix and lifecycle/resource results have separate outcomes. Read RESULTS.md
for executed evidence; the presence of these files grants no numerical PASS.
The original 1009 production candidate and its existing gates are unchanged.

Primary semantics are pinned to the official PyTorch wheel build commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`:
[Softsign](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/nn/functional.py),
[division backward](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/autograd/FunctionsManual.cpp),
and [absolute-value derivative](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/tools/autograd/derivatives.yaml).
