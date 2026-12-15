"""A complete Python-visible step for the native kind-3 owned SGD interface.

Tensor arithmetic and optimizer state transitions execute in HIA. The caller
supplies an existing inner-frame exchange(bytes) -> bytes transport. Each step
sends one mode-1 operation, returns None on success, and raises the captured
RuntimeError after the native partial effects have been committed.
"""
import hashlib
import importlib.util
from pathlib import Path
import struct
import sys

_PARENT = Path(__file__).resolve().parent.parent / "typed_owned_sgd_options_v1/client.py"
_PARENT_SHA256 = "05bf5e2ecc712c15d5e6072eac573bb283f6f2175d08cce2cfb320be75ae0ac6"
_raw = _PARENT.read_bytes()
if hashlib.sha256(_raw).hexdigest() != _PARENT_SHA256:
    raise RuntimeError("the complete frozen options-SGD response decoder changed")
_spec = importlib.util.spec_from_file_location("heptatorch_owned_sgd_options_pytorch_v1_decoder", _PARENT)
_decoder = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = _decoder
exec(compile(_raw, str(_PARENT), "exec", dont_inherit=True, optimize=0), _decoder.__dict__)

OptimizerTransportError = _decoder.OptimizerTransportError
StepOutcome = _decoder.StepOutcome


def request(optimizer_handle):
    """Build exactly one explicit mode-1 step in the maintained v3 inner wire."""
    command = _decoder.captured_request(optimizer_handle)
    return b"HTORCH03" + struct.pack("<3Q", 1, 96, 0) + struct.pack("<8Q", *command)


def decode(raw):
    """Validate a complete single-step frame and its frozen captured outcome."""
    if type(raw) is not bytes or len(raw) < 32:
        raise ValueError("a complete owned-SGD response frame is required")
    magic, version, count, status = struct.unpack_from("<8s3Q", raw)
    if magic != b"HTORSP03" or version != 3:
        raise ValueError("wrong owned-SGD response protocol or version")
    if status:
        if count != 0 or len(raw) != 32:
            raise ValueError("a failed transport frame must contain no partial records")
        return _decoder.decode_response(status, None)
    if count != 1 or len(raw) != 128:
        raise ValueError("a mode-1 step requires exactly one complete 64-byte outcome")
    opcode, error, value, size = struct.unpack_from("<4Q", raw, 32)
    if error != 0 or opcode != 72 or size != 64:
        raise ValueError("wrong owned-SGD result record")
    return _decoder.decode_response(0, dict(opcode=opcode, value=value, payload=raw[64:]))


class OwnedSGDStep:
    """Python exception semantics for one existing native kind-3 optimizer.

This view does not create or own the optimizer handle. Its lifetime belongs to
the surrounding native session. It does not implement optimizer construction,
closures, hooks, serialization, sparse gradients, foreach, or fused execution.
The old mode-zero atomic command remains a separate low-level protocol.
"""
    __slots__ = ("_exchange", "_optimizer_handle")

    def __init__(self, exchange, optimizer_handle):
        if not callable(exchange):
            raise TypeError("exchange must be an inner-frame request/response callable")
        request(optimizer_handle)
        self._exchange = exchange
        self._optimizer_handle = optimizer_handle

    def step(self):
        """Perform one native step; return None or raise its actual RuntimeError."""
        raw = self._exchange(request(self._optimizer_handle))
        decode(raw).raise_for_error()
        return None
