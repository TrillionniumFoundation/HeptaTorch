#!/usr/bin/env python3
"""Check the active legacy wire against actual Torch, ownership and rollback."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


s = module(HERE.parent / "rankn_index_views/support.py", "legacy_f64_transport")
cases = module(HERE / "cases.py", "legacy_f64_cases")
binder = module(HERE / "binding.py", "legacy_f64_binding")


def read_reference(directory):
    report = json.loads((directory / "report.json").read_text())
    path = directory / "observations.jsonl.gz"
    fixed = json.loads((HERE / "inputs-lock.json").read_text())
    samples = cases.cases()
    s.need(report["schema"] == "heptatorch.f64-rounding-nan.reference.v1"
           and report["status"] == "PASS_ACTUAL_PINNED_TORCH_REFERENCE"
           and report["torch_version"] == "2.15.0+cpu"
           and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
           and report["cpu_capability"] == "AVX2"
           and report["threads"] == report["interop_threads"] == 1,
           "actual pinned single-thread AVX2 Torch")
    s.need(s.sha(path.read_bytes()) == report["observations_sha256"]
           and report["loaded_members_before"] == report["loaded_members_after"], "complete actual reference identity")
    s.need(s.sha((HERE / "cases.py").read_bytes()) == fixed["cases_source_sha256"]
           and cases.digest(samples) == fixed["cases_sha256"] == report["cases_sha256"], "entire fixed population")
    for relative, expected in {**fixed["inherited_sources"], **report["source_files"]}.items():
        s.need(s.sha((ROOT / relative).read_bytes()) == expected, "unchanged reference source: " + relative)
    with gzip.open(path, "rt") as stream:
        rows = [json.loads(line) for line in stream]
    refs = {row["id"]: row for row in rows}
    s.need(len(rows) == len(refs) == report["cases"] == fixed["cases"] == len(samples)
           and report["calls"] == fixed["actual_calls"] == len(samples) * 4,
           "all actual four-operation observations")
    for sample in samples:
        row = refs[sample["id"]]
        s.need(row["input_sha256"] == cases.digest(sample) and row["source"] == cases.snapshot(sample["input"])
               and row["calls"] == 4 and set(row["outputs"]) == set(map(str, cases.ACTIONS)),
               "fixed input with complete actual output set")
        for operation, name in cases.ACTIONS.items():
            s.need(row["outputs"][str(operation)]["operation"] == name, "actual Torch operation identity")
    return samples, refs, report


def execute(run, sample, reference, number):
    name, recipe = sample["id"], sample["input"]
    values = run.call([s.create(run.wire, recipe),
                       (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))],
                      label=name + "/create")
    source = values[0]["value"]
    current = run.observer.Memory(run.owner(name + "/created")["bytes"])
    source_tensor = s.observed_tensor(current, source, reference["source"], values[1], values[2],
                                      is_view=False, base_handle=0)
    current.population([source], [source])
    outputs = []
    for operation in cases.ACTIONS:
        values = run.call([(3, operation, source),
                           (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))],
                          label=name + f"/operation{operation}")
        handle = values[0]["value"]
        s.need(values[0]["payload"] == b"" and handle not in [source, *outputs], "fresh legacy unary handle")
        after = run.observer.Memory(run.owner(name + f"/computed{operation}")["bytes"])
        result = s.observed_tensor(after, handle, reference["outputs"][str(operation)]["snapshot"],
                                   values[1], values[2], is_view=False, base_handle=0)
        s.need(result["requires_grad"] is False
               and result["storage"] != source_tensor["storage"]
               and result["version_handle"] != source_tensor["version_handle"], "independent noAD output ownership")
        for live in [source, *outputs]:
            s.need(run.observer.source_witness(after, live) == run.observer.source_witness(current, live),
                   "every live input and previous output unchanged")
            old = after.tensor(live)
            s.need(result["storage"] != old["storage"] and result["version_handle"] != old["version_handle"],
                   "every output owns independent Storage and Version")
        outputs.append(handle)
        after.population([source, *outputs], [source, *outputs])
        current = after
    released = run.call([(147, 1, 5, source)], label=name + "/release-input")
    s.need(released[0]["value"] == 1 and released[0]["payload"] == b"", "source public handle released")
    run.observer.Memory(run.owner(name + "/input-released")["bytes"]).population(outputs, outputs)
    values = run.call([command for handle in outputs for command in ((147, 1, 2, handle), (147, 1, 3, handle))],
                      label=name + "/outputs-survive", readonly=True)
    after = run.observer.Memory(run.owner(name + "/surviving-owner")["bytes"])
    for index, (operation, handle) in enumerate(zip(cases.ACTIONS, outputs)):
        s.observed_tensor(after, handle, reference["outputs"][str(operation)]["snapshot"],
                          values[2 * index], values[2 * index + 1], is_view=False, base_handle=0)
    after.population(outputs, outputs)
    run.call([(3, 19, source)], label=name + "/stale-input", error=1)
    released = run.call([(147, 1, 5, handle) for handle in outputs], label=name + "/release-outputs")
    s.need(all(row["value"] == 1 and row["payload"] == b"" for row in released), "release every result")
    run.observer.Memory(run.owner(name + "/reclaimed")["bytes"]).population([], [])
    return dict(index=number, id=name, input_sha256=cases.digest(sample), operations=4,
                inputs_unchanged=True, outputs_survive_inputs=True, all_owners_reclaimed=True,
                full_physical_and_logical_torch_match=True, end_frame=run.session.frames, status="PASS")


def controls(run):
    source = run.call([s.create(run.wire, cases.cases()[0]["input"])], label="controls/create")[0]["value"]
    memory = run.observer.Memory(run.owner("controls/created")["bytes"])
    witness = run.observer.source_witness(memory, source)
    count = 0
    for operation in cases.ACTIONS:
        run.call([(3, operation, 0)], label=f"controls/invalid-handle{operation}", error=1)
        run.call([(3, operation, source), (65535,)], label=f"controls/late-unknown{operation}", error=4)
        run.call([(147, 1, 5, source), (3, operation, source)], label=f"controls/late-release{operation}", error=1)
        count += 3
    after = run.observer.Memory(run.owner("controls/after-refusals")["bytes"])
    s.need(run.observer.source_witness(after, source) == witness, "complete source witness after refusals")
    after.population([source], [source])
    run.call([(147, 1, 5, source)], label="controls/release")
    run.observer.Memory(run.owner("controls/reclaimed")["bytes"]).population([], [])
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-source-sha256", default=binder.SOURCE_SHA256)
    args = parser.parse_args()
    s.need(__debug__, "assertions enabled")
    s.pin_helpers()
    samples, refs, reference_report = read_reference(args.reference)
    bound = binder.bind(args.build_report, args.binary, args.expected_source_sha256)
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "legacy_f64_wire")
    observer = s.load("tests/rankn_views/observer.py", "legacy_f64_observer")
    storage = s.load("tests/rankn_views/owner_cas.py", "legacy_f64_owner_cas")
    args.output.mkdir(parents=True, exist_ok=False)
    names = set(s.PINS) | {"tests/rankn_index_views/support.py"}
    names |= {"tests/f64_rounding_nan_v1/" + name for name in ("cases.py", "reference.py", "binding.py", "run.py", "inputs-lock.json")}
    names |= set(json.loads((HERE / "inputs-lock.json").read_text())["inherited_sources"])
    sources = {name: s.sha((ROOT / name).read_bytes()) for name in sorted(names)}
    s.save(args.output / "inputs.json", dict(build=bound, sources=sources,
        reference_report_sha256=s.sha((args.reference / "report.json").read_bytes()),
        reference_observations_sha256=reference_report["observations_sha256"]))
    cas = storage.Writer(args.output / "owner-cas")
    active, sessions, records, started = None, [], [], time.monotonic()
    try:
        for index, sample in enumerate(samples):
            if active is None:
                active = s.Run(args.binary.resolve(), args.output / f"batch-{len(sessions):04d}", cas, wire, observer)
                active.call([], label="initialize")
            row = execute(active, sample, refs[sample["id"]], index)
            row["session"] = active.path.name
            records.append(row)
            if len(records) % 16 == 0:
                sessions.append(dict(active.finish(), name=active.path.name)); active = None
                print(json.dumps(dict(stage="native-legacy-f64", completed=len(records))), flush=True)
        if active is not None:
            sessions.append(dict(active.finish(), name=active.path.name)); active = None
        (args.output / "cases.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in records))
        active = s.Run(args.binary.resolve(), args.output / "controls", cas, wire, observer)
        active.call([], label="initialize")
        refusals = controls(active)
        sessions.append(dict(active.finish(), name=active.path.name)); active = None
        s.need(binder.bind(args.build_report, args.binary, args.expected_source_sha256) == bound, "entire build unchanged")
        s.need(sources == {name: s.sha((ROOT / name).read_bytes()) for name in sources}, "all test sources unchanged")
        report = dict(schema="heptatorch.f64-rounding-nan.native.v1", status="PASS_NATIVE_ACTUAL_TORCH_LEGACY_F64",
            cases=len(samples), calls=len(samples) * 4, operations=cases.ACTIONS,
            compared_elements=sum(row["source"]["numel"] * 4 for row in refs.values()),
            protocol_refusals=refusals, stale_input_rollbacks=len(samples),
            frames=sum(row["frames"] for row in sessions), owner_observations=sum(row["owner_observations"] for row in sessions),
            sessions=sessions, build=bound, owner_cas=cas.report(), native_executed=True,
            actual_torch_comparison=True, elapsed_seconds=time.monotonic() - started,
            default_runtime_changed=False, full_pytorch_rewrite_complete=False)
        s.save(args.output / "report.json", report)
        print(json.dumps({key: report[key] for key in ("status", "cases", "calls", "compared_elements", "frames", "protocol_refusals")}), flush=True)
    except BaseException:
        if active is not None:
            active.failure()
        s.save(args.output / "failure.json", dict(cases_completed=len(records), traceback=traceback.format_exc(), owner_cas=cas.report()))
        raise


if __name__ == "__main__":
    main()
