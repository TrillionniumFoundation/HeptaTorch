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



F64_CHAIN_CONTRACT_SHA256 = "4046a00059825e659c1d51934908d1f780b675a97c1c8d7401c1fc1c544fd99c"
COUNT_PROJECTOR_SHA256 = "139b7b355d20dd153f33b220755dd4109246f06e8c49f80ac6362671c705d137"
COUNT_CONTRACT_SHA256 = "96ffc7ae4d3599ce63508be4f1610b0dda34273c52a84cfd25566052392d2bce"


def admit_count_source(a, project):
    """Recompute the exact count component and an explicitly pinned F64 suffix."""
    if sha(HERE / "project_recovered.py") != COUNT_PROJECTOR_SHA256:
        raise ValueError("count recovery projector digest mismatch")
    if sha(HERE / "source-contract.recovery.json") != COUNT_CONTRACT_SHA256:
        raise ValueError("count recovery source contract digest mismatch")
    parent = a.parent_source.read_bytes()
    runtime = a.runtime_source.read_bytes()
    component = project.project(parent)
    component_pins = project.source_pin_report(parent, component)
    identity = {"enabled": False, "stage_order": ["count_nonzero_recovery"],
                "count_component_source_sha256": hashlib.sha256(component).hexdigest()}
    expected = component
    if a.f64_after_count:
        contract_path = HERE / "f64-after-count-contract.json"
        if sha(contract_path) != F64_CHAIN_CONTRACT_SHA256:
            raise ValueError("F64 downstream contract digest mismatch")
        contract = json.loads(contract_path.read_text())
        if contract["schema"] != "heptatorch.count-f64-downstream-contract.v1":
            raise ValueError("unexpected downstream contract schema")
        if (contract["count_projector_sha256"] != COUNT_PROJECTOR_SHA256 or
                contract["count_source_contract_sha256"] != COUNT_CONTRACT_SHA256):
            raise ValueError("downstream contract count predecessor mismatch")
        paths = {relative: a.repository / relative for relative in contract["files"]}
        snapshots = {relative: path.read_bytes() for relative, path in paths.items()}
        before = {relative: hashlib.sha256(raw).hexdigest() for relative, raw in snapshots.items()}
        if before != contract["files"]:
            raise ValueError("F64 downstream projector or kernel digest mismatch")
        f64 = load(a.repository / contract["projector_path"], "count_downstream_f64",
                   contract["files"][contract["projector_path"]])
        expected = f64.project(component)
        after = {relative: sha(path) for relative, path in paths.items()}
        if after != before or sha(contract_path) != F64_CHAIN_CONTRACT_SHA256:
            raise ValueError("F64 downstream inputs changed during projection")
        if any(path.read_bytes() != snapshots[relative] for relative, path in paths.items()):
            raise ValueError("F64 downstream bytes changed during projection")
        identity = {"enabled": True, "stage_order": contract["stage_order"],
                    "contract_sha256_before": F64_CHAIN_CONTRACT_SHA256,
                    "contract_sha256_after": sha(contract_path),
                    "projector_path": contract["projector_path"], "kernel_path": contract["kernel_path"],
                    "input_sha256_before": before, "input_sha256_after": after,
                    "count_component_source_sha256": hashlib.sha256(component).hexdigest(),
                    "f64_projected_source_sha256": hashlib.sha256(expected).hexdigest()}
    if expected != runtime:
        raise ValueError("final runtime differs from the exact declared count/F64 projection chain")
    if sha(HERE / "project_recovered.py") != COUNT_PROJECTOR_SHA256 or sha(HERE / "source-contract.recovery.json") != COUNT_CONTRACT_SHA256:
        raise ValueError("count recovery projection inputs changed")
    identity["final_runtime_byte_identity"] = True
    return {"schema": "heptatorch.count-recovery-projection-chain.v1",
            "status": "SOURCE_PINS_VERIFIED_NATIVE_NOT_RUN", "native_executed": False,
            "historical_pass_credit": False, "canonical_credit": False,
            "parent_source_sha256": hashlib.sha256(parent).hexdigest(),
            "final_runtime_source_sha256": hashlib.sha256(runtime).hexdigest(),
            "count_component": component_pins, "downstream_identity": identity}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "candidate", "runtime-source", "parent-source", "build-report", "install-report", "output"):
        p.add_argument("--" + name, required=True, type=lambda value: Path(value).resolve())
    p.add_argument("--f64-after-count", action="store_true",
                   help="Require the fixed F64 unary projection after the exact count component.")
    a = p.parse_args()
    assert not sys.flags.optimize
    watched = {str(path): sha(path) for path in (Path(__file__), HERE / "qualify.py", HERE / "lifecycle.py", HERE / "project_recovered.py", HERE / "source-contract.recovery.json", HERE / "f64-after-count-contract.json")}
    image_sha = sha(a.candidate)
    prefix = a.repository / "tools/current_runtime"
    prod = load(prefix / "opt_in_integral_prod/qualify.py", "count_helpers", PRODUCT_HELPER)
    extrema = load(prefix / "opt_in_integral_extrema_axis/qualify.py", "count_output", EXTREMA_HELPER)
    logical = load(prefix / "verify_existing_logical/qualify.py", "count_fixtures", LOGICAL_FIXTURES)
    project = load(HERE / "project_recovered.py", "count_project", COUNT_PROJECTOR_SHA256)
    life = load(HERE / "lifecycle.py", "count_lifecycle")
    source = admit_count_source(a, project)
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
    assert admit_count_source(a, project) == source
    assert all(sha(path) == expected for path, expected in watched.items())
    receipts = [json.loads((a.output / name / "transport.json").read_text()) for name in ("candidate", "controls")]
    assert all(r["exit_code"] == 0 and r["responses_before_stdin_eof"] and r["executable_sha256"] == image_sha for r in receipts)
    report = {"status": "SCOPED_PASS", "candidate_sha256": image_sha, "source_admission": source,
              "build_admission": build_admission, "native_executed": True, "pytorch_executed": True,
              "oracle_checks": provenance, "canonical_credit": False, "new_native_commands": [138],
              "recovery_profile": "NEW_COMMAND136_PREDECESSOR_FRESH_EXECUTION",
              "f64_after_count": a.f64_after_count,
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
