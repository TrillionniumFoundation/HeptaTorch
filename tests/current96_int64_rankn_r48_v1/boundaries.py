#!/usr/bin/env python3
"""Check native rank-5 int64 scalar boundaries and preserved error behavior.

The 24 arithmetic cases use independent signed modular laws. Seven rejection
cases verify that failed public requests preserve input bytes, metadata, and
native ownership. No PyTorch or host numerical backend executes these kernels.
"""

import argparse
import hashlib
import json
import operator
from pathlib import Path
import struct
import sys
import traceback


VALUES = (-(1 << 63), (1 << 63) - 1, -3, 0, 2, 17)
SCALARS = (-(1 << 63), (1 << 63) - 1, 0, 1)
SHAPE = (1, 1, 1, 2, 3)
OPERATIONS = {"add": operator.add, "sub": operator.sub, "mul": operator.mul}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def packed(values):
    return struct.pack("<" + "q" * len(values), *values)


def wrap(value):
    return ((value + (1 << 63)) % (1 << 64)) - (1 << 63)


def client_identity(client):
    return {path.relative_to(client).as_posix(): pin(path.read_bytes())
            for path in sorted(client.rglob("*.py"))}


def arithmetic_case(session, ht, tensor, initial, scalar, operation, reverse):
    result = None
    try:
        result = operation(scalar, tensor) if reverse else operation(tensor, scalar)
        expected = [wrap(operation(scalar, value) if reverse else operation(value, scalar))
                    for value in VALUES]
        actual = result.to_bytes()
        require(actual == packed(expected), "independent signed boundary arithmetic")
        require(result.shape == SHAPE and result.dtype is ht.int64,
                "rank and int64 dtype preserved")
        require(not result.requires_grad, "integer result remains untracked")
        require((tensor.to_bytes(), tensor.metadata()) == initial,
                "arithmetic preserves source bytes and metadata")
        return {"result": actual.hex(), "shape": SHAPE}
    finally:
        if result is not None:
            result.release()


def rejected_case(session, tensor, initial, action, expected_error):
    try:
        result = action()
    except expected_error as error:
        observed = {"error_type": type(error).__name__, "error": str(error)}
    else:
        result.release()
        raise AssertionError("operation unexpectedly admitted")
    require((tensor.to_bytes(), tensor.metadata()) == initial,
            "rejection preserves source bytes and metadata")
    return observed


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--native-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    client, native = args.client.resolve(strict=True), args.native.resolve(strict=True)
    native_identity = pin(native.read_bytes())
    require(native_identity["sha256"] == args.native_sha256, "native identity")
    clients = client_identity(client)
    require(len(clients) == 14, "complete selected client14 required")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(client))
    import heptatorch as ht
    require(Path(ht.__file__).resolve().is_relative_to(client), "selected client imported")
    rows = []

    def execute(row, action, session):
        try:
            row["observed"] = action()
            require(session.audit(), "native ownership audit after case cleanup")
            row["passed"] = True
        except Exception as error:
            row.update(passed=False, error_type=type(error).__name__, error=str(error),
                       traceback=traceback.format_exc())
        rows.append(row)

    with ht.TensorSession(native, expected_sha256=args.native_sha256,
                          trace_directory=output / "wire") as session:
        tensor = session.from_bytes(packed(VALUES), SHAPE, dtype=ht.int64)
        try:
            initial = tensor.to_bytes(), tensor.metadata()
            for scalar in SCALARS:
                for name, operation in OPERATIONS.items():
                    for reverse in (False, True):
                        row = {"scalar": scalar, "operation": name, "reverse": reverse}
                        execute(row, lambda: arithmetic_case(
                            session, ht, tensor, initial, scalar, operation, reverse), session)
            rejections = (
                ("scalar_high", lambda: tensor + (1 << 63), OverflowError),
                ("scalar_low", lambda: tensor + (-(1 << 63) - 1), OverflowError),
                ("scalar_bool", lambda: tensor + True, NotImplementedError),
                ("scalar_float", lambda: tensor + 0.5, TypeError),
                ("alpha_float", lambda: tensor.add(tensor, alpha=0.5), RuntimeError),
                ("alpha_high", lambda: tensor.add(tensor, alpha=1 << 63), OverflowError),
                ("alpha_bool", lambda: tensor.add(tensor, alpha=True), RuntimeError),
            )
            for name, action, expected in rejections:
                row = {"rejection": name, "expected_error": expected.__name__}
                execute(row, lambda: rejected_case(
                    session, tensor, initial, action, expected), session)
        finally:
            tensor.release()
        require(session.audit(), "final native ownership audit")

    require(pin(native.read_bytes()) == native_identity, "native changed during qualification")
    require(client_identity(client) == clients, "selected client changed during qualification")
    require(len(rows) == 31, "complete 24 arithmetic and 7 rejection cases required")
    passed = sum(row["passed"] for row in rows)
    result = {
        "schema": "heptatorch.int64-rankn-boundaries.r48.v1",
        "status": "PASS" if passed == len(rows) else "FAIL",
        "cases": len(rows), "passed": passed, "failed": len(rows) - passed,
        "rows": rows, "native": native_identity, "client_files": clients,
        "qualifier": pin(Path(__file__).read_bytes()),
        "native_executed": True, "torch_executed": False,
        "full_pytorch_qualification": False,
        "reference": "independent signed modular integer laws and existing public rejection contract",
    }
    (output / "RESULT.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "cases", "passed", "failed")},
                     sort_keys=True))
    return int(result["status"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
