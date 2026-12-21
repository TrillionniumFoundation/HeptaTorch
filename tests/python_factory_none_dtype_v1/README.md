# zeros/ones: explicit dtype=None follows the floating default

The live Python TensorSession now maps an explicit None to its supported float32 default before calling full. Previously the integer fill value selected int64; requires_grad=True then raised TypeError. Only the zeros and ones method bodies change in this increment. Tensor arithmetic and storage remain HIA native.

## Actual independent comparison

| Fixed population | Original binding | Corrected binding |
|---|---:|---:|
| All 44 cases against the fixed Torch reference | 28 match, 16 differ | 44 match, 0 differ |
| Explicit None, no gradient | 8 incorrect integer dtypes | 8 exact matches |
| Explicit None, requires_grad=True | 8 TypeError observations | 8 exact matches |
| Other 28 controls | 28 exact matches | 28 exact matches |

The fixed cases include zeros and ones, scalar, (2,3), empty (0,3), and (1,1,2,3) shapes; omitted and None dtype with both gradient flags; and explicit float32, float64, int64, bool, complex64, complex128. The reference is Torch 2.15.0+cpu at d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, with its interpreter and modules pinned before execution.

The native population used the reconstructed 13,950,976-byte ff86bbe333432d374c66caf54db42d7d85a9a8f0e4a91e40d179979ffec8636d executable, from the 902d0b4aad6db4500b1e6f0d72de63f4b2d1bab433a1a51f0993b91465572d65 dense complex construction source. This frontend fix changes no HIA body or image.

The complete independent reader checked 88 actual native sessions, 488 request/response frames, 139,552 paired wire bytes, and 484 compared metadata/value fields. Raw values are compared exactly, including complex components; no floating tolerance is used. Both old failure observations and the complete successful candidate observations are retained.

## Portable offline replay

From a checkout, run:

    python3 -I -S -B tests/python_factory_none_dtype_v1/verify.py --output /NEW/absolute/factory-replay

The output must be new and outside this package. Python 3.11+ and its standard library are sufficient. The reader verifies every package file and complete archive, restores all original task files, verifies the exact two-method inverse and all ten old/new binding files, checks the five actual job receipts, and independently repeats the complete wire and Torch comparison. It launches only the Python comparer; it starts neither native code nor Torch. The resulting comparison report must be byte-identical to recorded-comparison.json.

run.py and fixture.json are the actual frozen capture source and cases. config.recorded.json and prepare.recorded.py preserve the original absolute execution paths; they are historical inputs, not a ready-made configuration for a different machine. All three complete captures, including their exact executed sources, ten-file binding copies, binary identities, physical input records, responses, stdout/stderr, and terminal metadata are inside the archive.

## Scope

This verifies the listed factory behavior with the current float32 default on CPU ranks 0..4. A mutable global default dtype, complete complex autograd, every rank/device/layout, default runtime promotion, and full PyTorch replacement remain outside this finite result. The main runtime default remains 3844 / HTOPT067.
