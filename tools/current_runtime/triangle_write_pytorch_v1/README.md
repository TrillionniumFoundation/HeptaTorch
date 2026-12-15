# Public triangular write entry

`client.py` exposes the return-object behavior of `tril(input, diagonal, out=target)`, `triu(input, diagonal, out=target)`, `TensorWriteView.tril_()` and `TensorWriteView.triu_()` for existing handles in one live native session. The out= calls return the supplied Python target object; the in-place calls return self. The exact native response must name that existing handle and contain no payload.

Each method sends one complete opcode-60013 transaction. HIA performs all masking, byte writes, address validation and Version changes. The Python layer contains no Tensor arithmetic, simulated write results or numerical fallback. Session and Tensor wrappers hold no additional native retain; the caller retains responsibility for construction and lifetime in the surrounding runtime.

```python
session = WriteSession(exchange_complete_inner_frame)
source = session.tensor(source_handle)
target = session.tensor(target_handle)
assert tril(source, diagonal=-1, out=target) is target
assert source.triu_(diagonal=1) is source
```

`exchange_complete_inner_frame` must execute the actual native transaction and return all original response bytes. Failed transactions raise `WriteTransportError` carrying the native status; complete response framing and existing-handle identity are checked before returning a Python object. Both operands must be bound to the same `WriteSession`.

The initial entry accepts the frozen signed-64 diagonal domain and the native same-dtype/same-shape write contract. Its out argument is required. Other triangular and Tensor APIs are separate frontend work. Publication of this transport source alone is not a numerical qualification; that requires the fixed actual-Torch population and complete native Owner observations on the same ELF.
