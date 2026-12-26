#!/usr/bin/env python3
"""Execute a finite iteration matrix against an explicit native HIA image.

Expected data and derivatives are elementary fixed integer constructions.  This
runner does not import PyTorch, substitute a tensor implementation, or claim a
fresh PyTorch differential qualification.  Every observation calls the supplied
native executable through the supplied client; complete wire traces are kept.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import traceback


DTYPES = ("float32", "float64", "float16", "bfloat16", "int8", "int16",
          "int32", "int64", "uint8", "bool", "complex64", "complex128")
SHAPES = ((3,), (2, 3), (2, 1, 3), (2, 1, 1, 3), (2, 1, 1, 1, 3),
          (2, 1, 1, 1, 1, 3), (0, 3), (2, 0), (2, 0, 3))


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def values_for(dtype, count):
    if dtype == "bool":
        return [bool(i % 2) for i in range(count)]
    if dtype.startswith("complex"):
        return [complex(i % 7, -(i % 3)) for i in range(count)]
    return [i % 7 for i in range(count)]


def packed(dtype, values):
    formats = {"float32": "f", "float64": "d", "float16": "e", "int8": "b",
               "int16": "h", "int32": "i", "int64": "q", "uint8": "B", "bool": "?"}
    if dtype == "bfloat16":
        return b"".join(struct.pack("<I", struct.unpack("<I", struct.pack("<f", v))[0])[2:]
                        for v in values)
    if dtype.startswith("complex"):
        parts = [part for v in values for part in (v.real, v.imag)]
        return struct.pack("<" + ("f" if dtype == "complex64" else "d") * len(parts), *parts)
    return struct.pack("<" + formats[dtype] * len(values), *values)


def nested(values, shape):
    if not shape:
        return values[0]
    stride = math.prod(shape[1:])
    return [nested(values[i * stride:(i + 1) * stride], shape[1:])
            for i in range(shape[0])]


def serialize(value):
    if isinstance(value, complex):
        return {"real": value.real, "imag": value.imag}
    if isinstance(value, tuple):
        return [serialize(v) for v in value]
    if isinstance(value, list):
        return [serialize(v) for v in value]
    if isinstance(value, dict):
        return {str(k): serialize(v) for k, v in value.items()}
    return value


def factory(session, ht, dtype, shape, *, requires_grad=False):
    values = values_for(dtype, math.prod(shape))
    tensor = session.from_bytes(packed(dtype, values), shape,
                                dtype=getattr(ht, dtype), requires_grad=requires_grad)
    return tensor, values


def ordinary(session, ht, dtype, shape):
    tensor, values = factory(session, ht, dtype, shape)
    original = tensor.metadata()
    iterator = iter(tensor)
    require(iter(iterator) is iterator, "iterator must return itself")
    rows = list(iterator)
    require(len(rows) == shape[0], "first-dimension output count")
    stride = math.prod(shape[1:])
    observed = []
    for i, row in enumerate(rows):
        meta = row.metadata()
        expected = nested(values[i * stride:(i + 1) * stride], shape[1:])
        got = row.tolist()
        require(got == expected, "logical row values")
        require(meta.shape == shape[1:], "iteration removes the first axis")
        require(meta.dtype is getattr(ht, dtype), "dtype preserved")
        require(meta.storage_id == original.storage_id, "iteration must preserve native Storage alias")
        require(meta.version_id == original.version_id, "iteration must share native Version")
        observed.append({"shape": meta.shape, "values": got,
                         "offset_bytes": meta.storage_offset_bytes, "strides": meta.strides})
    require(list(iterator) == [], "iterator must remain exhausted")
    tensor.release()
    for i, row in enumerate(rows):
        require(row.tolist() == nested(values[i * stride:(i + 1) * stride], shape[1:]),
                "row must remain live after public parent release")
        row.release()
    require(session.audit(), "native ownership audit")
    return {"rows": observed, "parent_release_lifetime": True, "audit": True}


def scalar(session, ht, dtype):
    tensor, _ = factory(session, ht, dtype, ())
    try:
        iter(tensor)
    except TypeError as error:
        require(str(error) == "iteration over a 0-d tensor", "exact scalar iteration error")
        result = {"error_type": type(error).__name__, "error": str(error)}
    else:
        raise AssertionError("scalar iteration must fail immediately")
    tensor.release()
    require(session.audit(), "native scalar-error recovery")
    return result


def strided(session, ht, dtype):
    source, values = factory(session, ht, dtype, (4, 6))
    view = source.as_strided((2, 3), (12, 2), 1)
    rows = list(view)
    require(len(rows) == 2, "strided output count")
    for index, row in enumerate(rows):
        positions = [1 + 12 * index + 2 * j for j in range(3)]
        require(row.tolist() == [values[p] for p in positions], "strided logical selection")
        require(row.metadata().strides == (2,), "strides preserved")
    replacement = True if dtype == "bool" else (2 + 1j if dtype.startswith("complex") else 5)
    rows[0].fill_(replacement)
    for position in (1, 3, 5):
        values[position] = replacement
    require(source.tolist() == nested(values, (4, 6)), "row mutation must reach source Storage")
    source.release()
    view.release()
    got = [row.tolist() for row in rows]
    require(got == [[values[p] for p in (1, 3, 5)], [values[p] for p in (13, 15, 17)]],
            "strided view lifetime")
    for row in rows:
        row.release()
    require(session.audit(), "native strided ownership audit")
    return {"values_after_mutation": got, "alias_mutation": True, "audit": True}


def gradient(session, ht, dtype, shape, both):
    tensor, _ = factory(session, ht, dtype, shape, requires_grad=True)
    rows = list(tensor)
    first = rows[0].sum()
    loss = first + rows[1].sum() if both else first
    loss.backward(retain_graph=True)
    result = tensor.grad
    require(result is not None, "iteration must retain a differentiable parent edge")
    count = math.prod(shape)
    expected = [1] * count if both else [1] * (count // 2) + [0] * (count // 2)
    require(result.tolist() == nested(expected, shape), "first iteration derivative")
    first_version = result._version
    loss.backward()
    again = tensor.grad
    require(again.tolist() == nested([2 * x for x in expected], shape), "accumulated derivative")
    second_version = again._version
    require(session.audit(), "native gradient ownership audit")
    # Versions are recorded separately from this elementary derivative check.
    # A fresh actual-Torch reference is needed to qualify all group histories.
    return {"first_gradient": nested(expected, shape),
            "second_gradient": again.tolist(), "first_version": first_version,
            "second_version": second_version, "audit": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", required=True, type=Path)
    parser.add_argument("--native", required=True, type=Path)
    parser.add_argument("--native-sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--skip-gradients", action="store_true")
    parser.add_argument("--dtype", choices=DTYPES, action="append")
    args = parser.parse_args()
    native = args.native.resolve(strict=True)
    require(hashlib.sha256(native.read_bytes()).hexdigest() == args.native_sha256,
            "explicit native identity")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    client = args.client.resolve(strict=True)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(client))
    import heptatorch as ht
    require(Path(ht.__file__).resolve().is_relative_to(client), "selected client imported")
    dtypes = args.dtype or DTYPES
    cases = []
    for dtype in dtypes:
        cases.extend((f"values-{dtype}-{'x'.join(map(str, shape))}", ordinary,
                      (dtype, shape)) for shape in SHAPES)
        cases.append(("scalar-" + dtype, scalar, (dtype,)))
        cases.append(("strided-" + dtype, strided, (dtype,)))
    if not args.skip_gradients:
        for dtype in (name for name in ("float32", "float64") if name in dtypes):
            for shape in ((2, 3), (2, 1, 1, 3), (2, 1, 1, 1, 3)):
                for both in (False, True):
                    cases.append((f"grad-{dtype}-{'x'.join(map(str, shape))}-{'both' if both else 'one'}",
                                  gradient, (dtype, shape, both)))
    observations = []
    for name, function, parameters in cases:
        observation = {"case": name}
        try:
            with ht.TensorSession(native, expected_sha256=args.native_sha256,
                                  trace_directory=output / "traces" / name) as session:
                observation["result"] = serialize(function(session, ht, *parameters))
            observation["passed"] = True
        except Exception as error:
            observation.update(passed=False, error_type=type(error).__name__,
                               error=str(error), traceback=traceback.format_exc())
        observations.append(observation)
    passed = sum(row["passed"] for row in observations)
    report = {"schema": "heptatorch.iteration.native.r47.v1", "native_sha256": args.native_sha256,
              "client": str(client), "cases": len(observations), "passed": passed,
              "failed": len(observations) - passed, "Torch_executed": False,
              "native_executed": True, "complete_wire_traces": "traces",
              "scope": "fixed CPU values, Storage/Version aliasing, lifetime, elementary derivatives",
              "full_PyTorch_qualification": False, "observations": observations}
    (output / "RESULT.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"cases": report["cases"], "passed": passed, "failed": report["failed"]}))
    return 0 if passed == len(observations) else 1


if __name__ == "__main__":
    raise SystemExit(main())
