# Owned typed SGD: maximize successor

This independent HIA stage adds `maximize=True` to the existing algorithm-kind-3
Half/BFloat16 owned SGD implementation. It uses the same opcodes 71 through 79,
parameter groups, momentum records and Owner transaction. No new opcode or
optimizer kind is allocated.

The complete source inverse and a 41-unit native cold build passed. Six
native-only quarter-arithmetic and lifetime cases passed on the candidate.
The fixed-Torch maximize comparison is **PENDING**. The parent 2260 actual
momentum gate and its separate genuine-view metadata repair have their own
acceptance. This stage does not select a global default, qualify those
independent branches, or claim a full PyTorch rewrite.

## Exact stage and build

```sh
python -I -S -B tools/current_runtime/typed_owned_sgd_maximize_v1/compose.py \
  --parent /absolute/path/to/typed-owned2260/aggregate.hepta \
  --output /absolute/path/to/fresh-maximize-source
```

The interface emits `aggregate.hepta` and `source-admission.json`, including
complete `input_files` identities and an exact whole-parent inverse.

| Object | SHA-256 |
| --- | --- |
| Parent 2260 | `f2e8090e6bc1ca5fe3ef21f9bae708970acc9ea2a08a919f539f0742458394ae` |
| Candidate 2267 | `52894fa1048c5e544893c8b436f67ea235b7c68e696da315376d69814f6d41da` |
| Cold-built native ELF | `6f4f08362e99d6040cbda042bd48f6a9584f90a4b953844d387d570bffee3019` |

The cold build uses the explicitly named `linker_image16_v1` profile.
The HIA emitter reuses only the parent package's fixed, ordinary source emitter
class. That entire emitter file and the source validator are separately hashed
and included in the producer inventory. No Torch or Python tensor code runs
inside the native application.

## Option semantics

The sixth configuration word, `maximize`, now accepts exactly 0 or 1 in both
optimizer defaults and parameter-group overrides. Values above 1 remain
refused. Dampening and weight decay remain zero, and Nesterov remains false.
All inherited dtype, rank, density, element-count, learning-rate, family,
ownership and option rules remain in force.

With maximize false, the occurrence dispatcher delegates to the complete
unchanged 2260 occurrence body. With maximize true, it validates the actual
220/221 bound gradient, allocates a genuine temporary typed Tensor, computes
the negative gradient into that temporary, then uses the inherited SGD
parameter update and momentum implementation. The temporary is released on
successful completion. Any failed allocation or later command failure uses
the existing complete-Owner transaction rollback.

This ordering follows the fixed upstream `_single_tensor_sgd`: negate the
gradient first, then initialize or update the momentum buffer, then update the
parameter using negative learning rate as before. The original bound gradient
is not used as an in-place scratch tensor. All-None steps still execute the
unchanged parent's allocation-free skip path.

The first momentum buffer therefore copies the already-negated typed values
and starts at Version 0. Later buffer updates retain the separate typed
multiply and add operations and two Version increments. Parameter updates
retain the original 229 arithmetic and one Version increment. Empty bound
gradients still have real Tensor/Storage/Version state.

## Why the existing negation helper matters

The implementation calls the unchanged `half_neg_value(word,dtype,index,numel)`.
Under the declared fixed AVX2 reference, 32-element prefixes flip the sign bit;
the scalar tail also applies the inherited Half/BFloat16 NaN rules. In
particular, scalar Half negation quiets NaNs and scalar BFloat16 negation uses
its canonical NaN result. Replacing this operation with a negative learning
rate, or merely flipping every raw sign bit, would change intermediate values
and first-buffer payloads.

The entire upstream SGD file is preserved in `upstream/sgd.py`, with its
license and `upstream-source-lock.json`. Its bytes were compared with both
the official fixed Git commit and the restored fixed wheel's installed source.
This source comparison supplies algorithm provenance; it is not a substitute
for actually running the maximize oracle.

## Source boundary and observed scope

Only these four existing functions change:

- `tosgd_word_valid`
- `tosgd_config`
- `tosgd_defaults`
- `tosgd_occurrence`

Their complete old bodies remain as explicit aliases. Three new helpers
implement typed negation, maximized occurrences and successful temporary
release. All other 2256 parent functions remain byte-identical, including
`ua_family`, the 220/221 backward paths, 229 arithmetic, momentum arithmetic,
old optimizer kinds 0/1/2 and the ordinary owned SGD planner/auditor.

The native-only smoke population covers both dtypes, counts 0/1/33 and ranks
5/64. Its 156 frames include three momentum steps, Versions 0/2/4, initial and
later None skips, late-frame rollback, released public parameters with private
updates, republishing, stale-handle refusal and retained momentum after
optimizer drop. Expected arithmetic is deliberately labeled as a small exact
quarter-value diagnostic. Actual nonfinite payloads, nonexact F32 momentum
scalars, group overrides and the full fixed-Torch comparison remain required.

The earlier kind-3 `maximize=True` refusal is an explicit successor-domain
migration. Historical 2260 refusals and source bytes remain unchanged.

