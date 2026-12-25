"""Default two-operand functions executed by the owned HIA runtime."""
import numbers
import operator
import struct
from ._tensor import Tensor, float32, float64, int64, bool_dtype, complex64, complex128


def _operands(input, other, operation):
    if not isinstance(input, Tensor):
        raise TypeError(operation + "(): input must be a Tensor")
    if not isinstance(other, (Tensor, numbers.Complex)):
        raise TypeError(operation + "(): other must be a Tensor or numeric scalar")
    return input, other


def _alpha_binary(input, other, alpha, operation):
    name = "add" if operation == 1 else "sub"
    if not isinstance(alpha, numbers.Complex):
        raise TypeError(name + "(): argument 'alpha' must be Number, not " + type(alpha).__name__)
    with input._session._gate:
        input._session._handle(input)
        if isinstance(other, Tensor):
            input._session._handle(other)
        meta = input.metadata()
        other_meta = other.metadata() if isinstance(other, Tensor) else None
        if type(alpha) is int and alpha == 1 and meta.dtype not in (float32, float64):
            return input + other if operation == 1 else input - other
        if isinstance(alpha, bool):
            if meta.dtype is bool_dtype:
                raise NotImplementedError("Boolean alpha is not exposed")
            raise RuntimeError("Boolean alpha only supported for Boolean results.")
        if not isinstance(alpha, numbers.Real):
            if meta.dtype in (complex64, complex128) or (
                    other_meta is not None and other_meta.dtype in (complex64, complex128)) or (
                    not isinstance(other, Tensor) and not isinstance(other, numbers.Real)):
                raise NotImplementedError("complex alpha is not exposed")
            raise RuntimeError("For non-complex input tensors, argument alpha must not be a complex number.")
        if len(meta.shape) > 4 or (other_meta is not None and len(other_meta.shape) > 4):
            raise NotImplementedError("nondefault alpha requires rank-0..4 operands")
        if meta.dtype in (float32, float64):
            if other_meta is not None:
                if other_meta.dtype is not meta.dtype:
                    raise NotImplementedError("real floating alpha requires matching real floating dtypes")
            elif isinstance(other, bool) or not isinstance(other, numbers.Real):
                raise NotImplementedError("real floating alpha requires a non-Boolean real scalar")
            if isinstance(alpha, numbers.Integral):
                alpha = operator.index(alpha)
                if alpha < -(1 << 63):
                    raise OverflowError("can't convert negative int to unsigned")
                if alpha >= (1 << 64):
                    raise OverflowError("int too big to convert")
            try:
                alpha_bytes = struct.pack("<f" if meta.dtype is float32 else "<d", float(alpha))
            except OverflowError:
                if meta.dtype is float32:
                    raise RuntimeError("value cannot be converted to type float without overflow") from None
                raise OverflowError("int too big to convert") from None
            alpha_word = int.from_bytes(alpha_bytes, "little")
            temporary = None
            try:
                if other_meta is None:
                    temporary = input._session.tensor(other, dtype=meta.dtype)
                    other = temporary
                row = input._session.native.command(
                    60134, operation, input._handle, other._handle, alpha_word)
                return input._session._wrap(row)
            finally:
                if temporary is not None:
                    temporary.release()
        if meta.dtype is not int64:
            raise NotImplementedError("nondefault alpha requires real floating or int64 input")
        if other_meta is not None:
            if other_meta.dtype is not int64 or meta.requires_grad or other_meta.requires_grad:
                raise NotImplementedError("integer alpha requires untracked int64 operands")
        elif isinstance(other, bool) or not isinstance(other, numbers.Integral):
            raise NotImplementedError("integer alpha requires an int64 Tensor or integer scalar")
        if not isinstance(alpha, numbers.Integral):
            raise RuntimeError("For integral input tensors, argument alpha must not be a floating point number.")
        alpha = operator.index(alpha)
        if not -(1 << 63) <= alpha < (1 << 63):
            raise OverflowError("alpha is outside the signed int64 range")
        if other_meta is None:
            other = operator.index(other)
            if not -(1 << 63) <= other < (1 << 63):
                raise OverflowError("other is outside the signed int64 range")
        temporary = scaled = None
        try:
            if other_meta is None:
                temporary = input._session.tensor(other, dtype=int64)
                other = temporary
            scaled = other * alpha
            return input + scaled if operation == 1 else input - scaled
        finally:
            try:
                if scaled is not None:
                    scaled.release()
            finally:
                if temporary is not None:
                    temporary.release()


def _alpha_options(args, kwargs, name, *, method):
    positional = 1 if method else 2
    if args:
        actual = positional + len(args)
        expected_word = "argument" if positional == 1 else "arguments"
        raise TypeError(name + "() takes " + str(positional) + " positional "
                        + expected_word + " but " + str(actual) + " were given")
    if set(kwargs) - {"alpha"}:
        names = ", ".join(reversed(kwargs))
        raise TypeError(name + "() received an invalid combination of arguments - got "
                        "unrecognized keyword arguments: " + names)
    return kwargs.get("alpha", 1)


def _alpha_method(input, other, args, kwargs, operation):
    name = "add" if operation == 1 else "sub"
    alpha = _alpha_options(args, kwargs, name, method=True)
    input, other = _operands(input, other, name)
    return _alpha_binary(input, other, alpha, operation)


def add(input, other, *args, **kwargs):
    """Add a Tensor and a Tensor or numeric scalar in the native runtime."""
    alpha = _alpha_options(args, kwargs, "add", method=False)
    input, other = _operands(input, other, "add")
    return _alpha_binary(input, other, alpha, 1)


def sub(input, other, *args, **kwargs):
    """Subtract a Tensor or numeric scalar in the native runtime."""
    alpha = _alpha_options(args, kwargs, "sub", method=False)
    input, other = _operands(input, other, "sub")
    return _alpha_binary(input, other, alpha, 2)


def mul(input, other):
    """Multiply a Tensor and a Tensor or numeric scalar in the native runtime."""
    input, other = _operands(input, other, "mul")
    return input * other


def div(input, other):
    """Divide a Tensor by a Tensor or numeric scalar in the native runtime."""
    input, other = _operands(input, other, "div")
    return input / other


def _i64_operands(input, other, operation):
    if not isinstance(input, Tensor):
        raise TypeError(operation + "(): input must be a Tensor")
    if not isinstance(other, Tensor):
        raise TypeError(operation + "(): other must be a Tensor")
    return input, other


def bitwise_and(input, other):
    """Return the native untracked int64 Tensor/Tensor bitwise_and result."""
    input, other = _i64_operands(input, other, "bitwise_and")
    return input._i64_binary(158, 1, other)


def bitwise_or(input, other):
    """Return the native untracked int64 Tensor/Tensor bitwise_or result."""
    input, other = _i64_operands(input, other, "bitwise_or")
    return input._i64_binary(158, 2, other)


def bitwise_xor(input, other):
    """Return the native untracked int64 Tensor/Tensor bitwise_xor result."""
    input, other = _i64_operands(input, other, "bitwise_xor")
    return input._i64_binary(158, 3, other)


def bitwise_left_shift(input, other):
    """Return the native untracked int64 Tensor/Tensor bitwise_left_shift result."""
    input, other = _i64_operands(input, other, "bitwise_left_shift")
    return input._i64_binary(158, 4, other)


def bitwise_right_shift(input, other):
    """Return the native untracked int64 Tensor/Tensor bitwise_right_shift result."""
    input, other = _i64_operands(input, other, "bitwise_right_shift")
    return input._i64_binary(158, 5, other)


def floor_divide(input, other):
    """Return the native untracked int64 Tensor/Tensor floor_divide result."""
    input, other = _i64_operands(input, other, "floor_divide")
    return input._i64_binary(150, 4, other)


def remainder(input, other):
    """Return the native untracked int64 Tensor/Tensor remainder result."""
    input, other = _i64_operands(input, other, "remainder")
    return input._i64_binary(150, 5, other)


def fmod(input, other):
    """Return the native untracked int64 Tensor/Tensor fmod result."""
    input, other = _i64_operands(input, other, "fmod")
    return input._i64_binary(150, 6, other)


def pow(input, exponent):
    """Return native untracked int64 Tensor/Tensor powers; scalar overloads are not exposed."""
    input, exponent = _i64_operands(input, exponent, "pow")
    return input._i64_binary(150, 8, exponent)


def heaviside(input, values):
    """Return native Heaviside for untracked int64 Tensor operands.

    Both operands must belong to one TensorSession. Broadcasting is performed
    by HIA. Scalar operands, other dtypes, out= and in-place use are not exposed.
    """
    if not isinstance(input, Tensor):
        raise TypeError("heaviside(): input must be a Tensor")
    if not isinstance(values, Tensor):
        raise TypeError("heaviside(): values must be a Tensor")
    return input._i64_binary(150, 7, values)


def eq(input, other):
    """Compare untracked int64 Tensor operands and return the native Bool Tensor."""
    input, other = _i64_operands(input, other, "eq")
    return input._i64_binary(153, 1, other)


def ne(input, other):
    """Compare untracked int64 Tensor operands and return the native Bool Tensor."""
    input, other = _i64_operands(input, other, "ne")
    return input._i64_binary(153, 2, other)


def lt(input, other):
    """Compare untracked int64 Tensor operands and return the native Bool Tensor."""
    input, other = _i64_operands(input, other, "lt")
    return input._i64_binary(153, 3, other)


def le(input, other):
    """Compare untracked int64 Tensor operands and return the native Bool Tensor."""
    input, other = _i64_operands(input, other, "le")
    return input._i64_binary(153, 4, other)


def gt(input, other):
    """Compare untracked int64 Tensor operands and return the native Bool Tensor."""
    input, other = _i64_operands(input, other, "gt")
    return input._i64_binary(153, 5, other)


def ge(input, other):
    """Compare untracked int64 Tensor operands and return the native Bool Tensor."""
    input, other = _i64_operands(input, other, "ge")
    return input._i64_binary(153, 6, other)
