#!/usr/bin/env python3
"""Bind a fresh R53 cold build and run the unchanged 33 Parameter cases on both clients."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
import traceback


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[1]


def pin(raw):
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
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize, "use unoptimized Python -I -S -B")
    selected_raw = (HERE / "FROZEN_INPUTS.json").read_bytes()
    selected = json.loads(selected_raw)
    helpers = {str(REPOSITORY / name): identity for name, identity in selected["files"].items()}
    need(all(pin(Path(name).read_bytes()) == identity for name, identity in helpers.items()),
         "all complete original runner, reader, plan and build-custody inputs")
    compat = REPOSITORY / "tests/integrated_compat_r53_v1"
    sys.path.insert(0, str(compat))
    import common as C
    import verify as V
    frozen = json.loads((compat / "FROZEN_INPUTS.json").read_bytes())
    candidate = args.candidate.resolve(strict=True)
    index_path = args.source_index.resolve(strict=True)
    binary = args.binary.resolve(strict=True)
    build_path = args.build_report.resolve(strict=True)
    output = args.output.resolve()
    need(not output.exists() and not output.is_relative_to(candidate), "fresh separate qualification output")
    custody = V.build(candidate, index_path, args.source_index_sha256, binary,
                      args.expected_sha256, build_path, frozen)
    bound = dict(custody["bound_inputs"])
    bound.update(helpers)
    bound.update(custody["build_artifacts"])
    bound[str(HERE / "FROZEN_INPUTS.json")] = pin(selected_raw)
    bound[str(HERE / "run.py")] = pin((HERE / "run.py").read_bytes())
    need(not C.unchanged(bound), "all original complete sources, tools, objects and inputs")
    output.mkdir(parents=True)
    C.write(output / "CUSTODY.json", {**custody, "all_bound_inputs": bound})
    for name in ("run.py", "FROZEN_INPUTS.json"):
        (output / ("CONTROLLER-" + name)).write_bytes((HERE / name).read_bytes())
    (output / "SOURCE_INDEX.original.json").write_bytes(index_path.read_bytes())
    (output / "BUILD.original.json").write_bytes(build_path.read_bytes())
    rows = []
    report = {"schema": "heptatorch.integrated-parameter-cast.native.r53.v1", "status": "RUNNING",
              "started_ns": time.time_ns(), "native": custody["native"], "source_index": custody["source_index"],
              "build_report": custody["build_report"], "cases_per_client": 33, "total": 66,
              "suites": rows, "all14_original_limits_preserved": True, "objects_reused": False,
              "original_r52_runner_and_plan_bytes_unchanged": True, "native_stderr_gate_unchanged": True,
              "full680_executed": False, "full680_qualified": False, "full_pytorch_rewrite_complete": False}
    C.write(output / "REPORT.json", report)
    for suite in ("parameter33",):
        expected = selected["suites"][suite]
        row = {"suite": suite, "status": "FAIL", "total": expected["cases"] * 2, "passed": 0}
        try:
            need(not C.unchanged(bound), "all complete bound inputs before each original suite")
            command = [sys.executable, "-I", "-S", "-B",
                       str(REPOSITORY / "tests/integrated_typed_owner_r53_v1/run.py"),
                       "--candidate", str(candidate), "--source-index", str(index_path),
                       "--source-index-sha256", args.source_index_sha256, "--binary", str(binary),
                       "--expected-sha256", args.expected_sha256, "--suite", suite,
                       "--output", str(output / suite), "--label", "r53-highcomplex-parameter-cast"]
            process = C.child(command, output, suite, 1260)
            row["process"] = process
            raw = (output / suite / "REPORT.json").read_bytes()
            checked = json.loads(raw)
            need(checked["schema"] == "heptatorch.integrated-typed-owner.native.r53.v1"
                 and checked["suite"] == suite and checked["native"] == custody["native"]
                 and checked["source_index"] == custody["source_index"]
                 and checked["all_inputs_unchanged"] is True, "same-image original suite evidence")
            roles = checked["roles"]
            need([r["role"] for r in roles] == selected["roles"]
                 and all(r["total"] == expected["cases"] and r["complete_wire_readback"] is True
                         and r["plan"] == expected["plan"] for r in roles),
                 "both original complete populations and wire records")
            passed = sum(r["passed"] for r in roles)
            row.update(report=pin(raw), passed=passed, roles=roles,
                       native_frame_pairs=sum(r["frames"] for r in roles))
            if (process["status"] == "PASS" and checked["status"] == "PASS"
                    and passed == expected["cases"] * 2 and all(r["status"] == "PASS" for r in roles)):
                row["status"] = "PASS"
        except BaseException:
            row["error"] = traceback.format_exc()
        rows.append(row)
        C.write(output / "REPORT.json", report)
        print(json.dumps({k: row.get(k) for k in ("suite", "status", "passed", "total", "native_frame_pairs")}), flush=True)
    changed = C.unchanged(bound)
    C.source_tree(candidate, custody["files"])
    success = not changed and len(rows) == 1 and all(r["status"] == "PASS" for r in rows)
    report.update(status="PASS" if success else "FAIL", finished_ns=time.time_ns(),
                  all_inputs_unchanged=not changed, changed_inputs=changed,
                  passed=sum(r["passed"] for r in rows),
                  native_frame_pairs=sum(r.get("native_frame_pairs", 0) for r in rows),
                  runner=bound[str(HERE / "run.py")], frozen_inputs=pin(selected_raw))
    C.write(output / "REPORT.json", report)
    print(json.dumps({k: report[k] for k in ("status", "passed", "total", "native_frame_pairs")}), flush=True)
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
