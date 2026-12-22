"""Deterministic L1 input matrix; no candidate output enters case generation."""

import copy
import hashlib
import json
import math
import struct


UPSTREAM = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
NATIVE_SHA256 = "aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f"


def spec(shape, values, *, dtype="float64", view=None):
    count = math.prod(shape)
    words = [values[i % len(values)] for i in range(count)]
    code = "d" if dtype == "float64" else "f"
    raw = struct.pack("<" + code * count, *words)
    result = {"shape": list(shape), "data_hex": raw.hex()}
    if view is not None:
        result["view"] = view
    return result


def output_shape(value):
    view = value.get("view")
    if view is None:
        return value["shape"]
    if view["kind"] == "transpose":
        shape = list(value["shape"])
        a, b = view["dims"]
        shape[a], shape[b] = shape[b], shape[a]
        return shape
    return view["size"]


def matrix():
    values = [-4.0, -1.0, -0.0, 0.0, 1.25, 4.0]
    targets = [1.0, -2.0, 0.0, -0.0, -1.5, 3.0]
    weights = [0.25, 0.5, 1.0, 2.0, 3.0, 4.0]
    layouts = [
        ("scalar", spec((), values)),
        ("vector", spec((6,), values)),
        ("matrix", spec((2, 3), values)),
        ("transpose", spec((3, 2), values, view={"kind": "transpose", "dims": [0, 1]})),
        ("gap", spec((12,), values, view={"kind": "as_strided", "size": [2, 3], "stride": [6, 2], "offset": 0})),
        ("offset", spec((8,), values, view={"kind": "as_strided", "size": [2, 3], "stride": [3, 1], "offset": 2})),
        ("overlap", spec((4,), values, view={"kind": "as_strided", "size": [2, 3], "stride": [1, 1], "offset": 0})),
        ("expanded", spec((3,), values, view={"kind": "as_strided", "size": [2, 3], "stride": [0, 1], "offset": 0})),
        ("empty", spec((0,), values)),
        ("empty3", spec((2, 0, 3), values)),
        ("rank3", spec((2, 1, 3), values)),
        ("rank4", spec((1, 2, 1, 3), values)),
        ("singleton", spec((1, 1), values)),
    ]
    cases = []

    def add(label, input, target, *, reduction="mean", grad=False,
            weight=None, entry="functional", dtype="float64", **kwargs):
        case = {"id": label, "dtype": dtype, "input": copy.deepcopy(input),
                "target": copy.deepcopy(target), "reduction": reduction,
                "grad": grad, "entry": entry}
        if weight is not None:
            case["weight"] = copy.deepcopy(weight)
        case.update(kwargs)
        cases.append(case)

    for label, input in layouts:
        shape = output_shape(input)
        for reduction in ("none", "sum", "mean"):
            for grad in (False, True):
                suffix = "grad" if grad else "plain"
                add(f"layout/{label}/{reduction}/{suffix}", input,
                    spec(shape, targets), reduction=reduction, grad=grad)
                add(f"weighted/{label}/{reduction}/{suffix}", input,
                    spec(shape, targets), reduction=reduction, grad=grad,
                    weight=spec(shape, weights))

    for label, ishape, tshape in (
        ("scalar", (2, 3), ()),
        ("row", (2, 3), (3,)),
        ("column", (2, 3), (2, 1)),
        ("input_row", (1, 3), (2, 3)),
        ("input_scalar", (), (2, 3)),
        ("rank4", (2, 1, 1, 3), (1, 2, 1, 3)),
        ("empty", (2, 0, 3), (1, 1, 3)),
    ):
        for reduction in ("none", "sum", "mean"):
            for weighted in (False, True):
                add(f"broadcast/{label}/{reduction}/{int(weighted)}",
                    spec(ishape, values), spec(tshape, targets),
                    reduction=reduction, grad=True,
                    weight=spec(ishape, weights) if weighted else None)

    for reduction in ("none", "sum", "mean"):
        for weighted in (False, True):
            for computed in (False, True):
                add(f"same/{reduction}/{int(weighted)}/{int(computed)}",
                    spec((2, 3), values), "same", reduction=reduction,
                    grad=True, computed=computed,
                    weight=spec((2, 3), weights) if weighted else None)
                add(f"computed/{reduction}/{int(weighted)}/{int(computed)}",
                    spec((2, 3), values), spec((2, 3), targets),
                    reduction=reduction, grad=True, computed=computed,
                    weight=spec((2, 3), weights) if weighted else None)

    special = [float("nan"), float("inf"), -float("inf"), -0.0, 0.0, 1.0]
    for reduction in ("none", "sum", "mean"):
        for grad in (False, True):
            add(f"special/{reduction}/{int(grad)}", spec((6,), special),
                spec((6,), [0.0, float("inf"), -float("inf"), 0.0, -0.0, 2.0]),
                reduction=reduction, grad=grad)
            add(f"zero_weight/{reduction}/{int(grad)}", spec((6,), values),
                spec((6,), targets), reduction=reduction, grad=grad,
                weight=spec((6,), [0.0]))
            add(f"special_weight/{reduction}/{int(grad)}", spec((6,), values),
                spec((6,), targets), reduction=reduction, grad=grad,
                weight=spec((6,), special))

    for reduction in ("none", "sum", "mean"):
        add(f"module/{reduction}", spec((2, 3), values), spec((2, 3), targets),
            reduction=reduction, grad=True, entry="module")
        add(f"boundary256/{reduction}", spec((16, 16), values),
            spec((16, 16), targets), reduction=reduction, grad=True)
        for grad in (False, True):
            for weighted in (False, True):
                add(f"f32_regression/{reduction}/{int(grad)}/{int(weighted)}",
                    spec((2, 3), values, dtype="float32"),
                    spec((2, 3), targets, dtype="float32"), dtype="float32",
                    reduction=reduction, grad=grad,
                    weight=spec((2, 3), weights, dtype="float32") if weighted else None)

    for label, options in (
        ("legacy_none", {"size_average": False, "reduce": False}),
        ("legacy_sum", {"size_average": False}),
        ("legacy_mean", {"size_average": True}),
        ("elementwise_mean", {"reduction": "elementwise_mean"}),
        ("invalid_reduction", {"reduction": "median"}),
        ("weighted_invalid_reduction", {"reduction": "median", "weight": spec((2, 3), weights)}),
        ("wrong_weight", {"weight": spec((1,), weights)}),
    ):
        add("options/" + label, spec((2, 3), values), spec((2, 3), targets),
            grad=True, **options)
    add("error/broadcast", spec((2, 3), values), spec((2, 2), targets), grad=True)
    return cases


def encoded_cases():
    return (json.dumps({"schema": "heptatorch.l1-f64.cases.v1",
                        "upstream_commit": UPSTREAM,
                        "native_sha256": NATIVE_SHA256,
                        "comparison_policy": "Exact finite/infinite words and signed zero; NaN class; exact metadata, gradients, warnings and exception types.",
                        "cases": matrix()}, sort_keys=True, indent=2,
                       allow_nan=False) + "\n").encode()


def case_digest():
    return hashlib.sha256(encoded_cases()).hexdigest()


if __name__ == "__main__":
    import sys
    sys.stdout.buffer.write(encoded_cases())
