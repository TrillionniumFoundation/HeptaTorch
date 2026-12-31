# Capacity metadata cost: complete same-input diagnostic

This package preserves the complete local diagnostic after the successful candidate application CI. It does not modify the canonical PROFILE or grant new SOURCE/application qualification.

## What executed

Both exact same-run images replayed every original copy112 request stream twice, alternating AB/BA by case and round. All 448 native processes exited zero with empty stderr and whole responses exactly equal to the original captured responses: 215,640 frames in total. The worker completed in 281.464 seconds; the recorded outer process completed in 281.669 seconds, within the 330/420-second bounds. The original one-pair preflight and its original records are also retained.

The local diagnostic used Nice 19 and a 4 GiB address-space limit. It did not claim an aggregate cgroup memory observation. The input ZIP remains the exact successful run 52901716347 artifact 18303779201, 73,749,709 bytes / aa983c58398ea032710c6a401c5f42209aa1ff1ee4ff4644e41dd6b3d67725cd.

## Dynamic cost and uncertainty

| Measure | Baseline | Capacity candidate |
|---|---:|---:|
| Native processes | 224 | 224 |
| Complete frames | 107,820 | 107,820 |
| Sum process CPU seconds | 135.060885 | 127.694285 |
| Sum elapsed seconds | 144.078504 | 135.264348 |
| Metadata-path assignments | 246 | 528 |
| Metadata getw calls | 61 | 61 |
| Logical metadata bytes read | 488 | 488 |
| Machine function bytes | 10,496 | 5,652 |
| Decoded function frame bytes | 5,344 | 3,104 |
| Global required stack bytes | 467,856 | 467,856 |

Aggregate CPU was 5.45% lower and aggregate elapsed time 6.12% lower for the candidate in this diagnostic. This is an observation, not a causal speedup claim. Individual pair CPU ratios range from 0.2446 to 4.0484; 14 cases exceeded a 1.10 ratio in both rounds. The median ratio of the two-round case totals is 1.0329. This dispersion does not exclude a local or workload-specific regression. Complete per-pair and per-case data are included, rather than selecting favorable cases.

The fixed metadata loop adds 282 executed assignments on that path and 41 control transfers. It preserves the exact ordered 61 reads, skip at offset 576, wraparound address arithmetic, final predicate and every trap prefix. The existing complete 4,271 semantic observations are re-read here; their helper bodies were explicit external cuts, not claimed as freshly executed full bodies.

All wait4 maxrss values share a 74,052 KiB high-water floor. These original values remain unchanged in the records, but are not interpreted as an independently measured native peak. The earlier preflight has the same fork accounting limitation. The proven memory change is the smaller decoded function frame; no additional getw or allocation is introduced by the source transformation.

This replay isolates the original wire workload from Python Tensor and Owner capture overhead. It cannot replace complete application qualification, native memory-resource tests or subsequent combined Owner/capacity validation.

## Full raw custody

ARCHIVE_NATIVE_COST.py stores every observed stdout/stderr and JSON record, including all 448 main samples, the original two preflight samples, both original process records, and the independently executed analysis. Exact duplicate contents are shared only after full-byte equality. MANIFEST.json and COMPLETE_ORIGINAL_VERSIONS.json retain the whole member mapping and before/after local versions. The single zlib stream is fully decoded, its exact end checked, and all member hashes independently checked by the archiver.

The custody has 1,369 original files / 51,947,914 bytes, 578 unique contents / 13,717,162 bytes, in a 14,043,148-byte container / b6ffd4f67a7de5eea8550608f4f75483abbac30bef7319aa5342a7f7a4394422. The single compressed envelope is 388,333 bytes / 3ef66c1889a9f383acda44e51a13a0b67beb487c38c50a43f8a81eae84c83301. Images and requests reference the exact original CI artifact and were re-read and compared in full by ANALYZE_NATIVE_COST.py.

The benchmark source v1, v2 and complete nine-edit source inverse are preserved. Original observations were not rewritten when the accounting limitation became clear. Subsequent composition is limited to Owner v9 plus this exact capacity change; v10 and integer-classification changes are outside this candidate.
