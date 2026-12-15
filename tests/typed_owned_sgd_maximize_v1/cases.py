"""Independent inputs for actual typed owned-SGD momentum observations."""
import hashlib
import json
import struct

REVISION = "typed-owned-sgd-maximize-r1"
FROZEN_SHA256 = "5ec668c331493c12c2ec1d479914b50b98717e4c904b8fa818b841f080f6d2ab"
DTYPES = {5: "torch.float16", 6: "torch.bfloat16"}
FINITE = {
    5: [0x3555, 0xb555, 0x3c01, 0xbbff, 0x0401, 0x8401, 0x0001, 0x8001,
        10686, 46735, 45693, 46105, 42354, 10597, 14737, 42265],
    6: [0x3eab, 0xbeab, 0x3f81, 0xbf7f, 0x0081, 0x8081, 0x0001, 0x8001,
        48689, 16176, 16223, 16142, 15990, 15940, 16050, 15874],
}
SPECIAL = {
    5: [0x7c35, 0xfc35, 0x7e35, 0xfe76, 0x7c00, 0xfc00, 0x0000, 0x8000,
        0x3c00, 0xbc00, 0x7bff, 0xfbff, 0x0001, 0x8001, 0x7fff, 0xffff],
    6: [0x7f95, 0xff95, 0x7fd5, 0xffe6, 0x7f80, 0xff80, 0x0000, 0x8000,
        0x3f80, 0xbf80, 0x7f7f, 0xff7f, 0x0001, 0x8001, 0x7fff, 0xffff],
}
GRADIENT = {
    5: [13121, 50393, 49221, 49625, 49264, 15032, 49199, 47600,
        15415, 48275, 13235, 49513, 13831, 17826, 51058, 47876],
    6: [49227, 16573, 16370, 16544, 16295, 48823, 16336, 16332,
        16178, 16077, 16054, 16505, 16569, 15868, 48576, 49336],
}
LABELS = [
    "initial", "initial-none-step", "bound-0", "update-0", "zero-false",
    "zero-step", "middle-clear", "middle-none-step", "bound-1", "update-1",
    "clear-2", "bound-2", "update-2", "clear-3", "bound-3", "update-3",
    "final-clear", "final-none-step", "optimizer-dropped",
]

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def f32_bits(value):
    return struct.unpack("<I", struct.pack("<f", value))[0]

def f32_value(bits):
    return struct.unpack("<f", struct.pack("<I", bits))[0]

def raw16(words):
    return b"".join(word.to_bytes(2, "little") for word in words).hex()

def repeat(pattern, count, phase=0):
    return raw16([pattern[(at + phase) % len(pattern)] for at in range(count)])

def case(dtype, rank, count, category, momentum, lr=0.1):
    p = SPECIAL[dtype] if category == "nonfinite-parameter" else FINITE[dtype]
    g = SPECIAL[dtype] if category == "nonfinite-gradient" else GRADIENT[dtype]
    if category == "signed-zero":
        g = [0, 0x8000]
    return dict(id=f"d{dtype}-r{rank}-n{count}-{category}-mu{f32_bits(momentum):08x}",
        dtype=dtype, rank=rank, count=count, category=category,
        shape=[count] + [1] * (rank-1), strides=[1] * rank, offset=0,
        parameter_raw16=repeat(p, count),
        gradient_raw16=[repeat(g, count, phase) for phase in (0, 3, 8, 1)],
        lr_f32_bits=f32_bits(lr), momentum_f32_bits=f32_bits(momentum),
        dampening_f32_bits=0, weight_decay_f32_bits=0, nesterov=False,
        maximize=True, foreach=False, fused=False, differentiable=False,
        updates=5, none_steps=3, gradient_origin="identity_as_strided_backward",
        zero_false_steps=1, events=LABELS)

def cases():
    rows = []
    for dtype in DTYPES:
        for count in (0, 1, 31, 32, 33, 65):
            rank = 64 if count in (0,33,65) else 5
            for mu in (0.0,0.1,0.9):
                for category in ("finite","nonfinite-gradient"):
                    rows.append(case(dtype,rank,count,category,mu))
        for count in (33,65):
            rows.append(case(dtype,64,count,"nonfinite-parameter",0.9))
        for index in (0,1,2,3,4,5,6,7,12,13):
            sample=case(dtype,5,1,"scalar-special",0.1)
            first=SPECIAL[dtype][index]
            second=SPECIAL[dtype][(index+3)%len(SPECIAL[dtype])]
            sample["id"]+=f"-raw{first:04x}"
            sample["gradient_raw16"]=[raw16([v]) for v in (first,second,first,second)]
            rows.append(sample)
    assert len(rows)==96 and len({row["id"] for row in rows})==96
    if FROZEN_SHA256:
        assert digest(rows)==FROZEN_SHA256
    return rows

def coverage(rows):
    return dict(cases=len(rows), dtype_ids=sorted({r["dtype"] for r in rows}),
        ranks=sorted({r["rank"] for r in rows}), counts=sorted({r["count"] for r in rows}),
        categories={k:sum(r["category"] == k for r in rows) for k in sorted({r["category"] for r in rows})},
        momentum_f32_bits=sorted({r["momentum_f32_bits"] for r in rows}),
        updates=sum(r["updates"] for r in rows), none_steps=sum(r["none_steps"] for r in rows),
        zero_false_steps=sum(r["zero_false_steps"] for r in rows),
        empty_cases=sum(r["count"] == 0 for r in rows),
        momentum_zero_cases=sum(r["momentum_f32_bits"] == 0 for r in rows))
