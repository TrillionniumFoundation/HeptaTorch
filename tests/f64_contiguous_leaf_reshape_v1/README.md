# Finite native F64 reshape checks

`run_native.py` is the exact executed 20-case focused suite. It checks values,
alias metadata, scalar and empty geometry, negative flatten dimensions, inferred
reshape dimensions, the 256-element boundary, F64 seed precision, clone chains,
repeated backward accumulation, parent lifetime, special forward bits, and
existing caller/capability refusals. Expected gradients are the coordinate
identity map. This suite does not execute Torch.

The candidate outcome is **19/20**, with `clone-parent-release` failing at explicit
`parent.release()` (opcode 41, status 9), before backward. Its original failed
trace has 15 frames and native exit -15 from exception cleanup; it does not have
clean EOF or a post-close binary pin. Those facts remain intact.

Four additional observation sessions distinguish that failure from a newly
introduced reshape regression. The old image releases a clone without a view
normally. The old image with an `as_strided` view, the new image with an
`as_strided` view, and the new image with a reshape view all return status 9 on
explicit clone release. After catching that refusal, values remain readable,
backward returns the exact weighted leaf gradient, audit succeeds, and each
session closes cleanly. These observations do not replace the failed case.

The unchanged existing flatten suite passes 46/46 on the new image, including
its formerly failing F64 leaf case. The unchanged shape suite passes 68/68.
Their actual executed originals and every success/failure frame are in the report
archive. Existing tests and all previous failure records remain untouched.

```sh
python -I -S -B tests/f64_contiguous_leaf_reshape_v1/run_native.py \
  --binary NATIVE_IMAGE --sha256 EXPECTED_IMAGE_SHA256 \
  --bindings bindings/python --output NEW_RESULT_DIRECTORY
```

No source33, original35, independent Torch interoperability, full-contract, or
default-image acceptance is implied by these finite checks.
