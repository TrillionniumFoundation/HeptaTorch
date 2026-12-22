"""Frozen direct F64 scalar-parent binary VJP inputs; no candidate results."""
import json
import math
import struct

UPSTREAM = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
NATIVE_SHA256 = "7a8ca50004adc92456114f9ad86c02588dab85afd1c818331166f35436bf156a"
VALUES = [0.25, -0.75, 1.5, -2.0, 3.25, -4.5, 1.0 / 3.0, -2.0 / 7.0, 5.0 / 9.0, -11.0 / 13.0]
SEEDS = [-7.0 / 13.0, 2.0 / 3.0, 0.0, -0.0, 11.0 / 7.0, 1.0 / 17.0, -3.25, 5.0 / 11.0]


def contiguous_strides(shape):
    strides, step = [], 1
    for size in reversed(shape):
        strides.append(step)
        step *= size
    return tuple(reversed(strides))


def spec(shape, values, layout="dense"):
    shape = tuple(shape)
    count = math.prod(shape)
    base_shape, view = shape, None
    if layout == "transpose":
        axes = [axis for axis, size in enumerate(shape) if size > 1]
        assert len(axes) >= 2
        a, b = axes[:2]
        base_shape = list(shape)
        base_shape[a], base_shape[b] = base_shape[b], base_shape[a]
        base_shape = tuple(base_shape)
        view = {"kind": "transpose", "dims": [a, b]}
    elif layout == "gap":
        assert count > 0
        base_shape = (2 * count,)
        view = {"kind": "as_strided", "size": list(shape),
                "stride": [2 * step for step in contiguous_strides(shape)], "offset": 1}
    elif layout == "zero_stride":
        axes = [axis for axis, size in enumerate(shape) if size > 1]
        assert axes
        axis = axes[0]
        base_shape = list(shape)
        base_shape[axis] = 1
        strides = list(contiguous_strides(base_shape))
        strides[axis] = 0
        base_shape = tuple(base_shape)
        view = {"kind": "as_strided", "size": list(shape), "stride": strides, "offset": 0}
    else:
        assert layout == "dense"
    words = [values[index % len(values)] for index in range(math.prod(base_shape))]
    result = {"shape": list(base_shape),
              "data_hex": struct.pack("<" + "d" * len(words), *words).hex()}
    if view is not None:
        result["view"] = view
    return result


def shape_of(value):
    view = value.get("view")
    if view is None:
        return tuple(value["shape"])
    if view["kind"] == "as_strided":
        return tuple(view["size"])
    result = list(value["shape"])
    a, b = view["dims"]
    result[a], result[b] = result[b], result[a]
    return tuple(result)


def broadcast(left, right):
    rank = max(len(left), len(right))
    left, right = (1,) * (rank - len(left)) + left, (1,) * (rank - len(right)) + right
    result = []
    for a, b in zip(left, right):
        assert a == b or a == 1 or b == 1
        result.append(b if a == 1 else a)
    return tuple(result)



def matrix():
    cases = []

    def add(label, operation, side, scalar_shape, other_shape, *,
            scalar=-1.75, values=VALUES, seeds=SEEDS,
            other_layout="dense", seed_layout="dense", cohort):
        scalar_spec = spec(scalar_shape, [scalar])
        other = spec(other_shape, values, other_layout)
        left, right = (scalar_spec, other) if side == "left" else (other, scalar_spec)
        output_shape = broadcast(shape_of(left), shape_of(right))
        seed = spec(output_shape, seeds, seed_layout)
        for tensor in (left, right):
            assert len(shape_of(tensor)) <= 4
            assert math.prod(shape_of(tensor)) <= 256
            assert len(bytes.fromhex(tensor["data_hex"])) // 8 <= 256
        assert math.prod(output_shape) <= 256
        cases.append({"id": label, "cohort": cohort, "dtype": "float64",
                      "operation": operation, "scalar_side": side,
                      "left": left, "right": right, "seed": seed})

    operations = ("add", "sub", "mul", "div")
    sides = ("left", "right")
    lengths = (1, 2, 3, 4, 5, 6, 7, 8, 9, 15, 16, 17, 31, 32, 33,
               63, 64, 65, 127, 128, 129, 255, 256)
    for size in lengths:
        for operation in operations:
            for side in sides:
                add(f"length/{operation}/{side}/{size}", operation, side, (), (size,),
                    cohort="length")
    for size in (1, 6, 32, 256):
        for operation in operations:
            for side in sides:
                for scalar_shape in ((1,), (1, 1)):
                    add(f"shape/{operation}/{side}/{size}/r{len(scalar_shape)}",
                        operation, side, scalar_shape, (size,), cohort="shape")
    sizes = ((6, 2, 3), (32, 4, 8), (64, 8, 8), (256, 16, 16))
    for size, rows, columns in sizes[:3]:
        for operation in operations:
            for side in sides:
                for other_layout in ("dense", "transpose", "gap", "zero_stride"):
                    for seed_layout in ("dense", "transpose", "gap", "zero_stride"):
                        add(f"layout/{operation}/{side}/{size}/{other_layout}/{seed_layout}",
                            operation, side, (1, 1), (rows, columns),
                            other_layout=other_layout, seed_layout=seed_layout, cohort="layout")
    for size, rows, columns in sizes:
        for operation in operations:
            for side in sides:
                for seed_layout in ("dense", "transpose", "gap", "zero_stride"):
                    add(f"rank4/{operation}/{side}/{size}/{seed_layout}",
                        operation, side, (1, 1), (1, rows, columns, 1),
                        other_layout="transpose", seed_layout=seed_layout, cohort="rank4")
    for operation in operations:
        for side in sides:
            for seed_layout in ("dense", "transpose", "gap", "zero_stride"):
                add(f"layout256/{operation}/{side}/{seed_layout}",
                    operation, side, (), (16, 16), other_layout="transpose",
                    seed_layout=seed_layout, cohort="layout256")

    tiny = float.fromhex("0x0.0000000000001p-1022")
    huge = float.fromhex("0x1.fffffffffffffp1023")
    scalar_specials = (("zero", 0.0), ("negative_zero", -0.0),
                       ("inf", math.inf), ("negative_inf", -math.inf),
                       ("nan", math.nan), ("tiny", tiny),
                       ("negative_tiny", -tiny), ("huge", huge))
    for label, scalar in scalar_specials:
        for operation in operations:
            for side in sides:
                add(f"scalar_special/{operation}/{side}/{label}", operation, side, (), (6,),
                    scalar=scalar, cohort="scalar_special")
    value_sets = {"zeros": [0.0, -0.0],
                  "nonfinite": [math.nan, math.inf, -math.inf, 0.0, -0.0, 0.25, -0.75, 1.5],
                  "extreme": [tiny, -tiny, huge, -huge, 1e-300, -1e-300, 1e300, -1e300]}
    seed_sets = {"finite": SEEDS, "zeros": [0.0, -0.0],
                 "nonfinite": [math.nan, math.inf, -math.inf, 0.0, -0.0, 1.0 / 3.0, 2.0, -3.0]}
    for value_label, values in value_sets.items():
        for seed_label, seeds in seed_sets.items():
            for operation in operations:
                for side in sides:
                    add(f"special/{operation}/{side}/{value_label}/{seed_label}",
                        operation, side, (1, 1), (8,), values=values, seeds=seeds, cohort="special")
    for other_shape in ((0,), (2, 0, 3)):
        for scalar_shape in ((), (1,), (1, 1)):
            for operation in operations:
                for side in sides:
                    add(f"empty/{operation}/{side}/r{len(other_shape)}/s{len(scalar_shape)}",
                        operation, side, scalar_shape, other_shape, cohort="empty")
    assert len(cases) == 976
    assert len({case["id"] for case in cases}) == len(cases)
    return cases


def encoded_cases():
    manifest = {"schema": "heptatorch.f64-scalar-binary-vjp.cases.v2",
                "upstream_commit": UPSTREAM,
                "comparison_policy": {
                    "finite_and_infinite_words": "exact",
                    "signed_zero": "exact", "nan": "class",
                    "metadata_warnings_errors": "exact",
                    "backward_rounds": 3,
                    "case_outputs_in_generation": False},
                "cases": matrix()}
    return (json.dumps(manifest, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
