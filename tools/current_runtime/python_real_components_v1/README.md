# Composed real/imag views and public scalar fill_

This increment adds the two native shared-storage `Tensor.real` and
`Tensor.imag` properties to the current Tensor client while preserving the
F32/F64/complex `fill_` method and the unified Module assignment implementation.
The resulting `_tensor.py` is 44,061 bytes, SHA-256
`ed62e4285e62f0e2bce2d6221d8d684b9c8cb6cf2cbca23391c6ec7facadc2c1`.
Removing exactly those two properties restores the complete previous Tensor
source. Every other Tensor AST node and the other ten binding files are equal.

The combined client was actually executed on the component runtime image
`829b4c8a3cddf8deccdf26218f181c0674516bd91311842b50d509ed85a92c92`
from HIA source
`abee96a87d96cea1aac9063ae7c4084dda9a7099ffbc42b2a66095b815e83439`.

| Actual bounded check | Result |
| --- | --- |
| Frozen component/view/mutation/lifetime cases, now using public `.fill_()` | 50/50; 4,818 checks; 2,678 frames |
| Unchanged F32/F64 scalar fill comparison against the fixed Torch capture | 64/64; 3,643 checks; 1,605 frames |
| Complete combined histories | 114 sessions; 4,283 frames; clean terminal/EOF records |

The component matrix contains eight already-recorded Torch no-AD prefixes and
42 independently specified byte/layout/lifetime cases. Its expectations are
unchanged. This increment changes only the observer's real-fill action from a
direct native command to `tensor.fill_(scalar)` so that actual public calls are
checked on component and derived views. Both directions of shared writes,
offset/transpose/overlap/empty layouts, parent/intermediate release, failed
transactions and explicit late-AD refusal retain their expected observations.
The real64 observer changes only its fixed native image identity; its plan and
unique Torch reference remain byte-identical.

## Reproduce

```sh
python3 -I -S -B tools/current_runtime/python_real_components_v1/run.py --output /tmp/heptatorch-real-components-replay
```

The destination must not exist. The standard-library reader verifies every
published file, restores indexed originals and modes, proves the full property
and observer inverses, regenerates all 50 analytic byte/layout expectations and
checks the eight recorded Torch prefixes. It then replays all 4,283 exact
request/response frames through adapters that prohibit process creation and
repeats the real64 comparison. The exact image, runtime source, build receipt,
frozen bindings, plans, references, complete process streams and actual session
records are retained in the capsule. The companion native component increment
supplies its complete compiler/toolchain and cold-build provenance.

This replay launches no native runtime or Torch. Complex autograd, component
late `requires_grad_(True)`, general cross-dtype views, full mutation/out
coverage, int64/bool fill targets and complete PyTorch qualification remain
open. The default 3844/HTOPT067 runtime and overall HOLD ledger are unchanged.
