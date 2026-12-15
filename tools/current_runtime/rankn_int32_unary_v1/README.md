# Native signed Int32 unary operations

The existing opcode 157, version 1 and actions 1–4 gain Int32 negation, absolute
value, sign and bitwise inversion. Five complete HIA functions are appended;
rankn_i64_unary_command changes only its validated tensor callee. Every original
header, reserved-word, handle, publication and failure predicate remains.
Every other dtype follows the entire unchanged I64 tensor implementation.

## Exact arithmetic and ownership

Int32 uses dtype 7 and four physical bytes. get4 reads the complete unsigned
32-bit word. Negation reduces modulo 2^32. Absolute value tests bit 31 and keeps
the modular INT_MIN result. Sign yields 0, 1 or 0xffffffff. Inversion uses the
full 32-bit mask. Geometry, strides, counts, handles and wire words stay 64-bit.

The whole existing rankn_f32_binary_available, rankn_f32_binary_store and
rankn_f32_binary_layout functions supply raw four-byte storage/layout handling
without floating-point arithmetic. Their complete original I64 bodies and
explicit source inverses are pinned. The existing four-byte stride comparator
and permutation remain, including their original geometry-overflow policy.

Input admission keeps no-gradient checks and the complete current private
rankn_int32_fill_views_admit policy. Output construction uses the existing
rankn_triidx32_make_descriptor, preserving the original allocation, publication,
Storage, Version and ownership checks.

## Complete source admission

source-edits.json records five complete original-function inverses, three
complete existing raw-helper inverses, the authored dispatch identity, the
entire private constructor and 28 unchanged parent-helper identities.
kernels.hepta contains all five new functions; command.hepta is the full old
command with one changed callee.

patch.py validates all original and derived bytes, SSA and block arity.
Its seven source counterexamples cover truncated/duplicate/unparsed source,
duplicate SSA, branch arity, sign bit and the 32-bit mask.
apply(parent, parent_functions) accepts declared 2360 or 2366 profiles, binds
all complete helpers and the actual private view-policy derivation, audits all
native calls, preserves every other inherited function, and reverses every
emitted source byte to the entire parent.

The caller must reconstruct the full parent independently. Function count alone
does not admit the parent. A complete cold builder and exact artifact binder are
required for execution.

## Required numerical qualification

The source workflow executes only preflight. The final ELF must run both the
complete original I64 suite and full Int32 adaptation: all 1,295 inputs and
5,180 operations per dtype, original large empty geometries and refusals,
complete logical and physical outputs, actual memory-limit failures and
same-process recovery, full raw replay and corruption controls. The pinned
actual Torch reference and parent-image regressions remain required.
