# Owned cast graphs and saved view metadata

This complete source candidate joins the V6 cast storage-span and rank-N view changes, the explicit R48 native cast projection, and six HIA graph/lifetime functions. It contains 4,442 runtime functions in the original 64 units, with all 14 original build limits retained.

The source changes add owned graph-node lifetime handling and a native opcode 96 / mode 7 / action 4 query for AsStrided saved size, stride, and storage offset. The matching Python client decodes and caches this native metadata. Tensor computation remains in HIA. The delta has 17 changed functions and three new helpers relative to the frozen V5 runtime; 27 client files remain byte-for-byte unchanged and the matching tensor adapter has seven exact edits.

## Materialize and check

Run Python 3.12 or later:

```sh
python3 -I -S -B materialize.py --output /absolute/new/cast-graph-source
```

The command restores all 82 source files and both complete 14-file clients, checks the solid archive and every member, runs the frozen original source/ABI/dependency checker, verifies all complete function endpoints and client edits, and checks the original cold-build process records. It executes no compiler, native executable, or PyTorch. It requires a new output directory. The source is self-contained in the archive; no historical workstation path is needed to materialize it.

The source and two adapters appear under `source82`, `client14`, and `canonical-client14`. `functions/before` and `functions/after` expose the complete changed HIA bodies for direct review.

## Recorded original cold build

The original 64 compiler processes and one link process completed successfully in job `1a2b5780292-d253-38c4b`. Seven objects changed relative to V5 and 57 were identical. The recorded executable is 16,719,872 bytes, SHA256 `da2d2848487efad4c059084ab7ca422e3b2ff2cd0b50539a2195712b8ef3bfb2`. The outer budget was 600 seconds / 4 GiB with the original 120-second child limit. The package retains the three earlier failures in the precompiler checks and their complete controller revisions.

The archive contains complete source and recorded build metadata. The materialization check validates those records and does not rerun the original processes or reconstruct historical filesystem inode identities. Build the restored source with its unchanged `tools/current_runtime/build.py` and the original pinned HIA compiler and linker to obtain a fresh executable.

## Qualification scope

The original 3,043-observation behavioral comparison is a separate run on this exact executable. This source package records cold-build success only. It does not transfer the older V5/29170 results, R48 qualifications, or the af97 scan qualifications to this candidate. Full SOURCE admission and full PyTorch parity remain open. High-rank permutation parameter retention, additional saved metadata semantics, and dtype/autograd coverage are being developed separately.
