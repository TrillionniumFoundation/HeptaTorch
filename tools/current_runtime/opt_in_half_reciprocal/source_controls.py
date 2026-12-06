#!/usr/bin/env python3
"""Reject changed reciprocal dependencies and verify the complete source inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location("half_reciprocal_" + name, HERE / (name + ".py"))
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def run(parent):
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    project = load("project")
    reference = load("reference")
    candidate = project.project(parent)
    first = project.verify(parent, candidate)
    cases = []
    before = project.bodies(parent)
    def rejected(label, action):
        try:
            action()
        except ValueError as error:
            cases.append({"case": label, "status": "REJECTED", "error": str(error)})
        else:
            raise AssertionError("accepted invalid source: " + label)
    rejected("duplicate projection", lambda: project.apply_extension(candidate))
    rejected("wrong exact parent", lambda: project.project(parent + b"\n"))
    rejected("changed complete candidate", lambda: project.verify(parent, candidate + b"\n"))
    for name in sorted(project.DEPENDENCIES):
        body = before[name]
        changed = body.replace(b"\n", b"\n  # changed dependency\n", 1)
        rejected("changed dependency " + name,
                 lambda body=body, changed=changed: project.apply_extension(parent.replace(body, changed, 1)))
        rejected("missing dependency " + name,
                 lambda body=body: project.apply_extension(parent.replace(body, b"", 1)))
    # Unrelated appended definitions remain byte-identical under composition.
    marker = b'fn reciprocal_unrelated_probe() -> (u64) effects(read,write,trap) entry(start)\nblock start()\n  value:u64 = const() {"value":23}\n  ret(value)\nend\n'
    composed = project.apply_extension(parent + marker)
    if project.bodies(composed)["reciprocal_unrelated_probe"] != marker:
        raise AssertionError("unrelated source changed")
    return {"schema": "heptatorch.half-reciprocal-source-controls.v1",
            "status": "SOURCE_AND_REFERENCE_CHECKED_NATIVE_NOT_RUN",
            "parent_sha256": hashlib.sha256(parent).hexdigest(),
            "source_sha256": hashlib.sha256(candidate).hexdigest(),
            "source_admission": first, "rejections": cases,
            "unrelated_composition_preserved": True, "reference": reference.self_check(),
            "native_execution_performed": False, "torch_execution_performed": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError("source control output must be new")
    report = run(args.parent_source.read_bytes())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "parent_sha256", "source_sha256")}))
