#!/usr/bin/env python3
"""Actual Torch differential, native lifetime, rollback and allocation checks."""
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


cases = module(HERE / "cases.py", "rounding_cases")
binder = module(HERE / "binding.py", "rounding_binding")
original = module(HERE.parent / "rankn_float_unary_v1/native.py", "original_unary_predicates")
s = original.s
# The original numerical/Owner/lifetime executor receives six fixed actions and
# actual Torch expected bytes. Its complete function body is left unchanged.
original.fixtures = SimpleNamespace(ACTIONS=cases.ACTIONS, DTYPES=cases.DTYPES,
                                   digest=cases.digest, snapshot=cases.snapshot)


def read_reference(directory):
    report = json.loads((directory / "report.json").read_text())
    path = directory / "observations.jsonl.gz"
    s.need(report["status"] == "PASS_ACTUAL_PINNED_TORCH_REFERENCE"
           and report["torch_version"] == "2.15.0+cpu"
           and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
           and report["cpu_capability"] == "AVX2" and report["threads"] == report["interop_threads"] == 1,
           "actual pinned single-thread AVX2 reference")
    s.need(s.sha(path.read_bytes()) == report["observations_sha256"]
           and report["loaded_members_before"] == report["loaded_members_after"], "complete reference identity")
    lock = json.loads((HERE / "inputs-lock.json").read_text())
    populations = cases.cases(), cases.retained_views()
    s.need(s.sha((HERE / "cases.py").read_bytes()) == lock["cases_source_sha256"]
           and report["cases_sha256"] == lock["cases_sha256"] == cases.digest(populations[0])
           and report["retained_views_sha256"] == lock["retained_views_sha256"] == cases.digest(populations[1]),
           "whole fixed inputs")
    with gzip.open(path, "rt") as stream:
        rows = [json.loads(line) for line in stream]
    refs = {row["id"]: row for row in rows}
    s.need(len(rows) == len(refs) == 334 and report["calls"] == 2004, "complete actual reference population")
    for sample in [*populations[0], *populations[1]]:
        row = refs[sample["id"]]
        s.need(row["input_sha256"] == cases.digest(sample) and row["calls"] == 6
               and set(row["outputs"]) == set(map(str, cases.ACTIONS)), "fixed input and six actual outputs")
        for action, operation in cases.ACTIONS.items():
            s.need(row["outputs"][str(action)]["operation"] == operation, "actual Torch operation")
    return populations, refs, report


def operation(dtype, action, source):
    return (cases.DTYPES[dtype][2], 1, action, source, 0, 0, 0, 0)


def execute(run, sample, reference, number):
    expected = {action: row["snapshot"] for action, row in reference["outputs"].items()}
    result = original.execute(run, dict(sample, expected=expected), number)
    s.need(result["outputs"] == expected, "all eleven native fields and every byte equal actual Torch")
    # Original executor reports its historical action count as a literal. This
    # record reports the actual six iterations selected by this new fixture.
    result.update(operations=6, input_sha256=cases.digest(sample))
    run.call([operation(sample["input"]["dtype"], 4, result["inputs"][0])], label=sample["id"] + "/stale", error=1)
    result["end_frame"] = run.session.frames
    return result


def retained(run, sample, reference):
    recipe, name = sample["input"], sample["id"]
    root = run.call([s.create(run.wire, recipe)], label=name + "/create")[0]["value"]
    values = run.call([(159, 1, 1, root, *sample["transpose"], 0, 0),
                       (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))], label=name + "/view")
    source = values[0]["value"]
    run.call([(147, 1, 5, root)], label=name + "/release-public-root")
    memory = run.observer.Memory(run.owner(name + "/retained-root")["bytes"])
    memory.population([root, source], [source])
    tensor = s.observed_tensor(memory, source, reference["source"], values[1], values[2], is_view=True, base_handle=root)
    witness = run.observer.source_witness(memory, source)
    outputs = []
    for action in cases.ACTIONS:
        rows = run.call([operation(recipe["dtype"], action, source),
                         (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))], label=name + f"/action{action}")
        handle = rows[0]["value"]
        after = run.observer.Memory(run.owner(name + f"/computed{action}")["bytes"])
        actual = s.observed_tensor(after, handle, reference["outputs"][str(action)]["snapshot"], rows[1], rows[2], is_view=False, base_handle=0)
        s.need(actual["storage"] != tensor["storage"] and actual["version_handle"] != tensor["version_handle"], "view/output independent ownership")
        s.need(run.observer.source_witness(after, source) == witness, "retained view unchanged")
        outputs.append(handle)
        after.population([root, source, *outputs], [source, *outputs])
    rows = run.call([(147, 1, 5, source), *[command for handle in outputs for command in ((147, 1, 2, handle), (147, 1, 3, handle))]], label=name + "/release-last-view")
    after = run.observer.Memory(run.owner(name + "/outputs-survive")["bytes"])
    after.population(outputs, outputs)
    for index, (action, handle) in enumerate(zip(cases.ACTIONS, outputs)):
        s.observed_tensor(after, handle, reference["outputs"][str(action)]["snapshot"], *rows[1 + 2 * index:3 + 2 * index], is_view=False, base_handle=0)
    run.call([operation(recipe["dtype"], 6, source)], label=name + "/stale-view", error=1)
    run.call([(147, 1, 5, handle) for handle in outputs], label=name + "/cleanup")
    run.observer.Memory(run.owner(name + "/reclaimed")["bytes"]).population([], [])
    return dict(id=name, input_sha256=cases.digest(sample), output_handles=outputs, operations=6, end_frame=run.session.frames, status="PASS")


def controls(run):
    count = 0
    def reject(label, commands, status):
        nonlocal count
        run.call(commands, label=label, error=status)
        count += 1
    for dtype in cases.DTYPES:
        label = "controls-dtype" + str(dtype)
        recipe = cases.operand(dtype, [2, 3], phase=1)
        source = run.call([s.create(run.wire, recipe)], label=label + "/create")[0]["value"]
        initial = run.observer.Memory(run.owner(label + "/created")["bytes"])
        witness = run.observer.source_witness(initial, source)
        for field, values in ((1, (0, 2, s.MASK)), (2, (0, 7, s.MASK)),
                              (4, (1, s.MASK)), (5, (1, s.MASK)), (6, (1, s.MASK)), (7, (1, s.MASK))):
            for value in values:
                bad = list(operation(dtype, 4, source)); bad[field] = value
                reject(label + f"/word{field}-{value}", [bad], 7)
        for action in (4, 5, 6):
            reject(label + f"/handle{action}", [operation(dtype, action, 0)], 1)
            reject(label + f"/format{action}", [operation(dtype, action, source), operation(dtype, 7, source)], 7)
            reject(label + f"/unknown{action}", [operation(dtype, action, source), (65535,)], 4)
        for wrong_dtype, width in ((0, 4), (1, 1), (2, 8), (4, 8), (5, 2), (6, 2)):
            if wrong_dtype == dtype: continue
            wrong = dict(dtype=wrong_dtype, width=width, shape=[2, 3], strides=[3, 1], offset=0, storage_elements=6, physical_hex=bytes(6 * width).hex())
            handle = run.call([s.create(run.wire, wrong)], label=label + f"/dtype{wrong_dtype}-create")[0]["value"]
            for action in (4, 5, 6):
                reject(label + f"/dtype{wrong_dtype}-action{action}", [operation(dtype, action, handle)], 7)
            run.call([(147, 1, 5, handle)], label=label + f"/dtype{wrong_dtype}-release")
        reject(label + "/late-release", [(147, 1, 5, source), operation(dtype, 6, source)], 1)
        after = run.observer.Memory(run.owner(label + "/after-refusals")["bytes"])
        s.need(run.observer.source_witness(after, source) == witness, "source unchanged across all refusals")
        run.call([(147, 1, 5, source)], label=label + "/release")
        run.observer.Memory(run.owner(label + "/reclaimed")["bytes"]).population([], [])
    s.need(count == 78, "all fixed protocol/dtype/late-rollback controls")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-source-sha256", default=binder.STANDALONE_SOURCE)
    args = parser.parse_args()
    s.pin_helpers()
    bound = binder.bind(args.build_report, args.binary, args.expected_source_sha256)
    populations, refs, reference_report = read_reference(args.reference)
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "rounding_wire")
    observer = s.load("tests/rankn_views/observer.py", "rounding_observer")
    storage = s.load("tests/rankn_views/owner_cas.py", "rounding_cas")
    args.output.mkdir(parents=True, exist_ok=False)
    names = set(s.PINS) | {"tests/rankn_index_views/support.py", "tests/rankn_float_unary_v1/native.py", "tests/rankn_float_unary_v1/cases.py"}
    names |= {"tests/rankn_rounding_v1/" + name for name in ("run.py", "binding.py", "cases.py", "reference.py", "inputs-lock.json")}
    sources = {name: s.sha((ROOT / name).read_bytes()) for name in sorted(names)}
    s.save(args.output / "inputs.json", dict(build=bound, sources=sources, reference_directory=str(args.reference.resolve()), reference_report_sha256=s.sha((args.reference / "report.json").read_bytes())))
    cas = storage.Writer(args.output / "owner-cas")
    active, sessions, records = None, [], []
    started = time.monotonic()
    try:
        for index, sample in enumerate(populations[0]):
            if active is None:
                active = s.Run(args.binary.resolve(), args.output / f"batch-{len(sessions):04d}", cas, wire, observer)
                active.call([], label="initialize")
            result = execute(active, sample, refs[sample["id"]], index)
            result["session"] = active.path.name; records.append(result)
            if len(records) % 16 == 0:
                sessions.append(dict(active.finish(), name=active.path.name)); active = None
                print(json.dumps(dict(stage="native-rounding", completed=len(records))), flush=True)
        if active is not None:
            sessions.append(dict(active.finish(), name=active.path.name)); active = None
        (args.output / "cases.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in records))
        active = s.Run(args.binary.resolve(), args.output / "controls", cas, wire, observer)
        active.call([], label="initialize")
        refusal_count = controls(active)
        views = [retained(active, sample, refs[sample["id"]]) for sample in populations[1]]
        s.save(args.output / "views.json", views)
        sessions.append(dict(active.finish(), name=active.path.name)); active = None
        limited = SimpleNamespace(**{name: getattr(wire, name) for name in ("packet", "parse", "Payload", "reference")}, Session=lambda executable, directory: wire.Session(executable, directory=directory, address_limit=56 << 20))
        active = s.Run(args.binary.resolve(), args.output / "resources", cas, limited, observer)
        active.call([], label="initialize")
        limits = Path(f"/proc/{active.session.pid}/limits").read_bytes()
        (active.path / "child-limits.txt").write_bytes(limits)
        line = next(line for line in limits.decode().splitlines() if line.startswith("Max address space"))
        s.need(line.split()[-3:-1] == [str(56 << 20)] * 2, "actual child allocation limit")
        recoveries = []
        for dtype in cases.DTYPES:
            width = cases.DTYPES[dtype][0]; unit = 0x3f800000 if dtype == 0 else 0x3ff0000000000000
            recipe = dict(dtype=dtype, width=width, shape=[4096, 4096], strides=[0, 0], offset=0, storage_elements=1, physical_hex=unit.to_bytes(width, "little").hex())
            source = active.call([s.create(wire, recipe)], label=f"oom{dtype}/create")[0]["value"]
            for action in (4, 5, 6):
                active.call([operation(dtype, action, source)], label=f"oom{dtype}/action{action}", error=3)
            active.call([(147, 1, 5, source)], label=f"oom{dtype}/release")
            sample = next(row for row in populations[0] if row["input"]["dtype"] == dtype)
            recoveries.append(execute(active, sample, refs[sample["id"]], -1))
        s.save(args.output / "recoveries.json", recoveries)
        sessions.append(dict(active.finish(), name=active.path.name)); active = None
        s.need(binder.bind(args.build_report, args.binary, args.expected_source_sha256) == bound, "complete build unchanged")
        s.need(sources == {name: s.sha((ROOT / name).read_bytes()) for name in sources}, "all producer sources unchanged")
        report = dict(schema="heptatorch.rankn-rounding.native.v1", status="PASS_NATIVE_ACTUAL_TORCH_ROUNDING", cases=322, retained_views=12, unary_calls=2004, new_rounding_calls=1002, inherited_unary_calls=1002, compared_elements=sum(row["source"]["numel"] * 6 for row in refs.values()), protocol_refusals=refusal_count, allocation_refusals=6, smaller_recovery_calls=12, identical_request_recovery=False, stale_input_rollbacks=336, frames=sum(row["frames"] for row in sessions), owner_observations=sum(row["owner_observations"] for row in sessions), sessions=sessions, build=bound, owner_cas=cas.report(), native_executed=True, actual_torch_comparison=True, full_pytorch_rewrite_complete=False, elapsed_seconds=time.monotonic() - started)
        s.save(args.output / "report.json", report)
        print(json.dumps({key: report[key] for key in ("status", "cases", "retained_views", "unary_calls", "protocol_refusals", "allocation_refusals", "frames")}), flush=True)
    except BaseException:
        if active is not None: active.failure()
        s.save(args.output / "failure.json", dict(cases_completed=len(records), traceback=traceback.format_exc(), owner_cas=cas.report()))
        raise


if __name__ == "__main__":
    main()
