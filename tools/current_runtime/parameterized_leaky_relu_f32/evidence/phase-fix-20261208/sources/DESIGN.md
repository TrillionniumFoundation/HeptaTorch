# Binary64-parameterized native F32 LeakyReLU

## Scope and source lineage

This component extends the exact 927-function parameterized-Hardtanh source
e8ec376f7804e9dee3cc52645394cc5f57b101ab2f11c7847559454526255a8b.
The existing selector 65537 already accepts finite F32 slopes encoded in its
operation word. Selector 65541 adds the original binary64 parameter domain,
including NaNs and infinities. The original entry and all 927 parent inputs
remain pinned.

Wire request: (3, 65541, input_handle, negative_slope_binary64_bits) in the
existing eight-u64 record format. The complete 64-bit selector is matched.
Graph opcode 62 saves the original slope at descriptor byte 176 (node word 22).
The descriptor stays 672 bytes. Only command dispatch, backward dispatch,
saved-input recording, direct-gradient ownership, and incoming-gradient
ownership hooks change. Six functions are added; the projected count is 933.

## Locked semantics observed before implementation

The design probe used CPU Torch 2.15.0+cpu, git
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, AVX2, one thread. It recorded
3,792 cases: 48 binary64 slopes across 79 shape/input-family combinations.
Its report SHA-256 is
e75cf80bd774aa9df9709664ea8f2b2e36028d77ce7da8b9b41c960fc3b62966.
This probe ran Torch only and is not native qualification.

Finite slope magnitudes above the exact binary64 representation of F32_MAX
raise the checked float-conversion error, including for an empty tensor.
There were 474 such forward refusals and no additional backward errors after
an accepted forward. All observed output versions were zero. NaN and infinite
slopes are accepted. Accepted finite parameters convert with round-to-nearest,
ties-to-even. NaN conversion preserves the sign and high payload bits and
sets the quiet bit.

The scalar positive-input branch returns the operand unchanged. Its vector
counterpart multiplies by 1 and therefore quiets a signalling-NaN seed in
backward. On the nonpositive branch, when both multiplicands are NaNs,
scalar lanes select the value operand's payload. In each vectorized group of
16, the first eight select the slope payload and the second eight select the
value payload. Ambiguous equal-payload pairs were excluded from the phase
analysis; no remaining observation contradicted that ordering. The phase
analysis report SHA-256 is
869e930c689c5cee01483e8a2cb4ba53b7624d080bd5ce4dc386c08800d7d4d0.
Zero times infinity produces the observed negative indefinite NaN.

This is compatibility with the recorded locked CPU kernel, not a portable
claim about unspecified NaN payload propagation in other Torch builds.

Primary kernel source:
https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/Activation.cpp

TensorIterator operand order source:
https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/Activation.cpp

The repository's separately locked upstream-source snapshot
31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457 is not the wheel git identity.

## Native design

Forward uses the existing TensorIterator pointwise layout path. Backward
uses saved input values, their version check, an owned incoming contribution,
and the original binary64 slope. The existing checked binary64-to-F32
conversion is source-pinned. It runs even when the element count is zero.
The new phase helper reproduces iterator axis ordering and coalescing from
the actual input/seed strides, skips singleton axes, and returns scalar,
first-eight-vector, or second-eight-vector position. Backward operand order
is input first, incoming gradient second. Forward supplies the input strides
for both logical operands.

The new word function implements NaN selection and invalid multiplication
explicitly in HIA integer operations. Finite arithmetic uses the existing
pinned native F32 multiply. No host numerical implementation is used by the
runtime.

## Validation status at design publication

HIA source and an exact reversible projector are implemented. The initial
cold build and native qualification have not yet been claimed successful.
The final qualification must cover direct leaves, rank 0 through 4, empty
and singleton shapes, large singleton strides, conflicting seed layouts,
retained view gradients, slope preservation, mutation/version failures,
fanout, repeated backward, stale and malformed handles, dtype refusal,
real allocation refusal and rollback, and identical cold builds. The
original 927 integration and prior activation matrices remain separate
required predecessor coverage.
