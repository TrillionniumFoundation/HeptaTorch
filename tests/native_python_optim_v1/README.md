# Native Python SGD optimizer object

`heptatorch.optim.SGD` owns ordered parameter groups and sends each complete
update to the HIA process as one ordinary `HTORCH03` frame. Each active
parameter contributes the existing native command 9. Reading metadata and
gradient bindings precedes the mutation frame; tensor arithmetic, storage
writes, gradient handling and version increments execute in HIA.

```python
from heptatorch import TensorSession, optim

with TensorSession(binary) as session:
    parameter = session.tensor([4.0], requires_grad=True)
    optimizer = optim.SGD([parameter], lr=0.25)
    for _ in range(4):
        optimizer.zero_grad()
        loss = (parameter * parameter).sum()
        loss.backward()
        optimizer.step()
    print(parameter.tolist())  # [0.25]
```

The object supports multiple groups, scheduler-style edits to each group's
`lr`, adding a checked group, optional one-call closures, native `grad=None`
skipping, both `zero_grad` modes, and configuration `state_dict` /
`load_state_dict`. A state dictionary maps parameters by group order and
contains no tensor values: plain SGD has no momentum or per-parameter step
state. Model parameters remain the same native objects during optimizer
configuration restoration. Snapshots and loaded configuration do not alias
the caller's mutable dictionaries.

## Native scope

This entry uses F32 leaf parameters of rank 0 through 4 and the command's
binary32 learning-rate conversion. Distinct leaves may share native storage;
their ordered updates and shared version increments are preserved. Every
parameter belongs to one TensorSession. Duplicate parameter handles, mixed
sessions, nonleaf parameters, unsupported dtypes, unsupported rank and invalid
rates are rejected before parameter mutation.

Momentum, dampening, weight decay, Nesterov, maximize, differentiable updates,
foreach and fused execution require their separately qualified native object
routes. A non-default request raises an explicit error. The existing wide
optimizer profiles remain available through the lower-level NativeSession;
this plain-SGD object does not silently select a different numerical profile.
The complete optimizer and Python frontend contracts remain open.

## Reproduce

Use the exact HIA executable being qualified and supply its complete SHA256:

```sh
python3 -I -S -B tests/native_python_optim_v1/run_native.py \
  --binary /path/to/heptatorch \
  --expected-sha256 c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf \
  --output /tmp/heptatorch-python-optim

python3 -I -S -B examples/native_optim.py \
  --binary /path/to/heptatorch \
  --expected-sha256 c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf
```

The 25 cases include real repeated training, independent parameter groups,
both zeroing modes, configuration restore and failed-restore atomicity,
closure behavior, empty parameters, native leaf aliases, multiple concurrent
callers and the explicit rank-N command boundary. An injected invalid handle
in the second command of a real two-parameter native update requires status
1 and verifies that the first parameter's bytes and version also roll back.
The same optimizer and native process must then recover normally. This is a
native transaction fault injection, with no numerical stub or fallback.

Every case finishes with the actual native object audit. The runner retains
complete request/response streams, independently reads every recorded frame,
checks clean native process exit, and pins the executable and executed Python
source before and after the run. `report.json` describes this finite optimizer
object qualification; it does not transfer a whole-runtime or full-PyTorch
acceptance result.

## Executed result

Both complete executions pass all 25 cases, 542 complete frame pairs and 26
clean native processes. Each archive includes every original execution record
and the exact Python sources used, with whole-archive member readback.

| Native image | Cases | Frames | Complete evidence |
| --- | ---: | ---: | --- |
| Tracked-scan3924, SHA256 `c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf` | 25/25 | 542 | [Report](evidence/native3924-v1.report.json), [manifest](evidence/native3924-v1.manifest.json), [all originals and example](evidence/native3924-v1.tar.gz) |
| F64-detach candidate, SHA256 `428b2f5bc1ce0ecd73b79b511dc132bb1a0a73e58d1ba410ad12650225b0cbe5` | 25/25 | 542 | [Report](evidence/f64-detach-candidate-v1.report.json), [manifest](evidence/f64-detach-candidate-v1.manifest.json), [all originals](evidence/f64-detach-candidate-v1.tar.gz) |

The public example separately executes four native iterations and prints
losses `[16.0, 4.0, 1.0, 0.25]`, final parameter `[0.25]`, and a successful
native object audit. Its complete transport records are included in the
tracked-scan3924 archive.
