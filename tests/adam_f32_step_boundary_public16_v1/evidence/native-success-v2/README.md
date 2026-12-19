# Actual F32 scalar-step boundary16 on HTOPT067

All16 cases and128 cycles passed:3168 Tensor snapshots,38016 exact public fields and12728 complete request/response frames. There are6352 F64 parameter/moment words and576 F32 scalar-state words. All five original tamper controls pass, and the pure reader observed zero process or Torch import attempts.

The public scalar step is actually filled to16777215 and4294967296. A real optimizer update reaches16777216, and subsequent additions stop changing that F32 value while its version advances. At4294967296, updates also preserve the rounded value and advance the version. None gradients retain every parameter and state field. State creation, group addition, gradient reuse, zero/None cycles, held-state identity and normal release checks remain unchanged.

Native observation exited0 in11.2294seconds and pure comparison exited0 in1.0721seconds. Both retained their original1200second budget, reached both stream EOFs, emitted no stderr and needed no forced cleanup. The fixed Torch reference is the original2422580-byte capture, SHA256350aef2793e3a4491f0b285812470da7d294ecb3d6883aa3311b2002c6876da7; it was not resampled. Its original H provenance and custody files are published separately.

Source12532492/bd87beab1f2916bdd0335d06a451a36e07f33560ed5f1f0c434a605349a21406; native13320192/0999296c7173ca5fe216fa0a871fd975c0b8219a44b81a449292ba1b4975a9fd. Full source/projector/partition/paired product admission was performed before this observation.

The first consumer used invalid Scalar kind0 for opcode204 and was correctly refused before reaching the step boundary. Its complete118 original files remain in `../invalid-scalar-kind-native-v1/`. The corrected consumer sends Scalar kind4 with a binary64 Python float; the target Tensor remains F32, and the original runtime converts the value. Both observer and saved-traffic reader have a complete two-edit inverse. The comparator's status label was also corrected to the already-captured reference's exact label. No numerical expected value, Tensor comparison, frame count, lifecycle check or runtime body was changed.

The archive contains185 complete original files,16343651 uncompressed bytes, including every public frame, report, consumer source and complete fixed-reference math. The adjacent manifest maps each original path to its SHA256 blob and mode. Verification and restoration use only these saved bytes:

```sh
python3 -I -S -B reassemble.py --report /tmp/f32-step16-reassembled.json
python3 -I -S -B restore.py --report /tmp/f32-step16-verified.json
python3 -I -S -B restore.py --output /tmp/f32-step16-originals --report /tmp/f32-step16-restored.json
```

This bounded matrix qualifies12 public Tensor fields. The original full14/35 contracts and whole PyTorch rewrite remain open.
