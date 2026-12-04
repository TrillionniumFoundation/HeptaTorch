#!/usr/bin/env python3
"""Replay unchanged legacy matrices under the exact new139 successor admission."""
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
QUALIFIER = "8976fd27fc1874987987f8681a232785d1535ea3014f2749af142312d8998d01"


def main():
    import hashlib
    path = HERE / "qualify.py"
    if hashlib.sha256(path.read_bytes()).hexdigest() != QUALIFIER:
        raise ValueError("floating arg qualifier digest mismatch")
    spec = importlib.util.spec_from_file_location("floating_arg_regression_qualifier", path)
    q = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(q)
    parser = q.arguments(__doc__)
    parser.add_argument("--suite", required=True, choices=("arg", "scan", "count", "logical"))
    a = parser.parse_args()
    assert __debug__ and not sys.flags.optimize
    m = q.dependencies(a)
    source = q.source_admission(a, m)
    image = q.sha(a.candidate)
    watched = {str(path): q.sha(path) for path in (Path(__file__), HERE / "qualify.py", HERE / "source-contract.json")}
    a.output.mkdir(parents=True, exist_ok=False)
    wire, decoder = q.runtime(a, m)
    _, provenance = m["product"].observe(a.repository, a.output, a.install_report, [])
    import torch
    prod, extrema, logical, count, life = (m[name] for name in ("product", "extrema", "logical", "count", "life"))
    if a.suite in ("arg", "scan"):
        a.kind = a.suite
        legacy = m["recovered"]
        rows = legacy.run_cases(a, prod, m["axes"], extrema, count, life, wire, decoder, torch)
        guards = legacy.controls(a, prod, extrema, count, life, wire, decoder, torch)
        helper = q.PINS["recovered"]
    elif a.suite == "count":
        rows = count.run_cases(a, prod, extrema, logical, wire, decoder, life, torch)
        guards = count.controls(a, prod, extrema, logical, wire, decoder, life, torch)
        helper = q.PINS["count"]
    else:
        rows = logical.run_cases(a, prod, extrema, wire, decoder, torch)
        guards = logical.controls(a, prod, extrema, wire, decoder, torch)
        helper = q.PINS["logical"]
    assert q.sha(a.candidate) == image and q.source_admission(a, m) == source
    assert all(q.sha(path) == expected for path, expected in watched.items())
    assert all(q.sha(a.repository / "tools/current_runtime" / relative) == expected for relative, expected in q.PINS.values())
    receipts = [json.loads((a.output / name / "transport.json").read_text()) for name in ("candidate", "controls")]
    assert all(r["exit_code"] == 0 and r["responses_before_stdin_eof"] and r["executable_sha256"] == image for r in receipts)
    report = {"status": "SCOPED_PASS", "profile": "FLOATING_ARG139_SUCCESSOR_OF_EXACT848", "suite": a.suite,
              "candidate_sha256": image, "source_admission": source, "native_executed": True,
              "pytorch_executed": True, "oracle_checks": provenance, "canonical_credit": False,
              "original_profile_admission_not_relabelled": True,
              "admission": "Exact whole139 projection, replacing only the old standalone profile admission for this successor.",
              "unchanged_matrix_and_control_helper": {"path": helper[0], "sha256": helper[1]},
              "all_original_matrix_and_refusal_assertions_executed_unchanged": True,
              "cases": len(rows), "matched_outputs": sum(row.get("status", "MATCH") == "MATCH" for row in rows),
              "bool_refusals": sum(row.get("status") == "EXPECTED_BOOL_REFUSAL" for row in rows),
              "empty_axis_refusals": sum(row.get("status") == "EXPECTED_EMPTY_AXIS_REFUSAL" for row in rows),
              "frames": sum(r["frames"] for r in receipts), "input_pins": watched, "controls": guards,
              "transport_sha256": {name: {kind: q.sha(a.output / name / (kind + ".frames.bin"))
                                        for kind in ("requests", "responses")} for name in ("candidate", "controls")},
              "rows": rows}
    (a.output / "qualification.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key not in ("rows", "controls")}, sort_keys=True))


if __name__ == "__main__":
    main()
