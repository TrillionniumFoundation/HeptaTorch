"""Public out= and in-place return identities for existing native Tensor handles.

The native HIA transaction performs every data write and Version transition.
The surrounding session owns the handles. This module sends one complete
protocol frame and returns the original Python destination after validation.
"""
import struct


class WriteTransportError(RuntimeError):
    """The complete native write transaction returned an error status."""

    def __init__(self, status):
        self.status = status
        super().__init__("triangular write transport failed with status " + str(status))


def handle(value):
    if type(value) is not int or not 0 < value <= 0xffffffffffffffff:
        raise ValueError("Tensor handle must be a nonzero unsigned 64-bit integer")
    return value


def request(source, destination, diagonal, action):
    handle(source)
    if type(action) is not int or action not in (1, 2, 3, 4):
        raise ValueError("triangular write action must be 1, 2, 3 or 4")
    if action < 3:
        handle(destination)
    elif type(destination) is not int or destination != 0:
        raise ValueError("an in-place write has no separate destination field")
    if type(diagonal) is not int or not -(1 << 63) <= diagonal < (1 << 63):
        raise ValueError("diagonal must be a signed 64-bit integer")
    words = (60013, 1, action, source, destination, diagonal & 0xffffffffffffffff, 0, 0)
    return b"HTORCH03" + struct.pack("<3Q", 1, 96, 0) + struct.pack("<8Q", *words)


def decode(raw, destination_handle):
    handle(destination_handle)
    if type(raw) is not bytes or len(raw) < 32:
        raise ValueError("a complete native triangular write response is required")
    magic, version, count, status = struct.unpack_from("<8s3Q", raw)
    if magic != b"HTORSP03" or version != 3:
        raise ValueError("wrong native triangular write response protocol or version")
    if status:
        if count != 0 or len(raw) != 32:
            raise ValueError("a failed write frame must contain no partial result records")
        raise WriteTransportError(status)
    if count != 1 or len(raw) != 64:
        raise ValueError("a write requires exactly one complete empty-payload response")
    opcode, error, value, size = struct.unpack_from("<4Q", raw, 32)
    if (opcode, error, value, size) != (60013, 0, destination_handle, 0):
        raise ValueError("the native write did not return the existing destination handle")


class WriteSession:
    """Bind non-owning Tensor views to one live inner-frame exchange callback."""
    __slots__ = ("_exchange",)

    def __init__(self, exchange):
        if not callable(exchange):
            raise TypeError("exchange must consume and return complete inner protocol frames")
        self._exchange = exchange

    def tensor(self, tensor_handle):
        return TensorWriteView(self, tensor_handle)

    def _write(self, source, destination, diagonal, action):
        if not isinstance(source, TensorWriteView) or not isinstance(destination, TensorWriteView):
            raise TypeError("source and destination must be native TensorWriteView objects")
        if source._session is not self or destination._session is not self:
            raise ValueError("both Tensor handles must belong to the same live write session")
        destination_field = destination._handle if action < 3 else 0
        raw = self._exchange(request(source._handle, destination_field, diagonal, action))
        decode(raw, destination._handle)
        return destination


class TensorWriteView:
    """An existing native Tensor; construction does not acquire another native retain."""
    __slots__ = ("_session", "_handle")

    def __init__(self, session, tensor_handle):
        if not isinstance(session, WriteSession):
            raise TypeError("a live WriteSession is required")
        self._session = session
        self._handle = handle(tensor_handle)

    @property
    def native_handle(self):
        return self._handle

    def tril_(self, diagonal=0):
        """Execute the native lower-triangular in-place write and return self."""
        return self._session._write(self, self, diagonal, 3)

    def triu_(self, diagonal=0):
        """Execute the native upper-triangular in-place write and return self."""
        return self._session._write(self, self, diagonal, 4)


def tril(input, diagonal=0, *, out):
    """Execute the native lower-triangular out= write and return that same out object."""
    if not isinstance(input, TensorWriteView):
        raise TypeError("input must be a native TensorWriteView")
    return input._session._write(input, out, diagonal, 1)


def triu(input, diagonal=0, *, out):
    """Execute the native upper-triangular out= write and return that same out object."""
    if not isinstance(input, TensorWriteView):
        raise TypeError("input must be a native TensorWriteView")
    return input._session._write(input, out, diagonal, 2)
