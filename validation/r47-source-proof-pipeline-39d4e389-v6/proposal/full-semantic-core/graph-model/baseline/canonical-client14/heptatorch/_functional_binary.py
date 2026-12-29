"""Default two-operand functions executed by the owned HIA runtime."""
import numbers
import operator
from ._tensor import Tensor, float32, float64, int64, bool_dtype, complex64, complex128


def _operands(input, other, operation):
    if not isinstance(input, Tensor):
        raise TypeError(operation + "(): input must be a Tensor")
    if not isinstance(other, (Tensor, numbers.Complex)):
        raise TypeError(operation + "(): other must be a Tensor or numeric scalar")
    return input, other


def _alpha_binary(input, other, alpha, operation):
    if not isinstance(alpha, numbers.Complex):
        raise TypeError("alpha must be a numeric scalar")
    if type(alpha) is int and alpha == 1:
        return input + other if operation == 1 else input - other
    with input._session._gate:
        input._session._handle(input)
        if isinstance(other, Tensor):
            input._session._handle(other)
        meta = input.metadata()
        other_meta = other.metadata() if isinstance(other, Tensor) else None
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
        if meta.dtype is not int64 and (len(meta.shape) > 4 or (
                other_meta is not None and len(other_meta.shape) > 4)):
            raise NotImplementedError("nondefault alpha requires rank-0..4 operands")
        if meta.dtype in (float32, float64):
            if other_meta is not None:
                if other_meta.dtype is not meta.dtype:
                    raise NotImplementedError("unit alpha requires matching real floating dtypes")
            elif isinstance(other, bool) or not isinstance(other, numbers.Real):
                raise NotImplementedError("unit alpha requires a non-Boolean real scalar")
            if alpha not in (-1, 1):
                raise NotImplementedError("real floating alpha currently supports only +1 and -1")
            add = (operation == 1) == (alpha == 1)
            return input + other if add else input - other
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


def add(input, other, *, alpha=1):
    """Add a Tensor and a Tensor or numeric scalar in the native runtime."""
    input, other = _operands(input, other, "add")
    return _alpha_binary(input, other, alpha, 1)


def sub(input, other, *, alpha=1):
    """Subtract a Tensor or numeric scalar in the native runtime."""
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
