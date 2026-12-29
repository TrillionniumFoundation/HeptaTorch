#!/usr/bin/env python3
"""Re-read one completed frozen v2 execution without starting native processes."""
import argparse
import json
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OLD_RUNNER = {"bytes": 12884, "sha256": "0028785e2c90306d1da1972a3561edc21630fee6e52a2df8953177b9a444408f"}
NEW_RUNNER = {"bytes": 13195, "sha256": "153914d1442beefe08686976a662cd223f0a0172cc24d7d3c35b0a99cb119fe8"}
FROZEN = {"bytes": 4520, "sha256": "2e3a7ed7d2608a87f05cfce31d598863cec21fa4732b514ec88dbe81f3b03c7b"}
POPULATIONS = [("compat680", "compat680", 680), ("typed38", "typed38", 76),
               ("parameter33", "parameter33", 66),
               ("client14-gradient_clear6", "gradient_clear6", 6),
               ("client14-shared4", "shared4", 4),
               ("canonical-client14-gradient_clear6", "gradient_clear6", 6),
               ("canonical-client14-shared4", "shared4", 4)]


def inventory(directory, C):
    rows = {}
    for path in sorted(directory.rglob("*")):
        C.need(not path.is_symlink(), "execution evidence may not contain symlinks")
        if path.is_file():
            rows[path.relative_to(directory).as_posix()] = C.file_pin(path)
    return rows


def original_process(execution, row, plan, C):
    name = row["name"]
    process = C.read(execution / (name + ".process.json"))
    C.need(process == row["process"], "complete original outer process record")
    C.need(process["argv"] == plan["argv"] and process["environment"] == {}, "original command and environment")
    C.need(process["wall_limit_seconds"] == plan["outer_timeout_seconds"], "original outer deadline")
    C.need(process["stdout"] == C.file_pin(execution / (name + ".stdout"))
           and process["stderr"] == C.file_pin(execution / (name + ".stderr")), "both complete original pipes")
    clean = (process["started"] and not process["timed_out"] and process["exit_code"] == 0
             and process["stdout_EOF"] and process["stderr_EOF"]
             and process["stderr"] == C.pin(b""))
    C.need((process["status"] == "PASS") == clean, "original process success predicate")
    return process


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("candidate", "composition-index", "binary", "build-report", "execution", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source-index-sha256", required=True)
    parser.add_argument("--expected-sha256", required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):
        raise ValueError("use unoptimized Python -I -S -B")
    sys.path.insert(0, str(REPO / "tests/integrated_compat_r53_v1"))
    import common as C
    import verify as V
    C.need(C.file_pin(HERE / "run.py") == NEW_RUNNER, "exact corrected adapter")
    C.need(C.file_pin(HERE / "FROZEN_INPUTS.json") == FROZEN, "unchanged complete population")
    adapter = C.load_module(HERE / "run.py", "_r53_corrected842_adapter")
    frozen = C.read(HERE / "FROZEN_INPUTS.json")
    C.need(not C.unchanged({str(REPO / name): identity for name, identity in frozen["files"].items()}),
           "all original controllers unchanged")
    original, _ = C.frozen_inputs()
    candidate, index, binary, build, execution, output = [p.resolve() for p in
        (args.candidate, args.composition_index, args.binary, args.build_report, args.execution, args.output)]
    C.need(not output.exists() and not output.is_relative_to(execution)
           and not output.is_relative_to(candidate) and not execution.is_relative_to(output),
           "fresh separate readback output")
    old = C.read(execution / "REPORT.json")
    C.need(old["schema"] == "heptatorch.integrated-qualification.native842.r53.v2"
           and old["status"] in ("PASS", "FAIL") and old["finished_ns"] > old["started_ns"],
           "original execution is complete")
    C.need(old["runner"] == OLD_RUNNER and C.file_pin(execution / "CONTROLLER-run.py") == OLD_RUNNER,
           "exact original v2 runner retained")
    C.need(old["frozen_inputs"] == FROZEN and C.file_pin(execution / "CONTROLLER-FROZEN_INPUTS.json") == FROZEN,
           "exact original frozen cases retained")
    C.need(old["total_planned"] == 842 and old["native_execution_started"], "complete original native population")
    before = inventory(execution, C)
    custody = V.build(candidate, index, args.source_index_sha256, binary, args.expected_sha256, build, original)
    for key in ("native", "source_index", "build_report", "limits"):
        C.need(old[key] == custody[key], "original execution identity: " + key)
    old_custody = C.read(execution / "CUSTODY.json")
    bound = {**old_custody["all_bound_inputs"], **custody["bound_inputs"], **custody["build_artifacts"]}
    bound.update({str(HERE / "run.py"): NEW_RUNNER, str(HERE / "FROZEN_INPUTS.json"): FROZEN,
                  str(Path(__file__)): C.file_pin(Path(__file__))})
    C.need(not C.unchanged(bound), "all original and current bound inputs unchanged")
    plan = C.read(execution / "PLAN.json")
    C.need([(r["name"], r["population"], r["cases"]) for r in plan] == POPULATIONS, "all seven original plan groups")
    C.need([(r["name"], r["population"], r["total_planned"]) for r in old["groups"]] == POPULATIONS,
           "all seven groups actually completed")
    output.mkdir(parents=True)
    report = {"schema": "heptatorch.integrated-qualification.readback842.r53.v3", "status": "RUNNING",
              "native": custody["native"], "source_index": custody["source_index"], "build_report": custody["build_report"],
              "limits": custody["limits"], "total_planned": 842, "groups": [], "started_ns": time.time_ns(),
              "native_execution_performed": False, "native_execution_provenance": "complete frozen v2 capture",
              "original_execution_report": before["REPORT.json"], "original_execution_status": old["status"],
              "original_runner": OLD_RUNNER, "corrected_adapter": NEW_RUNNER, "frozen_inputs": FROZEN,
              "full_SOURCE_admission": False, "full3043_qualified": False, "full_pytorch_rewrite_complete": False}
    C.write(output / "REPORT.json", report)
    for previous, planned, (name, kind, total) in zip(old["groups"], plan, POPULATIONS):
        row = {"name": name, "population": kind, "total_planned": total, "status": "FAIL",
               "original_aggregate_status": previous["status"]}
        try:
            process = original_process(execution, previous, planned, C)
            row["process"] = process
            row.update(adapter.read_result(execution / name, kind, total, custody["native"], C))
            if process["status"] != "PASS":
                row["status"] = "FAIL"
        except BaseException:
            row.update(status="FAIL", error=traceback.format_exc())
        report["groups"].append(row)
        C.write(output / "REPORT.json", report)
    page, traces = C.page_module(original), []
    for terminal_path in sorted(execution.rglob("transport.json")):
        row = {"path": terminal_path.relative_to(execution).as_posix(), "status": "FAIL",
               "terminal": C.file_pin(terminal_path)}
        try:
            row["record"] = C.trace_record(page, terminal_path.parent, custody["native"])
            row["status"] = "PASS"
        except BaseException:
            row["error"] = traceback.format_exc()
            row["actual_terminal"] = C.read(terminal_path)
        traces.append(row)
    C.write(output / "ALL_NATIVE_TRANSPORTS.json", traces)
    C.need(traces == C.read(execution / "ALL_NATIVE_TRANSPORTS.json"), "every original transport reproduced exactly")
    after = inventory(execution, C)
    changed = C.unchanged(bound)
    passed = sum(row.get("passed", 0) for row in report["groups"])
    success = (before == after and not changed and all(row["status"] == "PASS" for row in report["groups"])
               and passed == 842 and len(traces) == frozen["expected_native_transports_if_all_pass"] == 866
               and all(row["status"] == "PASS" for row in traces))
    C.write(output / "EXECUTION_INPUTS.json", before)
    C.write(output / "CUSTODY.json", {**custody, "all_bound_inputs": bound})
    report.update(status="PASS" if success else "FAIL", all_five_populations_qualified=success, passed=passed,
                  actual_cases_reported=sum(row.get("total", 0) for row in report["groups"]),
                  actual_native_processes=len(traces), verified_native_frame_pairs=sum(
                      row.get("record", {}).get("completed_frames", 0) for row in traces),
                  transport_failures=sum(row["status"] != "PASS" for row in traces),
                  complete_native_transport_readback=all(row["status"] == "PASS" for row in traces),
                  all_execution_records_unchanged=before == after, execution_record_files=len(before),
                  execution_record_bytes=sum(row["bytes"] for row in before.values()),
                  all_bound_inputs_unchanged=not changed, changed_inputs=changed,
                  finished_ns=time.time_ns(), reader=C.file_pin(Path(__file__)))
    C.write(output / "REPORT.json", report)
    print(json.dumps({key: report[key] for key in ("status", "passed", "total_planned", "actual_native_processes",
          "verified_native_frame_pairs", "transport_failures", "native_execution_performed")}), flush=True)
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
