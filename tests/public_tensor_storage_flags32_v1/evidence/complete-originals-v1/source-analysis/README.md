# MSE Storage allocation and deterministic flags

## Actual result

The fixed PyTorch process completed all 32 cases and 96 complete Tensor snapshots. Every one of the 14 original fields was recorded. Within each of the original eight inputs, all four combinations of deterministic algorithms and deterministic uninitialized-memory fill produced identical complete snapshots. The worker captured the requested state before allocating any Tensor, observed that state after the MSE call, and restored all three original flags. The entire private custody inventory matched before and after execution.

The scalar n=9 results retained a 36-byte Storage. Their first four bytes were the scalar mean or sum; the other 32 bytes were outside the logical scalar. Those bytes remained in the report. The old eight-case reference, its native traffic and its two raw-byte comparison failures are unchanged. The new process does not establish the flags of that historical process.

## Source trace at the fixed PyTorch commit

All links below bind commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. Full-file byte counts, SHA256 digests and Git blob identities are in `upstream-pins.json`. The actual worker reports this d0f2af8 commit. The earlier contextual source lookup used commit 31a77fc9; all six complete files were subsequently read at the actual d0f2af8 commit and verified byte-identical, rather than treating the two commit identities as interchangeable.

1. The [MSE meta and implementation functions](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/Loss.cpp) first create the binary-operation output shape, then resize the result to a scalar for mean or sum. The implementation computes the elementwise loss in a separate TensorIterator output and reduces it into that scalar result. It does not write the remaining elements of the result allocation.
2. The [structured dispatch generator](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torchgen/dest/register_dispatch_key.py) selects the internal `at::detail` empty allocation functions for the CPU dispatch key. Its functional output path calls the generated output allocator directly.
3. These [internal empty allocation functions](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/EmptyTensor.cpp) allocate Storage and set Tensor metadata. The ordinary deterministic fill conditions appear in the [public factory implementations](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TensorFactories.cpp), outside this internal allocation path.
4. The [CPU Storage resize helper](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/Resize.h) resizes an existing allocation only when the requested byte count grows. The [Tensor resize implementation](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/Resize.cpp) separately records the old Storage size for its deterministic growth-fill helper.

This source trace supports why changing the two flags did not change the retained MSE allocation tail in the observed experiment. It does not identify the earlier allocator history or make the particular tail values a general PyTorch promise. It does not show that the contents are stable across fresh processes or allocation histories.

## Implementation consequence

A fix that writes NaNs into the HIA MSE tail solely because both flags are enabled would not follow the observed structured MSE output path. Copying the recorded n=9 tail into HIA would also confuse one allocation history with operation semantics. Both approaches would manufacture a matching result without establishing the correct Storage behavior.

The remaining engineering work is to test allocation and mutation separately: preserve capacity and alias metadata, compare every initialized byte, and use explicitly initialized output buffers when checking that writes leave other Storage elements unchanged. Fresh functional allocations must retain their complete raw observations while their initialization obligations are established from the allocation path. The existing raw eight-case gate remains an honest recorded failure until its contract is resolved; no previously failed row is relabeled here.

This analysis executes no HIA native and grants no new numeric, Storage, original35 or full PyTorch rewrite qualification.
