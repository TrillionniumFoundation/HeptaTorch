#!/usr/bin/env python3
"""Bind source110 and the original native build, then run both fixed Module client suites."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[1]
sys.path.insert(0, str(HERE))
import run as runner


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("candidate", "composition-index", "binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("source-index-sha256", "expected-sha256", "label"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    runner.need(not args.output.exists(), "new qualification output required")
    frozen, plan = runner.frozen_inputs()
    compat = REPOSITORY / "tests/integrated_compat_r53_v1"
    sys.path.insert(0, str(compat))
    import common as C
    import verify as V
    compat_frozen, unused = C.frozen_inputs()
    build = V.build(args.candidate.resolve(), args.composition_index.resolve(),
                    args.source_index_sha256, args.binary.resolve(), args.expected_sha256,
                    args.build_report.resolve(), compat_frozen)
    args.output.mkdir(parents=True, exist_ok=False)
    C.write(args.output / "PREFLIGHT.json", build)
    C.write(args.output / "PLAN.json", {"roles": ["client14", "canonical-client14"], "cases": plan})
    rows = []
    for role in ("client14", "canonical-client14"):
        command = [sys.executable, "-I", "-S", "-B", str(HERE / "run.py"),
                   "--client", str(args.candidate.resolve() / role),
                   "--binary", str(args.binary.resolve()), "--expected-sha256", args.expected_sha256,
                   "--output", str(args.output.resolve() / role), "--label", args.label + ":" + role]
        process = C.child(command, args.output, role, 7200)
        row = dict(role=role, process=process, status="FAIL")
        report_path = args.output / role / "REPORT.json"
        if report_path.exists():
            report = C.read(report_path)
            C.need(report["schema"] == "heptatorch.module-gradient.native.r54.v1"
                   and report["total"] == len(report["cases"]) == 187
                   and [item["case"] for item in report["cases"]] == plan,
                   "complete unchanged Module case population")
            expected_sources = {name.rsplit("/", 1)[1]: identity for name, identity in build["files"].items()
                                if name.startswith(role + "/")}
            C.need(report["native"] == build["native"] and report["sources"] == expected_sources,
                   "child used the selected complete client and native image")
            row.update(report=C.file_pin(report_path), passed=report["passed"], total=187,
                       native_processes_started=report["native_processes_started"],
                       clean_native_processes=report["clean_native_processes"],
                       complete_frame_pairs=report["complete_frame_pairs"])
            if report["status"] == "PASS" and report["passed"] == 187 and process["exit_code"] == 0 \
                    and process["stdout_EOF"] and process["stderr_EOF"] and report["all_inputs_unchanged"]:
                row["status"] = "PASS"
        rows.append(row)
        C.write(args.output / "PROGRESS.json", rows)
        print(json.dumps(row), flush=True)
    changed = C.unchanged(build["bound_inputs"] | build["build_artifacts"])
    frozen_after, plan_after = runner.frozen_inputs()
    stable = not changed and frozen_after == frozen and plan_after == plan
    report = dict(schema="heptatorch.module-gradient.qualification.r54.v1", label=args.label,
                  status="PASS" if stable and all(row["status"] == "PASS" for row in rows) else "FAIL",
                  total=374, passed=sum(row.get("passed", 0) for row in rows), rows=rows,
                  native=build["native"], source_index=build["source_index"], limits=build["limits"],
                  bound_build=build["build_report"], original_native_build_reused=True,
                  new_cold_build_performed=False, all_inputs_unchanged=stable, changed_inputs=changed,
                  native_processes_started=sum(row.get("native_processes_started", 0) for row in rows),
                  clean_native_processes=sum(row.get("clean_native_processes", 0) for row in rows),
                  complete_frame_pairs=sum(row.get("complete_frame_pairs", 0) for row in rows),
                  full_module_contract_qualified=False, full_pytorch_rewrite_complete=False)
    C.write(args.output / "REPORT.json", report)
    print(json.dumps({key: report[key] for key in ("status", "passed", "total",
                      "native_processes_started", "complete_frame_pairs")}), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
