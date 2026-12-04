#!/usr/bin/env python3
"""Replay unchanged integer arg/scan resource assertions with explicit139 admission."""
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
QUALIFIER = "8976fd27fc1874987987f8681a232785d1535ea3014f2749af142312d8998d01"
RESOURCES = "6890da621876bb86f4dc596251a414c7b43c1b626333f5cde7c16b8e63b42f71"


def main():
    import hashlib
    path = HERE / "qualify.py"
    if hashlib.sha256(path.read_bytes()).hexdigest() != QUALIFIER:
        raise ValueError("floating arg qualifier digest mismatch")
    spec = importlib.util.spec_from_file_location("floating_arg_integer_resource_qualifier", path)
    q = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(q)
    parser = q.arguments(__doc__)
    parser.add_argument("--kind", required=True, choices=("arg", "scan"))
    a = parser.parse_args()
    assert __debug__ and not sys.flags.optimize
    m = q.dependencies(a)
    source = q.source_admission(a, m)
    image = q.sha(a.candidate)
    resource_path = a.repository / "tools/current_runtime/resources_integral_axis_recovery.py"
    legacy = q.load(resource_path, "floating_arg_unchanged_integer_resources", RESOURCES)
    watched = {str(path): q.sha(path) for path in (Path(__file__), HERE / "qualify.py", HERE / "source-contract.json", resource_path)}
    a.output.mkdir(parents=True, exist_ok=False)
    wire, decoder = q.runtime(a, m)
    _, provenance = m["product"].observe(a.repository, a.output, a.install_report, [])
    import torch
    inputs = (2,) if a.kind == "arg" else (1, 2)
    results = [legacy.exercise(a, m["recovered"], m["count"], m["product"], m["logical"], m["life"], wire, decoder, torch, dtype, mode)
               for dtype in inputs for mode in (0, 1)]
    assert q.sha(a.candidate) == image and q.source_admission(a, m) == source
    assert all(q.sha(path) == expected for path, expected in watched.items())
    report = {"status": "SCOPED_PASS", "profile": "FLOATING_ARG139_SUCCESSOR_OF_EXACT848", "kind": a.kind,
              "candidate_sha256": image, "source_admission": source, "native_executed": True,
              "pytorch_executed": True, "oracle_checks": provenance, "canonical_credit": False,
              "actual_resource_controls": len(results), "frames": sum(row["frames"] for row in results),
              "original_profile_admission_not_relabelled": True,
              "all_original_resource_assertions_executed_unchanged": True,
              "legacy_resource_helper_sha256": RESOURCES, "input_pins": watched, "results": results}
    (a.output / "resources.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "results"}, sort_keys=True))


if __name__ == "__main__":
    main()
