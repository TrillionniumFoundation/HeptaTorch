# R53 native Parameter cast repair

This package composes two complete HIA function replacements into a selected,
fully pinned R53 source82/client14/canonical-client14 assembly. It preserves the
complete 110-file inverse, all 64 native modules, the original 14 limits, every
function ABI, and every client byte. It does not use a Python numerical fallback.

## Native change

`normalization_cast_dense_header_r46_v1` validates native Parameter alias leaves
with nonzero storage offset or noncontiguous strides. Its added route is limited
to a leaf and a live tensor row. The original row/storage/version relationship,
complete storage-span check, dtype width and alignment, data pointer, geometry
reference census, metadata, root/birth fields, and reserved fields remain
validated. Nonleaf layout validation remains on the original path.

`normalization_cast_workspace_valid_r46_v1` recognizes the empty workspace of a
public, owned F32 Parameter leaf that requires gradients. Both workspace fields
must be zero; the native gradient structure and complete metadata reference
census must still validate. The original nonempty workspace route is retained.

These are the exact complete `half-cast-candidate-v3` postimages archived in the
published R52 Parameter investigation. That historical image reused 63 objects
and is not current cold-build qualification. This package inherits no historical
native pass. It creates a new source tree and requires a new 64-object build.

The two replacements add 77 HIA instructions and seven blocks. The only added
call edges target `rankn_cast_ad_view_row_span_valid_r46_v1`,
`normalization_cast_guard_metadata_valid_r46_v1`, and
`typed_autograd217_gradient_structure`. There are no new functions or signatures.

## Composition and verification

`BASE_INDEX.json` is the immutable typed-owner source index `aed0d8bc…`.
`PATCH_SPEC.json` binds all four complete before/after bodies to the original
historical archive. `DEPENDENCIES.json` pins that archive, the source utilities,
the original SSA checks, and the complete operand checker.

The composer requires the exact complete preimage of both functions. It locates
their unique physical owners in the selected assembly, so the highcomplex move
from `normalization_cast_low_r46_v1` to `f64_normalization_low_r46_v1` is retained.
It adds only missing ABI-exact external declarations and restores the original
raw manifest, functions, and declarations during the 110-file inverse check.
Every other function body and every client file must remain byte-identical.

The final combined source is based on highcomplex source-v3, whose source index
is `69dd033d6695a3bfe7bb672ff3130e7317beab3324f2377cf0b6a308c44677f7`.
The Parameter composer produces source index
`6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5`.
Both whole-function bodies are in `f64_normalization_low_r46_v1`; one missing
`typed_autograd217_gradient_structure` declaration is added to that unit.

The final source has 4,463 functions, 44,229 blocks, and 211,650 instructions.
Its full source/import, original 14-limit, original SSA capacity, declaration
uniqueness, block-local operand, CFG, call-signature, and complete inverse checks
pass. Maximum SSA slot is 2,041 under the unchanged original 2,047 limit.
Source qualification does not assert native execution or complete PyTorch parity.

The subsequent fresh 64-object/one-link build produced native SHA256
`b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6`,
16,764,928 bytes with 12,288 bytes of remaining image capacity. The unchanged
original Parameter population passed 33/33 on each client. Its complete finite
evidence, including the original 29/33 baselines, is under
`tests/integrated_parameter_cast_r53_v1`; broader integration results are
recorded separately against the same exact image.

To compose the exact combined source, use Python 3.12 or later:

```bash
python -I -S -B tools/current_runtime/integrated_parameter_cast_r53_v1/apply.py \
  --base-assembly /absolute/highcomplex-source-v3/candidate \
  --base-index /absolute/highcomplex-source-v3/SOURCE_INDEX.json \
  --base-index-sha256 69dd033d6695a3bfe7bb672ff3130e7317beab3324f2377cf0b6a308c44677f7 \
  --output /absolute/fresh-parameter-source
```

The output must be fresh and separate from both the repository and input tree.
`REPORT.json`, the complete source index, all function proofs, the original
source-check archive, the operand proof, and its positive/negative controls are
retained. The fixed source index is an identity for this exact assembly, not an
assertion that another selected assembly has been executed.

## Scope

The finite target is the original R52 33-case Parameter population on both
clients. The typed-owner image's original four cast/backward failures per client
are retained. The combined image also contains the separately audited
highcomplex port and its capacity-preserving equivalent forwarding changes;
before/after results must identify both source and client hashes. Broader
integration qualification is recorded by the separate frozen 842-case entry.
