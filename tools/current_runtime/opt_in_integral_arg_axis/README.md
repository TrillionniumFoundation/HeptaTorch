# Native I64 argmin and argmax on one axis

This is a new implementation made from the published command131 kernel after the original execution host became unavailable. It does not reproduce the unavailable historical command132 bytes and carries no historical native PASS credit.

Command132 is eight u64 words:

```
[132, token, signed_dim, keepdim_0_or_1, mode_0_argmin_or_1_argmax, 0, 0, 0]
```

The native kernel accepts I64 and returns fresh detached I64 indices. It normalizes negative axes, accepts scalar dimensions0 and-1, retains the first index when equal extrema tie, and compares signed words across INT64_MIN/MAX. A zero-length reduced axis is rejected. A nonzero reduced axis with zero elements in a remaining axis returns an empty output. Bool and floating inputs are explicitly rejected by this opt-in command.

Logical reads reuse the existing checked tget path, including positive strides, zero strides, nonzero offsets and overlapping views. The wrapper resolves same-frame references through public_node and completes through the existing transaction boundary.

## Projection and pins

project.py exposes project(parent_bytes) and source_pin_report(parent_bytes, projected_bytes). It imports the SHA-pinned common driver integral_axis_extension.py. The parent must contain the exact published command131 wrapper and shared kernel. The kernel-transition.json edit is applied once per anchor and reversed byte-for-byte; its final hash is checked. Entry routing adds only exact opcode132. Every unrelated function body is checked unchanged.

The shared kernel remains responsible for product(mode0), amin(mode1), amax(mode2), argmin(mode3) and argmax(mode4). Arg modes are explicit; no open-ended mode classification is used.

## Validation status

SOURCE_CONSTRUCTED_NATIVE_NOT_RERUN at initial source publication. Fresh source, compiler and Torch test receipts must identify this new source. Earlier command132 counts, native hashes and PASS reports do not apply to it.

## Fresh native validation

The newly constructed source was cold-built on ROG using the unchanged compiler/linker pins and executed against the locked Torch wheel. The complete matrix passes: 1384 cases. Actual owner counts, all input descriptor words, fresh detached output storage/version, input-release survival and result reclamation are checked. Both commands also pass real memory-exhaustion rollback and identical-request recovery controls.

The same new shared kernel passes the original product130 and extrema131 qualifiers. Complete reports, native request/response frames, owner snapshots, source units and the tested executable are archived under validation/recovered-integral-axis-20261204; summary.json records the exact scope and hashes. These are fresh results, with no historical PASS credit.
