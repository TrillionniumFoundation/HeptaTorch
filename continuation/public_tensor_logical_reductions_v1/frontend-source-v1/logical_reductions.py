"""Allocating logical reductions over native HeptaTorch Tensor values.

The functional names live here so existing tensors.py calls to Python's
built-in any/all retain their original meaning.
"""
from .tensors import Tensor

__all__ = ("any", "all")


def any(input, dim=None, keepdim=False):
    if not isinstance(input, Tensor):
        raise TypeError("any input must be a native Tensor")
    return input._live()._logical_reduce(input, 118, "any", dim, keepdim)


def all(input, dim=None, keepdim=False):
    if not isinstance(input, Tensor):
        raise TypeError("all input must be a native Tensor")
    return input._live()._logical_reduce(input, 119, "all", dim, keepdim)
