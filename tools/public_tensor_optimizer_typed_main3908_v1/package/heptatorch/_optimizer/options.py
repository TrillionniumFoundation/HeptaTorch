"""Pinned Torch 2.15 scalar/group semantics; tensor work stays in HIA."""
from collections.abc import Mapping
import numbers
import struct
import warnings

from heptatorch.tensors import Tensor

DUPLICATE_WARNING = (
    "optimizer contains a parameter group with duplicate parameters; "
    "in future, this will cause an error; "
    "see github.com/pytorch/pytorch/issues/40967 for more information"
)


def real(value, name):
    if not isinstance(value, numbers.Real):
        raise TypeError(name + " must be a host real scalar in this native profile")
    return float(value)


def f32word(value):
    value = real(value, "binary32 option")
    try:
        raw = struct.pack("<f", value)
    except OverflowError:
        raw = struct.pack("<I", 0xff800000 if value < 0 else 0x7f800000)
    return struct.unpack("<I", raw)[0]


def f64word(value):
    return struct.unpack("<Q", struct.pack("<d", real(value, "binary64 option")))[0]


def parameter_list(values):
    if isinstance(values, Tensor):
        return [values]
    if isinstance(values, (str, bytes, Mapping, set, frozenset)):
        raise TypeError("parameters require deterministic Tensor order")
    result = []
    for value in values:
        if len(result) == 4096:
            raise ValueError("optimizer occurrence bound is 4096")
        result.append(value)
    return result


def groups(values, defaults, validate, allowed, runtime=None, *, warn_duplicates=True):
    if not isinstance(values, (tuple, list)) or not 1 <= len(values) <= 1024:
        raise ValueError("optimizer requires one through 1024 ordered groups")
    result, previous, count, named = [], set(), 0, None
    for value in values:
        if not isinstance(value, dict):
            raise TypeError("param_group must be a dict")
        parameters, names = [], []
        for item in parameter_list(value["params"]):
            if isinstance(item, tuple):
                name, parameter = item
                names.append(name)
                parameters.append(parameter)
            else:
                parameters.append(item)
        if names:
            if len(names) != len(parameters):
                raise ValueError("all optimizer params should be with/without names")
            value["param_names"] = names
        value["params"] = parameters
        for name, default in defaults.items():
            value.setdefault(name, default)
        # Preserve every unknown group field, original scalar object and ordering.
        validate(value, False)
        local = set()
        for parameter in parameters:
            if not isinstance(parameter, Tensor):
                raise TypeError("optimizer can only optimize continuation Tensors")
            if runtime is None:
                runtime = parameter._runtime
            if parameter._runtime is not runtime:
                raise ValueError("all optimizer parameters require one Runtime/Owner")
            runtime._require_tensor(parameter)
            local.add(id(parameter))
            count += 1
            if count > 4096:
                raise ValueError("optimizer occurrence bound is 4096")
        if warn_duplicates and len(local) != len(parameters):
            warnings.warn(DUPLICATE_WARNING, UserWarning, stacklevel=3)
        present_names = "param_names" in value
        if named is not None and present_names != named:
            raise ValueError("all optimizer param groups should be with/without names")
        named = present_names
        if previous.intersection(local):
            raise ValueError("some parameters appear in more than one parameter group")
        previous.update(local)
        result.append(value)
    return result, runtime


def switches(result, boolean_names, optional_names):
    for name in boolean_names:
        if type(result[name]) is not bool:
            raise TypeError(name + " must be bool in the typed native profile")
    for name in optional_names:
        if result[name] is not None and type(result[name]) is not bool:
            raise TypeError(name + " must be bool or None")
    if any(result.get(name) for name in ("foreach", "fused", "capturable", "differentiable")):
        raise NotImplementedError(
            "native nonforeach, nonfused, noncapturable, nondifferentiable profile"
        )
