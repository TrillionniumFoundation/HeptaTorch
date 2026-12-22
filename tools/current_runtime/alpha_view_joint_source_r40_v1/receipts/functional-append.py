

def _normalization_f32(input, dim, dtype, operation, name):
    from ._tensor import float32, _integer
    from ._grad_mode import is_grad_enabled

    tensor = _input(input, name)
    if dim is None:
        raise NotImplementedError("native normalization requires an explicit dimension")
    dimension = _integer(dim, "dim")
    if dtype is not None and dtype is not float32:
        raise NotImplementedError("native normalization currently supports float32 output")
    session = tensor._session
    with session._gate:
        handle = session._handle(tensor)
        metadata = tensor.metadata()
        if tensor._rankn or metadata.dtype is not float32 or len(metadata.shape) > 4:
            raise NotImplementedError("native normalization currently supports float32 rank 0..4")
        if operation == 65563:
            return session._wrap(session.native.command(
                140, handle, dimension, int(is_grad_enabled())))
        return session._wrap(session.native.command(
            21, operation, handle, dimension))


def softmax(input, dim=None, _stacklevel=3, dtype=None):
    """Normalize an F32 tensor along an explicit axis in the native runtime."""
    return _normalization_f32(input, dim, dtype, 20, "softmax")


def log_softmax(input, dim=None, _stacklevel=3, dtype=None):
    """Apply native F32 log-softmax along an explicit axis."""
    return _normalization_f32(input, dim, dtype, 21, "log_softmax")


def softmin(input, dim=None, _stacklevel=3, dtype=None):
    """Apply native F32 softmin with native graph and gradient-mode ownership."""
    return _normalization_f32(input, dim, dtype, 65563, "softmin")
