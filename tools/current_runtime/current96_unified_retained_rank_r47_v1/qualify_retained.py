#!/usr/bin/env python3
"""Run 48 native retained-chain lifetime cases with complete wire traces.

The reference is an elementary physical-storage scatter calculation. No
PyTorch execution, Python tensor backend, or native fallback is involved.
Every failed case remains in the report and produces a nonzero exit status.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import traceback


DTYPES = ("float32", "float64")
PATTERNS = ("forward", "reverse", "eager", "root-release", "retained-middle", "last-only")


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def flat(value):
    return [item for row in value for item in flat(row)] if isinstance(value, list) else [value]


def create(session, ht, dtype, values, shape, *, requires_grad=False):
    raw = struct.pack("<" + ("f" if dtype == "float32" else "d") * len(values), *values)
    return session.from_bytes(raw, shape, dtype=getattr(ht, dtype), requires_grad=requires_grad)


def chain_case(session, ht, dtype, source_rank, scalar, pattern):
    shape = (2,) + (1,) * (source_rank - 2) + (3,)
    parent = create(session, ht, dtype, list(range(6)), shape, requires_grad=True)
    parent_meta = parent.metadata()
    base = 3 if pattern in ("reverse", "root-release", "last-only") else 0
    chain = [parent.as_strided((1, 1, 1, 3), (3, 3, 3, 1), base)]
    released = set()
    release_order = []

    def release(tensor, label):
        if id(tensor) not in released:
            tensor.release()
            released.add(id(tensor))
            release_order.append(label)

    targets = [((1, 1, 3), (3, 3, 1), base), ((1, 3), (3, 1), base),
               ((3,), (1,), base)]
    if scalar:
        targets.append(((), (), base + 1))
    for target_shape, target_strides, offset in targets:
        previous = chain[-1]
        chain.append(previous.as_strided(target_shape, target_strides, offset))
        if pattern == "eager":
            release(previous, "view-" + str(len(chain) - 2))
    final = chain[-1]
    meta = final.metadata()
    expected_values = [base + 1] if scalar else [base, base + 1, base + 2]
    require(flat(final.tolist()) == expected_values, "chained view values")
    require(meta.storage_id == parent_meta.storage_id, "chained view Storage alias")
    require(meta.version_id == parent_meta.version_id, "chained view Version alias")
    require(meta.dtype is getattr(ht, dtype), "chained view dtype")
    require(final.requires_grad, "chained view remains differentiable")

    middle = chain[1] if pattern == "retained-middle" else None
    if middle is not None:
        middle.retain_grad()
    if pattern == "root-release":
        final.retain_grad()
        release(parent, "parent")
    indexes = list(range(len(chain) - 1))
    if pattern == "reverse":
        indexes.reverse()
    if pattern == "last-only":
        indexes = indexes[-1:]
    for index in indexes:
        if chain[index] is not middle:
            release(chain[index], "view-" + str(index))
    require(flat(final.tolist()) == expected_values, "view values after intermediate release")
    require(session.audit(), "native audit before backward after public releases")

    seeds = [2] if scalar else [1, 2, 3]
    seed_shape = () if scalar else (3,)
    seed = create(session, ht, dtype, seeds, seed_shape)
    expected = [0] * 6
    if scalar:
        expected[base + 1] = 2
    else:
        expected[base:base + 3] = seeds
    final.backward(seed, retain_graph=True)
    first = final.grad if pattern == "root-release" else parent.grad
    require(first is not None, "retained derivative must be available")
    first_values = flat(first.tolist())
    first_version = first._version
    wanted = seeds if pattern == "root-release" else expected
    require(first_values == wanted, "first derivative after intermediate release")
    middle_first = None
    middle_values = None
    if middle is not None:
        middle_first = middle.grad
        require(middle_first is not None, "retained intermediate derivative")
        middle_values = flat(middle_first.tolist())
        require(middle_values == ([0, 2, 0] if scalar else seeds),
                "intermediate derivative must preserve the selected view geometry")
    final.backward(seed)
    second = final.grad if pattern == "root-release" else parent.grad
    second_values = flat(second.tolist())
    second_version = second._version
    require(second_values == [2 * value for value in wanted], "accumulated derivative")
    middle_second = None
    if middle is not None:
        middle_second = middle.grad
        require(flat(middle_second.tolist()) == [2 * value for value in middle_values],
                "accumulated retained intermediate derivative")
    require(session.audit(), "native audit after repeated backward")

    for label, tensor in (("first-gradient", first), ("second-gradient", second),
                           ("middle-first-gradient", middle_first),
                           ("middle-second-gradient", middle_second), ("seed", seed)):
        if tensor is not None:
            release(tensor, label)
    for index in reversed(range(len(chain))):
        release(chain[index], "view-" + str(index))
    release(parent, "parent")
    require(session.audit(), "native audit after releasing every public test handle")
    return {"source_shape": shape, "scalar": scalar, "pattern": pattern,
            "storage_offset": base, "values": expected_values, "seed": seeds,
            "first_gradient": first_values, "second_gradient": second_values,
            "first_version": first_version, "second_version": second_version,
            "retained_middle_first_gradient": middle_values,
            "release_order": release_order, "storage_alias": True,
            "version_alias": True, "audit_before_backward": True,
            "audit_after_backward": True, "audit_after_all_public_releases": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", required=True, type=Path)
    parser.add_argument("--native", required=True, type=Path)
    parser.add_argument("--native-sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    native = args.native.resolve(strict=True)
    native_identity = identity(native.read_bytes())
    require(native_identity["sha256"] == args.native_sha256, "explicit native image identity")
    client = args.client.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(client))
    import heptatorch as ht
    require(Path(ht.__file__).resolve().is_relative_to(client), "selected native client imported")
    client_files = {path.relative_to(client).as_posix(): identity(path.read_bytes())
                    for path in sorted(client.rglob("*")) if path.is_file()}
    require(len(client_files) == 14, "complete client14 tree")
    observations = []
    for dtype in DTYPES:
        for source_rank in (5, 6):
            for scalar in (False, True):
                for pattern in PATTERNS:
                    name = f"{dtype}-rank{source_rank}-{'scalar' if scalar else 'vector'}-{pattern}"
                    row = {"case": name}
                    try:
                        with ht.TensorSession(native, expected_sha256=args.native_sha256,
                                              trace_directory=output / "traces" / name) as session:
                            row["result"] = chain_case(session, ht, dtype, source_rank, scalar, pattern)
                        row["passed"] = True
                    except Exception as error:
                        row.update(passed=False, error_type=type(error).__name__, error=str(error),
                                   traceback=traceback.format_exc())
                    observations.append(row)
    require(len(observations) == 48, "fixed 48-case matrix")
    passed = sum(row["passed"] for row in observations)
    traces = {path.relative_to(output).as_posix(): identity(path.read_bytes())
              for path in sorted((output / "traces").rglob("*")) if path.is_file()}
    report = {"schema": "heptatorch.retained-chain-lifetime.native.r47.v1",
              "native": str(native), "native_identity": native_identity,
              "client": str(client), "client_files": client_files,
              "cases": len(observations), "passed": passed, "failed": len(observations) - passed,
              "native_executed": True, "Torch_executed": False,
              "full_PyTorch_qualification": False,
              "scope": "F32/F64 retained inline chain lifetime after intermediate public release",
              "gradient_versions_are_observations_not_PyTorch_equivalence_claims": True,
              "wire_traces": traces, "observations": observations}
    (output / "RESULT.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("cases", "passed", "failed")}))
    return 0 if passed == len(observations) else 1


if __name__ == "__main__":
    raise SystemExit(main())
