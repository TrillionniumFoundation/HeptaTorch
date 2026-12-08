#!/usr/bin/env python3
"""Exercise exact source admission and whole-source inverse without executing native code."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent

def load():
    path = HERE / "project.py"
    spec = importlib.util.spec_from_file_location("strided_view_grad_controls_project", path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module

def run(parent):
    project = load()
    candidate = project.apply_extension(parent)
    proof = project.verify(parent, candidate)
    old, new = project.bodies(parent), project.bodies(candidate)
    rows = []
    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        rows.append({"name": name, "passed": True})
    def refused(name, function):
        try:
            function()
        except ValueError:
            rows.append({"name": name, "passed": True})
        else:
            raise AssertionError("source mutation admitted: " + name)
    check("exact-933-function-inventory", len(old) == len(new) == 933 and old.keys() == new.keys())
    check("only-nine-declared-functions-changed", {n for n in old if old[n] != new[n]} == project.CHANGED)
    check("whole-source-inverse-reported", proof["whole_source_inverse_verified"] is True)
    inverse = candidate
    for name in sorted(project.CHANGED):
        assert inverse.count(new[name]) == 1
        inverse = inverse.replace(new[name], old[name], 1)
    check("whole-source-inverse-independent-readback", inverse == parent)
    preserved = ("gadd", "incoming_gadd", "to_sum_first_add", "to_sum_inner_fold_add",
                 "sf_sum_f32", "sd_sum_tensor", "sd_carry_add", "sd_inner_fold_add",
                 "to_as_strided_backward", "dview_output_value")
    check("public-sum-shared-add-and-scatter-bodies-preserved", all(old[n] == new[n] for n in preserved))
    parents = {name: set() for name in old}
    for name, body in old.items():
        for target in re.findall(rb'"function":"([^"]+)"', body):
            if target.decode() in parents:
                parents[target.decode()].add(name)
    check("staged-view-sum-entry-callers-exact", parents["to_sum_value0"] ==
          {"native_previous_dview_output_value", "dview_construct_incoming", "dview_output_value"})
    refused("parent-trailing-byte", lambda: project.apply_extension(parent + b"\n"))
    refused("parent-truncated", lambda: project.apply_extension(parent[:-1]))
    refused("candidate-trailing-byte", lambda: project.verify(parent, candidate + b"\n"))
    refused("candidate-truncated", lambda: project.verify(parent, candidate[:-1]))
    refused("candidate-missing-function", lambda: project.verify(parent, candidate.replace(new["to_sum_lane0"], b"", 1)))
    refused("candidate-duplicate-function", lambda: project.verify(parent, candidate + new["to_sum_lane0"]))
    route = new["to_sum_route"]
    assert b'{"value":8}' in route
    altered = route.replace(b'{"value":8}', b'{"value":16}', 1)
    refused("candidate-reverted-vector-width", lambda: project.verify(parent, candidate.replace(route, altered, 1)))
    body = new["gadd"]
    assert b'{"value":0}' in body
    altered = body.replace(b'{"value":0}', b'{"value":1}', 1)
    refused("candidate-unrelated-gadd-change", lambda: project.verify(parent, candidate.replace(body, altered, 1)))
    refused("candidate-original-parent", lambda: project.verify(parent, parent))
    return {"schema": "heptatorch.strided-view-grad-source-controls.v1", "status": "PASS_SOURCE_CONTROLS_ONLY",
            "controls": len(rows), "results": rows, "source": proof,
            "preserved_public_and_shared_functions": list(preserved),
            "native_execution_performed": False, "canonical_credit": False,
            "full_pytorch_rewrite_complete": False}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if sys.flags.optimize or args.output.exists():
        raise ValueError("unoptimized Python and a new report path required")
    report = run(args.parent_source.read_bytes())
    report["source_inputs"] = {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                              for path in (Path(__file__), HERE / "project.py", HERE / "native.hepta",
                                           HERE / "source-contract.json", args.parent_source)}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({"status": report["status"], "controls": report["controls"]}, sort_keys=True))

if __name__ == "__main__":
    main()
