"""Six-dtype clone input geometry, raw words and Cartesian address snapshots."""
import hashlib
import itertools
import json
import math

DTYPES = {0: (4, 'torch.float32', 186), 4: (8, 'torch.float64', 187), 5: (2, 'torch.float16', 188), 6: (2, 'torch.bfloat16', 189)}
SPECIAL = {0: (0, 2147483648, 1, 2147483649, 3, 2147483651, 8388607, 2155872255, 8388608, 2155872256, 1056964608, 3204448256, 1065353216, 3212836864, 1065353217, 3212836865, 1065353215, 3212836863, 1073741824, 3221225472, 2139095039, 4286578687, 2139095040, 4286578688, 2143289344, 4290772992, 2143294004, 4290777652, 2139095041, 4286578689, 2143289343, 4290772991), 4: (0, 9223372036854775808, 1, 9223372036854775809, 3, 9223372036854775811, 4503599627370495, 9227875636482146303, 4503599627370496, 9227875636482146304, 4602678819172646912, 13826050856027422720, 4607182418800017408, 13830554455654793216, 4607182418800017409, 13830554455654793217, 4607182418800017407, 13830554455654793215, 4611686018427387904, 13835058055282163712, 9218868437227405311, 18442240474082181119, 9218868437227405312, 18442240474082181120, 9221120237041090560, 18444492273895866368, 9221120237041095220, 18444492273895871028, 9218868437227405313, 18442240474082181121, 9221120237041090559, 18444492273895866367), 5: (0, 32768, 1, 32769, 3, 32771, 1023, 33791, 1024, 33792, 14336, 47104, 15360, 48128, 15361, 48129, 15359, 48127, 16384, 49152, 31743, 64511, 31744, 64512, 32256, 65024, 32308, 65076, 31745, 64513, 32255, 65023), 6: (0, 32768, 1, 32769, 3, 32771, 127, 32895, 128, 32896, 16128, 48896, 16256, 49024, 16257, 49025, 16255, 49023, 16384, 49152, 32639, 65407, 32640, 65408, 32704, 65472, 32722, 65490, 32641, 65409, 32703, 65471)}
DTYPES.update({1:(1,"torch.bool",185),2:(8,"torch.int64",185)})
SPECIAL.update({1:(0,1),2:(0,1,2,3,7,127,128,255,256,(1<<31)-1,1<<31,(1<<63)-1,1<<63,(1<<63)+1,(1<<64)-2,(1<<64)-1)})
DTYPE_LABELS={0:"f32",1:"bool",2:"i64",4:"f64",5:"f16",6:"bf16"}

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def contiguous(shape):
    result, step = [0] * len(shape), 1
    for axis in reversed(range(len(shape))):
        result[axis] = step
        step *= max(shape[axis], 1)
    return result


def dense(shape, order):
    result, step = [0] * len(shape), 1
    for axis in reversed(order):
        result[axis] = step
        step *= max(shape[axis], 1)
    return result


def base_shape(rank):
    if not rank:
        return []
    if rank == 1:
        return [5]
    result = [1] * rank
    result[0], result[-1] = 2, 3
    return result


def operand(dtype, shape, strides=None, phase=0, words=None):
    width = DTYPES[dtype][0]
    strides = contiguous(shape) if strides is None else list(strides)
    offset = 1 + phase % 3
    span = 1 + sum((size - 1) * step for size, step in zip(shape, strides)) if math.prod(shape) else 0
    elements = offset + span + 3
    pattern = SPECIAL[dtype] if words is None else words
    raw = b"".join(pattern[(index + phase) % len(pattern)].to_bytes(width, "little") for index in range(elements))
    return dict(dtype=dtype, width=width, shape=list(shape), strides=strides, offset=offset,
                storage_elements=elements, physical_hex=raw.hex())


def addresses(recipe):
    if 0 in recipe["shape"]:
        return []
    return [recipe["offset"] + sum(index * stride for index, stride in zip(coordinate, recipe["strides"]))
            for coordinate in itertools.product(*(range(size) for size in recipe["shape"]))]


def snapshot(recipe):
    width, dtype, _ = DTYPES[recipe["dtype"]]
    raw = bytes.fromhex(recipe["physical_hex"])
    return dict(dtype=dtype, width=width, shape=list(recipe["shape"]), strides=list(recipe["strides"]),
                offset=recipe["offset"], numel=math.prod(recipe["shape"]), storage_bytes=len(raw),
                physical_hex=raw.hex(), logical_hex=b"".join(raw[width * at:width * (at + 1)] for at in addresses(recipe)).hex(),
                version=0, is_view=False)


def cases():
    rows = []
    def add(name, recipe):
        rows.append(dict(id=DTYPE_LABELS[recipe["dtype"]] + "-" + name, input=recipe))
    for dtype in DTYPES:
        for rank in range(65):
            shape = base_shape(rank)
            add(f"r{rank:02d}-c", operand(dtype, shape, phase=rank))
            if rank:
                add(f"r{rank:02d}-reverse", operand(dtype, shape, dense(shape, list(reversed(range(rank)))), rank + 7))
        for rank in (1, 2, 3, 4, 5, 8, 16, 32, 63, 64):
            shape = base_shape(rank)
            for suffix, strides in (("step2", [2 * x for x in contiguous(shape)]),
                                    ("overlap", [1] * rank), ("zero-stride", [0] * rank)):
                add(f"r{rank:02d}-{suffix}", operand(dtype, shape, strides, 9))
            for axis in sorted({0, rank // 2, rank - 1}):
                empty = list(shape)
                empty[axis] = 0
                add(f"r{rank:02d}-empty{axis}-c", operand(dtype, empty, phase=1))
                add(f"r{rank:02d}-empty{axis}-reverse", operand(dtype, empty, dense(empty, list(reversed(range(rank)))), 2))
        for number, shape in enumerate(([2, 3, 2, 4], [1, 3, 2, 4], [2, 1, 2, 4], [2, 3, 1, 4],
                                      [2, 3, 2, 1], [1, 1, 2, 4], [1, 3, 1, 4], [1, 1, 1, 1])):
            n, c, h, w = shape
            for suffix, strides in (("c", contiguous(shape)), ("cl", [c * h * w, 1, c * w, c])):
                add(f"channels{number}-{suffix}", operand(dtype, shape, strides, number))
        for number, word in enumerate(SPECIAL[dtype]):
            add(f"special-scalar{number:02d}", operand(dtype, [], words=(word,)))
        for count in (31, 32, 33, 63, 64, 65, 127, 128, 129):
            add(f"special-vector{count}", operand(dtype, [count], phase=count % 11))
        state, mask = 0x9e3779b97f4a7c15, (1 << (DTYPES[dtype][0] * 8)) - 1
        for batch in range(12):
            words = []
            for index in range(73):
                state = (state * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
                words.append(state & mask)
            add(f"raw-vector{batch:02d}", operand(dtype, [65], phase=batch, words=words))
        for number, (shape, strides) in enumerate((([0, 1 << 62], [1, 1]),
                                                  ([1 << 61, 0, 3], [3, 3, 1]),
                                                  ([0, 3, 1 << 60], [1, 0, 3]))):
            add(f"huge-empty{number}", operand(dtype, shape, strides, 1))
    assert len(rows) == len({row["id"] for row in rows})
    assert {len(row["input"]["shape"]) for row in rows} == set(range(65))
    return rows
