# CopyBackward F32 execution checkpoint

This checkpoint records a real HIA CopyBackward candidate on the cumulative paired-multiplication and copy-forward source. It is **21 of 22 strict PyTorch comparison cases passing**, with the remaining case explicitly open.

## Recorded candidate

- Image: `f7958674d83e880f646aa6bf825dc87e6031a5dd40c6a23b2544d9bca140b06e`, 15,122,432 bytes.
- Runtime: `fd593a86f43b156678720e8684b6a2157378e586e75dc7f298d5d97b1f903579`, 13,189,771 bytes.
- 3,985 functions, 42 source units, 42 actual native compilations plus one native link, 32,571 external calls, 197 remaining relocation slots. The original 14 limits are unchanged.
- The complete 60-file forward transformation and inverse were executed. All 13 client modules and every existing function owner position remain unchanged relative to the 3,979-function basis.
- The candidate adds six functions and changes six complete functions. Each before/after body and all exact native-build inputs are retained.

## Actual comparison and remaining gap

The frozen reference is actual PyTorch 2.15.0+cpu. All 22 cases pass numerical comparisons, complete physical-owner/lifetime checks, and full wire/owner replay in the recorded native run. Strict comparison passes 21 cases. The remaining `f32-copyad-same-root` case reports gradient Version 2 where PyTorch reports Version 0; no expected value or tolerance has been changed.

The reference covers tracked sources, rebasing nonleaf destinations when the source is untracked, both parents requiring gradients, self-copy, broadcasting, noncontiguous source/destination layouts, empty tensors, retained gradients, released public source handles, repeated linear backward, value-dependent source/destination graphs, rank 4, scalars, and negative-zero seeds.

The graph uses the old destination as edge 0 and the source as edge 1. Self-copy retains both references to the same captured history. Upgrading an untracked destination advances the graph ordering epoch. The candidate audits the recorded graph before mutating payload bytes.

The current copy-specific merge/version prototype is not final. The same-root diagnostic identified that the source contribution must preserve incoming-gradient alias ownership. A separate alias correction is being developed; **it has no qualification in this checkpoint**.

F64 CopyBackward and tracked-view CopySlices remain open. The earlier 3,979-function broad regressions do not confer qualification on this new image. This checkpoint is not a complete PyTorch rewrite, a default-runtime promotion, or an all-tests-pass release.

## Contents and integrity

`RECORDS.json` lists every logical file and its exact byte count and SHA-256. Files are stored as bounded UTF-8 parts so that every Git blob can be fetched and compared completely. JSON execution reports are preserved byte-for-byte; large unsigned owner words are not parsed and reserialized.

Restore all records with:

```sh
python3 -I -S -B restore_records.py --records-sha256 b26f4a6b0c50d041beac525af23b27f2a67d6974046faf0d4d05588c5cc5e662 --output /absolute/new/records
```

The restored tree contains the exact source controller/request, all whole-function patches, original builder and cold driver, expected source60/inverse pins, immutable Torch/native probes and owner observers, complete reference/native/source/build JSON reports, the 2/22 and 8/22 earlier failures, and the actual Torch graph diagnostic.

This is an execution/source checkpoint. Native binaries and raw stream sidecars remain at the exact recorded host paths. It does not claim that all external execution artifacts are inside Git. Re-running the recorded source controller requires the frozen external 60-file basis at the request's path or a separately verified relocation of that basis; this package does not pretend that basis is a Git checkout. The controller checks all 60 byte pins before applying any source change.

The authoritative process states were re-read after the service recovered. Both jobs are complete, durable and terminal: the cold source/build job exited 0, and the strict 21/22 comparison job exited 1 with its failure preserved. The complete status records and job identities are retained in `execution-status/` and `CHECKPOINT.json`. No uncertain execution was restarted with a new idempotency key.

Reference implementation review: [PyTorch CopyBackwards](https://github.com/pytorch/pytorch/blob/main/torch/csrc/autograd/functions/tensor.cpp) and [PyTorch InputBuffer](https://github.com/pytorch/pytorch/blob/main/torch/csrc/autograd/input_buffer.cpp). The actual fixed 2.15.0 reference run is the comparison authority.
