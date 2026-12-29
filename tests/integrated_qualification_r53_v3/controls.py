#!/usr/bin/env python3
"""Check the adapter against retained real success/failure reports and altered metadata."""
import argparse
import copy
import gzip
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
IDENTITIES = {
    "success": {"bytes": 1313805, "sha256": "e33fe7287b72a5ec091f5e742c115e2203bc096e29f3b1b943c374403b40fa65"},
    "failure": {"bytes": 1284092, "sha256": "5c04fe07fecb0f9339197e6c49b7e871736ee5882d9d9a1742d969a53de3741d"},
    "old_runner": {"bytes": 12884, "sha256": "0028785e2c90306d1da1972a3561edc21630fee6e52a2df8953177b9a444408f"},
    "new_runner": {"bytes": 13195, "sha256": "153914d1442beefe08686976a662cd223f0a0172cc24d7d3c35b0a99cb119fe8"},
}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):
        raise ValueError("use unoptimized Python -I -S -B")
    sys.path.insert(0, str(REPO / "tests/integrated_compat_r53_v1"))
    import common as C
    C.frozen_inputs()
    old_path = REPO / "tests/integrated_qualification_r53_v2/run.py"
    C.need(C.file_pin(old_path) == IDENTITIES["old_runner"] and C.file_pin(HERE / "run.py") == IDENTITIES["new_runner"],
           "exact old and corrected readers")
    old = C.load_module(old_path, "_r53_original842_control")
    new = C.load_module(HERE / "run.py", "_r53_corrected842_control")
    raw = {name: gzip.decompress((HERE / "fixtures" / (name + "680.json.gz")).read_bytes())
           for name in ("success", "failure")}
    C.need(all(C.pin(value) == IDENTITIES[name] for name, value in raw.items()), "complete actual reports unchanged")
    reports = {name: json.loads(value) for name, value in raw.items()}
    output = args.output.resolve()
    C.need(not output.exists(), "fresh control output")
    output.mkdir(parents=True)
    rows = []
    with tempfile.TemporaryDirectory(prefix="heptatorch-adapter-controls-") as temporary:
        directory = Path(temporary)
        for name, count, status in (("success", 680, "PASS"), ("failure", 672, "FAIL")):
            (directory / "REPORT.json").write_bytes(raw[name])
            got = new.read_result(directory, "compat680", 680, reports[name]["native"], C)
            C.need(got["status"] == status and got["passed"] == count and got["total"] == 680,
                   "actual complete report keeps its result")
            rows.append({"name": "actual_" + name, "status": "PASS", "result": got})
        (directory / "REPORT.json").write_bytes(raw["success"])
        try:
            old.read_result(directory, "compat680", 680, reports["success"]["native"], C)
        except AssertionError as error:
            C.need(str(error) == "original complete 680 status", "the preserved v2 defect is reproduced exactly")
            rows.append({"name": "original_adapter_defect", "status": "PASS", "observed_error": str(error)})
        else:
            raise AssertionError("original defective adapter unexpectedly accepted the real success report")
        changes = [
            ("short_success_alias", "success", {"status": "PASS"}),
            ("unknown_success_alias", "success", {"status": "PASS_FINITE"}),
            ("missing_complete_qualification", "success", {"full_fixed_population_qualified": False}),
            ("truncated_population", "success", {"actual_cases_reported": 679}),
            ("preflight_only", "success", {"preflight_only": True}),
            ("native_never_started", "success", {"native_execution_started": False}),
            ("changed_inputs", "success", {"all_bound_inputs_unchanged": False}),
            ("different_native", "success", {"native": {"bytes": reports["success"]["native"]["bytes"], "sha256": "0" * 64}}),
            ("prior_failure_marked_success", "failure", {"status": "PASS_FINITE_INTEGRATED_QUALIFICATION", "full_fixed_population_qualified": True}),
            ("all_pass_marked_failure", "success", {"status": "FAIL", "full_fixed_population_qualified": False}),
        ]
        for name, base, delta in changes:
            altered = copy.deepcopy(reports[base])
            altered.update(delta)
            payload = C.json_bytes(altered)
            (directory / "REPORT.json").write_bytes(payload)
            try:
                new.read_result(directory, "compat680", 680, reports[base]["native"], C)
            except AssertionError as error:
                rows.append({"name": name, "status": "PASS", "base": base, "mutation": delta,
                             "altered_report": C.pin(payload), "observed_rejection": str(error)})
            else:
                raise AssertionError("altered report accepted: " + name)
    C.need(len(rows) == 13, "two actual reports, one reproduced defect, ten rejected alterations")
    result = {"schema": "heptatorch.integrated-qualification.adapter-controls.r53.v3", "status": "PASS",
              "native_execution_performed": False, "actual_report_controls": 2,
              "original_defect_reproduced": True, "altered_reports_rejected": 10,
              "all_original_cases_and_expectations_unchanged": True, "controls": rows,
              "inputs": IDENTITIES, "controller": C.file_pin(Path(__file__))}
    C.write(output / "REPORT.json", result)
    print(json.dumps({key: result[key] for key in ("status", "actual_report_controls", "original_defect_reproduced",
          "altered_reports_rejected", "native_execution_performed")}, sort_keys=True))


if __name__ == "__main__":
    main()
