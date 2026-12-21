# F32/F64 scalar fill_ on HIA storage

This increment adds `Tensor.fill_(scalar)` for no-autograd float32 and float64
tensors to the existing HIA command 163. It preserves the complex64/complex128
branch. Only the Python `Tensor.fill_` method changes; the HIA source, native
image, other Python AST nodes, and the other ten binding files are unchanged
from the recorded baseline. Newer independent `nn.py` changes must be retained
when applying this method to main.

The frozen 64-case Torch comparison includes ranks zero through eight,
transposed/permuted and offset views, gapped/overlapping/zero strides, empty
tensors, released roots, repeated writes, signed zero, infinities, NaNs,
subnormal and maximum finite values, accepted numeric scalar forms, rejected
inputs, and explicit refusal of grad-tracked targets. Observations include raw
IEEE bytes, base storage changes, shape/stride/offset, shared storage/version,
return identity, and exception class. Exception message text is retained but
is outside this qualification.

The first implementation passed 59 of 64 cases. Its five failures remain in
the package. The correction accepts zero-imaginary complex scalars for real
targets and maps nonzero imaginary components and scalar overflow to the
observed RuntimeError class. The unchanged matrix then passes 64/64 with 3,643
exact checks. The existing 44 complex fill cases also pass, with 5,334 checks.
The first and final real histories and complex regression contain 172 native
sessions and 4,546 exact request/response frames in total.

## Reproduce the recorded behavior

From a checkout, use Python's standard library only:

```sh
python3 -I -S -B tools/current_runtime/python_real_fill_v1/run.py --output /tmp/heptatorch-real-fill-replay
```

The output directory must not exist. The reader verifies all published files,
restores every indexed original with its mode, checks the complete unique
64-case Torch producer/terminal/reference archive, proves both method inverses,
and repeats all 4,546 frames through a process-forbidden native API adapter.
It reproduces the initial five failures and both passing comparisons. This is
an offline replay; it launches neither Torch nor the native executable.
The actual native image, HIA source, build record, complete process streams,
first failures, reference originals and SDK replies are retained in the packet.

Int64/bool targets, tensor-valued fills, general autograd, every rounding mode,
and full PyTorch/backend qualification remain open. The 3844/HTOPT067 default
and the overall HOLD qualification ledger are unchanged.
