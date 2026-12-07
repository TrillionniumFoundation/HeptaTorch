#!/usr/bin/env python3
"""Reject changed native parents and candidates without claiming numerical execution."""
import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(parent):
    path = HERE / "project.py"
    spec = importlib.util.spec_from_file_location("integral_reciprocal_controls", path)
    project = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(project)
    candidate = project.project(parent)
    report = project.verify(parent, candidate)
    rows = []

    def refuses(name, call):
        try:
            call()
        except ValueError as error:
            rows.append({"name": name, "error": str(error)})
        else:
            raise AssertionError("source admission accepted invalid input: " + name)

    refuses("changed-parent-byte", lambda: project.project(parent + b"\n"))
    refuses("duplicate-extension", lambda: project.apply_extension(candidate))
    refuses("missing-kernel", lambda: project.verify(parent, candidate[:candidate.rindex(b"fn native_integral_reciprocal_word(")]))
    refuses("changed-candidate-byte", lambda: project.verify(parent, candidate + b"\n"))
    before = project.bodies(parent)
    for name in sorted(project.DEPENDENCIES):
        old = before[name]
        changed = old.replace(b"\nblock ", b"\n\nblock ", 1)
        altered = parent.replace(old, changed, 1)
        refuses("changed-dependency-" + name, lambda altered=altered: project.apply_extension(altered))
    for name in sorted(project.ADDED):
        body = project.bodies(candidate)[name]
        altered = candidate.replace(body, body + b"\n", 1)
        refuses("changed-added-body-" + name, lambda altered=altered: project.verify(parent, altered))
    return {"schema": "heptatorch.integral-reciprocal-source-controls.v1", "status": "SOURCE_CONTROLS_ONLY",
            "parent_sha256": project.sha(parent), "source_sha256": project.sha(candidate),
            "source_report": report, "refusal_controls": rows, "refusal_count": len(rows),
            "native_execution_performed": False, "canonical_credit": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.parent_source.read_bytes())
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "refusal_count": result["refusal_count"]}))
