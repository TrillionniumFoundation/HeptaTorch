# Rank-N F64 tracked-view client

This client connects tracked F64 `Tensor.as_strided` to the native strided-view
AD command, opcode `60025`, alongside the existing tracked F32 route. It is
paired with the rank-N F64 native implementation on the fixed 3,941-function
capacity source.

The predecessor routed F64 to `60025` only inside `no_grad`; ordinary tracked
F64 used the non-AD alias route. The new predicate admits tracked F32 and F64
in both gradient modes. The existing `NativeSession.request` boundary sends
the caller's gradient mode to the native runtime, where graph construction and
the no-grad view rules are implemented. The redundant local mode import and
variable in `as_strided` are removed. Untracked and other-dtype aliases retain
their existing dispatch.

## Reproduce the client

Restore the source with the existing
[`f64_numeric_capacity_r40_v1`](../f64_numeric_capacity_r40_v1/README.md) entry.
Its `client/heptatorch` directory is the complete pinned input:

```sh
python3 -I -S -B tools/current_runtime/rankn_f64_frontend_r41_v1/apply.py \
  --basis /absolute/capacity-source/client/heptatorch \
  --output /absolute/new-rankn-f64-client
```

The output contains `heptatorch/` and `frontend-report.json`. Use this complete
client with the corresponding F64 native image when executing the original
32-case fixture; the fixture and comparison rules are unchanged.

The full source inverse is also executable:

```sh
python3 -I -S -B tools/current_runtime/rankn_f64_frontend_r41_v1/apply.py \
  --basis /absolute/new-rankn-f64-client/heptatorch \
  --output /absolute/new-restored-client --reverse
```

Both commands require a new output directory and the exact thirteen-module
input index. Every input and output module is checked in full. The forward
and reverse executions passed on the source recovered from commit
`213155c52b91337599487b30ba97eb269785e9f6`.

## Source change

| Product | Bytes | SHA-256 |
| --- | ---: | --- |
| Predecessor `_tensor.py` | 86,628 | `556cc94f4c8fe5000f164485eba3fd4686b50678514e6cd2f307f8998b8089ca` |
| F64 client `_tensor.py` | 86,486 | `2cde6ac0c9917b28d3f68f866444ad4b014d6e7575817a30716292863b47804d` |

Only the specified dispatch block in `Tensor.as_strided` changes. Every other
byte of that file, all its other AST nodes, and all twelve other modules are
preserved. `before-index.json` and `after-index.json` bind the complete clients.
The source tool builds and verifies the client; numerical and lifetime results
come from executions with its paired native image. Repository live bindings
and the default runtime selection remain intact.
