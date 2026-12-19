#!/usr/bin/env python3
"""Supervise the complete unchanged76 population with an explicit getter mapping."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback
sys.path.insert(0, str(Path(__file__).resolve().parent))
import getter_binding as G

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build-directory", "references", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-build-sha256", required=True)
    args = parser.parse_args()
    G.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "original isolated interpreter options")
    policy, evidence = G.source_gate()
    G.need(args.expected_build_sha256 == policy["build_sha256"], "one actual full build")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    package_inputs = {str(p): p.read_bytes() for p in sorted(G.HERE.rglob("*")) if p.is_file()}
    path = G.HERE / "basis/current_runtime_process.py"
    spec = importlib.util.spec_from_file_location("original_process_supervisor_unchanged", path)
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    report = dict(schema="heptatorch.original76.explicit-getter-actual.v1",
        status="RUNNING", phases=[], cases=0, passed_cases=0,
        expected_cases=76, expected_suites=4, native_sha256=policy["native_sha256"],
        source_sha256=policy["source_sha256"], old_default0_failure_retained=True,
        original_reference_and_comparison_assertions_unchanged=True,
        raw_transport_original_and_getter_mapping_explicit=True,
        Torch_executed=False, native_rebuilt=False, full_pytorch_rewrite_complete=False)
    try:
        phases = [
            ("source", 120, [sys.executable, "-I", "-S", "-B", str(G.HERE / "check_source.py")]),
            ("native", 900, [sys.executable, "-I", "-S", "-B", str(G.HERE / "run.py"),
                "--repository", str(args.repository.resolve()),
                "--build-directory", str(args.build_directory.resolve()),
                "--expected-build-sha256", args.expected_build_sha256,
                "--references", str(args.references.resolve()),
                "--output", str(output / "native")])]
        for name, timeout, command in phases:
            directory = output / (name + "-execution")
            directory.mkdir()
            row = dict(name=name, original_timeout_seconds=timeout)
            report["phases"].append(row)
            G.dump(output / "report.json", report)
            row["receipt"] = P.execute(command, directory, timeout, cwd=G.HERE)
            G.dump(output / "report.json", report)
            receipt = row["receipt"]
            G.need(receipt["exit_code"] == 0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
                   and receipt["stderr_bytes"] == 0 and not receipt.get("timed_out")
                   and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors"),
                   "complete original-budget phase: " + name)
        raw = (output / "native/report.json").read_bytes()
        native = json.loads(raw)
        report["native_report"] = dict(bytes=len(raw), sha256=G.sha(raw))
        for name in ("cases","passed_cases","failed_cases","frames","assertions","exact_words","full_rng_bytes","rollback_bytes"):
            report[name] = native.get(name)
        G.need(native["status"] == "PASS" and native["cases"] == native["passed_cases"] == 76
               and native["failed_cases"] == 0 and native["all_inputs_unchanged"] is True
               and len(native["native_suites"]) == 4 and all(r["qualified"] for r in native["native_suites"]),
               "every original76 case and all original comparisons must actually pass")
        report["status"] = "PASS_COMPLETE76_EXPLICIT_GETTER_MAPPING_ONLY"
    except BaseException as error:
        report.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error),
                                               traceback=traceback.format_exc()))
        source = output / "native/report.json"
        if source.exists():
            raw = source.read_bytes()
            report["native_report"] = dict(bytes=len(raw), sha256=G.sha(raw))
            native = json.loads(raw)
            for name in ("cases","passed_cases","failed_cases","frames","assertions"):
                report[name] = native.get(name)
    finally:
        changed = [p for p, raw in package_inputs.items() if Path(p).read_bytes() != raw]
        report["package_sources_unchanged"] = not changed
        report["changed_package_sources"] = changed
        if changed:
            report["status"] = "FAIL"
        report["package_inputs"] = {p:dict(bytes=len(raw),sha256=G.sha(raw)) for p,raw in package_inputs.items()}
        G.dump(output / "report.json", report)
    print(json.dumps({k:report.get(k) for k in ("status","cases","passed_cases","failed_cases","frames","assertions","error")}, sort_keys=True), flush=True)
    return 0 if report["status"].startswith("PASS_") else 1

if __name__ == "__main__":
    raise SystemExit(main())
