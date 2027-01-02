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

from ._native import MAX_BODY_BYTES, NativeError, NativeSession, Payload, ProtocolError, encode_packet, reference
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

_GRADIENT_LAYOUT_WARNED = False
_GRADIENT_LAYOUT_WARNING_LOCK = threading.Lock()
# Compatibility message location in the pinned PyTorch 2.15.0 CPU build.
_GRADIENT_LAYOUT_WARNING_SITE = (
    "/__w/pytorch/pytorch/torch/csrc/autograd/functions/accumulate_grad.h:252"
)


def _warn_transpose_once(key, message):
    if not is_warn_always_enabled():
        with _TRANSPOSE_WARNING_LOCK:
            if key in _TRANSPOSE_WARNED:
                return
            _TRANSPOSE_WARNED.add(key)
    warnings.warn(message, UserWarning, stacklevel=3)


def _warn_storage_allocation(dtype):
    if dtype is complex32:
        _warn_transpose_once("complex32-allocation", "ComplexHalf support is experimental and many operators don't support it yet. (Triggered internally at /__w/pytorch/pytorch/aten/src/ATen/EmptyTensor.cpp:54.)")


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



class memory_format:
    """Immutable singleton layout selectors for native Tensor operations."""

    __slots__ = ()

    def __new__(cls, *args, **kwargs):
        raise TypeError("cannot create 'torch.memory_format' instances")

    def __init_subclass__(cls, **kwargs):
        raise TypeError("type 'torch.memory_format' is not an acceptable base type")

    def __repr__(self):
        return "torch." + _MEMORY_FORMAT_NAMES[self]

    __str__ = __repr__

    def __getattr__(self, name):
        raise AttributeError("'torch.memory_format' object has no attribute '" + name + "'")

    def __setattr__(self, name, value):
        raise AttributeError("'torch.memory_format' object has no attribute '" + name + "'")

    def __delattr__(self, name):
        raise AttributeError("'torch.memory_format' object has no attribute '" + name + "'")

    def __reduce__(self):
        return _MEMORY_FORMAT_NAMES[self]


contiguous_format = object.__new__(memory_format)
preserve_format = object.__new__(memory_format)
channels_last = object.__new__(memory_format)
channels_last_3d = object.__new__(memory_format)
_MEMORY_FORMAT_NAMES = {
    contiguous_format: "contiguous_format",
    preserve_format: "preserve_format",
    channels_last: "channels_last",
    channels_last_3d: "channels_last_3d",
}
_MEMORY_FORMAT_CODES = {
    contiguous_format: 0, preserve_format: 1,
    channels_last: 2, channels_last_3d: 3,
}


def _to_suggest_memory_format(metadata):
    shape, strides = metadata.shape, metadata.strides
    if len(shape) == 4:
        order, name = (1, 3, 2, 0), "channels_last"
    elif len(shape) == 5:
        order, name = (1, 4, 3, 2, 0), "channels_last_3d"
    else:
        return "contiguous_format"
    if strides[1] == 0:
        return "contiguous_format"
    minimum = 0
    for axis in order:
        if shape[axis] == 0 or strides[axis] < minimum:
            return "contiguous_format"
        if axis == 0 and minimum == strides[1]:
            return "contiguous_format"
        minimum = strides[axis]
        if shape[axis] > 1:
            minimum *= shape[axis]
    return name


def _to_invalid_memory_format(args, kwargs):
    def argument_type(value):
        if isinstance(value, DType):
            return "torch.dtype"
        if isinstance(value, Tensor):
            return "Tensor"
        if isinstance(value, memory_format):
            return "torch.memory_format"
        return type(value).__name__
    parts = [argument_type(value) for value in args]
    parts.extend(name + "=" + argument_type(value)
                 for name, value in reversed(tuple(kwargs.items())))
    raise TypeError(
        "to() received an invalid combination of arguments - got ("
        + ", ".join(parts) + "), but expected one of:\n"
        " * (torch.device device = None, torch.dtype dtype = None, bool non_blocking = False, bool copy = False, *, torch.memory_format memory_format = None)\n"
        " * (torch.dtype dtype, bool non_blocking = False, bool copy = False, *, torch.memory_format memory_format = None)\n"
        " * (Tensor tensor, bool non_blocking = False, bool copy = False, *, torch.memory_format memory_format = None)\n")


def _memory_format_args(name, args, kwargs, *, default, allow_none=False):
    if args:
        count = len(args)
        verb = "was" if count == 1 else "were"
        raise TypeError(f"{name}() takes 0 positional arguments but {count} {verb} given")
    unknown = next((key for key in kwargs if key != "memory_format"), None)
    if unknown is not None:
        raise TypeError(f"{name}() got an unexpected keyword argument '{unknown}'")
    value = kwargs.get("memory_format", default)
    if value is None and allow_none:
        value = preserve_format
    if not isinstance(value, memory_format):
        raise TypeError(f"{name}(): argument 'memory_format' must be torch.memory_format, not "
                        + type(value).__name__)
    return value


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
    complex32 = 13
    float8_e4m3fn = 14
    float8_e4m3fnuz = 15
    float8_e5m2 = 16
    float8_e5m2fnuz = 17

    @property
    def format(self):
        return {0: "f", 1: "?", 2: "q", 4: "d", 5: "e", 6: "H", 7: "ff", 8: "dd", 9: "B", 10: "b", 11: "h", 12: "i", 13: "ee", 14: "B", 15: "B", 16: "B", 17: "B"}[self.value]

    @property
    def itemsize(self):
        return struct.calcsize("<" + self.format)

    def __str__(self):
        return "torch." + self.name

    def __repr__(self):
        return "heptatorch." + self.name


float32, float64, int64, bool_dtype = (
    DType.float32, DType.float64, DType.int64, DType.bool
)
complex64, complex128 = DType.complex64, DType.complex128
float16, bfloat16 = DType.float16, DType.bfloat16
int8, int16, int32 = DType.int8, DType.int16, DType.int32
complex32 = DType.complex32
float8_e4m3fn, float8_e4m3fnuz = DType.float8_e4m3fn, DType.float8_e4m3fnuz
float8_e5m2, float8_e5m2fnuz = DType.float8_e5m2, DType.float8_e5m2fnuz
_FLOAT8_DTYPES = (float8_e4m3fn, float8_e4m3fnuz, float8_e5m2, float8_e5m2fnuz)
_STORAGE_DTYPES = (complex32,) + _FLOAT8_DTYPES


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


def _resize_shape(args, kwargs):
    """Parse resize_ geometry; storage changes are executed by HIA."""
    unknown = next((name for name in kwargs if name not in ("size", "memory_format")), None)
    if unknown is not None:
        raise TypeError(f"resize_() got an unexpected keyword argument '{unknown}'")
    if "size" in kwargs:
        if args:
            raise TypeError("resize_() got multiple values for argument 'size'")
        value = kwargs["size"]
        if isinstance(value, (tuple, list)):
            values = value
        else:
            raise TypeError("resize_(): argument 'size' (position 1) must be tuple of ints, not "
                            + type(value).__name__)
    elif not args:
        raise TypeError('resize_() missing 1 required positional arguments: "size"')
    elif len(args) == 1:
        value = args[0]
        if isinstance(value, (tuple, list)):
            values = value
        elif isinstance(value, numbers.Integral) and not isinstance(value, bool):
            values = (value,)
        else:
            raise TypeError("resize_(): argument 'size' (position 1) must be tuple of ints, not "
                            + type(value).__name__)
    else:
        values = args
    shape = []
    for position, value in enumerate(values):
        if isinstance(value, bool):
            raise TypeError("resize_(): argument 'size' (position 1) must be tuple of ints, "
                            f"but found element of type bool at pos {position}")
        try:
            dimension = operator.index(value)
        except TypeError:
            raise TypeError("resize_(): argument 'size' (position 1) must be tuple of ints, "
                            f"but found element of type {type(value).__name__} at pos {position}") from None
        shape.append(dimension)
    memory_format = kwargs.get("memory_format")
    if memory_format is not None:
        raise TypeError("resize_(): argument 'memory_format' must be torch.memory_format, not "
                        + type(memory_format).__name__)
    shape = tuple(shape)
    if len(shape) > 4 or any(x < -(1 << 63) or x > 262144 for x in shape):
        raise ValueError("native resize_ has rank 0..4 and dimensions in the current bounded domain")
    if all(x >= 0 for x in shape) and math.prod(shape) > 16777216:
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


def _storage_type_name(dtype, numel):
    if dtype is complex32:
        return "c10::complex<c10::Half>" if numel == 1 else "c10::complex<float>"
    return "c10::" + {
        float8_e4m3fn: "Float8_e4m3fn",
        float8_e4m3fnuz: "Float8_e4m3fnuz",
        float8_e5m2: "Float8_e5m2",
        float8_e5m2fnuz: "Float8_e5m2fnuz",
    }[dtype]


def _storage_source_words(value, dtype, numel, *, literal):
    """Encode Python scalar arguments; HIA performs target rounding and range checks."""
    if not isinstance(value, numbers.Complex):
        raise TypeError("must be real number, not " + type(value).__name__)
    if dtype is complex32:
        if isinstance(value, numbers.Integral) and not literal:
            integer = int(value)
            if integer < -(1 << 63):
                raise OverflowError("can't convert negative int to unsigned")
            if integer >= (1 << 64):
                raise OverflowError("int too big to convert")
        z = complex(value)
        return [(4, struct.unpack("<Q", struct.pack("<d", part))[0])
                for part in (z.real, z.imag)]
    if not isinstance(value, numbers.Real):
        if literal:
            raise TypeError("must be real number, not complex")
        if value.imag != 0:
            name = "double" if numel == 1 else _storage_type_name(dtype, numel)
            raise RuntimeError(f"value cannot be converted to type {name} without overflow")
        value = value.real
    if literal:
        return [(4, struct.unpack("<Q", struct.pack("<d", float(value)))[0])]
    if isinstance(value, bool):
        return [(1, int(value))]
    if isinstance(value, numbers.Integral):
        integer = int(value)
        if integer < -(1 << 63):
            raise OverflowError("can't convert negative int to unsigned")
        if integer >= (1 << 64):
            raise OverflowError("int too big to convert")
        if integer < (1 << 63):
            return [(2, integer & ((1 << 64) - 1))]
        value = float(integer)
    return [(4, struct.unpack("<Q", struct.pack("<d", value))[0])]


def _pack_storage(values, dtype, native, numel=1, *, literal=False):
    """Encode complex32 or float8 using the native scalar conversion ABI."""
    result = bytearray()
    components = 2 if dtype is complex32 else 1
    per_frame = min(256, (MAX_BODY_BYTES - 32) // 64) // components
    option = (1 << 64) - 1 if literal else numel
    limit = 65535 if dtype is complex32 else 255
    fmt = "<H" if dtype is complex32 else "<B"
    for start in range(0, len(values), per_frame):
        commands = [(204, 1, 1, dtype.value, kind, word, option)
                    for value in values[start:start + per_frame]
                    for kind, word in _storage_source_words(value, dtype, numel, literal=literal)]
        try:
            rows = native.request(commands)
        except NativeError as error:
            if error.status == 7:
                name = _storage_type_name(dtype, numel)
                raise RuntimeError(f"value cannot be converted to type {name} without overflow") from None
            raise
        if len(rows) != len(commands) or any(row.payload or row.value > limit for row in rows):
            raise ProtocolError("invalid native storage scalar conversion")
        for row in rows:
            result.extend(struct.pack(fmt, row.value))
    return bytes(result)


def _decode_storage(raw, dtype, native):
    """Decode storage components through HIA, then unpack the F32 wire words."""
    words = ([x[0] for x in struct.iter_unpack("<H", raw)]
             if dtype is complex32 else list(raw))
    values = []
    per_frame = min(256, (MAX_BODY_BYTES - 32) // 64)
    for start in range(0, len(words), per_frame):
        commands = [(204, 1, 3, dtype.value, 0, word, 0)
                    for word in words[start:start + per_frame]]
        rows = native.request(commands)
        if len(rows) != len(commands) or any(row.payload or row.value > 0xffffffff for row in rows):
            raise ProtocolError("invalid native storage scalar decoding")
        values.extend(struct.unpack("<f", struct.pack("<I", row.value))[0] for row in rows)
    if dtype is complex32:
        return [complex(values[i], values[i + 1]) for i in range(0, len(values), 2)]
    return values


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


def _pack_f32_literal(values, dtype, native):
    """Encode F32/C64 literals through the native scalar conversion ABI."""
    if dtype is complex64:
        pairs = [complex(value) for value in values]
        components = [part for value in pairs for part in (value.real, value.imag)]
    else:
        components = values
    result = bytearray()
    per_frame = min(256, (MAX_BODY_BYTES - 32) // 64)
    for start in range(0, len(components), per_frame):
        commands = [(204, 1, 1, 0, 4,
                     struct.unpack("<Q", struct.pack("<d", float(value) if isinstance(value, int) else value))[0], (1 << 64) - 1)
                    for value in components[start:start + per_frame]]
        rows = native.request(commands)
        if len(rows) != len(commands) or any(row.payload or row.value > 0xffffffff for row in rows):
            raise ProtocolError("invalid native F32 literal conversion")
        result.extend(struct.pack("<" + str(len(rows)) + "I", *(row.value for row in rows)))
    return bytes(result)


def _pack(values, dtype, *, literal=False):
    if dtype is bfloat16:
        raise TypeError("bfloat16 scalar packing requires the native converter")
    if dtype in (complex64, complex128):
        # Wire encoding only; the HIA runtime performs Tensor arithmetic.
        pairs = [complex(value) for value in values]
        components = [part for value in pairs for part in (value.real, value.imag)]
        raw = struct.pack("<" + str(len(components)) + dtype.format[0], *components)
    else:
        if dtype is float64:
            values = [float(x) if isinstance(x, int) else x for x in values]
        elif dtype in (int8, int16, int32):
            values = [_signed_scalar(x, dtype, literal=literal) for x in values]
        elif dtype is int64:
            values = [int(x) for x in values]
        raw = struct.pack("<" + str(len(values)) + dtype.format, *values)
    if dtype in (float32, complex64):
        # Python versions differ in whether F32 packing quiets a signaling NaN.
        # Numerical conversion quiets it while retaining its sign and payload.
        # Explicit from_bytes imports bypass this numeric-input encoder.
        quieted = None
        for index, (word,) in enumerate(struct.iter_unpack("<I", raw)):
            if (word & 0x7fffffff) > 0x7f800000 and not word & 0x00400000:
                if quieted is None:
                    quieted = bytearray(raw)
                struct.pack_into("<I", quieted, index * 4, word | 0x00400000)
        if quieted is not None:
            raw = bytes(quieted)
    return raw


def _literal(raw, shape, dtype, requires_grad, command_count=1):
    """One typed constructor; its sole configuration/data payload follows all records."""
    if len(raw) != math.prod(shape) * dtype.itemsize:
        raise ValueError("complete literal byte extent does not match its shape")
    if (requires_grad and dtype.value not in (0, 4, 5, 6, 7, 8)
            and not (len(shape) <= 4 and dtype.value in (13, 14, 15, 16, 17))):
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


def _complex32_backward_warning_count(tensor, gradient):
    """Inspect the native unary cast/view route without emitting a warning.

    This admits one copy/cast and at most one view ending at a native leaf.
    The gradient allocation decision uses the actual leaf binding and strides.
    Unsupported graph shapes keep their existing behavior. Every graph lease
    created solely for this inspection is explicitly released before execution.
    """
    if not is_warn_always_enabled():
        with _TRANSPOSE_WARNING_LOCK:
            if "complex32-allocation" in _TRANSPOSE_WARNED:
                return 0
    session = tensor._session
    previous = set(session._grad_nodes.values())
    acquired = []
    try:
        output = _physical_backward_metadata(tensor, complex_output=True)
        if output is None or not output.requires_grad or gradient is None:
            return 0
        route = []
        node = tensor.grad_fn
        root = tensor if node is None else None
        for _ in range(3):
            if node is None:
                break
            if node not in previous and node not in acquired:
                acquired.append(node)
            if type(node) is AccumulateGrad:
                root = node.variable
                break
            if type(node) not in (ToCopyBackward0, CloneBackward0,
                                  PermuteBackward0, TransposeBackward0,
                                  AsStridedBackward0):
                return 0
            route.append(node)
            edges = node.next_functions
            for child, _ in edges:
                if child is not None and child not in previous and child not in acquired:
                    acquired.append(child)
            if len(edges) != 1 or edges[0][1] != 0 or edges[0][0] is None:
                return 0
            node = edges[0][0]
        if root is None or len(route) > 2:
            return 0
        copies = [n for n in route if type(n) in (ToCopyBackward0, CloneBackward0)]
        views = [n for n in route if type(n) in (PermuteBackward0, TransposeBackward0,
                                               AsStridedBackward0)]
        if len(copies) > 1 or len(views) > 1 or (copies and route[0] is not copies[0]):
            return 0
        leaf = _physical_backward_metadata(root, complex_output=True)
        if leaf is None or leaf.dtype is not complex32 or not leaf.is_leaf:
            return 0
        incoming = _physical_backward_metadata(gradient, complex_output=True)
        if incoming is None or incoming.shape != output.shape:
            return 0
        # Seed compatibility remains the native engine's decision. This reader
        # must not emit warnings for a rejected real/complex seed.
        complex_types = (complex32, complex64, complex128)
        if (incoming.dtype in complex_types) != (output.dtype in complex_types):
            return 0
        if incoming.dtype is not output.dtype:
            return 0
        first = root.grad is None
        shape, strides = tuple(incoming.shape), tuple(incoming.strides)
        dtype, fresh, count = incoming.dtype, False, 0
        for current in route:
            if type(current) in (ToCopyBackward0, CloneBackward0):
                if dtype is not leaf.dtype:
                    dtype, fresh, count = leaf.dtype, True, count + 1
            elif type(current) is PermuteBackward0:
                rank = len(shape)
                dims = tuple((d if d < 1 << 63 else d - (1 << 64)) % rank
                             for d in current._saved_dims)
                if len(dims) != rank or set(dims) != set(range(rank)):
                    return 0
                inverse = tuple(dims.index(i) for i in range(rank))
                shape = tuple(shape[i] for i in inverse)
                strides = tuple(strides[i] for i in inverse)
            elif type(current) is TransposeBackward0:
                rank = len(shape)
                dims = tuple((d if d < 1 << 63 else d - (1 << 64)) % rank
                             for d in (current._saved_dim0, current._saved_dim1))
                order = list(range(rank))
                order[dims[0]], order[dims[1]] = order[dims[1]], order[dims[0]]
                shape, strides = tuple(shape[i] for i in order), tuple(strides[i] for i in order)
            else:
                # The admitted AsStridedBackward scatters into a fresh root
                # storage, including empty shapes. No tensor values are read.
                shape = tuple(leaf.shape)
                stride, layout = 1, []
                for size in reversed(shape):
                    layout.append(stride)
                    stride *= max(size, 1)
                strides, fresh, count = tuple(reversed(layout)), True, count + 1
        if dtype is not complex32 or shape != tuple(leaf.shape):
            return 0
        compatible = (not math.prod(shape) or all(size <= 1 or a == b
                      for size, a, b in zip(shape, strides, leaf.strides)))
        if first and (not fresh or not compatible):
            count += 1
        return count
    except NativeError:
        # Preserve the original command 57 error and its native timing.
        return 0
    finally:
        for node in reversed(acquired):
            if session._grad_nodes.get(node._identity) is node:
                del session._grad_nodes[node._identity]
            if node._finalizer is not None and node._finalizer.alive:
                node._finalizer()


def _physical_backward_metadata(tensor, *, half_only=False, complex_output=False,
                                f64_output=False, float8_output=False):
    """Inspect failure metadata without rebasing an autograd view."""
    native = tensor._session.native
    handle = tensor._session._handle(tensor)
    try:
        typed = native.command(96, handle, 6)
    except NativeError:
        return None
    if len(typed.payload) != 40:
        raise ProtocolError("incomplete native backward dtype metadata")
    code, width, incarnation, leaf, view = struct.unpack("<5Q", typed.payload)
    try:
        dtype = DType(code)
    except ValueError as error:
        raise ProtocolError("unsupported native backward dtype") from error
    if (typed.value != code or width != dtype.itemsize or not incarnation
            or leaf not in (0, 1, 2) or view not in (0, 1)
            or (leaf == 2 and (view != 1 or dtype not in (float32, float64)))):
        raise ProtocolError("invalid native backward dtype metadata")
    if (half_only and dtype not in (float16, bfloat16)
            and not (complex_output and dtype in (complex32, complex64, complex128))
            and not (f64_output and dtype is float64)
            and not (float8_output and dtype in _FLOAT8_DTYPES)):
        return None
    if tensor._rankn:
        try:
            return _rankn.metadata(tensor, handle, physical=True)
        except NativeError:
            return None
    try:
        meta = native.command(13, handle)
    except NativeError:
        return None
    if meta.value != handle or len(meta.payload) != 128:
        raise ProtocolError("incomplete native backward Tensor metadata")
    words = struct.unpack("<16Q", meta.payload)
    rank, count, requires = words[:3]
    if rank > 4:
        return None
    if requires not in (0, 1) or (leaf == 2 and requires != 1):
        raise ProtocolError("invalid native backward Tensor metadata")
    shape, strides = words[3:3 + rank], words[7:7 + rank]
    if math.prod(shape) != count or words[14] % width:
        raise ProtocolError("inconsistent native backward shape or offset")
    return TensorMetadata(shape, strides, count, dtype, bool(requires), bool(leaf),
                          incarnation, *words[11:])


_NO_GRAD_VIEW_REBASE_ERROR = (
    "A view was created in no_grad mode and its base or another view of its base has been "
    "modified inplace with grad mode enabled. Given that this use case is ambiguous and "
    "error-prone, it is forbidden. You can clarify your code by moving both the view and "
    "the inplace either both inside the no_grad block (if you don't want the inplace to be "
    "tracked) or both outside (if you want the inplace to be tracked)."
)


class _InvalidNoGradViewMetadata(TensorMetadata):
    """Keep physical fields readable while preserving the native autograd error."""

    def __getattribute__(self, name):
        if name == "is_leaf":
            raise RuntimeError(_NO_GRAD_VIEW_REBASE_ERROR) from None
        return object.__getattribute__(self, name)


_TOKEN = object()


class _NativeGradNode:
    """Immutable identity and name returned by the native graph inspection ABI."""

    __slots__ = ("_identity", "_description", "_session", "_lease", "_arity", "_mean_metadata_words", "_view_metadata_words", "_variable", "_finalizer", "__weakref__")

    def __init__(self, identity, description, *, _key=None, _session=None,
                 _lease=None, _arity=None, _saved_words=None):
        if _key is not _TOKEN:
            raise TypeError("read a native autograd Node through Tensor.grad_fn")
        object.__setattr__(self, "_identity", identity)
        object.__setattr__(self, "_description", description)
        object.__setattr__(self, "_session", _session)
        object.__setattr__(self, "_lease", _lease)
        object.__setattr__(self, "_arity", _arity)
        object.__setattr__(self, "_mean_metadata_words", _saved_words)
        object.__setattr__(self, "_view_metadata_words", None)
        object.__setattr__(self, "_variable", None)
        object.__setattr__(self, "_finalizer",
                           None if _lease is None else weakref.finalize(
                               self, _release_native_graph_lease, weakref.ref(_session), _lease))

    def __setattr__(self, name, value):
        raise AttributeError("native autograd Node fields are read-only")

    def __delattr__(self, name):
        raise AttributeError("native autograd Node fields are read-only")

    def name(self):
        return type(self).__name__


    @property
    def next_functions(self):
        """Read each actual native parent edge through an owned graph reference."""
        session = self._session
        if session is None or self._lease is None:
            raise NotImplementedError("this inspection ABI does not own native graph edges")
        if self._arity is None:
            raise NotImplementedError("this native operator has no admitted logical edge schema")
        with session._gate:
            if session.closed:
                raise ProtocolError("the native autograd Node session has been closed")
            return tuple((_native_owned_grad_node(
                session, session.native.command(96, self._lease, 7, 1, index)), 0)
                         for index in range(self._arity))

    def _transposed_saved_metadata(self):
        if self._description[0] != 1 or self._lease is None:
            raise AttributeError("this native Node has no transpose saved metadata")
        cached = self._view_metadata_words
        if cached is not None:
            return cached
        session = self._session
        if session is None:
            raise ProtocolError("the native view Node has no owning session")
        with session._gate:
            if session.closed:
                raise ProtocolError("the native autograd Node session has been closed")
            row = session.native.command(96, self._lease, 7, 6)
            if row.value != 1 or len(row.payload) != 32:
                raise ProtocolError("invalid native transpose saved metadata frame")
            version, count, dim0, dim1 = struct.unpack("<4Q", row.payload)
            if version != 1 or count != 2:
                raise ProtocolError("invalid native transpose saved metadata schema")
            dims = (dim0, dim1)
            axes = tuple(value if value < 1 << 63 else value - (1 << 64)
                         for value in dims)
            if any(axis < -64 or axis >= 64 for axis in axes):
                raise ProtocolError("invalid native transpose saved metadata values")
            object.__setattr__(self, "_view_metadata_words", dims)
            return dims

    def _permuted_saved_metadata(self):
        if self._description[0] != 2 or self._lease is None:
            raise AttributeError("this native Node has no permutation saved metadata")
        cached = self._view_metadata_words
        if cached is not None:
            return cached
        session = self._session
        if session is None:
            raise ProtocolError("the native view Node has no owning session")
        with session._gate:
            if session.closed:
                raise ProtocolError("the native autograd Node session has been closed")
            row = session.native.command(96, self._lease, 7, 5)
            if row.value != 1 or len(row.payload) < 16 or len(row.payload) % 8:
                raise ProtocolError("invalid native permutation saved metadata frame")
            words = struct.unpack("<%dQ" % (len(row.payload) // 8), row.payload)
            version, rank = words[:2]
            if version != 1 or rank > 64 or len(words) != 2 + rank:
                raise ProtocolError("invalid native permutation saved metadata schema")
            dims = words[2:]
            axes = tuple(value if value < 1 << 63 else value - (1 << 64) + rank
                         for value in dims)
            if any(axis < 0 or axis >= rank for axis in axes) or len(set(axes)) != rank:
                raise ProtocolError("invalid native permutation saved metadata values")
            object.__setattr__(self, "_view_metadata_words", dims)
            return dims

    def _strided_saved_metadata(self):
        if self._description[0] != 3 or self._lease is None:
            raise AttributeError("this native Node has no strided saved metadata")
        cached = self._view_metadata_words
        if cached is not None:
            return cached
        session = self._session
        if session is None:
            raise ProtocolError("the native view Node has no owning session")
        with session._gate:
            if session.closed:
                raise ProtocolError("the native autograd Node session has been closed")
            row = session.native.command(96, self._lease, 7, 4)
            if row.value != 1 or len(row.payload) < 24 or len(row.payload) % 8:
                raise ProtocolError("invalid native strided saved metadata frame")
            words = struct.unpack("<%dQ" % (len(row.payload) // 8), row.payload)
            version, rank, offset = words[:3]
            if version != 1 or rank > 64 or len(words) != 3 + 2 * rank:
                raise ProtocolError("invalid native strided saved metadata schema")
            size = words[3::2]
            stride = words[4::2]
            if (offset >= 1 << 63 and offset != (1 << 64) - 1) or any(value >= 1 << 63 for value in size + stride):
                raise ProtocolError("invalid native strided saved metadata values")
            saved_offset = None if offset == (1 << 64) - 1 else offset
            cached = (size, saved_offset, stride)
            object.__setattr__(self, "_view_metadata_words", cached)
            return cached

    def _rankn_mean_saved_metadata(self):
        if (self._description[:2] != (47, 8) or self._lease is None
                or self._arity != 1):
            raise AttributeError("this native Node has no rank-N mean saved metadata")
        cached = self._view_metadata_words
        if cached is not None:
            return cached
        session = self._session
        if session is None:
            raise ProtocolError("the native mean Node has no owning session")
        with session._gate:
            if session.closed:
                raise ProtocolError("the native autograd Node session has been closed")
            row = session.native.command(96, self._lease, 7, 7)
            if row.value != 1 or len(row.payload) < 24 or len(row.payload) % 8:
                raise ProtocolError("invalid native rank-N mean metadata reply")
            words = struct.unpack("<" + "Q" * (len(row.payload) // 8), row.payload)
            version, rank, count = words[:3]
            if version != 1 or not 5 <= rank <= 64 or len(words) != 3 + rank:
                raise ProtocolError("invalid native rank-N mean metadata schema")
            sizes = words[3:]
            if (count > 262144 or any(size >= (1 << 63) for size in sizes)
                    or math.prod(sizes) != count):
                raise ProtocolError("invalid native rank-N mean saved sizes")
            cached = (sizes, None, False)
            object.__setattr__(self, "_view_metadata_words", cached)
            return cached

    def _mean_saved_metadata(self):
        if self._description[1] == 8:
            return self._rankn_mean_saved_metadata()
        if self._description[1] != 63324 or self._mean_metadata_words is None:
            raise AttributeError("this native Node has no multidimensional mean saved metadata")
        low, high = self._mean_metadata_words
        rank = (low >> 57) & 7
        if rank > 4 or high >> 57:
            raise ProtocolError("invalid native mean metadata")
        sizes4 = (low & 524287, (low >> 19) & 524287,
                  (low >> 38) & 524287, high & 524287)
        if any(x > 262144 for x in sizes4) or any(sizes4[rank:]):
            raise ProtocolError("invalid native mean saved sizes")
        count = (high >> 21) & 7
        if count > 5:
            raise ProtocolError("invalid native mean saved dimensions")
        if count == 5:
            dims = None
        else:
            # Preserve the pinned Linux64 OptionalArray<int64_t> public getter:
            # PyLong_FromUnsignedLong((uint64_t) prop[i]).
            raw = tuple((high >> (24 + 8 * i)) & 255 for i in range(count))
            dims = tuple((x if x < 128 else x - 256) & ((1 << 64) - 1) for x in raw)
        return sizes4[:rank], dims, bool((high >> 19) & 1)



def _release_native_graph_lease(session_ref, handle):
    session = session_ref()
    if session is None:
        return
    with session._gate:
        if not session.closed and not session._closing_graph:
            # Recheck the current descriptor at actual release time; a Tensor
            # may have changed its rank/type since it was first wrapped.
            if session.native._graph_probe(handle, 3):
                session._release_owned_public_reference(handle)


class MeanBackward0(_NativeGradNode):
    __slots__ = ()

    @property
    def _saved_self_sym_sizes(self):
        return self._mean_saved_metadata()[0]

    @property
    def _saved_self_sym_numel(self):
        return math.prod(self._mean_saved_metadata()[0])


class MeanBackward1(_NativeGradNode):
    __slots__ = ()

    @property
    def _saved_self_sym_sizes(self):
        return self._mean_saved_metadata()[0]

    @property
    def _saved_self_sym_numel(self):
        return math.prod(self._mean_saved_metadata()[0])

    @property
    def _saved_dim(self):
        return self._mean_saved_metadata()[1]

    @property
    def _saved_keepdim(self):
        return self._mean_saved_metadata()[2]


class AccumulateGrad(_NativeGradNode):
    __slots__ = ()

    def name(self):
        return "torch::autograd::AccumulateGrad"

    @property
    def variable(self):
        session = self._session
        if session is None or self._lease is None:
            raise ProtocolError("the native accumulator has no owned parent")
        with session._gate:
            if session.closed:
                raise ProtocolError("the native accumulator session has been closed")
            cached_variable = self._variable
            if cached_variable is not None and not cached_variable._released:
                return cached_variable
            row = session.native.command(117, self._lease, 0)
            cached = session._tensors.get(row.value)
            result = session._wrap(row)
            # Command 117 republishes an already-public leaf idempotently.
            # The cached Tensor owns this reference; command 41 would revoke it.
            if cached is not result and result._graph_variable_finalizer is None:
                raise ProtocolError("native accumulator variable has no admitted lifetime owner")
            object.__setattr__(self, "_variable", result)
            return result


class TransposeBackward0(_NativeGradNode):
    __slots__ = ()

    @property
    def _saved_dim0(self):
        return self._transposed_saved_metadata()[0]

    @property
    def _saved_dim1(self):
        return self._transposed_saved_metadata()[1]


class PermuteBackward0(_NativeGradNode):
    __slots__ = ()

    @property
    def _saved_dims(self):
        return self._permuted_saved_metadata()


class AsStridedBackward0(_NativeGradNode):
    __slots__ = ()

    @property
    def _saved_size(self):
        return self._strided_saved_metadata()[0]

    @property
    def _saved_storage_offset(self):
        return self._strided_saved_metadata()[1]

    @property
    def _saved_stride(self):
        return self._strided_saved_metadata()[2]


class CloneBackward0(_NativeGradNode):
    __slots__ = ()


class AddBackward0(_NativeGradNode):
    __slots__ = ()


class MulBackward0(_NativeGradNode):
    __slots__ = ()


class SubBackward0(_NativeGradNode):
    __slots__ = ()


class DivBackward0(_NativeGradNode):
    __slots__ = ()


class SumBackward0(_NativeGradNode):
    __slots__ = ()


class NegBackward0(_NativeGradNode):
    __slots__ = ()


class ReluBackward0(_NativeGradNode):
    __slots__ = ()


class SigmoidBackward0(_NativeGradNode):
    __slots__ = ()


class SumBackward1(_NativeGradNode):
    __slots__ = ()


class SelectBackward0(_NativeGradNode):
    __slots__ = ()


class SliceBackward0(_NativeGradNode):
    __slots__ = ()


class SplitBackward0(_NativeGradNode):
    __slots__ = ()


class SplitWithSizesBackward0(_NativeGradNode):
    __slots__ = ()


class CopyBackwards(_NativeGradNode):
    __slots__ = ()

    def name(self):
        return "torch::autograd::CopyBackwards"


class ExpandBackward0(_NativeGradNode):
    __slots__ = ()


class SoftmaxBackward0(_NativeGradNode):
    pass


class LogSoftmaxBackward0(_NativeGradNode):
    pass


class HardsigmoidBackward0(_NativeGradNode):
    __slots__ = ()


class CopySlices(_NativeGradNode):
    __slots__ = ()

    def name(self):
        return "torch::autograd::CopySlices"


class ToCopyBackward0(_NativeGradNode):
    __slots__ = ()


class NativeLayerNormBackward0(_NativeGradNode):
    pass


class HardswishBackward0(_NativeGradNode):
    __slots__ = ()


class CatBackward0(_NativeGradNode):
    __slots__ = ()


class StackBackward0(_NativeGradNode):
    __slots__ = ()


class RreluWithNoiseBackward0(_NativeGradNode):
    __slots__ = ()


_GRAD_NODE_TYPES = {
    1: TransposeBackward0,
    2: PermuteBackward0,
    3: AsStridedBackward0,
    4: CloneBackward0,
    5: AddBackward0,
    6: MulBackward0,
    7: SumBackward0,
    8: NegBackward0,
    9: ReluBackward0,
    10: SigmoidBackward0,
    11: SumBackward1,
    12: CopyBackwards,
    13: SubBackward0,
    14: DivBackward0,
    15: SelectBackward0,
    16: SliceBackward0,
    17: SplitBackward0,
    18: SplitWithSizesBackward0,
    19: ExpandBackward0,
    20: SoftmaxBackward0,
    21: LogSoftmaxBackward0,
    22: HardsigmoidBackward0,
    23: CopySlices,
    25: ToCopyBackward0,
    24: NativeLayerNormBackward0,
    26: HardswishBackward0,
    47: MeanBackward0,
    48: MeanBackward1,
    49: AccumulateGrad,
    50: CatBackward0,
    51: StackBackward0,
    52: RreluWithNoiseBackward0,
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
    identity = (node, birth, epoch)
    description = (row.value, kind, provenance)
    result = session._grad_nodes.get(identity)
    if result is None:
        result = node_type(identity, description, _key=_TOKEN)
        session._grad_nodes[identity] = result
    elif type(result) is not node_type or result._description != description:
        raise ProtocolError("native grad_fn identity changed without a new generation")
    return result


def _native_owned_grad_node(session, row):
    if row.value == 0:
        if row.payload:
            raise ProtocolError("native empty Node returned a payload")
        return None
    node_type = _GRAD_NODE_TYPES.get(row.value)
    if node_type is None or len(row.payload) != 80:
        raise ProtocolError("invalid owned native Node result")
    abi, lease, node, birth, logical, kind, provenance, arity, m0, m1 = struct.unpack(
        "<10Q", row.payload)
    if abi != 2 or not lease or not lease >> 32 or (lease >> 24) & 255 != 1:
        raise ProtocolError("invalid native Node lease")
    retained = False
    try:
        if not node or not birth or not logical or not provenance:
            raise ProtocolError("invalid owned native Node identity")
        if (kind == 0) != (row.value == 49):
            raise ProtocolError("invalid native accumulator classification")
        if row.value in (50, 51):
            expected_kind = 37 if row.value == 50 else 38
            # The original join packet has a 32-byte header, one 64-byte
            # command, and an 8-byte count before its 8-byte handles.
            max_join_parents = (MAX_BODY_BYTES - 104) // 8
            if kind != expected_kind or not (
                    arity == (1 << 64) - 1 or 1 <= arity <= max_join_parents):
                raise ProtocolError("invalid native join Node logical arity")
        elif arity not in (0, 1, 2, (1 << 64) - 1):
            raise ProtocolError("invalid native Node logical arity")
        if kind != 63324 and (m0 or m1):
            raise ProtocolError("unexpected native saved metadata")
        if kind == 63324:
            expected_mean_class = 47 if (m1 >> 56) & 1 else 48
            if m1 >> 57 or row.value != expected_mean_class:
                raise ProtocolError("invalid native mean overload identity")
        identity = ("owned-native-node", logical)
        description = (row.value, kind, provenance)
        logical_arity = None if arity == (1 << 64) - 1 else arity
        saved = (m0, m1) if kind == 63324 else None
        result = session._grad_nodes.get(identity)
        if result is None:
            result = node_type(identity, description, _key=_TOKEN, _session=session,
                               _lease=lease, _arity=logical_arity, _saved_words=saved)
            retained = True
            if node_type is AccumulateGrad:
                result.variable  # Resolve and own only the actual leaf wrapper.
            session._grad_nodes[identity] = result
        elif (type(result) is not node_type or result._description != description
              or result._arity != logical_arity or result._mean_metadata_words != saved):
            raise ProtocolError("native Node identity changed without a new generation")
        session._sync_native_graph_owners()
        return result
    finally:
        if not retained:
            session._release_owned_public_reference(lease)



def _close_collected_tensor_session(native):
    """The registry owns only transport, which holds a weak owner reference."""
    if not native.closed:
        NativeSession.close(native)


def _graph_inspection_preserves_owners(body):
    """Recognize the complete physical/version inspection wire contract.

    These queries do not publish or release a graph edge. Unknown profiles,
    malformed fields and view-refreshing metadata retain full synchronization.
    The caller freezes mutable input under the existing session gate first.
    """
    if type(body) is not bytes or len(body) != 96 or body[:8] != b"HTINSP01":
        return False
    if struct.unpack_from("<3Q", body, 8) != (1, 96, 1):
        return False
    opcode, _handle, mode, *reserved = struct.unpack_from("<8Q", body, 32)
    return opcode == 96 and mode in (4, 6) and reserved == [0] * 5


class _OwnedGraphNativeSession(NativeSession):
    """Synchronize native Node preservation at every actual public mutation."""

    def __init__(self, owner, binary, **options):
        self._graph_owner = weakref.ref(owner)
        super().__init__(binary, **options)

    def _observed(self, operation, *args, **kwargs):
        owner = self._graph_owner()
        if owner is None:
            return operation(self, *args, **kwargs)
        with owner._gate:
            clean = getattr(self, "_graph_inspection_boundary_clean", False)
            token = getattr(self, "_graph_inspection_epoch", 0) + 1
            self._graph_inspection_epoch = token
            self._graph_inspection_boundary_clean = False
            try:
                inspection = False
                if operation is NativeSession.exchange and args:
                    body = args[0]
                    if isinstance(body, (bytes, bytearray, memoryview)):
                        body = bytes(body)
                        args = (body,) + args[1:]
                        inspection = _graph_inspection_preserves_owners(body)
                result = operation(self, *args, **kwargs)
            except BaseException:
                self._graph_inspection_boundary_clean = False
                self._graph_inspection_failures = getattr(self, "_graph_inspection_failures", 0) + 1
                if self.closed:
                    owner._clear_native_graph_owners()
                raise
            if self.closed:
                owner._clear_native_graph_owners()
            elif not owner._closing_graph:
                failures = getattr(self, "_graph_inspection_failures", 0)
                if not (inspection and clean and self._graph_inspection_epoch == token
                        and not owner._syncing_graph_owners):
                    try:
                        owner._sync_native_graph_owners()
                    except BaseException:
                        self._graph_inspection_boundary_clean = False
                        self._graph_inspection_failures = getattr(self, "_graph_inspection_failures", 0) + 1
                        raise
                self._graph_inspection_boundary_clean = (
                    not self.closed and not owner._closing_graph and not owner._syncing_graph_owners
                    and getattr(self, "_graph_inspection_failures", 0) == failures)
            return result

    def request(self, commands):
        # NativeSession.request routes every actual frame through self.exchange.
        # That boundary already synchronizes graph ownership. Keep its single
        # synchronization and preserve the Session-before-transport lock order.
        owner = self._graph_owner()
        if owner is None:
            return NativeSession.request(self, commands)
        with owner._gate:
            try:
                return NativeSession.request(self, commands)
            except BaseException:
                self._graph_inspection_boundary_clean = False
                self._graph_inspection_epoch = getattr(self, "_graph_inspection_epoch", 0) + 1
                self._graph_inspection_failures = getattr(self, "_graph_inspection_failures", 0) + 1
                if self.closed:
                    owner._clear_native_graph_owners()
                raise

    def exchange(self, body, *, expected_opcodes=None):
        return self._observed(NativeSession.exchange, body,
                              expected_opcodes=expected_opcodes)

    def _graph_probe(self, handle, action):
        # A read-only inspection uses the unchanged original transport directly.
        # It cannot create a holder and never changes thread/native grad mode.
        self._graph_inspection_epoch = getattr(self, "_graph_inspection_epoch", 0) + 1
        self._graph_inspection_boundary_clean = False
        try:
            rows = NativeSession.exchange(
                self, encode_packet([(96, handle, 7, action)]),
                expected_opcodes=(96,))
        except BaseException:
            self._graph_inspection_boundary_clean = False
            self._graph_inspection_failures = getattr(self, "_graph_inspection_failures", 0) + 1
            owner = self._graph_owner()
            if self.closed and owner is not None:
                owner._clear_native_graph_owners()
            raise
        if len(rows) != 1 or rows[0].payload or rows[0].value not in (0, 1):
            # A valid frame with an invalid ownership result is still a
            # protocol failure. Use the original abort path before discarding
            # preserved wrappers; no release command follows the closed pipe.
            try:
                with self._lock:
                    NativeSession._abort(self)
            finally:
                self._graph_inspection_boundary_clean = False
                self._graph_inspection_failures = getattr(self, "_graph_inspection_failures", 0) + 1
                owner = self._graph_owner()
                if owner is not None:
                    owner._clear_native_graph_owners()
            raise ProtocolError("invalid native graph ownership response")
        self._graph_inspection_boundary_clean = False
        return bool(rows[0].value)

    def close(self):
        owner = self._graph_owner()
        if owner is None:
            return NativeSession.close(self)
        with owner._gate:
            owner._closing_graph = True
            try:
                return NativeSession.close(self)
            finally:
                owner._clear_native_graph_owners()

    def __exit__(self, kind, error, traceback):
        owner = self._graph_owner()
        if owner is None:
            return NativeSession.__exit__(self, kind, error, traceback)
        with owner._gate:
            owner._closing_graph = True
            try:
                return NativeSession.__exit__(self, kind, error, traceback)
            finally:
                owner._clear_native_graph_owners()


class TensorSession:
    """Own a HIA process and all Tensor handles created through this client."""

    def __init__(self, binary, *, deterministic_algorithms=False,
                 fill_uninitialized_memory=True, **options):
        _flag(deterministic_algorithms, "deterministic_algorithms")
        _flag(fill_uninitialized_memory, "fill_uninitialized_memory")
        self._gate = threading.RLock()
        self._tensors = weakref.WeakValueDictionary()
        self._grad_nodes = weakref.WeakValueDictionary()
        self._native_graph_owners = {}
        self._syncing_graph_owners = False
        self._graph_sync_again = False
        self._closing_graph = False
        self._requires_partial_backward = False
        self.native = _OwnedGraphNativeSession(self, binary, **options)
        self._session_finalizer = weakref.finalize(
            self, _close_collected_tensor_session, self.native)
        try:
            self.set_deterministic_settings(
                deterministic_algorithms=deterministic_algorithms,
                fill_uninitialized_memory=fill_uninitialized_memory)
        except BaseException:
            self.native.close()
            raise

    def _clear_native_graph_owners(self):
        self._closing_graph = True
        self._native_graph_owners.clear()
        finalizer = getattr(self, "_session_finalizer", None)
        if finalizer is not None:
            finalizer.detach()

    def _sync_native_graph_owners(self):
        if self._closing_graph or self.closed:
            self._clear_native_graph_owners()
            return
        if self._syncing_graph_owners:
            self._graph_sync_again = True
            return
        self._syncing_graph_owners = True
        try:
            while True:
                self._graph_sync_again = False
                nodes = list(self._grad_nodes.values())
                node = None
                try:
                    for node in nodes:
                        if node._lease is None:
                            continue
                        if self.native._graph_probe(node._lease, 2):
                            self._native_graph_owners[node._identity] = node
                        else:
                            self._native_graph_owners.pop(node._identity, None)
                finally:
                    # Drop temporary strong references inside the reentrancy
                    # guard. Their finalizers perform real native releases and
                    # request another pass when parent ownership then changes.
                    node = None
                    nodes.clear()
                if not self._graph_sync_again:
                    break
        finally:
            self._syncing_graph_owners = False
            if self.closed:
                self._clear_native_graph_owners()

    def _attach_native_tensor_finalizer(self, tensor):
        if tensor._graph_variable_finalizer is not None:
            return
        typed = self.native.command(96, tensor._handle, 6)
        if len(typed.payload) != 40:
            raise ProtocolError("incomplete native finalizer dtype metadata")
        code, width, incarnation, leaf, view = struct.unpack("<5Q", typed.payload)
        try:
            dtype = DType(code)
        except ValueError as error:
            raise ProtocolError("unsupported native finalizer dtype") from error
        if (typed.value != code or width != dtype.itemsize or not incarnation
                or leaf not in (0, 1, 2) or view not in (0, 1)
                or (leaf == 2 and (view != 1 or dtype not in (float32, float64)))):
            raise ProtocolError("invalid native finalizer dtype metadata")
        if dtype not in (float32, float64, float16, bfloat16,
                         complex32, complex64, complex128) + _FLOAT8_DTYPES:
            return
        if self.native._graph_probe(tensor._handle, 3):
            tensor._graph_variable_finalizer = weakref.finalize(
                tensor, _release_native_graph_lease, weakref.ref(self),
                tensor._handle)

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

    def _take_gradient_layout_warning(self):
        """Reserve a warning message while the caller holds the session gate."""
        global _GRADIENT_LAYOUT_WARNED
        row = self.native.command(60133)
        if row.value == 0 and not row.payload:
            return
        if row.value != 1 or len(row.payload) != 144:
            raise ProtocolError("invalid native gradient-layout event")
        values = struct.unpack("<2Q4Q4q4Q4q", row.payload)
        variable_rank, gradient_rank = values[:2]
        if variable_rank > 4 or gradient_rank > 4:
            raise ProtocolError("invalid native gradient-layout event rank")
        variable_shape, variable_stride = values[2:6], values[6:10]
        gradient_shape, gradient_stride = values[10:14], values[14:18]
        if any(variable_shape[variable_rank:]) or any(variable_stride[variable_rank:]):
            raise ProtocolError("invalid native gradient-layout variable padding")
        if any(gradient_shape[gradient_rank:]) or any(gradient_stride[gradient_rank:]):
            raise ProtocolError("invalid native gradient-layout gradient padding")
        message = (
            "grad and param do not obey the gradient layout contract. "
            "This is not an error, but may impair performance.\n"
            f"grad.sizes() = {list(gradient_shape[:gradient_rank])}, "
            f"strides() = {list(gradient_stride[:gradient_rank])}\n"
            f"param.sizes() = {list(variable_shape[:variable_rank])}, "
            f"strides() = {list(variable_stride[:variable_rank])} "
            f"(Triggered internally at {_GRADIENT_LAYOUT_WARNING_SITE}.)"
        )
        if is_warn_always_enabled():
            return message
        with _GRADIENT_LAYOUT_WARNING_LOCK:
            if _GRADIENT_LAYOUT_WARNED:
                return None
            _GRADIENT_LAYOUT_WARNED = True
        return message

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
        try:
            self._attach_native_tensor_finalizer(result)
        except BaseException:
            finalizer = result._graph_variable_finalizer
            if finalizer is not None:
                finalizer.detach()
            result._released = True
            if not self.closed:
                try:
                    self._release_owned_public_reference(handle, rankn=rankn)
                except BaseException:
                    try:
                        with self.native._lock:
                            NativeSession._abort(self.native)
                    finally:
                        self._clear_native_graph_owners()
            raise
        self._tensors[handle] = result
        return result

    def tensor(self, data, *, dtype=None, requires_grad=False, device="cpu"):
        if device != "cpu":
            raise ValueError("this native session exposes CPU tensors")
        requires = _flag(requires_grad, "requires_grad")
        shape, values = _flatten(data)
        shape, dtype = _shape(shape), _dtype(dtype, values)
        _warn_storage_allocation(dtype)
        with self._gate:
            raw = (_pack_f32_literal(values, dtype, self.native) if dtype in (float32, complex64)
                   else _pack_storage(values, dtype, self.native, literal=True) if dtype in _STORAGE_DTYPES
                   else _pack_reduced(values, dtype, self.native) if dtype in (float16, bfloat16)
                   else _pack(values, dtype, literal=True))
            commands = _rankn.literal_commands(raw, shape, dtype, requires, _literal)
            return self._wrap(self.native.request(commands)[0], rankn=len(shape) > 4)

    def from_bytes(self, data, shape, *, dtype=float32, requires_grad=False):
        """Import literal little-endian values without a Python floating-point conversion."""
        if not isinstance(data, (bytes, bytearray, memoryview)):
            raise TypeError("data must be bytes-like")
        shape, dtype = _shape(shape), _dtype(dtype, [])
        raw = bytes(data)
        if not raw:
            _warn_storage_allocation(dtype)
        flag = _flag(requires_grad, "requires_grad")
        if (flag and dtype.value in (1, 2, 9, 10, 11, 12)
                and len(raw) == math.prod(shape) * dtype.itemsize):
            raise RuntimeError("only Tensors of floating point dtype can require gradients")
        commands = _rankn.literal_commands(raw, shape, dtype, flag, _literal)
        with self._gate:
            return self._wrap(self.native.request(commands)[0], rankn=len(shape) > 4)

    def full(self, shape, fill_value, *, dtype=None, requires_grad=False):
        shape, dtype = _shape(shape), _dtype(dtype, [fill_value])
        flag = _flag(requires_grad, "requires_grad")
        _warn_storage_allocation(dtype)
        with self._gate:
            if dtype is float32 and len(shape) <= 4:
                bits = struct.unpack("<I", _pack([fill_value], dtype))[0]
                commands = [(38, len(shape), flag, *(shape + (0,) * (4 - len(shape))), bits)]
            else:
                count = math.prod(shape)
                overhead = 160 if len(shape) <= 4 else 32 + 64 * (1 + flag) + 32 + 16 * len(shape)
                if overhead + count * dtype.itemsize > MAX_BODY_BYTES:
                    raise ValueError("typed literal fill exceeds the native request bound")
                raw = (_pack_storage([fill_value], dtype, self.native, count) if dtype in _STORAGE_DTYPES
                       else _pack_reduced([fill_value], dtype, self.native, count)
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

    def _release_generators(self):
        for generator in list(getattr(self, "_rng_generators", {}).values()):
            if not generator._released:
                generator.release()
        handle = getattr(self, "_nn_default_generator", None)
        if handle is not None:
            row = self.native.command(66, handle)
            if row.value != 1 or row.payload:
                raise ProtocolError("native default generator release did not succeed")
            del self._nn_default_generator

    def close(self):
        with self._gate:
            if not self.closed:
                self._release_generators()
            self.native.close()

    def __enter__(self):
        self.native.__enter__()
        return self

    def __exit__(self, kind, error, traceback):
        with self._gate:
            if not self.closed:
                self._release_generators()
            return self.native.__exit__(kind, error, traceback)

    def conv2d(self, input, weight, bias=None, stride=1, padding=0, dilation=1, groups=1):
        def pair(value, name, positive):
            if isinstance(value, str):
                raise TypeError(name + " must be an integer or a pair")
            try:
                items = tuple(value)
            except TypeError:
                items = (value, value)
            if len(items) != 2:
                raise RuntimeError("expected a single integer value or a list of 2 values for " + name)
            try:
                result = tuple(operator.index(x) for x in items)
            except TypeError:
                raise TypeError(name + " must contain integers") from None
            if any(x < (1 if positive else 0) for x in result):
                raise RuntimeError(name + " must be " + ("positive" if positive else "non-negative"))
            if any(x > 262144 for x in result):
                raise ValueError(name + " exceeds the native spatial bound")
            return result
        with self._gate:
            self._handle(input); self._handle(weight)
            if bias is not None:
                self._handle(bias)
            if input.dtype is not float32 or weight.dtype is not float32 or (bias is not None and bias.dtype is not float32):
                raise NotImplementedError("native conv2d currently exposes CPU float32 tensors")
            xshape, wshape = input.shape, weight.shape
            if len(xshape) not in (3, 4) or len(wshape) != 4:
                raise RuntimeError("conv2d expects a 3D or 4D input and a 4D weight")
            try:
                groups = operator.index(groups)
            except TypeError:
                raise TypeError("conv2d groups must be an integer") from None
            if groups <= 0:
                raise RuntimeError("non-positive groups is not supported")
            if groups > 262144:
                raise ValueError("conv2d groups exceeds the native bound")
            st, dil = pair(stride, "stride", True), pair(dilation, "dilation", True)

            if isinstance(padding, str):
                if padding == "valid":
                    pad = (0, 0)
                elif padding == "same":
                    if st != (1, 1):
                        raise RuntimeError("padding='same' is not supported for strided convolutions")
                    totals = tuple(dil[i] * (wshape[i+2] - 1) for i in range(2))
                    if any(x % 2 for x in totals):
                        raise NotImplementedError("native conv2d asymmetric same padding is not yet exposed")
                    pad = tuple(x // 2 for x in totals)
                else:
                    raise RuntimeError("Invalid padding string: " + padding)
            else:
                pad = pair(padding, "padding", False)
            if min(xshape[-3:]) <= 0 or min(wshape) <= 0:
                raise RuntimeError("conv2d requires non-empty channel and kernel dimensions")
            if xshape[-3] != wshape[1] * groups or wshape[0] % groups:
                raise RuntimeError("conv2d input and weight channels must match groups")
            if bias is not None and bias.shape != (wshape[0],):
                raise RuntimeError("conv2d bias must be a vector with one value per output channel")
            if any(xshape[-2+i] + 2*pad[i] < dil[i]*(wshape[2+i]-1)+1 for i in range(2)):
                raise RuntimeError("Kernel size can't be greater than actual input size")
            temporaries = []
            try:
                x = input
                if len(xshape) == 3:
                    x = input.view((1,) + xshape) if input.is_contiguous() else input.unsqueeze(0)
                    temporaries.append(x)
                pack = lambda p: (p[0] << 32) | p[1]
                y = self._wrap(self.native.command(
                    65580, self._handle(x), self._handle(weight),
                    0 if bias is None else self._handle(bias),
                    pack(st), pack(pad), pack(dil), groups))
                if len(xshape) == 3:
                    temporaries.append(y)
                    return self._wrap(self.native.command(65581, self._handle(y), 0, 0, 0, 0, 0, 0))
                return y
            finally:
                for t in reversed(temporaries):
                    if not t._released:
                        t.release()



class Tensor:
    """A public native handle. Python holds no numerical Tensor implementation."""

    __slots__ = ("_session", "_handle", "_released", "_graph_variable_finalizer", "_rankn", "_native_selfmul_partial_backward", "_native_reduction_dtype", "_native_normalization_cast_backward", "__weakref__")

    def __iter__(self):
        """Iterate over native views along the first dimension."""
        with self._session._gate:
            if self.dim() == 0:
                raise TypeError("iteration over a 0-d tensor")
            return iter(self.unbind(0))
    def __init__(self, session, handle, *, _key=None):
        if _key is not _TOKEN:
            raise TypeError("create a Tensor through TensorSession.tensor or native operations")
        self._session, self._handle, self._released = session, handle, False
        self._graph_variable_finalizer = None
        self._rankn = False

    def __repr__(self):
        state = "released" if self._released or self._session.closed else "live"
        return f"heptatorch.Tensor(handle={self._handle}, {state})"

    def metadata(self):
        """Read physical fields while preserving native autograd metadata errors."""
        with self._session._gate:
            try:
                return self._metadata_native(physical=True)
            except NativeError as error:
                if error.status == 64116:
                    self._raise_multiview_error(True)
                if error.status not in (6, 64115):
                    raise
                from ._grad_mode import is_grad_enabled, no_grad
                if not is_grad_enabled():
                    raise RuntimeError(str(error)) from None
                try:
                    with no_grad():
                        physical = self._metadata_native(physical=True)
                except NativeError as inner:
                    raise RuntimeError(str(inner)) from None
                if error.status == 64115:
                    return _InvalidNoGradViewMetadata(**vars(physical))
                return physical

    def _metadata_native(self, *, physical=False):
        with self._session._gate:
            handle = self._session._handle(self)
            if self._rankn:
                return _rankn.metadata(self, handle, physical=physical)
            try:
                if physical:
                    meta = self._session.native.command(13, handle)
                    typed = self._session.native.command(96, handle, 6)
                else:
                    meta, typed = self._session.native.request([(13, handle), (96, handle, 0)])
            except NativeError as error:
                if error.status == 64116:
                    self._raise_multiview_error(True)
                if error.status != 7:
                    raise
                result = _rankn.metadata(self, handle, physical=physical)
                self._rankn = True
                return result
            expected_typed_bytes = 40 if physical else 32
            if meta.value != handle or len(meta.payload) != 128 or len(typed.payload) != expected_typed_bytes:
                raise ProtocolError("incomplete native Tensor metadata")
            words = struct.unpack("<16Q", meta.payload)
            code, width, incarnation, leaf = struct.unpack("<4Q", typed.payload[:32])
            if physical:
                view = struct.unpack("<Q", typed.payload[32:])[0]
                if typed.value != code or view not in (0, 1) or (leaf == 2 and view != 1):
                    raise ProtocolError("invalid native physical dtype metadata")
            try:
                dtype = DType(code)
            except ValueError as error:
                raise ProtocolError("unsupported native dtype in Tensor client") from error
            rank, count, requires = words[:3]
            if rank > 4 or width != dtype.itemsize or not incarnation \
                    or requires not in (0, 1) or leaf not in (0, 1, 2) \
                    or (leaf == 2 and (dtype not in (float32, float64) or requires != 1)):
                raise ProtocolError("invalid native Tensor metadata")
            shape = tuple(x if x < (1 << 63) else x - (1 << 64)
                          for x in words[3:3 + rank])
            strides = words[7:7 + rank]
            # A failed native resize can retain cached numel after changing sizes.
            negative = any(x < 0 for x in shape)
            if (not negative and math.prod(shape) != count) or words[14] % width \
                    or (negative and count > 16777216):
                raise ProtocolError("inconsistent native shape or offset")
            metadata_type = _InvalidNoGradViewMetadata if leaf == 2 else TensorMetadata
            return metadata_type(shape, strides, count, dtype, bool(requires), bool(leaf),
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
            metadata = self.metadata()
            if not metadata.is_leaf:
                message = "you can only change requires_grad flags of leaf variables."
                if not value:
                    message += (
                        " If you want to use a computed variable in a subgraph "
                        "that doesn't require differentiation use var_no_grad = var.detach().")
                raise RuntimeError(message)
            differentiable = (float32, float64, float16, bfloat16,
                              complex32, complex64, complex128) + _FLOAT8_DTYPES
            if value and metadata.dtype not in differentiable:
                raise RuntimeError(
                    "only Tensors of floating point and complex dtype can require gradients")
            self.requires_grad_(value)

    @requires_grad.deleter
    def requires_grad(self):
        raise RuntimeError("requires_grad must be a bool")


    @property
    def grad_fn(self):
        """Read the native graph and retain the identity of a held Node."""
        with self._session._gate:
            handle = self._session._handle(self)
            try:
                physical = self._metadata_native(physical=True)
                owned = physical.dtype in (float32, float64) and len(physical.shape) <= 64
                if (not owned and physical.dtype in (
                        float16, bfloat16, complex32, complex64, complex128) + _FLOAT8_DTYPES
                        and len(physical.shape) <= 64):
                    owned = self._session.native._graph_probe(handle, 3)
                row = self._session.native.command(96, handle, 7 if owned else 5)
            except NativeError as error:
                if error.status == 64115:
                    raise RuntimeError(_NO_GRAD_VIEW_REBASE_ERROR) from None
                raise
            return (_native_owned_grad_node(self._session, row) if owned
                    else _native_grad_node(self._session, row))

    @property
    def is_leaf(self):
        from ._grad_mode import enable_grad
        try:
            with self._session._gate, enable_grad():
                # Native physical metadata marks a stale no-grad-created view.
                # Check that marker without rebasing, then retain the actual
                # autograd getter's refresh for every admitted non-stale view.
                self._metadata_native(physical=True).is_leaf
                return self._metadata_native().is_leaf
        except NativeError as error:
            if error.status == 64115:
                raise RuntimeError(_NO_GRAD_VIEW_REBASE_ERROR) from None
            if error.status == 6:
                raise RuntimeError(str(error)) from None
            raise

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
    def retains_grad(self):
        with self._session._gate:
            row = self._session.native.command(94, self._session._handle(self))
            if row.value not in (0, 1) or row.payload:
                raise ProtocolError("invalid native retains_grad response")
            return bool(row.value)

    def _copy_saved_failure_message(self):
        row = self._session.native.command(61139, self._handle, 1)
        if row.value == 0 and not row.payload:
            return None
        if row.value != 1 or len(row.payload) != 64:
            raise ProtocolError("invalid native Copy Saved failure snapshot")
        rank, *words = struct.unpack("<8Q", row.payload)
        shape, expected, current, tag = words[:4], words[4], words[5], words[6]
        if rank > 4 or any(shape[rank:]) or expected == current or tag != 3:
            raise ProtocolError("invalid native Copy Saved failure metadata")
        return (
            "one of the variables needed for gradient computation has been modified by an inplace operation: "
            f"[torch.DoubleTensor {shape[:rank]}], which is output 0 of torch::autograd::CopyBackwards, "
            f"is at version {current}; expected version {expected} instead. "
            "Hint: enable anomaly detection to find the operation that failed to compute its gradient, "
            "with torch.autograd.set_detect_anomaly(True, check_nan=False).")

    def _saved_failure_message(self):
        row = self._session.native.command(60135)
        if row.value == 0 and not row.payload:
            return None
        if row.value != 1 or len(row.payload) != 64:
            raise ProtocolError("invalid native Saved failure snapshot")
        rank, *words = struct.unpack("<8Q", row.payload)
        shape, expected, current, tag = words[:4], words[4], words[5], words[6]
        typed_operations = {
            3: "torch::autograd::CopyBackwards", 4: "Relu", 5: "AsStrided",
            6: None, 257: "Add", 258: "Sub", 259: "Mul", 260: "Div", 513: "Add", 515: "Mul", 529: "Clone",
            262: "Neg", 263: "Sum", 264: "Mean", 273: "Clone",
            274: "Sum1", 275: "Mean1", 276: "Softmax", 277: "LogSoftmax", 320: "Hardsigmoid", 576: "Hardsigmoid", 586: "Mish", 278: "NativeLayerNormBackward0", 321: "Hardswish", 577: "Hardswish",
            281: "Mm", 307: "Pow",
            310: "Abs", 311: "Fill2", 312: "AsStrided", 313: "AsStrided"}
        if (rank > 4 or any(shape[rank:]) or expected == current
                or (tag not in (1, 2, 512, 63274, 63275, 534, 63276) and tag not in typed_operations)):
            raise ProtocolError("invalid native Saved failure metadata")
        if tag in (63274, 63275):
            dtype_name = "LongTensor" if tag == 63274 else "FloatTensor"
            operation = None
        elif tag in (1, 2):
            dtype_name = "FloatTensor"
            operation = "Fill2" if tag == 1 else "AsStrided"
        elif tag in (576, 577, 586, 513, 515, 529):
            if self.dtype is not float32:
                raise ProtocolError(f"invalid native {typed_operations[tag]} Saved failure dtype")
            dtype_name = "FloatTensor"
            operation = typed_operations[tag]
        elif tag == 63276:
            if self.dtype is not float32:
                raise ProtocolError("invalid native MaxPool indices Saved failure dtype")
            dtype_name = "LongTensor"
            operation = None
        elif tag in (512, 534):
            if self.dtype is not float32 and not (tag == 512 and self.dtype is float64):
                raise ProtocolError("invalid native LayerNorm Saved failure dtype")
            dtype_name = "FloatTensor"
            operation = None if tag == 512 else "NativeLayerNormBackward0"
        else:
            if self.dtype is float64 or (self.dtype is float32 and tag == 6):
                dtype_name = "DoubleTensor"
            elif self.dtype is float32 and tag in (276, 277):
                dtype_name = "FloatTensor"
            else:
                raise ProtocolError("invalid native typed Saved failure dtype")
            operation = typed_operations[tag]
        source = "" if operation is None else f", which is output 0 of {operation},"
        return (
            "one of the variables needed for gradient computation has been modified by an inplace operation: "
            f"[torch.{dtype_name} {shape[:rank]}]{source} "
            f"is at version {current}; expected version {expected} instead. "
            "Hint: enable anomaly detection to find the operation that failed to compute its gradient, "
            "with torch.autograd.set_detect_anomaly(True, check_nan=False).")

    @property
    def _version(self):
        with self._session._gate:
            row = self._session.native.command(96, self._session._handle(self), 4)
            if row.payload:
                raise ProtocolError("invalid native Tensor version response")
            return row.value

    def backward(self, gradient=None, *, retain_graph=False, create_graph=False):
        retain = _flag(retain_graph, "retain_graph")
        if _flag(create_graph, "create_graph"):
            raise NotImplementedError("higher-order graph construction requires a native backend")
        warning_message = None
        native_error = None
        semantic_error = 0
        failing_operation = 0
        saved_failure_message = None
        seed_failure_message = None
        missing_gradient_message = None
        with self._session._gate:
            handle = self._session._handle(self)
            seed = 0 if gradient is None else self._session._handle(gradient)
            allocation_warnings = _complex32_backward_warning_count(self, gradient)
            original_partial = self._session._requires_partial_backward
            partial = (original_partial or getattr(self, "_native_selfmul_partial_backward", False)
                       or getattr(self, "_native_normalization_cast_backward", False)
                       or (self.dtype is float64 and self.ndim <= 4
                           and self.requires_grad and not self.is_leaf))
            try:
                row = self._session.native.command(58 if partial else 57, handle, seed, retain)
            except NativeError as error:
                warning_message = self._session._take_gradient_layout_warning()
                native_error = error
                if (error.status == 6 and not partial
                        and getattr(self, "_native_reduction_dtype", None) is not float32):
                    saved_failure_message = self._copy_saved_failure_message()
            else:
                if partial:
                    if len(row.payload) != 32:
                        raise ProtocolError("incomplete native partial-backward result")
                    semantic_error, completed_nodes, completed_leaves, failing_operation = struct.unpack(
                        "<4Q", row.payload)
                    if semantic_error != row.value:
                        raise ProtocolError("inconsistent native partial-backward status")
                    if semantic_error == 6:
                        saved_failure_message = self._saved_failure_message()
                warning_message = self._session._take_gradient_layout_warning()
            failure_status = (native_error.status if native_error is not None
                              else semantic_error)
            if (failure_status == 2 and seed) or failure_status in (5, 7):
                output_metadata = _physical_backward_metadata(
                    self, half_only=(failure_status == 2), complex_output=True,
                    f64_output=(failure_status == 2),
                    float8_output=(failure_status == 2))
                if output_metadata is not None:
                    if failure_status == 2 and seed:
                        gradient_metadata = _physical_backward_metadata(gradient)
                        if gradient_metadata is not None:
                            if gradient_metadata.shape != output_metadata.shape:
                                seed_failure_message = (
                                    "Mismatch in shape: grad_output[0] has a shape of "
                                    f"torch.Size({list(gradient_metadata.shape)}) and output[0] "
                                    f"has a shape of torch.Size({list(output_metadata.shape)}).")
                            elif ((gradient_metadata.dtype in (complex32, complex64, complex128))
                                  != (output_metadata.dtype in (complex32, complex64, complex128))):
                                seed_failure_message = (
                                    "For complex Tensors, both grad_output and output"
                                    " are required to have the same dtype."
                                    " Mismatch in dtype: grad_output[0] has a dtype of "
                                    f"torch.{gradient_metadata.dtype.name} and output[0] "
                                    f"has a dtype of torch.{output_metadata.dtype.name}.")
                    elif (failure_status in (5, 7) and not output_metadata.requires_grad
                          and output_metadata.is_leaf):
                        missing_gradient_message = (
                            "element 0 of tensors does not require grad and does not have a grad_fn")
        # User warning hooks run after both session and once locks are released.
        # The native command and snapshot query remain in one session transaction.
        if native_error is not None:
            try:
                raise native_error.with_traceback(native_error.__traceback__)
            except NativeError as error:
                if warning_message is not None:
                    warnings.warn(warning_message, UserWarning, stacklevel=2)
                if error.status == 64114:
                    raise RuntimeError(
                        "unsupported operation: more than one element of the written-to tensor refers to a single memory location. "
                        "Please clone() the tensor before performing the operation.") from None
                if error.status in (64214, 64215, 64216, 64217):
                    fp8_name = ("Float8_e4m3fn", "Float8_e4m3fnuz",
                                "Float8_e5m2", "Float8_e5m2fnuz")[error.status - 64214]
                    raise NotImplementedError(
                        f'"add_stub" not implemented for {fp8_name!r}') from None
                if error.status == 12:
                    raise RuntimeError(
                        "element 0 of tensors does not require grad and does not have a grad_fn") from None
                if missing_gradient_message is not None:
                    raise RuntimeError(missing_gradient_message) from None
                if saved_failure_message is not None:
                    raise RuntimeError(saved_failure_message) from None
                if seed_failure_message is not None:
                    raise RuntimeError(seed_failure_message) from None
                if error.status == 63272:
                    raise RuntimeError("grad_input must be contiguous") from None
                if error.status == 1:
                    translated = RuntimeError(str(error))
                    translated.status = error.status
                    raise translated from error
                if original_partial or error.status == 6:
                    raise RuntimeError(str(error)) from None
                raise
        if warning_message is not None:
            warnings.warn(warning_message, UserWarning, stacklevel=2)
        if missing_gradient_message is not None:
            raise RuntimeError(missing_gradient_message)
        if seed_failure_message is not None:
            raise RuntimeError(seed_failure_message)
        if saved_failure_message is not None:
            raise RuntimeError(saved_failure_message)
        if semantic_error == 63272 and failing_operation == 63270:
            raise RuntimeError("grad_input must be contiguous")
        if semantic_error == 64114:
            raise RuntimeError(
                "unsupported operation: more than one element of the written-to tensor refers to a single memory location. "
                "Please clone() the tensor before performing the operation.")
        if (((semantic_error == 5 and self.dtype is float64) or (semantic_error in (5, 10) and failing_operation == 64)) or (semantic_error == 5 and (self.dtype is float64 or getattr(self, "_native_normalization_cast_backward", False))) or ((semantic_error == 5 and self.dtype is float64) or (semantic_error == 10 and failing_operation == 51) or (semantic_error in (5, 10) and failing_operation in (64161, 64163)))) or ((semantic_error == 5 and self.dtype is float64) or (semantic_error in (5, 10) and failing_operation in (64, 65))) or (semantic_error == 10 and failing_operation == 74):
            raise RuntimeError(
                "Trying to backward through the graph a second time (or directly access saved tensors after they have already been freed). Saved intermediate values of the graph are freed when you call .backward() or autograd.grad(). Specify retain_graph=True if you need to backward through the graph a second time or if you need to access saved tensors after calling backward.")
        if semantic_error:
            raise RuntimeError(
                f"HIA backward stopped with status {semantic_error} "
                f"at graph operation {failing_operation}")
        for _ in range(allocation_warnings):
            _warn_storage_allocation(complex32)

    def _values(self):
        """Read every logical element through the bounded native public getter."""
        with self._session._gate:
            meta = self.metadata()
            if meta.numel and any(x < 0 for x in meta.shape):
                raise RuntimeError("view size is not compatible with input tensor's size and stride "
                                   "(at least one dimension spans across two contiguous subspaces). "
                                   "Use .reshape(...) instead.")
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
        metadata, data = self._values()
        if metadata.dtype is complex32 and metadata.numel:
            contiguous_stride = 1
            for size, stride in zip(reversed(metadata.shape), reversed(metadata.strides)):
                if size != 1:
                    if stride != contiguous_stride:
                        _warn_storage_allocation(metadata.dtype)
                        break
                    contiguous_stride *= size
        return data

    def tolist(self):
        meta, raw = self._values()
        if meta.dtype in _STORAGE_DTYPES:
            values = iter(_decode_storage(raw, meta.dtype, self._session.native))
        elif meta.dtype in (complex64, complex128):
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
            if meta.dtype in _STORAGE_DTYPES:
                return _decode_storage(raw, meta.dtype, self._session.native)[0]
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
            kind = type(value).__name__
            detail = ("list of [" + ", ".join(type(item).__name__ for item in value) + "]"
                      if isinstance(value, list) else kind)
            raise TypeError(
                f"fill_() received an invalid combination of arguments - got ({kind}), "
                "but expected one of:\n"
                " * (Tensor value)\n"
                f"      didn't match because some of the arguments have invalid types: (!{detail}!)\n"
                " * (Number value)\n"
                f"      didn't match because some of the arguments have invalid types: (!{detail}!)\n")
        if isinstance(value, numbers.Integral):
            value = int(value)
            if value < -(1 << 63):
                raise OverflowError("can't convert negative int to unsigned")
            if value >= (1 << 64):
                raise OverflowError("int too big to convert")
        with self._session._gate:
            from ._grad_mode import is_grad_enabled
            no_grad = not is_grad_enabled()
            handle = self._session._handle(self)
            dtype = self.dtype
            grad_fill = dtype is float32 and not no_grad and self.requires_grad
            if grad_fill:
                try:
                    permission = self._session.native.command(201, 1, 2, handle, 0, 0)
                except NativeError as error:
                    messages = {
                        64110: "a leaf Variable that requires grad is being used in an in-place operation.",
                        64111: "a view of a leaf Variable that requires grad is being used in an in-place operation.",
                        64112: ("A view was created in no_grad mode and is being modified inplace with grad mode enabled. "
                                "Given that this use case is ambiguous and error-prone, it is forbidden. "
                                "You can clarify your code by moving both the view and the inplace either both inside "
                                "the no_grad block (if you don't want the inplace to be tracked) or both outside "
                                "(if you want the inplace to be tracked)."),
                    }
                    if error.status == 64113:
                        provenance = self._session.native.command(201, 1, 4, handle, 0, 0)
                        flags = provenance.value
                        category = (flags >> 8) & 0xffffff
                        output_index = flags >> 32
                        names = {1: "Unbind", 2: "AsStrided", 3: "Unsqueeze",
                                 4: "Slice", 5: "Transpose"}
                        if (provenance.payload or (flags & 255) not in (17, 19)
                                or category not in names or (category != 1 and output_index)):
                            raise ProtocolError("invalid native multiple-output view provenance")
                        raise RuntimeError(
                            f"Output {output_index} of {names[category]} is a view and is being modified inplace. "
                            "This view is the output of a function that returns multiple views. "
                            "Such functions do not allow the output views to be modified inplace. "
                            "You should replace the inplace operation by an out-of-place one.") from None
                    if error.status in messages:
                        raise RuntimeError(messages[error.status]) from None
                    raise
                if permission.value != 1 or permission.payload:
                    raise ProtocolError("invalid native fill_ permission result")
            if dtype in _FLOAT8_DTYPES:
                count = self.numel()
                kind, word = _storage_source_words(value, dtype, count, literal=False)[0]
                try:
                    row = self._session.native.command(204, 1, 2, handle, kind, word, int(no_grad))
                except NativeError as error:
                    if error.status == 7:
                        name = _storage_type_name(dtype, count)
                        raise RuntimeError(f"value cannot be converted to type {name} without overflow") from None
                    if error.status == 5:
                        raise RuntimeError("a leaf Variable that requires grad is being used in an in-place operation.") from None
                    raise
            elif dtype is complex32:
                raw = _pack_storage([value], dtype, self._session.native, self.numel())
                word = int.from_bytes(raw, "little")
                row = (self._session.native.command(201, 1, 1, handle, word, 1) if no_grad
                       else self._session.native.command(163, 1, 1, handle, word))
            elif dtype in (complex64, complex128):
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
                if dtype is float64 and self.requires_grad and not no_grad:
                    self._raise_multiview_error(False)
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
                row = self._session.native.command(201 if no_grad or grad_fill else 163,
                                                   1, 1, handle, word, int(no_grad))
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
                row = self._session.native.command(201 if no_grad else 163, 1, 1, handle, word, int(no_grad))
            else:
                raise TypeError("native fill_ received an unsupported dtype")
            # The no-grad protocol returns a success bit; legacy fill returns the handle.
            expected = 1 if (dtype in (float16, bfloat16) + _FLOAT8_DTYPES or (no_grad or grad_fill) and dtype not in (complex64, complex128)) else handle
            if row.value != expected or row.payload:
                raise ProtocolError("invalid native fill_ result")
            if grad_fill:
                self._session._requires_partial_backward = True
            return self

    def conj_physical(self):
        """Return an eager native conjugate; real and integral tensors are unchanged."""
        with self._session._gate:
            handle = self._session._handle(self)
            if self.dtype not in (complex64, complex128):
                return self
            return self._session._wrap(self._session.native.command(3, 60122, handle))

    def _silu_inplace(self):
        """Apply SiLU in native storage and preserve this public Tensor."""
        with self._session._gate:
            handle = self._session._handle(self)
            try:
                row = self._session.native.command(3, 60131, handle)
            except NativeError as error:
                raise RuntimeError(str(error)) from error
            if row.value != handle or row.payload:
                raise ProtocolError("in-place SiLU changed the public Tensor handle")
            self._session._requires_partial_backward = True
            return self

    def _hardsigmoid_inplace(self):
        """Apply native Hardsigmoid in this Tensor's shared storage."""
        with self._session._gate:
            handle = self._session._handle(self)
            try:
                row = self._session.native.command(3, 64160, handle)
            except NativeError as error:
                messages = {
                    64110: "a leaf Variable that requires grad is being used in an in-place operation.",
                    64111: "a view of a leaf Variable that requires grad is being used in an in-place operation.",
                    64112: (
                        "A view was created in no_grad mode and is being modified inplace with grad mode enabled. "
                        "Given that this use case is ambiguous and error-prone, it is forbidden. "
                        "You can clarify your code by moving both the view and the inplace either both inside "
                        "the no_grad block (if you don't want the inplace to be tracked) or both outside "
                        "(if you want the inplace to be tracked)."),
                    64114: (
                        "unsupported operation: more than one element of the written-to tensor refers to "
                        "a single memory location. Please clone() the tensor before performing the operation."),
                }
                raise RuntimeError(messages.get(error.status, str(error))) from None
            if row.value != handle or row.payload:
                raise ProtocolError("in-place Hardsigmoid changed the public Tensor handle")
            self._session._requires_partial_backward = True
            return self

    def _mish_inplace(self):
        """Apply native F32 Mish in this Tensor's shared storage."""
        with self._session._gate:
            handle = self._session._handle(self)
            try:
                row = self._session.native.command(3, 64166, handle)
            except NativeError as error:
                messages = {
                    64110: "a leaf Variable that requires grad is being used in an in-place operation.",
                    64111: "a view of a leaf Variable that requires grad is being used in an in-place operation.",
                    64112: (
                        "A view was created in no_grad mode and is being modified inplace with grad mode enabled. "
                        "Given that this use case is ambiguous and error-prone, it is forbidden. "
                        "You can clarify your code by moving both the view and the inplace either both inside "
                        "the no_grad block (if you don't want the inplace to be tracked) or both outside "
                        "(if you want the inplace to be tracked)."),
                    64114: (
                        "unsupported operation: more than one element of the written-to tensor refers to "
                        "a single memory location. Please clone() the tensor before performing the operation."),
                }
                raise RuntimeError(messages.get(error.status, str(error))) from None
            if row.value != handle or row.payload:
                raise ProtocolError("in-place Mish changed the public Tensor handle")
            self._session._requires_partial_backward = True
            return self

    def _hardswish_inplace(self):
        """Apply native Hardswish in this Tensor's shared storage."""
        with self._session._gate:
            handle = self._session._handle(self)
            try:
                row = self._session.native.command(3, 64164, handle)
            except NativeError as error:
                messages = {
                    64110: "a leaf Variable that requires grad is being used in an in-place operation.",
                    64111: "a view of a leaf Variable that requires grad is being used in an in-place operation.",
                    64112: (
                        "A view was created in no_grad mode and is being modified inplace with grad mode enabled. "
                        "Given that this use case is ambiguous and error-prone, it is forbidden. "
                        "You can clarify your code by moving both the view and the inplace either both inside "
                        "the no_grad block (if you don't want the inplace to be tracked) or both outside "
                        "(if you want the inplace to be tracked)."),
                    64114: (
                        "unsupported operation: more than one element of the written-to tensor refers to "
                        "a single memory location. Please clone() the tensor before performing the operation."),
                }
                raise RuntimeError(messages.get(error.status, str(error))) from None
            if row.value != handle or row.payload:
                raise ProtocolError("in-place Hardswish changed the public Tensor handle")
            self._session._requires_partial_backward = True
            return self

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
                            return self._session._wrap(
                                self._session.native.command(150, 1, operation, left, right),
                                rankn=True)
                        return self._session._wrap(self._session.native.command(103, operation, left, right))
                    complex_pair = right_dtype in (complex64, complex128)
                else:
                    complex_pair = left_dtype in (complex64, complex128) or other.dtype in (complex64, complex128)
                if complex_pair:
                    operation += 256
                result = self._session._wrap(self._session.native.command(2, operation, left, right))
                if operation == 3 and left == right and left_dtype is float64:
                    source = self.metadata()
                    if source.is_leaf and source.requires_grad and 4 < len(source.shape) <= 64 \
                            and 0 < source.numel <= 256:
                        result._native_selfmul_partial_backward = True
                return result
            if not isinstance(other, numbers.Complex):
                return NotImplemented
            meta = self.metadata()
            dtype = meta.dtype
            opcode = 2
            if dtype is int64 and operation in (1, 2, 3):
                if isinstance(other, bool):
                    raise NotImplementedError("int64 scalar arithmetic excludes Boolean scalars")
                if isinstance(other, numbers.Integral):
                    other = operator.index(other)
                    if not -(1 << 63) <= other < (1 << 63):
                        raise OverflowError("other is outside the signed int64 range")
                    opcode = 150 if self._rankn else 103
            complex_input = dtype in (complex64, complex128)
            if complex_input:
                if (meta.requires_grad and operation != 3) or self._rankn:
                    raise NotImplementedError(
                        "complex tracked scalar arithmetic supports multiplication on owned rank-0..4 tensors")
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
            binary = ((150, 1, operation, left, right) if opcode == 150
                      else (opcode, operation, left, right))
            rows = self._session.native.request([literal, binary, (41, reference(1))])
            return self._session._wrap(rows[1], rankn=opcode == 150)

    def add(self, other, *args, **kwargs):
        """Return this Tensor plus a Tensor or numeric scalar."""
        from ._functional_binary import _alpha_method
        return _alpha_method(self, other, args, kwargs, 1)

    def add_(self, other, *args, **kwargs):
        """Add a real scalar through native arithmetic and native storage writes."""
        from ._functional_binary import _alpha_binary, _alpha_options, _operands
        from ._grad_mode import is_grad_enabled
        if (len(args) == 1 and not kwargs
                and isinstance(other, numbers.Complex)
                and isinstance(args[0], (Tensor, numbers.Complex))):
            import warnings
            alpha, other = other, args[0]
            warnings.warn(
                "This overload of add_ is deprecated:\n\tadd_(Number alpha, Tensor other)\n"
                "Consider using one of the following signatures instead:\n"
                "\tadd_(Tensor other, *, Number alpha = 1)",
                UserWarning, stacklevel=2)
        else:
            alpha = _alpha_options(args, kwargs, "add_", method=True)
        if not isinstance(other, (Tensor, numbers.Complex)):
            raise TypeError(
                "add_(): argument 'other' (position 1) must be Tensor, not "
                + type(other).__name__)
        _, other = _operands(self, other, "add_")
        if isinstance(other, Tensor):
            raise NotImplementedError(
                "native add_ currently admits a real numeric scalar")
        with self._session._gate:
            self._session._handle(self)
            meta = self.metadata()
            if meta.dtype not in (float32, float64):
                raise NotImplementedError(
                    "native scalar add_ currently admits float32 and float64")
            if isinstance(other, bool):
                other = int(other)
            elif not isinstance(other, numbers.Real):
                target = "Float" if meta.dtype is float32 else "Double"
                promoted = "ComplexFloat" if meta.dtype is float32 else "ComplexDouble"
                raise RuntimeError(
                    f"result type {promoted} can't be cast to the desired output type {target}")
            if is_grad_enabled() and meta.requires_grad and not meta.is_leaf:
                raise NotImplementedError(
                    "native scalar add_ on a tracked nonleaf requires no_grad")
            result = _alpha_binary(self, other, alpha, 1)
            try:
                return self.copy_(result)
            finally:
                result.release()

    def sub(self, other, *args, **kwargs):
        """Return this Tensor minus a Tensor or numeric scalar."""
        from ._functional_binary import _alpha_method
        return _alpha_method(self, other, args, kwargs, 2)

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
        dim_omitted = dim is _REDUCTION_UNSPECIFIED
        if dim_omitted:
            if keepdim is not _REDUCTION_UNSPECIFIED:
                if operation == 7 and isinstance(keepdim, bool):
                    raise TypeError(
                        "sum() received an invalid combination of arguments - got (keepdim=bool, ), but expected one of:\n"
                        " * (*, torch.dtype dtype = None)\n"
                        " * (tuple of ints dim, bool keepdim = False, *, torch.dtype dtype = None)\n")
                if operation == 8 and isinstance(keepdim, bool):
                    raise TypeError(
                        "mean() received an invalid combination of arguments - got (keepdim=bool, ), but expected one of:\n"
                        " * (*, torch.dtype dtype = None)\n"
                        " * (tuple of ints dim, bool keepdim = False, *, torch.dtype dtype = None)\n")
                raise TypeError("keepdim requires an explicit dim; use dim=None to reduce all dimensions")
            dim = None
        if keepdim is _REDUCTION_UNSPECIFIED:
            keepdim = False
        keep = _flag(keepdim, "keepdim")
        with self._session._gate:
            handle = self._session._handle(self)
            meta = self.metadata()
            def native_request(commands):
                try:
                    return self._session.native.request(commands)
                except NativeError as error:
                    if error.status == 64116:
                        self._raise_multiview_error(True)
                    raise
            def native_command(*fields):
                return native_request([fields])[0]
            def wrap_result(row, *, rankn=False):
                result = self._session._wrap(row, rankn=rankn)
                if meta.dtype in (float32, float64):
                    # Floating reductions preserve the native input dtype.
                    result._native_reduction_dtype = meta.dtype
                return result
            rank = len(meta.shape)
            if (operation == 8 and dim_omitted and not keep
                    and meta.dtype is float32 and 5 <= rank <= 64
                    and meta.numel <= 262144 and meta.requires_grad):
                return wrap_result(native_command(63328, 4, handle, 0, 0, 0, 0, 0))
            if (operation == 8 and dim is None and not keep
                    and meta.dtype is float32 and 5 <= rank <= 64
                    and meta.numel <= 262144 and not meta.requires_grad):
                return wrap_result(native_command(63328, 3, handle, 0, 0, 0, 0, 0))
            if (operation == 7 and dim is None and not keep
                    and meta.dtype is float32 and 5 <= rank <= 64
                    and not meta.requires_grad):
                return wrap_result(native_command(63328, 1, handle, 0, 0, 0, 0, 0))
            if (operation == 7 and dim_omitted and not keep
                    and meta.dtype is float32 and 5 <= rank <= 64
                    and meta.requires_grad):
                return wrap_result(native_command(63328, 2, handle, 0, 0, 0, 0, 0))
            if (operation == 7 and isinstance(dim, (tuple, list))
                    and meta.dtype is float32 and rank <= 4 and meta.numel <= 262144):
                raw_axes = tuple(int(axis) if isinstance(axis, bool)
                                 else _integer(axis, "dim") for axis in dim)
                axes = tuple(_axis(axis, rank, scalar=True) for axis in raw_axes)
                if len(set(axes)) != len(axes):
                    raise RuntimeError("a reduction dimension appears more than once")
                mask = sum(1 << axis for axis in axes) if axes and rank else (1 << rank) - 1
                # Keep the original signed dimension order for native Saved metadata.
                packed = (1 << 63) | mask | (len(raw_axes) << 4)
                for index, axis in enumerate(raw_axes):
                    packed |= (axis & 255) << (8 + 8 * index)
                return wrap_result(native_command(20, 5461325, handle, packed, keep))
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
                provenance = 16 if all_dimensions and (operation != 7 or dim_omitted) else 0
                return wrap_result(native_command(
                    20, 274 if operation == 7 else 275, handle, mask | provenance, keep))
            if operation == 8 and meta.dtype is float32 and rank <= 4 and meta.numel <= 262144:
                if dim is None:
                    raw_axes = ()
                    dimension_tag = 6 if dim_omitted else 5
                elif isinstance(dim, (tuple, list)):
                    raw_axes = tuple(int(axis) if isinstance(axis, bool)
                                     else _integer(axis, "dim") for axis in dim)
                    dimension_tag = len(raw_axes)
                else:
                    raw_axes = (_integer(dim, "dim"),)
                    dimension_tag = 1
                axes = tuple(_axis(axis, rank, scalar=True) for axis in raw_axes)
                if len(set(axes)) != len(axes):
                    raise RuntimeError("a reduction dimension appears more than once")
                mask = sum(1 << axis for axis in axes) if axes and rank else (1 << rank) - 1
                # Tags 5 and 6 retain explicit None and the omitted overload.
                # Signed/order metadata remains separate from the normalized mask.
                packed = (1 << 63) | mask | (dimension_tag << 4)
                for index, axis in enumerate(raw_axes):
                    packed |= (axis & 255) << (8 + 8 * index)
                return wrap_result(native_command(
                    20, 1296384334, handle, packed, keep))
            if operation == 8 and isinstance(dim, (tuple, list)) and meta.dtype is float32:
                raise NotImplementedError("multi-axis mean requires F32 rank at most 4 and at most 262144 elements")
            if operation == 7 and not dim_omitted and meta.dtype is float32 and rank <= 4:
                all_dimensions = dim is None or isinstance(dim, (tuple, list)) and not dim
                if not all_dimensions and isinstance(dim, (tuple, list)):
                    axes = tuple(_axis(int(axis) if isinstance(axis, bool) else axis, rank, scalar=True) for axis in dim)
                    all_dimensions = len(axes) == rank and set(axes) == set(range(rank))
                if all_dimensions:
                    mask = (1 << rank) - 1
                    return wrap_result(native_command(
                        20, 274, handle, mask, keep))
            if dim is not None:
                return wrap_result(native_command(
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
            rows = native_request(commands)
            return wrap_result(rows[result_index], rankn=rankn)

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
        offset_is_none = storage_offset is None
        with self._session._gate:
            handle = self._session._handle(self)
            if self._rankn or len(shape) > 4:
                meta = self.metadata()
                if storage_offset is None:
                    storage_offset = meta.storage_offset_bytes // meta.dtype.itemsize
                config = _rankn.geometry(shape, strides, meta.dtype,
                                         storage_offset, meta.storage_bytes // meta.dtype.itemsize)
                command = ((60025, 1, 1, handle, Payload(config), len(config), int(offset_is_none))
                           if (meta.dtype is float32 or meta.dtype is float64) and meta.requires_grad
                           else _rankn.alias_command(handle, config, meta.dtype))
                return self._session._wrap(self._session.native.command(*command), rankn=True)
            if storage_offset is None:
                storage_offset = self.storage_offset()
            padding = (0,) * (4 - len(shape))
            data = struct.pack("<10Q", len(shape), *(shape + padding),
                               *(strides + padding), storage_offset)
            return self._session._wrap(self._session.native.command(
                111, handle, Payload(data), len(data), int(offset_is_none)))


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
            if meta.dtype is float32 and not self._rankn:
                return self._session._wrap(self._session.native.command(
                    60136, 1, 1, self._session._handle(self), axis, index))
            from ._functional_partition import _f64_selection_enabled
            if _f64_selection_enabled(self, meta):
                return self._session._wrap(self._session.native.command(
                    61134, 1, 1, self._session._handle(self), axis, index, 0, 0))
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
            if meta.dtype is float32 and not self._rankn:
                result = self._session._wrap(self._session.native.command(
                    60136, 1, 2, self._session._handle(self), axis, start, length))
                return self._view_creation_name(result, 4)
            from ._functional_partition import _f64_selection_enabled
            if _f64_selection_enabled(self, meta):
                return self._session._wrap(self._session.native.command(
                    61134, 1, 2, self._session._handle(self), axis, start, length, 0))
            shape = meta.shape[:axis] + (length,) + meta.shape[axis + 1:]
            offset = meta.storage_offset_bytes // meta.dtype.itemsize
            return self._view_creation_name(
                self.as_strided(shape, meta.strides, offset + start * meta.strides[axis]), 4)

    def _view_creation_name(self, result, category, output_index=0):
        """Attach an operator name to native real multiple-output view metadata."""
        from ._grad_mode import is_grad_enabled
        if not is_grad_enabled() or (result._rankn and category != 1):
            return result
        try:
            metadata = result.metadata()
            if (metadata.dtype not in (float32, float64) or not metadata.requires_grad
                    or len(metadata.shape) > 4):
                return result
            row = self._session.native.command(
                201, 1, 3, self._session._handle(result), category, output_index)
            if row.value != 1 or row.payload:
                raise ProtocolError("invalid native view creation result")
            return result
        except BaseException as error:
            if result is not self and not result._released:
                try:
                    result.release()
                except BaseException as cleanup_error:
                    error.add_note("native view creation cleanup failed: " + repr(cleanup_error))
            raise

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

    def _raise_multiview_error(self, indirect=False):
        """Translate validated native multiple-output view provenance."""
        row = self._session.native.command(
            201, 1, 4, self._session._handle(self), 0, 0)
        if row.payload:
            raise ProtocolError("invalid native multi-output view provenance")
        flags = row.value
        if flags == 0:
            if indirect:
                raise ProtocolError("missing stale multi-output view provenance")
            return
        category = (flags >> 8) & 0xffffff
        index = flags >> 32
        if (flags & 255) not in (17, 19) or category not in (1, 2, 3, 4, 5) \
                or (category != 1 and index != 0):
            raise ProtocolError("invalid native multi-output view provenance")
        names = {1: "Unbind", 2: "AsStrided",
                 3: "Unsqueeze", 4: "Slice",
                 5: "Transpose"}
        modified = ("its base or another view of its base has been"
                    if indirect else "is being")
        raise RuntimeError(
            f"Output {index} of {names[category]} is a view and {modified} modified inplace. "
            "This view is the output of a function that returns multiple views. Such "
            "functions do not allow the output views to be modified inplace. You should "
            "replace the inplace operation by an out-of-place one.") from None

    def unbind(self, dim=0):
        """Return native views with one shared native partition gradient node."""
        from ._grad_mode import is_grad_enabled
        dim = _integer(dim, "dim")
        with self._session._gate:
            meta = self.metadata()
            axis = _axis(dim, len(meta.shape))
            outputs = []
            temporary = None
            source = self
            real_inline = (meta.dtype in (float32, float64)
                           and 0 < len(meta.shape) <= 4 and not self._rankn)
            grouped = (real_inline and meta.requires_grad and is_grad_enabled()
                       and (meta.dtype is float32 or meta.numel <= 256)
                       and meta.shape[axis] != 0)
            try:
                if real_inline and meta.requires_grad and not is_grad_enabled():
                    temporary = self.detach()
                    source = temporary
                elif grouped:
                    command = 60136 if meta.dtype is float32 else 61134
                    temporary = self._session._wrap(self._session.native.command(
                        command, 1, 3, self._session._handle(self), axis, 0, 0, 0))
                    source = temporary
                for index in range(meta.shape[axis]):
                    if grouped:
                        command = 60136 if meta.dtype is float32 else 61134
                        result = self._session._wrap(self._session.native.command(
                            command, 1, 1, self._session._handle(source), axis, index, 0, 0))
                    else:
                        result = source.select(axis, index)
                    outputs.append(self._view_creation_name(result, 1, index))
                if temporary is not None:
                    temporary.release()
                    temporary = None
            except BaseException as error:
                for result in reversed(outputs):
                    if not result._released:
                        try:
                            result.release()
                        except BaseException as cleanup_error:
                            error.add_note("native unbind cleanup failed: " + repr(cleanup_error))
                if temporary is not None and not temporary._released:
                    try:
                        temporary.release()
                    except BaseException as cleanup_error:
                        error.add_note("native unbind parent cleanup failed: " + repr(cleanup_error))
                raise
            return tuple(outputs)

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
            result = self._session._wrap(self._session.native.command(*command), rankn=self._rankn)
            return self._view_creation_name(result, 5)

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
            if meta.dtype is float32 and not self._rankn and len(shape) <= 4:
                return self._session._wrap(self._session.native.command(
                    60137, 1, 1, handle, Payload(data), len(shape)))
            return self._session._wrap(self._session.native.command(
                225, 1, 1, handle, Payload(data) if shape else 0, len(shape)),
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
            payload = Payload(struct.pack("<" + str(rank) + "q", *dims))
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
                result = self.as_strided(meta.shape[:axis] + (1,) + meta.shape[axis:],
                                         meta.strides[:axis] + (stride,) + meta.strides[axis:])
                return self._view_creation_name(result, 3)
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

    def resize_(self, *size, **kwargs):
        """Resize the native descriptor and its shared storage in place."""
        shape = _resize_shape(size, kwargs)
        data = struct.pack("<5q", len(shape), *(shape + (0,) * (4 - len(shape))))
        with self._session._gate:
            handle = self._session._handle(self)
            try:
                row = self._session.native.command(60132, handle, Payload(data), len(data))
            except NativeError as error:
                if error.status == 6:
                    raise RuntimeError("cannot resize variables that require grad") from None
                if error.status == 7 and any(x < 0 for x in shape):
                    raise RuntimeError("numel: integer multiplication overflow") from None
                raise RuntimeError(str(error)) from None
            if row.value == 0 and not row.payload:
                raise RuntimeError("numel: integer multiplication overflow")
            if row.value != handle or row.payload:
                raise ProtocolError("resize_ changed the public Tensor handle")
            return self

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

    def _memory_format_metadata(self, *, allow_low_precision=False):
        metadata = self.metadata()
        supported = (float32, float64, int64, bool_dtype)
        if allow_low_precision:
            supported += (float16, bfloat16)
        if len(metadata.shape) > 4 or metadata.dtype not in supported:
            raise NotImplementedError(
                "native memory-format commands currently support real and bool tensors of rank 0..4")
        return metadata

    def _is_contiguous_native(self, format):
        row = self._session.native.command(144, self._session._handle(self), _MEMORY_FORMAT_CODES[format])
        if row.payload or row.value not in (0, 1):
            raise ProtocolError("invalid native memory-format query result")
        return bool(row.value)

    def _memory_format_copy(self, opcode, format, metadata):
        handle = self._session._handle(self)
        try:
            row = self._session.native.command(opcode, handle, _MEMORY_FORMAT_CODES[format])
        except NativeError as error:
            if error.status == 1:
                if opcode == 145 and format is preserve_format:
                    raise RuntimeError(
                        "preserve memory format is unsupported by the contiguous operator") from None
                if format is channels_last and len(metadata.shape) != 4:
                    raise RuntimeError("required rank 4 tensor to use channels_last format") from None
                if format is channels_last_3d:
                    raise RuntimeError("required rank 5 tensor to use channels_last_3d format") from None
            raise
        if row.value == handle:
            raise ProtocolError("native memory-format copy returned the input handle")
        return self._session._wrap(row)

    def is_contiguous(self, *args, **kwargs):
        """Ask HIA whether the current descriptor matches a memory format."""
        format = _memory_format_args("is_contiguous", args, kwargs, default=contiguous_format)
        with self._session._gate:
            self._memory_format_metadata(allow_low_precision=True)
            return self._is_contiguous_native(format)

    def contiguous(self, *args, **kwargs):
        """Return this Tensor when its layout matches, otherwise copy in HIA."""
        format = _memory_format_args("contiguous", args, kwargs, default=contiguous_format)
        with self._session._gate:
            metadata = self._memory_format_metadata(allow_low_precision=True)
            if self._is_contiguous_native(format):
                # Opcode 145 acquires a public reference on its identity path.
                # The existing Python object already owns that reference.
                return self
            return self._memory_format_copy(145, format, metadata)

    def to(self, *args, **kwargs):
        """Copy or convert Tensor storage through the native HIA dtype commands."""
        allowed = {"dtype", "device", "non_blocking", "copy", "memory_format"}
        unexpected = next((key for key in kwargs if key not in allowed), None)
        if unexpected is not None:
            raise TypeError("to() got an unexpected keyword argument '" + unexpected + "'")
        options = dict(kwargs)
        values = list(args)
        if values:
            first = values.pop(0)
            if isinstance(first, Tensor):
                if "dtype" in options or "device" in options:
                    raise TypeError("to() received duplicate tensor conversion arguments")
                options["dtype"], options["device"] = first.dtype, first.device
            elif isinstance(first, DType):
                if "dtype" in options:
                    raise TypeError("to() received duplicate dtype arguments")
                options["dtype"] = first
            elif first is None or isinstance(first, str):
                if "device" in options:
                    raise TypeError("to() received duplicate device arguments")
                options["device"] = first
                if values and (values[0] is None or isinstance(values[0], DType)):
                    if "dtype" in options:
                        raise TypeError("to() received duplicate dtype arguments")
                    options["dtype"] = values.pop(0)
            else:
                raise TypeError("to() expects a dtype, CPU device, or Tensor")
            for name in ("non_blocking", "copy"):
                if values:
                    if name in options:
                        raise TypeError("to() received duplicate " + name + " arguments")
                    options[name] = values.pop(0)
            if values:
                raise TypeError("to() received too many positional arguments")
        _flag(options.get("non_blocking", False), "non_blocking")
        copy = _flag(options.get("copy", False), "copy")
        device = options.get("device")
        if device not in (None, "cpu", "cpu:0"):
            raise ValueError("this native session exposes CPU tensors")
        format = options.get("memory_format")
        format_type = globals().get("memory_format")
        if format is not None and (format_type is None or not isinstance(format, format_type)
                                   or format not in _MEMORY_FORMAT_NAMES):
            _to_invalid_memory_format(args, kwargs)
        format_name = None if format is None else _MEMORY_FORMAT_NAMES[format]
        mode = 1 if format_name == "contiguous_format" else 0
        with self._session._gate:
            metadata = self.metadata()
            target = metadata.dtype if options.get("dtype") is None else _dtype(options["dtype"], [])
            if target is metadata.dtype and not copy and (
                    format_name in (None, "preserve_format")
                    or format_name == _to_suggest_memory_format(metadata)):
                return self
            _warn_storage_allocation(target)
            handle = self._session._handle(self)
            cast_ad = metadata.requires_grad and metadata.dtype in (float32, float64)
            native_rankn_copy = self._rankn or cast_ad
            native_half_format = (
                not native_rankn_copy and metadata.dtype in (float16, bfloat16)
                and len(metadata.shape) <= 4
                and target in (float32, float64, float16, bfloat16, complex32, complex64, complex128) + _FLOAT8_DTYPES
                and format_name in ("channels_last", "channels_last_3d"))
            native_complex_format = (
                not native_rankn_copy and metadata.requires_grad
                and metadata.dtype in (complex32, complex64, complex128)
                and len(metadata.shape) <= 4
                and target in (float32, float64, float16, bfloat16, complex32, complex64, complex128) + _FLOAT8_DTYPES
                and format_name in ("channels_last", "channels_last_3d"))
            if native_complex_format:
                from ._grad_mode import is_grad_enabled
                native_complex_format = is_grad_enabled()
            native_inline_format = native_half_format or native_complex_format
            if native_rankn_copy:
                native_format = {"channels_last": 2, "channels_last_3d": 3}.get(format_name, mode)
                try:
                    row = self._session.native.command(
                        60018, 2 if metadata.requires_grad else 1, 1, handle, target.value, native_format)
                except NativeError as error:
                    if error.status == 1:
                        if format is channels_last and len(metadata.shape) != 4:
                            raise RuntimeError(
                                "required rank 4 tensor to use channels_last format") from None
                        if format is channels_last_3d and len(metadata.shape) != 5:
                            raise RuntimeError(
                                "required rank 5 tensor to use channels_last_3d format") from None
                    raise
            elif native_inline_format:
                native_format = {"channels_last": 2, "channels_last_3d": 3}[format_name]
                try:
                    row = self._session.native.command(
                        108, handle, target.value, 1, native_format)
                except NativeError as error:
                    if error.status == 1:
                        if format is channels_last and len(metadata.shape) != 4:
                            raise RuntimeError(
                                "required rank 4 tensor to use channels_last format") from None
                        if format is channels_last_3d and len(metadata.shape) != 5:
                            raise RuntimeError(
                                "required rank 5 tensor to use channels_last_3d format") from None
                    raise
            else:
                row = self._session.native.command(108, handle, target.value, 1, mode)
            result = self._session._wrap(row, rankn=self._rankn)
            if math.prod(metadata.shape) and metadata.dtype in (complex32, complex64, complex128) and target not in (
                    complex32, complex64, complex128, bool_dtype):
                _warn_transpose_once("complex-to-real-cast", "Casting complex values to real discards the imaginary part (Triggered internally at /__w/pytorch/pytorch/aten/src/ATen/native/Copy.cpp:308.)")
            if (not native_rankn_copy and not native_inline_format
                    and format_name in ("channels_last", "channels_last_3d")):
                try:
                    converted = result._memory_format_copy(143, format, result.metadata())
                finally:
                    result.release()
                return converted
            return result

    def cpu(self, *args, **kwargs):
        """Return CPU storage with the requested native memory format."""
        format = _memory_format_args(
            "cpu", args, kwargs, default=None, allow_none=True)
        return Tensor.to(self, device="cpu", memory_format=format)

    def byte(self, *args, **kwargs):
        """Convert storage through the existing native uint8 path."""
        format = _memory_format_args(
            "byte", args, kwargs, default=None, allow_none=True)
        return Tensor.to(self, dtype=DType.uint8, memory_format=format)

    def char(self, *args, **kwargs):
        """Convert storage through the existing native int8 path."""
        format = _memory_format_args(
            "char", args, kwargs, default=None, allow_none=True)
        return Tensor.to(self, dtype=int8, memory_format=format)

    def short(self, *args, **kwargs):
        """Convert storage through the existing native int16 path."""
        format = _memory_format_args(
            "short", args, kwargs, default=None, allow_none=True)
        return Tensor.to(self, dtype=int16, memory_format=format)

    def int(self, *args, **kwargs):
        """Convert storage through the existing native int32 path."""
        format = _memory_format_args(
            "int", args, kwargs, default=None, allow_none=True)
        return Tensor.to(self, dtype=int32, memory_format=format)

    def long(self, *args, **kwargs):
        """Convert storage through the existing native int64 path."""
        format = _memory_format_args(
            "long", args, kwargs, default=None, allow_none=True)
        return Tensor.to(self, dtype=int64, memory_format=format)

    def bool(self, *args, **kwargs):
        """Convert storage through the existing native bool_dtype path."""
        format = _memory_format_args(
            "bool", args, kwargs, default=None, allow_none=True)
        return Tensor.to(self, dtype=bool_dtype, memory_format=format)

    def half(self, *args, **kwargs):
        """Convert storage through the existing native float16 path."""
        format = _memory_format_args(
            "half", args, kwargs, default=None, allow_none=True)
        return Tensor.to(self, dtype=float16, memory_format=format)

    def bfloat16(self, *args, **kwargs):
        """Convert storage through the existing native bfloat16 path."""
        format = _memory_format_args(
            "bfloat16", args, kwargs, default=None, allow_none=True)
        return Tensor.to(self, dtype=bfloat16, memory_format=format)

    def float(self, *args, **kwargs):
        """Convert storage through the existing native float32 path."""
        format = _memory_format_args(
            "float", args, kwargs, default=None, allow_none=True)
        return Tensor.to(self, dtype=float32, memory_format=format)

    def double(self, *args, **kwargs):
        """Convert storage through the existing native float64 path."""
        format = _memory_format_args(
            "double", args, kwargs, default=None, allow_none=True)
        return Tensor.to(self, dtype=float64, memory_format=format)

    def chalf(self, *args, **kwargs):
        """Convert storage through the existing native complex32 path."""
        format = _memory_format_args(
            "chalf", args, kwargs, default=None, allow_none=True)
        return Tensor.to(self, dtype=complex32, memory_format=format)

    def cfloat(self, *args, **kwargs):
        """Convert storage through the existing native complex64 path."""
        format = _memory_format_args(
            "cfloat", args, kwargs, default=None, allow_none=True)
        return Tensor.to(self, dtype=complex64, memory_format=format)

    def cdouble(self, *args, **kwargs):
        """Convert storage through the existing native complex128 path."""
        format = _memory_format_args(
            "cdouble", args, kwargs, default=None, allow_none=True)
        return Tensor.to(self, dtype=complex128, memory_format=format)

    def clone(self, *args, **kwargs):
        """Copy in HIA, optionally choosing the destination memory format."""
        if not args and not kwargs:
            with self._session._gate:
                metadata = self.metadata()
                if (len(metadata.shape) <= 4
                        and metadata.dtype in (float32, float64, float16, bfloat16, int64, bool_dtype)
                        and (metadata.dtype is not float64 or not metadata.requires_grad)):
                    return self._memory_format_copy(143, preserve_format, metadata)
                return self._session._wrap(self._session.native.command(18, self._session._handle(self)))
        format = _memory_format_args(
            "clone", args, kwargs, default=preserve_format, allow_none=True)
        with self._session._gate:
            metadata = self._memory_format_metadata(allow_low_precision=True)
            return self._memory_format_copy(143, format, metadata)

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
            if self._graph_variable_finalizer is not None:
                self._graph_variable_finalizer.detach()
                self._graph_variable_finalizer = None

    def __len__(self):
        shape = self.shape
        if not shape:
            raise TypeError("len() of a 0-d tensor")
        return shape[0]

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
                try:
                    with self._session.native._lock:
                        NativeSession._abort(self._session.native)
                finally:
                    self._session._clear_native_graph_owners()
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

    def softmax(self, dim, dtype=None):
        """Apply native softmax along an explicit dimension."""
        from ._functional import softmax
        return softmax(self, dim, dtype=dtype)

    def log_softmax(self, dim, dtype=None):
        """Apply native log-softmax along an explicit dimension."""
        from ._functional import log_softmax
        return log_softmax(self, dim, dtype=dtype)

    def copy_(self, src, non_blocking=False):
        """Copy admitted CPU real Tensor values through the native copy command."""
        non_blocking = _flag(non_blocking, "non_blocking")
        if not isinstance(src, Tensor):
            raise TypeError("copy_(): argument 'other' (position 1) must be Tensor, not " + type(src).__name__)
        with self._session._gate:
            handle = self._session._handle(self)
            source = self._session._handle(src)
            try:
                row = self._session.native.command(3, 60138, handle, source, non_blocking)
            except NativeError as error:
                messages = {
                    64110: "a leaf Variable that requires grad is being used in an in-place operation.",
                    64111: "a view of a leaf Variable that requires grad is being used in an in-place operation.",
                    64112: ("A view was created in no_grad mode and is being modified inplace with grad mode enabled. "
                            "Given that this use case is ambiguous and error-prone, it is forbidden. "
                            "You can clarify your code by moving both the view and the inplace either both inside "
                            "the no_grad block (if you don't want the inplace to be tracked) or both outside "
                            "(if you want the inplace to be tracked)."),
                    64114: ("unsupported operation: more than one element of the written-to tensor refers to a single memory location. "
                            "Please clone() the tensor before performing the operation."),
                    64139: ("unsupported operation: some elements of the input tensor and the written-to tensor refer to a single memory location. "
                            "Please clone() the tensor before performing the operation."),
                }
                if error.status in messages:
                    raise RuntimeError(messages[error.status]) from None
                if error.status == 2:
                    a, b = self.shape, src.shape
                    rank = max(len(a), len(b))
                    left, right = (1,) * (rank - len(a)) + a, (1,) * (rank - len(b)) + b
                    for axis in range(rank - 1, -1, -1):
                        if left[axis] != right[axis] and left[axis] != 1 and right[axis] != 1:
                            raise RuntimeError(
                                f"The size of tensor a ({left[axis]}) must match the size of tensor b ({right[axis]}) "
                                f"at non-singleton dimension {axis}") from None
                    broadcast = [right[i] if left[i] == 1 else left[i] for i in range(rank)]
                    raise RuntimeError(f"output with shape {list(a)} doesn't match the broadcast shape {broadcast}") from None
                if error.status == 4:
                    raise NotImplementedError(
                        "native copy_ currently admits equal float32/float64 dtypes, no differentiable copy graph, "
                        "and bounded exact checks for irregular overlapping storage layouts") from None
                raise
            if row.value != handle or row.payload:
                raise ProtocolError("native copy_ changed the destination handle or returned an unexpected payload")
            return self



def tensor(data, *, session, **options):
    """Create a Tensor in an explicit owned session."""
    if not isinstance(session, TensorSession):
        raise TypeError("session must be a TensorSession")
    return session.tensor(data, **options)


class MishBackward0(_NativeGradNode):
    __slots__ = ()


_GRAD_NODE_TYPES[28] = MishBackward0


class SiluBackward0(_NativeGradNode):
    __slots__ = ()


_GRAD_NODE_TYPES[31] = SiluBackward0


class HardtanhBackward0(_NativeGradNode):
    __slots__ = ()


_GRAD_NODE_TYPES[27] = HardtanhBackward0



class LeakyReluBackward0(_NativeGradNode):
    __slots__ = ()


class ThresholdBackward0(_NativeGradNode):
    __slots__ = ()


_GRAD_NODE_TYPES[29] = LeakyReluBackward0
_GRAD_NODE_TYPES[30] = ThresholdBackward0


class SoftplusBackward0(_NativeGradNode):
    __slots__ = ()


_GRAD_NODE_TYPES[32] = SoftplusBackward0


class EluBackward0(_NativeGradNode):
    __slots__ = ()


_GRAD_NODE_TYPES[33] = EluBackward0

class CeluBackward0(_NativeGradNode):
    __slots__ = ()


_GRAD_NODE_TYPES[34] = CeluBackward0


class HardshrinkBackward0(_NativeGradNode):
    __slots__ = ()


_GRAD_NODE_TYPES[36] = HardshrinkBackward0

class SoftshrinkBackward0(_NativeGradNode):
    __slots__ = ()


_GRAD_NODE_TYPES[37] = SoftshrinkBackward0


class PreluKernelBackward0(_NativeGradNode):
    __slots__ = ()


_GRAD_NODE_TYPES[38] = PreluKernelBackward0

class ConvolutionBackward0(_NativeGradNode):
    __slots__ = ()

_GRAD_NODE_TYPES[39] = ConvolutionBackward0

class SqueezeBackward1(_NativeGradNode):
    __slots__ = ()

_GRAD_NODE_TYPES[40] = SqueezeBackward1


class NllLossBackward0(_NativeGradNode):
    __slots__ = ()


class NllLoss2DBackward0(_NativeGradNode):
    __slots__ = ()


class ViewBackward0(_NativeGradNode):
    __slots__ = ()


_GRAD_NODE_TYPES[41] = NllLossBackward0
_GRAD_NODE_TYPES[42] = NllLoss2DBackward0
_GRAD_NODE_TYPES[43] = ViewBackward0


class DivBackward1(_NativeGradNode):
    __slots__ = ()


_GRAD_NODE_TYPES[45] = DivBackward1


uint8 = DType.uint8


class Generator:
    """Own one native CPU random-number generator in an explicit session."""

    def __init__(self, device="cpu", *, session=None):
        if not isinstance(device, str):
            raise TypeError("Generator(): device must be a CPU device string")
        if device not in ("cpu", "cpu:0"):
            raise RuntimeError("this native session exposes CPU generators")
        if not isinstance(session, TensorSession):
            raise TypeError("Generator requires an explicit TensorSession")
        with session._gate:
            row = session.native.command(60, 67280421310721)
            if row.payload:
                raise ProtocolError("native generator creation returned a payload")
            self._adopt(session, row.value)

    def _adopt(self, session, handle):
        if not 0 < handle < 1 << 64 or not handle >> 32 or (handle >> 24) & 255 != 7:
            raise ProtocolError("native operation did not return an owned generator")
        if not hasattr(session, "_rng_generators"):
            session._rng_generators = {}
        if handle in session._rng_generators:
            raise ProtocolError("native generator handle is already owned")
        self._session = session
        self._handle = handle
        self._released = False
        session._rng_generators[handle] = self

    @classmethod
    def _from_handle(cls, session, handle):
        result = cls.__new__(cls)
        result._adopt(session, handle)
        return result

    def _checked_handle(self):
        if self._released or self._session.closed:
            raise ProtocolError("Generator or its native session has been released")
        return self._handle

    @property
    def device(self):
        return "cpu"

    def manual_seed(self, seed):
        import operator
        try:
            value = operator.index(seed)
        except TypeError:
            raise RuntimeError("manual_seed expected a long, but got " + type(seed).__name__) from None
        if not -(1 << 63) <= value < 1 << 64:
            raise ValueError("Overflow when unpacking long long")
        with self._session._gate:
            row = self._session.native.command(61, self._checked_handle(), value & ((1 << 64) - 1))
            if row.value != 1 or row.payload:
                raise ProtocolError("native generator reseed did not succeed")
        return self

    def initial_seed(self):
        with self._session._gate:
            row = self._session.native.command(62, self._checked_handle())
            if row.payload or not 0 <= row.value < 1 << 64:
                raise ProtocolError("invalid native initial seed")
            return row.value

    def get_state(self):
        with self._session._gate:
            row = self._session.native.command(63, self._checked_handle())
            if row.value != 5056 or len(row.payload) != 5056:
                raise ProtocolError("invalid native CPU generator state extent")
            return self._session.from_bytes(row.payload, (5056,), dtype=uint8)

    def set_state(self, new_state):
        if not isinstance(new_state, Tensor):
            raise TypeError("expected a Tensor for RNG state")
        with new_state._session._gate:
            metadata = new_state.metadata()
            if metadata.dtype is not uint8:
                raise TypeError("RNG state must be a torch.ByteTensor")
            extent = math.prod(metadata.shape)
            expected = 1
            for size, stride in zip(reversed(metadata.shape), reversed(metadata.strides)):
                if extent and size != 1 and stride != expected:
                    raise RuntimeError("RNG state must be contiguous")
                expected *= size
            if extent != 5056:
                raise RuntimeError("Expected a CPUGeneratorImplState of size 5056 but found the input RNG state size to be " + str(extent))
            raw = new_state.to_bytes()
        if len(raw) != 5056:
            raise ProtocolError("native ByteTensor RNG state has an invalid extent")
        with self._session._gate:
            try:
                row = self._session.native.command(64, self._checked_handle(), Payload(raw), len(raw))
            except NativeError as error:
                if error.status != 7:
                    raise
                translated = RuntimeError("Invalid mt19937 state")
                translated.status = error.status
                raise translated from error
            if row.value != 1 or row.payload:
                raise ProtocolError("native generator state restore did not succeed")
        return self

    def clone_state(self):
        with self._session._gate:
            row = self._session.native.command(65, self._checked_handle())
            if row.payload:
                raise ProtocolError("native generator clone returned a payload")
            return type(self)._from_handle(self._session, row.value)

    def release(self):
        with self._session._gate:
            handle = self._checked_handle()
            row = self._session.native.command(66, handle)
            if row.value != 1 or row.payload:
                raise ProtocolError("native generator release did not succeed")
            self._released = True
            del self._session._rng_generators[handle]
            if getattr(self._session, "_default_generator_object", None) is self:
                del self._session._default_generator_object
            if getattr(self._session, "_nn_default_generator", None) == handle:
                del self._session._nn_default_generator


def _default_generator(session):
    if not isinstance(session, TensorSession):
        raise TypeError("RNG operations require an explicit TensorSession")
    with session._gate:
        existing = getattr(session, "_default_generator_object", None)
        if existing is not None:
            existing._checked_handle()
            return existing
        from .nn import _linear_native_generator
        handle = _linear_native_generator(session)
        found = getattr(session, "_rng_generators", {}).get(handle)
        result = found if found is not None else Generator._from_handle(session, handle)
        session._default_generator_object = result
        return result


def manual_seed(seed, *, session=None):
    return _default_generator(session).manual_seed(int(seed))


def initial_seed(*, session=None):
    return _default_generator(session).initial_seed()


def get_rng_state(*, session=None):
    return _default_generator(session).get_state()


def set_rng_state(new_state, *, session=None):
    _default_generator(session).set_state(new_state)


class AvgPool2DBackward0(_NativeGradNode):
    __slots__ = ()


_GRAD_NODE_TYPES[44] = AvgPool2DBackward0


class MaxPool2DWithIndicesBackward0(_NativeGradNode):
    __slots__ = ()


_GRAD_NODE_TYPES[46] = MaxPool2DWithIndicesBackward0
