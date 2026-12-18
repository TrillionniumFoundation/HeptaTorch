# Original FE Owner geometry on the actual 3397 source

The a38 source reaches the complete `so_tensor_live` path while checking a
typed gradient structure. The predecessor FE source proof represented only
the Tensor row's index and flags, so it rejected the newly reached Storage
token read. This package extends that source model to the original complete
Tensor, Storage and Version row semantics and all 84 descriptor fields.

The handles, row addresses, descriptor address and extent remain symbolic.
Their values come from the original allocation and generation-preserving
retirement contracts. The entire original allocator, slot operations,
Storage/Version readers and state-size predicate are checked against the
canonical bodies. The actual changed Tensor liveness body executes in full.
No reader is permitted to invent a successful liveness return or execute a
mutator as a read.

The actual geometry also reaches checked unsigned division and remainder.
A private guard derivation adds these two operations for concrete u64 inputs
with positive divisor. Its entire source reverses to the frozen shared guard;
the shared file and original partition implementation remain unchanged.
`check_arithmetic.py` covers 16 boundary results and rejects 12 unsupported
argument domains, including zero divisors, out-of-range values and opaque
operands.

## Verified scope

The independent complete source run exited 0 with both streams at EOF and
empty stderr. It preserved all 99 selected functions (97 aggregate plus two
linked), the 88 unchanged and nine changed aggregate bodies, all 1,172 guard
cases and 1,460 accounted original combinations. All 1,604 explored leaves
finished; no branch was discarded. The complete report is stored losslessly
in `reports/fe3397_owner_model_r151_v1/source-proof` with a full-byte index.

`derive.py` appends 13 model edits to the existing 53-edit domain inverse and
one dependency-identity edit to the existing nine-edit route inverse. Both
the immediate predecessor and the complete historical original sources are
restored byte for byte. Existing original numeric, all-eight-table Owner and
84-word promotion-tombstone predicates remain required on the new native
image. This is source admission only; it does not claim a new native FE pass,
full original35 qualification or completion of the full PyTorch rewrite.
