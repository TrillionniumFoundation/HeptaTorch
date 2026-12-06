#!/usr/bin/env python3
"""Compose common CPU operators with native strided round and its reverse edge."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "7c694aa22f70e7d9ed4f044fce73ad0e56d730b37fd8a38b3c5a3cd4a8165157"
PINS = {
    "unified_round_arg/compose.py": "e0e73b5c03c0bf56a06a7c96e64730cde42d4d738c33dbed3276d2d67c27d25d",
    "opt_in_round_rne/project.py": "e7b90d99f230b80cfd7ad9a745374381889671e50990e9e4f62ccf6c00a71bf5",
    "opt_in_round_autograd/project.py": "ce8054c811eb4388e45e44f7081804b70bff165562720fb38cc3a35def555adb",
    "opt_in_round_strided/project.py": "3add767d81a59da7ffd64420880cec065630f5d5dbd658e1df9269437697fec3",
    "round_strided_autograd/project.py": "021343f6695032a35e645b15a49dcaa736db965f39d0f9ffef374e3792b601af",
}
CHANGED = {b"opt_in_round_rne", b"partial_apply_node", b"gradient_direct",
           b"to_original_incoming_describe"}
ADDED = {b"opt_in_round_f32_backward"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path):
    full = HERE.parent / path
    if sha(full.read_bytes()) != PINS[path]:
        raise ValueError("component source changed: " + path)
    spec = importlib.util.spec_from_file_location("autograd_" + full.parent.name, full)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compose(parent):
    if sha(parent) != PARENT:
        raise ValueError("the fixed preserving-profile 848 source is required")
    modules = {path: load(path) for path in PINS}
    base = modules["unified_round_arg/compose.py"]
    common, _ = base.compose(parent)
    round_parent = modules["opt_in_round_rne/project.py"].project(parent)
    pair_module = modules["round_strided_autograd/project.py"]
    pair = pair_module.project(round_parent)
    pair_report = pair_module.verify(round_parent, pair)
    old, new, current = map(base.bodies, (round_parent, pair, common))
    changed, added = base.changed(old, new)
    if changed != CHANGED or added != ADDED:
        raise ValueError("unexpected native round transition")
    result = common
    for name in sorted(CHANGED):
        if current[name] != old[name] or result.count(old[name]) != 1:
            raise ValueError("common predecessor differs: " + name.decode())
        result = result.replace(old[name], new[name], 1)
    suffix = b"".join(new[name] for name in sorted(ADDED))
    result += suffix
    inverse = result[:-len(suffix)]
    for name in sorted(CHANGED):
        inverse = inverse.replace(new[name], old[name], 1)
    if inverse != common:
        raise ValueError("round composition cannot recover the complete common source")
    actual = base.bodies(result)
    expected = {**current, **{name: new[name] for name in CHANGED | ADDED}}
    if actual != expected or len(actual) != 854:
        raise ValueError("undeclared native function or source change")
    report = {
        "schema": "heptatorch.unified-autograd-source.v1",
        "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "native_executed": False,
        "parent_source_sha256": PARENT, "common_source_sha256": sha(common),
        "round_parent_source_sha256": sha(round_parent),
        "source_sha256": sha(result), "functions": len(actual),
        "changed_functions": [name.decode() for name in sorted(CHANGED)],
        "added_functions": [name.decode() for name in sorted(ADDED)],
        "round_pair": pair_report, "projector_pins": PINS,
        "exact_inverse_to_common853_verified": True,
        "unrelated_native_functions_unchanged": True,
        "canonical_credit": False, "full_pytorch_rewrite_complete": False,
    }
    return result, report


def source_report(parent, candidate):
    expected, report = compose(parent)
    if candidate != expected:
        raise ValueError("candidate differs from the complete common autograd source")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    source, report = compose(args.parent_source.read_bytes())
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    (args.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", "unified-autograd-854",
               "--prefix", "unaryad", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
