#!/usr/bin/env python3
"""Reconstruct every native comparison from retained wire and physical bytes."""
import argparse
import json
from pathlib import Path
import importlib.util

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def verify(execution, build_report, reference=None):
    native = module(HERE / "native.py", "comparison_replay_case_checker")
    s = native.s
    report = json.loads((execution / "report.json").read_text())
    inputs = json.loads((execution / "inputs.json").read_text())
    s.need(report["schema"] == "heptatorch.rankn-half-compare.native.v1"
           and report["native_executed"] is True and report["torch_executed"] is False
           and report["actual_torch_comparison"] is True and report["full_pytorch_rewrite_complete"] is False,
           "exact finite original execution claims")
    for relative, digest in inputs["sources"].items():
        s.need(s.sha((execution / "producer" / relative).read_bytes()) == digest
               == s.sha((native.REPO / relative).read_bytes()), "complete original checker source: " + relative)
    binder = module(HERE / "check_build.py", "comparison_replay_build_reader")
    bound = binder.bind_build(build_report, build_report.parent / "heptatorch")
    s.need(inputs["build"] == report["build"], "single selected original cold build")
    for key, value in bound.items():
        if key != "report_path":
            s.need(value == inputs["build"][key], "same complete original native build")
    reference = Path(reference or inputs["reference_path"])
    s.need(s.sha((reference / "observations.jsonl.gz").read_bytes()) == inputs["reference_sha256"], "entire original Torch observations")
    samples, references, _ = native.reference_rows(reference)
    s.need(inputs["population_sha256"] == native.fixtures.digest(samples) and inputs["batch_cases"] == 16,
           "whole fixed comparison population")
    wire = module(HERE.parent / "rankn_shape_views/native_replay.py", "comparison_independent_wire_reader")
    observer = module(HERE.parent / "rankn_views/observer.py", "comparison_retained_physical_decoder")
    storage = module(HERE.parent / "rankn_views/owner_cas.py", "comparison_retained_store")
    adapter = module(HERE.parent / "rankn_f64_binary_v1/native_replay.py", "comparison_retained_run")
    cas = storage.Reader(execution / "owner-cas")
    saved = [json.loads(line) for line in (execution / "cases.jsonl").read_text().splitlines()]
    completed = count = frames = owners = cumulative = 0
    session = None
    for number, (sample, expected) in enumerate(zip(samples, references)):
        if inputs["limit"] is not None and completed >= inputs["limit"]:
            break
        if session is None:
            session = wire.Session(execution / f"batch-{count:04d}", bound, cas, observer, report["sessions"][count])
            session.call([], "initialize")
        value = native.execute(adapter.RetainedRun(session, wire, observer), sample, expected, number)
        value["session"] = session.path.name
        s.need(completed < len(saved) and value == saved[completed], "entire recorded case reconstructed independently from wire")
        completed += 1
        if completed % 16 == 0:
            session.finish()
            frames += session.at
            owners += session.owner_at
            cumulative += sum(row["length"] for row in session.owners)
            count += 1
            session = None
    if session is not None:
        session.finish()
        frames += session.at
        owners += session.owner_at
        cumulative += sum(row["length"] for row in session.owners)
        count += 1
    complete = inputs["limit"] is None
    s.need(completed == (len(samples) if complete else inputs["limit"]) == len(saved) == report["cases"], "complete selected case population")
    s.need(count == len(report["sessions"]) and frames == report["frames"] == 10 * completed + count
           and owners == report["owner_observations"] == 10 * completed and report["calls"] == 6 * completed,
           "all complete native process, frame and Owner counts")
    s.need(report["bool_results"] == sum(value["numel"] for sample in samples[:completed] for value in sample["expected"].values())
           and report["coverage"] == (native.fixtures.coverage(samples) if complete else None),
           "selected executed value census and explicitly complete-or-limited encoding coverage")
    s.need(report["complete_fixed_population"] is complete and report["status"] ==
           ("PASS_NATIVE_HALF_COMPARISONS" if complete else "PASS_NATIVE_HALF_COMPARISONS_SMOKE"), "complete or selected original scope")
    s.need({p.stem for p in (execution / "owner-cas/owners").iterdir()} == cas.used_owners
           and {p.stem for p in (execution / "owner-cas/blocks").iterdir()} == cas.used_blocks, "every retained complete Owner block consumed")
    s.need(report["owner_cas"]["actual_observations"] == owners
           and report["owner_cas"]["cumulative_raw_bytes"] == cumulative, "entire physical evidence census")
    return dict(status="PASS_HALF_COMPARISONS_PHYSICAL_REPLAY", cases=completed, calls=6 * completed,
        bool_results=report["bool_results"], coverage=report["coverage"],
        frames=frames, owner_observations=owners, native_children=count,
        all_original_frames_and_owners_consumed=True, independent_wire_decoder=True,
        semantic_checker_shared_with_native_controller=True, second_independent_numerical_oracle=False,
        actual_torch_observations_compared=True, source_sha256=bound["source_sha256"],
        native_sha256=bound["native_sha256"], native_executed=False, torch_executed=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("execution", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    assert __debug__
    result = verify(args.execution.resolve(), args.build_report.resolve(), args.reference.resolve() if args.reference else None)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
