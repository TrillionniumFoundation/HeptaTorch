# Native rank-N index selection over comparison1421

This directory adds opcode 154, `index_select`, as thirteen handwritten HIA
functions over the complete comparison1421 source. The composer verifies the
parent's exact identity, keeps all 1420 non-dispatcher parent bodies unchanged,
and checks a complete byte inverse back to that parent. Existing opcodes remain
reachable through the unchanged parent dispatcher under a new function name.

See [PROTOCOL.md](PROTOCOL.md) for request and response records, admitted source
and index domains, Bool copy behavior, checked empty geometry, failure statuses
and the remaining operation-level gaps.

## Reproduce the source and native build

Run from the repository root. Each output directory must be fresh.

```sh
python -I -S -B tools/current_runtime/rankn_index_select_v1/compose.py \
  --output /tmp/index-select-source

python -I -S -B tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py \
  --runtime /tmp/index-select-source/aggregate.hepta \
  --rng tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta \
  --owners tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta \
  --name rankn-index-select1434-v1 --prefix rankn_index_select1434 \
  --output /tmp/index-select-partition

python -I -S -B tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py \
  --manifest /tmp/index-select-partition/manifest.json \
  --source-root /tmp/index-select-partition \
  --compiler /path/to/stack-module-compiler \
  --linker /path/to/stack-linker-session \
  --output /tmp/index-select-native
```

The Python programs construct and check source/build artifacts. Tensor selection,
dimension and index checks, address calculations, byte copies, Bool
canonicalization and output construction execute in the linked HIA runtime.

The corrected candidate has these identities:

| Artifact | SHA-256 |
| --- | --- |
| Complete comparison1421 parent | `62a3b9733d927b96a67a3a3baf709598c0507403122547bac3a02374e8fd75e4` |
| Complete 1434-function source, 4,657,619 bytes | `277323709c31f9ae4c863d290da9820541b7dcd7f604baae357dc8c2dcc5b8b7` |
| Composer | `c0c4d0e5c437a8e673665073e0a9c42cba67b5467013b24baf13b70e6fc8b89f` |
| Cold linked image, 6,025,216 bytes | `69c5f7e735139a2eaef0c27834c37f565bd31b8e555b4bc095b5ad757cdafad7` |
| Native compiler | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Native linker | `761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e` |

The build compiles 27 fresh objects and records every compiler/linker process,
input hash, output hash, exit code and EOF. Build admission proves source and
artifact identity. Numerical, transaction and ownership qualification additionally
requires the independent reference and replay gates in
[`tests/rankn_index_select`](../../../tests/rankn_index_select), plus inherited
runtime regression. It does not establish completion of the full PyTorch rewrite.

## Executed qualification

The corrected image passed all **4,294 actual Torch cases**: the 3,948-case main
matrix and 346-case Bool/overflow supplement, comprising 3,010 successful results
and 1,284 matching refusals. The native runs retained 11,968 and 1,049 framed
transactions respectively. A separate control run passed 119 protocol/lifetime
frames and 37 resource frames, including six actual allocation failures and six
same-process recoveries. The independent readers validate original frames,
retained physical snapshots and control evidence.

See the [test suite and exact reference scope](../../../tests/rankn_index_select/README.md)
and [retained evidence](../../../evidence/rankn-index-select-native-20261212).
The reference is the pinned CPU Torch build with three loaded package members
matched to official-wheel anchors; it does not grant full installation custody,
the original 35-group gate, or complete declaration/system qualification.

## Implementation boundaries

`rankn_index_select_tensor` validates the source, indices and normalized dimension
before creating shape and stride arrays. The ordered count helper rejects uint64
overflow even when a later dimension is zero. Existing allocation and result
publication machinery provides transactional rollback.

`rankn_index_select_fill` maps each output coordinate to a source logical
coordinate, while `rankn_index_select_copy` uses the existing checked strided
address calculation before reading storage. Non-Bool elements are copied without
conversion. `rankn_index_select_bool_mode` and `rankn_index_select_bool_slice`
select the fixed CPU reference's raw-copy or canonicalizing-copy path once per
output, with no dependence on the copied byte values.
