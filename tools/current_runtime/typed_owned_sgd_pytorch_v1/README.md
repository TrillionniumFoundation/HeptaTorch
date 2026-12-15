# Python-visible owned SGD step

`client.py` supplies `OwnedSGDStep(exchange, optimizer_handle).step()` for an
existing native kind-3 owned SGD optimizer. The exchange callable accepts one
complete v3 inner frame as `bytes` and returns one complete v3 response frame.
The surrounding session owns the native optimizer handle and its lifetime.

```python
step = OwnedSGDStep(session.exchange, optimizer_handle)
step.step()  # Returns None or raises the native optimizer's RuntimeError.
```

Each call sends exactly `(72, handle, 1, 0, 0, 0, 0, 0)` in one `HTORCH03`
frame. There is no default-mode argument. Tensor arithmetic, parameter
versions, lazy state keys, momentum buffers, and all partial updates execute in
HIA. The Python layer only validates framing and decodes the result. A caught
optimizer error is raised automatically, after the HIA step has committed its
defined partial effects. The exception has the same supported Torch message
and carries its checked `optimizer_result` location.

The complete existing captured-result decoder is SHA-256 pinned. Frame errors
raise `OptimizerTransportError`, whose `status` is the actual native transport
status; they are separate from an optimizer `RuntimeError`. Malformed or
incomplete response frames raise `ValueError`.

## Two explicit contracts

| Entry | Request mode | Failure contract |
| --- | --- | --- |
| Low-level frame-atomic owned step | `72, handle, 0, ...` | A protocol error rolls back the complete frame and Owner. |
| `OwnedSGDStep.step()` | `72, handle, 1, ...` | A caught optimizer error retains the HIA step's Python-visible partial effects and raises `RuntimeError`. A transport error still rolls back the frame. |

The mode-zero contract was already explicit in
`tools/owned_optimizers/PROTOCOL.md`. The previous captured client exposed
request construction and response decoding separately; callers also had to
invoke `raise_for_error()`. This package completes that call-and-raise path.
It does not change either existing wire contract or any HIA source.

The native path in the qualified captured2305 image is
`tosgd_try_command -> tosgd_try_step -> tosgd_try_step_execute`; the typed
occurrence handlers perform the arithmetic and error-state transitions. The
old command is retained through `tosgd_try_previous_command`.

## Qualification and scope

`tests/typed_owned_sgd_pytorch_v1` executes this public method against all
56 original domain/weight-decay/learning-rate boundary cases. It compares
224 independently observed actual Torch events, exact tensor images,
metadata, versions, empty/absent/populated state dictionaries, native
ownership, and complete reclamation. The observed run used the unchanged
captured2305 image, performed 168 public calls, and matched all 40 original
RuntimeErrors and 16 successful updates. All 3,384 full Owner snapshots were
read back from lossless evidence. These are new native executions; retained
actual Torch reference records were independently checked before and after.

The original mode-zero 56-case gate remains unchanged and remains **OPEN**
with its original 36 state-namespace differences and exit code 2. Its
atomic rollback cannot also create the empty state entries retained by
Torch after these exceptions. The new public entry supplies the separate
Python-visible behavior without relabeling the original result.

This is a bounded step view, not a full `torch.optim.SGD` constructor or an
installable replacement for `torch`. It does not implement closures, hooks,
serialization, sparse gradients, foreach, fused execution, or new optimizer
options. The underlying image's existing supported dtype and optimizer
contracts continue to apply.
