# Rank-N I64 bitwise operations (opcode 158)

CPU no-gradient `bitwise_and`, `bitwise_or` and `bitwise_xor` accept two I64
tensors of rank 0 through 64. The existing eight-word transactional command is:

```text
(158, 1, action, left_handle, right_handle, 0, 0, 0)
```

Actions 1/2/3 select and/or/xor. The final three words are reserved. Handles may
refer to live public tensors or preceding results in the same frame. Success
returns opcode 158, a newly owned public tensor handle and empty payload;
query/read/release use opcode 147. Each result has independent Storage and
Version even when inputs share storage or use the same handle. Inputs do not
change. All 64 bits participate, including negatives and INT64_MIN.

Checked trailing-dimension broadcasting supports permuted, overlapping and
zero-stride views with offsets. Output shape, strides and physical bytes use
the fixed CPU TensorIterator planner, including repaired huge-empty arithmetic.
Output Storage starts at zero. All tensor operations execute in native HIA.

Validation checks version/action/reserved words, resolves both handles, then
checks dtype/no-gradient admission, shape and allocation. Status 7 denotes
unsupported protocol/dtype/gradient; 1 invalid/stale handle; 2 incompatible or
inadmissible geometry; 3 allocation refusal; 9 internal invariant failure.
Failures restore the complete committed Owner. Small later requests can recover
in the same process after allocation failure.

Existing packet, geometry and memory limits apply. Bool/other integer widths,
non-tensor scalars, mixed promotion, out/in-place variants and accelerators are
outside this opcode. Full PyTorch acceptance remains a separate requirement.
