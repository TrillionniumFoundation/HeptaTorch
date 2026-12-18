# Native F32 rank-N nonleaf unary graphs

This source producer extends the exact 3335-function parent (10,930,800 bytes,
SHA-256 `07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad`)
with thirteen functions and twelve complete function replacements. It targets
F32 rank 5 through 64 matmul-to-sigmoid/tanh and sigmoid/tanh-to-matmul graphs,
both ordinary transaction backward57 and node-committing backward58.

The emitted image performs every numerical operation. F32 forward, VJP, seed,
private sums, copies and tensor stores use F32 words and four-byte storage.
Sigmoid VJP uses the fixed official CPU order `g * (1 - y) * y`; tanh uses
`g * (1 - y * y)`. The math component's separate source report and source index
are preserved. Existing `expf` and `tanhf` remain candidates pending actual
fixed-wheel comparisons; source checks do not grant numerical qualification.

The complete existing F64 numerical implementations remain under exact whole
aliases. Graph dtype admission adds only F32 to the same geometry, Saved,
incarnation, incoming-edge, public-reference and private-gradient checks. The
ready queue, Version ownership flags, leaf-layout handling, original 57 and 58
response conventions, Saved checks, Owner primitives and fill guards retain
their full original bodies. F32 matmul-to-matmul admission and active nonleaf
retain_grad are not added in this component.

`compose.py` checks every original source byte and every source file, all 3348
functions' SSA, the pinned compiler's exact highest SSA slot limit of 2047,
the complete call DAG and arities, every changed whole-body inverse, and the
entire original parent inverse including its header and separators. Run with
`python3 -I -S -B compose.py --parent PARENT --output NEW_DIRECTORY`.

The source contains no host-computed expected tensor values. The frozen F32
literal sixteen cases and actual fixed-reference source are separate capsules.
The first 3335 native baseline observed all sixteen refusals with complete Owner
rollback. Its initial inherited F64-only dtype observer discrepancy is preserved
as a failed reference revision; a separate reference revision reads actual
Tensor.dtype without removing any compared field or changing numerical inputs.

This package is a source candidate until its own actual double cold build and
strict numerical, lifecycle and relevant regression observations finish. It
does not declare the full supported domain or PyTorch rewrite complete.
