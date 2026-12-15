# select_scatter60006 — first public Float32 source

This independent HIA candidate derives from fixed2379 aggregate
23b79aa21208882ad4c31f6707b385f0969a31a4 (7,403,374 bytes, SHA-256
1200a71398286aad743ab10b0c73f5d845669a1ccb7f92c9c317c5d06ac3d62f).

## Actual status

The candidate is 7,420,722 bytes / SHA-256
741f0cba373884735f6324eac63e0288c57783d8df207b858312662baf735d5b.
It contains 2,387 functions: eight additions and a top-level command replacement.
All 2,378 non-command parent bodies are byte-identical. The complete old command
is retained as rankn_select_scatter60006_previous_command. The whole inverse
restores every byte of the parent.

The original fixed Python parser/partitioner actually returned success:
2,387 functions, 25,302 blocks, 103,088 instructions, 43 units. The typed source
checker examined nine affected bodies (58 blocks, 256 instructions, maximum
eight block parameters); the original ceiling of 16 remains unchanged.
The candidate's own cold build has now completed: 43 fresh objects plus one link,
44 original tool processes and all 135 artifacts. The new ELF is 9,043,968 bytes,
SHA-256 026dab0c3b9a5a09e70b05ca9f990bade63a9fef5c288ed9df2acaa9c569a911.
The own-image public finite run completed 40 accepted and 18 control lifecycles;
pure replay also completed. ROOT independently reproduced the complete pure result
byte for byte. Direct official comparison remains pending; no older qualification
transfers.

## Public contract and bounded first domain

The public operation is aten.select_scatter(self, src, dim, index). Its record is
eight words [60006,1,1,base_handle,src_handle,signed_dim_bits,signed_index_bits,0].
It returns the existing 32-byte response with one fresh public Tensor handle.

Both inputs pass the unchanged public lookup and rankn_views_admit. The first
dtype is CPU Float32 (wire0). Base rank is 1..64, numel <=262144, offset zero,
storage bytes exactly numel*4, and strides exactly canonical, INCLUDING singleton
and empty axes. This is stricter than is_contiguous(). Source has exactly base
shape with the selected axis removed, without broadcasting or conversion.
Scalar source is accepted for rank1 base. Existing-valid nonnegative source
strides include zero, holes, offset and source sharing base Storage.

The HIA implementation first copies all base elements with the unchanged
rankn_copy_contiguous, then overwrites the selected positions with the unchanged
rankn_select_backward60003_scatter_element after exact shape validation. It
does not zero the untouched base or mutate either input. Empty results bypass
all source-data reads; the selected axis must still have a valid index.
No added function calls bump_version. Initial output Version0 is a source-derived
expectation, pending independent official measurement.

Invalid dim/index or shape inside this domain uses original shape status2.
Unknown/released handles preserve public lookup errors. Non-Float32, valid AD,
noncanonical base, nonzero base offset, surplus base storage or finite-budget
excess is implementation-domain status7, not a claim of a PyTorch rejection.
General base layouts and all other public dtypes are explicit follow-up work.

## Proof and remaining validation

whole-inverse.json contains all eight new bodies, entire before/after dispatcher,
parent function order and every unchanged body identity. The unchanged fallback
keeps 60001/60002/60003/60004/60005/60010/60012 and the current family routing.
Saved, optimizer, Owner/Version and release algorithms are untouched.

Completed finite validation used this candidate's OWN cold image, ordinary public calls,
all17 tensor fields, directed alias/Version relations, both release orders,
shared-input Storage, empty/scalar/strided sources, signed limits and exact-shape
errors. Whole-Owner failure rollback was measured through the original
public transaction interface. There is no private-state modification/injection.

The locked source basis is PyTorch commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e:
TensorShape.cpp select_scatter_symint/clone_preserve_strides, native_functions.yaml,
and the two autograd generators. Functional non-view dispatch uses
AutoDispatchBelowADInplaceOrView. The repository full-contract ledger is unchanged.

## Reproduction

The package keeps generated-v1 and repository paths used by the actual SOURCE:

python3 -I -S -B compose.py --parent inputs/aggregate2379.hepta --output NEW_OUTPUT
python3 -I -S -B source_gate.py --root PACKAGE_ROOT --output NEW_SOURCE_OUTPUT

The second command consumes the frozen generated-v1 directory and unchanged
five parser/support/process tools. It invokes SOURCE only. The own43 build used the current image16 toolchain and unchanged original limits.
Its complete original inputs, tools, 135 artifacts and process records are retained
in the linked own-cold evidence; a new physical build needs its own source report.

## Complete own-cold originals

[The original cold master and ROOT full review](../../../evidence/rankn-select-scatter60006-own-cold-v1/README.md)
bind all 290 archived files (98,350,344 bytes). The original process and immutable
source identities are retained; the resulting executable was not run during cold
compilation. cold-v1/ contains the exact driver, freezer, lock and reader used by
that run. Five additional fixed repository support sources are provided unchanged.

## Own public finite and replay results

[The complete58 original lifecycles and ROOT review](../../../evidence/select-scatter60006-f32-public-finite-local-v1/README.md)
record 1,140 frames, 1,732 whole Owners, 672 snapshots / 11,424 fields and 916
directed four-value relations. Both release orders include scalar, empty,
zero-stride, offset and shared-source cases. Nine separate controls distinguish
public argument errors from valid inputs outside the first candidate domain.
All 951 archived members were re-read; the independent ROOT pure output is exactly
the original 415,818-byte report. The HIA source and own ELF are unchanged.
Version0/non-view remain observed candidate behavior pending direct official
comparison. Six-dtype and general-layout successors require their own validation.
