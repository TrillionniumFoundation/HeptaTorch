#!/usr/bin/env python3
"""Execute the unchanged five ordinary R53 populations: 328 cases per client."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
import traceback


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[1]


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def need(value, message):
    if not value:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("candidate", "source-index", "binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source-index-sha256", required=True)
    parser.add_argument("--expected-sha256", required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "use unoptimized Python -I -S -B")
    recorded = json.loads((HERE / "ORDINARY_INPUTS.json").read_bytes())
    helpers = {str(REPOSITORY / name): expected for name, expected in recorded["files"].items()}
    need(all(pin(Path(name)) == expected for name, expected in helpers.items()), "fixed original integration reader/controllers")
    compat = REPOSITORY / "tests/integrated_compat_r53_v1"
    sys.path.insert(0, str(compat))
    import common as C
    import verify as V
    controller = C.load_module(compat / "run.py", "_ordinary_original_controller")
    frozen, plans = C.frozen_inputs()
    selected = [s for s in frozen["suites"] if s["name"] in recorded["suites"]]
    C.need([s["name"] for s in selected] == recorded["suites"]
           and sum(s["cases"] for s in selected) == recorded["cases_per_client"] == 328
           and len(frozen["roles"]) * 328 == recorded["total_cases"] == 656,
           "exact separate five-suite ordinary population")
    candidate = args.candidate.resolve(strict=True)
    binary = args.binary.resolve(strict=True)
    index_path = args.source_index.resolve(strict=True)
    build_path = args.build_report.resolve(strict=True)
    output = args.output.resolve()
    C.need(not output.exists() and not output.is_relative_to(candidate), "fresh separate output")
    custody = V.build(candidate, index_path, args.source_index_sha256, binary,
                      args.expected_sha256, build_path, frozen)
    bound = dict(custody["bound_inputs"])
    bound.update(helpers)
    bound.update({str(REPOSITORY / name): expected for name, expected in frozen["files"].items()})
    bound[str(HERE / "ordinary.py")] = pin(HERE / "ordinary.py")
    bound[str(HERE / "ORDINARY_INPUTS.json")] = pin(HERE / "ORDINARY_INPUTS.json")
    output.mkdir(parents=True)
    C.write(output / "CUSTODY.json", {**custody, "all_bound_inputs": bound})
    C.write(output / "PLAN.json", {"schema": "heptatorch.integrated-typed-owner.ordinary-plan.r53.v1",
            "total_cases": 656, "cases_per_client": 328, "roles": frozen["roles"],
            "suites": selected, "original_case_plans": {s["name"]: plans[s["name"]] for s in selected},
            "full680_qualified": False, "page12_executed": False})
    for path in [HERE / "ordinary.py", HERE / "ORDINARY_INPUTS.json", *map(Path, helpers)]:
        name = ("ordinary-" if path.parent == HERE else "integration-") + path.name
        (output / ("CONTROLLER-" + name)).write_bytes(path.read_bytes())
    (output / "SOURCE_INDEX.original.json").write_bytes(index_path.read_bytes())
    (output / "BUILD.original.json").write_bytes(build_path.read_bytes())
    page = C.page_module(frozen)
    rows = []
    report = {"schema": "heptatorch.integrated-typed-owner.ordinary.r53.v1", "status": "RUNNING",
              "total": 656, "passed": 0, "native": custody["native"], "source_index": custody["source_index"],
              "build_report": custody["build_report"], "cases_per_client": 328, "started_ns": time.time_ns(),
              "page12_executed": False, "full680_qualified": False, "full_pytorch_rewrite_complete": False,
              "suites": rows, "all14_original_limits_preserved": True, "original_case_plans_unchanged": True}
    C.write(output / "REPORT.json", report)
    for role in frozen["roles"]:
        role_files = {name[len(role) + 1:]: identity for name, identity in custody["files"].items()
                      if name.startswith(role + "/")}
        for spec in selected:
            name = role + "-" + spec["name"]
            row = {"name": name, "role": role, "suite": spec["name"], "status": "FAIL"}
            try:
                C.need(not C.unchanged(bound), "complete fixed inputs before each ordinary suite")
                command = controller.command_for(spec, candidate, role, binary, custody["native"], output, role_files)
                child = C.child(command, output, name, 600)
                row["process"] = child
                checked = V.suite(output / name, spec, plans[spec["name"]], role_files, custody["native"], frozen, page)
                row.update(checked)
                if child["status"] != "PASS":
                    row["status"] = "FAIL"
            except BaseException:
                row["error"] = traceback.format_exc()
            rows.append(row)
            report["passed"] = sum(s.get("passed", 0) for s in rows)
            C.write(output / "REPORT.json", report)
            print(json.dumps({k: row.get(k) for k in ("name", "status", "passed", "total", "capture_frames")}), flush=True)
    changed = C.unchanged(bound)
    success = not changed and len(rows) == 10 and all(row["status"] == "PASS" for row in rows)
    report.update(status="PASS" if success else "FAIL", finished_ns=time.time_ns(),
                  all_inputs_unchanged=not changed, changed_inputs=changed,
                  native_frame_pairs=sum(row.get("capture_frames", 0) for row in rows),
                  runner=pin(HERE / "ordinary.py"), ordinary_inputs=pin(HERE / "ORDINARY_INPUTS.json"))
    C.write(output / "REPORT.json", report)
    print(json.dumps({key: report[key] for key in ("status", "passed", "total", "native_frame_pairs", "full680_qualified")}), flush=True)
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
