#!/usr/bin/env python3
"""Reproduce common854 from the published common853 and round reverse edge."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT848 = "7c694aa22f70e7d9ed4f044fce73ad0e56d730b37fd8a38b3c5a3cd4a8165157"
COMMON853 = "e5450f4d29c611cd3d857a9ec872cd8d28d2abb18ee7c8ed188a04c82940a9fd"
ROUND852 = "da47363c15cad1f4437fe4774cb09cbcc3882a48d49dcb877688b5e9f071bb9b"
CHANGED = {"opt_in_round_rne", "partial_apply_node", "gradient_direct",
           "to_original_incoming_describe"}
ADDED = {"opt_in_round_f32_backward"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def bodies(raw):
    result = {}
    for match in re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw):
        name = match[1].decode()
        if name in result:
            raise ValueError("duplicate native function: " + name)
        result[name] = raw[match.start():raw.index(b"\nend\n", match.start()) + 5]
    return result


def common_parent(parent848):
    if sha(parent848) != PARENT848:
        raise ValueError("the exact preserving-profile848 parent is required")
    runtime = HERE.parent
    compose_path = runtime / "unified_round_arg/compose.py"
    round_path = runtime / "opt_in_round_rne/project.py"
    derivative_path = runtime / "opt_in_round_autograd/project.py"
    combined = load(compose_path, "zero_ad_common853")
    rounder = load(round_path, "zero_ad_round851")
    derivative = load(derivative_path, "zero_ad_round852")
    common, _ = combined.compose(parent848)
    round851 = rounder.project(parent848)
    round852 = derivative.project(round851)
    if sha(common) != COMMON853 or sha(round852) != ROUND852:
        raise ValueError("published component source identity changed")
    base, old, new = map(bodies, (common, round851, round852))
    changed = {name for name in old if old[name] != new[name]}
    if changed != CHANGED or new.keys() - old.keys() != ADDED:
        raise ValueError("unexpected round reverse-edge transition")
    result = common
    for name in sorted(CHANGED):
        if base[name] != old[name] or result.count(old[name]) != 1:
            raise ValueError("round reverse edge conflicts with common853: " + name)
        result = result.replace(old[name], new[name], 1)
    kernel = (runtime / "opt_in_round_autograd/backward.hepta").read_bytes()
    if bodies(kernel).keys() != ADDED or any(name in base for name in ADDED):
        raise ValueError("unexpected zero-derivative kernel")
    result += kernel
    inverse = result[:-len(kernel)]
    for name in sorted(CHANGED):
        if inverse.count(new[name]) != 1:
            raise ValueError("ambiguous inverse native body")
        inverse = inverse.replace(new[name], old[name], 1)
    if inverse != common:
        raise ValueError("round reverse inverse did not recover exact common853")
    expected = {**base, **{name: new[name] for name in CHANGED | ADDED}}
    if bodies(result) != expected or len(expected) != 854:
        raise ValueError("common854 function inventory changed")
    return result, {
        "schema": "heptatorch.common-round-ad-source.v1",
        "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "native_executed": False,
        "parent848_sha256": PARENT848, "common853_sha256": COMMON853,
        "round851_sha256": sha(round851), "round852_sha256": ROUND852,
        "source_sha256": sha(result), "functions": len(expected),
        "changed_functions": sorted(CHANGED), "added_functions": sorted(ADDED),
        "exact_common853_inverse_verified": True,
        "component_files": {str(path.relative_to(runtime)): sha(path.read_bytes()) for path in
                            (compose_path, round_path, derivative_path,
                             runtime / "opt_in_round_autograd/backward.hepta")},
        "canonical_credit": False, "full_pytorch_rewrite_complete": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    args = parser.parse_args()
    assert not sys.flags.optimize
    source, report = common_parent(args.parent_source.read_bytes())
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    (args.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", "common-round-autograd854",
               "--prefix", "common854", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
