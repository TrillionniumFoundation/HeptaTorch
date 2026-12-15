#!/usr/bin/env python3
"""Require both complete finite Torch comparisons on one unchanged combined HIA image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def complete(directory):
    directory = Path(directory).resolve(strict=True)
    def document(name):
        return json.loads((directory / name).read_bytes())
    spec = importlib.util.spec_from_file_location("layout_cold_pair", HERE / "cold_pair.py")
    cold = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cold)
    pair = document("cold-pair-before.json")
    need(cold.check(directory / "repeat-cold1/native", directory / "repeat-cold2/native") == pair,
         "all actual cold artifacts and external build inputs unchanged after tests")
    before, after = document("oracle-before.json"), document("oracle-after.json")
    need(before == after and before["status"] == "PASS_PINNED_TORCH_ORACLE_IDENTITY"
         and before["immutable_installed_members"] == 12567,
         "entire actual fixed Torch installation unchanged")
    lock = json.loads((ROOT / "compatibility/pytorch-oracle-lock.json").read_bytes())["oracle"]
    need(before["torch_version"] == lock["version"] and before["torch_git"] == lock["git_commit"]
         and before["wheel"]["sha256"] == lock["wheel"]["sha256"], "fixed actual oracle identity")

    reference_expand = document("expand-reference/report.json")
    review_expand = document("expand-reference-review.json")
    native_expand = document("expand-native/report.json")
    rows = directory / "expand-reference/cases.jsonl"
    record = identity(rows)
    row_count = sum(bool(line.strip()) for line in rows.read_text().splitlines())
    need(reference_expand["status"] == "PASS_ACTUAL_PINNED_TORCH_EXPAND_REFERENCE"
         and reference_expand["torch_executed"] is True and reference_expand["native_executed"] is False
         and reference_expand["process"]["torch_version"] == lock["version"]
         and reference_expand["process"]["torch_git"] == lock["git_commit"]
         and reference_expand["count"] == reference_expand["planned_count"] == row_count
         and reference_expand["observations"] == record,
         "complete independently collected actual expand reference")
    need(review_expand["status"] == "PASS_EXPAND_REFERENCE_GEOMETRY_REVIEW"
         and review_expand["count"] == row_count
         and review_expand["population_sha256"] == reference_expand["population_sha256"]
         and review_expand["actual_reference_torch_executed"] is True,
         "complete independent geometry, alias, lifetime and wheel review")
    need(native_expand["status"] == "PASS_NATIVE_EXPAND_SCOPED_TESTS"
         and native_expand["native_sha256"] == pair["native_sha256"]
         and native_expand["supplied_reference_cases"] == row_count > 0
         and native_expand["actual_reference"]["sha256"] == record["sha256"]
         and native_expand["actual_reference"]["bytes"] == record["bytes"]
         and native_expand["cases"] == native_expand["fixed_cases"] + row_count
         and native_expand["exit_code"] == 0 and native_expand["stdout_EOF"] is True
         and native_expand["stderr_EOF"] is True, "every actual expand row executed on selected image")

    reference_repeat = document("repeat-reference/report.json")
    native_repeat = document("repeat-native/report.json")
    controls_repeat = document("repeat-controls/report.json")
    integration = document("expand-repeat-integration/report.json")
    repeat_observations = directory / "repeat-reference/observations.jsonl.gz"
    need(reference_repeat["status"] == "PASS_ACTUAL_TORCH_FINITE_REFERENCE"
         and reference_repeat["torch_executed"] is True
         and reference_repeat["torch_version"] == lock["version"]
         and reference_repeat["torch_git"] == lock["git_commit"]
         and reference_repeat["observations_sha256"] == identity(repeat_observations)["sha256"],
         "actual fixed-version repeat/tile reference")
    need(native_repeat["status"] == "PASS_NATIVE_REPEAT_FINITE_DIFFERENTIAL"
         and native_repeat["actual_torch_comparison"] is True and native_repeat["smoke"] is False
         and native_repeat["cases"] == reference_repeat["cases"] > 0
         and native_repeat["build"]["native_sha256"] == pair["native_sha256"],
         "every repeat/tile case executed on the same selected image")
    need(controls_repeat["status"] == "PASS_NATIVE_REPEAT_CONTROLS"
         and controls_repeat["native_executed"] is True
         and controls_repeat["build"]["native_sha256"] == pair["native_sha256"],
         "actual repeat protocol, lifetime and allocation controls")
    need(integration["status"] == "PASS_NATIVE_EXPAND_REPEAT_INTEGRATION"
         and integration["native_executed"] is True
         and integration["native_sha256"] == pair["native_sha256"]
         and len(integration["cases"]) == 36
         and all(row["status"] == "PASS" for row in integration["cases"])
         and integration["exit_code"] == 0 and integration["stdout_EOF"] is True
         and integration["stderr_EOF"] is True,
         "expand views survive root release and produce independent repeat/tile copies")
    return dict(schema="heptatorch.layout-extensions.finite-comparison.v1",
        status="PASS_LAYOUT_EXTENSIONS_FINITE_TORCH_DIFFERENTIAL",
        functions=pair["functions"], units=pair["units"], source_sha256=pair["source_sha256"],
        native_sha256=pair["native_sha256"], compared_native_artifacts=pair["compared_files"],
        expand_fixed_cases=native_expand["fixed_cases"], expand_actual_reference_cases=row_count,
        expand_total_cases=native_expand["cases"], repeat_actual_reference_cases=native_repeat["cases"],
        expand_frames=native_expand["frames"], repeat_frames=native_repeat["frames"],
        repeat_control_frames=controls_repeat["frames"],
        expand_repeat_integration_cases=len(integration["cases"]),
        expand_repeat_integration_frames=integration["frames"],
        torch_version=lock["version"], torch_git=lock["git_commit"],
        actual_torch_comparison=True, same_combined_native_image=True,
        complete_original_regression_executed=False, whole_pytorch_contract_qualified=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("directory", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and not args.output.exists(), "assertions and a new final report")
    try:
        result = complete(args.directory)
    except BaseException as error:
        args.output.write_text(json.dumps(dict(status="FAIL_LAYOUT_EXTENSIONS_FINITE_DIFFERENTIAL",
            error_type=type(error).__name__, error=str(error)), sort_keys=True, indent=2) + "\n")
        raise
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
