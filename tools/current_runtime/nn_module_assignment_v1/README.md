# Ordinary Module assignment and registration

This increment centralizes the supported ordinary `Module.__setattr__` behavior and removes the separate `ParameterDict` workaround. It is a Python registration change: it does not add Python tensor arithmetic or change HIA bodies, the native ABI, or the selected runtime.

`Module` values now enter the child registry directly after the existing acyclic check. Parameter assignment removes the displaced ordinary attribute, buffer, child, and persistence marker before calling the existing parameter registrar. This preserves the observed successful prefix when name validation subsequently rejects an assignment. Existing parameter names retain priority over child and ordinary assignment. Explicit `add_module` keeps its existing name checks.

The inherited forward placeholder is the complete `_forward_unimplemented` function from the fixed upstream `module.py`, assigned to `Module.forward`. Its bound function name is observable when a child has the same name as `forward`; changing the test expectation would have concealed this actual discrepancy. The exact upstream file and its license are included.

## Reproduce from a checkout

```sh
python3 -I -S -B tools/current_runtime/nn_module_assignment_v1/run.py --output /tmp/heptatorch-module-assignment-reproduction
```

The entry restores the complete original record capsule, checks both full-file source inverses, recovers the single Torch reference from its recorded transport, replays every recorded native request and response, and reruns the comparisons. It deliberately reproduces the two preserved comparison failures with expected exit status 1, before checking the final success. It does not import Torch or start a native process by default.

To execute the new 47-case population again, supply `--image /absolute/path/to/heptatorch`. The image must be exactly 14,041,088 bytes with SHA256 `a3694c00ff6b36d35fd0878da80bc23ab436df922db04a381689753f68eabae2`. The executable is an explicitly external input, not a file silently reconstructed from a recorded qualification. The source identity used by the actual tests is `60f747ef99b4a689ec8cd7fc7ecb5a730e479a0979c3807d12758e312a605c60`.

## Actual finite results

| Version | New ordinary API cases | New F32/F64 tensor cases | Result |
| --- | ---: | ---: | --- |
| Original `034362af…` | 33 / 41 | 4 / 6 | Preserved failure |
| First generic assignment `40a97150…` | 38 / 41 | 6 / 6 | Preserved forward-name difference |
| Final `2e8f2b73…` | 41 / 41 | 6 / 6 | 8,886 exact normalized comparisons, zero differences |

The final binding also passes all 50 original ModuleList, 71 ModuleDict, and 136 ParameterList/ParameterDict API cases against their previously captured fixed references. The original eight parameter tensor cases were actually executed on the final binding and match all 6,758 normalized comparison nodes. The complete four captures contain 26 clean native sessions and 2,358 frames; all are consumed by the record reader.

The new reference was captured once using Torch `2.15.0+cpu`, git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The original interpreter, module, extension, and relevant source identities, process terminal, lock release, raw transport responses, and six reference originals are preserved. No reference was resampled to accommodate a candidate.

The final `nn.py` is 30,557 bytes, SHA256 `2e8f2b73bfcfbf116f673058dd5a6536ac2e03ad0ff67bbd8e8cc7af698defb1`. Ten other complete classes retain identical ASTs; outside the named Module and ParameterDict changes, existing methods and the other ten binding modules retain their old contents. The archived `_tensor.py` is the historical `8ce…` test input. Publishing this increment should activate only `nn.py`, preserving later unrelated live tensor changes.

## Scope

The comparison covers the exact frozen ordinary assignment, deletion, replacement, name-shadowing, error-success-prefix, shared-registration, state-dictionary, gradient, and release cases in the capsule. Exception classes and normalized post-error states are compared; inherited exception-message text is not claimed equal. The existing acyclic module-graph restriction remains and has two separate local controls.

This change does not add Torch global registration hooks, the upstream `Buffer` subclass, arbitrary subclass/proxy behavior, or claim complete Module compatibility. It does not qualify source33, original35, a different native image, the full installed Torch distribution, a default runtime promotion, or completion of the PyTorch rewrite. Restored files have new physical identities; original inode records remain historical evidence.
