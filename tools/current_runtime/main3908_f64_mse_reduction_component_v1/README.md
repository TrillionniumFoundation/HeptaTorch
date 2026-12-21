# F64 MSE reduction component

This directory contains the SOURCE candidate for `none` and `sum` reductions in the HIA F64 MSE implementation. The existing mean implementation is retained. This component extends the 3991-function image to a 3997-function candidate.

## Files and assembly

`complete-function-component.json` contains the complete before and after bodies for five replacements, the six added function bodies, literal edit descriptions, and inverse checks. `candidate.hepta` is the concatenated eleven-body review corpus. Compile the complete 64-unit source image described by `../main3908_unified_f64_mse_reduction_v1/source-candidate-interface.json`; the eleven-body corpus is not a standalone executable.

Four units change: 19, 49, 53, and 60. The interface retains the complete identity and order of all 64 units, including the 60 unchanged parent units. It also records the complete function order needed to reconstruct the aggregate source.

## Interface and backward behavior

The new command is the eight-word frame `(60121, 1, 1, left, right, reduction, 0, 0)`. Wire reduction values are `none = 0`, `mean = 1`, and `sum = 2`. Internal autograd-node mode values use a different encoding: `mean = 0`, `none = 1`, and `sum = 2`. Consumers must use the encoding for the relevant interface.

The candidate accepts same-shape, contiguous F64 operands of rank zero through four. The `none` result has the input shape and canonical contiguous strides. The `sum` result is scalar. Each result has independent storage and a new version counter. Both operand Saved references participate in backward validation. The new reductions require an explicit same-shape seed unless the output contains one element. The existing mean contribution body remains the implementation for internal mode zero.

## Replaying the finite SOURCE review

The sibling evidence directory `../../../continuation/f64_postscan_v1/mse-reductions-v1/` contains `replay-component.js`, its input, the reviewer, and the complete finite SSA result. The replay helper accepts an identity provider whose `identity(text)` returns all three fields: `blob_sha`, `bytes`, and `sha256`. Supply complete immutable file reads and retain the complete captured result before comparing it with the frozen result. A provider with only byte length and SHA-256 is insufficient for this replay interface.

## Qualification state

The finite SOURCE checks cover the component bodies and interfaces. They do not grant compiler, ELF, stack, runtime, numeric, or Torch-reference qualification. The 3997 compilation and public installation consumers are separate follow-up work. The public API candidate and its CPython adapter controls live in `../../public_tensor_training_f64_mse_reductions_v1/`. The formal operator, derivative, and subsystem acceptance ledger remains unchanged.
