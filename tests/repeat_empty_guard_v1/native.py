#!/usr/bin/env python3
"""Compare boundary432 with real Torch records through the unchanged repeat native executor."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location("empty_guard_inputs", HERE / "cases.py")
cases = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cases)


def reference_rows(path):
    report_raw = (path / "report.json").read_bytes()
    raw = (path / "observations.jsonl.gz").read_bytes()
    report = json.loads(report_raw)
    samples = cases.cases()
    cases.need(cases.digest(samples) == cases.FROZEN_POPULATION_SHA256
               and report["status"] == "PASS_ACTUAL_TORCH_BOUNDARY_REFERENCE"
               and report["cases"] == len(samples) == 432 and report["torch_executed"] is True
               and report["population_sha256"] == cases.digest(samples)
               and report["observations_sha256"] == cases.sha(raw), "complete actual boundary reference")
    lock = json.loads((ROOT / "compatibility/pytorch-oracle-lock.json").read_bytes())["oracle"]
    cases.need(report["torch_version"] == lock["version"] == "2.15.0+cpu"
               and report["torch_git"] == lock["git_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
               "actual fixed CPU Torch build")
    for relative, digest in report["source_files"].items():
        cases.need(cases.sha((ROOT / relative).read_bytes()) == digest, "complete unchanged reference source")
    rows = [json.loads(line) for line in gzip.decompress(raw).decode().splitlines()]
    cases.need(len(rows) == len(samples), "one full real observation per original recipe")
    for sample, row in zip(samples, rows):
        cases.need(row["input"] == sample and row["input_sha256"] == cases.digest(sample)
                   and row["input_unchanged"] and row["torch_executed"] is True,
                   "entire actual input, metadata, and producer kind")
    cases.need(sum(row["status"] == "success" for row in rows) == report["successes"]
               and sum(row["status"] == "error" for row in rows) == report["errors"],
               "complete actual status census")
    return samples, rows, report, dict(report_sha256=cases.sha(report_raw), observations_sha256=cases.sha(raw))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-source-sha", required=True)
    parser.add_argument("--expected-native-sha", required=True)
    args = parser.parse_args()
    cases.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode, "isolated native verifier")
    original = cases.original("native.py", "empty_guard_original_native")
    original.s.pin_helpers()
    binary, build_report, refpath = args.binary.resolve(), args.build_report.resolve(), args.reference.resolve()
    bound = original.bind_build(build_report, binary)
    cases.need(bound["source_sha256"] == args.expected_source_sha
               and bound["native_sha256"] == args.expected_native_sha, "explicit complete source and ELF identities")
    samples, rows, reference, reference_pin = reference_rows(refpath)
    sources = original.producer_sources()
    sources.update({str(p.relative_to(ROOT)): cases.sha(p.read_bytes()) for p in HERE.glob("*.py")})
    wire = original.s.load("tests/differentiable_view_native_review/protocol.py", "empty_guard_wire")
    observer = original.s.load("tests/rankn_views/observer.py", "empty_guard_owner")
    storage = original.s.load("tests/rankn_views/owner_cas.py", "empty_guard_owner_cas")
    args.output.mkdir(parents=True, exist_ok=False)
    for relative, digest in sources.items():
        target = args.output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        raw = (ROOT / relative).read_bytes()
        cases.need(cases.sha(raw) == digest, "complete native producer snapshot")
        target.write_bytes(raw)
    original.s.save(args.output / "inputs.json", dict(build=bound, sources=sources,
        reference=reference_pin, population_sha256=cases.digest(samples)))
    cas = storage.Writer(args.output / "owner-cas")
    active, sessions, completed = None, [], 0
    try:
        with (args.output / "cases.jsonl").open("x") as stream:
            for number, (sample, row) in enumerate(zip(samples, rows)):
                if active is None:
                    active = original.s.Run(binary, args.output / f"batch-{len(sessions):04d}", cas, wire, observer)
                    active.call([], label="initialize")
                result = original.execute(active, sample, row, number)
                result["session"] = active.path.name
                stream.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
                stream.flush()
                completed += 1
                if completed % 16 == 0:
                    sessions.append(dict(active.finish(), name=active.path.name))
                    active = None
                    print(json.dumps(dict(stage="native-boundary", completed=completed)), flush=True)
            if active is not None:
                sessions.append(dict(active.finish(), name=active.path.name))
                active = None
        cases.need(original.bind_build(build_report, binary) == bound, "complete build unchanged")
        cases.need(reference_rows(refpath)[3] == reference_pin, "complete actual observations unchanged")
        cases.need(all(cases.sha((ROOT / p).read_bytes()) == h for p, h in sources.items()),
                   "all complete native producer inputs unchanged")
        report = dict(schema="heptatorch.repeat-empty-guard.native.v1",
            status="PASS_NATIVE_REPEAT_BOUNDARY_DIFFERENTIAL", cases=completed,
            successes=reference["successes"], errors=reference["errors"], coverage=cases.coverage(samples),
            population_sha256=cases.digest(samples), build=bound, reference=reference_pin,
            sources=sources, sessions=sessions, frames=sum(x["frames"] for x in sessions),
            owner_observations=sum(x["owner_observations"] for x in sessions), owner_cas=cas.report(),
            complete_failure_owner_rollbacks=reference["errors"],
            complete_tensor_observations=completed + 2 * reference["successes"],
            all_owners_reclaimed=True, original_execute_function_unchanged=True,
            original_2004_population_modified=False, actual_torch_comparison=True,
            reference_torch_version=reference["torch_version"], reference_torch_git=reference["torch_git"],
            native_executed=True, torch_executed_in_native_process=False,
            whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False)
        original.s.save(args.output / "report.json", report)
        print(json.dumps({k:v for k,v in report.items()
                          if k not in ("sources", "sessions", "owner_cas", "coverage")}, sort_keys=True))
    except BaseException:
        if active is not None:
            active.failure()
        original.s.save(args.output / "failure.json", dict(cases=completed, traceback=traceback.format_exc()))
        raise


if __name__ == "__main__":
    main()
