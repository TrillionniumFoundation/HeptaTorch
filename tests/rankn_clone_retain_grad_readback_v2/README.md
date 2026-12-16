# Complete clone720 raw readback, version 2

The original raw reader subclasses a frozen shared `Replay`. The shared
`Replay.owner` already increments `logical_owner_bytes` for every complete Owner
observation. The clone subclass incremented the same counter again. The full
original `finish` predicate therefore rejected the old2611 baseline at its first
case with `exact original lossless storage population`.

`replay.py` removes only that redundant child override through a counted,
whole-source inverse. It keeps the original source files, native reports,
producer census, actual Torch reference, build products, request and response
bytes, Owner manifests and blocks, numerical comparisons and final counter
comparisons unchanged. The shared Owner reader and its counter remain intact.
The original failed readback and its terminal streams are retained separately.

The reader accepts only the two pinned original programs: the complete old2611
baseline and the actual2625 candidate. Each invocation reads all 720 sessions,
all 2,880 backward outcomes and the complete immutable evidence inventory. It
does not execute native tensor code or Torch. Every original input and output is
identified by complete byte length and SHA256.

`negative.py` derives the original complete-corpus negative program with an
explicit input adapter for this reader. It copies the entire candidate corpus,
then changes exactly one file: either one backward-success counter or one raw
Owner byte. The full reader must reject using its original counter or Owner
digest predicate. The original corpus and all numerical comparisons remain
unchanged. These are evidence-reader controls, not runtime internal corruption
coverage.

The exact2625 image is a bounded F32 direct-leaf clone implementation. This gate
does not qualify other images, clone chains, other dtypes, higher-order
autograd, or the full PyTorch rewrite. Common retained60025 images require their
own complete native and pure runs.
