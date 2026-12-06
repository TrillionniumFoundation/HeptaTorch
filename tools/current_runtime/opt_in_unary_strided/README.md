# Native F32 unary operations on strided inputs

This extension executes `sign`, `trunc`, `floor`, `ceil`, and `frac` on the
runtime's valid rank 0–4 F32 views. It removes the previous zero-offset,
contiguous-input restriction. Dense permutations, gaps, positive offsets,
overlap, zero strides, singleton axes, and empty tensors use the existing
native TensorIterator-style output-layout calculation and stride-aware
loads and stores.

Two complete HIA functions are supplied here: `opt_in_sign_f32` and
`opt_in_round_f32`. The original scalar numerical kernels, graph registration,
saved-value policy, and first-order reverse kernels remain unchanged. The
same native image preserves the sign/frac parent's integer and Bool routes.
No tensor computation is delegated to Python or Torch by the executable.

`project.py` composes the fixed common858 source with the existing sign/frac
extension and these two function replacements. It checks the predecessor
function identities, reverses the changes to every original source byte,
and verifies that all other functions remain unchanged. `apply_extension`
also accepts independently composed additions when the two predecessor
functions match, allowing one executable to contain the other new kernels.

## Reproduction

Prepare the fixed tools and parent with `unified_autograd/prepare.py`, then:

```sh
python3 -I -S -B tools/current_runtime/opt_in_unary_strided/ci.py \
  --prepared-runtime "$PREPARED" \
  --oracle-python "$ORACLE_PYTHON" \
  --install-report "$INSTALL_REPORT" \
  --output "$WORK/unary-strided"
```

The output directory must be new. The driver builds every native object
twice, compares both ELF and object identities, and runs the independent
locked Torch observer. Run from a stable checkout or snapshot so concurrent
edits cannot alter an input during a build.

The numerical matrix applies all five operations to each view with and
without gradients. It compares physical output words, logical words, shape,
strides, Storage/Version independence, unchanged input bytes, the complete
gradient of the original backing leaf, and released owners. Seed patterns
include signed zero, subnormals, infinities and signaling/quiet NaNs.
Allocation followed by an invalid request also checks whole-transaction
rollback for every forward geometry.

The F32 constructor's existing rank, capacity, and storage-offset bounds
remain in force. Higher-order AD and full declaration/backend qualification
remain part of the complete rewrite target. This extension does not change
the complete 2,590/688/17 acceptance denominators or claim their closure.

## Executed qualification

The complete CI driver passed **970 cases over 97 geometries**: 485
forward-only cases with transaction rollback and 485 actual view-backward
cases. Both cold builds regenerated all 16 objects and produced identical
objects and ELF. All eleven original locked-oracle provenance predicates
passed. The source SHA-256 is
`b301d6908720150dc70e5f5e32356c273772d99d8184b6e6b8fc72f4187898cd`;
the ELF SHA-256 is
`81d0b3533b56ecc3b004710e6ce17d68231f9d22768abfa2298ce14b87ff5f7a`.
The source-bound reports and original execution streams are retained under
`validation/native-unary-strided-20261205/`. These measurements qualify this
finite extension and its actual image, not the full upstream contracts.
