#!/usr/bin/env python3
"""Fully read original rank-N AD frames/Owners; execute neither HIA nor Torch."""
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
spec = importlib.util.spec_from_file_location("strided60015_frozen_native_predicates", HERE / "native.py")
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)
s = native.s
ORIGINAL = HERE.parent / "rankn_triangle_autograd_v1/replay.py"
ORIGINAL_SHA = "8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945"
original = ORIGINAL.read_bytes()
s.need(hashlib.sha256(original).hexdigest() == ORIGINAL_SHA, "whole frozen raw transport/Owner reader")
text = original.decode()
selected = {}
for node in ast.parse(text).body:
    if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in ("Replay", "inventory", "json_lines"):
        selected[node.name] = ast.get_source_segment(text, node)
s.need(set(selected) == {"Replay", "inventory", "json_lines"}, "all three complete unchanged original raw-reader definitions")
cas = native.load(HERE.parent / "rankn_views/owner_cas.py", "strided60015_complete_owner_cas")
scope = dict(native=native, s=s, cas=cas, struct=struct, json=json, Path=Path)
exec(compile("\n\n".join(selected.values()) + "\n", str(HERE / "unchanged-transport-definitions.py"), "exec"), scope)
Replay, inventory, json_lines = (scope[name] for name in ("Replay", "inventory", "json_lines"))
TRANSPORT_DERIVATION = dict(original=native.reader.identity(ORIGINAL),
    unchanged_definitions={name: dict(bytes=len(body.encode()), sha256=s.sha(body.encode())) for name, body in selected.items()},
    complete_original_definitions_unchanged=True)
s.need(ORIGINAL.read_bytes() == original, "complete original reader unchanged during loading")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("source-sha256", "native-sha256"):
        parser.add_argument("--" + name, required=True)
    options = parser.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "pure reader runs Python -I -S -B with assertions enabled")
    root = options.native.resolve(strict=True)
    reader_sources = {str(path.resolve()): native.reader.identity(path) for path in
        (Path(__file__), ORIGINAL, HERE.parent / "rankn_views/owner_cas.py")}
    originals = inventory(root)
    report = json.loads((root / "report.json").read_bytes())
    s.need(report["schema"] == "heptatorch.rankn-strided-autograd.native.v1"
           and report["status"] == "PASS_NATIVE_ACTUAL_STRIDED_AUTOGRAD2088"
           and report["native_executed"] is True and report["actual_torch_differential"] is True
           and report["actual_torch_executed_this_run"] is False
           and report["direct_contiguous_leaf_only"] is True and report["chained_view_backward"] is False,
           "entire original native actual differential and exact bounded graph scope")
    binary, build_path = options.runtime.resolve(strict=True), options.build_report.resolve(strict=True)
    build = native.bind(binary, build_path, options.source_sha256, options.native_sha256)
    s.need(build == report["build"] == report["post_execution_build"], "complete source and both original cold builds unchanged")
    recipes = native.cases.cases()
    observed, reference = native.reader.read(options.reference.resolve(strict=True), recipes)
    s.need(len(recipes) == len(observed) == 2088 and native.cases.digest(recipes) == native.POPULATION == report["population_sha256"]
           and reference == report["reference"], "all complete original actual references and the original population")
    s.need(report["counts"] == dict(cases=2088, forward_success=2088, backward_success=8352,
        gradient_clear=2088, prefix_rollbacks=12528, stale_refusals=10440, actual_mismatches=0),
        "complete fixed population and report counters before any raw replay")
    required = {path.relative_to(native.ROOT).as_posix() for path in native.producer_paths()}
    s.need(set(report["sources"]) == required, "exact complete declared producer source census")
    for name, expected in report["sources"].items():
        path = root / "producer" / name
        s.need(native.reader.identity(path) == expected and path.read_bytes() == (native.ROOT / name).read_bytes(),
               "every complete original native producer source remains byte-identical")
    # protocol.py itself checks this full digest before importing the actual
    # own-child transport. Re-read that pinned transitive dependency explicitly.
    client = native.ROOT / "tests/differentiable_view_native_review/owner_client.py"
    client_identity = native.reader.identity(client)
    s.need(client_identity["sha256"] == "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
           "complete original imported own-child transport matches its producer's literal digest assertion")
    s.need(native.reader.identity(root / "cases.jsonl.gz") == report["complete_cases"], "entire original compressed case stream identity")
    names = ["controls"] + [f"batch-{index:04d}" for index in range((2088 + native.BATCH - 1) // native.BATCH)]
    s.need([row["directory"] for row in report["sessions"]] == names, "complete original process order and population")
    for session in report["sessions"]:
        s.need(session["exit_code"] == 0 and session["stdout_EOF"] is True and session["stderr_EOF"] is True,
               "every original session actually reached successful terminal stdout and stderr EOF")
    run = Replay(root / "controls", build)
    controls = native.controls(run)
    s.need(controls == report["controls"], "all original header, scope, gradient and retained-root controls replay identically")
    sessions = [run.finish(report["sessions"][0])]
    counts = dict(cases=0, forward_success=0, backward_success=0, gradient_clear=0,
                  prefix_rollbacks=0, stale_refusals=0, actual_mismatches=0)
    cursor = 0
    with gzip.open(root / "cases.jsonl.gz", "rb") as records:
        for session in report["sessions"][1:]:
            run = Replay(root / session["directory"], build)
            count = min(native.BATCH, len(recipes) - cursor)
            for _ in range(count):
                line = records.readline()
                s.need(bool(line) and line.endswith(b"\n"), "complete original numerical case row")
                saved = json.loads(line)
                value = native.execute(run, recipes[cursor], observed[cursor])
                value["session"] = session["directory"]
                s.need(value == saved, "every original full Owner graph, numerical and identity observation replays exactly")
                s.need(value["status"] == "PASS_NATIVE_ACTUAL_DIRECT_LEAF_STRIDED_AUTOGRAD"
                       and len(value["backward"]) == value["backward_calls"] == 4
                       and value["clear_calls"] == 1 and value["complete_prefix_rollbacks"] == 6
                       and value["stale_refusals"] == 5 and value["actual_differences"] == []
                       and value["all_owners_reclaimed"] is True,
                       "original per-case statuses and every denominator")
                counts["cases"] += 1; counts["forward_success"] += 1
                counts["backward_success"] += value["backward_calls"]
                counts["gradient_clear"] += value["clear_calls"]
                counts["prefix_rollbacks"] += value["complete_prefix_rollbacks"]
                counts["stale_refusals"] += value["stale_refusals"]
                counts["actual_mismatches"] += len(value["actual_differences"])
                cursor += 1
            sessions.append(run.finish(session))
            print(json.dumps(dict(completed=cursor, planned=2088)), flush=True)
        s.need(records.read() == b"", "no trailing case rows and complete gzip footer consumed")
    s.need(cursor == 2088 and counts == report["counts"] == dict(cases=2088, forward_success=2088,
        backward_success=8352, gradient_clear=2088, prefix_rollbacks=12528, stale_refusals=10440, actual_mismatches=0),
        "all seven report counters independently reconstructed from unchanged original cases")
    for field in ("frames", "owner_observations", "rollback_frames"):
        s.need(sum(value[field] for value in sessions) == report[field], "all original " + field)
    s.need(native.bind(binary, build_path, options.source_sha256, options.native_sha256) == build,
           "all complete source and product identities unchanged after full replay")
    s.need(native.reader.read(options.reference, recipes)[1] == reference, "all original actual reference files unchanged")
    s.need(native.reader.identity(client) == client_identity and inventory(root) == originals,
           "complete original evidence census and the pinned transport remain byte-identical")
    s.need(all(native.reader.identity(path) == expected for path, expected in reader_sources.items()),
           "all complete pure reader source inputs remain unchanged")
    result = dict(schema="heptatorch.rankn-strided-autograd.replay.v1",
        status="PASS_COMPLETE_STRIDED_AUTOGRAD2088_RAW_READBACK", counts=counts,
        population_sha256=native.POPULATION, build=build, reference=reference, controls=controls,
        original_inventory=originals, original_report=native.reader.identity(root / "report.json"),
        complete_original_files=len(originals), complete_original_bytes=sum(v["bytes"] for v in originals.values()),
        sessions=sessions, complete_owner_bytes_read=sum(v["complete_owner_bytes_read"] for v in sessions),
        frames=sum(v["frames"] for v in sessions), owner_observations=sum(v["owner_observations"] for v in sessions),
        rollback_frames=sum(v["rollback_frames"] for v in sessions), transport_derivation=TRANSPORT_DERIVATION,
        pinned_transitive_owner_transport=client_identity, reader_sources=reader_sources, native_executed_by_reader=False,
        torch_executed_by_reader=False, original_evidence_modified=False, full_pytorch_rewrite_complete=False)
    options.output.mkdir(parents=True, exist_ok=False)
    (options.output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "counts", "complete_original_files",
        "complete_owner_bytes_read", "frames", "owner_observations", "rollback_frames")}))


if __name__ == "__main__":
    main()
