# Public F32 dimensioned sum candidate

This candidate adds `Tensor.sum(dim=None, keepdim=False)` to the existing public Runtime. The new F32 branch sends native command 115. It does not calculate reductions or gradients in Python.

## Exact base and scope

The complete base is `tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/tensors.py`, Git blob `62d744f943d07914be10c18de2b037db9da32a20` (123475 bytes, SHA256 `40eb8aa86ff98d33844865965eb48d8f29743fb7724080ea9e1c70c6835cd6b2`). It was read at commit `1bb9583520c20fac1f0e9158d353b49b8633d93d`.

Only `Tensor.sum` and `Runtime._sum` change. The original Runtime reduction body remains verbatim after the new branch. A complete reverse of the two recorded literal edits reproduces the entire base file.

- `x.sum()` and `x.sum(dim=None, keepdim=False)` keep the original command `(4, 7, handle)`, including its existing F64 behavior.
- The new branch accepts F32 tensors with the original native rank 0 through 4 limits. `dim` can be an integer, a list/tuple of integers, or `None`; `keepdim` must be an actual bool.
- `None` and an empty axis sequence both mean all axes in the original native 115 implementation. An empty sequence is not an identity operation.
- Negative axes are transmitted as original signed int64 values. They are not sorted, deduplicated, or silently normalized in the request.
- For a scalar, the original native axis validator accepts 0 or -1 and returns a scalar, including with `keepdim=True`.
- The original HIA bounds, strides, element limits, dtype checks, Owner transactions, and kind47 backward path remain unchanged.
- The new branch does not add dtype/output options, in-place or out variants, dimensioned F64/Half reductions, new retained-gradient flags, or higher-order AD.

New-branch Python argument errors follow the existing public permute style: noninteger axes and non-bool keepdim raise TypeError; more than four axes or values outside signed int64 raise ValueError. Native rank-relative axis errors and duplicates remain native refusals. Explicit dimensioned non-F32 inputs are outside this candidate and raise NotImplementedError. The old no-argument path remains available for its original dtypes.

## Example through a qualified Runtime

The qualification runner constructs the original Runtime against its real admitted image and dtype build, then loads this candidate in a separately recorded package copy. Within that Runtime:

```python
with runtime.tensor([1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
                    shape=(2, 3), requires_grad=True) as x:
    with x.sum(dim=-1, keepdim=True) as y:
        with runtime.tensor([1.0, 2.0], shape=(2, 1)) as seed:
            y.backward(seed)
        with x.grad as gradient:
            print(y.shape, y.tolist(), gradient.tolist())
```

This example describes the intended API. Its new numerical behavior must be measured by the actual qualification run.

## Original native route

The immutable SOURCE contract is `191540daad5585891282fffd02662cdc661b0a61`. The selected path is:

`to_command -> f64_previous_to_command -> opt_in_count_nonzero_dispatch -> logical_dispatch -> si_dispatch_sum -> sf_sum_f32 -> sd_sum_tensor`.

The sum node is kind47. Existing `sd_axis_mask`, `sd_plan`, `sd_pack_metadata`, the original backward/check/apply routes, and the native allocator remain the authority. The command is:

```text
(115, handle,
 UINT64_MAX if dim is None else number_of_axes,
 Payload(little_endian_signed_int64_axes) or 0,
 int(keepdim), 0, 0, 0)
```

The original producer in `tests/sum_f32_review/native.py` (blob `1fb612239982bdf4e74d9682eb248dacba1bb0be`, method `Driver.sum_command`) specifies the same wire layout. Its `reference.py` uses the fixed PyTorch `aten.sum.dim_IntList` operation. The historical original sum32 harness is `tests/current_runtime_legacy/sum32.py` (blob `6de177efc16f58a201d13ead78e8a0e204ea87f8`); its historical image/reference binding must not be reused as qualification for this new public candidate.

## Source controls and real qualification

Run the supplied SOURCE controls with unoptimized CPython 3.12:

```sh
python3 -I -S -B continuation/public_tensor_f32_dim_sum_v1/frontend-v1/check_source.py \
  --base tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/tensors.py \
  --candidate continuation/public_tensor_f32_dim_sum_v1/frontend-v1/candidate-tensors.py \
  --component continuation/public_tensor_f32_dim_sum_v1/frontend-v1/complete-frontend-component.json \
  --output /new/source-control-directory
```

The fixed 23 SOURCE groups compile both whole modules, verify the complete two-edit forward/inverse, preserve every other source object, and execute the actual methods against an explicitly controlled call recorder. They check the original F32/F64 command path, scalar/empty/axis payload cases, malformed Python arguments, native-error propagation, independent-result metadata, and primary-error preservation when cleanup also fails. This recorder performs no numerical tensor calculation or native execution. A SOURCE pass cannot qualify HIA or Torch behavior.

Real qualification must execute the original native Runtime and Owner separately on both cold images and the pinned Torch child. It must retain raw F32 values, shape/stride/type, first-order VJP, input preservation, complete Owner and event history, refusal atomicity, EOF/exit status, and every failed case. Include None/empty axes, 0/-1 scalar axes, both keepdim values, empty reduced/output extents, transposed/noncontiguous inputs, explicit seeds, accumulation, and release cleanup.

## Installation boundary

Canonical public contract `efb834fdccb5c1a2dc2b74e6a41fba536025bbe6` fixes the old runtime in `runtime_source`, `production_files`, and `installed_package`. Replacing the canonical source without a full public component/checker/contract successor would violate those bindings.

This deliverable therefore remains an explicit candidate copy. First complete the unchanged canonical installation and same-image low-level admission. Copy the complete installed package and profiles; verify the original tensors member against the base identity; replace only that member in the candidate copy; record the whole manifest. Preserve the canonical values module location and all original Runtime admission checks. The existing `continuation/tensor_public_interfaces_v1/native-qualification-v1/run_interfaces.py` provides that loading pattern. A later canonical installation requires its own complete public source binding.

At authoring, only whole-source literal/identity checks have run. CPython controls, HIA/compiler execution, native numerical comparisons, and Torch comparisons remain pending.
