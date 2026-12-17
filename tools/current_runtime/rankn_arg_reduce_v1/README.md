# Rank-N argmin and argmax

This isolated native HIA module adds CPU argmin and argmax for F32, I64, F64,
F16 and BF16 tensors of ranks 0–64, with flattened reduction, one signed
dimension, and both keepdim values. Existing descriptor, storage and allocation
bounds apply. Bool inputs are refused.

## Wire contract

```text
[60017, 1, action, input_handle, mode, dim_i64_bits, keepdim, 0]
```

| Field | Values |
| --- | --- |
| `action` | 1 = argmin; 2 = argmax |
| `mode` | 0 = flatten all logical elements; 1 = one dimension |
| `dim_i64_bits` | Signed two's-complement dimension in mode 1; zero in mode 0 |
| `keepdim` | Exactly 0 or 1 |
| Input dtype | 0 = F32, 2 = I64, 4 = F64, 5 = F16, 6 = BF16 |
| Output | Fresh I64 tensor without gradient, view or retained-input ownership |

Success returns `[60017,0,result_handle,0]`. Existing opcode 147 queries,
reads, releases and request-local handle references apply to the result.

Flattened indices follow logical C order; keepdim preserves rank with all
extents equal to 1. Dimension mode returns indices within the selected axis,
removing that axis or replacing its extent with 1. Scalars accept dimensions 0
and -1 and remain scalar for either keepdim value.

Equal values retain the first index. Signed zeros compare equal. For floating
inputs, the first NaN remains selected irrespective of subsequent signs or
payloads. Integer and IEEE comparisons operate on raw bits without floating
conversion. Actual Torch supplies every numerical test expectation.

Malformed version/action/mode/keepdim/reserved fields and nonzero flattened-mode
dimension return status 7 before lookup. Invalid/stale handles return 1;
unsupported dtype returns 7; invalid axes and zero reduction extents return 2.
An empty nonselected axis produces an empty result when the selected extent is
positive. Allocation failures retain status 3 and unexpected internal addressing
failures retain 9. Refused transactions preserve the complete committed Owner.

Permuted, gapped, overlapping, broadcast and retained-view inputs use the
unchanged checked rank-N offset helper and actual live storage capacity.
Outputs use inherited contiguous shape/count/stride and descriptor builders.
Reading requires_grad inputs adds no output graph edge; the gate includes
three existing differentiable F32 leaves.

## Composition

```sh
python3 -I -S -B tools/current_runtime/rankn_arg_reduce_v1/compose.py \
  --parent build/extensions2431/aggregate.hepta \
  --output build/arg-reduce2441
```

The default parent is complete source
`dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d`.
Pass `--expected-parent-sha256` for another fully known cumulative parent.
Every reused helper must retain its fixed complete-body hash.

Only the outer command dispatcher changes; its original body is retained as
`rankn_arg_reduce_previous_command`. Nine new kernels and that alias add ten
functions. The composer proves the complete parent byte inverse. Every other
inherited body, including owner and autograd wrappers, remains identical.

The 2441 source is
`f8f2c3122f788691fff9c57d9e162c462afee9c97f88b3cb5c266020f4ba6940`.
Its fresh 44-object native ELF is
`6843c23a78ef1c9bbb5cd038fadf7ca8fb16edeb0ff484c7e86bf260aa52bb54`.
Native acceptance is recorded separately in the
[test package](../../../tests/rankn_arg_reduce_v1/README.md).

Dimension lists, out variants, complex/Bool ordering and accelerator execution
remain outside this module. No global default or full PyTorch parity is claimed.
