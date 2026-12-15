# Six-dtype rank-N logical reductions: opcode 230, version 1

This separate candidate profile extends either exact admitted parent (options2317 by default,
captured2299 as an explicit older input). The
existing extension registry and historical request modes retain their bytes.

A request is one ordinary 64-byte record:

```text
[230, 1, action, input_handle, 0, 0, 0, 0]
```

| Action | Operation | Output | Empty input |
| --- | --- | --- | --- |
| 1 | any | Fresh rank-0 Bool tensor | false |
| 2 | all | Fresh rank-0 Bool tensor | true |
| 3 | count_nonzero | Fresh rank-0 I64 tensor | 0 |

Inputs are live public CPU tensors with dtype codes 0, 1, 2, 4, 5
or 6 (F32, Bool, I64, F64, F16 and BF16), rank 0–64 and geometry admitted by the
existing rank-N validator. This version reduces every logical element. A
zero-stride address contributes once for each logical occurrence. The original
rank, dimension, element-count, storage, offset and transaction limits apply.

The numeric truth helper is inherited unchanged: both signs of floating zero
are false; finite nonzero values, infinities and all NaN encodings are true.
Every nonzero raw Bool byte is true and produces canonical Boolean 1,
including one-element inputs. The pinned upstream scalar copy path also uses
LoadImpl<bool>, which loads an unsigned byte before converting to bool. The
count_nonzero result counts that element once. No floating arithmetic or
conversion is performed. The count fits the inherited maximum element count.

A successful response is `[230, 0, new_handle, 0]`. The result owns one fresh
Storage and Version, has offset 0 and version 0, and retains no input, gradient
or view edge. Read, inspect or release it with opcode 147. Prior same-frame
results use the existing request-local handle-reference mechanism.

Validation runs in this order: version 1, action 1–3 and four zero reserved
words; public handle resolution and complete descriptor validation; public dtype
checks; checked physical traversal; fresh result allocation.
Malformed wire arguments or unsupported dtype state return status 7;
invalid public handles retain status 1; corrupt descriptor/address relationships
retain status 9; allocation failure retains status 3. The whole failed frame
rolls back, including successful earlier records.

Empty tensors take their identities before computing any storage address, so
empty views may have an accepted offset beyond their storage extent. Nonempty
tensors use the live Storage length, byte offset, element width and checked
rank-N logical offset on every read.

Requires-grad inputs admitted by the existing typed public-state validator are
read without attaching history to the Bool/I64 result. Public handles first
pass the unchanged public resolver and ordinary descriptor validator. A rejected
ordinary descriptor is checked by the unchanged read-only opcode211 helper
with action2: it validates the complete typed leaf/view state and view Version
liveness without refreshing the saved view version. Only a live result with
status0 reaches traversal. No global lookup, validator or graph rule changes.

Input descriptor, Storage, Version and autograd metadata remain intact.
Release typed grad leaves and views through opcode211/action4; detached results
use opcode147/action5. The finite harness retains every original predicate and
changes only its typed-leaf cleanup wire to the existing grad-aware release.

Dimension-selective reductions, keepdim, dtype/out variants, devices
and a Python/C++ frontend remain separate contracts. This file specifies an
implementation candidate; it is not a record of native execution.

## Bool scalar source chain

The upstream singleton fast path in [ReduceOps.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/ReduceOps.cpp)
uses copy_. Its CPU [CopyKernel.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/CopyKernel.cpp)
path enters the scalar loop in [Loops.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/Loops.h),
which uses the unsigned-byte-to-bool specialization in [Load.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/headeronly/util/Load.h).
Consequently a noncanonical nonzero input byte is normalized to 1; the copy
expression alone does not establish raw-byte preservation. The reference
snapshot reads original Storage bytes directly so this rule is not applied
silently by the observer. Actual logical230 execution remains required.
