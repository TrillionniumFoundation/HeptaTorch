"""Default two-operand functions executed by the owned HIA runtime."""
import numbers
from ._tensor import Tensor


def _operands(input, other, operation):
    if not isinstance(input, Tensor):
        raise TypeError(operation + "(): input must be a Tensor")
    if not isinstance(other, (Tensor, numbers.Complex)):
        raise TypeError(operation + "(): other must be a Tensor or numeric scalar")
    return input, other


def add(input, other):
    """Add a Tensor and a Tensor or numeric scalar in the native runtime."""
    input, other = _operands(input, other, "add")
    return input + other


def sub(input, other):
    """Subtract a Tensor or numeric scalar in the native runtime."""
    input, other = _operands(input, other, "sub")
    return input - other


def mul(input, other):
    """Multiply a Tensor and a Tensor or numeric scalar in the native runtime."""
    input, other = _operands(input, other, "mul")
    return input * other


def div(input, other):
    """Divide a Tensor by a Tensor or numeric scalar in the native runtime."""
    input, other = _operands(input, other, "div")
    return input / other
