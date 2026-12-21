"""Functional tensor operations backed by the owned HIA Tensor session."""
from ._tensor import Tensor, _REDUCTION_UNSPECIFIED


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


def sum(input, dim=_REDUCTION_UNSPECIFIED, keepdim=_REDUCTION_UNSPECIFIED):
    """Reduce values with the native Tensor sum command."""
    return _input(input, "sum").sum(dim, keepdim)


def mean(input, dim=_REDUCTION_UNSPECIFIED, keepdim=_REDUCTION_UNSPECIFIED):
    """Reduce values with the native Tensor mean command."""
    return _input(input, "mean").mean(dim, keepdim)


def cumsum(input, dim):
    """Compute an inclusive sum along a dimension in the native runtime."""
    return _input(input, "cumsum").cumsum(dim)


def cumprod(input, dim):
    """Compute an inclusive product along a dimension in the native runtime."""
    return _input(input, "cumprod").cumprod(dim)


def detach(input):
    """Return a native storage alias without an autograd relationship."""
    return _input(input, "detach").detach()


def numel(input):
    """Read the logical element count from native Tensor metadata."""
    return _input(input, "numel").numel()


def linear(input, weight, bias=None):
    """Execute the existing native affine linear command in the input session."""
    tensor = _input(input, "linear")
    _input(weight, "linear weight")
    if bias is not None:
        _input(bias, "linear bias")
    return tensor._session.linear(tensor, weight, bias)


def movedim(input, source, destination):
    """Move dimensions while preserving their native storage alias."""
    return _input(input, "movedim").movedim(source, destination)


def moveaxis(input, source, destination):
    """Alias for movedim."""
    return _input(input, "moveaxis").moveaxis(source, destination)


def swapdims(input, dim0, dim1):
    """Exchange dimensions through the native transpose operation."""
    return _input(input, "swapdims").swapdims(dim0, dim1)


def swapaxes(input, axis0, axis1):
    """Alias for swapdims."""
    return _input(input, "swapaxes").swapaxes(axis0, axis1)
