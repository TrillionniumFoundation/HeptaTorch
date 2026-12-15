# Original triangle AD gates on the exact common 2322 image

This package executes the frozen AD906, complete Owner replay, allocation
recovery, and saved-gradient corruption gates against the independent combined
image. It changes admission and report scope; it does not copy a PASS result
from either predecessor.

| Common identity | Required value |
|---|---|
| Functions | 2322 |
| Source SHA256 | c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e |
| ELF SHA256 | e478f549d4523d93fb04b4aaaad94e8a47d3e9551a2bc57d717583cc9971a44d |
| Actual-reference population | The unchanged original 906 inputs, SHA256 0e0f7cc4338b05ab54782e4efcbcea69c72af4161f7d9cb2d85993b72d88da38 |

Each entry point derives the complete corresponding original file from
tests/rankn_triangle_autograd_v1. The original whole-file SHA is pinned.
edits.json enumerates the changes. derive.py reverses every edit, proves full
byte equality with the original, checks all semantic function/class bodies
unchanged, and separately compares every execution-loop body and numeric
denominator in main.

The native command encoder, graph execute function, protocol controls, raw Owner
decoder, gradient comparator, replay transport, resource execution, and original
three reference files remain unchanged. The module root directs fixtures and
the observer to the frozen original files. New and original producer files are
both copied and bound in each new execution record.

The new admission invokes the complete common-build rechecker before and after
execution with the explicit fixed ELF SHA. It requires the full regenerated
source inverse and reads both original cold-build product inventories, all
bound inputs, and all original compiler/linker/coordinator streams. It also
requires the selected executable to be the first cold-build product. The
complete readback proof is retained in the gate report.

Use the original command-line arguments with this package's entry points:

    python3 -I -S -B tests/triangle_integrated_autograd_v1/native.py \
      --runtime /absolute/combined-build/native-first/heptatorch \
      --build-report /absolute/combined-build/report.json \
      --reference /absolute/actual-ad906-reference \
      --output /absolute/new-combined-ad906-native

    python3 -I -S -B tests/triangle_integrated_autograd_v1/replay.py \
      --native /absolute/new-combined-ad906-native \
      --runtime /absolute/combined-build/native-first/heptatorch \
      --build-report /absolute/combined-build/report.json \
      --reference /absolute/actual-ad906-reference \
      --output /absolute/new-combined-ad906-replay

    python3 -I -S -B tests/triangle_integrated_autograd_v1/resources.py \
      --mode native \
      --runtime /absolute/combined-build/native-first/heptatorch \
      --build-report /absolute/combined-build/report.json \
      --output /absolute/new-combined-ad-resources

For resource replay use mode replay and add --native naming the new resource
run. negative.py accepts the same native/reference/runtime/build-report inputs
as the pure AD906 reader and creates a new private corruption-control directory.

All directories must be new. Capture-only development records remain explicitly
separate from actual-Torch comparison. A complete source derivation or build
admission PASS alone does not qualify a numerical operation, and this package
does not claim a complete PyTorch rewrite.
