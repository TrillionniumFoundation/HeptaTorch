"""Tensor objects that submit numerical work to an owned HIA process."""
from dataclasses import dataclass
from enum import Enum
import math
import numbers
import operator
import struct
import threading
import weakref
import warnings

from ._native import MAX_BODY_BYTES, NativeError, NativeSession, Payload, ProtocolError, reference
from . import _rankn


_WARN_ALWAYS = False
_WARN_ALWAYS_LOCK = threading.Lock()


def set_warn_always(b: bool, /) -> None:
    """Control repetition at the client's existing warning sites."""
    global _WARN_ALWAYS
    if type(b) is not bool:
        cls = type(b)
        name = type.__dict__["__name__"].__get__(cls)
        flags = type.__dict__["__flags__"].__get__(cls)
        if flags & (1 << 8) or not flags & (1 << 9):
            module = type.__dict__["__module__"].__get__(cls)
            if module != "builtins":
                name = module + "." + name
        raise RuntimeError("setWarnOnlyOnce expects a bool, but got " + name)
    with _WARN_ALWAYS_LOCK:
        _WARN_ALWAYS = b


def is_warn_always_enabled() -> bool:
    """Return the process-wide warning repetition setting."""
    with _WARN_ALWAYS_LOCK:
        return _WARN_ALWAYS


_TRANSPOSE_WARNED = set()
_TRANSPOSE_WARNING_LOCK = threading.Lock()


def _warn_transpose_once(key, message):
    if not is_warn_always_enabled():
        with _TRANSPOSE_WARNING_LOCK:
            if key in _TRANSPOSE_WARNED:
                return
            _TRANSPOSE_WARNED.add(key)
    warnings.warn(message, UserWarning, stacklevel=3)


_SCALAR_REQUIRES_GRAD_WARNED = False
_SCALAR_REQUIRES_GRAD_WARNING_LOCK = threading.Lock()


def _warn_scalar_requires_grad_once():
    global _SCALAR_REQUIRES_GRAD_WARNED
    if is_warn_always_enabled():
        return True
    with _SCALAR_REQUIRES_GRAD_WARNING_LOCK:
        if _SCALAR_REQUIRES_GRAD_WARNED:
            return False
        _SCALAR_REQUIRES_GRAD_WARNED = True
    return True


def _dispatch_scalar_requires_grad_warning(in_exception=False):
    try:
        warnings.warn(
            "Converting a tensor with requires_grad=True to a scalar may lead to unexpected behavior.\n"
            "Consider using tensor.detach() first.",
            UserWarning, stacklevel=3)
    except BaseException as warning_error:
        if not in_exception:
            raise
        # PyWarningHandler prints a warning error without replacing the body error.
        import sys
        if isinstance(warning_error, SystemExit):
            raise
        warning_error.__traceback__ = None
        warning_error.__context__ = None
        sys.last_exc = warning_error
        sys.last_type = type(warning_error)
        sys.last_value = warning_error
        sys.last_traceback = None
        hook = getattr(sys, "excepthook", None)
        if hook is None:
            sys.stderr.write("sys.excepthook is missing\n")
            sys.__excepthook__(type(warning_error), warning_error, None)
        else:
            try:
                hook(type(warning_error), warning_error, None)
            except SystemExit:
                raise
            except BaseException as hook_error:
                hook_error.__context__ = None
                sys.stderr.write("Error in sys.excepthook:\n")
                sys.__excepthook__(type(hook_error), hook_error, hook_error.__traceback__)
                sys.stderr.write("\nOriginal exception was:\n")
                sys.__excepthook__(type(warning_error), warning_error, None)


_REDUCTION_UNSPECIFIED = object()


class DType(Enum):
    float32 = 0
    bool = 1
    int64 = 2
    float64 = 4
    float16 = 5
    bfloat16 = 6
    complex64 = 7
    complex128 = 8
    uint8 = 9
    int8 = 10
    int16 = 11
    int32 = 12

    @property
    def format(self):
        return {0: "f", 1: "?", 2: "q", 4: "d", 5: "e", 6: "H", 7: "ff", 8: "dd", 9: "B", 10: "b", 11: "h", 12: "i"}[self.value]

    @property
    def itemsize(self):
        return struct.calcsize("<" + self.format)

    def __repr__(self):
        return "heptatorch." + self.name


float32, float64, int64, bool_dtype = (
    DType.float32, DType.float64, DType.int64, DType.bool
)
complex64, complex128 = DType.complex64, DType.complex128
float16, bfloat16 = DType.float16, DType.bfloat16
int8, int16, int32 = DType.int8, DType.int16, DType.int32
uint8 = DType.uint8


def _flag(value, name):
    if type(value) is not bool:
        raise TypeError(name + " must be bool")
    return int(value)


def _integer(value, name):
    if isinstance(value, bool):
        raise TypeError(name + " must be an integer")
    return operator.index(value)


def _shape(shape, *, max_rank=64):
    if isinstance(shape, numbers.Integral):
        shape = (shape,)
    result = tuple(_integer(x, "dimension") for x in shape)
    if len(result) > max_rank or any(x < 0 or x > 262144 for x in result):
        raise ValueError(f"native shapes have rank 0..{max_rank} and dimensions 0..262144")
    if math.prod(result) > 16777216:
        raise ValueError("native Tensor exceeds the element bound")
    return result


def _reshape_shape(shape):
    """Validate the signed shape sent to native shape inference."""
    if len(shape) == 1 and isinstance(shape[0], (tuple, list)):
        shape = shape[0]
    shape = tuple(_integer(x, "dimension") for x in shape)
    if len(shape) > 4 or any(x < -1 or x > 262144 for x in shape):
        raise ValueError("native reshape has rank 0..4 and dimensions -1..262144")
    if shape.count(-1) > 1:
        raise ValueError("only one reshape dimension may be inferred")
    if math.prod(x for x in shape if x != -1) > 16777216:
        raise ValueError("native Tensor exceeds the element bound")
    return shape


def _axis(dim, rank, *, insertion=False, scalar=False):
    dim = _integer(dim, "dim")
    bound = rank + 1 if insertion else max(rank, int(scalar))
    if not -bound <= dim < bound:
        raise IndexError("dimension is outside the Tensor rank")
    return dim + bound if dim < 0 else dim


def _flatten(data, depth=0):
    if isinstance(data, (list, tuple)):
        if depth >= 64:
            raise ValueError("native literal tensors have rank at most 64")
        if not data:
            return (0,), []
        children = [_flatten(x, depth + 1) for x in data]
        shape = children[0][0]
        if any(child[0] != shape for child in children):
            raise ValueError("tensor data must be rectangular")
        values = [value for child in children for value in child[1]]
        if len(values) > MAX_BODY_BYTES - 160:
            raise ValueError("literal data exceeds the native request bound")
        return (len(data),) + shape, values
    if not isinstance(data, numbers.Complex):
        raise TypeError("tensor data must contain real or complex numbers or booleans")
    return (), [data]


def _dtype(dtype, values):
    if dtype is not None:
        if not isinstance(dtype, DType):
            raise TypeError("dtype must be a heptatorch DType")
        return dtype
    if any(isinstance(x, numbers.Complex) and not isinstance(x, numbers.Real) for x in values):
        return complex64
    if not values or any(not isinstance(x, numbers.Integral) for x in values):
        return float32
    if all(isinstance(x, bool) for x in values):
        return bool_dtype
    return int64


def _reduced_scalar(value, dtype):
    """Encode the source Python scalar; HIA performs the target conversion."""
    conversion_error = ("value cannot be converted to type " +
                        ("c10::Half" if dtype is float16 else "c10::BFloat16") +
                        " without overflow")
    if not isinstance(value, numbers.Complex):
        raise TypeError("reduced floating-point input must be a numeric scalar")
    if isinstance(value, bool):
        return 1, int(value)
    if isinstance(value, numbers.Integral):
        value = int(value)
        if value < -(1 << 63):
            raise OverflowError("can't convert negative int to unsigned")
        if value >= (1 << 64):
            raise OverflowError("int too big to convert")
        if value < (1 << 63):
            return 2, value & ((1 << 64) - 1)
        # An unsigned Python scalar is encoded as binary64 for this ABI.
        # The target precision and overflow check remain in HIA.
        return 4, struct.unpack("<Q", struct.pack("<d", value))[0]
    if not isinstance(value, numbers.Real):
        if value.imag != 0:
            raise RuntimeError(conversion_error)
        value = value.real
    return 4, struct.unpack("<Q", struct.pack("<d", value))[0]


def _pack_reduced(values, dtype, native, numel=1):
    """Convert source scalars through the native 204 ABI and encode its words."""
    result = bytearray()
    per_frame = min(256, (MAX_BODY_BYTES - 32) // 64)
    for start in range(0, len(values), per_frame):
        commands = [(204, 1, 1, dtype.value, *_reduced_scalar(value, dtype), numel)
                    for value in values[start:start + per_frame]]
        try:
            rows = native.request(commands)
        except NativeError as error:
            if error.status == 7:
                name = "c10::Half" if dtype is float16 else "c10::BFloat16"
                raise RuntimeError(
                    f"value cannot be converted to type {name} without overflow") from None
            raise
        if len(rows) != len(commands) or any(row.payload or row.value > 65535 for row in rows):
            raise ProtocolError("invalid native reduced scalar conversion")
        for row in rows:
            result.extend(struct.pack("<H", row.value))
    return bytes(result)


def _decode_bfloat16(raw):
    """Decode the wire exponent and fraction without target arithmetic."""
    return [struct.unpack("<f", struct.pack("<I", word << 16))[0]
            for (word,) in struct.iter_unpack("<H", raw)]


def _signed_scalar(value, dtype, *, literal=False):
    """Validate a host scalar before encoding one signed native storage word."""
    scalar_type = dtype.name if literal else {
        int8: "int8_t", int16: "int16_t", int32: "int"}[dtype]
    conversion_error = f"value cannot be converted to type {scalar_type} without overflow"
    if isinstance(value, numbers.Integral):
        value = int(value)
        if literal:
            if not -(1 << 63) <= value < (1 << 63):
                raise ValueError("Overflow when unpacking long long")
        else:
            if value < -(1 << 63):
                raise OverflowError("can't convert negative int to unsigned")
            if value >= (1 << 64):
                raise OverflowError("int too big to convert")
    elif not isinstance(value, numbers.Real):
        if literal:
            return int(value)
        if not isinstance(value, numbers.Complex):
            raise TypeError("integer fill requires a numeric scalar")
        if value.imag != 0:
            raise RuntimeError(conversion_error)
        value = value.real
    bits = dtype.itemsize * 8
    # Check the source value before truncation, including NaN and infinity.
    if not -(1 << (bits - 1)) <= value < (1 << (bits - 1)):
        raise RuntimeError(conversion_error)
    return int(value)


def _pack(values, dtype, *, literal=False):
    if dtype is bfloat16:
        raise TypeError("bfloat16 scalar packing requires the native converter")
    if dtype in (complex64, complex128):
        # Wire encoding only; the HIA runtime performs Tensor arithmetic.
        pairs = [complex(value) for value in values]
        components = [part for value in pairs for part in (value.real, value.imag)]
        return struct.pack("<" + str(len(components)) + dtype.format[0], *components)
    if dtype in (int8, int16, int32):
        values = [_signed_scalar(x, dtype, literal=literal) for x in values]
    elif dtype is int64:
        values = [int(x) for x in values]
    return struct.pack("<" + str(len(values)) + dtype.format, *values)


def _literal(raw, shape, dtype, requires_grad, command_count=1):
    """One typed constructor; its sole configuration/data payload follows all records."""
    if len(raw) != math.prod(shape) * dtype.itemsize:
        raise ValueError("complete literal byte extent does not match its shape")
    if requires_grad and dtype not in (float32, float64, complex64, complex128):
        raise TypeError("only floating-point tensors can require gradients")
    data_offset = 32 + 64 * command_count + 64
    if data_offset + len(raw) > MAX_BODY_BYTES:
        raise ValueError("literal data exceeds the native request bound")
    config = struct.pack("<8Q", len(shape), requires_grad,
                         *(shape + (0,) * (4 - len(shape))), data_offset, len(raw))
    return (97, dtype.value, Payload(config + raw))


@dataclass(frozen=True)
class TensorMetadata:
    shape: tuple
    strides: tuple
    numel: int
    dtype: DType
    requires_grad: bool
    is_leaf: bool
    incarnation: int
    storage_id: int
    version_id: int
    version: int
    storage_offset_bytes: int
    storage_bytes: int


_NO_GRAD_VIEW_REBASE_ERROR = (
    "A view was created in no_grad mode and its base or another view of its base has been "
    "modified inplace with grad mode enabled. Given that this use case is ambiguous and "
    "error-prone, it is forbidden. You can clarify your code by moving both the view and "
    "the inplace either both inside the no_grad block (if you don't want the inplace to be "
    "tracked) or both outside (if you want the inplace to be tracked)."
)

_TOKEN = object()


class _NativeGradNode:
    """Immutable identity and name returned by the native graph inspection ABI."""

    __slots__ = ("_identity", "_description", "__weakref__")

    def __init__(self, identity, description, *, _key=None):
        if _key is not _TOKEN:
            raise TypeError("read a native autograd Node through Tensor.grad_fn")
        object.__setattr__(self, "_identity", identity)
        object.__setattr__(self, "_description", description)

    def __setattr__(self, name, value):
        raise AttributeError("native autograd Node fields are read-only")

    def __delattr__(self, name):
        raise AttributeError("native autograd Node fields are read-only")

    def name(self):
        return type(self).__name__

class TransposeBackward0(_NativeGradNode):
    __slots__ = ()

class PermuteBackward0(_NativeGradNode):
    __slots__ = ()

class AsStridedBackward0(_NativeGradNode):
    __slots__ = ()

class CloneBackward0(_NativeGradNode):
    __slots__ = ()

class MulBackward0(_NativeGradNode):
    __slots__ = ()

_GRAD_NODE_TYPES = {
    1: TransposeBackward0,
    2: PermuteBackward0,
    3: AsStridedBackward0,
    4: CloneBackward0,
    5: MulBackward0,
}

def _native_grad_node(session, row):
    if row.value == 0:
        if row.payload:
            raise ProtocolError("native empty grad_fn returned a payload")
        return None
    node_type = _GRAD_NODE_TYPES.get(row.value)
    if node_type is None or len(row.payload) != 48:
        raise ProtocolError("invalid native grad_fn result")
    abi, node, birth, epoch, kind, provenance = struct.unpack("<6Q", row.payload)
    if abi != 1 or not node or not birth or epoch < birth or not kind or not provenance:
        raise ProtocolError("invalid native grad_fn identity")
    if row.value == 5 and (kind != 3 or provenance != 3 or epoch != birth):
        raise ProtocolError("invalid native Mul grad_fn identity")
    identity = (node, birth, epoch)
    description = (row.value, kind, provenance)
    result = session._grad_nodes.get(identity)
    if result is None:
        result = node_type(identity, description, _key=_TOKEN)
        session._grad_nodes[identity] = result
    elif type(result) is not node_type or result._description != description:
        raise ProtocolError("native grad_fn identity changed without a new generation")
    return result


class TensorSession:
    """Own a HIA process and all Tensor handles created through this client."""

    def __init__(self, binary, *, deterministic_algorithms=False,
                 fill_uninitialized_memory=True, **options):
        _flag(deterministic_algorithms, "deterministic_algorithms")
        _flag(fill_uninitialized_memory, "fill_uninitialized_memory")
        self.native = NativeSession(binary, **options)
        self._gate = threading.RLock()
        self._tensors = weakref.WeakValueDictionary()
        self._grad_nodes = weakref.WeakValueDictionary()
        try:
            self.set_deterministic_settings(
                deterministic_algorithms=deterministic_algorithms,
                fill_uninitialized_memory=fill_uninitialized_memory)
        except BaseException:
            self.native.close()
            raise

    def get_deterministic_settings(self):
        """Query the native session's deterministic allocation settings."""
        with self._gate:
            row = self.native.command(60083)
            if row.payload or row.value not in (0, 1, 2, 3):
                raise ProtocolError("invalid native deterministic settings")
            return {"deterministic_algorithms": bool(row.value & 1),
                    "fill_uninitialized_memory": bool(row.value & 2)}

    def set_deterministic_settings(self, *, deterministic_algorithms,
                                   fill_uninitialized_memory):
        """Atomically set both native deterministic allocation flags."""
        deterministic = _flag(deterministic_algorithms, "deterministic_algorithms")
        fill = _flag(fill_uninitialized_memory, "fill_uninitialized_memory")
        with self._gate:
            row = self.native.command(60082, deterministic, fill)
            if row.payload or row.value != deterministic + 2 * fill:
                raise ProtocolError("native deterministic settings were not applied")

    def are_deterministic_algorithms_enabled(self):
        return self.get_deterministic_settings()["deterministic_algorithms"]

    def use_deterministic_algorithms(self, mode):
        _flag(mode, "mode")
        with self._gate:
            current = self.get_deterministic_settings()
            self.set_deterministic_settings(
                deterministic_algorithms=mode,
                fill_uninitialized_memory=current["fill_uninitialized_memory"])

    @property
    def fill_uninitialized_memory(self):
        return self.get_deterministic_settings()["fill_uninitialized_memory"]

    @fill_uninitialized_memory.setter
    def fill_uninitialized_memory(self, mode):
        _flag(mode, "fill_uninitialized_memory")
        with self._gate:
            current = self.get_deterministic_settings()
            self.set_deterministic_settings(
                deterministic_algorithms=current["deterministic_algorithms"],
                fill_uninitialized_memory=mode)

    @property
    def closed(self):
        return self.native.closed

    def _handle(self, tensor):
        if not isinstance(tensor, Tensor) or tensor._session is not self:
            raise ValueError("all Tensor operands must belong to this TensorSession")
        if self.closed or tensor._released:
            raise ProtocolError("Tensor or its native session has been released")
        return tensor._handle

    def _release_owned_public_reference(self, handle, *, rankn=False):
        """Balance one owned result without releasing its cached Python Tensor."""
        try:
            row = self.native.command(147, 1, 5, handle) if rankn else self.native.command(41, handle)
        except NativeError as error:
            if error.status != 7 or rankn:
                raise
            row = self.native.command(147, 1, 5, handle)
        if row.value != 1 or row.payload:
            raise ProtocolError("native owned Tensor reference release did not succeed")

    def _wrap(self, row, *, rankn=False):
        handle = row.value
        if row.payload or not 0 < handle < 1 << 64 or not handle >> 32 \
                or (handle >> 24) & 255 != 1:
            raise ProtocolError("native operation did not return a public Tensor handle")
        found = self._tensors.get(handle)
        if found is not None:
            if found._released:
                raise ProtocolError("native operation republished a released handle")
            found._rankn = found._rankn or rankn
            return found
        result = Tensor(self, handle, _key=_TOKEN)
        result._rankn = rankn
        self._tensors[handle] = result
        return result

    def tensor(self, data, *, dtype=None, requires_grad=False, device="cpu"):
        if device != "cpu":
            raise ValueError("this native session exposes CPU tensors")
        requires = _flag(requires_grad, "requires_grad")
        shape, values = _flatten(data)
        shape, dtype = _shape(shape), _dtype(dtype, values)
        with self._gate:
            raw = (_pack_reduced(values, dtype, self.native) if dtype in (float16, bfloat16)
                   else _pack(values, dtype, literal=True))
            commands = _rankn.literal_commands(raw, shape, dtype, requires, _literal)
            return self._wrap(self.native.request(commands)[0], rankn=len(shape) > 4)

    def from_bytes(self, data, shape, *, dtype=float32, requires_grad=False):
        """Import literal little-endian values without a Python floating-point conversion."""
        if not isinstance(data, (bytes, bytearray, memoryview)):
            raise TypeError("data must be bytes-like")
        shape, dtype = _shape(shape), _dtype(dtype, [])
        commands = _rankn.literal_commands(bytes(data), shape, dtype,
                                          _flag(requires_grad, "requires_grad"), _literal)
        with self._gate:
            return self._wrap(self.native.request(commands)[0], rankn=len(shape) > 4)

    def full(self, shape, fill_value, *, dtype=None, requires_grad=False):
        shape, dtype = _shape(shape), _dtype(dtype, [fill_value])
        flag = _flag(requires_grad, "requires_grad")
        with self._gate:
            if dtype is float32 and len(shape) <= 4:
                bits = struct.unpack("<I", _pack([fill_value], dtype))[0]
                commands = [(38, len(shape), flag, *(shape + (0,) * (4 - len(shape))), bits)]
            else:
                count = math.prod(shape)
                overhead = 160 if len(shape) <= 4 else 32 + 64 * (1 + flag) + 32 + 16 * len(shape)
                if overhead + count * dtype.itemsize > MAX_BODY_BYTES:
                    raise ValueError("typed literal fill exceeds the native request bound")
                raw = (_pack_reduced([fill_value], dtype, self.native, count)
                       if dtype in (float16, bfloat16) else _pack([fill_value], dtype))
                commands = _rankn.literal_commands(raw * count, shape, dtype, flag, _literal)
            return self._wrap(self.native.request(commands)[0], rankn=len(shape) > 4)

    def zeros(self, shape, *, dtype=float32, requires_grad=False):
        dtype = float32 if dtype is None else dtype
        return self.full(shape, 0, dtype=dtype, requires_grad=requires_grad)

    def ones(self, shape, *, dtype=float32, requires_grad=False):
        dtype = float32 if dtype is None else dtype
        return self.full(shape, 1, dtype=dtype, requires_grad=requires_grad)

    def linear(self, input, weight, bias=None):
        with self._gate:
            return self._wrap(self.native.command(
                15, self._handle(input), self._handle(weight),
                0 if bias is None else self._handle(bias)))

    def mse_loss(self, input, target):
        with self._gate:
            return self._wrap(self.native.command(
                16, self._handle(input), self._handle(target)))

    def audit(self):
        with self._gate:
            row = self.native.command(53)
            if row.value != 1 or row.payload:
                raise ProtocolError("native object audit did not succeed")
            return True

    def close(self):
        with self._gate:
            self.native.close()

    def __enter__(self):
        self.native.__enter__()
        return self

    def __exit__(self, kind, error, traceback):
        with self._gate:
            return self.native.__exit__(kind, error, traceback)


class Tensor:
    """A public native handle. Python holds no numerical Tensor implementation."""

    __slots__ = ("_session", "_handle", "_released", "_rankn", "__weakref__")

    @property
    def grad_fn(self):
        """Read the native graph and retain the identity of a held Node."""
        with self._session._gate:
            handle = self._session._handle(self)
            try:
                row = self._session.native.command(96, handle, 5)
            except NativeError as error:
                if error.status == 64115:
                    raise RuntimeError(_NO_GRAD_VIEW_REBASE_ERROR) from None
                raise
            return _native_grad_node(self._session, row)

    def __init__(self, session, handle, *, _key=None):
        if _key is not _TOKEN:
            raise TypeError("create a Tensor through TensorSession.tensor or native operations")
        self._session, self._handle, self._released = session, handle, False
        self._rankn = False

    def __repr__(self):
        state = "released" if self._released or self._session.closed else "live"
        return f"heptatorch.Tensor(handle={self._handle}, {state})"

    def metadata(self):
        with self._session._gate:
            handle = self._session._handle(self)
            if self._rankn:
                return _rankn.metadata(self, handle)
            try:
                meta, typed = self._session.native.request([(13, handle), (96, handle, 0)])
            except NativeError as error:
                if error.status != 7:
                    raise
                result = _rankn.metadata(self, handle)
                self._rankn = True
                return result
            if meta.value != handle or len(meta.payload) != 128 or len(typed.payload) != 32:
                raise ProtocolError("incomplete native Tensor metadata")
            words = struct.unpack("<16Q", meta.payload)
            code, width, incarnation, leaf = struct.unpack("<4Q", typed.payload)
            try:
                dtype = DType(code)
            except ValueError as error:
                raise ProtocolError("unsupported native dtype in Tensor client") from error
            rank, count, requires = words[:3]
            if rank > 4 or width != dtype.itemsize or not incarnation \
                    or requires not in (0, 1) or leaf not in (0, 1):
                raise ProtocolError("invalid native Tensor metadata")
            shape, strides = words[3:3 + rank], words[7:7 + rank]
            if math.prod(shape) != count or words[14] % width:
                raise ProtocolError("inconsistent native shape or offset")
            return TensorMetadata(shape, strides, count, dtype, bool(requires), bool(leaf),
                                  incarnation, *words[11:])

    @property
    def shape(self):
        return self.metadata().shape

    @property
    def dtype(self):
        return self.metadata().dtype

    @property
    def device(self):
        self._session._handle(self)
        return "cpu"

    @property
    def requires_grad(self):
        return self.metadata().requires_grad

    @requires_grad.setter
    def requires_grad(self, value):
        if type(value) is not bool:
            raise RuntimeError("requires_grad must be a bool")
        with self._session._gate:
            self._session._handle(self)
            if self._rankn:
                raise NotImplementedError(
                    "requires_grad attribute assignment is limited to ordinary rank-0..4 tensors")
            metadata = self.metadata()
            if len(metadata.shape) > 4:
                raise NotImplementedError(
                    "requires_grad attribute assignment is limited to ordinary rank-0..4 tensors")
            if metadata.dtype.value not in (0, 1, 2, 9):
                raise NotImplementedError(
                    "requires_grad attribute assignment is admitted for float32 and non-differentiable dtypes")
            if not self.is_leaf:
                message = "you can only change requires_grad flags of leaf variables."
                if not value:
                    message += (
                        " If you want to use a computed variable in a subgraph "
                        "that doesn't require differentiation use var_no_grad = var.detach().")
                raise RuntimeError(message)
            if value and metadata.dtype is not float32:
                raise RuntimeError(
                    "only Tensors of floating point and complex dtype can require gradients")
            self.requires_grad_(value)

    @requires_grad.deleter
    def requires_grad(self):
        raise RuntimeError("requires_grad must be a bool")

    @property
    def is_leaf(self):
        return self.metadata().is_leaf

    @property
    def ndim(self):
        return len(self.shape)

    def dim(self):
        return self.ndim

    def numel(self):
        return self.metadata().numel

    def ndimension(self):
        return self.dim()

    def nelement(self):
        return self.numel()

    def element_size(self):
        return self.dtype.itemsize

    @property
    def nbytes(self):
        metadata = self.metadata()
        return metadata.numel * metadata.dtype.itemsize

    def is_floating_point(self):
        return self.dtype in (float16, bfloat16, float32, float64)

    def is_complex(self):
        return self.dtype in (complex64, complex128)


    def size(self, dim=None):
        shape = self.shape
        return shape if dim is None else shape[_integer(dim, "dim")]

    def stride(self, dim=None):
        strides = self.metadata().strides
        return strides if dim is None else strides[_integer(dim, "dim")]

    def storage_offset(self):
        metadata = self.metadata()
        return metadata.storage_offset_bytes // metadata.dtype.itemsize

    def requires_grad_(self, requires_grad=True):
        flag = _flag(requires_grad, "requires_grad")
        with self._session._gate:
            handle = self._session._handle(self)
            try:
                row = self._session.native.command(90, handle, flag)
            except NativeError as error:
                if error.status == 13:
                    raise RuntimeError(
                        "you can only change requires_grad flags of leaf variables. "
                        "If you want to use a computed variable in a subgraph that "
                        "doesn't require differentiation use var_no_grad = var.detach().") from None
                if error.status == 5 and flag == 1 and self.dtype.value in (1, 2, 9):
                    raise RuntimeError("only Tensors of floating point dtype can require gradients") from None
                raise
            if row.value != handle or row.payload:
                raise ProtocolError("requires_grad_ changed the public handle")
            return self

    @property
    def grad(self):
        with self._session._gate:
            row = self._session.native.command(91, self._session._handle(self))
            if row.value == 0 and not row.payload:
                return None
            cached = self._session._tensors.get(row.value)
            result = self._session._wrap(row, rankn=self._rankn)
            if cached is result:
                # Each nonzero gradient result owns one native public reference.
                self._session._release_owned_public_reference(
                    row.value, rankn=result._rankn)
            return result

    @grad.setter
    def grad(self, value):
        with self._session._gate:
            row = self._session.native.command(
                92, self._session._handle(self),
                0 if value is None else self._session._handle(value))
            if row.value != 1 or row.payload:
                raise ProtocolError("native gradient assignment returned an invalid acknowledgement")

    def zero_grad(self, *, set_to_none=True):
        _flag(set_to_none, "set_to_none")
        with self._session._gate:
            if set_to_none:
                self.grad = None
            else:
                row = self._session.native.command(8, self._session._handle(self))
                if row.value != 1 or row.payload:
                    raise ProtocolError("native zero_grad returned an invalid acknowledgement")

    def retain_grad(self):
        with self._session._gate:
            row = self._session.native.command(93, self._session._handle(self))
            if row.value != 1 or row.payload:
                raise ProtocolError("native retain_grad returned an invalid acknowledgement")

    @property
    def _version(self):
        with self._session._gate:
            row = self._session.native.command(96, self._session._handle(self), 4)
            if row.payload:
                raise ProtocolError("invalid native Tensor version response")
            return row.value

    @property
    def retains_grad(self):
        with self._session._gate:
            row = self._session.native.command(94, self._session._handle(self))
            if row.value not in (0, 1) or row.payload:
                raise ProtocolError("invalid native retains_grad response")
            return bool(row.value)

    def backward(self, gradient=None, *, retain_graph=False, create_graph=False):
        retain = _flag(retain_graph, "retain_graph")
        if _flag(create_graph, "create_graph"):
            raise NotImplementedError("higher-order graph construction requires a native backend")
        with self._session._gate:
            self._session.native.command(
                57, self._session._handle(self),
                0 if gradient is None else self._session._handle(gradient), retain)

    def _values(self):
        """Read every logical element through the bounded native public getter."""
        with self._session._gate:
            meta = self.metadata()
            if self._rankn:
                return meta, _rankn.values(self, meta)
            data = bytearray()
            per_frame = (MAX_BODY_BYTES - 64) // meta.dtype.itemsize
            for start in range(0, meta.numel, per_frame):
                count = min(per_frame, meta.numel - start)
                row = self._session.native.command(98, self._session._handle(self), start, count)
                if row.value != count or len(row.payload) != count * meta.dtype.itemsize:
                    raise ProtocolError("incomplete native logical Tensor values")
                data.extend(row.payload)
            if meta.numel == 0:
                row = self._session.native.command(98, self._session._handle(self), 0, 0)
                if row.value or row.payload:
                    raise ProtocolError("invalid empty native Tensor read")
            return meta, bytes(data)

    def to_bytes(self):
        return self._values()[1]

    def tolist(self):
        meta, raw = self._values()
        if meta.dtype in (complex64, complex128):
            values = (complex(*pair) for pair in struct.iter_unpack("<" + meta.dtype.format, raw))
        elif meta.dtype is bfloat16:
            values = iter(_decode_bfloat16(raw))
        else:
            values = iter(struct.unpack("<" + str(meta.numel) + meta.dtype.format, raw))

        def nested(shape):
            if not shape:
                return next(values)
            return [nested(shape[1:]) for _ in range(shape[0])]

        return nested(meta.shape)

    def item(self):
        with self._session._gate:
            count = self.numel()
            if count != 1:
                raise RuntimeError(f"a Tensor with {count} elements cannot be converted to Scalar")
            meta, raw = self._values()
            if meta.dtype is bfloat16:
                return _decode_bfloat16(raw)[0]
            values = struct.unpack("<" + meta.dtype.format, raw)
            return complex(*values) if meta.dtype in (complex64, complex128) else values[0]

    def __int__(self):
        with self._session._gate:
            if self.numel() != 1:
                raise ValueError("only one element tensors can be converted to Python scalars")
            value = self.item()
            if isinstance(value, complex):
                # Complex tensors use checked int64 conversion in the native API.
                if (value.imag != 0 or not math.isfinite(value.real)
                        or not -(1 << 63) <= value.real < (1 << 63)):
                    raise RuntimeError("value cannot be converted to type int64_t without overflow")
                return int(value.real)
            # Floating tensors use Python's unbounded integer conversion.
            return int(value)

    def __complex__(self):
        from ._grad_mode import is_grad_enabled
        with self._session._gate:
            metadata = self.metadata()
            pending = (metadata.requires_grad and is_grad_enabled()
                       and _warn_scalar_requires_grad_once())
            try:
                if metadata.numel != 1:
                    raise ValueError("only one element tensors can be converted to Python scalars")
                result = complex(self.item())
            except BaseException:
                if pending:
                    _dispatch_scalar_requires_grad_warning(in_exception=True)
                raise
            if pending:
                _dispatch_scalar_requires_grad_warning()
            return result

    @property
    def real(self):
        """Return a native shared-storage real component view."""
        with self._session._gate:
            handle = self._session._handle(self)
            if self.dtype not in (complex64, complex128):
                return self
            return self._session._wrap(self._session.native.command(3, 60125, handle, 0))

    @property
    def imag(self):
        """Return a native shared-storage imaginary component view."""
        with self._session._gate:
            handle = self._session._handle(self)
            if self.dtype not in (complex64, complex128):
                raise RuntimeError("imag is only defined for complex tensors")
            return self._session._wrap(self._session.native.command(3, 60125, handle, 1))

    def _copy_state_no_grad_(self, source):
        """Copy an admitted state tensor without replacing this native Tensor.

        This private entry is for default module state loading. It does not
        implement the autograd contract of public Tensor.copy_. Native code
        checks the bounded dtype, shape, layout and overlap domain before any
        data write, then increments the existing shared Version once.
        """
        with self._session._gate:
            destination_handle = self._session._handle(self)
            source_handle = self._session._handle(source)
            row = self._session.native.command(3, 60126, destination_handle, source_handle)
            if row.value != destination_handle or row.payload:
                raise ProtocolError("state copy changed the public Tensor handle")
            return self


    def fill_(self, value):
        """Fill an admitted float, complex, integer or bool Tensor in native storage."""
        if not isinstance(value, numbers.Complex):
            raise TypeError("fill_ requires a numeric scalar")
        with self._session._gate:
            from ._grad_mode import is_grad_enabled
            no_grad = not is_grad_enabled()
            handle = self._session._handle(self)
            dtype = self.dtype
            if dtype in (complex64, complex128):
                raw = _pack([value], dtype)
                real, imag = struct.unpack("<II" if dtype is complex64 else "<QQ", raw)
                row = self._session.native.command(3, 60124, handle, real, imag)
            elif dtype in (float16, bfloat16):
                kind, word = _reduced_scalar(value, dtype)
                try:
                    row = self._session.native.command(
                        204, 1, 2, handle, kind, word, int(no_grad))
                except NativeError as error:
                    if error.status == 7:
                        name = "c10::Half" if dtype is float16 else "c10::BFloat16"
                        raise RuntimeError(
                            f"value cannot be converted to type {name} without overflow") from None
                    if error.status == 5:
                        raise RuntimeError(
                            "a leaf Variable that requires grad is being used in an in-place operation.") from None
                    raise
            elif dtype in (float32, float64):
                if self.requires_grad and not no_grad:
                    raise RuntimeError("native real fill_ requires requires_grad=False")
                scalar_type = "float" if dtype is float32 else "double"
                conversion_error = f"value cannot be converted to type {scalar_type} without overflow"
                if not isinstance(value, numbers.Real):
                    if value.imag != 0:
                        raise RuntimeError(conversion_error)
                    value = value.real
                try:
                    raw = _pack([value], dtype)
                except OverflowError as error:
                    raise RuntimeError(conversion_error) from error
                word = int.from_bytes(raw, "little")
                row = (self._session.native.command(201, 1, 1, handle, word, 1) if no_grad
                       else self._session.native.command(163, 1, 1, handle, word))
            elif dtype in (int8, int16, int32, int64, bool_dtype, uint8):
                # Python scalar unpacking admits signed int64 and unsigned uint64.
                if isinstance(value, numbers.Integral):
                    value = int(value)
                    if value < -(1 << 63):
                        raise OverflowError("can't convert negative int to unsigned")
                    if value >= (1 << 64):
                        raise OverflowError("int too big to convert")
                if dtype is bool_dtype:
                    word = int(bool(value))
                elif dtype is uint8:
                    conversion_error = "value cannot be converted to type uint8_t without overflow"
                    if isinstance(value, numbers.Integral):
                        if not -255 <= value <= 255:
                            raise RuntimeError(conversion_error)
                        word = value & 255
                    else:
                        if not isinstance(value, numbers.Real):
                            if value.imag != 0:
                                raise RuntimeError(conversion_error)
                            value = value.real
                        if not 0 <= value < 256:
                            raise RuntimeError(conversion_error)
                        word = int(value)
                elif dtype in (int8, int16, int32):
                    bits = dtype.itemsize * 8
                    word = _signed_scalar(value, dtype) & ((1 << bits) - 1)
                else:
                    scalar_type = "int64_t"
                    conversion_error = f"value cannot be converted to type {scalar_type} without overflow"
                    if not isinstance(value, numbers.Real):
                        if value.imag != 0:
                            raise RuntimeError(conversion_error)
                        value = value.real
                    try:
                        integer = int(value)
                    except (OverflowError, ValueError) as error:
                        raise RuntimeError(conversion_error) from error
                    bits = dtype.itemsize * 8
                    if not -(1 << (bits - 1)) <= integer < (1 << (bits - 1)):
                        raise RuntimeError(conversion_error)
                    word = integer & ((1 << bits) - 1)
                row = (self._session.native.command(201, 1, 1, handle, word, 1) if no_grad
                       else self._session.native.command(163, 1, 1, handle, word))
            else:
                raise TypeError("native fill_ received an unsupported dtype")
            expected = 1 if (dtype in (float16, bfloat16) or no_grad and dtype not in (complex64, complex128)) else handle
            if row.value != expected or row.payload:
                raise ProtocolError("invalid native fill_ result")
            return self

    def conj_physical(self):
        """Return an eager native conjugate; real and integral tensors are unchanged."""
        with self._session._gate:
            handle = self._session._handle(self)
            if self.dtype not in (complex64, complex128):
                return self
            return self._session._wrap(self._session.native.command(3, 60122, handle))

    def _unary(self, operation):
        with self._session._gate:
            return self._session._wrap(self._session.native.command(
                3, operation, self._session._handle(self)))

    def _binary(self, operation, other, reverse=False):
        with self._session._gate:
            handle = self._session._handle(self)
            if isinstance(other, Tensor):
                other_handle = self._session._handle(other)
                left, right = (other_handle, handle) if reverse else (handle, other_handle)
                left_dtype = self.dtype
                if left_dtype is int64 and operation in (1, 2, 3):
                    right_dtype = other.dtype
                    if right_dtype is int64:
                        if self._rankn or other._rankn:
                            raise NotImplementedError("int64 add/sub/mul requires rank-0..4 operands")
                        return self._session._wrap(self._session.native.command(103, operation, left, right))
                    complex_pair = right_dtype in (complex64, complex128)
                else:
                    complex_pair = left_dtype in (complex64, complex128) or other.dtype in (complex64, complex128)
                if complex_pair:
                    operation += 256
                return self._session._wrap(self._session.native.command(2, operation, left, right),
                                           rankn=self._rankn or other._rankn)
            if not isinstance(other, numbers.Complex):
                return NotImplemented
            meta = self.metadata()
            dtype = meta.dtype
            opcode = 2
            if dtype is int64 and operation in (1, 2, 3):
                if isinstance(other, bool):
                    raise NotImplementedError("int64 scalar arithmetic excludes Boolean scalars")
                if isinstance(other, numbers.Integral):
                    if self._rankn:
                        raise NotImplementedError("int64 add/sub/mul requires rank-0..4 operands")
                    other = operator.index(other)
                    if not -(1 << 63) <= other < (1 << 63):
                        raise OverflowError("other is outside the signed int64 range")
                    opcode = 103
            complex_input = dtype in (complex64, complex128)
            if complex_input:
                if meta.requires_grad or self._rankn:
                    raise NotImplementedError(
                        "complex scalar arithmetic requires an untracked rank-0..4 Tensor")
                if isinstance(other, bool) and operation == 2:
                    raise NotImplementedError(
                        "Subtraction, the `-` operator, with a bool tensor is not supported. "
                        "If you are trying to invert a mask, use the `~` or `logical_not()` operator instead.")
                if isinstance(other, numbers.Integral):
                    scalar_integer = operator.index(other)
                    if scalar_integer < -(1 << 63):
                        raise OverflowError("can't convert negative int to unsigned")
                    if scalar_integer >= (1 << 64):
                        raise OverflowError("int too big to convert")
                # Python reverse addition follows the same tensor-first add path.
                if operation == 1:
                    reverse = False
                if operation == 4 and reverse:
                    one = self._session.full((), 1, dtype=dtype)
                    try:
                        inverse = one / self
                    finally:
                        one.release()
                    try:
                        return inverse._binary(3, other)
                    finally:
                        inverse.release()
                operation += 256
            elif not isinstance(other, numbers.Real):
                if dtype not in (float32, float64) or meta.requires_grad or self._rankn:
                    raise NotImplementedError(
                        "complex scalar arithmetic requires an untracked rank-0..4 F32/F64 Tensor")
                dtype = complex64 if dtype is float32 else complex128
            elif dtype not in (float16, bfloat16, float32, float64) and not isinstance(other, numbers.Integral):
                raise TypeError("floating scalar promotion for integral tensors is not exposed")
            if complex_input and dtype is complex64:
                scalar = complex(other)
                components = []
                for component in (scalar.real, scalar.imag):
                    try:
                        components.append(struct.pack("<f", component))
                    except OverflowError:
                        components.append(struct.pack("<f", math.copysign(math.inf, component)))
                raw = b"".join(components)
            else:
                raw = (_pack_reduced([other], dtype, self._session.native)
                       if dtype in (float16, bfloat16) else _pack([other], dtype))
            literal = _literal(raw, (), dtype, 0, command_count=3)
            left, right = (reference(1), handle) if reverse else (handle, reference(1))
            rows = self._session.native.request(
                [literal, (opcode, operation, left, right), (41, reference(1))])
            return self._session._wrap(rows[1])

    def add(self, other, *, alpha=1):
        """Return this Tensor plus a Tensor or numeric scalar."""
        from ._functional_binary import add
        return add(self, other, alpha=alpha)

    def sub(self, other, *, alpha=1):
        """Return this Tensor minus a Tensor or numeric scalar."""
        from ._functional_binary import sub
        return sub(self, other, alpha=alpha)

    def mul(self, other):
        """Return this Tensor multiplied by a Tensor or numeric scalar."""
        from ._functional_binary import mul
        return mul(self, other)

    def div(self, other):
        """Return true division by a Tensor or numeric scalar."""
        from ._functional_binary import div
        return div(self, other)

    def matmul(self, other):
        """Return the matrix product with another Tensor."""
        from ._functional_ops import matmul
        return matmul(self, other)

    def __add__(self, other):
        return self._binary(1, other)

    def __radd__(self, other):
        return self._binary(1, other, True)

    def __sub__(self, other):
        return self._binary(2, other)

    def __rsub__(self, other):
        return self._binary(2, other, True)

    def __mul__(self, other):
        return self._binary(3, other)

    def __rmul__(self, other):
        return self._binary(3, other, True)

    def __truediv__(self, other):
        return self._binary(4, other)

    def __rtruediv__(self, other):
        return self._binary(4, other, True)

    def __neg__(self):
        with self._session._gate:
            operation = 60123 if self.dtype in (complex64, complex128) else 6
            return self._unary(operation)

    def neg(self):
        """Return the native elementwise negative."""
        return -self

    def abs(self):
        """Return the native elementwise absolute value."""
        return self._unary(26)

    def absolute(self):
        return self.abs()

    def __abs__(self):
        return self.abs()

    def square(self):
        """Return the native elementwise square."""
        return self._unary(16)

    def reciprocal(self):
        """Return the native elementwise reciprocal."""
        return self._unary(17)

    def relu(self):
        return self._unary(5)

    def sqrt(self):
        return self._unary(11)

    def exp(self):
        return self._unary(12)

    def log(self):
        return self._unary(13)

    def sigmoid(self):
        return self._unary(14)

    def tanh(self):
        return self._unary(15)

    def _reduce(self, operation, dim, keepdim):
        if dim is _REDUCTION_UNSPECIFIED:
            if keepdim is not _REDUCTION_UNSPECIFIED:
                raise TypeError("keepdim requires an explicit dim; use dim=None to reduce all dimensions")
            dim = None
        if keepdim is _REDUCTION_UNSPECIFIED:
            keepdim = False
        keep = _flag(keepdim, "keepdim")
        with self._session._gate:
            handle = self._session._handle(self)
            meta = self.metadata()
            rank = len(meta.shape)
            bounded_f64 = meta.dtype is float64 and rank <= 4 and meta.numel <= 256
            if meta.dtype is float64 and (bounded_f64 or dim is not None):
                all_dimensions = dim is None or isinstance(dim, (tuple, list)) and not dim
                if all_dimensions:
                    axes = tuple(range(rank))
                elif isinstance(dim, (tuple, list)):
                    axes = tuple(_axis(int(axis) if isinstance(axis, bool) else axis, rank, scalar=True) for axis in dim)
                else:
                    axes = (_axis(dim, rank, scalar=True),)
                if len(set(axes)) != len(axes):
                    raise RuntimeError("a reduction dimension appears more than once")
                mask = sum(1 << axis for axis in axes) if rank else 0
                provenance = 16 if all_dimensions else 0
                return self._session._wrap(self._session.native.command(
                    20, 274 if operation == 7 else 275, handle, mask | provenance, keep))
            if dim is not None:
                return self._session._wrap(self._session.native.command(
                    20, 18 if operation == 7 else 19, handle, _integer(dim, "dim"), keep))
            commands = [(4, operation, handle)]
            result_index, rankn = 0, False
            if keep:
                meta = self.metadata()
                rank = len(meta.shape)
                if rank:
                    if meta.dtype is float32 and not self._rankn:
                        commands.append((17, reference(1), rank, *((1,) * rank),
                                         *((0,) * (4 - rank))))
                    else:
                        for axis in range(rank):
                            commands.append((161, 1, 1, reference(len(commands)), axis))
                    result_index, rankn = len(commands) - 1, rank > 4
                    # The final view owns the graph/storage references it needs.
                    # Retire the temporary public handles in the same transaction.
                    for index in reversed(range(result_index)):
                        commands.append((41, reference(index + 1)))
            rows = self._session.native.request(commands)
            return self._session._wrap(rows[result_index], rankn=rankn)

    def sum(self, dim=_REDUCTION_UNSPECIFIED, keepdim=_REDUCTION_UNSPECIFIED):
        return self._reduce(7, dim, keepdim)

    def mean(self, dim=_REDUCTION_UNSPECIFIED, keepdim=_REDUCTION_UNSPECIFIED):
        return self._reduce(8, dim, keepdim)

    def cumprod(self, dim):
        """Compute an inclusive product through the native scan command."""
        with self._session._gate:
            return self._session._wrap(self._session.native.command(
                194, 1, 1, self._session._handle(self), _integer(dim, "dim")), rankn=self._rankn)

    def cumsum(self, dim):
        """Compute an inclusive sum through the native scan command."""
        with self._session._gate:
            return self._session._wrap(self._session.native.command(
                193, 1, 1, self._session._handle(self), _integer(dim, "dim")), rankn=self._rankn)

    def as_strided(self, size, stride, storage_offset=None):
        """Create a native Storage alias with explicit nonnegative strides."""
        shape = _shape(size)
        strides = tuple(_integer(x, "stride") for x in stride)
        if len(strides) != len(shape) or any(x < 0 or x >= 1 << 63 for x in strides):
            raise ValueError("one nonnegative signed 64-bit stride is required per dimension")
        if storage_offset is not None:
            storage_offset = _integer(storage_offset, "storage_offset")
            if not 0 <= storage_offset < 1 << 63:
                raise ValueError("storage_offset must be a nonnegative signed 64-bit integer")
        with self._session._gate:
            handle = self._session._handle(self)
            if self._rankn or len(shape) > 4:
                meta = self.metadata()
                if storage_offset is None:
                    storage_offset = meta.storage_offset_bytes // meta.dtype.itemsize
                config = _rankn.geometry(shape, strides, meta.dtype,
                                         storage_offset, meta.storage_bytes // meta.dtype.itemsize)
                command = ((60025, 1, 1, handle, Payload(config), len(config))
                           if meta.dtype in (float32, float64) and meta.requires_grad
                           else _rankn.alias_command(handle, config, meta.dtype))
                return self._session._wrap(self._session.native.command(*command), rankn=True)
            if storage_offset is None:
                storage_offset = self.storage_offset()
            padding = (0,) * (4 - len(shape))
            data = struct.pack("<10Q", len(shape), *(shape + padding),
                               *(strides + padding), storage_offset)
            return self._session._wrap(self._session.native.command(
                111, handle, Payload(data), len(data)))


    def select(self, dim, index):
        """Return a native view with one dimension selected and removed."""
        dim, index = _integer(dim, "dim"), _integer(index, "index")
        with self._session._gate:
            meta = self.metadata()
            if not meta.shape:
                raise IndexError("select() cannot be applied to a scalar Tensor")
            axis = _axis(dim, len(meta.shape))
            extent = meta.shape[axis]
            if not -extent <= index < extent:
                raise IndexError("select(): index is outside the selected dimension")
            if index < 0:
                index += extent
            offset = meta.storage_offset_bytes // meta.dtype.itemsize
            return self.as_strided(
                meta.shape[:axis] + meta.shape[axis + 1:],
                meta.strides[:axis] + meta.strides[axis + 1:],
                offset + index * meta.strides[axis])

    def narrow(self, dim, start, length):
        """Return a native view of a bounded interval along one dimension."""
        dim, length = _integer(dim, "dim"), _integer(length, "length")
        if isinstance(start, Tensor):
            with start._session._gate:
                meta = start.metadata()
                if meta.shape or meta.dtype is not int64:
                    raise RuntimeError("narrow(): start must be a scalar integral Tensor")
                start = start.item()
        else:
            start = _integer(start, "start")
        with self._session._gate:
            meta = self.metadata()
            if not meta.shape:
                raise RuntimeError("narrow() cannot be applied to a scalar Tensor")
            axis = _axis(dim, len(meta.shape))
            extent = meta.shape[axis]
            if length < 0:
                raise RuntimeError("narrow(): length must be nonnegative")
            if not -extent <= start <= extent:
                raise IndexError("narrow(): start is outside the selected dimension")
            if start < 0:
                start += extent
            if start + length > extent:
                raise RuntimeError("narrow(): start plus length exceeds the selected dimension")
            shape = meta.shape[:axis] + (length,) + meta.shape[axis + 1:]
            offset = meta.storage_offset_bytes // meta.dtype.itemsize
            return self.as_strided(shape, meta.strides, offset + start * meta.strides[axis])

    def unbind(self, dim=0):
        """Return native views for every index along one dimension."""
        dim = _integer(dim, "dim")
        with self._session._gate:
            meta = self.metadata()
            axis = _axis(dim, len(meta.shape))
            outputs = []
            try:
                for index in range(meta.shape[axis]):
                    outputs.append(self.select(axis, index))
            except BaseException as error:
                # Failed construction must not retain already published views.
                for result in reversed(outputs):
                    try:
                        result.release()
                    except BaseException as cleanup_error:
                        error.add_note("native unbind cleanup failed: " + repr(cleanup_error))
                raise
            return tuple(outputs)

    def split(self, split_size, dim=0):
        """Return native views partitioned by one size or a list of sizes."""
        from ._functional_partition import split
        return split(self, split_size, dim)

    def chunk(self, chunks, dim=0):
        """Return native views using the requested maximum chunk count."""
        from ._functional_partition import chunk
        return chunk(self, chunks, dim)

    def tensor_split(self, indices_or_sections, dim=0):
        """Return native views using section counts or slice boundaries."""
        from ._functional_partition import tensor_split
        return tensor_split(self, indices_or_sections, dim)

    def __matmul__(self, other):
        with self._session._gate:
            return self._session._wrap(self._session.native.command(
                32, self._session._handle(self), self._session._handle(other)))

    def movedim(self, source, destination):
        """Move dimensions through the existing native permutation command."""
        source_list = isinstance(source, (tuple, list))
        destination_list = isinstance(destination, (tuple, list))
        if source_list != destination_list:
            raise TypeError("movedim(): source and destination must both be integers or sequences")
        if source_list:
            sources = tuple(_integer(value, "source") for value in source)
            destinations = tuple(_integer(value, "destination") for value in destination)
        else:
            sources = (_integer(source, "source"),)
            destinations = (_integer(destination, "destination"),)
        if len(sources) != len(destinations):
            raise RuntimeError("movedim(): source and destination must contain the same number of dims")
        with self._session._gate:
            rank = len(self.metadata().shape)
            sources = tuple(_axis(value, rank, scalar=True) for value in sources)
            destinations = tuple(_axis(value, rank, scalar=True) for value in destinations)
            if len(set(sources)) != len(sources):
                raise RuntimeError("movedim(): repeated dim in source")
            if len(set(destinations)) != len(destinations):
                raise RuntimeError("movedim(): repeated dim in destination")
            if not rank:
                return self.permute(())
            order = [axis for axis in range(rank) if axis not in sources]
            for destination_axis, source_axis in sorted(zip(destinations, sources)):
                order.insert(destination_axis, source_axis)
            return self.permute(order)

    def moveaxis(self, source, destination):
        """Alias for movedim."""
        return self.movedim(source, destination)

    def swapdims(self, dim0, dim1):
        """Exchange dimensions through the existing native transpose command."""
        first, second = _integer(dim0, "dim0"), _integer(dim1, "dim1")
        with self._session._gate:
            rank = len(self.metadata().shape)
            first = _axis(first, rank, scalar=True)
            second = _axis(second, rank, scalar=True)
            return self.transpose(first, second)

    def swapaxes(self, axis0, axis1):
        """Alias for swapdims."""
        return self.swapdims(axis0, axis1)

    def transpose(self, dim0, dim1):
        first, second = _integer(dim0, "dim0"), _integer(dim1, "dim1")
        with self._session._gate:
            handle = self._session._handle(self)
            dtype = self.dtype
            command = ((6, handle, first, second) if dtype is float32 and not self._rankn
                       else (159, 1, 1, handle, first, second))
            return self._session._wrap(self._session.native.command(*command), rankn=self._rankn)

    def expand(self, *size):
        """Return a native shared-storage view with singleton axes expanded."""
        if len(size) == 1 and isinstance(size[0], (tuple, list)):
            size = size[0]
        shape = tuple(_integer(value, "dimension") for value in size)
        if len(shape) > 64 or any(value < -1 or value > 262144 for value in shape):
            raise ValueError("native expansion has rank 0..64 and dimensions -1..262144")
        data = struct.pack("<" + str(len(shape)) + "q", *shape)
        with self._session._gate:
            handle = self._session._handle(self)
            meta = self.metadata()
            if meta.dtype is float32 and meta.requires_grad and not self._rankn and len(shape) <= 4:
                # The rank-N expansion command currently admits untracked
                # tensors. Native F32 as_strided already records the view
                # graph, including the zero-stride reduction in its VJP.
                if len(shape) < len(meta.shape):
                    raise RuntimeError("expand requires at least as many sizes as input dimensions")
                if not meta.shape:
                    if any(size == -1 for size in shape):
                        raise RuntimeError("expand cannot use -1 for a new leading dimension")
                    expanded, strides = shape, (0,) * len(shape)
                else:
                    expanded, strides = list(shape), [0] * len(shape)
                    padding = len(shape) - len(meta.shape)
                    for axis in range(len(shape) - 1, -1, -1):
                        source_axis = axis - padding
                        size = meta.shape[source_axis] if source_axis >= 0 else 1
                        stride = (meta.strides[source_axis] if source_axis >= 0
                                  else expanded[axis + 1] * strides[axis + 1])
                        target = expanded[axis]
                        if target == -1:
                            if source_axis < 0:
                                raise RuntimeError("expand cannot use -1 for a new leading dimension")
                            target = size
                        if target != size:
                            if size != 1:
                                raise RuntimeError("expanded size must match each non-singleton input dimension")
                            stride = 0
                        expanded[axis], strides[axis] = target, stride
                return self.as_strided(expanded, strides,
                                       meta.storage_offset_bytes // meta.dtype.itemsize)
            return self._session._wrap(self._session.native.command(
                225, 1, 1, handle, Payload(data), len(shape)),
                rankn=self._rankn or len(shape) > 4)

    def permute(self, *dims):
        """Return a native Storage alias with the axes in the requested order."""
        if len(dims) == 1 and isinstance(dims[0], (tuple, list)):
            dims = dims[0]
        dims = tuple(_integer(x, "dimension") for x in dims)
        if len(dims) > 64:
            raise ValueError("a native permutation has at most 64 axes")
        with self._session._gate:
            handle = self._session._handle(self)
            meta = self.metadata()
            rank = len(meta.shape)
            if len(dims) != rank:
                raise ValueError("permute requires one dimension per Tensor axis")
            axes = tuple(_axis(x, rank) for x in dims)
            if len(set(axes)) != rank:
                raise ValueError("permute dimensions must be unique")
            payload = Payload(struct.pack("<" + str(rank) + "q", *axes))
            command = ((116, handle, rank, payload if rank else 0)
                       if meta.dtype is float32 and not self._rankn
                       else (159, 1, 2, handle, payload, rank))
            return self._session._wrap(self._session.native.command(*command), rankn=self._rankn)

    def unsqueeze(self, dim):
        """Insert a singleton dimension while preserving native Storage ownership."""
        dim = _integer(dim, "dim")
        with self._session._gate:
            handle = self._session._handle(self)
            meta = self.metadata()
            rank = len(meta.shape)
            axis = _axis(dim, rank, insertion=True)
            if rank == 64:
                raise ValueError("unsqueeze would exceed native rank 64")
            if meta.dtype is float32 and not self._rankn and rank < 4:
                stride = meta.shape[axis] * meta.strides[axis] if axis < rank else 1
                return self.as_strided(meta.shape[:axis] + (1,) + meta.shape[axis:],
                                       meta.strides[:axis] + (stride,) + meta.strides[axis:])
            return self._session._wrap(self._session.native.command(
                161, 1, 1, handle, axis), rankn=self._rankn or rank == 4)

    def squeeze(self, dim=None):
        """Remove selected singleton dimensions through native view commands."""
        if dim is None:
            dims = None
        elif isinstance(dim, (tuple, list)):
            dims = tuple(_integer(x, "dimension") for x in dim)
        else:
            dims = (_integer(dim, "dimension"),)
        if dims is not None and len(dims) > 64:
            raise ValueError("a native squeeze selects at most 64 axes")
        with self._session._gate:
            handle = self._session._handle(self)
            meta = self.metadata()
            rank = len(meta.shape)
            axes = tuple(range(rank)) if dims is None else tuple(
                _axis(x, rank, scalar=True) for x in dims)
            if len(set(axes)) != len(axes):
                raise ValueError("squeeze dimensions must be unique")
            selected = set(axes)
            if meta.dtype is float32 and not self._rankn:
                kept = [(size, stride) for axis, (size, stride)
                        in enumerate(zip(meta.shape, meta.strides))
                        if axis not in selected or size != 1]
                return self.as_strided(tuple(size for size, stride in kept),
                                       tuple(stride for size, stride in kept))
            # Scalar dimensions -1/0 denote the unchanged scalar view.
            if not rank or dims is None:
                command = (161, 1, 2, handle)
            elif len(axes) == 1:
                command = (161, 1, 3, handle, axes[0])
            else:
                payload = Payload(struct.pack("<" + str(len(axes)) + "q", *axes))
                command = (161, 1, 4, handle, payload, len(axes))
            return self._session._wrap(self._session.native.command(*command), rankn=self._rankn)

    @property
    def T(self):
        """Return a native view with all dimensions reversed."""
        with self._session._gate:
            rank = len(self.metadata().shape)
            if rank == 0:
                _warn_transpose_once(
                    "T_scalar",
                    "Tensor.T is deprecated on 0-D tensors. This function is the identity in these cases.",
                )
            elif rank != 2:
                _warn_transpose_once(
                    "T_other",
                    "The use of `x.T` on tensors of dimension other than 2 to reverse their shape is deprecated "
                    "and it will throw an error in a future release. Consider `x.mT` to transpose batches of matrices "
                    "or `x.permute(*torch.arange(x.ndim - 1, -1, -1))` to reverse the dimensions of a tensor.",
                )
            return self.permute(tuple(range(rank - 1, -1, -1)))

    @property
    def mT(self):
        """Transpose the last two dimensions through the native view operation."""
        with self._session._gate:
            rank = len(self.metadata().shape)
            if rank == 1:
                raise RuntimeError(
                    "tensor.mT is only supported on matrices or batches of matrices. Got 1-D tensor."
                )
            if rank == 0:
                _warn_transpose_once(
                    "mT_scalar",
                    "Tensor.mT is deprecated on 0-D tensors. This function is the identity in these cases.",
                )
                return self
            return self.transpose(-2, -1)

    def t(self):
        rank = self.ndim
        if rank > 2:
            raise RuntimeError(f"t() expects a tensor with <= 2 dimensions, but self is {rank}D")
        return self.transpose(0, 1 if rank == 2 else 0)

    def view(self, *shape):
        shape = _reshape_shape(shape)
        with self._session._gate:
            if -1 in shape:
                data = struct.pack("<5q", len(shape), *(shape + (0,) * (4 - len(shape))))
                return self._session._wrap(self._session.native.command(
                    112, self._session._handle(self), Payload(data), len(data)))
            return self._session._wrap(self._session.native.command(
                17, self._session._handle(self), len(shape), *(shape + (0,) * (4 - len(shape)))))

    def reshape(self, *shape):
        """Use native shape inference, aliasing, or a native contiguous copy."""
        shape = _reshape_shape(shape)
        data = struct.pack("<5q", len(shape), *(shape + (0,) * (4 - len(shape))))
        with self._session._gate:
            return self._session._wrap(self._session.native.command(
                113, self._session._handle(self), Payload(data), len(data)))

    def flatten(self, start_dim=0, end_dim=-1):
        """Collapse an axis range using native reshape and its alias/copy rules."""
        start_dim = _integer(start_dim, "start_dim")
        end_dim = _integer(end_dim, "end_dim")
        with self._session._gate:
            self._session._handle(self)
            shape = self.metadata().shape
            start = _axis(start_dim, len(shape), scalar=True)
            end = _axis(end_dim, len(shape), scalar=True)
            if start > end:
                raise RuntimeError("flatten() has invalid args: start_dim cannot come after end_dim")
            if not shape:
                return self.reshape(1)
            if start == end:
                return self
            # An explicit product preserves empty shapes such as (0, 1, 3, 0).
            # Inferring a -1 here would make the native reshape ambiguous.
            flattened = shape[:start] + (math.prod(shape[start:end + 1]),) + shape[end + 1:]
            return self.reshape(flattened)

    def unflatten(self, dim, sizes):
        """Split one dimension using a native alias with tracked view history."""
        if not sizes:
            raise RuntimeError("unflatten: sizes must be non-empty")
        if not isinstance(sizes, (tuple, list)):
            raise TypeError("unflatten sizes must be a tuple or list of integers")
        dim = _integer(dim, "dim")
        parts = tuple(_integer(size, "size") for size in sizes)
        with self._session._gate:
            self._session._handle(self)
            shape = self.metadata().shape
            if not shape:
                raise RuntimeError("unflatten cannot split a scalar Tensor")
            axis = _axis(dim, len(shape))
            if any(size < -1 for size in parts) or parts.count(-1) > 1:
                raise RuntimeError("unflatten has invalid sizes")
            extent = shape[axis]
            known = math.prod(size for size in parts if size != -1)
            if -1 in parts:
                if known == 0 or extent % known:
                    raise RuntimeError("unflatten cannot infer sizes for this dimension")
                parts = tuple(extent // known if size == -1 else size for size in parts)
            elif known != extent:
                raise RuntimeError("unflatten sizes do not multiply to the selected dimension")
            return self.reshape(shape[:axis] + parts + shape[axis + 1:])

    def clone(self):
        with self._session._gate:
            return self._session._wrap(self._session.native.command(18, self._session._handle(self)))

    def detach(self):
        with self._session._gate:
            return self._session._wrap(self._session.native.command(19, self._session._handle(self)))

    def sgd_(self, learning_rate):
        """Execute the native F32 SGD command with an explicit binary32 learning rate."""
        with self._session._gate:
            if self.dtype is not float32:
                raise TypeError("this explicit SGD method requires an F32 parameter")
            bits = struct.unpack("<I", struct.pack("<f", learning_rate))[0]
            self._session.native.command(9, self._session._handle(self), bits)
            return self

    def release(self):
        with self._session._gate:
            handle = self._session._handle(self)
            try:
                row = self._session.native.command(147, 1, 5, handle) if self._rankn else self._session.native.command(41, handle)
            except NativeError as error:
                if error.status != 7 or self._rankn:
                    raise
                row = self._session.native.command(147, 1, 5, handle)
            if row.value != 1 or row.payload:
                raise ProtocolError("native Tensor release did not succeed")
            self._released = True

    def __len__(self):
        shape = self.shape
        if not shape:
            raise TypeError("len() of a 0-d tensor")
        return shape[0]

    def __index__(self):
        with self._session._gate:
            metadata = self.metadata()
            if metadata.dtype not in (int8, int16, int32, int64, bool_dtype, uint8) or metadata.numel != 1:
                raise TypeError(
                    "only integer tensors of a single element can be converted to an index")
            return int(self.item())

    def __float__(self):
        from ._grad_mode import is_grad_enabled
        with self._session._gate:
            metadata = self.metadata()
            pending = (metadata.requires_grad and is_grad_enabled()
                       and _warn_scalar_requires_grad_once())
            try:
                if metadata.numel != 1:
                    raise ValueError("only one element tensors can be converted to Python scalars")
                value = self.item()
                if isinstance(value, complex):
                    if value.imag != 0:
                        raise RuntimeError("value cannot be converted to type double without overflow")
                    value = value.real
                result = float(value)
            except BaseException:
                if pending:
                    _dispatch_scalar_requires_grad_warning(in_exception=True)
                raise
            if pending:
                _dispatch_scalar_requires_grad_warning()
            return result
    def _is_nonzero_native(self):
        """Read one guarded scalar truth result from the native runtime."""
        with self._session._gate:
            try:
                row = self._session.native.command(96, self._session._handle(self), 8)
            except NativeError as error:
                if error.status == 63326:
                    raise RuntimeError(
                        "Boolean value of Tensor with no values is ambiguous") from None
                if error.status == 63327:
                    raise RuntimeError(
                        "Boolean value of Tensor with more than one value is ambiguous") from None
                raise
            if row.payload or row.value not in (0, 1):
                with self._session.native._lock:
                    NativeSession._abort(self._session.native)
                raise ProtocolError("invalid native scalar truth response")
            return bool(row.value)

    def is_nonzero(self):
        """Return whether the single logical Tensor element is nonzero."""
        with self._session._gate:
            meta = self.metadata()
            if (not self._rankn and len(meta.shape) <= 4
                    and meta.dtype in (float32, float64, bool_dtype, int64, complex64, complex128)):
                return self._is_nonzero_native()
            if meta.numel == 0:
                raise RuntimeError("Boolean value of Tensor with no values is ambiguous")
            if meta.numel != 1:
                raise RuntimeError("Boolean value of Tensor with more than one value is ambiguous")
            return bool(self.item())

    def __bool__(self):
        return self.is_nonzero()


def tensor(data, *, session, **options):
    """Create a Tensor in an explicit owned session."""
    if not isinstance(session, TensorSession):
        raise TypeError("session must be a TensorSession")
    return session.tensor(data, **options)
