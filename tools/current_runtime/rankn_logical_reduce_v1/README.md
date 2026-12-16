# Native rank-N any and all

This module adds CPU `torch.any` and `torch.all` for the six public dtypes
F32, Bool, I64, F64, F16 and BF16, with ranks 0–64. It supports reduction over
all logical elements or one signed dimension, with either `keepdim` value.
Results are independent Bool tensors with fresh Storage and Version and no
gradient, retained-view or saved-input edge. Valid requires_grad inputs are read
without creating an output graph.

The prior logical-reduction implementation calls the legacy rank-at-most-four
validator. This extension uses a separate opcode and checked rank-N addressing;
legacy opcodes 118/119 and all existing implementations remain byte-identical.

## Wire contract

```text
[60019, 1, action, input_handle, mode, dim_i64_bits, keepdim, 0]
```

| Field | Admitted values |
| --- | --- |
| `action` | `1` any; `2` all |
| `mode` | `0` all logical elements; `1` one dimension |
| `dim_i64_bits` | Signed two's-complement dimension in mode1; zero in mode0 |
| `keepdim` | `0` or `1` |
| Input dtype | `0` F32, `1` Bool, `2` I64, `4` F64, `5` F16, `6` BF16 |
| Response | `[60019, 0, fresh_tensor_handle, 0]` on success |

The existing opcode147 query, read, release and request-local references apply
to outputs. Scalar inputs accept dimensions0 and-1 and remain scalar. Flattened
`keepdim=True` preserves rank with all extents equal to1. Single-axis reduction
removes the selected axis or replaces its extent with1.

Empty reductions use the actual Torch identities: any is false and all is true.
A zero selected extent fills every remaining output position with that identity;
an empty nonselected axis produces an empty output. Signed floating zeros are
false; nonzero numbers, infinities and NaNs are true. Noncanonical Bool bytes
are interpreted by nonzeroness, and output bytes are canonical0/1.

Malformed version/action/mode/keepdim/reserved options return status7 before
handle lookup. Invalid or stale Tensor identities return1. Invalid dimensions
return2, genuine allocation failures return3, and unexpected internal addressing
failures retain9. Every failure uses the inherited complete-Owner rollback.
Existing rank-N shape and capacity bounds remain in force.

## Implementation and source inverse

Six new native functions and one retained dispatcher alias add seven functions.
Only the outer `command` body changes. `rankn_logical_reduce_previous_command`
holds the complete original dispatcher, and the composer verifies the complete
parent byte inverse and every unchanged inherited body.

`derive.py` specializes five fixed arg-reduction bodies. It admits Bool,
permits zero reduction extents, changes the output dtype to Bool, uses the
existing checked Bool store, and changes the response opcode. Shape planning,
dimension normalization, counts, strides, descriptor construction, allocations
and ownership handling otherwise retain their original bodies and interfaces.

The new cell loop uses the fixed checked `rankn_arg_reduce_read` and
`logical_truth` helpers, combines canonical truth values with OR or AND, and
starts with the correct empty identity. No floating conversion, host oracle,
Python numerical execution or intermediate cast tensor is used by the runtime.

The exact default parent2455 source is
`b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e`.
The first complete native build produced:

| Artifact | Identity |
| --- | --- |
| Complete source | `c30f09ad43576e5e899a2000c10a7767b627586c7f08576e11520fc663ca4f69` |
| Functions | 2,462 |
| Source bytes | 7,682,586 |
| Fresh native units | 44 |
| Native ELF | `fb90f6b87e3ad281dc407c3183e04f4781ae7b2b4d518c495b1082bc18de6315` |
| Native bytes | 9,293,824 |

## Reproduction

```sh
python3 -I -S -B tools/current_runtime/rankn_logical_reduce_v1/build.py \
  --parent /absolute/path/to/2455/aggregate.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker-image16 /absolute/path/to/stack-linker-session \
  --output /new/absolute/build-directory
```

For source composition alone, replace the native-tool arguments with
`--source-only`. For a known cumulative parent, pass its complete source and
`--expected-parent-sha256`. All native dependency pins remain mandatory.

The actual-Torch qualification is documented in
[`tests/rankn_logical_reduce_v1`](../../../tests/rankn_logical_reduce_v1). The
first full gate passes 959 cases and 9,080 actual queries, including empty
identities, all ranks, all 16-bit raw words, retained views, requires_grad leaves,
full rollback and actual allocation recovery. Dimension lists, out variants,
additional dtypes and accelerator execution remain outside this module. The
default runtime and full-PyTorch-completion claims remain unchanged.
