#!/usr/bin/env python3
"""Replace only round's Tensor traversal and output-layout selection."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def body(source, name):
    matches = list(re.finditer(rb"^fn " + name.encode() + rb"\(", source, re.M))
    if len(matches) != 1:
        raise ValueError("expected exactly one native function: " + name)
    start = matches[0].start()
    return source[start:source.index(b"\nend\n", start) + 5]


def contract():
    result = json.loads((HERE / "source-contract.json").read_bytes())
    if result["schema"] != "heptatorch.round-strided-source.v1":
        raise ValueError("unexpected strided-round source contract")
    if result["changed_functions"] != ["opt_in_round_rne"]:
        raise ValueError("unexpected strided-round changed-function set")
    if sha((HERE / "round.hepta").read_bytes()) != result["kernel_sha256"]:
        raise ValueError("strided-round HIA kernel digest mismatch")
    return result


def transform(parent):
    """Exact function transition, also usable after a separately verified composition."""
    pins = contract()
    old = body(parent, "opt_in_round_rne")
    if sha(old) != pins["parent_function_sha256"]:
        raise ValueError("unexpected native round predecessor")
    for name, digest in pins["unchanged_word_functions"].items():
        if sha(body(parent, name)) != digest:
            raise ValueError("round dependency changed: " + name)
    new = (HERE / "round.hepta").read_bytes()
    if body(new, "opt_in_round_rne") != new:
        raise ValueError("strided-round file must contain precisely one complete function")
    result = parent.replace(old, new, 1)
    if result.replace(new, old, 1) != parent:
        raise ValueError("strided-round source transition did not reverse exactly")
    return result


def project(parent):
    if sha(parent) != contract()["parent_source_sha256"]:
        raise ValueError("the exact qualified round851 predecessor is required")
    return transform(parent)


def source_pin_report(parent, candidate):
    expected = project(parent)
    if candidate != expected:
        raise ValueError("candidate is not the exact strided-round projection")
    pins = contract()
    old_names = re.findall(rb"^fn ([A-Za-z0-9_]+)\(", parent, re.M)
    new_names = re.findall(rb"^fn ([A-Za-z0-9_]+)\(", candidate, re.M)
    if old_names != new_names:
        raise ValueError("strided-round changed the native function inventory")
    for name in old_names:
        if name != b"opt_in_round_rne" and body(parent, name.decode()) != body(candidate, name.decode()):
            raise ValueError("unrelated native function changed")
    return {
        "schema": "heptatorch.round-strided-source-pins.v1",
        "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
        "parent_source_sha256": sha(parent), "source_sha256": sha(candidate),
        "parent_function_sha256": pins["parent_function_sha256"],
        "kernel_sha256": pins["kernel_sha256"],
        "projector_sha256": sha(Path(__file__).read_bytes()),
        "contract_sha256": sha((HERE / "source-contract.json").read_bytes()),
        "functions": len(old_names), "changed_functions": pins["changed_functions"],
        "unchanged_dependencies": pins["unchanged_word_functions"],
        "exact_inverse_verified": True, "unrelated_functions_byte_identical": True,
        "canonical_credit": False, "native_executed": False,
        "full_round_schema_or_derivative_contract_complete": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    parent = args.parent_source.read_bytes()
    result = project(parent)
    report = source_pin_report(parent, result)
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(result)
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", "native-round-strided-avx2",
               "--prefix", "roundstrided", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    (args.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
