# Half-precision Parameter native contracts

This regression runs the same 33 cases against explicitly identified clients and
HIA executables. Its principal population covers `float16` and `bfloat16`, ranks
zero through four, and both original source `requires_grad` states. Additional
cases cover a strided offset alias, ParameterList/ParameterDict registration,
disabled parameters, empty tensors, existing F32/F64 behavior and constructor
refusals.

Each accepted Parameter must be a distinct native leaf sharing the source's
actual Storage and Version. The source retains its original gradient flag.
Construction inside `no_grad()` still honors the explicitly requested Parameter
flag, as specified by the frozen upstream
[Parameter implementation](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/nn/parameter.py).

The runner executes real native casts and backwards with exact representable
seeds. When the original source is tracked, it also runs an independent backward
through that source and verifies that both gradient bindings remain distinct.
Mutation through one alias must update the other's bytes and increment their
shared Version once. Both release orders must leave the surviving alias usable;
the final weak Storage lock must expire after all aliases are released.

Four complete native Owner audits check construction, gradients/mutation,
the interval between releases and final cleanup. Eight-word Storage and Version
records, full transport frames, input source identities and terminal EOF records
are retained. The constructor-refusal group checks int64, int32, uint8, bool,
complex64, a non-Tensor input and an invalid gradient flag. The complex dtype
guard remains unchanged in this increment.

```sh
python3 -I -S -B tests/python_half_parameter_r52_v1/run.py \
  --client /absolute/complete-client \
  --binary /absolute/native/heptatorch \
  --expected-sha256 ACTUAL_NATIVE_SHA256 \
  --output /absolute/fresh-run \
  --label selected-client-and-image
```

The original-client/original-image and changed-client/original-image executions
remain separate from changed-client/successor-image execution. All failed
attempts retain their complete records. No source or numerical result transfers
automatically between images.

`readback.py` independently reads every archived member, every request/response
frame and every terminal record. It binds Parameter creation to its actual
atomic detach/enable transaction, reported source and gradient bytes to native
getter payloads, alias metadata to complete Storage/Version replies, and final
cleanup to actual weak-lock and Owner responses. These tests cover finite
Parameter behavior; the complete PyTorch frontend contract remains separate.
