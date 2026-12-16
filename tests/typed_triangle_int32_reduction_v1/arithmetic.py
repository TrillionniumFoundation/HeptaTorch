"""Independent integer arithmetic and shape checks; no HIA evaluation or execution."""
import itertools
import math

MAX = (1 << 63) - 1


class Refusal(Exception):
    def __init__(self, status, reason):
        super().__init__(reason)
        self.status = status


def plan(shape, request):
    action, dtype, dims, keep = (request[k] for k in ("action", "dtype", "dims", "keepdim"))
    if action not in (1, 2, 3, 4) or keep not in (False, True):
        raise Refusal(7, "operation or keepdim")
    if dtype not in (0, 2, 7) or action in (3, 4) and dtype:
        raise Refusal(7, "explicit output dtype")
    if dims is not None and len(dims) > 64:
        raise Refusal(2, "dimension count")
    if action == 2 and ((dims is None and keep) or dims is not None and len(dims) != 1):
        raise Refusal(7, "prod overload")
    rank, axes = len(shape), []
    if dims is None or not dims:
        axes = list(range(rank))
    else:
        width = max(rank, 1)
        for axis in dims:
            if not -width <= axis < width:
                raise Refusal(2, "axis range")
            normalized = axis % width
            if normalized in axes:
                raise Refusal(2, "duplicate normalized axis")
            axes.append(normalized)
    if action in (3, 4) and any(shape[axis] == 0 for axis in axes if rank):
        raise Refusal(2, "empty selected extrema")
    selected = set(axes)
    output = [1 if axis in selected else size for axis, size in enumerate(shape)] if keep else [
        size for axis, size in enumerate(shape) if axis not in selected]
    elements = math.prod(output)
    if elements > 1 << 24:
        raise Refusal(2, "output count")
    strides, step = [0] * len(output), 1
    for axis in range(len(output) - 1, -1, -1):
        if step > MAX:
            raise Refusal(2, "canonical output stride")
        strides[axis] = step
        step *= max(output[axis], 1)
    outdtype = (7 if action in (3, 4) else 2) if dtype == 0 else dtype
    return dict(axes=axes, shape=output, strides=strides, numel=elements,
                dtype=outdtype, width={2: 8, 7: 4}[outdtype])


def reduce(row, request):
    result = plan(row["shape"], request)
    selected = set(result["axes"])
    action = request["action"]
    values = [0 if action == 1 else 1 if action == 2 else None] * result["numel"]
    physical = bytes.fromhex(row["physical_hex"])
    if math.prod(row["shape"]):
        for coordinates in itertools.product(*(range(n) for n in row["shape"])):
            at = 4 * (row["offset"] + sum(i * stride for i, stride in zip(coordinates, row["strides"])))
            if not 0 <= at <= len(physical) - 4:
                raise AssertionError("input address inside physical Int32 Storage")
            value = int.from_bytes(physical[at:at + 4], "little", signed=True)
            out_coordinates = [0 if axis in selected else item for axis, item in enumerate(coordinates)] if request["keepdim"] else [
                item for axis, item in enumerate(coordinates) if axis not in selected]
            target = sum(i * stride for i, stride in zip(out_coordinates, result["strides"]))
            old = values[target]
            values[target] = (old + value if action == 1 else old * value if action == 2
                              else value if old is None else min(old, value) if action == 3 else max(old, value))
    if any(value is None for value in values):
        raise AssertionError("nonempty extrema outputs receive an element")
    mask = (1 << (result["width"] * 8)) - 1
    raw = b"".join((value & mask).to_bytes(result["width"], "little") for value in values)
    return dict(shape=result["shape"], strides=result["strides"], offset=0, numel=result["numel"],
                dtype={2: "torch.int64", 7: "torch.int32"}[result["dtype"]], width=result["width"],
                physical_hex=raw.hex(), logical_hex=raw.hex(), storage_bytes=len(raw),
                requires_grad=False, is_view=False, version=0)


def logical(row):
    raw = bytes.fromhex(row["physical_hex"])
    width = row["width"]
    result = bytearray()
    if math.prod(row["shape"]):
        for coordinates in itertools.product(*(range(n) for n in row["shape"])):
            at = width * (row["offset"] + sum(i * stride for i, stride in zip(coordinates, row["strides"])))
            if not 0 <= at <= len(raw) - width:
                raise AssertionError("physical element is in complete Storage")
            result.extend(raw[at:at + width])
    return bytes(result)
