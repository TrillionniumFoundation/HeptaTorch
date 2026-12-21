"""Freeze a finite ordinary-conjugation population before reference capture."""
import hashlib
import json
import math
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[1]


def raw(values, width):
    return b"".join(int(x).to_bytes(width, "little") for x in values).hex()


def finite(shape, width):
    fmt = "f" if width == 4 else "d"
    return b"".join(struct.pack("<" + fmt, x)
                    for i in range(math.prod(shape))
                    for x in ((i % 11 - 5) / 2, (i % 7 - 3) / 4)).hex()


def main():
    cases = []
    def add(label, dtype, shape, **kw):
        cases.append(dict(id=f"{len(cases):03d}-{dtype}-{label}", label=label,
                          dtype=dtype, shape=list(shape), **kw))
    for dtype, width in [("complex64", 4), ("complex128", 8)]:
        sign = 1 << (8 * width - 1)
        inf = 0x7f800000 if width == 4 else 0x7ff0000000000000
        quiet = 0x00400000 if width == 4 else 0x0008000000000000
        norm = 0x00800000 if width == 4 else 0x0010000000000000
        one = 0x3f800000 if width == 4 else 0x3ff0000000000000
        shapes = [(), (5,), (2, 3), (2, 1, 3), (2, 1, 2, 3)]
        for rank, shape in enumerate(shapes):
            add(f"finite-rank{rank}", dtype, shape, raw_hex=finite(shape, width),
                category="complex", call="method" if rank % 2 else "function")
        vectors = {
            "signed-zero": [0, 0, 0, sign, sign, 0, sign, sign],
            "infinities": [inf, inf, inf | sign, inf, inf, inf | sign,
                           inf | sign, inf | sign, one, inf, inf, one,
                           0, inf | sign, inf | sign, sign],
            "quiet-nan-payloads": [inf | quiet | 0x123, one,
                                   one, inf | quiet | 0x321,
                                   inf | quiet | sign | 0x123,
                                   inf | quiet | sign | 0x321],
            "signaling-nan-payloads": [inf | 0x123, one, one, inf | 0x321,
                                       inf | sign | 0x123, inf | sign | 0x321],
            "subnormal-boundary": [1, sign | 1, norm - 1, sign | (norm - 1),
                                    norm, sign | norm, 2, sign | 2],
            "finite-extremes": [inf - 1, sign | (inf - 1), one, sign | one],
        }
        for label, words in vectors.items():
            add(label, dtype, (len(words) // 2,), raw_hex=raw(words, width),
                category="complex", call="method")
        for count in [255, 256]:
            add(f"count-{count}", dtype, (count,), raw_hex=finite((count,), width),
                category="complex", call="function")
        for rank in range(1, 5):
            shape = (2,) * (rank - 1) + (0,)
            add(f"empty-rank{rank}", dtype, shape, raw_hex="",
                category="complex", call="method")
        builders = [
            ("transpose", (2, 3), [{"op": "transpose", "args": [0, 1]}]),
            ("permute3", (2, 1, 3), [{"op": "permute", "args": [2, 0, 1]}]),
            ("permute4", (2, 1, 2, 3), [{"op": "permute", "args": [3, 0, 2, 1]}]),
            ("holes", (8,), [{"op": "as_strided", "args": [[2, 2], [4, 2], 0]}]),
            ("overlap", (3,), [{"op": "as_strided", "args": [[2, 3], [0, 1], 0]}]),
        ]
        for label, base_shape, transforms in builders:
            fmt = "f" if width == 4 else "d"
            raw_real = struct.pack("<" + str(math.prod(base_shape)) + fmt,
                                   *(i - 3 for i in range(math.prod(base_shape)))).hex()
            add("legal-strided-" + label, dtype, base_shape, raw_hex=raw_real,
                source_dtype="float32" if width == 4 else "float64",
                transforms=transforms, complex_product=[1, -2],
                category="complex", call="function")
    for dtype, fmt in [("float32", "f"), ("float64", "d"), ("bool", "?"), ("int64", "q")]:
        for label, shape in [("scalar", ()), ("vector", (4,)), ("empty", (0,))]:
            values = ([True, False, True, False] if dtype == "bool" else [-2, 0, 3, 4])
            values = values[:math.prod(shape)]
            add("identity-" + label, dtype, shape,
                raw_hex=struct.pack("<" + str(len(values)) + fmt, *values).hex(),
                category="identity", call="function")
    for dtype, fmt in [("float32", "f"), ("float64", "d")]:
        for label, shape, requires, transforms in [
            ("transpose", (2, 3), False, [{"op": "transpose", "args": [0, 1]}]),
            ("rank5", (1, 1, 1, 1, 2), False, []),
            ("tracked-scalar", (), True, []),
            ("tracked-vector", (3,), True, []),
        ]:
            values = [i + 1 for i in range(math.prod(shape))]
            add("identity-" + label, dtype, shape,
                raw_hex=struct.pack("<" + str(len(values)) + fmt, *values).hex(),
                requires_grad=requires, transforms=transforms,
                category="identity", call="method")
    controls = []
    for dtype, width in [("complex64", 4), ("complex128", 8)]:
        for label, status in [("oversized", 5), ("old-neg", 7), ("old-clone", 7),
                              ("old-unsqueeze", 7), ("old-requires", 7),
                              ("reserved", 7), ("expired-handle", 1),
                              ("same-frame-double", 0)]:
            count = 257 if label == "oversized" else 3
            controls.append(dict(id=f"control-{dtype}-{label}", dtype=dtype,
                                 label=label, shape=[count], raw_hex=finite((count,), width),
                                 expected_status=status))
    assert len(cases) == 64 and len(controls) == 16
    policy = dict(
        schema="heptatorch.complex-conj-physical.finite-policy.v1",
        contract=dict(complex_dtypes=["complex64", "complex128"], rank_min=0, rank_max=4,
                      max_numel=256, complex_requires_grad=False, eager=True,
                      noncomplex="same live Python Tensor object; observed separately on fixed Torch",
                      out_supported=False, lazy_conj_supported=False),
        comparable_tensor_fields=["shape", "strides", "dtype", "numel", "requires_grad",
                                  "is_leaf", "storage_offset_bytes", "raw_hex"],
        raw_value_policy="all logical bytes exact, including signed zeros and NaN payload/sign; no ULP waiver",
        storage_policy="complex output and second output have distinct storage identities, including empty tensors; capacities are recorded but not cross-runtime identities",
        lifetime_policy="after releasing the complex input and its construction parents, first result remains byte-identical and readable",
        failures="all native refusal statuses, original input bytes/metadata, post-failure probe/audit and complete clean EOF are retained",
        oracle_capture_count=1, strict_installed_distribution_qualification=False,
        source33_qualified=False, original35_qualified=False, default_changed=False)
    fixture = dict(schema="heptatorch.complex-conj-physical.finite-fixture.v1",
                   cases=cases, native_controls=controls)
    d = ROOT / "frozen-tests-v1"
    d.mkdir(parents=True, exist_ok=False)
    for name, value in [("fixture.json", fixture), ("policy.json", policy)]:
        raw_bytes = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
        (d / name).write_bytes(raw_bytes)
    pins = {p.name: dict(bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
            for p in sorted(d.iterdir())}
    (d / "pins.json").write_text(json.dumps(pins, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(cases=len(cases), native_controls=len(controls), files=pins)))


if __name__ == "__main__":
    main()
