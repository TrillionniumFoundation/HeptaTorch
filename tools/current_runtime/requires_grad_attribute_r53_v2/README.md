# Native requires_grad attribute admission, R53 v2

This source composer makes attribute assignment use the native leaf-state contract across supported floating, complex and non-differentiable dtypes. It removes the earlier Python-only rank-4 and float32 admission restrictions. Assignment still invokes native command 90; the Python client does not perform tensor arithmetic, manufacture gradients or change native ownership counters.

The setter accepts an actual bool, refuses assignments on nonleaf tensors, and rejects enabling gradients on non-differentiable dtypes. Native metadata determines leaf identity. Disabling and reenabling a valid leaf preserve its shape, storage, data and version. Existing held gradients remain independently owned when a binding is cleared.

## Reversible source composition

`apply.py` reads a complete 110-file index: 82 native source files and two 14-file clients. It verifies every byte identity before editing, replaces exactly one complete setter body in each `_tensor.py`, checks the exact inverse and Python syntax, and rereads all 110 outputs. The other 108 files remain identical. An unexpected setter, incomplete index, existing output directory or symlinked source is rejected.

```sh
python3 -I -S -B tools/current_runtime/requires_grad_attribute_r53_v2/apply.py \
  --base-assembly /tmp/heptatorch-r51/candidate \
  --source-index runtime/retained_cast_r51/SOURCE_INDEX.json \
  --output /tmp/heptatorch-requires-grad-setter
```

The pure `transform(source)` function is also used by the native gradient-state and integrated source composers. `COMPOSITION.json` records the complete result identities and the exact two changed paths.

## Native dependency and verified behavior

The setter exposed native state and ownership defects, which are fixed by `tools/current_runtime/gradient_state_r53_v1/`. That package supplies strict structural leaf validation, half/bfloat high-rank routing, complex gradient clearing, disabled-scalar rejection and shared-gradient ownership checks while retaining the existing active-backward validators.

All stages below use the same frozen 160-case controller, SHA256 `838e4527aa913eb7ea45e63a9e2333f1879b2ba604f4435107653affbc34f813`.

| Native source and client stage | Canonical | Matching |
| --- | ---: | ---: |
| Original R51 native and clients | 69/160 | 69/160 |
| Original R51 native with the new setter | 147/160 | 147/160 |
| First complete native gradient-state candidate | 152/160 | 152/160 |
| Final native gradient-state candidate | **160/160** | **160/160** |

The final image is 16,764,928 bytes, SHA256 `68ff2167998b41e6c3fbe378c8a983f7a8d3ea161f5949035dac35720991bc64`. All 64 compile processes and the linker complete with exit code zero and both output streams at EOF, under the original fourteen native limits. The final two suites contain 18,506 request/response frame pairs. The four additional shared-gradient cases are recorded separately by the gradient-state package and are not counted in the 160-case plan.

Full plans, observed failures, process termination records and raw frames are archived under `tests/python_requires_grad_attribute_r53_v2/evidence/`. The v2 controller was newly frozen after executor replacement; missing earlier v1 records are not represented as recovered data. These results establish the declared finite behavior, with full-schema, derivative and subsystem qualification still tracked separately.
