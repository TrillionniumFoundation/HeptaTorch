# Typed view-own retained gradients: exact 2743 successor candidate

This package adds actual HIA source for dtype 5/6, rank 5..64 direct
contiguous leaf -> strided view -> retained clone chains. The new behavior is
retain_grad on the view itself. Existing 2743 normal 48/96, earlier cold builds,
and all earlier numerical passes do not qualify this new candidate.

The emitter replaces four complete original functions, appends their complete
renamed bodies and one new view-capture helper: 2743 -> 2748 functions.
The entire 9,070,666-byte parent must reverse exactly. All 2,739 other original
functions, the original typed view VJP and leaf scatter, clone traversal,
arithmetic, getter/clear and release bodies remain byte-identical.

The view validator retains its full header, pointer/generation, base,
storage/version, saved-version and incoming-edge checks. Its former mandatory
zero gradient-binding words now use the complete existing typed binding
validator plus coherent retained-bit/Tensor-row checks. The new capture uses
the complete existing typed clone capture with typed-view admission and a
public-count liveness guard. Its inherited allocation uses the view's logical
shape and contiguous gradient storage; old bound gradients are replaced and
released using the original held-gradient machinery.

The public-count guard is a source candidate for the observable lifetime of a
released public view, based on the weak TensorImpl hook in the fixed upstream
source. Public wrapper lifetime, native private autograd descriptors, held
gradients and final cleanup must be checked with a new real Torch reference.
No private-descriptor equivalence or numerical/lifetime qualification is
claimed by this source package.

Full static inspection found no basis to change the existing clone layout:
rankn_i64_default_dense admits dense stride permutations, and preserve-format
allocation either copies source strides or derives a dense permutation.
All three whole layout helpers are fixed inputs and must match the exact
current HIA before emission. The fixed upstream empty_like logic also preserves
a dense permutation for non-dense input; this package does not replace it with
a blanket row-major rule.

Fixed reference source: PyTorch build commit
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e:
- https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/autograd/variable.cpp
- https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TensorFactories.cpp

Run composition with python3 -I -S -B compose.py --parent EXACT_PARENT --output
FRESH_DIRECTORY. Real paired native cold builds and new normal API numerical,
Owner, accumulation/clear and release tests remain required. This candidate
is an isolated increment; a later explicit merge must preserve the complete
common predecessor and all other independently added functionality.

The first actual source compose exited 1 on an overly broad new readonly check.
A complete before/after path diagnostic found only the inherited F32 fallback's
retained_row -> terror path; the new typed view admission had no mutation.
This explicit v2 preserves the first source and failure. It verifies every new
selected typed branch read-only and requires all complete fallback mutating
paths to normalize exactly to the predecessor. The HIA emitter and emitted
Tensor math are unchanged; this is a source checker correction.
