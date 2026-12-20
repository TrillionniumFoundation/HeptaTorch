"""Functional shape operations backed by the owned HIA Tensor session."""
from ._tensor import Tensor


_UNSPECIFIED = object()


def _input(value, operation):
    if not isinstance(value, Tensor):
        raise TypeError(operation + "(): input must be a heptatorch.Tensor")
    return value


def _dimensions(value, name):
    if not isinstance(value, (tuple, list)):
        raise TypeError(name + " must be a tuple or list of integers")
    return value


def as_strided(input, size, stride, storage_offset=None):
    """Return a native storage view with explicit shape, strides and offset."""
    return _input(input, "as_strided").as_strided(
        _dimensions(size, "size"), _dimensions(stride, "stride"), storage_offset)


def flatten(input, start_dim=0, end_dim=-1):
    """Collapse dimensions through the native reshape alias or copy path."""
    return _input(input, "flatten").flatten(start_dim, end_dim)


def permute(input, dims):
    """Return a native storage view with the requested dimension order."""
    return _input(input, "permute").permute(_dimensions(dims, "dims"))


def reshape(input, shape):
    """Infer the requested shape and use the native alias or copy path."""
    return _input(input, "reshape").reshape(_dimensions(shape, "shape"))


def squeeze(input, dim=_UNSPECIFIED):
    """Remove singleton dimensions through the native view commands."""
    tensor = _input(input, "squeeze")
    if dim is _UNSPECIFIED:
        return tensor.squeeze()
    if dim is None:
        raise TypeError("squeeze(): dim must be an integer or tuple of integers")
    return tensor.squeeze(dim)


def t(input):
    """Transpose a matrix or return the native scalar or vector view."""
    return _input(input, "t").t()


def transpose(input, dim0, dim1):
    """Return a native view with two dimensions exchanged."""
    return _input(input, "transpose").transpose(dim0, dim1)


def unsqueeze(input, dim):
    """Insert a singleton dimension through the native view commands."""
    return _input(input, "unsqueeze").unsqueeze(dim)
