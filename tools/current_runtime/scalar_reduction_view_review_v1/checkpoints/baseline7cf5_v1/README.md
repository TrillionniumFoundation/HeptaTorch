# Frozen scalar reduction/view lifecycle matrix

Eight cases use F64 sum or mean followed by a public view. The same runner, binding bytes and exact rational expectations will be used on the successor image. Local Torch is absent; these expectations are independent arithmetic, not a claimed Torch run.

| Variant | Forward shape | Seed | Sum input gradient | Mean input gradient |
| --- | --- | --- | --- | --- |
| unsqueeze, retain output and reduction, repeat backward | (1,) | 6 | 6 then 12 per input | 2 then 4 per input |
| reshape, release reduction | (1, 1) | 10 | 10 per input | 2 per input |
| overlapping one-element alias | (2, 2), strides (0, 0) | [1, 2, 3, 6] | 12 per input | 4 per input |
| three unsqueezes, release reduction and intermediate views | (1, 1, 1) | 5 | 5 per input | 1 per input |

The overlap case maps all four outputs to the same scalar, so its incoming gradient is 12. Mean subsequently divides this by its three input values. Retained reduction gradients receive that incoming total; retained output gradients preserve the original explicit seed, and repeated backward accumulates it. The runner checks seed identity, bytes, metadata and absent seed gradient, the original input values, all resulting gradients, and native audits.

The 7cf5 baseline is FAIL, 0/8: six cases refuse their first unsqueeze or reshape with status7; the two overlapping as_strided cases refuse with status5. All eight failures are collected without aborting the native processes. All eight audits after refusal succeed; 88 complete frames, eight normal native exits, and the outer exit1 with both EOFs are preserved. No HIA or default entry was changed.

## Recover this failing baseline

From the repository root:

~~~sh
python3 -I -S -B tools/current_runtime/scalar_reduction_view_review_v1/checkpoints/baseline7cf5_v1/recover.py --output /absolute/new/recovery
~~~

This restores all 66 originals (283,801 bytes) and checks the compressed and decompressed archive, every member and original mode, the reconstructed rational matrix, all 88 native frames and all original terminal records. A successful reader exit means the recorded FAIL was recovered correctly; it does not promote any of the eight cases to PASS.

The original executed runner, all six binding files, frozen oracle and full raw streams are inside the archive. The native 7cf5 image is an external implementation input, identified by its complete SHA and byte count. Restored files have new physical identities. The baseline's actual native/outer identities remain recorded as original observations.

Data recovery ran independently in 0.26911418 seconds with exit0, both EOFs and no stderr. The original native test remains exit1, zero of eight passed. No Torch, compiler or live native process is executed by this reader.
