# Ordinary real Tensor and complex scalar arithmetic

This source-only increment adds native complex-scalar promotion for add, sub, mul and div on a no-AD float32 or float64 Tensor of rank 0 through 4. It preserves the complete e092 source as the basis and changes 20 complete old functions, adds five helpers and moves two unchanged complete entry wrappers between existing units.

The new native image was actually built and exercised. This packet publishes the complete source change, the original producer, a portable source materializer, whole runtime and 31-unit inverse checks, the actual build receipt and bounded result receipts. The complete compiler products, executable, failed attempts, native streams and reference originals are being retained in a separate evidence packet. A source receipt or a finite result count is not a substitute for those originals.

No default image, original source33 predicate, original35 gate or global owner qualification changes. This is one cold build, not a strict producer pair. Native/Torch observations remain finite and do not establish universal IEEE equivalence.

## Identities

| Item | Bytes | SHA-256 |
| --- | ---: | --- |
| Basis runtime | 11,972,470 | e09291a55a43f16ae2b3ee6e3a18442c8d3862ded9922267fe41896bcaf4b016 |
| Basis manifest | 8,168 | 3846566e1010962dc74951e2160e25e8e646232a6d19f0e4ac87b42f8e31a4cd |
| Candidate runtime | 12,021,645 | 35fce1ae3495b512a0315de1bb6aaeb727244bff967f48aa5867063238905f88 |
| Candidate manifest | See reference/candidate-manifest.json | 6bdda3fa035b2e2d981461c0fc9667ee8a0e556c66c6ccb6eae7d4022364e8a8 |
| Actual cold ELF | 13,946,880 | 2150572e4ce3d3daeb1cba162a2156373e93edba5e12889580b35672d4c056bc |
| Actual build receipt | 47,964 | 9f902614dbd2b67cdbf3ecac090bfe649ed8c229564260fe7c85f87e7606ebbb |

The basis source is the output of [unary57_saved_retained_prefix_v1](../unary57_saved_retained_prefix_v1/README.md), already published at commit 464b45ff078c4c9b838e94ab3b2c83ec1c945156. That earlier materializer starts from the complete f64_nested_view_ad_v1 source. Restore or materialize those fixed inputs first; restored files acquire new physical identities.

## Reconstruct the complete source

Use a fresh output directory and the complete e092 source directory containing runtime.hepta, manifest.json and the original 31 unit files:

```sh
python3 -I -S -B tools/current_runtime/complex_scalar_binary_source_v1/materialize.py \
  --basis-source /absolute/path/to/e092/tools/current_runtime/source \
  --output /absolute/path/to/new-complex-candidate
```

The materializer binds the original builder and inspector in reference/, verifies the exact basis and original build receipt, loads the complete frozen change request, verifies all old bodies and new hashes, reconstructs the full runtime and all 31 units, and runs the unchanged original source checker. It also checks the candidate manifest byte for byte, every whole runtime inverse, each changed unit's whole inverse, unchanged definitions, the existing module DAG, original limits, emitted instruction names and declaration/entry parameters. It starts no compiler, native executable or Torch.

source-request.json.gz is the exact original 581,758-byte request, losslessly compressed; its raw SHA-256 is c579437af85d7ec912cb6ecc56568583c4b31392094e886de1825cd228c17b13. All 20 old/new bodies and five added bodies are also individually readable in delta/. The actual hardcoded producer remains in producer/generate-v9.py. materializer-derivation.json describes the portable reader's data-driven derivation. A new public materialization is executed and compared against every nondynamic production candidate file before this packet is frozen.

## Native ABI and supported path

| Native dtype | Meaning | Element width | Wire/value format |
| --- | --- | ---: | --- |
| 7 | complex64 | 8 bytes | little-endian real f32, then imaginary f32 |
| 8 | complex128 | 16 bytes | little-endian real f64, then imaginary f64 |

Old dtype codes 0 through 6 retain their meanings. Opcode 97 accepts a new complex literal only at rank zero with requires-grad false and the original payload/shape checks. Opcode 2 accepts one such literal and one matching-precision no-AD real Tensor. Both operand orders are supported. Result storage is independently owned; shape and ordinary dense/permuted layout follow the existing pointwise layout policy. Metadata uses opcodes 13 and 96/query0, values use opcode 98, and release uses 41. Logical complex elements are copied as two component words.

This does not add complex AD, general complex Tensor broadcasting, non-scalar complex construction, rank-N complex construction or all complex operators. The Python integration is separately owned and published. It must use this candidate image before enabling the new dtype route.

The old four argument controls named add/sub/mul/div_bad_other_complex expected TypeError. Those historical fixtures and executions remain unchanged. The positive successor intentionally accepts the same four inputs. It must not be reported as passing all 12 historical rejection controls.

## Complete source boundary

The five helpers implement component arithmetic, full-element address validation, scalar/real binary selection and output, paired values export, and selected public-command refusal. Real operands delegate to the unchanged existing binary path.

Seven active UA loop families and command are guarded. Unsupported selected complex arguments are refused before the old dispatch; the original frame/owner checks and dispatch bodies remain. tget/tset refuse complex elements before their legacy one-word paths. typed_load/typed_store retain their old loops after a width-at-most-eight guard. The three actual values-export bodies call the paired helper. The complete global dtype-audit body changes only its upper dtype bound from six to eight; all other checks remain.

The export helper assumes its width argument is the caller's actual dtype_width result. The word-store width guard alone is not an owner-status theorem: the passed buffer can be a reply buffer. The command guards, one-word Tensor refusals and paired export wiring remain necessary. The finite opcode map and ordinary valid-owner execution premises do not constitute arbitrary-owner or exhaustive all-command proof. The independent bounded peer review records these conditions.

## Resource limits and preserved failures

The candidate has 3,770 functions and 32,722 external calls under the existing 32,768 bound. All 31 units and all 14 original limits remain. Unit 03 remains at 8,177 instructions. Unit 27 produces 1,039,832 bytes under the original 1,048,576-byte object limit; unit 28 produces 784,320 bytes. The measured longest stack path is 362,544 bytes.

The unchanged publicstorage_entry_v1 and publicinspect_entry_v1 wrappers move from unit 27 to 28. Their full bodies are in moved/, and all exports/imports are reconstructed and inverted. complex_export_element_v1 is located with its existing primitive providers in unit 05. No runtime body changes as a result of these moves.

Earlier failures remain: an overbroad Python alias replacement emitted invalid comparx instructions; a declaration/entry-name mismatch then blocked unit 04; and the whole unit 27 returned compiler exit 3 with empty streams near its original object bound. Each helper compiled separately; the remaining unit compiled to 1,040,608 bytes with both helper bodies external. The complete-function placement change then produced the successful 1,039,832-byte unit. Each failed cold and diagnostic is separate from the successful v9 build. The original compiler/linker and limits were never raised or replaced.

## Finite actual results

The actual v9 cold completed 32 tool processes with exit zero, both EOFs and zero tool stderr; 37 producer inputs retained their complete physical identities. The controller took 12.6709 seconds. These are build-only facts until the separate actual native runs.

Unchanged old runners on this exact image passed:

- unary7, retained-layout4, mean41, extra6 and release34/focused20/flatten46/shape68: 226/226;
- ordinary57 owner/request matrix: 36/36;
- original targeted142 matrix: 60/60, 160 requested calls;
- nested F64 view/release/backward matrix: 24/24, 24 sessions and 1,626 frames.

The first seven populations completed together with 322/322 in 12.6829 seconds. The nested24 controller completed in 4.8431 seconds. Original and copied input bytes/physical identities and the candidate image remained unchanged.

The root's fixed Torch reference and new frontend ran 32 forward and 32 reflected complex cases: 64/64, 64 sessions, 3,120 native frames and 2,304 comparisons. Both ordinary precision modes, scalar/vector, transpose/offset and empty geometries were exercised, including noncommutative subtraction/division. These use the installed fixed Torch 2.15.0+cpu reference at d0f2af8b..., not a new full strict-interoperability qualification.

Full raw runtime evidence follows separately; source33, original35, arbitrary-owner qualification, default promotion and full PyTorch completion remain false.
