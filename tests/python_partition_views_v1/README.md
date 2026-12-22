# Native partition views

`Tensor.split`, `Tensor.chunk`, `Tensor.tensor_split` and their top-level
functions now create native HIA views through the existing `narrow` and
`as_strided` operations. Python calculates interval boundaries and owns the
returned handle tuple. HIA owns the data, Storage, Version, saved graph and
gradient computation.

The implementation handles uneven final chunks, explicit zero-sized sections,
empty dimensions, negative axes, clamped and decreasing split indices, and
scalar or strided CPU int64 Tensor indices. A one-element Tensor can also
supply `split`'s size, with the upstream scalar conversion behavior. Index
Tensors can belong to another session: their values are read before locking
the data session. If native construction rejects a later view, earlier views
are released in reverse order while retaining the original error.

## Executed comparisons

The reference is the repository-pinned official `torch 2.15.0+cpu` wheel, build
commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. Its relationship to the source
inventory commit is recorded in `compatibility/pytorch-oracle-lock.json`.

| Execution | Actual result | Native image |
| --- | --- | --- |
| Independent geometry and construction-failure controls | 7 test groups pass, including 1,326 partition-coverage combinations and 256 independent Python-slice comparisons | No native execution claimed |
| Exact view comparison | 1,054/1,054 numerical cases; 36 clean sessions and 23,680 complete frames | `aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f` |
| Mutation, lifetime, gradients, Tensor indices and concurrent reciprocal sessions | 70/76 observations; 34 clean sessions and 1,333 complete frames | `ca20155014c0d2001d93ee39c044925262618a7049c27691c1251ad6029acea7` |

The exact view population includes F32, F64, int64, bool, C64 and C128;
dense, transposed, offset, overlapping zero-stride and empty inputs; and
rank-five F32/F64/int64/bool inputs. Shape, element strides, storage offset,
Storage/Version aliasing and every raw data byte are compared. Floating
fixtures include signed zero, subnormal values, infinities and NaN payloads.
The two existing complex rank-five constructor refusals are recorded
separately and are not included in the 1,054 numerical passes.

The lifecycle population confirms alias mutations, shared version updates,
views surviving explicit source-handle release, scalar and strided index
Tensors from other sessions, scalar Tensor split-size conversion, and
reciprocal concurrent cross-session calls. F32 leaf and computed-parent
gradients and F64 leaf gradients match the reference exactly, including a
second accumulating backward traversal.

Six lifecycle observations remain unmet: the native runtime rejects
`as_strided` on an F64 computed parent for each of the three partition APIs,
and their second backward traversals consequently do not run. Both tested
images return native status 5 for this inherited view/DAG composition gap.
The diagnostic runner retains these failures and exits nonzero. The parent
validator `f64cloneview_parent_v1` currently admits leaf/clone/scalar/axis/view
chains; general binary-DAG parents need native integration before the missing
F64 behavior can be accepted.

## Reproduce

Run from the repository root with a freshly created output directory for each
execution. The two native runners check the exact reference version and build
commit and record binding hashes before and after execution.

```sh
python3 -I -S -B tests/python_partition_views_v1/run_control.py

python3 -I -S -B tests/python_partition_views_v1/run_native.py \
  --binary /absolute/path/to/heptatorch \
  --torch-path /absolute/path/to/pinned/site-packages \
  --output /tmp/partition-view-comparison \
  --include-rank5

python3 -I -S -B tests/python_partition_views_v1/run_lifecycle.py \
  --binary /absolute/path/to/heptatorch \
  --torch-path /absolute/path/to/pinned/site-packages \
  --output /tmp/partition-lifecycle-comparison
```

`evidence/native-reference.json` and `evidence/lifecycle-reference.json`
contain the complete run summaries. Their companion archives retain every
observation, request, response, frame index and process terminal record.
`evidence/execution-summary.json` supplies archive identities and independently
counted clean sessions and frames. The initial interrupted diagnostic runs
are retained in `evidence/initial-failure-records.tar.gz`; they establish no
aggregate qualification.

## Source contracts

The implementation follows the fixed source inventory:

- [TensorShape.cpp](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/TensorShape.cpp): `chunk`, `tensor_split`, and `split_with_sizes`.
- [TensorShape.h](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/TensorShape.h): `get_num_splits` and empty-dimension behavior.
- [torch/_tensor.py](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/_tensor.py): scalar Tensor conversion for `Tensor.split`.

These additions use the existing native view and differentiation domains.
They do not change the runtime image or the repository's complete subsystem
acceptance contracts.
