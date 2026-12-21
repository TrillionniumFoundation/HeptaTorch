# Complete complex-scalar binary execution evidence

This packet preserves the complete selected source, native products, failures, reference observations, and finite functional executions for the frozen complex-scalar successor. It contains **7,515 original files / 416,444,209 bytes**, captured from nine explicitly frozen directories. The complete tar.xz stream is **44,743,976 bytes**, SHA256 98b6c455a13d9dd301dbc3fcf09a66d5ed57fb086300088de7684f46e8e997c4, split into 683 binary parts.

The complete implementation is in [complex_scalar_binary_source_v1](../complex_scalar_binary_source_v1/README.md), source commit 14c974505cbfc7a6bf8464c2fc9f47dcbebe4f83, integrated by dbe0a711ef3ad7293873c11719609a38f6bbaa7f. The live Python increment and independent public entry are in [tests/python_complex_scalar_v1](../../../tests/python_complex_scalar_v1/README.md), integrated by 69a452f1e13a033d9be847266ef51b96a7b3536a.

## Fixed candidate

| Item | Exact identity |
| --- | --- |
| Runtime | 12,021,645 bytes; SHA256 35fce1ae3495b512a0315de1bb6aaeb727244bff967f48aa5867063238905f88 |
| Source manifest | SHA256 6bdda3fa035b2e2d981461c0fc9667ee8a0e556c66c6ccb6eae7d4022364e8a8 |
| Native ELF | 13,946,880 bytes; SHA256 2150572e4ce3d3daeb1cba162a2156373e93edba5e12889580b35672d4c056bc |
| Complete cold build receipt | 47,964 bytes; SHA256 9f902614dbd2b67cdbf3ecac090bfe649ed8c229564260fe7c85f87e7606ebbb |
| Basis runtime | SHA256 e09291a55a43f16ae2b3ee6e3a18442c8d3862ded9922267fe41896bcaf4b016 |
| Source increment | 20 complete old bodies replaced; 5 helpers added; 2 unchanged whole wrappers moved from unit 27 to unit 28 |
| Partition | 31 units, 3,770 projected functions, 32,722 external calls against the original 32,768 capacity |
| Link request | 17,364,676 complete bytes, reconstructed from the 31 preserved objects |
| Stack | Maximum path 362,544 bytes; required 366,640 including the unchanged 4,096-byte reserve |

The successful cold used the unchanged builder (7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46), compiler (b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f), linker (63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68), and stack inspector (71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92). Durable job 1a295daf77f-d253-12ac completed successfully. Every one of the 32 tool processes exited 0, captured both EOFs, and produced zero stderr. All 37 complete producer input identities remained unchanged. The native executable was subsequently exercised by the finite matrices below; the build receipt itself remains PASS_NATIVE_BUILD_ONLY.

All original limits remain exact: source/object bytes 1,048,576; signatures 256; blocks 2,560; blocks per function 256; instructions 8,192; parameters 16; results 3; objects 64; link bytes 33,554,432; image bytes 16,777,216; stack-path bytes 8,384,512; stack bytes 8,388,608; reserve 4,096. Unit 27's actual object is 1,039,832 bytes. No limit was increased.

## Implemented domain

The increment handles matching-precision, no-AD F32/F64 real Tensors of rank 0 through 4 with one rank-0 complex scalar, in either operand order, for add, subtract, multiply, and divide. Dtype 7 is complex64, packed as little-endian real/imaginary F32 components; dtype 8 is complex128, packed as two little-endian F64 components. Constructor 97 accepts the new complex literal only at rank 0 and without AD. Metadata uses 13 and 96/query 0, values use 98, and release uses 41.

The output has independent owned storage. The tested transpose, offset, scalar, dense, and empty layouts preserve the observed reference geometry. General complex Tensor construction, complex Tensor broadcasting, complex AD, and the remaining complex operators are outside this increment. The refusal paths preserve existing owner/framing prerequisites; neither this packet nor the finite tests establishes a universal ownership or all-command theorem. The component exporter depends on the true dtype width. A low-level store refusal writes to the buffer passed to that helper. The seven complete UA-loop changes and their inverse remain in the source packet.

## Actual functional executions retained

These are separate executions or reference observations. Several matrices reuse cases from earlier increments; the archive also contains complete copied inputs and observations. Do not add the rows into a count of unique overall PyTorch coverage.

| Actual observation | Frozen result | Original root label |
| --- | --- | --- |
| Original unary/layout/mean/extra/shape/flatten/release plus ordinary57 and targeted142 regressions | 322/322 PASS; unchanged assertions and explicit profile/path rebindings | numeric_complex/regressions-v9-v1 |
| Tracked nested F64 views | 24/24 PASS, 24 sessions, 1,626 frames | numeric_complex/nested24-v9-v1 |
| Complex scalar on the right | 32/32 PASS, 32 sessions, 1,560 frames, 1,152 comparisons | root_forward32 |
| Complex scalar on the left | 32/32 PASS, 32 sessions, 1,560 frames, 1,152 comparisons | root_reverse32 |
| Public selection with the new client | 114 cases + 29 controls PASS, 143 sessions, 3,875 frames; 3,460 independent metadata/word/exception comparisons | root_client_selection |
| Unmodified old binary fixture on the new client | 32 real cases and 8 noncomplex controls PASS; exactly four old complex-TypeError expectations FAIL; child exit 1/report FAIL retained | root_legacy_binary |
| New public complex entry | 64/64 PASS, 64 sessions, 3,120 frames; independent response-word binding and 2,304 comparisons | root_python_publication/actual-public-v1 |
| Fixed installed Torch forward and reverse references | 32/32 each; complete outputs and process observations retained | root_torch_forward and root_reverse32/torch-v1 |

The four old rejection rows are add_bad_other_complex, sub_bad_other_complex, mul_bad_other_complex, and div_bad_other_complex. Their original fixture and failed successor execution are unchanged. A separate assessment records that these inputs now produce supported complex results. It does not relabel the old twelve rejection controls as all passing.

The reference reports Torch 2.15.0+cpu, runtime Git version d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. These are finite installed-reference observations, not complete installed-distribution qualification. Raw packed words are preserved. The finite comparisons use the declared F32/F64 tolerances; they do not establish universal IEEE bit equivalence. Interpreter identities and selected library observations are recorded; the archive does not package an entire operating system or Torch installation.

## Failure history remains recoverable

All candidate source checks and all three refused cold attempts remain under originals/numeric_complex.

- Candidate v5: invalid emitted comparx.* spellings reached the original compiler; unit 00 exited 2 with empty stdout/stderr. No final image was produced.
- Candidate v6: the comparison spelling was fixed, but the header/entry parameter-name mismatch was rejected at unit 04 with exit 2 and empty stdout/stderr. No final image was produced.
- Candidate v8: unit 27 exited 3 at the original object-capacity boundary. The earlier 28 compiler outputs and the failed unit's empty streams remain. No final image was produced.
- Candidate v9: runtime bytes were unchanged from v8. Two complete unchanged wrappers were placed in unit 28; the new cold passed within the original capacities.
- The dtype and parameter-name diagnostic compiler inputs/outputs, unit-27 isolated compiler observations, and earlier Python/source-generation exceptions remain separately recoverable.
- ROOT's first public offline reader had a real dtype-value assertion failure. Its original code, streams, and corrected reader execution remain under root_python_publication. This was a reader failure, not a new native numerical failure.

An initial seven-root archive capture completed before two independent review roots were frozen. The published archive is the final nine-root capture. Both capture controllers and terminal records are preserved as packaging evidence. No native or Torch test was rerun to produce either archive.

## Recovery and verification

Run these scripts with a Python 3 interpreter supporting their standard-library modules. Actual publication verification used H's /usr/bin/python3. The readers launch no compiler, native Tensor process, or Torch process.

Verify every compressed part and recover every original byte through the stream without writing a duplicate tree:

~~~sh
python3 -I -S -B restore.py --verify-only --report /new/location/recovery-report.json
~~~

On the original H host, also compare every recovered byte and recorded physical identity with the still-frozen originals:

~~~sh
python3 -I -S -B restore.py --verify-only --compare-originals --report /new/location/original-comparison.json
~~~

Create a fresh complete restored tree, then independently read its source and native products:

~~~sh
python3 -I -S -B restore.py --output /new/location/restored --report /new/location/restoration.json
python3 -I -S -B verify_source_products.py --restored /new/location/restored --output /new/location/products
~~~

The product reader uses the byte-pinned original builder's source checks and stack inspector. It verifies the complete runtime inverse; all 31 old unit body/prefix/order inverses; unchanged whole-function placements; all complete source/object files; all 32 raw compiler/linker stdout/stderr records; exact linker-request reconstruction; the original 14 limits; stack budget; 37 historical producer inputs; all three preserved refused colds; and scoped result receipts. Its --originals option selects the frozen H paths and additionally compares original producer physical identities.

Publication actually ran the complete stream comparison: **7,515/7,515 originals and 416,444,209 bytes matched**, with all 685 archive inputs physically unchanged. It also ran the independent product reader: **31 units, 32 tool records, 343 complete reader inputs, all checks PASS**. Full requests, output streams, reports, and authoritative terminal SDK observations accompany this packet. The diagnostic inventory's oversized stdout is preserved completely in compressed form; it is not confused with a failed numerical run.

Restoration creates new inode/device/time identities. The compressed originals manifest records old identities separately, maps each absolute original path to a relative member, and preserves file modes. The readers reject existing output directories. The archive index binds the complete compressed stream, every part, and the complete originals manifest.

## Directory map and qualification

The nine root labels are numeric_complex, root_forward32, root_reverse32, root_client_selection, root_legacy_binary, root_torch_forward, root_python_publication, root_source87_review, and peer_candidate9_review. The archive index supplies their exact original paths and counts. All original regular files in these frozen roots were captured, including failures and transport sidecars. Newly generated publication transport lock files are not public packet members.

This complete evidence packet supplies the original products and actual execution history explicitly pending in the small source publication. **Default promotion, source33 qualification, original35 qualification, global ownership qualification, and full PyTorch rewrite completion remain false.** No predecessor qualification is transferred to this source.
