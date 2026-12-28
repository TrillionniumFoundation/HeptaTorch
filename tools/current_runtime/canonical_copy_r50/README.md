# Canonical native copy and scalar add

This overlay supplies the canonical client's missing `Tensor.copy_` and
`Tensor.add_` interfaces using the exact implementations in the matching
client. It copies individual methods and helpers, preserving the other
canonical implementations.

Two canonical files change:

- `_tensor.py`: add `Tensor.copy_` and `Tensor.add_`.
- `_functional_binary.py`: add `_alpha_options`, update the existing
  `_alpha_binary` helper from the matching client, and import `struct` for
  native alpha argument encoding.

The `_alpha_binary` update is required to keep the same native arithmetic
route: operation 60134 computes the alpha expression, and `copy_` submits
operation 3 / kind 60138 to write storage and update the version. The Python
client handles arguments, encoding, and error translation. Tensor arithmetic
and writes remain native. The existing public `add` and `sub` methods also
use this shared helper, so their non-default alpha behavior is covered by
the regression controller.

The overlay verifies exact donor function identities, the old canonical
helper preimage, and the shared `_flag` and `_operands` helpers. It preserves
all existing methods and functions except the explicitly replaced alpha
helper. All 82 runtime files, all 14 matching client files, and 12 of the 14
canonical client files remain byte-identical. It does not rebuild or change
the native image.

## Apply

From the repository root:

```sh
python3 -I -S -B tools/current_runtime/canonical_copy_r50/apply.py \
  --assembly /path/to/complete-parent-assembly \
  --output /path/to/fresh-canonical-overlay
```

The input is a complete `source82`, `client14`, `canonical-client14` assembly.
The output must be fresh and outside the parent directory. The transform
checks function preimages instead of whole-file preimages, allowing unrelated
function changes to compose. A repeated overlay is rejected before creating
output. It writes `ASSEMBLY_INDEX.json` and `PATCH_REPORT.json` alongside the
110 output files.

## Native verification

The recorded runs use the unchanged 16,723,968-byte image with SHA-256
`5e43b650a68cebf9402f93bcd9988f4a1e74ba0803631447044ed0a4c9fde0cc`.
All runs were sequential with one native test worker.

| Controller | Matching client | Patched canonical client |
| --- | --- | --- |
| Frozen gradient copy controller | 53/53; 375 live audits | 53/53; 375 live audits |
| Argument and shared-helper regression | 39/39; 117 live audits | 39/39; 117 live audits |

The 53-case controller includes all five existing write rejection cases. The
39-case controller adds 17 argument, tracked-view, grad-mode, and overflow
rejections plus 22 successful native operations. Those operations cover
broadcast copy, non-blocking copy, Boolean and legacy scalar add, zero,
fractional, and negative alpha, and public method/function `add` and `sub`
for float32 and float64. Both clients produce identical observed values,
metadata, versions, warnings, and rejection diagnostics in each population.

Reproduce the frozen controller once for each client, using separate fresh
output directories:

```sh
python3 -I -S -B tests/gradient_copy_r50/run.py \
  --client /path/to/fresh-canonical-overlay/client14 \
  --binary /path/to/heptatorch \
  --output /path/to/fresh-matching-53

python3 -I -S -B tests/gradient_copy_r50/run.py \
  --client /path/to/fresh-canonical-overlay/canonical-client14 \
  --binary /path/to/heptatorch \
  --output /path/to/fresh-canonical-53
```

Then run the helper regression, with the matching result as the canonical
comparison reference:

```sh
python3 -I -S -B tools/current_runtime/canonical_copy_r50/guards.py \
  --client /path/to/fresh-canonical-overlay/client14 \
  --binary /path/to/heptatorch \
  --output /path/to/fresh-matching-guards

python3 -I -S -B tools/current_runtime/canonical_copy_r50/guards.py \
  --client /path/to/fresh-canonical-overlay/canonical-client14 \
  --binary /path/to/heptatorch \
  --reference /path/to/fresh-matching-guards/RESULT.json \
  --output /path/to/fresh-canonical-guards
```

`validation/` preserves the exact original canonical failure report, all four
passing result files, source identities, and the repeated-overlay rejection.
Before this overlay, all 53 canonical attempts failed because `Tensor.copy_`
was absent. Earlier owner reports remain frozen and continue to describe
that earlier client. These tests close this specific client API gap; they
do not establish complete native wire qualification or a full PyTorch rewrite.
