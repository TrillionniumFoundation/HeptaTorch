"""Top-level Tensor operations using the existing native method domains."""
from ._tensor import Tensor

__all__ = ["neg", "relu", "sqrt", "exp", "log", "sigmoid", "tanh", "clone", "matmul", "abs", "absolute", "square", "reciprocal", "numel", "is_floating_point", "is_complex", "is_nonzero"]


def _tensor(input, name="input"):
    if not isinstance(input, Tensor):
        raise TypeError(f"{name} must be a HeptaTorch Tensor")
    return input


def neg(input):
    """Return the native elementwise negative."""
    return -_tensor(input)


def relu(input):
    """Return the native elementwise ReLU."""
    return _tensor(input).relu()


def sqrt(input):
    """Return the native elementwise square root."""
    return _tensor(input).sqrt()


def exp(input):
    """Return the native elementwise exponential."""
    return _tensor(input).exp()


def log(input):
    """Return the native elementwise natural logarithm."""
    return _tensor(input).log()


def sigmoid(input):
    """Return the native elementwise logistic sigmoid."""
    return _tensor(input).sigmoid()


def tanh(input):
    """Return the native elementwise hyperbolic tangent."""
    return _tensor(input).tanh()


def clone(input, *args, **kwargs):
    """Copy using the native Tensor.clone layout behavior."""
    return _tensor(input).clone(*args, **kwargs)


def matmul(input, other):
    """Multiply using the existing native matrix-product method."""
    return _tensor(input) @ _tensor(other, "other")


def abs(input):
    """Return the native elementwise absolute value."""
    return _tensor(input).abs()


def absolute(input):
    """Alias of the native absolute-value operation."""
    return _tensor(input).absolute()


def square(input):
    """Return the native elementwise square."""
    return _tensor(input).square()


def reciprocal(input):
    """Return the native elementwise reciprocal."""
    return _tensor(input).reciprocal()


def numel(input):
    """Return the native logical element count."""
    return _tensor(input).numel()


def is_floating_point(input):
    """Query the native floating-point dtype category."""
    return _tensor(input).is_floating_point()


def is_complex(input):
    """Query the native complex dtype category."""
    return _tensor(input).is_complex()



def is_nonzero(input):
    """Return the native truth value of a single Tensor element."""
    return _tensor(input).is_nonzero()


def logical_not(input, *, out=None):
    """Return the native elementwise Boolean inverse."""
    input = _tensor(input)
    if out is not None:
        raise NotImplementedError(
            "logical_not out= requires a native output-storage operation")
    return input.logical_not()

__all__ += ["logical_not"]
