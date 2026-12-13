"""Boundary inputs for constructor147, independent of HIA source derivation."""
import hashlib
import importlib.util
import json
from pathlib import Path

MAX = (1 << 63) - 1
DTYPES = {0: ("torch.float32", 4), 1: ("torch.bool", 1), 2: ("torch.int64", 8),
          4: ("torch.float64", 8), 5: ("torch.float16", 2), 6: ("torch.bfloat16", 2)}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def original_six():
    path = Path(__file__).resolve().parent.parent / "rankn_float_unary_v1/cases.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != "4507ab75a91bab8e7e9917c1e3a3c2e8fb9a38b5eee9d060814c8647310f0656":
        raise ValueError("complete frozen unary fixture source changed")
    spec = importlib.util.spec_from_file_location("empty_original_unary_inputs", path)
    fixture = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixture)
    rows = [sample for sample in fixture.cases() if "-huge-empty" in sample["id"]]
    if len(rows) != 6:
        raise ValueError("the complete original six construction differences")
    return rows


def recipe(dtype, shape, strides=None):
    width = DTYPES[dtype][1]
    raw = bytes((index % 2 if dtype == 1 else (17 * index + 31) % 256) for index in range(6 * width))
    return dict(dtype=dtype, width=width, shape=list(shape), strides=list(strides or [1] * len(shape)),
                offset=2, storage_elements=6, physical_hex=raw.hex())


def cases():
    rows = [dict(id=sample["id"], input=sample["input"], status=0, original_unary=sample,
                 category="original_constructor_difference") for sample in original_six()]
    successful = [([MAX, 0], None), ([0, MAX], None), ([MAX, 0, MAX], None),
                  ([0, MAX, MAX], None), ([0, 1 << 62, 4], None), ([1 << 62, 0, 4], None),
                  ([0] + [MAX] * 63, [MAX] * 64),
                  ([1] * 62 + [0, MAX], [MAX] * 64),
                  ([262145, 0, 7], None), ([0, 0, MAX], [0, MAX, MAX]),
                  ([MAX, 2, 0], None), ([1 << 62, 2, 0], None),
                  ([1 << 62, 3, 0], None), ([MAX, 2, 1, 0], None)]
    invalid = [([MAX, 3, 0], None, "unsigned_product_overflow_max_times_three"),
               ([MAX, 2, 2, 0], None, "unsigned_product_overflow_later_dimension"),
               ([1 << 62, 4, 0], None, "unsigned_product_overflow"),
               ([MAX, MAX, 0], None, "large_prefix_product_overflow"),
               ([0, 1 << 63], None, "dimension_above_signed_max"),
               ([0, (1 << 64) - 1], None, "unsigned_negative_dimension"),
               ([0, MAX], [1 << 63, 1], "stride_above_signed_max"),
               ([0] + [1] * 64, None, "rank_above_64")]
    for dtype in DTYPES:
        for number, (shape, strides) in enumerate(successful):
            rows.append(dict(id=f"d{dtype}-empty{number}", input=recipe(dtype, shape, strides), status=0,
                             category="signed_size_empty_boundary"))
        for shape, strides, name in invalid:
            rows.append(dict(id=f"d{dtype}-reject-{name}", input=recipe(dtype, shape, strides), status=2,
                             category=name, upstream_refusal=name != "rank_above_64"))
        for shape, name in (([262145], "nonempty_dimension_limit"),
                            ([4097, 4096], "nonempty_element_limit")):
            rows.append(dict(id=f"d{dtype}-reject-{name}", input=recipe(dtype, shape, [0] * len(shape)), status=2,
                             category=name, upstream_refusal=False))
    if len(rows) != len({row["id"] for row in rows}):
        raise ValueError("unique independent boundary case identifiers")
    return rows
