#!/usr/bin/env python3
"""Reject changed alias and sqrt sources before direct-view execution."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def run(parent):
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    spec = importlib.util.spec_from_file_location("half_view_sqrt_project", HERE / "project.py")
    project = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(project)
    candidate = project.project(parent)
    admission = project.verify(parent, candidate)
    views = project.load("opt_in_half_strided_view/project.py").project(parent)
    bodies = project.load("half_sqrt/project.py").bodies(views)
    names = set(project.contract()["direct_view_functions"])
    names |= project.load("half_sqrt/project.py").DEPENDENCIES
    rejections = []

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
    for name in sorted(names):
        body = bodies[name]
        changed = body.replace(b"\n", b"\n  # changed dependency\n", 1)
        rejected("changed dependency " + name,
                 lambda body=body, changed=changed: project.apply_extension(views.replace(body, changed, 1)))
        rejected("missing dependency " + name,
                 lambda body=body: project.apply_extension(views.replace(body, b"", 1)))
    return {"schema": "heptatorch.half-view-sqrt-source-controls.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "source_admission": admission,
            "rejections": rejections, "native_execution_performed": False}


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
    print(json.dumps({"status": report["status"], "rejections": len(report["rejections"])}))
