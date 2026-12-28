#!/usr/bin/env python3
"""Check canonical copy/add argument handling and shared native alpha dispatch."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
import traceback
import warnings


def require(value, message):
    if not value:
        raise AssertionError(message)


def identity(path):
    raw = Path(path).read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def snapshot(tensor):
    values = tensor.tolist()
    if not isinstance(values, list):
        values = [values]
    return {"values": [[complex(v).real, complex(v).imag] for v in values],
            "shape": list(tensor.shape), "dtype": tensor.dtype.name,
            "version": tensor._version, "requires_grad": tensor.requires_grad,
            "is_leaf": tensor.is_leaf}


NEGATIVE = (
    "copy-source", "copy-flag", "copy-view-leaf", "copy-view-no-grad",
    "add-other", "add-tensor", "add-dtype", "add-complex", "add-leaf", "add-nonleaf",
    "add-bool-alpha", "add-complex-alpha", "add-invalid-alpha", "add-keyword",
    "add-positional", "add-integer-overflow", "add-float32-overflow",
)
POSITIVE = (
    "copy-nonblocking", "copy-broadcast", "add-zero-alpha", "add-fraction-alpha",
    "add-negative-alpha", "add-bool", "add-legacy", "method-add", "method-sub",
    "functional-add", "functional-sub",
)


def negative(name, module, session, checkpoint):
    tracked = name in ("copy-view-leaf", "copy-view-no-grad", "add-leaf", "add-nonleaf")
    dtype = module.int64 if name == "add-dtype" else module.float32
    watched = session.tensor([1, 2], dtype=dtype, requires_grad=tracked)
    destination = watched
    source = session.tensor([3.0, 4.0])
    if name == "copy-view-leaf":
        destination = watched.as_strided((2,), (1,), 0)
    elif name == "copy-view-no-grad":
        with module.no_grad():
            destination = watched.as_strided((2,), (1,), 0)
    elif name == "add-nonleaf":
        destination = watched * 2
    operations = {
        "copy-source": (lambda: destination.copy_(3), TypeError, "argument 'other'"),
        "copy-flag": (lambda: destination.copy_(source, non_blocking=1), TypeError, "must be bool"),
        "copy-view-leaf": (lambda: destination.copy_(source), RuntimeError, "a view of a leaf Variable"),
        "copy-view-no-grad": (lambda: destination.copy_(source), RuntimeError, "A view was created in no_grad mode"),
        "add-other": (lambda: destination.add_("x"), TypeError, "argument 'other'"),
        "add-tensor": (lambda: destination.add_(source), NotImplementedError, "real numeric scalar"),
        "add-dtype": (lambda: destination.add_(1), NotImplementedError, "float32 and float64"),
        "add-complex": (lambda: destination.add_(1 + 0j), RuntimeError, "can't be cast"),
        "add-leaf": (lambda: destination.add_(1), RuntimeError, "a leaf Variable that requires grad"),
        "add-nonleaf": (lambda: destination.add_(1), NotImplementedError, "tracked nonleaf requires no_grad"),
        "add-bool-alpha": (lambda: destination.add_(1, alpha=True), RuntimeError, "Boolean alpha only supported"),
        "add-complex-alpha": (lambda: destination.add_(1, alpha=1 + 0j), RuntimeError, "alpha must not be a complex number"),
        "add-invalid-alpha": (lambda: destination.add_(1, alpha="x"), TypeError, "argument 'alpha' must be Number"),
        "add-keyword": (lambda: destination.add_(1, beta=2), TypeError, "unrecognized keyword arguments"),
        "add-positional": (lambda: destination.add_(1, 2, 3), TypeError, "positional argument"),
        "add-integer-overflow": (lambda: destination.add_(1, alpha=1 << 64), OverflowError, "int too big to convert"),
        "add-float32-overflow": (lambda: destination.add_(1, alpha=1e300), RuntimeError, "cannot be converted to type float"),
    }
    before, before_destination = snapshot(watched), snapshot(destination)
    checkpoint("before-rejection")
    operation, expected, message = operations[name]
    try:
        operation()
    except expected as error:
        require(message in str(error), "expected rejection diagnostic: " + name)
        observed = {"type": type(error).__name__, "message": str(error)}
    else:
        raise AssertionError("invalid copy/add accepted: " + name)
    require(snapshot(watched) == before and snapshot(destination) == before_destination,
            "rejection preserves destination and base data, versions and metadata")
    checkpoint("after-rejection")
    return {"rejection": observed, "unchanged": before, "destination_unchanged": before_destination}


def positive(name, dtype, module, session, checkpoint):
    destination = session.tensor([1.25, -2.0], dtype=getattr(module, dtype))
    before = snapshot(destination)
    source = None
    caught = []
    checkpoint("before-operation")
    if name.startswith("copy-"):
        source = session.tensor(3.0 if name == "copy-broadcast" else [3.0, 4.0],
                                dtype=getattr(module, dtype))
        result = destination.copy_(source, non_blocking=True)
        expected = [3.0, 3.0] if name == "copy-broadcast" else [3.0, 4.0]
    elif name in ("add-zero-alpha", "add-fraction-alpha", "add-negative-alpha"):
        alpha = {"add-zero-alpha": 0, "add-fraction-alpha": 0.25, "add-negative-alpha": -2}[name]
        expected = {"add-zero-alpha": [1.25, -2.0], "add-fraction-alpha": [2.0, -1.25],
                    "add-negative-alpha": [-4.75, -8.0]}[name]
        result = destination.add_(3, alpha=alpha)
    elif name == "add-bool":
        result, expected = destination.add_(True), [2.25, -1.0]
    elif name == "add-legacy":
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter("always")
            result = destination.add_(2, 3)
        caught = [{"category": w.category.__name__, "message": str(w.message)} for w in captured]
        require(len(caught) == 1 and "deprecated" in caught[0]["message"], "legacy warning")
        expected = [7.25, 4.0]
    else:
        source = session.tensor([2.0, 4.0], dtype=getattr(module, dtype))
        subtract = name.endswith("sub")
        operation = "sub" if subtract else "add"
        result = (getattr(module, operation)(destination, source, alpha=0.25)
                  if name.startswith("functional-")
                  else getattr(destination, operation)(source, alpha=0.25))
        expected = [0.75, -3.0] if subtract else [1.75, -1.0]
    after = snapshot(result)
    require(after["values"] == [[v, 0.0] for v in expected], "native copy/alpha values")
    require(after["dtype"] == dtype and after["shape"] == [2], "result dtype and shape")
    require(not after["requires_grad"] and after["is_leaf"], "untracked result metadata")
    if name.startswith(("method-", "functional-")):
        require(result is not destination and snapshot(destination) == before, "out-of-place input preserved")
    else:
        require(result is destination and after["version"] == before["version"] + 1,
                "in-place identity and one native version bump")
    checkpoint("after-operation")
    return {"before": before, "after": after, "warnings": caught}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "run with -I -S -B and assertions enabled")
    client, binary, output = (p.resolve() for p in (args.client, args.binary, args.output))
    require(not output.exists(), "fresh output required")
    output.mkdir(parents=True)
    pins = {p.relative_to(client).as_posix(): identity(p) for p in sorted(client.rglob("*.py"))}
    require(len(pins) == 14, "complete selected client")
    native = identity(binary)
    sys.path.insert(0, str(client))
    import heptatorch as module
    require(Path(module.__file__).resolve().is_relative_to(client), "selected client import")
    cases = [(name, None) for name in NEGATIVE]
    cases += [(name, dtype) for dtype in ("float32", "float64") for name in POSITIVE]
    require(len(cases) == 39, "fixed 17 rejection + 22 native operation population")
    references = None
    if args.reference:
        prior = json.loads(args.reference.read_bytes())
        require(prior["status"] == "PASS" and prior["binary"] == native, "passing reference on same native image")
        references = {r["name"]: r["observed"] for r in prior["cases"]}
        require(len(references) == len(cases), "complete reference population")
    report = {"schema": "heptatorch.canonical-copy-r50.guards.v1", "status": "RUNNING",
              "binary": native, "client": pins, "controller": identity(__file__),
              "reference": identity(args.reference) if args.reference else None,
              "cases": [], "passed": 0, "failed": 0, "numerical_fallback": False,
              "full_pytorch_rewrite_complete": False}
    started = time.monotonic()

    def persist():
        report["elapsed_seconds"] = time.monotonic() - started
        (output / "RESULT.json").write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n")

    for name, dtype in cases:
        key = name if dtype is None else name + "-" + dtype
        row = {"name": key, "status": "FAIL", "checkpoints": []}
        try:
            with module.TensorSession(binary, expected_sha256=native["sha256"], timeout=30) as session:
                def checkpoint(label):
                    require(session.audit(), "live native audit: " + label)
                    row["checkpoints"].append(label)
                row["observed"] = (negative(name, module, session, checkpoint) if dtype is None
                                   else positive(name, dtype, module, session, checkpoint))
                checkpoint("released-local-tensors")
                row["frames"] = session.native._completed
            require(session.native._process.returncode == 0 and not session.native.cleanup_errors,
                    "clean native process terminal")
            if references is not None:
                require(row["observed"] == references[key], "matching client semantic parity")
            row.update(status="PASS", native_exit_code=0)
            report["passed"] += 1
        except Exception as error:
            row["error"] = {"type": type(error).__name__, "message": str(error), "traceback": traceback.format_exc()}
            report["failed"] += 1
        report["cases"].append(row)
        persist()
    report["status"] = "PASS" if report["failed"] == 0 else "FAIL"
    try:
        require(identity(binary) == native and all(identity(client / n) == pin for n, pin in pins.items()),
                "image and clients unchanged")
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
