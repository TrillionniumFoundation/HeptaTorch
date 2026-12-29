"""Native storage-view functions for selecting and splitting dimensions."""
from ._tensor import Tensor


def _input(value, operation):
    if not isinstance(value, Tensor):
        raise TypeError(operation + "(): input must be a heptatorch.Tensor")
    return value


def select(input, dim, index):
    """Select an index and remove its dimension using a native view."""
    return _input(input, "select").select(dim, index)


def narrow(input, dim, start, length):
    """Select a dimension interval while sharing native storage."""
    return _input(input, "narrow").narrow(dim, start, length)


def unbind(input, dim=0):
    """Return a tuple of native views along a dimension."""
    return _input(input, "unbind").unbind(dim)
