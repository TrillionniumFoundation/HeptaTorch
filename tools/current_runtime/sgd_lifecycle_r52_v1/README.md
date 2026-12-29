# SGD closure and native-reference correction

The canonical Python optimizer asks opcode 91 whether a parameter has a gradient.
Every nonzero response publishes one owned native Tensor reference. Its old
`step` and `zero_grad` paths kept that reference without giving it to a Python
Tensor or releasing it. Repeated optimizer calls could therefore keep gradient
Storage alive after the parameter binding and all caller-held references were
released.

The canonical successor balances that temporary reference immediately. The
parameter's native gradient binding continues to own the actual gradient. No
numerical update or gradient-zero operation is performed in Python. The matching
R51 client already balances the references, so this composition preserves its
existing query, stateful SGD, Adam and AdamW implementations.

Both clients also execute an SGD closure within `enable_grad()`, restoring the
caller mode on normal return and on any exception. The closure runs exactly once
and its original result is returned. This follows the frozen upstream
[SGD implementation](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/optim/sgd.py).

## Compose a complete client

```sh
python3 -I -S -B tools/current_runtime/sgd_lifecycle_r52_v1/apply.py \
  --client-source /absolute/r51-build/candidate/canonical-client14 \
  --output /absolute/fresh-sgd-client
```

The same entry accepts the R51 matching `client14`. It checks the original
optimizer identity and copies all fourteen client files. Only `optim.py` changes;
the composition record identifies every before/after file. This allows separate
client-file overlays to compose without mutating the immutable R51 archive.

The repository's `bindings/python/heptatorch/optim.py` has the same canonical
reference and closure corrections while retaining its original F64 command for
its existing native profile. The explicit R51 overlay additionally routes F64
SGD to command 61130. The canonical R51 client still used retired command 60130,
which now names gradient-mode control; its six actual update failures remain in
the first successor run. Matching already uses 61130 and is unchanged there.

The HIA source and native executable remain unchanged by this client overlay.
Native numerical and lifetime execution is required separately; source
composition alone does not qualify behavior or the complete optimizer contract.

## Native regression

The [26-case lifecycle regression](../../../tests/python_sgd_lifecycle_r52_v1/)
checks actual F32/F64 updates, missing and shared gradients, caller-held gradient
references, both zeroing modes, and an injected late invalid-handle failure in a
real native update transaction. Gradient Storage expiration is checked through
native weak locks and the complete eight-word Storage record. The regression
also checks closure modes, returned loss identity, exact gradient and parameter
values, ordinary exceptions and `BaseException` restoration. Every process keeps
full request/response frames and a clean-EOF record.

The final clients both pass all 26 cases on freshly built R51 image
`05ecd9764ade57fccade230ff378d6a9b9430b09993a2300c5b5bd57a33b7310`.
Canonical moves from 5/26 through the preserved 20/26 first successor to 26/26;
matching moves from 20/26 to 26/26. The two final runs contain 3,086 complete
frame pairs. [All original records and pure readback](../../../tests/python_sgd_lifecycle_r52_v1/evidence/)
retain all five executions, their complete clients, the cold-build record,
130 cleanly closed native processes and 6,688 frame pairs.
