#!/usr/bin/env python3
"""Check source admission and independent exact square-root boundary values."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location("half_sqrt_" + name, HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(parent):
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    project, reference = load("project"), load("qualify")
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
    checks = 0
    for dtype, values in (
        (5, {0: 0, 0x8000: 0x8000, 0x0001: 0x0c00, 0x0400: 0x2000,
             0x3c00: 0x3c00, 0x4400: 0x4000, 0x7c00: 0x7c00,
             0x7c01: None, 0xfc00: None, 0xbc00: None}),
        (6, {0: 0, 0x8000: 0x8000, 0x0001: 0x1e35, 0x0080: 0x2000,
             0x3f80: 0x3f80, 0x4080: 0x4000, 0x7f80: 0x7f80,
             0x7f81: None, 0xff80: None, 0xbf80: None}),
    ):
        for word, wanted in values.items():
            assert reference.exact_sqrt(word, dtype) == wanted, (dtype, word, wanted)
            checks += 1
    return {"schema": "heptatorch.half-sqrt-source-controls.v1",
            "status": "SOURCE_AND_REFERENCE_CHECKED_NATIVE_NOT_RUN",
            "source_admission": admission, "rejections": rejections,
            "reference_boundary_checks": checks, "native_execution_performed": False,
            "torch_execution_performed": False}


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
