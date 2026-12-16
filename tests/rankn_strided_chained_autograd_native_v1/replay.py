#!/usr/bin/env python3
"""Replay complete chained graph frames and physical Owners without running HIA."""
import argparse
import ast
import gzip
import hashlib
import json
from pathlib import Path
import struct
import sys


HERE = Path(__file__).resolve().parent
import importlib.util
spec = importlib.util.spec_from_file_location("chain60016_native_predicates", HERE / "native.py")
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)
s = native.s
ORIGINAL = HERE.parent / "rankn_triangle_autograd_v1/replay.py"
ORIGINAL_SHA256 = "8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945"
raw = ORIGINAL.read_bytes()
s.need(hashlib.sha256(raw).hexdigest() == ORIGINAL_SHA256, "complete unchanged original transport and CAS reader")
source = raw.decode()
definitions = {node.name: ast.get_source_segment(source, node) for node in ast.parse(source).body
               if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in ("Replay", "inventory", "json_lines")}
s.need(set(definitions) == {"Replay", "inventory", "json_lines"}, "three complete original reader definitions")
cas = native.load(HERE.parent / "rankn_views/owner_cas.py", "chain60016_cas_reader")
scope = dict(native=native, s=s, cas=cas, struct=struct, json=json, Path=Path)
exec(compile("\n\n".join(definitions.values()) + "\n", str(HERE / "unchanged-raw-reader.py"), "exec"), scope)
Replay, inventory, json_lines = (scope[name] for name in ("Replay", "inventory", "json_lines"))
s.need(ORIGINAL.read_bytes() == raw, "original transport predicates remain unchanged through import")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source-sha256", default=native.SOURCE)
    parser.add_argument("--native-sha256", required=True)
    args = parser.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "pure reader runs with -I -S -B and assertions enabled")
    root = args.native.resolve(strict=True)
    original_files = inventory(root)
    report = json.loads((root / "report.json").read_bytes())
    full = report["full_population_executed"]
    expected_status = "PASS_NATIVE_ACTUAL_CHAINED_STRIDED_AUTOGRAD1032" if full else \
                      "PASS_SELECTED_NATIVE_ACTUAL_CHAINED_STRIDED_AUTOGRAD"
    s.need(report["schema"] == "heptatorch.rankn-strided-chained-autograd.native.v1"
           and report["status"] == expected_status and report["native_executed"] is True
           and report["actual_torch_differential"] is True and report["chained_view_backward"] is True
           and report["actual_torch_executed_this_run"] is False,
           "exact original native chained graph execution scope")
    binary, build_path = args.runtime.resolve(strict=True), args.build_report.resolve(strict=True)
    build = native.bind(binary, build_path, args.source_sha256, args.native_sha256)
    s.need(build == report["build"] == report["post_execution_build"], "every complete original paired source/product still matches")
    recipes = native.cases.cases()
    observations, reference = native.reader.read(args.reference.resolve(strict=True), recipes)
    s.need(len(recipes) == report["original_population_cases"] == 1032
           and native.cases.digest(recipes) == report["population_sha256"] == native.POPULATION
           and reference == report["reference"], "entire original fixed population and actual reference")
    selected = native.selection(recipes, report["selected_case_ids"])
    s.need(full is (selected == list(range(len(recipes)))), "partial diagnostic selection never claims complete execution")
    expected_counts = dict(cases=len(selected), view_constructions=sum(len(recipes[i]["views"]) for i in selected),
        backward_success=4 * len(selected), gradient_clear=len(selected),
        prefix_rollbacks=sum(len(recipes[i]["views"]) + 5 for i in selected),
        stale_refusals=sum(len(recipes[i]["views"]) + 5 for i in selected), actual_mismatches=0)
    s.need(report["counts"] == expected_counts, "original counts recomputed independently from fixed selected recipes")
    required = {path.relative_to(native.ROOT).as_posix() for path in native.producer_paths()}
    s.need(set(report["sources"]) == required and report["observer_derivation"] == native.observer.DERIVATION,
           "entire native producer census and complete physical-decoder inverse")
    for relative, expected in report["sources"].items():
        path = root / "producer" / relative
        s.need(native.reader.identity(path) == expected and path.read_bytes() == (native.ROOT / relative).read_bytes(),
               "complete captured original source is unchanged: " + relative)
    s.need(native.reader.identity(root / "cases.jsonl.gz") == report["complete_cases"], "whole original numerical case stream")
    names = ["lifetime"] + [f"batch-{i:04d}" for i in range((len(selected) + native.BATCH - 1) // native.BATCH)]
    s.need([row["directory"] for row in report["sessions"]] == names, "exact original native session order")
    for session in report["sessions"]:
        s.need(session["exit_code"] == 0 and session["stdout_EOF"] is True and session["stderr_EOF"] is True,
               "each original native process completed with both EOFs")
    run = Replay(root / "lifetime", build)
    controls = [native.lifetime(run, recipes[i], observations[i])
                for i in native.selection(recipes, native.LIFETIME_CASES)]
    s.need(controls == report["lifetime_controls"], "every retained-ancestor control replays identically")
    sessions = [run.finish(report["sessions"][0])]
    cursor = 0
    with gzip.open(root / "cases.jsonl.gz", "rb") as records:
        for session in report["sessions"][1:]:
            run = Replay(root / session["directory"], build)
            for _ in range(min(native.BATCH, len(selected) - cursor)):
                line = records.readline()
                s.need(bool(line) and line.endswith(b"\n"), "complete original result row")
                i = selected[cursor]
                result = native.execute(run, recipes[i], observations[i])
                result["session"] = session["directory"]
                s.need(result == json.loads(line), "every original numerical, geometry, identity and full-Owner observation replays")
                cursor += 1
            sessions.append(run.finish(session))
            print(json.dumps(dict(completed=cursor, planned=len(selected))), flush=True)
        s.need(records.read() == b"", "entire gzip stream and footer consumed without extra rows")
    s.need(cursor == len(selected), "complete selected population replayed")
    for field in ("frames", "owner_observations", "rollback_frames"):
        s.need(sum(value[field] for value in sessions) == report[field], "all original " + field)
    s.need(native.bind(binary, build_path, args.source_sha256, args.native_sha256) == build,
           "all original paired build identities remain unchanged after replay")
    s.need(native.reader.read(args.reference, recipes)[1] == reference, "all actual reference bytes remain unchanged")
    s.need(inventory(root) == original_files, "entire raw evidence inventory is unchanged")
    result = dict(schema="heptatorch.rankn-strided-chained-autograd.replay.v1",
        status="PASS_COMPLETE_CHAINED_STRIDED_AUTOGRAD1032_RAW_REPLAY" if full else
               "PASS_SELECTED_CHAINED_STRIDED_AUTOGRAD_RAW_REPLAY",
        counts=expected_counts, full_population_executed=full, selected_case_ids=report["selected_case_ids"],
        build=build, reference=reference, original_report=native.reader.identity(root / "report.json"),
        complete_original_files=len(original_files), complete_original_bytes=sum(v["bytes"] for v in original_files.values()),
        complete_owner_bytes_read=sum(v["complete_owner_bytes_read"] for v in sessions),
        sessions=sessions, frames=report["frames"], owner_observations=report["owner_observations"],
        rollback_frames=report["rollback_frames"], raw_reader_source_sha256=ORIGINAL_SHA256,
        original_raw_reader_definitions_unchanged=True, native_executed_by_reader=False,
        torch_executed_by_reader=False, original_evidence_modified=False, full_pytorch_rewrite_complete=False)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "counts", "complete_original_files", "complete_owner_bytes_read")}))


if __name__ == "__main__":
    main()
