#!/usr/bin/env python3
"""Read every retained expansion request, response and Owner using the original predicates."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


native = module(HERE / "expand_native.py", "retained_expand_complete_recorded_predicates")
transport = module(HERE / "replay.py", "retained_expand_original_raw_transport")
s = native.s


def main():
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "unoptimized pure reader Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    root = args.native.resolve(strict=True)
    report_bytes = (root / "report.json").read_bytes()
    report = json.loads(report_bytes)
    build = native.triangle.bind(args.runtime.resolve(strict=True),
                                 args.build_report.resolve(strict=True))
    planned, reference = native.rows(args.reference)
    s.need(report["schema"] == "heptatorch.int32-retained-expand.native.v1"
           and report["status"] == "PASS_COMPLETE_EXPAND3997_AND_MIXED_TRUE_VIEW_LIFECYCLES"
           and report["native_executed"] is True
           and report["actual_Torch_reference_compared"] is True
           and report["build"] == build and report["reference"] == reference
           and report["cases"] == len(planned) == 3997
           and report["actual_reference_cases"] == 3836
           and report["mathematical_cases"] == 161,
           "complete same-image expansion and actual-reference population")
    required = {path.relative_to(native.ROOT).as_posix()
                for path in native.triangle.producer_paths()}
    s.need(set(report["sources"]) == required, "exact entire original and current producer census")
    for relative, digest in report["sources"].items():
        archived = (root / "producer" / relative).read_bytes()
        s.need(s.sha(archived) == digest
               and (native.ROOT / relative).read_bytes() == archived,
               ("complete producer remains unchanged", relative))
    results = transport.json_lines(root / "cases.jsonl")
    s.need(len(results) == len(planned), "complete original result population")
    sessions = report["sessions"]
    expected = [f"batch-{index:04d}" for index in range((len(planned) + 31) // 32)] + ["controls"]
    s.need([row["directory"] for row in sessions] == expected and len(sessions) == 126,
           "complete actual batching including original and mixed controls")
    replayed, completed = [], []
    cursor = 0
    for session in sessions[:-1]:
        run = transport.Replay(root / session["directory"], build)
        count = min(32, len(planned) - cursor)
        for _ in range(count):
            result = s.execute(run, planned[cursor])
            result["session"] = session["directory"]
            s.need(result == results[cursor],
                   "entire original expansion numerical, physical and lifetime predicates replay")
            completed.append(result)
            cursor += 1
        replayed.append(run.finish(session))
    control = transport.Replay(root / "controls", build)
    controls = native.mixed_controls(control)
    s.need(controls == report["controls"],
           "all unchanged protocol controls and every mixed true-view lifecycle replay")
    replayed.append(control.finish(sessions[-1]))
    s.need(cursor == len(planned)
           and sum(row["outcome"] == "success" for row in completed) == report["successes"] == 3772
           and sum(row["outcome"] == "error" for row in completed) == report["argument_refusals"] == 225,
           "all original and added successful and refused inputs consumed")
    for key in ("frames", "owner_observations", "rollback_frames"):
        s.need(sum(row[key] for row in replayed) == report[key],
               "complete actual and replayed physical observation counts: " + key)
    inventory = []
    for path in sorted(root.rglob("*")):
        s.need(not path.is_symlink(), "no evidence symlink redirection")
        if path.is_file():
            raw = path.read_bytes()
            inventory.append(dict(path=path.relative_to(root).as_posix(),
                                  bytes=len(raw), sha256=s.sha(raw)))
    s.need((root / "report.json").read_bytes() == report_bytes
           and native.triangle.bind(args.runtime.resolve(strict=True),
                                    args.build_report.resolve(strict=True)) == build
           and native.read_reference(args.reference)[1] == reference,
           "complete report, current image and actual reference unchanged during pure readback")
    s.need(all(s.sha((native.ROOT / path).read_bytes()) == digest
               for path, digest in report["sources"].items()),
           "all original and current producers unchanged after replay")
    args.output.mkdir(parents=True, exist_ok=False)
    inventory_raw = (json.dumps(inventory, sort_keys=True, separators=(",", ":")) + "\n").encode()
    (args.output / "input-inventory.json").write_bytes(inventory_raw)
    result = dict(schema="heptatorch.int32-retained-expand.pure-replay.v1",
        status="PASS_COMPLETE_EXPAND3997_TRUE_VIEW_RAW_REPLAY",
        original_report_sha256=s.sha(report_bytes), build=build, reference=reference,
        population_sha256=reference["population_sha256"], cases=len(completed),
        successes=report["successes"], argument_refusals=report["argument_refusals"],
        controls=controls, frames=report["frames"],
        owner_observations=report["owner_observations"],
        rollback_frames=report["rollback_frames"], sessions=replayed,
        complete_owner_bytes_read=sum(row["complete_owner_bytes_read"] for row in replayed),
        complete_files_read=len(inventory), input_inventory_sha256=s.sha(inventory_raw),
        actual_native_execution_in_this_reader=False, torch_execution_in_this_reader=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    native.dump(args.output / "report.json", result)
    print(json.dumps({key: result[key] for key in ("status", "cases", "successes",
        "argument_refusals", "frames", "owner_observations", "rollback_frames",
        "complete_owner_bytes_read", "complete_files_read")}, sort_keys=True))


if __name__ == "__main__":
    main()
