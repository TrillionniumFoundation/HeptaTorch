"""Small explicit geometry fixtures; these are not a PyTorch reference run."""
import math
import struct

WIDTH = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2, 7: 4}


def source(dtype, shape, strides, offset=0, storage_elements=None):
    if storage_elements is None:
        storage_elements = (offset + 1 + sum((size - 1) * stride for size, stride in zip(shape, strides))
                            if math.prod(shape) else max(offset, 0))
    width = WIDTH[dtype]
    raw = bytes((index * 37 + dtype * 11) & 255 for index in range(storage_elements * width))
    return dict(dtype=dtype, shape=shape, strides=strides, offset=offset,
                storage_elements=storage_elements, physical_hex=raw.hex())


def success(label, row, sizes, shape, strides, indices, *, other=None):
    width = WIDTH[row["dtype"]]
    raw = bytes.fromhex(row["physical_hex"])
    logical = b"".join(raw[index * width:(index + 1) * width] for index in indices)
    result = dict(dtype=row["dtype"], shape=shape, strides=strides, offset=row["offset"],
                  numel=math.prod(shape), width=width, storage_bytes=len(raw),
                  logical_hex=logical.hex(), version=0, shares_storage=True)
    value = dict(id=label, input=row, action=2 if other is not None else 1,
                 sizes=sizes, outcome=dict(status="success", result=result))
    if other is not None:
        value["other"] = other
    return value


def cases():
    rows = []
    for dtype in WIDTH:
        prefix = "dtype" + str(dtype) + ":"
        base = source(dtype, [1, 3], [7, 2], 1, 6)
        rows.append(success(prefix + "broadcast", base, [2, -1], [2, 3], [0, 2], [1, 3, 5] * 2))
        rows.append(success(prefix + "prepend1", source(dtype, [3], [2], 1, 6),
                            [1, 3], [1, 3], [6, 2], [1, 3, 5]))
        rows.append(success(prefix + "expanded-leading1", source(dtype, [1, 1], [7, 9], 0, 1),
                            [1, 3, 1], [1, 3, 1], [0, 0, 9], [0] * 3))
        scalar = source(dtype, [], [], 1, 3)
        rows.append(success(prefix + "scalar", scalar, [2, 1, 3], [2, 1, 3], [0, 0, 0], [1] * 6))
        rows.append(success(prefix + "scalar-identity", scalar, [], [], [], [1]))
        rows.append(success(prefix + "empty-leading1", source(dtype, [0], [7], 2, 0),
                            [1, 0], [1, 0], [0, 7], []))
        rows.append(success(prefix + "singleton-to-empty", source(dtype, [1], [5], 0, 1),
                            [0], [0], [0], []))
        rows.append(success(prefix + "empty-preserve", source(dtype, [0, 1], [11, 5], 0, 0),
                            [-1, 3], [0, 3], [11, 0], []))
        rows.append(success(prefix + "empty-product", source(dtype, [], [], 0, 1),
                            [0, 262144, 262144, 262144], [0, 262144, 262144, 262144], [0] * 4, []))
        for rank in (4, 5, 8, 32, 64):
            shape = [1] * (rank - 1) + [2]
            strides = [7] * (rank - 1) + [1]
            target = [3] + [-1] * (rank - 1)
            result_shape = [3] + [1] * (rank - 2) + [2]
            result_strides = [0] + [7] * (rank - 2) + [1]
            rows.append(success(prefix + "rank" + str(rank), source(dtype, shape, strides, 0, 2),
                                target, result_shape, result_strides, [0, 1] * 3))
        other_dtype = 2 if dtype != 2 else 4
        other = source(other_dtype, [2, 3], [3, 1], 0, 6)
        rows.append(success(prefix + "expand-as", base, None, [2, 3], [0, 2], [1, 3, 5] * 2, other=other))
        for label, sizes in (("incompatible", [2, 4]), ("rank-decrease", [3]),
                             ("leading-minus1", [-1, 1, 3]), ("negative", [1, -2]),
                             ("rank65", [1] * 65), ("dimension-bound", [262145, 3])):
            rows.append(dict(id=prefix + label, input=base, action=1, sizes=sizes,
                             outcome=dict(status="error", exception_type="RuntimeError")))
        rows.append(dict(id=prefix + "scalar-minus1", input=scalar, action=1, sizes=[-1],
                         outcome=dict(status="error", exception_type="RuntimeError")))
        rows.append(dict(id=prefix + "element-bound", input=scalar, action=1, sizes=[4097, 4097],
                         outcome=dict(status="error", exception_type="ImplementationBound")))
    return rows


def scalar9(dtype):
    return {0: struct.pack("<f", 9.0), 1: b"\x01", 2: struct.pack("<q", 9),
            4: struct.pack("<d", 9.0), 5: struct.pack("<e", 9.0), 6: struct.pack("<H", 0x4110), 7: struct.pack("<i", 9)}[dtype]
