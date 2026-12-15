"""Python step() return semantics for an existing native F32 kind-0 optimizer.

The native command performs all Tensor arithmetic and state transitions.
The exchange callback consumes and returns complete inner protocol frames.
"""
import struct


class OptimizerTransportError(RuntimeError):
    """The native transaction failed and its complete Owner changes rolled back."""

    def __init__(self, status):
        self.status = status
        super().__init__("optimizer transport frame failed with status " + str(status))


def request(optimizer_handle):
    if type(optimizer_handle) is not int or not 0 < optimizer_handle <= 0xffffffffffffffff:
        raise ValueError("optimizer_handle must be a nonzero unsigned 64-bit integer")
    return (b"HTORCH03" + struct.pack("<3Q", 1, 96, 0)
            + struct.pack("<8Q", 72, optimizer_handle, 0, 0, 0, 0, 0, 0))


def decode(raw):
    """Validate the entire original kind-0 response and return Python None."""
    if type(raw) is not bytes or len(raw) < 32:
        raise ValueError("a complete owned-SGD response frame is required")
    magic, version, count, status = struct.unpack_from("<8s3Q", raw)
    if magic != b"HTORSP03" or version != 3:
        raise ValueError("wrong owned-SGD response protocol or version")
    if status:
        if count != 0 or len(raw) != 32:
            raise ValueError("a failed transport frame must contain no partial records")
        raise OptimizerTransportError(status)
    if count != 1 or len(raw) != 64:
        raise ValueError("a kind-0 step requires exactly one complete empty-payload acknowledgment")
    opcode, error, value, size = struct.unpack_from("<4Q", raw, 32)
    if (opcode, error, value, size) != (72, 0, 1, 0):
        raise ValueError("wrong kind-0 owned-SGD acknowledgment")
    return None


class OwnedSGDStep:
    """A non-owning step view of one live native F32 kind-0 optimizer.

    The surrounding session owns construction and handle lifetime. This entry
    supports the declared native single-step protocol without a closure. It
    does not translate native transaction errors into typed mode-1 partial
    optimizer effects or implement optimizer hooks and serialization.
    """
    __slots__ = ("_exchange", "_optimizer_handle")

    def __init__(self, exchange, optimizer_handle):
        if not callable(exchange):
            raise TypeError("exchange must be an inner-frame request/response callable")
        request(optimizer_handle)
        self._exchange = exchange
        self._optimizer_handle = optimizer_handle

    def step(self):
        """Perform one native step and return None after the complete acknowledgment."""
        return decode(self._exchange(request(self._optimizer_handle)))
