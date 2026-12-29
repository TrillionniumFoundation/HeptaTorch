"""Ordinary native complex operations; Tensor arithmetic stays in HIA."""
from ._tensor import Tensor


def conj_physical(input):
    if not isinstance(input, Tensor):
        raise TypeError("conj_physical(): input must be a Tensor")
    return input.conj_physical()
