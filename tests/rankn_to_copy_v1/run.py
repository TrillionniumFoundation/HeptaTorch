#!/usr/bin/env python3
"""Execute actual native copy=True conversions against fixed actual Torch and complete Owner checks."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path
import time
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


fixtures = module(HERE / "cases.py", "to_copy_native_fixtures")
d = module(HERE / "native.py", "to_copy_native_predicates")
s = d.s
binder = module(HERE / "binding.py", "to_copy_build_binding")


def read_reference(directory):
    report = json.loads((directory / "report.json").read_bytes())
    raw = (directory / "observations.jsonl.gz").read_bytes()
    fixed = json.loads((HERE / "inputs-lock.json").read_bytes())
    recipes = fixtures.cases()
    s.need(report["status"] == "PASS_ACTUAL_PINNED_TORCH_REFERENCE"
           and report["torch_version"] == "2.15.0+cpu"
           and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
           and report["cpu_capability"] == "AVX2" and report["threads"] == report["interop_threads"] == 1,
           "actual pinned single-thread CPU reference")
    s.need(report["observations_sha256"] == s.sha(raw)
           and report["loaded_members_before"] == report["loaded_members_after"], "complete actual reference identity")
    pin = module(HERE.parent / "rankn_float_unary_v1/reference_identity.py", "to_copy_reference_pins")
    for name, (size, digest) in pin.MEMBERS.items():
        value = report["loaded_members_before"][name]
        s.need((value["bytes"], value["sha256"]) == (size, digest), "official loaded member " + name)
    for path, expected in report["source_files"].items():
        s.need(s.sha((ROOT / path).read_bytes()) == expected, "exact actual reference producer " + path)
    s.need(s.sha((HERE / "cases.py").read_bytes()) == fixed["cases_source_sha256"]
           and fixtures.digest(recipes) == fixed["cases_sha256"] == report["cases_sha256"], "fixed input matrix")
    rows = [json.loads(line) for line in gzip.decompress(raw).splitlines()]
    s.need(len(rows) == report["cases"] == fixed["cases"]
           and [row["input"] for row in rows] == recipes, "every fixed actual Torch observation")
    s.need(sum(row["status"] == "success" for row in rows) == report["successes"]
           and sum(row["status"] == "error" for row in rows) == report["errors"], "complete success/refusal population")
    process = json.loads((directory / "process.json").read_bytes())
    for name in ("stdout", "stderr"):
        data = (directory / ("process." + name)).read_bytes()
        s.need(len(data) == process[name + "_bytes"] and s.sha(data) == process[name + "_sha256"]
               and process[name + "_EOF"] is True, "complete actual reference stream " + name)
    s.need(process["exit_code"] == 0 and process["stderr_bytes"] == 0, "successful actual reference process")
    terminal = json.loads((directory / "process.stdout").read_bytes().splitlines()[-1])
    s.need(all(report[key] == value for key, value in terminal.items()), "reference terminal agrees with full report")
    return report, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--parent-sha256", default="dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d")
    args = parser.parse_args()
    s.need(__debug__, "assertions enabled")
    s.pin_helpers()
    bound = binder.bind(args.build_report, args.binary, args.source_sha256, args.parent_source, args.parent_sha256)
    reference, samples = read_reference(args.reference)
    controls = module(HERE / "controls.py", "to_copy_controls")
    args.output.mkdir(parents=True, exist_ok=False)
    paths = [HERE / name for name in ("run.py", "native.py", "controls.py", "binding.py", "cases.py", "inputs-lock.json", "reference.py", "collect_reference.py")]
    paths += [HERE.parent / "rankn_join" / name for name in ("run_recovered.py", "recovered_support.py", "cases.py")]
    paths += [HERE.parent / "rankn_i64_reduce/qualify.py", HERE.parent / "rankn_i64_reduce/cases.py"]
    paths += [ROOT / name for name in s.PINS]
    paths += [ROOT / "tests/rankn_join_promotion_v1/binding.py"]
    paths += [Path(path) for path in bound["source_admission"]["inputs"] if Path(path).is_relative_to(ROOT)]
    before = {str(path.relative_to(ROOT)): s.sha(path.read_bytes()) for path in paths}
    for path in paths:
        target = args.output / "producer" / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        raw = path.read_bytes()
        s.need(s.sha(raw) == before[str(path.relative_to(ROOT))], "unchanged complete producer snapshot")
        target.write_bytes(raw)
    report = dict(schema="heptatorch.rankn-to-copy.qualification.v1", status="RUNNING", build=bound,
                  reference_sha256=reference["observations_sha256"], cases_sha256=reference["cases_sha256"],
                  sources=before, native_executed=False, full_pytorch_rewrite_complete=False)
    observed, sessions, run, current = [], [], None, None
    started = time.monotonic()

    def finish():
        run.finish()
        sessions.append(dict(directory=run.path.name, frames=run.session.frames, exit_code=run.session.exit_code,
                             owners=len(run.owners), rollback_bytes=run.rollback_bytes, readonly_bytes=run.readonly_bytes))

    try:
        for index, sample in enumerate(samples):
            current = sample
            if index % 32 == 0:
                if run is not None:
                    finish()
                run = d.Run(d.wire, d.observe, args.binary, args.output / f"matrix-{index // 32:03d}")
            observed.append(d.execute(run, sample))
            if (index + 1) % 32 == 0:
                print(json.dumps(dict(stage="native-to-copy", completed=index + 1, total=len(samples))), flush=True)
        finish()
        current = None
        by_id = {row["input"]["id"]: row for row in samples}
        run = d.Run(d.wire, d.observe, args.binary, args.output / "controls")
        count = controls.protocol(run, d, fixtures)
        for name in ("rank64-d0-d0-m0", "rank64-d5-d0-m1", "rank64-d6-d2-m0", "rank64-d2-d4-m1", "scalar-d1-d1-m0", "channels-d4-d5-r5-m0"):
            controls.lifetime(run, d, by_id[name])
        finish()
        limited = SimpleNamespace(packet=d.wire.packet, parse=d.wire.parse, Payload=d.wire.Payload,
                                  reference=d.wire.reference,
                                  Session=lambda binary, directory: d.wire.Session(binary, directory=directory, address_limit=24 << 20))
        run = d.Run(limited, d.observe, args.binary, args.output / "resources")
        allocations = controls.resources(run, d, fixtures, by_id)
        finish()
        s.need(bound == binder.bind(args.build_report, args.binary, args.source_sha256, args.parent_source, args.parent_sha256)
               and before == {str(path.relative_to(ROOT)): s.sha(path.read_bytes()) for path in paths},
               "native image, build, all producers unchanged")
        s.need(len(observed) == reference["cases"], "complete fixed native matrix")
        report.update(status="PASS_NATIVE_TO_COPY", native_executed=True,
                      cases=len(observed), successes=reference["successes"], errors=reference["errors"],
                      controls=count, lifetime_cases=6, actual_allocation_failures=allocations,
                      recovery_cases=allocations, address_limit_bytes=24 << 20,
                      copied_elements=sum(row["elements"] for row in observed), all_ordered_dtype_pairs=36,
                      memory_formats=["preserve", "contiguous"], exhaustive_16bit_cases=24)
    except BaseException:
        if run is not None:
            try:
                run.owner("failed-attempt-complete-owner", True)
            finally:
                run.failure()
        if current is not None:
            (args.output / "failed-case.json").write_text(json.dumps(current, sort_keys=True, indent=2) + "\n")
        report.update(status="FAIL_NATIVE_TO_COPY", completed=len(observed), traceback=traceback.format_exc())
        raise
    finally:
        report.update(sessions=sessions, elapsed_seconds=time.monotonic() - started)
        (args.output / "cases.json").write_text(json.dumps(observed, sort_keys=True, indent=2) + "\n")
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "cases", "successes", "errors", "controls",
                                                 "lifetime_cases", "actual_allocation_failures")}), flush=True)


if __name__ == "__main__":
    main()
