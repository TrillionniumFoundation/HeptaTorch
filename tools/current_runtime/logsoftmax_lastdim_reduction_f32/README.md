# Finite last-axis LogSoftmax exponent summation

This component repairs the last-axis Float32 LogSoftmax sum in the exact
`softmax_group` and `softmax_forward_group` HIA bodies. It recomputes the
already stored exponentials with the existing AVX2-order HIA reducer before
calling the inherited logarithm. The nonlast-axis branch and every Softmax
operation-20 branch remain unchanged.

The complete parent is `4a4b3690548c4d838e5a06f5c18bc4754c21516858ce217931dcd6200fcaf0bf`.
The complete successor is `5e83785215e51c75a44b20941acd4c4903513cca2bcbeaa2d61e5622df067ea2`.
Both contain 1,235 functions. Exactly two original function bodies change;
all 1,233 remaining bodies and their order remain byte-identical.
`project.py` reconstructs the candidate and recovers every parent byte.

## Actual machine execution

The fixed reference is PyTorch commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, CPU AVX2, one thread.
Reference generation checked all 12,567 installed custody members before
and after observing actual `torch.log_softmax`.

Each parent and candidate image executed all 345 request frames using real
production descriptor, storage, `tget`, and `soft_index` code. The fixture
checks three entry routes: the direct kernel, the forward entry without
gradient tracking, and the forward entry delegating to the gradient-aware
kernel. Only the middle row of a 3-by-N matrix is selected; both outer
rows remain unchanged in every observed frame.

Of the 45 selected finite reduction regression frames, the parent passed
12 bit-for-bit and the successor passed all 45. This fixes 33 actual
machine-code failures. Across the entire 345-frame matrix, there were no
new failures: the number of bit-exact frames increased from 96 to 129.

The successor fixture ELF SHA256 is
`d0ef69e9fcd93d89a90e17af9e107d04b5d9f7d1c8e9d197628d01de75080663`
(102,400 bytes). Its 36 production dependency bodies are exact copies from
the bound candidate; the test transport is separate.

The final observation runner accepts the parent as an explicit argument.
Its CLI-only derivation is recorded together with the original executed
runner. The final runner was actually compiled and executed again in
`native-v2`; no earlier execution is silently assigned to changed code.

## Outstanding numerical scope

There are still six finite mismatching frames: positive-zero and
negative-zero rows of length 7, across the three entry routes. They inherit
the existing logarithm's one-ULP difference:
`bff91396` versus reference `bff91395`. They were already failing in
the parent and are not caused by the summation repair.

Another 210 frames have NaN-bit differences. They remain recorded as
failures. Neither the finite regression result nor NaN classification
equality is a claim that these NaN words match.

The execution report is deliberately an observation report, not an
unconditional qualification pass. Full-runtime owner protocol,
higher-order autograd, all layouts/dtypes/devices, full original800
ancestry admission, two complete cold builds, and the original35 regression
suite have not been qualified by this component. It does not change the
default runtime and does not complete the full PyTorch rewrite.

## Reconstruct and observe

Use the complete pinned parent source and a fresh output directory:

```bash
python3 -I -S -B project.py --parent-source /absolute/path/parent.hepta \
  --output /absolute/path/new-source
```

The reference and native runners accept `--workspace` for the existing
fixed qualification workspace. They require its pinned oracle
installation, original builder, compiler and linker. The native runner
also requires `--reference`, `--parent-source`, and a fresh `--output`.
The test-only fixture uses real low-address descriptors and does not
qualify the complete public owner protocol.

Complete source, reference requests, machine responses, objects, images
and process receipts are retained with the recovery inventory. The
reference environment and compiler/linker are separately pinned external
dependencies; an archived success report is never a substitute for
executing those inputs again.
