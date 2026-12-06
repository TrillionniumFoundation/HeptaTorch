#!/usr/bin/env python3
"""Exercise source-admission failures without changing any repository input."""
import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(parent):
    spec = importlib.util.spec_from_file_location("half_view_unary_control_project", HERE / "project.py")
    p = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p)
    baseline = p.unfixed(parent)
    repaired = p.apply_extension(baseline)
    before, after = p.bodies(baseline), p.bodies(repaired)
    assert before.keys() == after.keys()
    assert {name for name in before if before[name] != after[name]} == p.CHANGED
    rows = []

    def rejects(name, candidate):
        try:
            p.apply_extension(candidate)
        except ValueError as error:
            rows.append({"name": name, "refused": True, "message": str(error)})
        else:
            raise AssertionError("source admission accepted " + name)

    rejects("already-repaired", repaired)
    rejects("one-kernel-already-repaired", baseline.replace(before["half_neg_tensor"], after["half_neg_tensor"], 1))
    helper = before["half_mul_inner_extent"]
    mutated_helper = helper.replace(b'{"value":0}', b'{"value":1}', 1)
    assert helper != mutated_helper
    rejects("iterator-dependency-changed", baseline.replace(helper, mutated_helper, 1))
    rejects("half-rounding-missing", baseline.replace(before["opt_in_half_round"], b"", 1))
    rejects("duplicate-kernel-name", baseline + before["half_neg_tensor"])
    return {"schema": "heptatorch.half-view-unary-source-controls.v1", "status": "PASS_SOURCE_CONTROLS_ONLY",
            "controls": rows, "source_sha256": p.sha(repaired), "whole_source_inverse_verified": True,
            "native_execution_performed": False, "canonical_credit": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    report = run(a.parent_source.read_bytes())
    a.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "controls": len(report["controls"])}))


if __name__ == "__main__":
    main()
