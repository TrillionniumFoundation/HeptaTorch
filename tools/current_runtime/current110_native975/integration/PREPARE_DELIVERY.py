#!/usr/bin/env python3
"""Freeze a local installation map and complete byte ledger; no Git or CI mutation."""
from pathlib import Path, PurePosixPath
import ast
import hashlib
import json

ROOT = Path(__file__).resolve().parent


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "git_sha1": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def main():
    mappings = []
    for source, target, before in (
        ("production/current110-reference.yml", ".github/workflows/current110-reference.yml", "inputs/current110-reference.before.yml"),
        ("production/READ_REFERENCE_REPORTS.py", "tools/current_runtime/logical_not_ci_reference_v1/READ_REFERENCE_REPORTS.py", "inputs/READ_REFERENCE_REPORTS.before.py")):
        mappings.append({"source": source, "destination": target, "file": pin((ROOT / source).read_bytes()),
                         "operation": "replace_exact_predecessor_or_accept_identical_final",
                         "required_predecessor": pin((ROOT / before).read_bytes())})
    for path in sorted((ROOT / "native975-controls").iterdir()):
        assert path.is_file() and not path.is_symlink()
        mappings.append({"source": path.relative_to(ROOT).as_posix(),
                         "destination": "tools/current_runtime/current110_native975/" + path.name,
                         "file": pin(path.read_bytes()), "operation": "create_or_accept_identical_final",
                         "required_predecessor": None})
    assert len(mappings) == 37 and len({r["destination"] for r in mappings}) == 37
    for row in mappings:
        path = PurePosixPath(row["destination"])
        assert str(path) == row["destination"] and not path.is_absolute() and ".." not in path.parts
    assert (ROOT / "production/READ_NATIVE975_REPORTS.py").read_bytes() == (ROOT / "native975-controls/READ_NATIVE975_REPORTS.py").read_bytes()
    install = {"schema": "heptatorch.native975.same-live-job.install-map.v1", "files": mappings,
               "files_count": len(mappings), "replacements": 2, "explicit_native_files": 35,
               "complete_repository_writes_performed": False, "root_agent_performs_review_and_commit": True}
    (ROOT / "INSTALL_MAP.json").write_bytes(enc(install))
    for path in ROOT.rglob("*.py"):
        compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0)
    actual = json.loads((ROOT / "LOCAL_INTEGRATION_CHECKS.attempt1.json").read_bytes())
    assert actual["checks_count"] == 169 and actual["original_native975_regression_checks"] == 91
    for name, expected in actual["production_files"].items():
        row = pin((ROOT / name).read_bytes())
        assert {k: row[k] for k in ("bytes", "sha256")} == expected
    files = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path == ROOT / "DELIVERY_LEDGER.json":
            continue
        assert not path.is_symlink() and "__pycache__" not in path.parts and path.suffix != ".pyc"
        files.append({"name": path.relative_to(ROOT).as_posix(), "local_path": str(path), **pin(path.read_bytes())})
    result = {"schema": "heptatorch.native975.same-live-job-integration.delivery.v1",
              "status": "PREPARED_AND_LOCALLY_VERIFIED_ONLY", "directory": str(ROOT),
              "files": files, "files_count": len(files), "total_bytes": sum(r["bytes"] for r in files),
              "install_map": pin((ROOT / "INSTALL_MAP.json").read_bytes()),
              "workflow": pin((ROOT / "production/current110-reference.yml").read_bytes()),
              "reference_reader": pin((ROOT / "production/READ_REFERENCE_REPORTS.py").read_bytes()),
              "native_reader": pin((ROOT / "production/READ_NATIVE975_REPORTS.py").read_bytes()),
              "local_checks": pin((ROOT / "LOCAL_INTEGRATION_CHECKS.attempt1.json").read_bytes()),
              "checks_count": 169, "fresh_original_native975_regression_checks": 91,
              "original72_reference_workflow_preserved": True,
              "whole_inverse_edits": {"workflow": 10, "reference_readback": 1, "native_readback": 1},
              "same_head_run_live_files_required": True, "original_individual_budgets_unchanged": True,
              "job_scheduling_minutes": 180, "reference_evidence_cap": 268435456,
              "native_numerical_original_cap": 209715200, "separate_native_artifact_transport_cap": 1073741824,
              "entire_native_output_artifact": True, "root_checkout_modified": False,
              "Git_API_calls": 0, "remote_blobs_created": False, "H_calls": 0,
              "actual_CI_execution": False, "actual_native_execution": False,
              "native_qualification": None, "full_SOURCE_admission": None, "full_3043_qualification": None}
    raw = enc(result)
    (ROOT / "DELIVERY_LEDGER.json").write_bytes(raw)
    print(json.dumps({"ledger": pin(raw), "files": len(files), "bytes": result["total_bytes"],
                      "repository_install_files": len(mappings)}, sort_keys=True))


if __name__ == "__main__":
    main()
