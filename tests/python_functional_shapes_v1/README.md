# Public functional shape operations

The Python package now exports eight function forms backed by the existing owned HIA Tensor paths:

| Function | Native Tensor operation |
|---|---|
| as_strided(input, size, stride, storage_offset=None) | explicit storage view |
| flatten(input, start_dim=0, end_dim=-1) | native reshape alias or copy |
| permute(input, dims) | native axis permutation |
| reshape(input, shape) | native signed shape inference and alias/copy |
| squeeze(input[, dim]) | native singleton-dimension view |
| t(input) | native scalar/vector/matrix transpose |
| transpose(input, dim0, dim1) | native two-axis transpose |
| unsqueeze(input, dim) | native singleton insertion |

All values, aliases, gradients, allocations and process state remain native. These entry points introduce no Python numerical implementation or new HIA algorithm. They retain the existing Tensor methods' dtype, rank, element and operation bounds.

## Completed finite results

The fixed suite contains 72 numerical/view cases and 18 argument probes. It covers F32/F64/I64/bool values, exact I64 words beyond 2^53, signed zero, scalar and empty geometry, contiguous aliases, noncontiguous copies, explicit/overlapping strides, rank-5 views, unchanged-object flatten, and eight gradient cases. Calls use both positional and keyword input forms.

The actual installed Torch observation executed all 72 cases without a case error. Its complete 30,137-byte case result is SHA256 5cc57b7e1c752782a2b2a26d376f30dc19115ae979e0c8ac53d5bb06a90e22b8. All 72 native result objects match exactly: complete value/gradient bytes, shape, strides, offset, dtype, leaf/gradient flags and storage-sharing relations.

The final native run completed 90 clean process sessions and 776 complete wire frames, with exit 0, complete streams, empty stderr and all ten selected physical inputs unchanged. All 18 argument probes match in outcome or exception type; message-text equality is not claimed. Its supervising process completed in 11.667914009 seconds. The unchanged runner, fixtures, every request/response, complete transport records and both execution versions are preserved.

The baseline lacks all eight public function exports. The first implementation passed all 72 numerical cases but accepted explicit squeeze(dim=None), while Torch raised TypeError. That original result and all 784 frames remain intact. The repaired function distinguishes an omitted dim from explicit None; the unchanged full matrix then passed all 18 probes. The first failed fixture write caused by ENOSPC is also retained as an empty file and a separate failure record.

## Exact runtime and reference scope

The executed HIA image is 13,803,520 bytes / 69b2bb5bab65c6b917da22b7e9f61ba7bf9d07be3ef9fd297d5e6aea73cce39b. Its source is d6669f15cb2d25234434ff8ba48c1bcd2339d5c814adedbf8c528eccaafa2a53. This is the isolated F64 reshape candidate published in commit 9982f03a9a9f01bfe53734df2e58419a7b6debe1. The copied original image/build inputs retain a complete byte identity and separate new physical identity.

The actual reference is Torch 2.15.0+cpu, git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, on H. The separately published tests/f64_reshape_installed_torch_reference_v1 package verifies that all runtime source roots equal target commit 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457; their sole root difference is a lint configuration insertion in pyproject.toml. Selected interpreter, module and extension-loader identities were read before/after and remained unchanged. This is not qualification of the complete installed distribution.

The oracle's nine complete source/input/result/physical-ledger files were read back with exact byte lengths and SHA256. Its complete stdout is 1,533 bytes and stderr is empty, both read to EOF. The original durable job is 1a2941a6196-774e-cb81. Repeated authoritative process-status/wait queries returned SSH deadline errors; the exact unit was later absent from both service scopes. An absent unit's default status properties do not establish the original job's exit code. Its authoritative terminal remains unconfirmed in this packet, independently of the complete numerical observations. All original tool responses are retained. The separate read-only directory-inspection job had a launch-unknown response and no readable remote job directory; it is not treated as a completed inspection.

Source33 admission, original35 qualification, default3844 promotion and the 17 complete subsystem contracts remain open. These finite interface results do not transfer earlier owner-proof admission to this image.

## Restore and replay

From this directory:

    python3 -I -S -B verify.py --output /absolute/new-restoration --replay

The destination must not exist. The reader verifies every encoded part, one complete gzip stream, the complete raw tar and all indexed file bytes and modes, then restores the whole original population. Historical physical identities remain historical. With --replay it executes the unchanged final native runner in new directories using the archived image and complete Python bindings, checks every clean native termination, and compares both complete final result files byte for byte with their preserved originals. It separately rechecks the 72 exact Torch observations and all 18 argument outcomes. It does not rerun Torch or claim a new remote oracle terminal.

The production changes are bindings/python/heptatorch/_functional.py and its public imports in __init__.py. Existing _tensor.py and HIA sources are unchanged by this interface increment.
