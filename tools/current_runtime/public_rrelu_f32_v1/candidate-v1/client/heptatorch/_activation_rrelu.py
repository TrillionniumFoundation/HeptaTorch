"""RReLU transport to the native HIA generator and tensor graph."""
import numbers
import struct

from ._native import NativeError
from ._tensor import Tensor, _default_generator, float32


def _bound_word(value, name):
    if not isinstance(value, numbers.Real):
        raise TypeError(
            f"rrelu(): argument '{name}' must be float, not {type(value).__name__}"
        )
    return struct.unpack("<Q", struct.pack("<d", value))[0]


def rrelu(input, lower=1.0 / 8, upper=1.0 / 3, training=False, inplace=False):
    """Apply out-of-place F32 RReLU through the HIA kernel and native RNG.

    The current native domain covers ranks zero through four. Tensor arithmetic,
    random draws, saved noise and gradient accumulation execute in HIA.
    """
    if not isinstance(input, Tensor):
        raise TypeError("rrelu(): input must be a heptatorch.Tensor")
    if not isinstance(training, bool):
        raise TypeError("rrelu(): training must be bool")
    if inplace:
        raise NotImplementedError("native RReLU inplace is not implemented")
    lower_word = _bound_word(lower, "lower")
    upper_word = _bound_word(upper, "upper")
    session = input._session
    with session._gate:
        if input.dtype is not float32:
            raise NotImplementedError("native RReLU currently requires float32")
        if len(input.shape) > 4:
            raise NotImplementedError("native RReLU currently supports ranks 0 through 4")
        handle = session._handle(input)
        generator = _default_generator(session)
        try:
            row = session.native.command(
                3, 65560, handle, lower_word, upper_word,
                int(training), generator._checked_handle(),
            )
            result = session._wrap(row)
        except NativeError as error:
            translated = RuntimeError(str(error))
            translated.status = error.status
            raise translated from error
        session._requires_partial_backward = True
        return result
