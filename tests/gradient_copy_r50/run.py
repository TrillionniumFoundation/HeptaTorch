#!/usr/bin/env python3
"""Exercise live complex cast owners, external gradient writes, and copy guards."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import time
import traceback

SHAPES = ((), (1,), (2,), (1, 2), (1, 1, 2), (1, 1, 1, 2))


def require(value, message):
    if not value:
        raise AssertionError(message)


def identity(path):
    raw = Path(path).read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def nested(value, shape):
    return [nested(value, shape[1:]) for _ in range(shape[0])] if shape else value


def flatten(value):
    return [item for part in value for item in flatten(part)] if isinstance(value, list) else [value]


def snapshot(tensor):
    return {"values": [[complex(v).real, complex(v).imag] for v in flatten(tensor.tolist())],
            "shape": list(tensor.shape), "dtype": tensor.dtype.name,
            "version": tensor._version, "requires_grad": tensor.requires_grad,
            "is_leaf": tensor.is_leaf}


def positive(case, module, session, checkpoint):
    source, target, shape = case["source"], case["target"], case["shape"]
    x = session.tensor(nested(1.25, shape), dtype=getattr(module, source), requires_grad=True)
    checkpoint("source")
    y = x.to(dtype=getattr(module, target), copy=True)
    checkpoint("live-cast")
    if case["retain"]:
        y.retain_grad()
        checkpoint("retained-cast")
    seed = session.tensor(nested(1 + 0.5j, shape), dtype=getattr(module, target))
    y.backward(seed, retain_graph=True)
    checkpoint("backward")
    leaf = x.grad
    retained = y.grad if case["retain"] else None
    require(leaf is not None, "leaf gradient materialized")
    first = snapshot(leaf)
    require(first["values"] == [[1.0, 0.0]] * math.prod(shape), "real leaf adjoint")
    require(first["dtype"] == source and first["shape"] == list(shape), "leaf dtype and shape")
    require(not first["requires_grad"] and first["is_leaf"], "external gradient is an untracked leaf")
    retained_before = snapshot(retained) if retained is not None else None
    checkpoint("materialized-gradients")
    replacement = session.tensor(nested(4.0, shape), dtype=getattr(module, source))
    require(leaf.copy_(replacement) is leaf, "copy preserves gradient object identity")
    copied = snapshot(leaf)
    require(copied["values"] == [[4.0, 0.0]] * math.prod(shape), "native gradient copy values")
    require(copied["version"] == first["version"] + 1, "copy increments version once")
    checkpoint("gradient-copy")
    require(leaf.add_(2) is leaf, "add preserves gradient object identity")
    added = snapshot(leaf)
    require(added["values"] == [[6.0, 0.0]] * math.prod(shape), "native gradient add values")
    require(added["version"] == first["version"] + 2, "add increments version once")
    require(x.grad is leaf, "gradient binding preserves the held object")
    require(snapshot(x)["values"] == [[1.25, 0.0]] * math.prod(shape)
            and x._version == y._version == 0, "gradient writes preserve forward data and versions")
    if retained is not None:
        require(snapshot(retained) == retained_before, "retained gradient has independent storage")
    checkpoint("gradient-add")
    return {"first": first, "copied": copied, "added": added,
            "retained_unchanged": retained is None or snapshot(retained) == retained_before}


def negative(case, module, session, checkpoint):
    name = case["name"]
    if name == "guard-tracked-leaf":
        destination = session.tensor([1.0, 2.0], requires_grad=True)
        source = session.tensor([3.0, 4.0])
        expected_type, expected_text = RuntimeError, "a leaf Variable that requires grad"
        watched = destination
    elif name == "guard-shape":
        destination = session.tensor([1.0, 2.0])
        source = session.tensor([3.0, 4.0, 5.0])
        expected_type, expected_text = RuntimeError, "must match the size"
        watched = destination
    elif name == "guard-dtype":
        destination = session.tensor([1.0, 2.0], dtype=module.float32)
        source = session.tensor([3.0, 4.0], dtype=module.float64)
        expected_type, expected_text = NotImplementedError, "equal float32/float64 dtypes"
        watched = destination
    elif name == "guard-overlap":
        watched = session.tensor([1.0, 2.0, 3.0])
        destination = watched.as_strided((2,), (1,), 0)
        source = watched.as_strided((2,), (1,), 1)
        expected_type, expected_text = RuntimeError, "some elements of the input tensor"
    else:
        require(name == "guard-internal-overlap", "known negative control")
        watched = session.tensor([1.0])
        destination = watched.as_strided((2,), (0,), 0)
        source = session.tensor([3.0, 4.0])
        expected_type, expected_text = RuntimeError, "more than one element of the written-to tensor"
    before = snapshot(watched)
    checkpoint("guard-before")
    try:
        destination.copy_(source)
    except expected_type as error:
        require(expected_text in str(error), "original copy guard diagnostic")
        rejection = {"type": type(error).__name__, "message": str(error)}
    else:
        raise AssertionError("copy guard accepted an invalid mutation")
    require(snapshot(watched) == before, "rejected copy preserves data and version")
    checkpoint("guard-after")
    return {"rejection": rejection, "unchanged": before}


def cases():
    result = []
    for source in ("float32", "float64"):
        for target in ("complex64", "complex128"):
            for shape in SHAPES:
                for retain in (False, True):
                    result.append({"name": f"{source}-{target}-r{len(shape)}-n{math.prod(shape)}-retain{int(retain)}",
                                   "source": source, "target": target, "shape": shape, "retain": retain})
    result.extend({"name": name} for name in ("guard-tracked-leaf", "guard-shape", "guard-dtype",
                                               "guard-overlap", "guard-internal-overlap"))
    require(len(result) == 53 and len({c["name"] for c in result}) == 53, "fixed 48 + 5 population")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--case")
    args = parser.parse_args()
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "run with -I -S -B and assertions enabled")
    client, binary, output = (p.resolve() for p in (args.client, args.binary, args.output))
    require(not output.exists(), "fresh output required")
    output.mkdir(parents=True)
    selected = [c for c in cases() if args.case is None or c["name"] == args.case]
    require(selected, "known case selector")
    clients = {p.relative_to(client).as_posix(): identity(p) for p in sorted(client.rglob("*.py"))}
    require(len(clients) == 14, "complete selected 14-file client")
    native = identity(binary)
    sys.path.insert(0, str(client))
    import heptatorch as module
    require(Path(module.__file__).resolve().is_relative_to(client), "selected client import")
    report = {"schema": "heptatorch.gradient-copy-r50.tests.v1", "status": "RUNNING",
              "binary": {"path": str(binary), **native}, "client": clients,
              "controller": identity(__file__), "population": [c["name"] for c in selected],
              "full_population": args.case is None, "cases": [], "passed": 0, "failed": 0,
              "numerical_fallback": False, "whole_owner_wire_qualification": False,
              "full_pytorch_rewrite_complete": False}
    started = time.monotonic()

    def persist():
        report["elapsed_seconds"] = time.monotonic() - started
        (output / "RESULT.json").write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n")

    for ordinal, case in enumerate(selected):
        row = {"name": case["name"], "status": "FAIL", "checkpoints": []}
        try:
            with module.TensorSession(binary, expected_sha256=native["sha256"], timeout=30) as session:
                def checkpoint(label):
                    require(session.audit(), "live native owner audit: " + label)
                    row["checkpoints"].append({"label": label, "frames": session.native._completed})
                operation = negative if case["name"].startswith("guard-") else positive
                row["observed"] = operation(case, module, session, checkpoint)
                checkpoint("released-local-tensors")
                row["frames"] = session.native._completed
            require(session.native._process.returncode == 0 and not session.native.cleanup_errors,
                    "clean native process terminal")
            row.update(status="PASS", native_exit_code=session.native._process.returncode)
            report["passed"] += 1
        except Exception as error:
            row["error"] = {"type": type(error).__name__, "message": str(error), "traceback": traceback.format_exc()}
            report["failed"] += 1
        report["cases"].append(row)
        persist()
        print(f"{ordinal + 1}/{len(selected)} {row['status']} {case['name']}", flush=True)
    report["status"] = "PASS" if report["failed"] == 0 else "FAIL"
    try:
        require(identity(binary) == native and all(identity(client / name) == pin for name, pin in clients.items()),
                "native image and clients unchanged")
        require(not any(n in ("torch", "numpy") or n.startswith(("torch.", "numpy.")) for n in sys.modules),
                "no external numerical implementation")
        report["inputs_unchanged"] = True
    except Exception as error:
        report.update(status="ERROR", integrity_error=str(error))
    persist()
    print(json.dumps({k: report[k] for k in ("status", "passed", "failed")}, sort_keys=True))
    return int(report["status"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
