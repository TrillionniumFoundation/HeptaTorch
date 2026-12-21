"""Explicit no-grad state loading primitive for a native TensorSession.

This is a thin adapter for the pinned main Tensor interface. It does not register
Module methods or implement general Tensor.copy_, dtype conversion or arithmetic.
"""


def copy_state_(destination, source, *, no_grad):
    if type(no_grad) is not bool or no_grad is not True:
        raise ValueError("state loading requires explicit no_grad=True")
    session = destination._session
    with session._gate:
        destination_handle = session._handle(destination)
        source_handle = session._handle(source)
        row = session.native.command(60200, 1, 1, destination_handle, source_handle, 1, 0, 0)
        if row.value != destination_handle or row.payload:
            raise RuntimeError("native state copy did not preserve the destination handle")
        return destination
