#!/usr/bin/env python3
"""Qualify direct retained rank transitions against an explicit native image.

The fixed core contains 60 independently traced cases.  Expected values and
gradients are elementary storage-index calculations, not a PyTorch reference.
The optional four open probes expose additional graph-composition boundaries;
they are included in the exit status when requested and never marked expected
failures.  No Python tensor backend, pre-recorded result, or native fallback is
used to produce an observation.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import traceback


DTYPES = ("float32", "float64")


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def flat(value):
    return [item for row in value for item in flat(row)] if isinstance(value, list) else [value]


def packed(dtype, values):
    return struct.pack("<" + ("f" if dtype == "float32" else "d") * len(values), *values)


def tensor(session, ht, dtype, values, shape, *, requires_grad=False):
    return session.from_bytes(packed(dtype, values), shape, dtype=getattr(ht, dtype),
                              requires_grad=requires_grad)


def positions(shape, strides, offset):
    result = []
    for ordinal in range(math.prod(shape)):
        remainder, position = ordinal, offset
        for extent, stride in zip(reversed(shape), reversed(strides)):
            position += (remainder % extent) * stride
            remainder //= extent
        result.append(position)
    return result


def direct(session, ht, dtype, rank, shape, strides, offset):
    parent_shape = (2,) + (1,) * (rank - 2) + (3,)
    parent = tensor(session, ht, dtype, list(range(6)), parent_shape, requires_grad=True)
    original = parent.metadata()
    view = parent.as_strided(shape, strides, offset)
    meta = view.metadata()
    selected = positions(shape, strides, offset)
    observed = flat(view.tolist())
    require(observed == selected, "view must select the expected physical source values")
    require(meta.shape == shape and meta.strides == strides, "view geometry must be preserved")
    require(meta.dtype is getattr(ht, dtype), "view dtype must be preserved")
    require(meta.storage_id == original.storage_id, "view must alias native parent Storage")
    require(meta.version_id == original.version_id, "view must alias native parent Version")
    require(view.requires_grad, "retained view must remain differentiable")
    seeds = list(range(1, len(selected) + 1))
    seed = tensor(session, ht, dtype, seeds, shape)
    expected = [0] * 6
    for position, value in zip(selected, seeds):
        expected[position] += value
    view.backward(seed, retain_graph=True)
    first = parent.grad
    require(first is not None, "direct view backward must reach its retained parent")
    first_values = flat(first.tolist())
    first_version = first._version
    require(first_values == expected, "first derivative must scatter explicit seed values")
    require(first.metadata().shape == parent_shape, "parent gradient shape")
    view.backward(seed)
    second = parent.grad
    second_values = flat(second.tolist())
    second_version = second._version
    require(second_values == [2 * value for value in expected], "repeated backward must accumulate")
    require(flat(seed.tolist()) == seeds, "backward must preserve the external seed")
    require(session.audit(), "native live ownership and graph audit")
    return {"source_shape": parent_shape, "shape": shape, "strides": strides,
            "offset": offset, "values": observed, "seed": seeds,
            "first_gradient": first_values, "second_gradient": second_values,
            "first_version": first_version, "second_version": second_version,
            "storage_alias": True, "version_alias": True, "audit": True}


def root_and_view(session, ht, dtype):
    parent = tensor(session, ht, dtype, list(range(6)), (2, 1, 1, 1, 1, 3),
                    requires_grad=True)
    view = parent.as_strided((1, 1, 1, 3), (3, 3, 3, 1), 0)
    seed = tensor(session, ht, dtype, [1, 2, 3], (1, 1, 1, 3))
    return parent, view, seed


def lifetime(session, ht, dtype):
    parent, view, seed = root_and_view(session, ht, dtype)
    view.retain_grad()
    parent.release()
    require(flat(view.tolist()) == [0, 1, 2], "retained view values after public parent release")
    view.backward(seed)
    gradient = view.grad
    require(gradient is not None and flat(gradient.tolist()) == [1, 2, 3],
            "retained view gradient after public parent release")
    require(session.audit(), "native audit with released public parent")
    return {"parent_released_before_backward": True, "view_gradient": [1, 2, 3], "audit": True}


def rejection(session, ht, dtype, kind):
    parent, view, seed = root_and_view(session, ht, dtype)
    if kind == "shape":
        invalid = tensor(session, ht, dtype, [1, 2], (2,))
    elif kind == "dtype":
        other = "float64" if dtype == "float32" else "float32"
        invalid = tensor(session, ht, other, [1, 2, 3], (1, 1, 1, 3))
    try:
        if kind == "geometry":
            parent.as_strided((3,), (1,), 6)
        else:
            view.backward(invalid, retain_graph=True)
    except ht.NativeError as error:
        require(error.status == 2, "invalid input must retain native argument-error status")
        status = error.status
    else:
        raise AssertionError("invalid seed or out-of-bounds geometry was accepted")
    require(parent.grad is None, "rejected input must not publish a parent gradient")
    view.backward(seed)
    gradient = flat(parent.grad.tolist())
    require(gradient == [1, 2, 3, 0, 0, 0], "valid backward must recover after rejection")
    require(session.audit(), "native audit after rejected input and successful recovery")
    return {"rejection": kind, "status": status, "gradient_after_recovery": gradient,
            "audit": True}


def chained(session, ht, dtype):
    parent, view, unused = root_and_view(session, ht, dtype)
    chain = [view]
    for shape, strides, offset in (((1, 1, 3), (3, 3, 1), 0), ((1, 3), (3, 1), 0),
                                   ((3,), (1,), 0), ((), (), 1)):
        chain.append(chain[-1].as_strided(shape, strides, offset))
    for intermediate in chain[:-1]:
        intermediate.release()
    seed = tensor(session, ht, dtype, [2], ())
    chain[-1].backward(seed)
    gradient = flat(parent.grad.tolist())
    require(gradient == [0, 2, 0, 0, 0, 0], "chained retained views must reach the root")
    require(session.audit(), "native chained-view audit")
    return {"gradient": gradient, "audit": True}


def mutation(session, ht, dtype):
    parent, view, seed = root_and_view(session, ht, dtype)
    with ht.no_grad():
        parent.fill_(5)
    view.backward(seed)
    gradient = flat(parent.grad.tolist())
    require(gradient == [1, 2, 3, 0, 0, 0], "view derivative after untracked root fill")
    require(session.audit(), "native audit after untracked root mutation")
    return {"gradient": gradient, "audit": True}


def cases(include_open):
    result = []
    for dtype in DTYPES:
        for rank in (5, 6):
            for output_rank in range(5):
                shape = () if output_rank == 0 else (1,) * (output_rank - 1) + (3,)
                strides = () if output_rank == 0 else (3,) * (output_rank - 1) + (1,)
                for offset in (0, 3):
                    name = f"{dtype}-rank{rank}-to{output_rank}-offset{offset}"
                    result.append((name, "direct", direct, (dtype, rank, shape, strides, offset)))
            for name, shape, strides, offset in (("overlap", (2, 3), (0, 1), 0),
                                                 ("noncontiguous", (2,), (2,), 1),
                                                 ("empty", (0,), (1,), 0)):
                result.append((f"{dtype}-rank{rank}-{name}", "direct", direct,
                               (dtype, rank, shape, strides, offset)))
        result.append((f"{dtype}-parent-release", "direct", lifetime, (dtype,)))
        for kind in ("shape", "dtype", "geometry"):
            result.append((f"{dtype}-reject-{kind}", "direct", rejection, (dtype, kind)))
    require(len(result) == 60, "fixed core must contain exactly 60 cases")
    if include_open:
        for dtype in DTYPES:
            result.extend(((f"{dtype}-open-chain", "open_probe", chained, (dtype,)),
                           (f"{dtype}-open-root-fill", "open_probe", mutation, (dtype,))))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", required=True, type=Path)
    parser.add_argument("--native", required=True, type=Path)
    parser.add_argument("--native-sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--include-open-probes", action="store_true")
    args = parser.parse_args()
    native = args.native.resolve(strict=True)
    require(identity(native.read_bytes())["sha256"] == args.native_sha256, "explicit native identity")
    client = args.client.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(client))
    import heptatorch as ht
    require(Path(ht.__file__).resolve().is_relative_to(client), "selected client must be imported")
    client_files = {path.relative_to(client).as_posix(): identity(path.read_bytes())
                    for path in sorted(client.rglob("*")) if path.is_file()}
    require(len(client_files) == 14, "complete selected client14 tree required")
    observations = []
    for name, group, function, parameters in cases(args.include_open_probes):
        row = {"case": name, "group": group}
        try:
            with ht.TensorSession(native, expected_sha256=args.native_sha256,
                                  trace_directory=output / "traces" / name) as session:
                row["result"] = function(session, ht, *parameters)
            row["passed"] = True
        except Exception as error:
            row.update(passed=False, error_type=type(error).__name__, error=str(error),
                       traceback=traceback.format_exc())
        observations.append(row)
    totals = {}
    for group in ("direct", "open_probe"):
        selected = [row for row in observations if row["group"] == group]
        if selected:
            passed = sum(row["passed"] for row in selected)
            totals[group] = {"cases": len(selected), "passed": passed, "failed": len(selected) - passed}
    passed = sum(row["passed"] for row in observations)
    traces = {path.relative_to(output).as_posix(): identity(path.read_bytes())
              for path in sorted((output / "traces").rglob("*")) if path.is_file()}
    report = {"schema": "heptatorch.rank-transition.native.r47.v1",
              "native": str(native), "native_identity": identity(native.read_bytes()),
              "client": str(client), "client_files": client_files,
              "cases": len(observations), "passed": passed, "failed": len(observations) - passed,
              "groups": totals, "native_executed": True, "Torch_executed": False,
              "full_PyTorch_qualification": False,
              "scope": "direct retained F32/F64 rank transitions with explicit seed derivatives",
              "gradient_versions_are_observations_not_PyTorch_equivalence_claims": True,
              "wire_traces": traces, "observations": observations}
    (output / "RESULT.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("cases", "passed", "failed", "groups")}))
    return 0 if passed == len(observations) else 1


if __name__ == "__main__":
    raise SystemExit(main())
