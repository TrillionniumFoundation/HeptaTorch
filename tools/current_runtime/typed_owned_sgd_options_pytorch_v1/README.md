# Public owned SGD step with complete options error handling

`client.py` supplies `OwnedSGDStep(exchange, optimizer_handle).step()` for an existing native kind-3 owned SGD optimizer on the options2317 application.

The caller provides the existing inner-frame exchange transport. A successful call returns `None`. A captured optimizer error automatically raises the supported `RuntimeError` after the HIA implementation has committed its defined partial effects. The exception retains its checked `optimizer_result`, including group, occurrence, dtype and original F32 coefficient.

This version admits the existing complete options decoder, including dampening and Nesterov overflow outcomes 3 and 4. The complete request builder, frame validator and public step class are byte-identical to the existing public captured-step implementation. Four explicit import/identity replacements recover that entire predecessor file byte for byte. The options decoder and its captured predecessor retain their exact original source identities.

Tensor arithmetic, momentum updates, parameter and buffer Versions, lazy state keys, duplicates, None gradients, empty tensors and partial effects execute in the native HIA application. Python supplies the compatibility transport and exception surface.

```python
from tools.current_runtime.typed_owned_sgd_options_pytorch_v1.client import OwnedSGDStep

step = OwnedSGDStep(session.exchange, optimizer_handle)
step.step()
```

The surrounding native session owns the optimizer and all tensors. The public method always sends one mode-1 request. The existing mode-0 whole-frame atomic protocol remains a separate contract. Transport failures raise `OptimizerTransportError`; malformed responses raise `ValueError`.

## Qualification

The companion `tests/typed_owned_sgd_options_pytorch_v1` gate executes all 320 original options trajectories through this actual public method. It retains all original 19-event, eight-step, tensor value, layout, Version, state-order, lifetime and complete Owner predicates. The required public population is 2,560 real calls: 2,396 returns of None and 164 RuntimeErrors, compared with independently collected actual Torch observations.

The workflow also runs the original successful mode-0 280 trajectories, captured96 and momentum-view12 on the same complete cold-built options2317 image, followed by the unchanged integration verifier and a complete public-call receipt check. This source publication schedules those executions; it does not itself claim their numerical result.

This remains a step interface for an existing optimizer. A full SGD constructor, closures, hooks, serialization, sparse gradients, foreach and fused execution require their own implementation and qualification. No full PyTorch declaration or subsystem closure is claimed.
