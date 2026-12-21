# Native-backed Tensor metadata APIs

The client now exposes Tensor.ndimension(), nelement(), element_size(), nbytes,
is_floating_point(), and is_complex(), with top-level numel(),
is_floating_point(), and is_complex(). Queries use native Tensor metadata.
nbytes is the logical element count times element width, including for
noncontiguous and overlapping views; it is distinct from allocated Storage size.

Run the independently checkable public entry:

    python3 -I -S -B verify.py --output /absolute/new/output

The default dependency is the adjacent python_unary_defaults_v1 directory.
For a separately restored base package, pass --base /absolute/base/package.
base-reference.json pins every complete file and the exact Git tree
98d4c81ce918810bfc5a402e84ab1b360100f499. The entry checks all126 base files and
that tree, then obtains only the three exact HIA runtime/image/build products.
It does not execute the dependency's code.

## Fixed results

The 66 frozen cases cover six public dtypes (F32, F64, I64, Bool, C64, C128),
scalar/empty/vector/matrix/rank3/rank4 inputs, transpose, gapped and overlapping
views, and six ordinary F32/F64 grad-bearing descriptors. Queries are checked
before and after releasing the parent of a view. The exact policy includes
Python int/bool types, read-only nbytes assignment errors, raw data, shape,
stride, offset, storage allocation, version, flags, lifetime and cleanup.

| Client | Cases | Compared fields | Native sessions | Frames |
| --- | ---: | ---: | ---: | ---: |
| Original | 0/66 | 7,634 | 66 | 1,732 |
| Added metadata API | 66/66 | 9,010 | 66 | 2,420 |

The single Torch 2.15.0+cpu reference is pinned to
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e; all66 observations returned.
All original failed baseline results, complete process terminals, wire
records, source and environment pins, and raw reference observations remain
available. The public entry reproduces132 sessions/4152 frames and both
complete comparisons without executing native code or Torch.

Only _tensor.py, _functional_ops.py and __init__.py change. The materializer
proves complete byte/AST inverses, preserves all existing definitions and
keeps the other nine binding modules identical. HIA, ABI, compiler, image,
resource limits and default dispatch remain unchanged.

## Scope

This is finite metadata compatibility for the declared public CPU descriptors.
It does not add dtype conversion, numerical differentiation, symbolic shape,
sparse/device behavior or general override dispatch. All17 broad acceptance
gates remain open/HOLD; no original35/source33 or full PyTorch qualification
is represented here.

The complete new record archive uses content-addressed originals. Three
immutable products are shared with the pinned base to avoid duplicating them:
runtime SHA2566120f4f22f1cf22a50db53d165390e4193597d3645408caf6bfcdf6dc7672066,
image SHA256791dffd64233d11c43c6386660cc9a52d504913a2bed4bdce8ad02c305522545,
and its complete original build report. The dependency is fully verified
before any product is restored. Every other original byte is embedded here.

Upstream source snapshots and the PyTorch license are included. The complete
private H transport records remain in the durable workspace; public records
contain the exact oracle bytes and a terminal projection without connection
credentials or launch metadata.
