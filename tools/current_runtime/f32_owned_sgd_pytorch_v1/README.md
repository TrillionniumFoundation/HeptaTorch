# F32 owned SGD public step

`client.py` provides a non-owning `OwnedSGDStep` view of an existing native
F32 kind-0 optimizer. `step()` sends one original mode-0 operation 72, validates
the entire native response, and returns Python `None` after the native word-1
acknowledgment. All Tensor arithmetic and optimizer state updates execute in HIA.

The caller supplies an `exchange(bytes) -> bytes` transport for complete inner
frames and owns the optimizer's construction and lifetime:

```python
step_view = OwnedSGDStep(exchange, optimizer_handle)
step_view.step()
```

Malformed or incomplete responses raise `ValueError`. A complete failed native
transaction raises `OptimizerTransportError`, retaining its original numeric
status. This preserves the atomic kind-0 protocol. The typed kind-3 mode-1
frontend continues to qualify its separate captured partial-error semantics.

The [actual training48 public-entry gate](../../../tests/triangle_owned_training_public_v1/README.md)
has executed all 432 successful public calls and 48 actual stale-handle controls
on the common2322 ELF. Every successful call returns `None`, and all parameter,
genuine backward gradient and momentum states match the independent actual
PyTorch trajectories. Complete pure replay consumes the same original native
response bytes. A changed return claim is rejected after full state replay.

This entry has no closure argument and does not construct an optimizer or
implement hooks, state serialization, foreach, fused execution or other dtype
contracts. Its lifetime and Tensor/state scope are explicit in the linked gate.
