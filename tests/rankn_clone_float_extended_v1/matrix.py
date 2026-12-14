#!/usr/bin/env python3
"""Serialize all 17 complete first-phase original stages and retain exact processes."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("extended_matrix_adapter", HERE / "adapters.py")
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
q = a.q
FAMILIES = ("unary", "comparison", "classification", "copysign")
CONTROLS = ("core-controls", "comparison-controls", "classification-controls", "copysign-controls")


def plan(args):
    rows = []
    for family in FAMILIES + CONTROLS:
        base = "unary" if family == "core-controls" else family.removesuffix("-controls")
        for mode in ("native", "replay", *(("compare",) if family == "unary" else ())):
            output = args.output / family if mode == "native" else args.output / (family + "-" + mode + ".json")
            command = [sys.executable, "-I", "-S", "-B", str(HERE / "run.py"), "--family", family,
                       "--mode", mode, "--build-report", str(args.build_report), "--reference", str(args.reference_root / base),
                       "--output", str(output)]
            command += ["--binary", str(args.build_report.parent / "heptatorch")] if mode == "native" else ["--execution", str(args.output / family)]
            if mode == "compare":
                command += ["--wheel", str(args.wheel)]
            rows.append(dict(name=family + "-" + mode, family=family, mode=mode, command=command, output=str(output)))
    q.need(len(rows) == 17, "all first-phase matrices, controls, physical replays and actual reference join")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("native", "verify", "all"))
    for name in ("build-report", "reference-root", "wheel", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    q.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "source-only assertions")
    args.build_report = args.build_report.resolve(strict=True)
    args.reference_root = args.reference_root.resolve(strict=True)
    args.wheel = args.wheel.resolve(strict=True)
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    fixed = q.frozen()
    sources = a.inventory()
    bound = q.bind(args.build_report, args.build_report.parent / "heptatorch")
    steps = plan(args)
    plan_path = args.output / "plan.json"
    if plan_path.exists():
        q.need(q.document(q.read(plan_path)) == steps, "same complete original stage plan")
    else:
        q.save(plan_path, steps)
    supervisor = q.original(q.PROCESS, "extended_actual_stage_supervisor")
    selected = [row for row in steps if args.phase == "all" or (row["mode"] == "native") == (args.phase == "native")]
    for row in selected:
        directory = args.output / "stages" / row["name"]
        directory.mkdir(parents=True, exist_ok=False)
        process = supervisor.execute(row["command"], directory, 1800, cwd=q.ROOT)
        q.save(directory / "process.json", process)
        q.need(process["exit_code"] == 0 and process["stdout_EOF"] and process["stderr_EOF"]
               and process["stderr_bytes"] == 0 and process["forced_cleanup"] is False,
               "complete unchanged original stage passed: " + row["name"])
        print(json.dumps(dict(stage=row["name"], exit_code=process["exit_code"])), flush=True)
    if all((args.output / "stages" / row["name"] / "process.json").exists() for row in steps):
        for row in steps:
            process = q.document(q.read(args.output / "stages" / row["name"] / "process.json"))
            q.need(process["argv"] == row["command"] and process["exit_code"] == 0 and process["stdout_EOF"]
                   and process["stderr_EOF"] and not process["forced_cleanup"] and process["stderr_bytes"] == 0,
                   "all 17 original stage processes completed")
            for stream in ("stdout", "stderr"):
                path = args.output / "stages" / row["name"] / ("runner." + stream)
                q.need(q.record(path) == dict(bytes=process[stream + "_bytes"], sha256=process[stream + "_sha256"]), "all original stage streams")
        q.need(q.frozen() == fixed and a.inventory() == sources
               and q.bind(args.build_report, args.build_report.parent / "heptatorch") == bound,
               "unchanged complete image and complete original/successor source inventory")
        report = dict(schema="heptatorch.clone-float-extended.first-phase.v1", status="PASS_FOUR_COMPLETE_ORIGINAL_FAMILIES_ON_CLONE1888",
            stages=17, families=list(FAMILIES), build=bound, sources=sources,
            recipes=sum(fixed["families"][name]["cases"] for name in FAMILIES),
            calls=sum(fixed["families"][name]["calls"] for name in FAMILIES),
            remaining_half_families_pending=True, parent_native_acceptance_inherited=False,
            runtime_qualified=False, full_pytorch_rewrite_complete=False)
        q.save(args.output / "report.json", report)
        print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
