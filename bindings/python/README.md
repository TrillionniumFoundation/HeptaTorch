# Python access to the HIA native session

This standard-library module exposes the existing persistent owned Tensor
protocol. HIA performs tensor arithmetic, differentiation, allocation, alias
and version management, and atomic frame rollback.

## Run the example

From the repository root:

~~~sh
make native3838-retain800-build \
  HT3838_RETAIN800_OUTPUT=/tmp/heptatorch3838-build
python3 -I -S -B examples/native_session.py \
  --binary /tmp/heptatorch3838-build/native/build/native-first/heptatorch
~~~

The example sends creation, multiplication, summation, backward, gradient read,
value read and object audit in one frame. It returns the sum of squares of
`[2, 3]` and its gradient.

## Tensor objects

`TensorSession` owns the native process; its `Tensor` objects refer to actual native handles. Add `bindings/python` to the import path for your application:

```python
from heptatorch import TensorSession

with TensorSession("/tmp/heptatorch3838-build/native/build/native-first/heptatorch") as session:
    x = session.tensor([2.0, 3.0], requires_grad=True)
    loss = (x * x).sum()
    loss.backward()
    print(loss.item())       # 13.0
    print(x.grad.tolist())   # [4.0, 6.0]
    x.sgd_(0.125)
    print(x.tolist())        # [1.5, 2.25]
```

The complete runnable example is `examples/native_tensor.py`. Its [actual execution](../../tests/native_python_tensor_v1/evidence/H-actual-v1/) and all 21 interface cases pass against the full 3838 image and physical admission. The cases and example use 23 native processes and 358 complete frame pairs.

The [unchanged21-case successor regression](../../tests/native_python_tensor3844_v1/evidence/H-actual-v1/) and public example also pass on the fully admitted3844 image. The original case bodies, expected results and process budgets are unchanged. Its actual example returns loss 13, gradient `[4, 6]` and the post-SGD values `[1.5, 2.25]`.

The interface includes literal/byte constructors, zeros/ones/full, F32/F64/int64/bool dtypes, live metadata, Tensor arithmetic, scalar operands, unary operations, matrix multiplication, sum/mean, transpose, explicit-shape view, clone, detach, Linear and MSE. Integer data infers int64, boolean-only data infers bool, and floating or empty data defaults to float32. `from_bytes` preserves literal little-endian payload bits.

`cumprod(dim)` and `cumsum(dim)` dispatch to the native inclusive scan commands. The3844 image adds untracked F32/F64 `cumprod`: all90 frozen cases pass, including empty, scalar, noncontiguous and zero-stride inputs, exact NaN payloads and F32 double-accumulator recovery. `as_strided(size, stride, storage_offset=None)` uses native element strides and offsets. F32 transpose keeps its existing gradient route; other supported dtypes use the native typed transpose. On the3844 image, grad-tracked floating `cumprod` remains an explicit native refusal. The3924 tracked-leaf image described below supplies the tested floating backward route. Use the3844 image for the newly qualified floating scan scope; the public3838 build shown above retains its own existing operations.

`backward` uses the native default Saved-release command; `retain_graph=True` uses its explicit native retention flag. `grad` returns a real native Tensor or `None`, and assignment/clearing changes the actual native gradient binding. `zero_grad(set_to_none=False)` invokes native gradient zeroing. The explicit `sgd_` method takes a binary32 learning rate and an F32 parameter; it is separate from a complete `torch.optim.SGD` object implementation.

All Tensor operands must belong to the same session. Tensor release is explicit; the session context releases its complete native owner. Concurrent high-level calls are serialized. Large logical reads use bounded native ranges. The current client accepts rank 0..64 literal shapes for four dtypes and routes higher-rank geometry through the versioned native profile. Its one-axis reductions and explicit-shape `view` retain their existing operation bounds. The low-level command client remains available for other native profiles. Higher-order graph construction and floating scalar promotion for integral tensors raise explicit errors. Full frontend coverage remains open in the repository acceptance ledger.

## Rank-N objects and tracked scans

The [rank-N client regression](../../tests/python_rankn_transport_v1/) passes all26 new cases and all21 predecessor cases on the exact3924 tracked-leaf image `c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf`. This covers rank5/rank6/rank64 literal import, F32/F64/int64/bool metadata and exact bytes, empty tensors, nonzero-offset/zero-stride aliases, transpose and lifetime, and tracked F32/F64 cumsum/cumprod with actual native gradients. All48 native processes close cleanly; all719 complete frame pairs have independent readback.

Use that3924 image for higher-rank and tracked-scan calls. `from_bytes`, `tensor` and bounded `full` construction support the new geometry; `as_strided` uses actual initialized Storage bounds. `to_bytes` and `tolist` read large logical tensors through bounded native alias/read/release transactions. Literal construction still fits one request frame, while explicit-shape `view` retains rank0..4. The original3844 build remains the separately qualified public default until its full successor integration completes.

The regression directory includes runnable26/21-case commands, full source inverses, all prior failed probes, and a complete801-record archive with719 independently checked current frames. Full frontend and packaging contracts remain open.

## Client API

Add `bindings/python` to your application's Python import path, then import
`NativeSession`, `Payload` and `reference` from `heptatorch`.

- `session.request(commands)` submits one atomic frame and returns `Response`
  objects with `opcode`, `value` and raw `payload`.
- `session.command(opcode, *fields)` submits one command.
- `Payload(data, alignment)` appends bytes and supplies their absolute offset.
  Alignments are 1, 2, 4 and 8.
- `reference(n)` refers to an earlier command's actual result in the same frame.
  Returned handles retain all 64 bits.
- `session.exchange(body)` sends an explicitly encoded public application body
  for additional versioned profiles without changing its bytes.

Ordinary packets use `HTORCH03`. Versioned query2/query3 inspection and the
documented wide-optimizer commands use their original single-command envelopes.
Contracts are in [the Tensor protocol](../../tools/tensor_objects/PROTOCOL.md)
and the corresponding runtime source and qualification records.

Use a context manager or call `close()`. A rejected atomic frame raises
`NativeError` with its integer `status`; the session remains usable. Transport
failures and timeouts close the owned process without retrying a request whose
commit outcome may be unknown. Calls from multiple threads are serialized.

`timeout` is one absolute deadline for the complete request and response.
`expected_sha256` checks the complete executable before launch; normal close
checks its unchanged bytes again. `trace_directory` creates complete binary
request/response streams, a streaming frame index, stderr and a terminal record.
Tracing is optional; frame events do not accumulate in memory.

## Validation and scope

Packet checks compare 42 complete bodies with the frozen public producer. They
retain 13 caller-boundary refusals, an atomic-refusal-record check and nine
private-process controls for fragmented responses, full-width values, rejection,
bad envelopes/opcodes/extents, EOF, stderr, deadlines and trace failure.

`tests/native_python_session_v1/run_native.py` separately exercises four actual
HIA sessions: differentiation, atomic rollback/recovery, the exact 1 MiB request
boundary, and concurrent callers. Its result belongs to its own complete
source, image, admission and native process records.

Complete Python/C++ PyTorch object and API compatibility remains tracked by the
repository's `frontend-dispatch` contract.

## Completed native execution

The [complete actual3838 record](../../tests/native_python_session_v1/evidence/H-actual-v1/) contains four test sessions and the public example: 49 complete request/response frame pairs across five cleanly closed native processes. The executed checks cover F32 backward, atomic rollback and recovery, exactly one MiB of request data, and four concurrent Python callers. All 43 original records are archived and have passed independent whole-byte, mode and gzip CRC/EOF restoration. The native phase took 4.306 seconds and the public example took 0.583 seconds; these are scoped run durations, not performance benchmarks.
