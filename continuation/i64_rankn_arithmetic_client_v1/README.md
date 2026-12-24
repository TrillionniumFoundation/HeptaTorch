# Public rank-N I64 add, subtract and multiply

The current fourteen-file client already exposes the three operations, but its Tensor/Tensor `_binary` path refuses an operand marked `_rankn`. The HIA default-layout operation 150 already implements actions 1, 2 and 3. This increment replaces that one refusal with a call to the existing `_i64_binary(150, operation, other, reverse)` transport helper.

## Exact change

Only `Tensor._binary` in `heptatorch/_tensor.py` changes. The full file shrinks by 19 bytes. The other thirteen complete client files are identical. There are no added Python callables or HIA functions. The original low-rank Tensor opcode 103, scalar arithmetic, mixed-dtype, floating, complex and nondefault-alpha paths remain byte-identical. The new route retains the helper's session, handle, I64 and untracked-operand checks and uses its rank-N result wrapper. Reflected operand order reaches the native command unchanged.

## Execution

`apply_client.py` binds every original client file, the complete candidate and the literal delta. It compiles all original/final modules, verifies every unchanged callable, executes the original eight-operation 396-control population before and after, and requires both results to match. It then executes 56 baseline arithmetic controls and 101 candidate controls, including all four rank-flag pairs, module functions, methods, operators, reflected methods, original native error identity, same-process SOURCE continuation, and unchanged scalar/nondefault-alpha refusals. Four targeted routing mutations must be rejected.

The dedicated ARM workflow executes isolated CPython 3.12. It preserves all output files, the full report and both process streams, with the original 600-second process bound and the existing two-megabyte complete-file console emitter. These are protocol-routing SOURCE fixtures. They do not execute HIA or Torch or qualify numerical outputs.

## Native follow-up

The unified I64 native pipeline retains its existing final client14 and eight-operation population. This candidate is a separate successor. Its numerical gate must install this exact successor client14 against the same actual two-cold image and compare public add/sub/mul to the independent fixed Torch reference. The existing full div/rem reference includes 33 original add/sub/mul observations across eleven cases; those observations can supply the reference inputs, but the new public calls must actually run and retain their own transport and Owner evidence.

Current state: complete source candidate; actual CPython result and public native comparisons pending. Whole-PyTorch acceptance remains unresolved.
