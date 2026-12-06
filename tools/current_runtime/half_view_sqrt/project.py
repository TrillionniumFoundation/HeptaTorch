#!/usr/bin/env python3
"""Compose direct Half aliases with the integer-rounded native sqrt kernel."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(relative):
    spec = importlib.util.spec_from_file_location("half_view_sqrt_" + relative.replace("/", "_"), RUNTIME / relative)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def contract():
    result = json.loads((HERE / "source-contract.json").read_bytes())
    if result["schema"] != "heptatorch.half-view-sqrt-source-contract.v1":
        raise ValueError("invalid direct Half sqrt source contract")
    for relative, digest in result["inputs"].items():
        if sha((RUNTIME / relative).read_bytes()) != digest:
            raise ValueError("direct Half sqrt input changed: " + relative)
    return result


def apply_extension(parent):
    """Add sqrt to a source whose direct Half alias routes are already present."""
    specification = contract()
    sqrt = load("half_sqrt/project.py")
    before = sqrt.bodies(parent)
    for name, digest in specification["direct_view_functions"].items():
        if sha(before.get(name, b"")) != digest:
            raise ValueError("direct Half view function differs: " + name)
    return sqrt.apply_extension(parent)


def project(parent):
    if sys.flags.optimize or sha(parent) != PARENT:
        raise ValueError("unoptimized Python and exact fixed858 source required")
    contract()
    views = load("opt_in_half_strided_view/project.py").project(parent)
    return apply_extension(views)


def verify(parent, candidate):
    expected = project(parent)
    if candidate != expected:
        raise ValueError("complete direct Half sqrt source differs")
    functions = len(load("half_sqrt/project.py").bodies(candidate))
    if functions != 866:
        raise ValueError("unexpected direct Half sqrt function inventory")
    return {"schema": "heptatorch.half-view-sqrt-source.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "parent_sha256": sha(parent),
            "source_sha256": sha(candidate), "functions": functions,
            "components": ["empty-f32-view", "half-strided-view", "half-sqrt"],
            "whole_source_projection_checked": True, "whole_source_inverse_verified": True,
            "native_execution_performed": False, "canonical_credit": False,
            "full_pytorch_rewrite_complete": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    args = parser.parse_args()
    parent = args.parent_source.read_bytes()
    source = project(parent)
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    report = verify(parent, source)
    (args.output / "projection.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
               "--runtime", str(aggregate), "--name", "native-half-view-sqrt",
               "--prefix", "halfviewsqrt", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
