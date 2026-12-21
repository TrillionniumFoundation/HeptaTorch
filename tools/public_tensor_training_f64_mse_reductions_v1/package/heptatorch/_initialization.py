"""F32 and binary64 initialization through the original CPU Generator and uniform68.

Only scalar shape/gain/bound calculations occur here. Tensor values, random
draws, stores, shared Versions and ordinary refusal rollback remain in HIA.
"""
import math
import warnings

from .tensors import Tensor

__all__ = ["uniform_", "kaiming_uniform_", "calculate_gain"]


def _tensor(value):
    if not isinstance(value, Tensor):
        raise TypeError("initialization requires a native Tensor")
    value._live()
    return value


def uniform_(tensor, a=0.0, b=1.0, generator=None):
    value = _tensor(tensor)
    return value._live()._uniform(value, a, b, generator=generator, no_grad=True)


def calculate_gain(nonlinearity, param=None):
    if nonlinearity in ("linear", "conv1d", "conv2d", "conv3d",
                        "conv_transpose1d", "conv_transpose2d", "conv_transpose3d", "sigmoid"):
        return 1
    if nonlinearity == "tanh":
        return 5.0 / 3
    if nonlinearity == "relu":
        return math.sqrt(2.0)
    if nonlinearity == "leaky_relu":
        if param is None:
            slope = 0.01
        elif not isinstance(param, bool) and isinstance(param, int) or isinstance(param, float):
            slope = param
        else:
            raise ValueError(f"negative_slope {param} not a valid number")
        return math.sqrt(2.0 / (1 + slope**2))
    if nonlinearity == "selu":
        return 3.0 / 4
    raise ValueError(f"Unsupported nonlinearity {nonlinearity}")


def _calculate_fan_in_and_fan_out(tensor):
    shape = _tensor(tensor).shape
    if len(shape) < 2:
        raise ValueError("Fan in and fan out can not be computed for tensor with fewer than 2 dimensions")
    receptive = 1
    for size in shape[2:]:
        receptive *= size
    return shape[1] * receptive, shape[0] * receptive


def _calculate_correct_fan(tensor, mode):
    mode = mode.lower()
    if mode not in ("fan_in", "fan_out"):
        raise ValueError(f"Mode {mode} not supported, please use one of ['fan_in', 'fan_out']")
    fan_in, fan_out = _calculate_fan_in_and_fan_out(tensor)
    return fan_in if mode == "fan_in" else fan_out


def kaiming_uniform_(tensor, a=0, mode="fan_in", nonlinearity="leaky_relu", generator=None):
    value = _tensor(tensor)
    if 0 in value.shape:
        # Preserve the upstream no-op: no native fill, RNG draw or Version bump.
        warnings.warn("Initializing zero-element tensors is a no-op", stacklevel=2)
        return value
    fan = _calculate_correct_fan(value, mode)
    gain = calculate_gain(nonlinearity, a)
    std = gain / math.sqrt(fan)
    bound = math.sqrt(3.0) * std
    return value._live()._uniform(value, -bound, bound, generator=generator, no_grad=True)
