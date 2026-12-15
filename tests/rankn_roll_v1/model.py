"""Fixed-source analytic roll model. This is not an actual Torch execution receipt."""
import importlib.util
import itertools
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("roll_frozen_inputs", HERE / "cases.py")
cases = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cases)
MAX = (1 << 63) - 1


def contiguous(shape, strides):
    if not math.prod(shape):
        return True
    step = 1
    for n, stride in zip(reversed(shape), reversed(strides)):
        if n != 1:
            if stride != step:
                return False
            step *= n
    return True


def contiguous_strides(shape):
    strides, step = [0] * len(shape), 1
    for axis in reversed(range(len(shape))):
        if step > MAX:
            raise ValueError("signed-output-stride")
        strides[axis] = step
        step *= max(shape[axis], 1)
    return strides


def channels_last(shape, strides):
    if len(shape) not in (4, 5) or strides[1] == 0:
        return False
    lower = 0
    for axis in [1, *range(len(shape) - 1, 1, -1), 0]:
        if shape[axis] == 0 or strides[axis] < lower or (axis == 0 and lower == strides[1]):
            return False
        lower = strides[axis] * max(shape[axis], 1)
    return True


def cat_layout(shape, strides, axis, start):
    first, second = list(shape), list(shape)
    first[axis], second[axis] = shape[axis] - start, start
    channel = channels_last(first, strides) and channels_last(second, strides)
    if channel:
        result, step = [0] * len(shape), 1
        for d in [1, *range(len(shape) - 1, 1, -1), 0]:
            result[d], step = step, step * shape[d]
    else:
        result = contiguous_strides(shape)
    raw_bool = (axis == 0 and not channel and contiguous(first, strides) and contiguous(second, strides)
                and not (len(shape) == 1 and start == 0))
    return result, raw_bool


def native_profile(row):
    source, shifts, dims = row["input"], row["shifts"], row["dims"]
    count = math.prod(source["shape"])
    reasons = []
    if len(shifts) > 64 or len(dims) > 64:
        reasons.append("argument-count")
    if shifts and count > 16777216 // len(shifts):
        reasons.append("aggregate-copy-work")
    if not dims and len(shifts) == 1:
        if count > 262144:
            reasons.append("flatten-root-dimension")
        try:
            if count or len(source["shape"]) != 1:
                contiguous_strides(source["shape"])
        except ValueError:
            reasons.append("signed-output-stride")
        selected = [(count, shifts[0])]
    elif len(shifts) == len(dims) and source["shape"]:
        rank = len(source["shape"])
        selected = [(source["shape"][d % rank], shift) for d, shift in zip(dims, shifts)
                    if -rank <= d < rank]
    else:
        selected = []
    if count and any(shift < 0 and extent - shift > MAX for extent, shift in selected):
        reasons.append("upstream-signed-subtraction-overflow")
    return dict(supported=not reasons, reasons=reasons,
                basis="declared native profile on original input; never an upstream error claim")


def expected(row):
    value = dict(row)
    source, shifts, dims = row["input"], row["shifts"], row["dims"]
    shape, strides = source["shape"], source["strides"]
    count, rank, dtype = math.prod(shape), len(shape), source["dtype"]
    def error(kind, reason):
        value["outcome"] = dict(status="error", exception_type=kind, reason=reason)
        return value
    if not shifts or (not (len(shifts) == 1 and not dims) and len(shifts) != len(dims)):
        return error("RuntimeError", "shifts-dimensions-cardinality")
    if count and dims and (not rank or any(not -rank <= d < rank for d in dims)):
        return error("IndexError", "dimension")
    profile = native_profile(row)
    value["native_profile"] = profile
    if not profile["supported"]:
        return error("ImplementationBound", ",".join(profile["reasons"]))
    width = cases.DTYPES[dtype][1]
    logical = cases.logical(source)
    is_view = not dims
    if not dims:
        start = (count - shifts[0]) % count if count else 0
        words = [logical[i:i + width] for i in range(0, len(logical), width)]
        words = words[start:] + words[:start]
        raw = contiguous(shape, strides) and start != 0
        if dtype == 1 and not raw:
            words = [bytes([bool(word[0])]) for word in words]
        logical = b"".join(words)
        out_strides = list(strides) if not count and rank == 1 else contiguous_strides(shape)
        base_shape, base_strides = [count], [strides[0] if not count and rank == 1 else 1]
    elif not count:
        out_strides = list(strides)
        base_shape, base_strides = None, None
    else:
        out_strides = list(strides)
        for shift, raw_axis in zip(shifts, dims):
            axis = raw_axis % rank
            start = (shape[axis] - shift) % shape[axis]
            next_strides, raw_bool = cat_layout(shape, out_strides, axis, start)
            dense = contiguous_strides(shape)
            output = bytearray()
            for coordinate in itertools.product(*(range(n) for n in shape)):
                selected = list(coordinate)
                selected[axis] = (selected[axis] + start) % shape[axis]
                index = sum(i * stride for i, stride in zip(selected, dense))
                word = logical[index * width:(index + 1) * width]
                output.extend(bytes([bool(word[0])]) if dtype == 1 and not raw_bool else word)
            logical, out_strides = bytes(output), next_strides
        base_shape, base_strides = None, None
    physical = bytearray(count * width)
    for index, coordinate in enumerate(itertools.product(*(range(n) for n in shape))):
        offset = sum(i * stride for i, stride in zip(coordinate, out_strides))
        physical[offset * width:(offset + 1) * width] = logical[index * width:(index + 1) * width]
    value["outcome"] = dict(status="success", result=dict(dtype=dtype, shape=list(shape),
        strides=out_strides, offset=0, numel=count, width=width, storage_bytes=count * width,
        physical_hex=physical.hex(), logical_hex=logical.hex(), version=0, is_view=is_view,
        storage_independent=True, version_independent=True, base_shape=base_shape, base_strides=base_strides))
    return value
