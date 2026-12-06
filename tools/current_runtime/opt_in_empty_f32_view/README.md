# Native empty F32 strided views

This extension implements the zero-element path of public `as_strided`
(wire command 111) for F32 tensors. Shape and stride validation happens before
allocation; an empty view retains its existing Storage and Version without
allocating the unused byte span implied by its strides or storage offset.
The original nonempty constructors are retained. Large F32 element offsets
use the existing tagged-offset format, with a separate native F32 liveness
guard; the F64 guard is unchanged. F32 first-order view gradients use the existing HIA graph and
`to_as_strided_backward` implementation.

The HIA changes are confined to `to_strided_view`,
`public_f64_empty_strided_view` and `so_tensor_live`, plus the native empty
F32 ownership guard. `project.py` checks every predecessor body and native
dependency, then reverses the replacements to recover the complete input
source byte for byte. `apply_extension` can compose the same changes with
independent arithmetic and autograd extensions.

## Geometry and ownership

The binary interface supports rank 0–4. An empty view has a zero dimension,
nonnegative strides and element offset. Signed dimensions follow the pinned
upstream's actual behavior, including its acceptance of some negative sizes
when another dimension is zero. F32 offsets up
to `2^61 - 1` retain an ordinary aligned byte offset; larger offsets through
`2^63 - 1` store the element offset with its high bit set. F64 retains its existing
element-offset tag above `2^27`. The metadata protocol exposes that native
representation, and the observer decodes it explicitly when comparing to
Torch's element offsets.

Both ordinary and large-offset empty aliases share the source Storage and
Version. Releasing the public source handle must leave an alias usable,
including creating a nonempty child at an explicit offset into the retained
backing storage. Failed requests restore the complete pre-request owner
state. An empty view's backward contributes zero to its backing leaf while
preserving the leaf's existing gradient semantics.

## Execute

Use the fixed858 runtime and the existing independently pinned CPU Torch
environment. The output directory must be new:

```sh
python3 -I -S -B tools/current_runtime/opt_in_empty_f32_view/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/pinned-torch/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /absolute/path/to/new-empty-view-run
```

The driver cold-builds the candidate twice, compares all objects and the
final ELF, then runs every geometry from `cases.py` against actual Torch.
The matrix covers empty axes at each rank, unused large strides, empty and
nonempty backing storages, F32 view gradients, retained F64 behavior,
nonempty overlapping and strided regressions, invalid geometry and both
sides of the F32 offset representation boundary. It checks both the original
runtime and the candidate for every valid geometry, retaining each actual
old refusal and its corresponding successful implementation.

`qualify.py --first-n N` is a development probe that always reports
`PARTIAL_DEVELOPMENT`; it cannot produce a successful full-matrix receipt.
Full execution reports and their source/image identities are published
after successful native execution. This extension contributes a bounded
CPU view implementation to the whole-PyTorch rewrite.

## Retained execution

The full 2026-12-06 CI completed two fresh 861-function builds and all
2,130 cases: 2,106 empty views and 24 nonempty regressions, including
791 backward checks. The original fixed858 image refused 846 of these
requests; the candidate executed each successfully. Sixteen additional
geometry controls retained the actual Torch successes or native refusal
status, including the pinned upstream's signed empty-shape behavior.
All 51,113 protocol frames completed. All 16 compiled objects and the
final ELF matched across the two cold builds, and all 11 existing oracle
provenance conditions passed. `execution.json` retains the exact source,
ELF, report and case-ledger identities plus the process receipts.
