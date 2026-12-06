#!/usr/bin/env python3
"""Reject changed or missing view-arithmetic dependencies and stale replacements."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def run(parent):
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    spec = importlib.util.spec_from_file_location("half_view_arithmetic_controls", HERE / "project.py")
    project = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(project)
    original = project.unfixed(parent)
    fixed = project.apply_extension(original)
    admission = project.verify(parent, fixed)
    before = project.bodies(original)
    cases = []

    def rejected(label, action):
        try:
            action()
        except ValueError as error:
            cases.append({"case": label, "status": "REJECTED", "error": str(error)})
        else:
            raise AssertionError("invalid source accepted: " + label)

    rejected("duplicate repair", lambda: project.apply_extension(fixed))
    rejected("wrong exact parent", lambda: project.project(parent + b"\n"))
    rejected("changed complete candidate", lambda: project.verify(parent, fixed + b"\n"))
    for name in sorted(project.DEPENDENCIES | project.CHANGED):
        body = before[name]
        changed = body.replace(b"\n", b"\n  # changed native source\n", 1)
        rejected("changed function " + name,
                 lambda body=body, changed=changed: project.apply_extension(original.replace(body, changed, 1)))
        rejected("missing function " + name,
                 lambda body=body: project.apply_extension(original.replace(body, b"", 1)))
    marker = b'fn half_view_arithmetic_unrelated_probe() -> (u64) effects(read,write,trap) entry(start)\nblock start()\n  value:u64 = const() {"value":23}\n  ret(value)\nend\n'
    composed = project.apply_extension(original + marker)
    assert project.bodies(composed)["half_view_arithmetic_unrelated_probe"] == marker
    assert len(cases) == 85
    return {"schema": "heptatorch.half-view-arithmetic-source-controls.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "source_admission": admission,
            "original_sha256": project.sha(original), "repaired_sha256": project.sha(fixed),
            "rejections": cases, "unrelated_composition_preserved": True,
            "native_execution_performed": False, "canonical_credit": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError("source control output must be new")
    report = run(args.parent_source.read_bytes())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "rejections": len(report["rejections"]),
                      "repaired_sha256": report["repaired_sha256"]}, sort_keys=True))
