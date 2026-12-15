# Owned typed SGD: weight-decay successor

This independent HIA stage extends algorithm-kind-3 owned Half/BFloat16 SGD
with bounded, nonzero weight decay. It preserves the combined 2269 momentum,
maximize and genuine momentum-view implementation. The wire remains opcodes
71 through 79 with optimizer kind 3; no opcode or optimizer kind is allocated.

The complete 2269 source inverse, a fresh 41-unit native build and 12
native-only arithmetic/lifetime cases passed. The initial checkpoint kept the independent fixed-Torch comparison pending.
The later 216-case numerical population and separate six-case grouped gate
passed on this ELF; exception-state and strict alpha-range compatibility
remain **OPEN**, as detailed below. The numerical
acceptance of parent stages is not transferred to this executable. This
package does not select a repository default or claim full PyTorch coverage.

## Reproduce the source

```sh
python -I -S -B tools/current_runtime/typed_owned_sgd_weight_decay_v1/compose.py \
  --parent /absolute/path/to/combined2269/aggregate.hepta \
  --output /absolute/path/to/fresh-weight-decay-source
```

The composer emits `aggregate.hepta` and `source-admission.json`. Admission
records all `input_files`, complete old-function aliases, a byte-for-byte
whole-parent inverse and unchanged external imports.

| Object | SHA-256 |
| --- | --- |
| Combined parent 2269 | `184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839` |
| Candidate 2275 | `f31230b6b81658a790ec9a23d5edcf7d9794834565eba62ac04abd6766a0bbf0` |
| Cold-built native ELF | `6d2960013c37f3e213f0cfa43b3f599b74c3b4fedf2889c9b198e163a9b8ea65` |

The cold build uses the explicit `linker_image16_v1` profile. The emitter and
source validator are reused from the fixed original typed-owned package and
their complete file identities are checked. The numerical application
executes native HIA without a Torch or Python tensor fallback.

## Option domain and deliberate migration

Configuration word 3, at byte offset 24, accepts a nonnegative finite F32
weight-decay scalar in both defaults and group overrides. Positive and
negative zero keep the complete old 2269 occurrence path. A positive scalar
executes the new path even when narrowing it to the tensor dtype produces
zero. Skipping that addition would change IEEE results such as zero times
infinity.

The step requires the narrowed Half/BFloat16 alpha to remain finite, using
the inherited checked alpha rule from command 229. A positive finite F32
scalar that overflows the destination type is therefore outside this
bounded step domain. Configuration rejection and step rollback remain
distinct. Negative, NaN, infinite and upper-word configuration values remain
refused. Dampening remains zero, Nesterov remains false, and maximize accepts
exactly 0 or 1.

| Previous contract | Successor contract |
| --- | --- |
| Kind 3, positive finite weight decay: status 7 at construction | Admitted configuration; a defined-gradient step additionally checks typed alpha |
| Kind 3, weight decay +0 or -0 | Complete previous occurrence body |
| Negative/nonfinite/oversized wire weight decay | Refusal retained |
| Other optimizer kinds and opcodes | Complete old implementations retained |

No frozen historical fixture is edited to hide the option expansion.
The existing dtype, rank 5–64, dense offset-zero layout, element count,
bound-gradient family, ownership and learning-rate restrictions remain.

## Execution and rounding

The fixed upstream `_single_tensor_sgd` computes the effective gradient in
this order:

1. Typed negation when maximize is true.
2. Independent typed `grad.add(param, alpha=weight_decay)`.
3. Existing lazy momentum initialization or separate multiply/add update.
4. Existing command-229 parameter update.

The native helper performs the same typed intermediate rounding. It uses
the unchanged `half_neg_value` for negation and `tsgd229_value` for addition,
with alpha first narrowed to the tensor dtype. The inherited 32-element
vector prefix and scalar tail preserve their separate arithmetic and NaN
rules. The effective gradient resides in a real temporary typed Tensor at
Version 0. The original bound gradient's bytes, Tensor identity and Version
remain unchanged.

The first momentum buffer copies this effective gradient at Version 0.
Later updates keep the original two separate typed arithmetic stages and
two buffer Version increments. Parameter updates keep one Version
increment. Defined empty gradients allocate real empty temporary/state
objects and still update Versions; all-None steps retain the original
allocation-free skip. The temporary is released after a successful
occurrence. Allocation or later-frame failure uses complete Owner rollback.

The complete official SGD source and license are reused from
`../typed_owned_sgd_maximize_v1/upstream/` and checked against its fixed
source lock for Torch commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`.
Source provenance is separate from actually executing the reference.

## Source boundary and local observation

Exactly four existing functions change: `tosgd_word_valid`, `tosgd_config`,
`tosgd_defaults` and `tosgd_occurrence`. Their complete 2269 bodies remain
as explicit aliases. Two new helpers implement the effective gradient and
nonzero-decay occurrence. All other 2265 parent functions are byte-identical,
including the momentum view/ownership validators, `ua_family`, the owned
planner/auditor, old optimizer kinds 0/1/2, backward and update kernels.

The 12 native-only cases cover Half/BFloat16, counts 0/1/33, ranks 5/64 and
both maximize values. Their 372 frames check three exact dyadic momentum
steps, Versions 0/2/4, unchanged public gradient images, initial and later
None skips, late-frame rollback, private updates after public parameter
release, republishing and stale handles, and retained state after optimizer
drop. Final independent Owner decoding verifies reclamation of all eight
tables except the inherited persistent descriptor-page arena.

These local cases use exact dyadic expectations and are explicitly **not**
a replacement for the independent fixed-Torch population. The raw records,
complete build and transitive producer inputs are preserved in the Library
checkpoint; `build-observation.json` contains the small identity-bound
observation.

## Subsequent actual observations and open boundaries

The immutable 216-case numerical population passed on this exact 2275 ELF:
1,080 parameter updates, 648 None steps and zero raw16 or metadata
differences. Its records are maintained under
`tests/typed_owned_sgd_weight_decay_v1/records/`. The separate grouped and
duplicate-parameter gate in `tests/typed_owned_sgd_weight_decay_groups_v1/`
passed all six cases, 288 frames, 84 exact Owner refusals and 30 actual
reference image events. Neither result establishes all-domain equivalence.

Two independently observed boundaries remain open on the unchanged 2275:

- At typed-alpha overflow, Torch may retain an empty optimizer state
  dictionary created by `_init_group`, while old native mode 0 rolls the
  complete Owner back. The 24-case domain record preserves all 16 such
  state differences. A separate captured-exception API must represent
  this state without weakening transport-frame atomicity.
- Torch checks the original scalar against the destination type's largest
  finite value before rounding. The original 2275 helper only checks the
  cast result. Positive F32 values just above Half/BFloat16 maximum can
  round back to the maximum and be wrongly admitted by 2275. The separate
  16-case strict-range reference and first native red record are preserved;
  a corrective successor must strengthen this check without editing these
  original sources or observations.

`build-observation.json` remains the original build-time checkpoint.
`subsequent-observations.json` records the later scoped passes and open
boundaries; the candidate is not promoted by these observations.
