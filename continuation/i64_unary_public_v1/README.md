# I64 unary public client candidate

This independent client14 successor exposes existing HIA opcode 157. It is based on the complete rankN arithmetic client `23277048db2571aef9cbadeb252552b9c654dbb6` and its thirteen unchanged companion files. It does not alter the fixed fourteen files of the currently queued I64 joint job.

## Behavior

| Public entry | Selected native operation | Scope |
| --- | --- | --- |
| `neg()`, `Tensor.neg()`, unary `-` | 157 / version 1 / action 1 | Existing rankN I64 handles only; all low-rank neg routes retain opcode 3 and the original operation 6 or complex operation 60123. |
| `abs()`, `absolute()`, corresponding methods and `abs(t)` | 157 / version 1 / action 2 | Existing rankN I64 handles only; low-rank abs retains opcode 3 / operation 26. |
| `sign()`, `Tensor.sign()` | 157 / version 1 / action 3 | Untracked I64 tensors. |
| `bitwise_not()`, `Tensor.bitwise_not()`, `~tensor` | 157 / version 1 / action 4 | Untracked I64 tensors. |

The original opcode 157 implementation already validates version 1, actions 1 through 4, four zero reserved words, a valid original Tensor handle, dtype 2, and zero gradient state. The command returns a fresh rankN-capable public Tensor handle. This candidate changes no HIA function, layout algorithm, integer calculation, allocator or transaction.

The existing low-rank neg/abs kernels are retained. The complete nine-function historical extraction includes their original `half_sign_previous_unary` and `wide_neg_tensor` routes. Seven current unary/dispatch/callee functions are checked against two whole original HIA source units.

## Selection boundary

The original Tensor has no cached dtype field. Neg already reads its dtype; the candidate reuses that result to select only rankN I64. Low-rank abs performs no new metadata read. RankN abs now reads dtype before selecting I64 action 2 or the original opcode 3 / operation 26. This additional rankN selection read is explicit; the candidate does not claim an identical rankN non-I64 metadata trace.

The existing `_unary`, `_binary`, `_i64_binary`, low-rank behavior, old aliases and all eleven other client files remain unchanged. The complete literal inverse restores every byte of the parent. Only `Tensor.__neg__` and `Tensor.abs` change among existing callables; four methods and two top-level functions are added.

New sign and inverse entries are limited to untracked I64. Other PyTorch unary dtype domains, out/in-place forms, numeric error-message equivalence and complete PyTorch compatibility are not claimed.

## Actual SOURCE entry

```sh
python3.12 -I -S -B continuation/i64_unary_public_v1/apply_client.py \
  --repository "$CURRENT_ROOT" \
  --input "$CURRENT_ROOT/continuation/i64_unary_public_v1/input.json" \
  --input-sha256 c474e69f00e6eaa1ecd1010eb7516b72dd80b6f526798ac66cab65cec7550b82 \
  --output "$FRESH_OUTPUT"
```

The output must be a fresh directory outside the checkout. The program writes all fourteen candidate files under `client14/`, rereads their complete contents, checks the exact inventory, and retains `report.json`. It uses the original whole-file/stat custody utility; every fixed source and output must be a stable regular single-link file.

When actually run, the SOURCE program imports and compiles all fourteen original and candidate modules. It runs the unchanged 396 eight-operation controls and 101 current arithmetic controls on both endpoints. The unary checks cover 166 original observations, 361 candidate observations, eighty exactly equal low-rank traces, native exception-object propagation, closed/released inputs, dtype/gradient guards, all four commands through the actual retained encoder, and sixteen independently changed client variants.

The SOURCE transport is deliberately synthetic and produces no numerical answer. Its result cannot qualify HIA or Torch. The persisted current native-image and actual Torch comparison remain pending.

## Review status

Hosted JavaScript construction review executed 238 assertions over 28 whole immutable files totaling 1,113,238 bytes. It checked all six forward/inverse literal groups and original HIA source identities. The sealed reviewer was reloaded and reproduced its complete result. This is a source-construction result, not a CPython or native test result.

Replay interface:

```javascript
const replay = Function(reviewerSource + "; return reviewI64UnaryPublic;")();
const result = await replay(H, IO, inputPin);
```

The full input pin, reviewer pin, result and publication list are in the READY file. A future native job must independently test the changed public routes against actual Torch using the same current image, with original Owner/Storage snapshots, all outputs and releases retained. No earlier runtime's numerical qualification is transferred.
