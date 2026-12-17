#!/usr/bin/env python3
"""Read every original owned-training frame and complete Owner; execute no HIA."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def load(path, name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


native = load(HERE / "native.py", "triangle_owned_complete_native_predicates")
s = native.s
original = HERE.parent / "rankn_triangle_autograd_v1/replay.py"
s.need(s.sha(original.read_bytes()) ==
       "8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945",
       "entire frozen original framed transport and full-Owner pure reader")
transport = load(original, "triangle_owned_original_transport_reader")
# Keep one protocol Payload class. All inherited transport/Owner methods are
# byte-for-byte the original methods; their explicit predicate dependency is
# this new training gate and its independent physical decoder.
transport.native = native
transport.s = s
Replay = transport.Replay
inventory = transport.inventory
json_lines = transport.json_lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "runtime", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--reference", type=Path)
    mode.add_argument("--capture-only", action="store_true")
    args = parser.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "use unoptimized Python -I -S -B")
    root = args.native.resolve(strict=True)
    originals = inventory(root)
    report = json.loads((root / "report.json").read_bytes())
    status = "PASS_NATIVE_TRIANGLE_OWNED_TRAINING_CAPTURE_ONLY" if args.capture_only else \
             "PASS_NATIVE_TRIANGLE_OWNED_TRAINING_ACTUAL_DIFFERENTIAL"
    s.need(report["schema"] == "heptatorch.triangle-owned-training.native.v1"
           and report["status"] == status and report["native_executed"] is True
           and report["actual_torch_tensor_state_comparison"] is (not args.capture_only)
           and report["native_mode0_python_none_return_qualified"] is False
           and report["gradient_injected_by_test"] is False,
           "complete original native mode and exact bounded tensor/state qualification")
    binary = args.runtime.resolve(strict=True)
    build_report = args.build_report.resolve(strict=True)
    build = native.bind(binary, build_report)
    s.need(build == report["build"] == report["post_execution_build"],
           "same exact common source, both cold builds and all complete original products")
    recipes = native.cases.cases()
    observations, reference = (None, None) if args.capture_only else native.reader.read(args.reference, recipes)
    s.need(reference == report["reference"] and report["cases"] == report["planned_cases"] == len(recipes) == 48
           and native.cases.digest(recipes) == report["population_sha256"],
           "same complete frozen48 and exact actual reference")
    paths = {path.relative_to(native.ROOT).as_posix() for path in native.producer_paths()}
    s.need(set(report["sources"]) == paths, "entire original producer census")
    for relative, digest in report["sources"].items():
        raw = (root / "producer" / relative).read_bytes()
        s.need(s.sha(raw) == digest and raw == (native.ROOT / relative).read_bytes(),
               "all original producer bytes remain identical")
    results = json_lines(root / "cases.jsonl")
    s.need(len(results) == 48, "every original complete native trajectory is retained")
    s.need([row["directory"] for row in report["sessions"]] ==
           [f"batch-{index:04d}" for index in range(6)],
           "all exact original bounded native sessions")
    replayed, outcomes = [], []
    cursor = 0
    for session in report["sessions"]:
        run = Replay(root / session["directory"], build)
        for _ in range(8):
            outcome = native.execute(run, recipes[cursor], None if observations is None else observations[cursor])
            outcome["session"] = session["directory"]
            s.need(outcome == results[cursor],
                   "every genuine gradient, optimizer state, raw Owner and numerical observation replays exactly")
            outcomes.append(outcome)
            cursor += 1
        replayed.append(run.finish(session))
        print(native.reader.canonical(dict(completed=cursor, planned=48)), flush=True)
    counts = native.summed(outcomes)
    s.need(cursor == 48 and counts == report["counts"], "all actual original training counters recomputed")
    for key in ("frames", "owner_observations", "rollback_frames"):
        s.need(sum(item[key] for item in replayed) == report[key], "all complete original " + key)
    s.need(report["rollback_frames"] == 480, "every original whole-Owner refusal was consumed")
    s.need(native.bind(binary, build_report) == build, "all complete cold-build records unchanged after replay")
    if observations is not None:
        s.need(native.reader.read(args.reference, recipes)[1] == reference,
               "all actual reference bytes unchanged after replay")
    s.need(inventory(root) == originals,
           "all complete original files, exact census and contents unchanged during pure reading")
    result = dict(schema="heptatorch.triangle-owned-training.replay.v1",
        status="PASS_COMPLETE_TRIANGLE_OWNED_TRAINING_CAPTURE_READBACK" if args.capture_only else
               "PASS_COMPLETE_TRIANGLE_OWNED_TRAINING_ACTUAL_DIFFERENTIAL_READBACK",
        cases=cursor, counts=counts, build=build, reference=reference,
        complete_owner_bytes_read=sum(item["complete_owner_bytes_read"] for item in replayed),
        frames=sum(item["frames"] for item in replayed),
        owner_observations=sum(item["owner_observations"] for item in replayed),
        rollback_frames=sum(item["rollback_frames"] for item in replayed),
        complete_original_files=len(originals), complete_original_bytes=sum(v["bytes"] for v in originals.values()),
        original_inventory=originals, sessions=replayed,
        original_report=native.reader.identity(root / "report.json"),
        actual_torch_tensor_state_comparison=not args.capture_only,
        native_mode0_python_none_return_qualified=False, gradient_injected_by_test=False,
        native_executed_by_reader=False, torch_executed_by_reader=False,
        original_evidence_modified=False, full_pytorch_rewrite_complete=False)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(native.reader.canonical({key: result[key] for key in
          ("status", "cases", "counts", "complete_original_files", "complete_owner_bytes_read")}))


if __name__ == "__main__":
    main()
