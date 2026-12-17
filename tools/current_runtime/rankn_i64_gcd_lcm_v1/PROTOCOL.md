# I64 gcd/lcm protocol 60040

Each record has eight u64 words:

`(60040, 1, action, left_handle, right_handle, 0, 0, 0)`

Action 1 is gcd; action 2 is lcm. Both operands must be live I64 tensors. The response has opcode 60040, the fresh result Tensor handle and an empty payload. Metadata and logical bytes use the existing tensor protocol 147. Same-frame references use the original dispatcher reference rules.

The inherited complete admission path validates version, action and reserved words, resolves operands in the existing order, checks I64 dtype and computes rank-N broadcast/default output geometry. The output owns independent Tensor, Storage and Version records. Input metadata, storage and versions are read-only. Allocation and subsequent command failure retain original whole-frame rollback behavior.

## Signed arithmetic

The CPU oracle is Torch `2.15.0+cpu`, git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2. Its gcd source first takes signed absolute values and iterates `a, b = b % a, a` until a is zero. INT64_MIN cannot have a representable positive signed absolute value; returning gcd values can therefore be negative.

The HIA kernel carries all values as u64 bit patterns. At each iteration it computes `abs(b) % abs(a)` with nonzero unsigned divisor and applies the original signed dividend b's sign to that remainder. This emulates the fixed recurrence without a signed MIN/-1 hardware division. gcd(0,0) returns zero. The lcm kernel divides the original left operand by the returned gcd using magnitude and sign, multiplies by the original right operand with 64-bit wrap, then returns the wrapped absolute-value bits. A zero gcd yields zero lcm.

A Torch subprocess that returns normally supplies the expected boundary value. A Torch subprocess that terminates with SIGFPE has no numerical result to match; the safe native signed-remainder policy is observed separately and cannot count toward Torch parity. The boundary gate records the exact input, exit status, stdout, stderr and actual native values for both situations.

## Evidence

The active signed arithmetic has a fixed SHA-256 in `compose.py`. The complete build binder reconstructs the source, verifies every current build object and process through the unchanged application reader, and observes the current ELF identity. It does not transfer the earlier unsigned variant's build hashes or numerical acceptance.

The pinned upstream arithmetic sources are [Math.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/Math.h) and [BinaryOpsKernel.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/BinaryOpsKernel.cpp). The boundary evidence qualifies actual returned values from the fixed build; it does not turn C++ signed-overflow behavior into a general mathematical contract.
