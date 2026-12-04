#!/usr/bin/env python3
"""Fresh count execution with the original pinned matrix and a new source profile."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ORIGINAL_QUALIFIER_SHA256 = "06429cf85a2f813657443ed785e728fa99379b9125058282c62576980663c3d2"
original_path = HERE / "qualify.py"
if hashlib.sha256(original_path.read_bytes()).hexdigest() != ORIGINAL_QUALIFIER_SHA256:
    raise ValueError("recovered count matrix qualifier digest mismatch")
spec = importlib.util.spec_from_file_location("preserved_count_matrix", original_path)
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
sha, load = original.sha, original.load
PRODUCT_HELPER, EXTREMA_HELPER = original.PRODUCT_HELPER, original.EXTREMA_HELPER
LOGICAL_FIXTURES = original.LOGICAL_FIXTURES
run_cases, controls = original.run_cases, original.controls


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "candidate", "runtime-source", "parent-source", "build-report", "install-report", "output"):
        p.add_argument("--" + name, required=True, type=lambda value: Path(value).resolve())
    a = p.parse_args()
    assert not sys.flags.optimize
    watched = {str(path): sha(path) for path in (Path(__file__), HERE / "qualify.py", HERE / "lifecycle.py", HERE / "project_recovered.py", HERE / "source-contract.recovery.json")}
    image_sha = sha(a.candidate)
    prefix = a.repository / "tools/current_runtime"
    prod = load(prefix / "opt_in_integral_prod/qualify.py", "count_helpers", PRODUCT_HELPER)
    extrema = load(prefix / "opt_in_integral_extrema_axis/qualify.py", "count_output", EXTREMA_HELPER)
    logical = load(prefix / "verify_existing_logical/qualify.py", "count_fixtures", LOGICAL_FIXTURES)
    project = load(HERE / "project_recovered.py", "count_project")
    life = load(HERE / "lifecycle.py", "count_lifecycle")
    source = project.source_pin_report(a.parent_source.read_bytes(), a.runtime_source.read_bytes())
    build_admission = logical.source_admission(a)
    a.output.mkdir(parents=True, exist_ok=False)
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "count_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    _, provenance = prod.observe(a.repository, a.output, a.install_report, [])
    import torch
    rows = run_cases(a, prod, extrema, logical, w, Memory, life, torch)
    guards = controls(a, prod, extrema, logical, w, Memory, life, torch)
    assert sha(a.candidate) == image_sha and logical.source_admission(a) == build_admission
    assert project.source_pin_report(a.parent_source.read_bytes(), a.runtime_source.read_bytes()) == source
    assert all(sha(path) == expected for path, expected in watched.items())
    receipts = [json.loads((a.output / name / "transport.json").read_text()) for name in ("candidate", "controls")]
    assert all(r["exit_code"] == 0 and r["responses_before_stdin_eof"] and r["executable_sha256"] == image_sha for r in receipts)
    report = {"status": "SCOPED_PASS", "candidate_sha256": image_sha, "source_admission": source,
              "build_admission": build_admission, "native_executed": True, "pytorch_executed": True,
              "oracle_checks": provenance, "canonical_credit": False, "new_native_commands": [138],
              "recovery_profile": "NEW_COMMAND136_PREDECESSOR_FRESH_EXECUTION",
              "historical_pass_credit": False, "preserved_matrix_qualifier_sha256": ORIGINAL_QUALIFIER_SHA256,
              "cases": len(rows), "controls": guards, "frames": sum(r["frames"] for r in receipts),
              "dtype_cases": {str(dtype): sum(row["dtype"] == dtype for row in rows) for dtype in logical.WORDS},
              "requires_grad_F32_cases": sum(row["input_requires_grad"] for row in rows),
              "empty_outputs": sum(row["output_count"] == 0 for row in rows),
              "all_intermediate_bool_descriptors_reclaimed": True, "actual_object_counts_measured_every_case": True,
              "detached_fresh_I64_outputs": True, "all_input_descriptor_words_unchanged": True,
              "half_direct_view_supported": False, "half_conversion_actual_layout_compared": True,
              "input_pins": watched,
              "transport_sha256": {name: {kind: sha(a.output / name / (kind + ".frames.bin"))
                                            for kind in ("requests", "responses")} for name in ("candidate", "controls")},
              "rows": rows}
    (a.output / "qualification.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
