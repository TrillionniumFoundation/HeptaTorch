# Native rank-N `to(copy=True)` conversion

This extension implements a new CPU operation corresponding to
`input.to(dtype=target, copy=True, memory_format=...)` for Bool, I64, F16,
BF16, F32 and F64 tensors of rank0 through64. Every ordered source/target
pair is admitted. Both `torch.preserve_format` and `torch.contiguous_format`
are represented. A successful call always creates an independent Tensor,
Storage and Version, including a copy to the same dtype.

Existing rank-N admission limits remain in force: dimensions are at most262144,
and logical and physical element counts are at most16777216.

The new operation is protocol60018. Legacy108/109 remain byte-identical and
retain their existing admission rules. This package does not enable gradients,
`copy=False`, devices other than CPU, or other dtypes. The parent runtime's
transaction machinery publishes the complete result or rolls back the complete
Owner on failure.

## Wire record

The request is one eight-word record with no payload:

| Word | Value |
| --- | --- |
| 0 | `60018` |
| 1 | Protocol version `1` |
| 2 | Copy action `1` |
| 3 | Source Tensor handle, including an earlier same-frame result reference |
| 4 | Target dtype: `0` F32, `1` Bool, `2` I64, `4` F64, `5` F16, `6` BF16 |
| 5 | Memory format: `0` preserve, `1` contiguous |
| 6,7 | Reserved, both zero |

The response returns the new Tensor handle without a payload. Unsupported
record options or a gradient-bearing source return status7. Invalid or stale
Tensor identities return status1. Options are validated before handle lookup.
Actual allocation failures retain the inherited status3 and complete rollback.

## Native implementation

`compose.py` admits a complete parent by its explicit SHA256 and pins every
inherited function body used by the new functions. It adds11 functions and
changes only the complete public dispatcher. The original dispatcher is retained
as `rankn_to_copy_previous_command`; a complete byte inverse recovers the parent.
All ten other additions are native HIA bodies in `added/`.

`derive.py` specializes the existing rank-N clone constructor, emitter and
checked F64-to-I64 scalar converter. It retains shape, descriptor, Storage,
Version, geometry, checked-offset and allocation handling. The constructor carries
the separate target dtype through every explicit block. Conversion writes each
result directly into its destination; it does not create intermediate public
cast tensors. F64-to-I64 follows the fixed CPU cast's INT64_MIN result for
nonfinite and out-of-range inputs. Bool output canonicalizes every nonzero value,
including noncanonical input Bool bytes, while both floating signed zeros become
false.

The copy kernels also reproduce the qualified AVX2 conversion branches. F16-to-F32
uses the special eight-element prefix and scalar NaN tail only when the whole copy
is jointly contiguous; rank-zero copies take the scalar tail. F32-to-BF16 uses
its contiguous inner-copy NaN representation. F64-to-BF16 uses sixteen-element
inner-copy prefixes and scalar tails. Noncontiguous copies follow their actual
scalar or generic vector conversion behavior. The tests compare these bytes
exactly, including NaN payloads, signs and finite conversion boundaries.

## Reproduction

The default parent is the exact integrated2431 source:

`dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d`.

Compose without running native tools:

```sh
python3 -I -S -B tools/current_runtime/rankn_to_copy_v1/build.py \
  --parent /absolute/path/to/2431/aggregate.hepta \
  --source-only --output /new/absolute/output
```

Build every native object and link a fresh executable:

```sh
python3 -I -S -B tools/current_runtime/rankn_to_copy_v1/build.py \
  --parent /absolute/path/to/2431/aggregate.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker-image16 /absolute/path/to/stack-linker-session \
  --output /new/absolute/output
```

For a cumulative successor, pass its complete source and
`--expected-parent-sha256` explicitly. The same native dependency pins and
complete source inverse still apply. The builder uses the existing portable
partitioner and the complete image16 native build gate; it reuses no objects.
Source-only, successful compilation and runtime qualification are separate
statuses. A failed build retains its actual streams and failure report.

The fixed actual-Torch differential gate is in
[`tests/rankn_to_copy_v1`](../../../tests/rankn_to_copy_v1). It covers all36 pairs,
both memory formats, every rank, dense and noncontiguous layouts, empty tensors,
channels-last layouts, conversion boundaries, and all65536 input words for each
16-bit dtype to every target in both formats. Qualification reports contain the
actual complete-source and native-image identities; neither source composition
nor compilation by itself claims runtime or full-PyTorch completion.
