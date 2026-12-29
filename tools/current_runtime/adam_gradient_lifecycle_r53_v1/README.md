# Adam and AdamW gradient lifetime correction

The R51 matching client's `Tensor.grad` can return an existing Python Tensor
that belongs to the caller. Adam previously called `gradient.release()` after
using that property in both `step()` and `zero_grad()`. An ordinary update could
therefore invalidate a gradient retained by application code, a closure, or
another parameter. The native Owner audit could still pass because releasing
that reference was internally consistent, even though the caller's object had
been invalidated.

This overlay gives Adam an explicit native gradient-presence query. Opcode 91
publishes one independent reference, and `_has_gradient` balances exactly that
reference through the session's native release path. Collection and optimizer
state initialization hold the session gate. Adam and AdamW keep their existing
native state initialization, moment binding, update, exception and handle-drop
implementation.

`zero_grad` uses the native Tensor zeroing service. Its opcode-8 path performs
`gradient_detach_inplace` before writing zeros and incrementing the gradient's
version. This supports a bound nonleaf gradient while preserving every
caller-held wrapper. The `set_to_none` option keeps the original truthiness
behavior, including evaluating a custom `__bool__` only when a gradient exists.
Both zeroing modes preserve model parameter values and versions.

All tensor values, gradients, moments, versions and Storage lifetimes are
handled by the existing HIA executable. The Python change coordinates owned
references and protocol calls.

## Compose the client

The input is one complete matching fourteen-file client. The composer admits
the exact original R51 optimizer and its R52 SGD closure successor, verifies
source identity, and writes a fresh complete client with only `optim.py`
changed. Its `transform(source)` function exposes the same checked change to
the canonical Adam composition.

To retain the R52 SGD lifecycle correction in the complete matching client:

```sh
python3 -I -S -B tools/current_runtime/sgd_lifecycle_r52_v1/apply.py \
  --client-source /absolute/r51-build/candidate/client14 \
  --output /absolute/fresh-sgd-client
python3 -I -S -B tools/current_runtime/adam_gradient_lifecycle_r53_v1/apply.py \
  --client-source /absolute/fresh-sgd-client \
  --output /absolute/fresh-sgd-adam-client
```

Each output directory must be fresh. `COMPOSITION.json` identifies every
original and resulting file. The native source and executable retain their
original identities.

## Actual native results

The [native regression](../../../tests/python_adam_gradient_lifecycle_r53_v1/)
runs the same 40-case plan against the original and corrected clients. The
original client passes **14/40**; the lifetime successor passes **40/40**.
The final R52 SGD plus R53 Adam client independently passes all **40/40** cases
and the separate **26/26** truthiness cases on the newly reproduced R51 image:

`05ecd9764ade57fccade230ff378d6a9b9430b09993a2300c5b5bd57a33b7310`

The final 40-case execution contains **4,820 complete frame pairs**; the
truthiness population contains **1,162**. Both have complete native process
termination, Owner audits and weak-reference Storage expiration checks.
The failing moment-shape control returns actual native status **9** and leaves
the supplied state, parameter bytes and parameter version unchanged.

The original 40-case population covers F32 CPU rank-one parameters, with
ordinary Adam/AdamW and AMSGrad updates, shared and hidden gradients, closures,
native state initialization/refusal and both zeroing modes. These finite
results retain that scope. The complete PyTorch optimizer contract remains
open.

The evidence retains all prior runs, including the initial test-oracle error
that expected one AdamW parameter version increment per step. Frozen upstream
[Adam](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/optim/adam.py)
performs a separate `mul_` for nonzero decoupled decay and then `addcdiv_`, so the
correct version increment is two. Both clients were rerun with the same
corrected oracle; the earlier failures and exact original runner remain in the
complete archive.
