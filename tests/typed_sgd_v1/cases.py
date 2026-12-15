"""Independent raw16 SGD recipes; no Torch import and no SGD arithmetic model."""
import hashlib
import json
import struct

REVISION = "typed-sgd-plain-r1"
FROZEN_SHA256 = "57799bcfd49c57d4a5607898b81e8aebce2be5fc552328723eda90a1089fd5aa"
DTYPES = {5: "torch.float16", 6: "torch.bfloat16"}
NORMAL = {
    5: [0x0000, 0x8000, 0x3c00, 0xbc00, 0x3c01, 0x3bff, 0xbc01, 0xbbff,
        0x3555, 0xb555, 0x0001, 0x8001, 0x03ff, 0x83ff, 0x0400, 0x8400],
    6: [0x0000, 0x8000, 0x3f80, 0xbf80, 0x3f81, 0x3f7f, 0xbf81, 0xbf7f,
        0x3eab, 0xbeab, 0x0001, 0x8001, 0x007f, 0x807f, 0x0080, 0x8080],
}
NONFINITE = {
    5: [0x7c00, 0xfc00, 0x7c35, 0xfc35, 0x7e35, 0xfe76, 0x7fff, 0xffff,
        0x0000, 0x8000, 0x3c00, 0xbc00, 0x7bff, 0xfbff, 0x0001, 0x8001],
    6: [0x7f80, 0xff80, 0x7f95, 0xff95, 0x7fd5, 0xffe6, 0x7fff, 0xffff,
        0x0000, 0x8000, 0x3f80, 0xbf80, 0x7f7f, 0xff7f, 0x0001, 0x8001],
}
# These input pairs were selected by a deterministic actual-Torch exploration
# because SGD and an explicitly separate low-precision multiply/subtract differ.
# No observed output is embedded here; reference.py executes actual SGD afresh.
ROUNDING = {
    5: [(10686,13121),(46735,50393),(45693,49221),(46105,49625),
        (42354,49264),(10597,15032),(14737,49199),(42265,47600),
        (46264,15415),(43414,48275),(9501,13235),(10169,49513),
        (10644,13831),(43402,17826),(45885,51058),(43994,47876)],
    6: [(48689,49227),(16176,16573),(16223,16370),(16142,16544),
        (15990,16295),(15940,48823),(16050,16336),(15874,16332),
        (15616,16178),(48473,16077),(15724,16054),(15747,16505),
        (49338,16569),(48427,15868),(48483,48576),(48992,49336)],
}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def f32_bits(value):
    return struct.unpack("<I", struct.pack("<f", value))[0]


def f32_value(bits):
    return struct.unpack("<f", struct.pack("<I", bits))[0]


def raw16(words):
    return b"".join(word.to_bytes(2, "little") for word in words).hex()


def repeat_words(pattern, count, phase=0):
    return [pattern[(i + phase) % len(pattern)] for i in range(count)]


def case(dtype, rank, count, category, lr):
    normal, nonfinite = NORMAL[dtype], NONFINITE[dtype]
    parameter_pattern = [pair[0] for pair in ROUNDING[dtype]] if category == "rounding" else normal
    if category == "nonfinite-parameter":
        parameter_pattern = nonfinite
    parameter = repeat_words(parameter_pattern, count)
    if category == "rounding":
        gradient_pattern = [pair[1] for pair in ROUNDING[dtype]]
    elif category in ("nonfinite-gradient", "zero-lr-nonfinite"):
        gradient_pattern = nonfinite
    elif category == "tiny-lr":
        gradient_pattern = [0x7bff, 0xfbff, 0x3c00, 0xbc00, 1, 0x8001] if dtype == 5 else [0x7f7f, 0xff7f, 0x3f80, 0xbf80, 1, 0x8001]
    else:
        gradient_pattern = normal
    gradients = [repeat_words(gradient_pattern, count, phase) for phase in (0, 2, 4, 7)]
    shape = [count] + [1] * (rank - 1)
    return dict(id=f"d{dtype}-r{rank}-n{count}-{category}", dtype=dtype, rank=rank, count=count,
        category=category, shape=shape, strides=[1] * rank, offset=0,
        parameter_raw16=raw16(parameter), gradient_raw16=[raw16(words) for words in gradients],
        lr_f32_bits=f32_bits(lr), momentum_f32_bits=0, dampening_f32_bits=0,
        weight_decay_f32_bits=0, nesterov=False, maximize=False, foreach=False, fused=False,
        initial_none_gradient_step=True, final_none_gradient_step=True,
        alias="identity_as_strided", retained_gradient_objects=True, updates=4)


def cases():
    rows = []
    for dtype in DTYPES:
        for rank in (5, 64):
            for count in (0, 1, 15, 16, 17, 31, 32, 33, 63, 64, 65):
                rows.append(case(dtype, rank, count, "normal", 0.125))
            for count in (1, 16, 31, 32, 33, 65):
                rows.append(case(dtype, rank, count, "rounding", 0.1))
                rows.append(case(dtype, rank, count, "nonfinite-gradient", 0.125))
            for count in (1, 32, 33):
                rows.append(case(dtype, rank, count, "zero-lr-nonfinite", 0.0))
                rows.append(case(dtype, rank, count, "tiny-lr", 2.0**-24))
            rows.append(case(dtype, rank, 33, "nonfinite-parameter", 0.1))
    assert len(rows) == 120 and len({row["id"] for row in rows}) == 120
    if FROZEN_SHA256:
        assert digest(rows) == FROZEN_SHA256, "frozen independent SGD population changed"
    return rows


def coverage(rows):
    return dict(cases=len(rows), dtype_ids=sorted({row["dtype"] for row in rows}),
        ranks=sorted({row["rank"] for row in rows}), counts=sorted({row["count"] for row in rows}),
        categories={name: sum(row["category"] == name for row in rows) for name in sorted({row["category"] for row in rows})},
        lr_f32_bits=sorted({row["lr_f32_bits"] for row in rows}),
        parameter_updates=sum(row["updates"] for row in rows),
        none_gradient_steps=sum(int(row["initial_none_gradient_step"]) + int(row["final_none_gradient_step"]) for row in rows),
        momentum=False, weight_decay=False, nesterov=False, foreach=False, fused=False)
