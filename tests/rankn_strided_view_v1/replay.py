#!/usr/bin/env python3
"""Read every original true-view frame and complete Owner without native execution."""
import argparse
import json
from pathlib import Path
import sys
import importlib.util

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("strided_frozen_native_predicates", HERE / "native.py")
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)
s = native.s
ORIGINAL = HERE.parent / "rankn_triangle_autograd_v1/replay.py"
transport = native.load(ORIGINAL, "strided_complete_original_transport",
    "8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945")
transport.native = native
transport.s = s
Replay, inventory, json_lines = transport.Replay, transport.inventory, transport.json_lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "run unoptimized Python -I -S -B")
    root = args.native.resolve(strict=True)
    originals = inventory(root)
    report = json.loads((root / "report.json").read_bytes())
    s.need(report["schema"] == "heptatorch.rankn-strided-view.native.v1"
           and report["status"] == "PASS_NATIVE_STRIDED_CONSTRUCTION216_AND_LIFETIME"
           and report["native_executed"] is True
           and report["actual_torch_construction_comparison"] is True
           and report["actual_torch_executed_this_run"] is False
           and report["triangular_write_executed"] is False,
           "exact original actual-construction and native-lifetime scope")
    binary, build_path = args.runtime.resolve(strict=True), args.build_report.resolve(strict=True)
    build = native.bind(binary, build_path)
    s.need(build == report["build"] == report["post_execution_build"], "entire original builds and source unchanged")
    all_rows, recipes = native.population()
    observed, reference = native.reader.read(args.reference, all_rows)
    by_id = {row["id"]: row for row in observed}
    s.need(reference == report["reference"] and len(recipes) == report["cases"] == 216
           and report["full_actual_reference_population"] == len(all_rows) == 6660
           and report["population_sha256"] == native.cases.digest(recipes) == native.POPULATION,
           "entire original reference and all 216 predeclared construction recipes")
    paths = {path.relative_to(native.ROOT).as_posix() for path in native.producer_paths()}
    s.need(set(report["sources"]) == paths, "exact full producer file census")
    for name, digest in report["sources"].items():
        raw = (root / "producer" / name).read_bytes()
        s.need(s.sha(raw) == digest and raw == (native.ROOT / name).read_bytes(),
               "every whole original producer source remains unchanged")
    outcomes = json_lines(root / "cases.jsonl")
    s.need(len(outcomes) == 216, "all complete original construction observations")
    names = [f"batch-{index:04d}" for index in range(9)] + ["controls"]
    s.need([row["directory"] for row in report["sessions"]] == names, "exact original session population")
    cursor, sessions = 0, []
    for session in report["sessions"][:-1]:
        run = Replay(root / session["directory"], build)
        for _ in range(native.BATCH):
            row = recipes[cursor]
            actual = native.execute(run, row, by_id[row["id"]])
            actual["session"] = session["directory"]
            s.need(actual == outcomes[cursor], "every complete actual construction and lifetime result replays exactly")
            cursor += 1
        sessions.append(run.finish(session))
        print(native.cases.canonical(dict(completed=cursor, planned=216)), flush=True)
    run = Replay(root / "controls", build)
    s.need(native.controls(run) == report["controls"], "all original header, geometry, AD and lifetime controls")
    sessions.append(run.finish(report["sessions"][-1]))
    s.need(cursor == 216, "complete original construction denominator")
    for key in ("frames", "owner_observations", "rollback_frames"):
        s.need(sum(row[key] for row in sessions) == report[key], "all original " + key)
    s.need(native.bind(binary, build_path) == build, "complete source and builds unchanged after replay")
    s.need(native.reader.read(args.reference, all_rows)[1] == reference, "all reference bytes remain unchanged")
    s.need(inventory(root) == originals, "all original file names and bytes remain unchanged")
    result = dict(schema="heptatorch.rankn-strided-view.replay.v1",
        status="PASS_COMPLETE_STRIDED_CONSTRUCTION216_RAW_READBACK", cases=cursor,
        build=build, reference=reference, controls=report["controls"],
        complete_original_files=len(originals), complete_original_bytes=sum(row["bytes"] for row in originals.values()),
        original_inventory=originals, sessions=sessions,
        complete_owner_bytes_read=sum(row["complete_owner_bytes_read"] for row in sessions),
        frames=sum(row["frames"] for row in sessions),
        owner_observations=sum(row["owner_observations"] for row in sessions),
        rollback_frames=sum(row["rollback_frames"] for row in sessions),
        original_report=native.reader.identity(root / "report.json"),
        actual_torch_construction_comparison=True, native_executed_by_reader=False,
        torch_executed_by_reader=False, original_evidence_modified=False,
        triangular_write_executed=False, full_pytorch_rewrite_complete=False)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(native.cases.canonical({key: result[key] for key in
        ("status", "cases", "complete_original_files", "complete_owner_bytes_read", "frames", "owner_observations")}))


if __name__ == "__main__":
    main()
