#!/usr/bin/env python3
"""Run the actual HIA copysign image and check all physical Torch snapshots."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path
import time
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


s = module(HERE.parent / "rankn_index_views/support.py", "copysign_native_transport")
fixtures = module(HERE / "cases.py", "copysign_fixed_inputs")


def reference_rows(path):
    report = json.loads((path / "report.json").read_text())
    raw = (path / "observations.jsonl.gz").read_bytes()
    samples = fixtures.cases()
    s.need(report["status"] == "PASS_PINNED_TORCH_COPYSIGN" and report["cases"] == len(samples)
           and report["population_sha256"] == fixtures.digest(samples)
           and report["observations"]["sha256"] == s.sha(raw), "complete reference population and bytes")
    rows = [json.loads(line) for line in gzip.decompress(raw).decode().splitlines()]
    s.need(len(rows) == len(samples), "one complete reference record per fixed case")
    for sample, reference in zip(samples, rows):
        s.need(reference["input"] == sample and reference["input_sha256"] == fixtures.digest(sample),
               "complete exact reference input recipe")
        s.need(set(reference["outputs"]) == {str(a) for a in fixtures.ACTIONS}, "the complete copysign references")
        for action in fixtures.ACTIONS:
            s.need(all(reference["outputs"][str(action)][key] == value
                       for key, value in sample["expected"][str(action)].items()),
                   "independent raw-bit copysign oracle agrees with literal Torch bytes")
    identity = module(HERE.parent / "rankn_f64_binary_v1/reference_identity.py", "copysign_reference_pins")
    s.need(report["schema"] == "heptatorch.rankn-float-copysign.reference.v1"
           and report["torch_version"] == identity.TORCH_VERSION and report["torch_git"] == identity.TORCH_GIT
           and report["cpu_capability"] == "AVX2" and report["threads"] == report["interop_threads"] == 1,
           "exact fixed CPU Torch and execution settings")
    s.need((report["wheel"]["wheel"]["bytes"], report["wheel"]["wheel"]["sha256"])
           == (identity.WHEEL_BYTES, identity.WHEEL_SHA), "fixed original complete Torch wheel")
    for name, (size, digest) in identity.MEMBERS.items():
        s.need(report["wheel"]["members"][name] == dict(bytes=size, sha256=digest)
               and all(report["package"][name][key] == value for key, value in (("bytes", size), ("sha256", digest))),
               "whole loaded reference member matches official pinned wheel")
    expected_sources = {str(path.relative_to(REPO)) for path in (HERE / "reference.py", HERE / "cases.py", fixtures.BASE_PATH,
        HERE.parent / "rankn_f64_binary_v1/reference_identity.py", HERE.parent / "rankn_f64_binary_v1/reference.py")}
    s.need(set(report["sources"]) == expected_sources, "entire reference source inventory")
    for path, original in report["sources"].items():
        source = (REPO / path).read_bytes()
        s.need(original["sha256"] == s.sha(source) and original["bytes"] == len(source), "unchanged original reference source")
    s.need(report["calls"] == len(samples) and report["element_results"] == sum(
        value["numel"] for sample in samples for value in sample["expected"].values()), "complete reference output census")
    return samples, rows, report


def execute(run, sample, reference, number):
    label = sample["id"]
    commands = [s.create(run.wire, sample["left"])]
    if not sample["same_handle"]:
        commands.append(s.create(run.wire, sample["right"]))
    for slot in (1, 1 if sample["same_handle"] else 2):
        commands += [(147, 1, 2, run.wire.reference(slot)), (147, 1, 3, run.wire.reference(slot))]
    records = run.call(commands, label=label + "/create")
    left, right = records[0]["value"], records[0 if sample["same_handle"] else 1]["value"]
    inputs = list(dict.fromkeys((left, right)))
    memory = run.observer.Memory(run.owner(label + "/created")["bytes"])
    memory.population(inputs, inputs)
    for index, handle in enumerate((left, right)):
        s.observed_tensor(memory, handle, reference["inputs"][index], records[-4 + 2 * index], records[-3 + 2 * index],
                          is_view=False, base_handle=0)
    witnesses = {h: run.observer.source_witness(memory, h) for h in inputs}
    storages = {memory.tensor(h)["storage"] for h in inputs}
    versions = {memory.tensor(h)["version_handle"] for h in inputs}
    outputs, snapshots = [], {}
    for action in fixtures.ACTIONS:
        records = run.call([(fixtures.OPCODES[sample["dtype"]], 1, action, left, right, 0, 0, 0),
                            (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))],
                           label=label + "/copysign-" + str(action))
        handle = records[0]["value"]
        s.need(records[0]["payload"] == b"" and handle not in inputs + outputs, "fresh copysign Tensor handle")
        after = run.observer.Memory(run.owner(label + "/computed-" + str(action))["bytes"])
        expected = reference["outputs"][str(action)]
        actual = s.observed_tensor(after, handle, expected, records[1], records[2], is_view=False, base_handle=0)
        s.need(actual["dtype"] == sample["dtype"] and actual["width"] == fixtures.base.DTYPES[sample["dtype"]][0] and actual["offset"] == actual["version"] == 0
               and actual["storage_bytes"] == actual["numel"] * actual["width"] and not actual["requires_grad"],
               "fresh same-dtype storage, zero offset and no autograd state")
        s.need(actual["storage"] not in storages and actual["version_handle"] not in versions,
               "independent output Storage and Version")
        for old in inputs + outputs:
            s.need(run.observer.source_witness(after, old) == run.observer.source_witness(memory, old),
                   "all complete live input and previous output regions unchanged")
        storages.add(actual["storage"])
        versions.add(actual["version_handle"])
        outputs.append(handle)
        snapshots[str(action)] = {key: actual[key] for key in ("shape", "strides", "numel", "physical_hex", "logical_hex")}
        after.population(inputs + outputs, inputs + outputs)
        memory = after
    s.need(all(run.observer.source_witness(memory, handle) == witnesses[handle] for handle in inputs),
           "both entire input witnesses unchanged after the complete copysigns")
    run.call([(147, 1, 5, handle) for handle in inputs], label=label + "/release-inputs")
    memory = run.observer.Memory(run.owner(label + "/inputs-released")["bytes"])
    memory.population(outputs, outputs)
    records = run.call([command for handle in outputs for command in ((147, 1, 2, handle), (147, 1, 3, handle))],
                       label=label + "/outputs-survive")
    after = run.observer.Memory(run.owner(label + "/surviving-outputs")["bytes"])
    s.need(after.raw == memory.raw, "complete Owner bytes unchanged by successful public queries")
    for index, (action, handle) in enumerate(zip(fixtures.ACTIONS, outputs)):
        s.observed_tensor(after, handle, reference["outputs"][str(action)], records[2 * index], records[2 * index + 1],
                          is_view=False, base_handle=0)
    run.call([(147, 1, 5, handle) for handle in outputs], label=label + "/release-outputs")
    final = run.observer.Memory(run.owner(label + "/reclaimed")["bytes"])
    final.population([], [])
    return dict(index=number, id=label, input_sha256=fixtures.digest(sample), inputs=inputs, outputs=outputs,
                observations=snapshots, copysign_calls=1, inputs_unchanged=True, outputs_survive_inputs=True,
                all_owners_reclaimed=True, end_frame=run.session.frames, status="PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    s.need(__debug__, "assertions enabled")
    s.pin_helpers()
    binder = module(HERE / "check_build.py", "copysign_actual_cold_build")
    bound = binder.bind_build(args.build_report.resolve(), args.binary.resolve())
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "copysign_wire")
    observer = s.load("tests/rankn_views/observer.py", "copysign_physical_owner")
    storage = s.load("tests/rankn_views/owner_cas.py", "copysign_whole_owner_store")
    samples, references, reference = reference_rows(args.reference.resolve())
    s.need(args.limit is None or 1 <= args.limit <= len(samples), "valid optional finite smoke limit")
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {}
    inventory = set(s.PINS) | {"tests/rankn_index_views/support.py", "tests/rankn_shape_views/native_replay.py"}
    inventory |= {str(path.relative_to(REPO)) for path in HERE.glob("*.py")}
    inventory |= {str(fixtures.BASE_PATH.relative_to(REPO)), "tests/rankn_f64_binary_v1/reference_identity.py",
                  "tests/rankn_f64_binary_v1/reference.py", "tests/rankn_f64_binary_v1/native_replay.py",
                  "tests/rankn_f64_division_v1/controls_replay.py"}
    for relative in sorted(inventory):
        raw = (REPO / relative).read_bytes()
        target = args.output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        sources[relative] = s.sha(raw)
    s.save(args.output / "inputs.json", dict(build=bound, reference_path=str(args.reference.resolve()),
        reference_sha256=s.sha((args.reference / "observations.jsonl.gz").read_bytes()), sources=sources,
        population_sha256=fixtures.digest(samples), batch_cases=16, limit=args.limit))
    cas = storage.Writer(args.output / "owner-cas")
    active, completed, sessions = None, 0, []
    started = time.monotonic()
    try:
        with (args.output / "cases.jsonl").open("x") as stream:
            for number, (sample, reference_row) in enumerate(zip(samples, references)):
                if args.limit is not None and completed >= args.limit:
                    break
                if active is None:
                    active = s.Run(args.binary.resolve(), args.output / f"batch-{len(sessions):04d}", cas, wire, observer)
                    active.call([], label="initialize")
                result = execute(active, sample, reference_row, number)
                result["session"] = active.path.name
                stream.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
                stream.flush()
                completed += 1
                if completed % 16 == 0:
                    sessions.append(dict(active.finish(), name=active.path.name))
                    active = None
                    print(json.dumps(dict(stage="native-float-copysign", cases=completed)), flush=True)
            if active is not None:
                sessions.append(dict(active.finish(), name=active.path.name))
                active = None
        s.need(completed == (len(samples) if args.limit is None else args.limit), "every selected original case")
        frames, owners = sum(x["frames"] for x in sessions), sum(x["owner_observations"] for x in sessions)
        s.need(frames == 5 * completed + len(sessions) and owners == 5 * completed, "entire frame and Owner census")
        s.need(binder.bind_build(args.build_report.resolve(), args.binary.resolve()) == bound, "complete unchanged cold build")
        s.need(all(s.sha((REPO / path).read_bytes()) == digest for path, digest in sources.items()), "producer unchanged")
        report = dict(schema="heptatorch.rankn-float-copysign.native.v1",
            status="PASS_NATIVE_FLOAT_COPYSIGN" if args.limit is None else "PASS_NATIVE_FLOAT_COPYSIGN_SMOKE",
            cases=completed, calls=completed, frames=frames, owner_observations=owners, sessions=sessions,
            build=bound, owner_cas=cas.report(), complete_fixed_population=args.limit is None,
            actual_torch_comparison=True, native_executed=True, torch_executed=False,
            full_pytorch_rewrite_complete=False, elapsed_seconds=time.monotonic() - started)
        s.save(args.output / "report.json", report)
        print(json.dumps({key: report[key] for key in ("status", "cases", "calls", "frames", "owner_observations")}), flush=True)
    except BaseException:
        if active is not None:
            active.failure()
        s.save(args.output / "failure.json", dict(cases_completed=completed, traceback=traceback.format_exc(), owner_cas=cas.report()))
        raise


if __name__ == "__main__":
    main()
