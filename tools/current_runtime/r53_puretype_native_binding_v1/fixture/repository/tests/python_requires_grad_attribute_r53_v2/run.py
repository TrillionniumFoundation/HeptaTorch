#!/usr/bin/env python3
"""Frozen requires_grad attribute and native gradient-state population."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys
import traceback

REAL = ("float32", "float64", "float16", "bfloat16")
COMPLEX = ("complex64", "complex128")
INTEGRAL = ("bool", "uint8", "int8", "int16", "int32", "int64")
REAL_RANKS = (0, 1, 2, 3, 4, 5, 8, 16, 32, 64)


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def plan():
    rows = []
    for dtype in REAL:
        rows.extend({"kind": "flags", "dtype": dtype, "rank": rank} for rank in REAL_RANKS)
    for dtype in COMPLEX + INTEGRAL:
        rows.extend({"kind": "flags", "dtype": dtype, "rank": rank} for rank in range(5))
    for dtype in REAL + COMPLEX:
        rows.extend(({"kind": "empty", "dtype": dtype, "rank": 2},
                     {"kind": "delete", "dtype": dtype, "rank": 1}))
        rows.extend({"kind": "invalid_bool", "dtype": dtype, "rank": 1, "invalid": name}
                    for name in ("zero", "one", "none", "string", "list", "float"))
    for dtype in REAL + COMPLEX:
        ranks = (0, 2, 5, 64) if dtype in REAL else (0, 2)
        rows.extend({"kind": "backward", "dtype": dtype, "rank": rank} for rank in ranks)
    for dtype in ("float32", "float64"):
        for rank in (0, 2, 5):
            rows.extend({"kind": "nonleaf", "dtype": dtype, "rank": rank, "flag": flag}
                        for flag in (False, True))
    need(len(rows) == 160, "fixed population size")
    for i, row in enumerate(rows, 1):
        row["name"] = f"{i:03d}-{row['kind']}-{row['dtype']}-r{row['rank']}"
    return rows


def shape(rank):
    return () if rank == 0 else (2,) + (1,) * (rank - 1)


def pack(dtype, values):
    if dtype == "bfloat16":
        return b"".join(struct.pack("<f", x)[2:] for x in values)
    if dtype in COMPLEX:
        form = "ff" if dtype == "complex64" else "dd"
        return b"".join(struct.pack("<" + form, complex(x).real, complex(x).imag) for x in values)
    form = {"float32": "f", "float64": "d", "float16": "e", "bool": "?", "uint8": "B",
            "int8": "b", "int16": "h", "int32": "i", "int64": "q"}[dtype]
    return b"".join(struct.pack("<" + form, x) for x in values)


def literal(dtype, dimensions, *, seed=False):
    values = [4, 6] if seed else [2, 3]
    if dtype in COMPLEX:
        values = [4 + 2j, 6 - 3j] if seed else [2 + 1j, 3 - 1j]
    return pack(dtype, values[:math.prod(dimensions)])


def snapshot(tensor):
    m = tensor.metadata()
    return {"handle": tensor._handle, "shape": list(m.shape), "strides": list(m.strides),
            "numel": m.numel, "dtype": m.dtype.name, "is_leaf": m.is_leaf,
            "incarnation": m.incarnation, "storage_id": m.storage_id,
            "version_id": m.version_id, "version": m.version,
            "offset": m.storage_offset_bytes, "storage_bytes": m.storage_bytes,
            "bytes": tensor.to_bytes().hex()}


def expect_runtime(action, phrase):
    try:
        action()
    except Exception as error:
        need(type(error) is RuntimeError and phrase in str(error),
             "precise RuntimeError contract required; received " + repr(error))
        return {"type": type(error).__name__, "message": str(error)}
    raise AssertionError("required RuntimeError was not raised")


def exercise(ht, session, case, observation, held):
    dimensions = (0, 1) if case["kind"] == "empty" else shape(case["rank"])
    dtype = getattr(ht, case["dtype"])
    tracked = case["kind"] in ("backward", "nonleaf")
    x = session.from_bytes(literal(case["dtype"], dimensions), dimensions,
                           dtype=dtype, requires_grad=tracked)
    held.append(x)
    before = snapshot(x)
    observation["before"] = before
    need(x.is_leaf and x.requires_grad is tracked, "native initial leaf and flag state")
    kind = case["kind"]
    if kind in ("flags", "empty"):
        flags = (False, False) if case["dtype"] in INTEGRAL else (True, False, True, False)
        for flag in flags:
            x.requires_grad = flag
            need(x.requires_grad is flag and x.is_leaf, "native flag transition")
            need(snapshot(x) == before, "flag change preserves physical state and version")
            need(x.grad is None, "flag-only transitions must not allocate gradients")
        if case["dtype"] in INTEGRAL:
            observation["rejection"] = expect_runtime(
                lambda: setattr(x, "requires_grad", True), "floating point and complex dtype")
            need(x.requires_grad is False and snapshot(x) == before, "integral refusal is atomic")
    elif kind == "invalid_bool":
        invalid = {"zero": 0, "one": 1, "none": None, "string": "True",
                   "list": [], "float": 1.0}[case["invalid"]]
        observation["rejection"] = expect_runtime(
            lambda: setattr(x, "requires_grad", invalid), "requires_grad must be a bool")
        need(x.requires_grad is False and snapshot(x) == before, "invalid value is atomic")
    elif kind == "delete":
        observation["rejection"] = expect_runtime(
            lambda: delattr(x, "requires_grad"), "requires_grad must be a bool")
        need(x.requires_grad is False and snapshot(x) == before, "attribute deletion is atomic")
    elif kind == "nonleaf":
        y = x * x
        held.append(y)
        need(not y.is_leaf and y.requires_grad, "native tracked nonleaf required")
        y_before = snapshot(y)
        observation["nonleaf_before"] = y_before
        observation["rejection"] = expect_runtime(
            lambda: setattr(y, "requires_grad", case["flag"]),
            "you can only change requires_grad flags of leaf variables.")
        need(y.requires_grad and snapshot(y) == y_before, "nonleaf refusal is atomic")
        need(snapshot(x) == before and x.requires_grad, "nonleaf refusal preserves leaf")
    elif kind == "backward":
        seed_raw = literal(case["dtype"], dimensions, seed=True)
        seed = session.from_bytes(seed_raw, dimensions, dtype=dtype)
        held.append(seed)
        seed_before = snapshot(seed)
        x.backward(seed)
        gradient = x.grad
        need(gradient is not None, "native backward binds a gradient")
        held.append(gradient)
        gradient_before = snapshot(gradient)
        need(gradient.to_bytes() == seed_raw, "identity leaf VJP equals exact seed bytes")
        observation["gradient_before_disable"] = gradient_before
        x.requires_grad = False
        need(x.requires_grad is False and x.is_leaf and snapshot(x) == before,
             "disabling a bound leaf preserves physical metadata")
        queried = x.grad
        need(queried is not None, "disabled leaf retains its existing gradient")
        held.append(queried)
        need(snapshot(queried) == gradient_before, "disabled-leaf gradient identity preserved")
        need(session.audit(), "disabled leaf and binding satisfy ownership audit")
        observation["disabled_backward_rejection"] = expect_runtime(
            lambda: x.backward(seed), "does not require grad")
        need(snapshot(gradient) == gradient_before and snapshot(seed) == seed_before,
             "disabled backward does not mutate bound gradient or seed")
        x.requires_grad = True
        need(x.requires_grad and snapshot(x) == before, "reenabling preserves leaf")
        x.grad = None
        need(x.grad is None, "native gradient clear removes binding")
        need(snapshot(gradient) == gradient_before, "clear preserves held public gradient")
        x.backward(seed)
        replacement = x.grad
        need(replacement is not None and replacement.to_bytes() == seed_raw,
             "backward after clear binds exact fresh seed gradient")
        held.append(replacement)
        need(snapshot(gradient) == gradient_before and snapshot(seed) == seed_before,
             "new accumulation preserves old public gradient and seed")
        x.grad = None
        need(x.grad is None and snapshot(x) == before, "second clear complete and atomic")
        observation["rebound_gradient"] = snapshot(replacement)
    else:
        raise AssertionError("unknown frozen case kind")
    observation["after"] = snapshot(x)
    observation["requires_grad_after"] = x.requires_grad


def trace_checker():
    path = Path(__file__).resolve().parents[1] / "python_sgd_lifecycle_r52_v1/run.py"
    spec = importlib.util.spec_from_file_location("requires_grad_trace", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.check_trace, pin(path.read_bytes())


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--client", type=Path, required=True)
    p.add_argument("--binary", type=Path, required=True)
    p.add_argument("--expected-sha256", required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--label", required=True)
    a = p.parse_args()
    need(not a.output.exists() and not sys.flags.optimize, "fresh output and assertions required")
    client = a.client.resolve()
    paths = sorted((client / "heptatorch").glob("*.py"))
    need(len(paths) == 14, "complete fourteen-file client required")
    sources = {path.name: pin(path.read_bytes()) for path in paths}
    native = pin(a.binary.read_bytes())
    need(native["sha256"] == a.expected_sha256, "exact native image required")
    check_trace, trace_source = trace_checker()
    sys.path.insert(0, str(client))
    import heptatorch as ht
    need(Path(ht.__file__).resolve() == client / "heptatorch/__init__.py", "selected client import")
    a.output.mkdir(parents=True, exist_ok=False)
    cases = plan()
    write_json(a.output / "plan.json", cases)
    rows = []
    for case in cases:
        row = {"case": case, "status": "FAIL", "observation": {}}
        held, cleanup = [], []
        trace = a.output / case["name"]
        try:
            with ht.TensorSession(a.binary, expected_sha256=a.expected_sha256,
                                  trace_directory=trace, timeout=120) as session:
                try:
                    exercise(ht, session, case, row["observation"], held)
                    row["status"] = "PASS"
                except BaseException:
                    row["error"] = traceback.format_exc()
                finally:
                    seen = set()
                    for tensor in reversed(held):
                        if id(tensor) in seen:
                            continue
                        seen.add(id(tensor))
                        if not tensor._released:
                            try:
                                tensor.release()
                            except BaseException:
                                cleanup.append(traceback.format_exc())
                    try:
                        need(session.audit(), "post-release complete native ownership audit")
                    except BaseException:
                        cleanup.append(traceback.format_exc())
                    if cleanup:
                        row["cleanup_errors"] = cleanup
                        row["status"] = "FAIL"
            row["frames"] = check_trace(trace, native)
        except BaseException:
            row["status"] = "FAIL"
            row["process_or_trace_error"] = traceback.format_exc()
        finally:
            ht.set_grad_enabled(True)
        rows.append(row)
        write_json(a.output / (case["name"] + ".json"), row)
        print(json.dumps({"case": case["name"], "status": row["status"],
                          "error": row.get("error", row.get("process_or_trace_error")),
                          "cleanup_errors": row.get("cleanup_errors", [])}), flush=True)
    unchanged = (sources == {path.name: pin(path.read_bytes()) for path in paths}
                 and native == pin(a.binary.read_bytes()))
    passed = sum(row["status"] == "PASS" for row in rows)
    report = {"schema": "heptatorch.requires-grad-attribute.native.r53.v2", "label": a.label,
              "status": "PASS" if unchanged and passed == len(cases) else "FAIL",
              "passed": passed, "total": len(cases), "cases": rows, "native": native,
              "client": str(client), "sources": sources, "all_inputs_unchanged": unchanged,
              "runner": pin(Path(__file__).read_bytes()), "trace_checker": trace_source,
              "plan": pin((a.output / "plan.json").read_bytes()),
              "frames": sum(row.get("frames", 0) for row in rows),
              "version_note": "New frozen v2 controller after executor replacement; not recovered v1 bytes.",
              "numerical_oracle": "Exact dyadic and complex identity-leaf VJP seed bytes",
              "tensor_arithmetic": "HIA native commands", "whole_pytorch_rewrite_complete": False}
    write_json(a.output / "report.json", report)
    print(json.dumps({"status": report["status"], "passed": passed, "total": len(cases),
                      "frames": report["frames"]}, sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
