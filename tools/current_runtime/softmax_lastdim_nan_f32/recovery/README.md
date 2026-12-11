# Complete evidence recovery

The single archive contains full parent/candidate aggregates, both source layers, the prior finite distribution, original failed outputs, all reference and native request/response frames, and actual HIA compiler/linker binaries.

Restore into a new absolute destination:

    python3 -I -S -B restore.py --output /absolute/new/recovered

Every member's bytes, size and mode, unique relative path, and complete archive/manifest identities are verified before extraction. The restored bytes and modes are checked again. Optimized Python is refused.

Replay restored native images and both source inverses:

    python3 -I -S -B replay_archive.py --root /absolute/new/recovered --manifest manifest.json --output /absolute/new/replay-results

Replay requires the original Linux x86-64 execution environment. It executes 345 parent forward frames, 345 candidate forward frames and 757 candidate reducer frames, requiring identical complete raw stdout and empty stderr. Reproducing the parent's preserved failures is evidence replay, not an assertion that the parent matches Torch. The candidate's original pinned official comparisons are 345/345 actual Softmax frames and 757/757 AVX2 reducer cases.

Original acquisition/qualification scripts are under recovered/workspace and recovered/peer-nan-analysis. They retain original workspace and interpreter identities. New official Torch reference acquisition requires its pinned installation, which is not redistributed here; restored native replay requires no Torch or numerical Python libraries.

The roundtrip and replay receipts are actual executions. This package does not grant full runtime, public owner protocol, autograd or source800 ancestry admission.
