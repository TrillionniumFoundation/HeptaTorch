#!/usr/bin/env python3
"""Run the complete minmax population against actual Torch and native HIA."""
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
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


native = module(HERE / "native.py", "minmax_full_native")
binder = module(HERE / "binding.py", "minmax_full_binding")
control = module(HERE / "controls.py", "minmax_full_controls")
s, cases = native.s, native.cases


def read_reference(directory):
    report = json.loads((directory / "report.json").read_bytes())
    path = directory / "observations.jsonl.gz"
    fixed = json.loads((HERE / "inputs-lock.json").read_bytes())
    samples = cases.cases()
    s.need(report["schema"] == "heptatorch.rankn-minmax.reference.v1"
           and report["status"] == "PASS_ACTUAL_PINNED_TORCH_REFERENCE"
           and report["torch_version"] == "2.15.0+cpu"
           and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
           and report["cpu_capability"] == "AVX2" and report["threads"] == report["interop_threads"] == 1,
           "actual fixed single-thread AVX2 Torch reference")
    s.need(s.sha(path.read_bytes()) == report["observations_sha256"]
           and report["loaded_members_before"] == report["loaded_members_after"], "complete actual reference identity")
    pin = module(HERE.parent / "rankn_float_unary_v1/reference_identity.py", "minmax_loaded_member_pins")
    for name, (size, digest) in pin.MEMBERS.items():
        member = report["loaded_members_before"][name]
        s.need((member["bytes"], member["sha256"]) == (size, digest), "official loaded reference member: " + name)
    process = json.loads((directory / "process.json").read_bytes())
    for name in ("stdout", "stderr"):
        raw = (directory / ("process." + name)).read_bytes()
        s.need(len(raw) == process[name + "_bytes"] and s.sha(raw) == process[name + "_sha256"]
               and process[name + "_EOF"] is True, "whole reference process stream: " + name)
    s.need(process["exit_code"] == 0 and process["stderr_bytes"] == 0 and not process["timed_out"]
           and process["collector_sha256"] == s.sha((HERE / "collect_reference.py").read_bytes()),
           "successful actual reference process and exact collector")
    s.need(process["argv"][1:] == ["-I", "-B", str(HERE / "reference.py"), "--output", str(directory.absolute())]
           and Path(process["argv"][0]).resolve() == Path(report["interpreter"]),
           "actual isolated collector invocation and interpreter")
    terminal = json.loads((directory / "process.stdout").read_bytes().splitlines()[-1])
    s.need(all(report[key] == value for key, value in terminal.items()), "reference report matches original process terminal")
    s.need(fixed["schema"] == "heptatorch.rankn-minmax.input-lock.v1"
           and s.sha((HERE / "cases.py").read_bytes()) == fixed["cases_source_sha256"]
           and cases.digest(samples) == fixed["cases_sha256"] == report["cases_sha256"], "entire fixed ordered population")
    expected_sources = set(fixed["inherited_sources"]) | {"tests/rankn_minmax_v1/" + name
        for name in ("cases.py", "reference.py", "collect_reference.py", "inputs-lock.json")}
    s.need(set(report["source_files"]) == expected_sources, "complete actual reference producer census")
    for relative, expected in {**fixed["inherited_sources"], **report["source_files"]}.items():
        s.need(s.sha((ROOT / relative).read_bytes()) == expected
               == s.sha((directory / "producer" / relative).read_bytes()),
               "unchanged complete captured actual reference source: " + relative)
    with gzip.open(path, "rt") as stream:
        rows = [json.loads(line) for line in stream]
    refs = {row["id"]: row for row in rows}
    s.need(len(rows) == len(refs) == len(samples) == report["cases"] == fixed["cases"]
           and [row["id"] for row in rows] == [sample["id"] for sample in samples]
           and report["calls"] == fixed["calls"] == 2058 and len(samples) == 1029
           and report["success_calls"] == fixed["success_calls"] == 2048
           and report["error_calls"] == fixed["error_calls"] == 10,
           "complete unique ordered actual case and call populations")
    for sample, row in zip(samples, rows):
        s.need(row["input_sha256"] == cases.digest(sample) and row["calls"] == len(sample["actions"])
               and [entry["action"] for entry in row["results"]] == sample["actions"], "every fixed actual query in order")
        s.need(row["inputs_unchanged"] is row["outputs_survive_inputs"] is True
               and row["same_input"] is bool(sample.get("same_input"))
               and len(row["sources"]) == len(row["source_identities"]) == 2,
               "actual binary sources and lifetime observations")
        s.need(all(not identity["requires_grad"] and identity["grad_fn"] is None for identity in row["source_identities"]),
               "explicit fixed noAD input domain")
        for entry in row["results"]:
            s.need(entry["operation"] == cases.ACTIONS[entry["action"]]
                   and entry["status"] in ("success", "error"), "actual minimum/maximum result status")
            s.need((entry["status"] == "error") is (sample["group"] == "broadcast-refusals"),
                   "every fixed valid input succeeds and every incompatible shape is refused")
            if entry["status"] == "success":
                s.need(entry["native_status"] == 0 and entry["snapshot"]["dtype"] == row["common_dtype"]
                       and entry["snapshot"]["version"] == 0 and not entry["snapshot"]["is_view"]
                       and not entry["identity"]["requires_grad"] and entry["identity"]["grad_fn"] is None,
                       "actual promoted independent nondifferentiable output")
            else:
                s.need(entry["exception_type"] == "RuntimeError" and entry["native_status"] == 2
                       and sample["group"] == "broadcast-refusals", "actual unsupported broadcast shape")
    return samples, refs, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "parent-source", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-source-sha256", default=binder.SOURCE_SHA256)
    args = parser.parse_args()
    s.need(__debug__, "assertions enabled")
    s.pin_helpers()
    samples, refs, ref_report = read_reference(args.reference)
    bound = binder.bind(args.build_report, args.binary, args.expected_source_sha256, args.parent_source)
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "minmax_native_wire")
    observer = s.load("tests/rankn_views/observer.py", "minmax_native_owner")
    storage = s.load("tests/rankn_views/owner_cas.py", "minmax_native_cas")
    args.output.mkdir(parents=True, exist_ok=False)
    names = set(s.PINS) | {"tests/rankn_index_views/support.py"}
    names |= {"tests/rankn_minmax_v1/" + name for name in (
        "cases.py", "reference.py", "collect_reference.py", "binding.py", "native.py", "controls.py", "run.py", "inputs-lock.json")}
    names |= set(json.loads((HERE / "inputs-lock.json").read_bytes())["inherited_sources"])
    names |= {str(path.relative_to(ROOT)) for path in binder.source_paths()}
    sources = {name: s.sha((ROOT / name).read_bytes()) for name in sorted(names)}
    for name, expected in sources.items():
        raw = (ROOT / name).read_bytes()
        s.need(s.sha(raw) == expected, "complete stable native producer")
        target = args.output / "producer" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    s.save(args.output / "inputs.json", dict(build=bound, sources=sources,
        reference_report_sha256=s.sha((args.reference / "report.json").read_bytes()),
        reference_observations_sha256=ref_report["observations_sha256"]))
    cas = storage.Writer(args.output / "owner-cas")
    active, sessions, records, started = None, [], [], time.monotonic()
    try:
        for index, sample in enumerate(samples):
            if active is None:
                active = s.Run(args.binary.resolve(), args.output / f"batch-{len(sessions):04d}", cas, wire, observer)
                active.call([], label="initialize")
            row = native.execute(active, sample, refs[sample["id"]], index)
            row["session"] = active.path.name
            records.append(row)
            if len(records) % 16 == 0:
                sessions.append(dict(active.finish(), name=active.path.name)); active = None
                print(json.dumps(dict(stage="native-minmax", completed=len(records))), flush=True)
        if active is not None:
            sessions.append(dict(active.finish(), name=active.path.name)); active = None
        (args.output / "cases.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in records))
        controlled = next(sample for sample in samples if sample["id"] == "promotion-d0-d4-scalar00")
        active = s.Run(args.binary.resolve(), args.output / "controls", cas, wire, observer)
        active.call([], label="initialize")
        controls = control.controls(active, controlled, refs[controlled["id"]])
        sessions.append(dict(active.finish(), name=active.path.name)); active = None
        resource_session, resources = control.resources(args.binary.resolve(), args.output / "resources", cas, wire, observer,
                                                         controlled, refs[controlled["id"]])
        sessions.append(resource_session)
        s.need(binder.bind(args.build_report, args.binary, args.expected_source_sha256, args.parent_source) == bound,
               "complete actual native build unchanged")
        s.need(sources == {name: s.sha((ROOT / name).read_bytes()) for name in sources}, "all producer sources unchanged")
        s.need(sum(row["calls"] for row in records) == ref_report["calls"]
               and sum(row["error_calls"] for row in records) == ref_report["error_calls"], "every actual reference call executed")
        report = dict(schema="heptatorch.rankn-minmax.native.v1", status="PASS_NATIVE_ACTUAL_TORCH_MINMAX",
            cases=len(records), calls=sum(row["calls"] for row in records),
            success_calls=sum(row["success_calls"] for row in records), error_calls=sum(row["error_calls"] for row in records),
            compared_elements=sum(row["compared_elements"] for row in records),
            retained_views=sum(row["retained_views"] for row in records), same_input_cases=sum(row["same_input"] for row in records),
            converted_operands=sum(row["converted_operands"] for row in records), all_temporary_owners_reclaimed=True,
            **controls, stale_input_rollbacks=len(records)+len(resources["recoveries"]),
            allocation_refusals=len(resources["failures"]), resource_failures=resources["failures"],
            smaller_recovery_calls=resources["smaller_recovery_calls"], identical_request_recovery=False,
            frames=sum(row["frames"] for row in sessions), owner_observations=sum(row["owner_observations"] for row in sessions),
            sessions=sessions, build=bound, owner_cas=cas.report(), native_executed=True, actual_torch_comparison=True,
            elapsed_seconds=time.monotonic()-started, default_runtime_changed=False, full_pytorch_rewrite_complete=False)
        s.save(args.output / "report.json", report)
        print(json.dumps({key: report[key] for key in ("status", "cases", "calls", "success_calls", "error_calls", "frames", "allocation_refusals")}), flush=True)
    except BaseException:
        if active is not None:
            active.failure()
        s.save(args.output / "failure.json", dict(cases_completed=len(records), traceback=traceback.format_exc(), owner_cas=cas.report()))
        raise


if __name__ == "__main__":
    main()
