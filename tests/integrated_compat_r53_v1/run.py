#!/usr/bin/env python3
"""Qualify the fixed 680-case R53 integration population on one explicitly pinned ELF."""
import argparse
import json
from pathlib import Path
import sys
import time
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C
import verify as V


def prior_evidence(output, paths, frozen):
    directory = output / "prior-evidence"
    directory.mkdir()
    mandatory = {str((C.REPOSITORY / name).resolve()): p
                 for name, p in frozen["mandatory_prior_evidence"].items()}
    selected = list(dict.fromkeys([*mandatory, *(str(p.resolve(strict=True)) for p in paths)]))
    rows, bound = [], {}
    for number, name in enumerate(selected):
        source = Path(name)
        raw = source.read_bytes()
        identity = C.pin(raw)
        C.need(name not in mandatory or identity == mandatory[name], "unchanged frozen prior evidence")
        destination = directory / (str(number).zfill(3) + "-" + source.name)
        destination.write_bytes(raw)
        C.need(C.file_pin(destination) == identity, "complete original prior report copied")
        rows.append({"source": name, "copy": destination.relative_to(output).as_posix(),
                     "identity": identity, "counted_in_current_population": False,
                     "historical_outcome_superseded": False})
        bound[name] = identity
    C.write(output / "PRIOR_EVIDENCE.json", {"reports": rows,
            "original_failures_preserved": True, "current_run_does_not_reclassify_prior_outcomes": True})
    return bound, rows


def command_for(spec, candidate, role, binary, native, output, client_files):
    label = role + "-" + spec["name"]
    runner = C.REPOSITORY / spec.get("adapter", spec["runner"])
    command = [sys.executable, "-I", "-S", "-B", str(runner), "--client", str(candidate / role),
               "--binary", str(binary), "--output", str(output / label)]
    if spec["name"] != "sum76":
        command.extend(["--expected-sha256", native["sha256"]])
    if spec["name"] == "page12":
        command.extend(["--expected-client-files-sha256", C.pin(C.json_bytes(client_files))["sha256"]])
    else:
        command.extend(["--label", "r53-integrated-" + label])
    return command


def arguments():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--candidate", type=Path, required=True, help="Restored source82/client14/canonical-client14 tree")
    p.add_argument("--composition-index", type=Path, required=True, help="Original composer index or unchanged COMPOSITION_INDEX.json")
    p.add_argument("--source-index-sha256", required=True)
    p.add_argument("--binary", type=Path, required=True)
    p.add_argument("--expected-sha256", required=True, help="Explicit new ELF SHA256")
    p.add_argument("--build-report", type=Path, required=True, help="Original complete cold native/build.json")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--prior-report", type=Path, action="append", default=[])
    p.add_argument("--page-baseline-client14", nargs=2, metavar=("DIRECTORY", "REPORT_SHA256"))
    p.add_argument("--page-baseline-canonical-client14", nargs=2, metavar=("DIRECTORY", "REPORT_SHA256"))
    p.add_argument("--require-baseline-byte-equality", action="store_true")
    p.add_argument("--preflight-only", action="store_true", help="Validate custody without starting any suite/native process")
    return p.parse_args()


def historical_comparisons(args, output, page, frozen, plans):
    selections = {"client14": args.page_baseline_client14,
                  "canonical-client14": args.page_baseline_canonical_client14}
    comparisons = []
    for role, selection in selections.items():
        if selection is None:
            continue
        row = {"role": role, "status": "FAIL_BASELINE_EVIDENCE"}
        try:
            row.update(V.baseline_comparison(Path(selection[0]).resolve(strict=True), selection[1],
                       output / (role + "-page12"), page, frozen, plans["page12"]))
        except Exception:
            row["error"] = traceback.format_exc()
        comparisons.append(row)
    C.write(output / "BASELINE_COMPARISONS.json", {
        "required_for_current_qualification": args.require_baseline_byte_equality,
        "comparisons": comparisons, "no_same_client_causality_claim_when_client_hashes_differ": True})
    return comparisons


def prepare(args, output, report):
    frozen, plans = C.frozen_inputs()
    candidate = args.candidate.resolve(strict=True)
    index_path = args.composition_index.resolve(strict=True)
    binary, build_report = args.binary.resolve(strict=True), args.build_report.resolve(strict=True)
    C.need(not output.is_relative_to(candidate), "output must not modify selected sources")
    C.need(not args.require_baseline_byte_equality or
           (args.page_baseline_client14 and args.page_baseline_canonical_client14),
           "both historical baselines required for the additional equality gate")
    custody = V.build(candidate, index_path, args.source_index_sha256, binary,
                      args.expected_sha256, build_report, frozen)
    native, bound = custody["native"], dict(custody["bound_inputs"])
    bound.update({str(C.REPOSITORY / name): identity for name, identity in frozen["files"].items()})
    local_files = ["run.py", "common.py", "verify.py", "page_cursor.py", "FROZEN_INPUTS.json", "FIXED_PLANS.json"]
    for name in local_files:
        bound[str(C.HERE / name)] = C.file_pin(C.HERE / name)
        (output / ("CONTROLLER-" + name)).write_bytes((C.HERE / name).read_bytes())
    prior_inputs, prior = prior_evidence(output, args.prior_report, frozen)
    bound.update(prior_inputs)
    (output / "COMPOSITION_INDEX.original.json").write_bytes(index_path.read_bytes())
    (output / "BUILD.original.json").write_bytes(build_report.read_bytes())
    matrix, roles = [], {}
    for role in frozen["roles"]:
        roles[role] = {name[len(role) + 1:]: identity for name, identity in custody["files"].items()
                       if name.startswith(role + "/")}
        for spec in frozen["suites"]:
            matrix.append({"name": role + "-" + spec["name"], "role": role, "suite": spec["name"],
                           "total": spec["cases"], "plan": spec["plan"],
                           "runner": frozen["files"][spec["runner"]],
                           "command": command_for(spec, candidate, role, binary, native, output, roles[role])})
    C.write(output / "PLAN.json", {"schema": "heptatorch.integrated-compat.execution-plan.r53.v1",
        "native": native, "source_index": custody["source_index"], "total_cases": 680,
        "suites": matrix, "fixed_cases": plans, "unchanged_native_session_timeouts": True,
        "outer_suite_timeouts_seconds": {"standard": 600, "page12": 1800}})
    bound[str(output / "PLAN.json")] = C.file_pin(output / "PLAN.json")
    C.write(output / "CUSTODY.json", {**custody, "all_bound_inputs": bound,
                                     "frozen_runners": frozen["files"], "prior_reports": prior})
    report.update(native=native, source_index=custody["source_index"], build_report=custody["build_report"],
                  limits=custody["limits"], all14_original_limits_preserved=True,
                  compiler_and_linker_processes=65, plan=C.file_pin(output / "PLAN.json"),
                  prior_reports=len(prior), complete_source_client_files=110)
    return frozen, plans, candidate, custody, bound, matrix, roles


def qualify(args, output, report, state):
    frozen, plans, candidate, custody, bound, matrix, roles = state
    page = C.page_module(frozen)
    by_name = {spec["name"]: spec for spec in frozen["suites"]}
    for entry in matrix:
        changed = C.unchanged(bound)
        C.need(not changed, "bound input changed before next suite: " + repr(changed))
        spec = by_name[entry["suite"]]
        print(json.dumps({"suite": entry["name"], "status": "STARTING", "planned_cases": entry["total"]}), flush=True)
        report["native_execution_requested"] = True
        process = C.child(entry["command"], output, entry["name"], 1800 if spec["name"] == "page12" else 600)
        report["suite_execution_started"] = report.get("suite_execution_started", False) or process["started"]
        native_seen = False
        for terminal in (output / entry["name"]).rglob("transport.json"):
            try:
                pid = C.read(terminal).get("pid")
                native_seen = native_seen or (type(pid) is int and pid > 0)
            except Exception:
                pass
        if native_seen:
            report["native_execution_started"] = True
        elif process["started"] and report["native_execution_started"] is not True:
            report["native_execution_started"] = None
        row = {"name": entry["name"], "role": entry["role"], "suite": entry["suite"],
               "status": "FAIL", "total": entry["total"], "passed": 0,
               "cases_reported": 0, "process": process}
        try:
            row.update(V.suite(output / entry["name"], spec, plans[spec["name"]],
                               roles[entry["role"]], custody["native"], frozen, page))
            if process["status"] != "PASS":
                row["status"] = "FAIL"
        except Exception:
            row["qualification_error"] = traceback.format_exc()
            # Interrupted runners may preserve individual results without a final aggregate.
            # Retain those counts, but do not promote them to qualified suite passes.
            partial = []
            expected_cases = plans[spec["name"]]["cases"] if spec["name"] == "page12" else plans[spec["name"]]
            for case in expected_cases:
                name = case if spec["name"] == "page12" else case["name"]
                path = (output / entry["name"] / name / "REPORT.json" if spec["name"] == "page12"
                        else output / entry["name"] / (name + ".json"))
                try:
                    original = C.read(path)
                    if original["case"] == case and original["status"] in ("PASS", "FAIL"):
                        partial.append({"case": name, "status": original["status"], "report": C.file_pin(path)})
                except Exception:
                    pass
            row.update(cases_reported=len(partial), partial_case_reports=partial,
                       reported_passes_without_full_suite_qualification=sum(x["status"] == "PASS" for x in partial))
        report["runs"].append(row)
        C.write(output / "REPORT.json", report)
        print(json.dumps({"suite": entry["name"], "status": row["status"], "passed": row["passed"],
                          "total": row["total"], "exit_code": process["exit_code"]}), flush=True)
        C.need(not process.get("interrupted"), "interrupted; remaining suites stay unqualified")
    comparisons = historical_comparisons(args, output, page, frozen, plans)
    changed = C.unchanged(bound)
    C.source_tree(candidate, custody["files"])
    passed = sum(row["passed"] for row in report["runs"])
    complete = (len(report["runs"]) == 12 and passed == 680 and not changed
                and all(row["status"] == "PASS" for row in report["runs"]))
    if args.require_baseline_byte_equality:
        complete = complete and len(comparisons) == 2 and all(
            row["status"] == "PASS_BYTE_EQUIVALENCE" for row in comparisons)
    report.update(status="PASS_FINITE_INTEGRATED_QUALIFICATION" if complete else "FAIL",
                  full_fixed_population_qualified=complete, passed=passed,
                  actual_cases_reported=sum(row["cases_reported"] for row in report["runs"]),
                  all_bound_inputs_unchanged=not changed, changed_inputs=changed,
                  capture_frames=sum(row.get("capture_frames", 0) for row in report["runs"]),
                  replay_frames=sum(row.get("replay_frames", 0) for row in report["runs"]),
                  native_process_records=sum(len(row.get("native_processes", [])) for row in report["runs"]),
                  historical_comparisons=comparisons)


def main():
    args = arguments()
    output = args.output.resolve()
    C.need(not output.exists(), "fresh qualification output required")
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    report = {
        "schema": "heptatorch.integrated-compat.qualification.r53.v1", "status": "RUNNING",
        "total_planned": 680, "suite_count_planned": 12, "runs": [], "scope": dict(C.SCOPE),
        "native_execution_started": False, "preflight_only": args.preflight_only,
        "baseline_byte_equality_required": args.require_baseline_byte_equality,
        "prior_failures_counted_as_current_passes": False,
    }
    C.write(output / "REPORT.json", report)
    bound = {}
    try:
        state = prepare(args, output, report)
        bound = state[4]
        if args.preflight_only:
            C.need(not C.unchanged(bound), "preflight changed a bound input")
            report.update(status="PASS_PREFLIGHT_ONLY", actual_cases_run=0, passed=0,
                          full_fixed_population_qualified=False, all_bound_inputs_unchanged=True)
        else:
            qualify(args, output, report, state)
    except BaseException:
        report.update(status="FAIL", qualification_error=traceback.format_exc(),
                      full_fixed_population_qualified=False, changed_inputs=C.unchanged(bound))
    report["elapsed_seconds"] = time.monotonic() - started
    try:
        # Aggregate report and inventory are finalized after their immutable payloads.
        excluded = {"REPORT.json", "ARTIFACTS.json"}
        files = {p.relative_to(output).as_posix(): C.file_pin(p)
                 for p in sorted(output.rglob("*")) if p.is_file()
                 and p.relative_to(output).as_posix() not in excluded}
        C.write(output / "ARTIFACTS.json", {"schema": "heptatorch.integrated-compat.artifacts.r53.v1",
                "files": files, "payload_bytes": sum(x["bytes"] for x in files.values())})
        report["artifacts"] = C.file_pin(output / "ARTIFACTS.json")
    except Exception:
        report.update(status="FAIL", artifact_inventory_error=traceback.format_exc(),
                      full_fixed_population_qualified=False)
    C.write(output / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "passed": report.get("passed", 0), "total_planned": 680,
                      "report": str(output / "REPORT.json"),
                      "native_execution_started": report["native_execution_started"]}), flush=True)
    return 0 if report["status"] in ("PASS_PREFLIGHT_ONLY", "PASS_FINITE_INTEGRATED_QUALIFICATION") else 1


if __name__ == "__main__":
    raise SystemExit(main())
