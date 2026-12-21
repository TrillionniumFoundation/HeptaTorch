# Dense complex Tensor construction, ranks 0 through 4

This candidate adds complex64/complex128 dense, contiguous, no-gradient Tensor construction to the existing native owner protocol. It changes one complete HIA function and two Python files. It preserves the existing real Tensor paths, the complex scalar arithmetic implementation, resource limits, request framing, and refusal rules for unsupported complex operations.

## Exact candidate

- Parent runtime: 12,027,695 bytes, SHA256 dfa963f4196171850ac710d23aa2652106493438875275e83ebffb610db966c6.
- New runtime: 12,027,038 bytes, SHA256 902d0b4aad6db4500b1e6f0d72de63f4b2d1bab433a1a51f0993b91465572d65.
- New manifest: 5,849 bytes, SHA256 1a984e34b41f52d80008c831aec60da9a06fe9f247ddcd22c93ab455d67d1494.
- New native image: 13,950,976 bytes, SHA256 ff86bbe333432d374c66caf54db42d7d85a9a8f0e4a91e40d179979ffec8636d.
- Actual build receipt: 48,677 bytes, SHA256 2eefbec6cc877f24fcb1ae07178705fe85f793e2f7679febc92bccd621412f61.

The constructor removes only the two scalar-only complex rank guard blocks in scalar_previous_typed_from_wire, reconnecting the original successful rank/flag check directly to its original following block. The complete 9,327-byte validation suffix remains unchanged. Rank <= 4, no complex requires_grad, dimension/product/payload bounds, allocation, initialization, copy, and publication checks remain in place. The complete old/new function, unit27, manifest, and whole-file inverses are included. There are still 3,770 functions; no added helpers, imports, exports, or ABI changes. The source and actual relocation count are 31,409 of 32,768.

Python changes are precisely two files: _tensor.py changes _flatten, _dtype, and _literal; _rankn.py updates the existing rank>4 refusal message. Real values remain a subset of numbers.Complex. Inferred Python complex data selects complex64; explicit complex128 remains available. Unsupported rank>4 and requires_grad remain refused. This does not implement complex autograd or general complex unary, view, reduction, clone, or two-complex-Tensor arithmetic.

## Actual finite observations

| Execution | Preserved result |
|---|---|
| Original 75-case fixture on parent native and original bindings | 22 PASS, 53 FAIL |
| Fixed Torch 2.15.0+cpu reference | 55 of 55 construction cases PASS |
| New canonical75 on new native and new bindings | 75 of 75 PASS; 75 native processes, 1,326 complete frames |
| Full construction wire and Torch comparison | 55 cases, 20 controls, 1,650 exact metadata/value fields; 6,593,808 paired observed bytes |
| New native with original bindings | Original frozen IEEE640 plus forward32/reverse32 all PASS |
| New native with new ten-file bindings | The same IEEE640 plus forward32/reverse32 all PASS |
| One fresh cold build | All 31 compiler processes and one linker process exit 0; original14 limits unchanged |
| Independent complete cold readback | All 66 products, original stack inspector, complete link request and 31,409 relocations checked |

The original75 fixture incorrectly expected status7 for two existing two-complex-Tensor refusal cases. The old native's complete original response frames return status5. A separately generated canonical fixture changes only these two codes to5, before the new candidate execution. All 55 construction inputs and expectations, the other18 controls, and the worker are identical. The original 22/53 report and both failed control observations remain intact. The canonical file's observed physical timestamps and the exact creation request/order are preserved; no retrospective timestamp or original green result is asserted.

The successful construction cases cover both complex dtypes, rank0..4, empty dimensions, nested Python data, real-to-complex literals, from_bytes, direct wire97, zeros/ones/full, dtype inference, two independent allocations, release/audit, logical read slices including4,097 elements, and maximal tested single-command payloads (131,052 complex64 or65,526 complex128 elements). Raw floating-point words include signed zeros, nonfinite values and subnormals. This finite population does not establish every shape, value, or IEEE behavior.

The Torch reference is the existing fixed 2.15.0+cpu / d0f2af8b66b20da4baa50644c0cd3f887a2eae2e installation. Its actual interpreter/module identities and full raw observations are preserved. No reference is recomputed by the public reader. The frozen640 comparison policy remains exact classification/sign and4 ULP for finite values; it does not compare NaN payloads. Constructor raw-byte comparison is separately exact.

## Source and binding identities

The old IEEE640 fixture continues to identify the old bindings as its parent. For the new-bindings regression, explicit subject binding metadata identifies the new ten files. Three worker identity statements and four comparer identity statements are changed with complete before/after files and reversible replacements. All frame/comparison functions, fixtures, tolerances and numerical/lifecycle assertions remain unchanged. Both sets of actual704 records are retained and reported separately.

The public archive contains complete selected source and observation originals, including the failed fixture-writer attempts and the first offline construction reader failure. That first reader assumed every request was HTORCH03; the existing rankN inspection control actually uses HTINSP01/version1. Its successor accepts that header only for the exact recorded opcode96/query2 control. No native process was rerun to fix this reader.

The complete compiler/linker binary outputs, runtime/unit copies, original toolchain copies and certain redundant check-only source products remain in the separate live H custody. Their exact omitted-path inventory is explicit. This source package includes complete build receipts and the full independent product readback report; it does not pretend to contain the omitted native products.

## Public restore and independent offline replay

Run:

    python3 -I -S -B verify.py --output /NEW/restore --restore --replay-observations

The reader verifies every public file, each base64 part, the complete single CRC64 XZ stream and tar, all selected originals with bytes/modes, source/unit/manifest/Python inverses, frozen identity adapters, actual terminal receipts, and all recorded forward/reverse32 frames. It then independently repeats the full constructor55/75 wire comparison and both complete640 differential comparisons from the restored observations. It starts neither native code nor Torch.

To also regenerate all33 candidate source/manifest products and all10 Python files from the exact parent:

    python3 -I -S -B verify.py --output /NEW/source-replay --restore --replay-observations --basis /PARENT/candidate --toolchain /ORIGINAL/toolchain

The parent must match the dfa963 runtime and dc830547 manifest pins enforced by source/generate.py. Use the exact original compiler and linker from the published capacity/IEEE parent input closure; the generator verifies their complete fixed SHA values through the original builder. The public reader itself does not cold compile.

The resulting source report, source bytes and unit products must equal the recorded candidate. Fresh replay identities are kept separate from the original physical ledgers.

## Qualification boundary

This is bounded functional evidence for one candidate and its explicit frontend. Strict paired-build admission, source33, original35, whole-owner induction, default promotion, full complex dtype/operator coverage, and a complete PyTorch rewrite remain false. No numerical qualification is transferred from a previous image.
