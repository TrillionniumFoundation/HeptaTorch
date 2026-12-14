#!/usr/bin/env python3
"""Serialize all twelve full Half matrix/control/native/replay stages with exact process evidence."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("half_extended_matrix_adapter", HERE / "adapters.py")
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
q = a.q


def plan(args):
    rows = []
    for family in a.FAMILIES:
        for kind in ("matrix", "controls"):
            stem = family + "-" + kind
            for mode in ("native", "replay"):
                output = args.output / stem if mode == "native" else args.output / (stem + "-replay.json")
                command = [sys.executable, "-I", "-S", "-B", str(HERE / "run.py"), "--family", family,
                           "--kind", kind, "--mode", mode, "--build-report", str(args.build_report),
                           "--reference", str(args.reference_root / family), "--output", str(output)]
                command += ["--binary", str(args.build_report.parent / "heptatorch")] if mode == "native" else [
                    "--execution", str(args.output / stem)]
                rows.append(dict(name=stem + "-" + mode, family=family, kind=kind, mode=mode,
                                 command=command, output=str(output)))
    q.need(len(rows) == 12, "all three full matrices and controls with their independent physical replays")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build-report", "reference-root", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    q.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "isolated source-only serial controller with assertions")
    args.build_report = args.build_report.resolve(strict=True)
    args.reference_root = args.reference_root.resolve(strict=True)
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    sources = a.inventory()
    bound = q.bind(args.build_report, args.build_report.parent / "heptatorch")
    steps = plan(args)
    q.save(args.output / "plan.json", steps)
    supervisor = q.original(q.PROCESS, "half_extended_full_process_supervisor")
    for row in steps:
        directory = args.output / "stages" / row["name"]
        directory.mkdir(parents=True, exist_ok=False)
        result = supervisor.execute(row["command"], directory, 3600, cwd=q.ROOT)
        q.save(directory / "process.json", result)
        q.need(result["exit_code"] == 0 and result["stdout_EOF"] and result["stderr_EOF"]
               and result["stderr_bytes"] == 0 and result["forced_cleanup"] is False
               and result["cleanup_errors"] == [], "complete original Half stage: " + row["name"])
        print(json.dumps(dict(stage=row["name"], exit_code=0)), flush=True)
    for row in steps:
        directory = args.output / "stages" / row["name"]
        process = q.document(q.read(directory / "process.json"))
        q.need(process["argv"] == row["command"] and process["exit_code"] == 0 and process["stdout_EOF"]
               and process["stderr_EOF"] and process["stderr_bytes"] == 0 and process["forced_cleanup"] is False
               and process["cleanup_errors"] == [], "all actual stage commands and completed processes")
        for stream in ("stdout", "stderr"):
            q.need(q.record(directory / ("runner." + stream)) == dict(bytes=process[stream + "_bytes"],
                   sha256=process[stream + "_sha256"]), "entire original actual Half stage stream")
    q.need(a.inventory() == sources and q.bind(args.build_report, args.build_report.parent / "heptatorch") == bound,
           "entire complete source inventory and image unchanged")
    fixed = q.frozen()["families"]
    report = dict(schema="heptatorch.clone-half-extended.full-qualification.v1",
                  status="PASS_THREE_COMPLETE_ORIGINAL_HALF_FAMILIES_ON_CLONE1888", stages=12,
                  families=list(a.FAMILIES), build=bound, sources=sources,
                  cases=sum(fixed[x]["cases"] for x in a.FAMILIES), calls=sum(fixed[x]["calls"] for x in a.FAMILIES),
                  result_elements=sum(fixed[x]["result_elements"] for x in a.FAMILIES),
                  parent_native_acceptance_inherited=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    q.save(args.output / "report.json", report)
    print(json.dumps({key:report[key] for key in ("status", "stages", "cases", "calls", "result_elements")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
