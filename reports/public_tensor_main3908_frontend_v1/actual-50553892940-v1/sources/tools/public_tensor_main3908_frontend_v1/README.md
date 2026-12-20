# Ordinary Tensor on the complete main3908 HIA runtime

This explicit profile connects the ordinary Tensor package to the public
`current.py --profile main3908` entry. It retains the existing eight CPU F32
fixtures on each cold image, all ordinary operations, exact frame parsing,
persistent Owner lifetimes, native refusals, full rollback checks, and complete
request journals. Its scope is CPU F32 rank 0 through 4 without autograd.

The production numerical operations execute in the unchanged HIA image. The
Python package performs input validation, framing, lifetime management, source
identity checks, and result decoding. It does not import Torch or NumPy.

## Fixed native input

| Item | Required value |
| --- | --- |
| Core source | 3,908 functions; 12,839,315 bytes |
| Compiled modules | 64 per cold build |
| Native image | 14,401,536 bytes; SHA-256 29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166 |
| Runtime compiler/linker children | 130 across the two cold images |
| Separate fresh linker children | 8 |
| Whole paired cold products | 132 |
| Actual external call relocations | 32,732 per image, under the unchanged strict 32,768 threshold |
| All source call sites | 43,583 |

The public launcher and catalogue are copied byte-for-byte from
`54b6c4b63b0ff6b2c0ca5349d99b0a652028dc89`. Its actual native workflow
`50550499199` succeeded, and the complete launcher result is preserved at
`153129916538c036a2275c19426bdd20a7ddfff1`. This historical result identifies
the required implementation. The new workflow produces and reads its own two
fresh cold images before running the Tensor cases.

## Complete runtime admission

The installed package contains eleven files. It includes the unchanged
persistent-session client, tensor wire protocol, request journal, public3908
launcher and catalogue, the Tensor module and profile, and four complete
relocation-readback dependencies: the native contract, the entire source plan,
the original relocation reader, and its exact common module.

`Runtime` supplies the bundled repository root to the original
`verify_completed` entry. Admission checks all eight build stages, both full
cold build reports, all 132 pairs of source/object/image products, distinct
physical files, and both complete original relocation and stack audit
summaries. It then opens the existing persistent Owner protocol.

The current-ABI file contains all eighteen source interfaces selected by the
ordinary Tensor gate, their complete current bodies, module offsets, direct
callees, and the unchanged complete 21-import Owner. The native HIA source,
Owner, packet limits, process deadlines, stack rules, and numerical fixtures
are unchanged by this integration.

## Installation and use

Run the workflow `hia-public-tensor-main3908-frontend.yml` to create the
original qualified dtype package, build both native3908 images through the
ordinary launcher, install this explicit Tensor profile, and execute and
independently reread the finite application.

The installer has the same arguments as the existing ordinary Tensor installer:

```sh
python3.12 -I -S -B tools/public_tensor_main3908_frontend_v1/install.py \
  --legacy-root /absolute/package-root \
  --dtype-frontend /absolute/dtype-source-root \
  --dtype-installation /absolute/dtype/installation.json \
  --dtype-qualification /absolute/dtype/qualification.json \
  --output /absolute/new-tensor-installation
```

After installation, use the same API with the complete new build directory:

```python
from heptatorch import tensors

with tensors.Runtime(
    "/absolute/current3908-build",
    dtype_runtime="/absolute/qualified-dtype-cold-a",
) as runtime:
    with runtime.tensor([1.0, 2.0]) as left:
        with runtime.tensor([3.0, 4.0]) as right:
            with left.add(right) as result:
                print(result.tolist())
```

The existing dtype qualification is required by the installer. The selected
Tensor package is installed into a fresh dtype package, without replacing any
of its four original files. The previous3777 and autograd packages remain
separately named implementations.

## Required actual gate

The new workflow retains the complete original dtype sequence. The Tensor
part requires two supervised observers, three persistent sessions per side,
eight math fixtures per side, eleven host rejections per side, one actual
native refusal per side, complete Owner rollback, cross-runtime isolation,
and all original lifetime and request-journal checks. The readback compares
whole original frame payloads and fixture values. All attempts are archived.

This source publication does not itself establish the new application's
runtime outcome. Full PyTorch acceptance counters and the canonical default
remain unchanged. Formal operator, derivative and subsystem acceptance is
managed by the repository's existing full-acceptance contract.
