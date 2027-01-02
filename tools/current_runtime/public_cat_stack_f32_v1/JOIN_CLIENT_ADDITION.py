

def _join_tensors(tensors, dim, out, operation):
    """Join ordinary F32 tensors using the original native join command."""
    from ._native import Payload
    from ._tensor import _integer, float32
    import struct

    if not isinstance(tensors, (tuple, list)):
        raise TypeError(operation + "(): tensors must be a tuple or list of Tensors")
    tensors = tuple(tensors)
    if not tensors:
        raise RuntimeError(operation + "(): expected a non-empty list of Tensors")
    for index, tensor in enumerate(tensors):
        if not isinstance(tensor, Tensor):
            raise TypeError("expected Tensor as element " + str(index) + " in argument 0")
    if out is not None:
        raise NotImplementedError("native " + operation + " out= is not implemented")
    dimension = _integer(dim, "dim")
    session = tensors[0]._session
    with session._gate:
        handles = [session._handle(tensor) for tensor in tensors]
        metadata = [tensor.metadata() for tensor in tensors]
        if any(meta.dtype is not float32 for meta in metadata):
            raise NotImplementedError("native " + operation + " currently supports float32 inputs")
        max_rank = 3 if operation == "stack" else 4
        if any(len(meta.shape) > max_rank for meta in metadata):
            raise NotImplementedError("native " + operation + " currently supports output rank at most four")
        payload = struct.pack("<" + "Q" * (len(handles) + 1), len(handles), *handles)
        opcode = 35 if operation == "stack" else 34
        return session._wrap(session.native.command(opcode, dimension, Payload(payload)))


def cat(tensors, dim=0, *, out=None):
    """Concatenate F32 tensors through the native HIA join and backward path."""
    return _join_tensors(tensors, dim, out, "cat")


def stack(tensors, dim=0, *, out=None):
    """Insert an axis and stack F32 tensors using the native HIA join."""
    return _join_tensors(tensors, dim, out, "stack")


def concat(tensors, dim=0, *, out=None):
    """Alias of cat."""
    return cat(tensors, dim, out=out)


def concatenate(tensors, dim=0, *, out=None):
    """Alias of cat."""
    return cat(tensors, dim, out=out)
