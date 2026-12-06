# Native F32 reciprocal differentiation and strided inputs

The retained 2026-12-06 execution passed all three finite matrices on one
native image: 390 differentiation cases, 194 strided-input cases and sixteen
strided-seed cases. See [EXECUTION.md](EXECUTION.md) for the exact image, cold
build provenance, original failure history and post-execution CLI guard
controls. [evidence/summary.json](evidence/summary.json) is the machine-readable
execution receipt; [evidence/verification.json](evidence/verification.json)
records complete archive readback.

Wire command `3/17` accepts an F32 tensor with or without gradients and
executes reciprocal in HIA. Valid rank 0–4 inputs may have dense permutations,
gaps, overlaps, zero strides, positive offsets, singleton dimensions or empty
dimensions. The forward loop uses the existing checked logical accessors and
TensorIterator output-layout calculation, and allocates independent output
Storage and Version objects.

A differentiable result records private graph operation `57`. Its first-order
reverse kernel follows the locked PyTorch implementation's operation order:
`-grad * (result * result).conj()`. For real F32, this means negating the incoming
gradient, rounding the result square to F32, and performing the final F32
multiplication. It does not replace the expression with a reassociated division.
The upstream formula is in the wheel revision's
[derivatives.yaml](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/tools/autograd/derivatives.yaml).

The graph saves its result Storage/Version dependency. Changing only the input
after forward leaves the saved result valid; changing the result or an alias of
its storage invalidates backward through the existing version checker. The
normal reverse engine handles repeated accumulation, retained graphs, retained
nonleaf gradients, release of public intermediate handles, and owned gradient
contributions.

## Exceptional words and incoming layouts

The derivative preserves the sign and payload of quieted NaNs and signed zero
contributions. Zero multiplied by infinity produces the locked x86 CPU
indefinite word `0xffc00000`. When both multiplication operands are NaN, the
selected payload depends on the locked CPU kernel's vector body and scalar
tail. The common `native_gradient_layout` HIA helpers derive the effective
dimension order, coalescing, inner position and extent, then call the parent's
existing multiplication-priority function.

Reciprocal uses `native_gradient_unary_mul_priority`: the left operand is the
new tensor produced by negating the incoming seed. The helper derives that
unary result's compact strides from the original incoming strides before
calculating the final multiplication order. A dense transposed seed retains
its dimension order; a gapped or repeated seed needs a newly compacted layout.
This computation allocates no temporary tensor and does not call Torch from
the executable.

## Source composition

`project.py` starts from the exact fixed858 parent, applies the existing F32
sign/frac and strided-unary extension, admits the shared layout helpers, and
adds the reciprocal derivative. The reciprocal transition checks the exact
predecessor bodies of five functions, changes only those functions, and adds
two new native functions. It reverses the transition back to every byte of the
admitted predecessor and rejects function-name collisions. Kernel files are
bound by SHA-256 in `source-contract.json`.

`apply_extension(parent_bytes)` also accepts independently composed additions
when those five predecessor functions retain their admitted identities. The
shared helper composition is idempotent only for byte-identical native bodies.
`qualify`, `strided.qualify` and `seed_layouts.run` accept a source-admission
callback for testing a separately verified combined image.

## Reproduction

First prepare the pinned parent, compiler and linker with
`unified_autograd/prepare.py`. Use the locked official CPU Torch installation
and its original installation report, then run:

```sh
python3 -I -S -B tools/current_runtime/opt_in_reciprocal_autograd/ci.py \
  --prepared-runtime "$PREPARED" \
  --oracle-python "$ORACLE_PYTHON" \
  --install-report "$INSTALL_REPORT" \
  --oracle-lock "$WORK/oracle.lock" \
  --output "$WORK/reciprocal-autograd"
```

The output directory must be new. `--oracle-lock` is optional and serializes
the memory-intensive independent observers when several builds share a host.
The driver cold-builds every object twice, checks object and executable
identity, then runs three observers on the same executable:

- `qualify.py`: 390 differentiation fixtures, including all 324 ordered pairs
  of eighteen exceptional input and seed words; three-seed accumulation,
  gradient clearing, graph composition, saved-result version checks, original
  parent refusals, and actual OS allocation failure followed by recovery.
- `strided.py`: 97 input geometries both with and without gradients, checking
  physical output, logical output, shape, strides, independent ownership,
  unchanged backing input, full backing-leaf gradients and transaction
  rollback.
- `seed_layouts.py`: sixteen strided-seed fixtures with three backwards each,
  including transposition, gaps, overlap, zero strides, offsets, retained
  nonleaf gradients, accumulation, gradient clearing and seed-parent release.

Every observer requires all eleven original oracle-provenance predicates.
Native request/response streams, EOF and executable receipts, actual Torch
expected words, ownership audits and source/build identities remain in the
output directory. Failures preserve the partial evidence and do not produce a
passing qualification report.

## Scope

This extension implements first-order F32 CPU differentiation under the
locked AVX2, one-thread oracle profile and the existing F32 constructor bounds.
F64/Half/BFloat16 reciprocal differentiation, higher-order AD, out/in-place
overloads and other device backends remain outside this extension. Its finite
qualification does not close the repository's complete PyTorch declaration
and backend acceptance requirements.
