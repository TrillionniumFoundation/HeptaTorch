# Opcode 163: destination-word rank-N fill_

An eight-word command is `[163, 1, 1, handle, scalar_word, 0, 0, 0]` in the existing
HTORCH03 transaction protocol. Every word is a little-endian unsigned 64-bit
protocol word. The success response has opcode 163, the original public Tensor
handle and an empty payload. The transaction's existing error and atomic commit
rules apply.

| Destination dtype | ID | Scalar representation |
| --- | ---: | --- |
| F32 | 0 | Raw IEEE binary32 bits in the low 32 bits |
| Bool | 1 | Exactly 0 or 1 |
| I64 | 2 | All 64 bits, interpreted as the destination's two's-complement integer |
| F64 | 4 | Raw IEEE binary64 bits |
| F16 | 5 | Raw IEEE binary16 bits in the low 16 bits |
| BF16 | 6 | Raw bfloat16 bits in the low 16 bits |

F32 and 16-bit types require unused high scalar bits to be zero. Requests require
CPU, no autograd, a live public handle, bounded valid rank 0–64 geometry and a
Version that can increment. The usual retained-root admission applies to views.
Version, action and reserved fields must match the literal request above.

The kernel first admits the entire logical address set without writing, then
writes the same scalar word to those addresses and increments the shared Version
once. Overlapping logical elements may revisit a physical location; every write
has the same raw word. Empty tensors write no data and still increment Version.

Existing Tensor/Storage/Version identities and shape/stride/offset are preserved.
The HIA operation creates no additional tensor object. Transactional Owner cloning
is a separate enclosing mechanism and may change the Owner's process address.

The scalar word is a typed native primitive input. General Python scalar casting,
tensor-valued fill overloads and device/autograd integration are outside this
standalone protocol's current qualification.
