#!/usr/bin/env python3
"""Reject altered EXHA sources and independently validate all rare seed constants."""
import argparse
import importlib.util
import json
import hashlib
import math
import struct
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def run(parent):
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    project = module(HERE / "project.py", "f64_sqrt_project_controls")
    reference = module(HERE.parents[2] / "tests/f64_sqrt_integer.py", "f64_sqrt_integer_controls")
    candidate = project.project(parent)
    admission = project.verify(parent, candidate)
    before, rejections = project.bodies(parent), []

    def rejected(label, action):
        try:
            action()
        except ValueError as error:
            rejections.append({"case": label, "error": str(error)})
        else:
            raise AssertionError("invalid source was admitted: " + label)

    rejected("duplicate projection", lambda: project.apply_extension(candidate))
    rejected("different fixed parent", lambda: project.project(parent + b"\n"))
    rejected("different complete source", lambda: project.verify(parent, candidate + b"\n"))
    for name in sorted(project.DEPENDENCIES):
        body = before[name]
        changed = body.replace(b"\n", b"\n  # changed dependency\n", 1)
        rejected("changed dependency " + name,
                 lambda body=body, changed=changed: project.apply_extension(parent.replace(body, changed, 1)))
        rejected("missing dependency " + name,
                 lambda body=body: project.apply_extension(parent.replace(body, b"", 1)))
    rare_seeds = []
    for parity in (0, 1):
        for fraction in range(256):
            denominator = (256 + fraction) << parity
            floor = math.isqrt((1 << 30) // denominator)
            residual = (1 << 32) - denominator * (2 * floor + 1) ** 2
            rounded = floor + (residual > 0 or (residual == 0 and floor & 1))
            rare_seeds.append(0x3fe0000000000000 + ((rounded - 1024) << 42))
    rare_hash = hashlib.sha256(struct.pack("<512Q", *rare_seeds)).hexdigest()
    assert rare_hash == "5cf264ea3d4ad5292ae09bae9a6cb11fd3ce2040c2f4cc6a3a467f51b741d723"
    predecessor = module(HERE.parent / "f64_sqrt/source_controls.py", "exha_rne_controls").run(parent)
    return {"schema": "heptatorch.f64-sqrt-exha-amd-source-controls.v1",
            "rare_seed_independent_integer_checks": 512, "rare_seed_words_sha256": rare_hash,
            "predecessor_controls": predecessor,
            "status": "SOURCE_AND_REFERENCE_CHECKED_NATIVE_NOT_RUN", "source_admission": admission,
            "rejections": rejections, "reference_boundary_checks": reference.self_check(),
            "native_execution_performed": False, "torch_execution_performed": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError("the output must be new")
    report = run(args.parent_source.read_bytes())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "rejections": len(report["rejections"]),
                      "reference_boundary_checks": report["reference_boundary_checks"]}))
