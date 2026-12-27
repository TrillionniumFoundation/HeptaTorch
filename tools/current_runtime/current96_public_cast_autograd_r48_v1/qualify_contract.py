#!/usr/bin/env python3
"""Check native cast IEEE boundaries, copy identity, versions and wire guards."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import traceback

sys.dont_write_bytecode = True


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def packed(dtype, values):
    return struct.pack("<" + ("f" if dtype == "float32" else "d") * len(values), *values)


def decoded(dtype, raw):
    width = 4 if dtype == "float32" else 8
    return struct.unpack("<" + ("f" if width == 4 else "d") * (len(raw) // width), raw)


def contract(session, ht, source_dtype, target_dtype):
    values = [0., -0., 0.1, -0.1, 1. + 2. ** -24, 1. + 2. ** -23,
              2. ** -149, 2. ** -150, 2. ** -126, 3.4028234663852886e38,
              math.inf, -math.inf, math.nan]
    raw = packed(source_dtype, values)
    shape = (len(values),)
    root = session.from_bytes(raw, shape, dtype=getattr(ht, source_dtype), requires_grad=True)
    require(root.to(getattr(ht, source_dtype)) is root, "same-dtype no-copy identity")
    with ht.no_grad():
        require(root.to(getattr(ht, source_dtype)) is root, "no_grad no-copy identity")
    result = root.to(getattr(ht, target_dtype), copy=True)
    expected = packed(target_dtype, decoded(source_dtype, raw))
    actual = result.to_bytes()
    width = 4 if target_dtype == "float32" else 8
    require(len(actual) == len(expected), "cast byte count")
    for offset in range(0, len(actual), width):
        a, e = actual[offset:offset + width], expected[offset:offset + width]
        require(math.isnan(decoded(target_dtype, a)[0]) if math.isnan(decoded(target_dtype, e)[0])
                else a == e, "IEEE cast bytes, including signed zero and ties")
    if source_dtype == target_dtype:
        require(actual == raw, "same-dtype copy preserves every input bit")
    require(type(result.grad_fn).__name__ == "ToCopyBackward0", "copy graph type")
    first = result.metadata()
    before_version = root._version
    with ht.no_grad():
        root.fill_(7.)
    require(root._version == before_version + 1, "source mutation increments its version")
    require(result._version == first.version, "copy VersionCounter independence")
    require(result.to_bytes() == actual, "copy values survive source mutation")
    seeds = [0.1, -0.1, 1. + 2. ** -24, 1. + 2. ** -23,
             2. ** -149, 2. ** -150, 2. ** -126, 0., 1., -2., 3., -4., 5.]
    seed_raw = packed(target_dtype, seeds)
    seed = session.from_bytes(seed_raw, shape, dtype=getattr(ht, target_dtype))
    result.backward(seed)
    gradient = root.grad
    require(gradient is not None, "native cast leaf gradient")
    grad_raw = gradient.to_bytes()
    require(grad_raw == packed(source_dtype, decoded(target_dtype, seed_raw)),
            "native cast adjoint rounds to input dtype")
    statuses = []
    for command in [(108, session._handle(root), getattr(ht, target_dtype).value, 2, 0),
                    (109, session._handle(root), getattr(ht, target_dtype).value, 2)]:
        try:
            session.native.command(*command)
        except Exception as error:
            require(getattr(error, "status", None) == 7, "native malformed-copy wire refusal")
            statuses.append(error.status)
        else:
            raise AssertionError("native malformed-copy command was accepted")
        require(session.audit(), "audit after malformed wire refusal")
    for tensor in (gradient, seed, result, root):
        tensor.release()
    require(session.audit(), "audit after releasing every tensor")
    return {"forward_bytes": actual.hex(), "gradient_bytes": grad_raw.hex(),
            "no_copy_identity": True, "independent_version_counter": True,
            "source_mutation_preserved_copy": True, "malformed_wire_statuses": statuses,
            "native_audit": True}


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("native", "client", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    args = p.parse_args()
    native = args.native.resolve(strict=True)
    sha = hashlib.sha256(native.read_bytes()).hexdigest()
    client = args.client.resolve(strict=True)
    sys.path.insert(0, str(client))
    import heptatorch as ht
    require(Path(ht.__file__).resolve().is_relative_to(client), "selected client")
    args.output.mkdir(parents=True, exist_ok=False)
    rows = []
    for source_dtype in ("float32", "float64"):
        for target_dtype in ("float32", "float64"):
            row = {"source_dtype": source_dtype, "target_dtype": target_dtype}
            try:
                with ht.TensorSession(native, expected_sha256=sha,
                                      trace_directory=args.output / "traces" /
                                      (source_dtype + "-" + target_dtype)) as session:
                    row["observations"] = contract(session, ht, source_dtype, target_dtype)
                row["passed"] = True
            except Exception as error:
                row.update(passed=False, error_type=type(error).__name__, error=str(error),
                           traceback=traceback.format_exc())
                print(source_dtype, target_dtype, type(error).__name__, str(error), flush=True)
            rows.append(row)
    report = {"schema": "heptatorch.public-cast-contract.r48.v1", "native_sha256": sha,
              "native": str(native), "client": str(client), "cases": len(rows),
              "passed": sum(row["passed"] for row in rows),
              "failed": sum(not row["passed"] for row in rows), "observations": rows,
              "native_executed": True, "torch_executed": False,
              "reference": "host scalar IEEE packing, independent of native cast implementation",
              "full_pytorch_qualification": False}
    (args.output / "RESULT.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("cases", "passed", "failed")}), flush=True)
    return int(report["failed"] != 0)


if __name__ == "__main__":
    raise SystemExit(main())
