"""Softmax-family dispatch to the native HIA forward and backward kernels."""

import warnings

from ._native import ProtocolError, reference
from ._tensor import DType, Tensor, _axis, _integer, float32


def _native_softmax(input, dim, dtype, *, operation, negate=False):
    if not isinstance(input, Tensor):
        raise TypeError("softmax input must be a heptatorch.Tensor")
    if dtype is not None and not isinstance(dtype, DType):
        raise TypeError("softmax dtype must be a heptatorch dtype")
    dim = _integer(dim, "dim")
    session = input._session
    with session._gate:
        handle = session._handle(input)
        metadata = input.metadata()
        if dtype is not None and dtype is not metadata.dtype:
            raise NotImplementedError("softmax dtype conversion requires a native cast path")
        if metadata.dtype is not float32:
            raise NotImplementedError("native softmax currently supports float32 input")
        if len(metadata.shape) > 4:
            raise NotImplementedError("native softmax currently supports ranks zero through four")
        axis = _axis(dim, len(metadata.shape), scalar=True)
        if not negate:
            return session._wrap(session.native.command(21, operation, handle, axis))
        # Capture the negation graph and drop its public handle atomically.
        # A refusal rolls back the complete frame, including the temporary.
        rows = session.native.request([
            (3, 6, handle),
            (21, operation, reference(1), axis),
            (41, reference(1)),
        ])
        if rows[2].value != 1 or rows[2].payload:
            raise ProtocolError("softmin did not release its native temporary")
        return session._wrap(rows[1])


def _implicit_dim(input, dim, operation, stacklevel):
    if dim is not None:
        return dim
    if not isinstance(input, Tensor):
        raise TypeError(operation + "(): input must be a heptatorch.Tensor")
    rank = input.dim()
    # Warning handlers may call the session. Deliver outside its gate and
    # revalidate the Tensor before dispatching the operation.
    warnings.warn(
        "Implicit dimension choice for " + operation + " has been deprecated. "
        "Change the call to include dim=X as an argument.",
        UserWarning, stacklevel=stacklevel,
    )
    return 0 if rank in (0, 1, 3) else 1


def softmax(input, dim=None, _stacklevel=3, dtype=None):
    """Apply native float32 softmax along dim and retain its native graph."""
    dim = _implicit_dim(input, dim, "softmax", _stacklevel)
    return _native_softmax(input, dim, dtype, operation=20)


def log_softmax(input, dim=None, _stacklevel=3, dtype=None):
    """Apply the stable native float32 log-softmax kernel along dim."""
    dim = _implicit_dim(input, dim, "log_softmax", _stacklevel)
    return _native_softmax(input, dim, dtype, operation=21)


def softmin(input, dim=None, _stacklevel=3, dtype=None):
    """Apply native negation and softmax in one atomic frame."""
    dim = _implicit_dim(input, dim, "softmin", _stacklevel)
    return _native_softmax(input, dim, dtype, operation=20, negate=True)
