#!/usr/bin/env python3
"""Execute and replay arithmetic refusal, retained-view and allocation controls."""
import argparse
import json
from pathlib import Path
import traceback
from types import SimpleNamespace
import importlib.util

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


native = module(HERE / "native.py", "compare_control_numerical_helpers")
s, fixtures = native.s, native.fixtures


def operation(dtype, action, left, right):
    return (fixtures.OPCODES[dtype], 1, action, left, right, 0, 0, 0)


ORACLE = {}


def bind_reference(path):
    samples, observations, report = native.reference_rows(path)
    ORACLE.clear()
    ORACLE.update({sample["id"]: row for sample, row in zip(samples, observations)})
    return dict(path=str(path), observations_sha256=s.sha((path / "observations.jsonl.gz").read_bytes()),
                population_sha256=report["population_sha256"])


def observe(run, records, case_id, action, label):
    handle = records[0]["value"]
    memory = run.observer.Memory(run.owner(label)["bytes"])
    expected = ORACLE[case_id]["outputs"][str(action)]
    value = s.observed_tensor(memory, handle, expected, records[1], records[2], is_view=False, base_handle=0)
    s.need(value["dtype"] in (5, 6) and value["width"] == 2,
           "exact actual Torch half arithmetic on retained inputs")
    return handle, memory, value


def refusals(run, dtype):
    source, other = fixtures.base.operand(dtype, [2, 3], phase=1), fixtures.base.operand(dtype, [2, 3], phase=19)
    left, right = [r["value"] for r in run.call([s.create(run.wire, source), s.create(run.wire, other)], label="refusal-inputs")]
    baseline = operation(dtype, 1, left, right)
    count = 0

    def reject(label, commands, status):
        nonlocal count
        run.call(commands, label=label, error=status)
        count += 1

    for field, values in ((1, (0, 2, (1 << 64) - 1)), (2, (0, 5, (1 << 64) - 1)),
                          (5, (1, (1 << 64) - 1)), (6, (1, (1 << 64) - 1)), (7, (1, (1 << 64) - 1))):
        for value in values:
            command = list(baseline)
            command[field] = value
            reject(f"format-{field}-{value}", [tuple(command)], 7)
    for index in (3, 4):
        command = list(baseline)
        command[index] = 0
        reject(f"null-handle-{index}", [tuple(command)], 1)
    stale = run.call([s.create(run.wire, source)], label="create-stale")[0]["value"]
    run.call([(147, 1, 5, stale)], label="release-stale")
    reject("stale-left", [operation(dtype, 1, stale, right)], 1)
    reject("stale-right", [operation(dtype, 1, left, stale)], 1)
    wrong = []
    for code, width in ((0, 4), (1, 1), (2, 8), (4, 8), (5, 2), (6, 2)):
        if code == dtype:
            continue
        recipe = dict(dtype=code, width=width, shape=[2, 3], strides=[3, 1], offset=0,
                      storage_elements=6, physical_hex=(b"\0" * (width * 6)).hex())
        handle = run.call([s.create(run.wire, recipe)], label=f"wrong-dtype-create-{code}")[0]["value"]
        wrong.append(handle)
        for action in fixtures.ACTIONS:
            reject(f"wrong-dtype-{code}-left-{action}", [operation(dtype, action, handle, right)], 7)
            reject(f"wrong-dtype-{code}-right-{action}", [operation(dtype, action, left, handle)], 7)
    mismatch = run.call([s.create(run.wire, fixtures.base.operand(dtype, [4], phase=3))], label="incompatible-create")[0]["value"]
    for action in fixtures.ACTIONS:
        reject(f"shape-{action}", [operation(dtype, action, left, mismatch)], 2)
    reject("late-created-output-bad-handle", [baseline, operation(dtype, 1, left, 0)], 1)
    reject("late-created-output-bad-shape", [baseline, operation(dtype, 1, left, mismatch)], 2)
    reject("late-release-left-then-use", [(147, 1, 5, left), baseline], 1)
    reject("late-release-right-then-use", [(147, 1, 5, right), baseline], 1)
    run.call([(147, 1, 5, h) for h in [left, right, mismatch, *wrong]], label="refusal-cleanup")
    run.observer.Memory(run.owner("refusal-reclaimed")["bytes"]).population([], [])
    s.need(count == 64, "complete per-dtype refusal matrix")
    return count


def retained_views(run, dtype):
    calls = 0
    for rank in (0, 1, 4, 8, 64):
        recipe = fixtures.base.operand(dtype, fixtures.base.base_shape(rank), phase=27)
        root = run.call([s.create(run.wire, recipe)], label=f"view-{rank}-root")[0]["value"]
        view = run.call([(159, 1, 1, root, 0, max(0, rank - 1), 0, 0)], label=f"view-{rank}-transpose")[0]["value"]
        transformed = dict(recipe, shape=list(recipe["shape"]), strides=list(recipe["strides"]))
        if rank:
            for field in ("shape", "strides"):
                transformed[field][0], transformed[field][-1] = transformed[field][-1], transformed[field][0]
        run.call([(147, 1, 5, root)], label=f"view-{rank}-release-root")
        memory = run.observer.Memory(run.owner(f"view-{rank}-private-root")["bytes"])
        memory.population([root, view], [view])
        witness = run.observer.source_witness(memory, view)
        outputs = []
        for action in fixtures.ACTIONS:
            records = run.call([operation(dtype, action, view, view), (147, 1, 2, run.wire.reference(1)),
                                (147, 1, 3, run.wire.reference(1))], label=f"view-{rank}-arithmetic-{action}")
            handle, after, value = observe(run, records, f"control-retained-{dtype}-{rank}", action,
                                          f"view-{rank}-result-{action}")
            s.need(run.observer.source_witness(after, view) == witness, "complete retained view unchanged")
            s.need(value["storage"] != after.tensor(view)["storage"] and value["version_handle"] != after.tensor(view)["version_handle"],
                   "retained view produces independent output ownership")
            outputs.append(handle)
            after.population([root, view, *outputs], [view, *outputs])
            calls += 1
        run.call([(147, 1, 5, view)], label=f"view-{rank}-release-last-view")
        memory = run.observer.Memory(run.owner(f"view-{rank}-root-reclaimed")["bytes"])
        memory.population(outputs, outputs)
        run.call([(147, 1, 5, h) for h in outputs], label=f"view-{rank}-release-outputs")
        run.observer.Memory(run.owner(f"view-{rank}-fully-reclaimed")["bytes"]).population([], [])
    return calls


def allocation_failure(run, dtype):
    width = 2
    one = 0x3c00 if dtype == 5 else 0x3f80
    template = dict(dtype=dtype, width=width, strides=[0, 0], offset=0, storage_elements=1,
                    physical_hex=one.to_bytes(width, "little").hex())
    left, right = dict(template, shape=[4096, 1]), dict(template, shape=[1, 4096])
    handles = [r["value"] for r in run.call([s.create(run.wire, left), s.create(run.wire, right)], label="oom-tiny-inputs")]
    for action in fixtures.ACTIONS:
        # This output is within the inherited 2**24 element admission bound.
        # A 32 MiB half result plus the initialized native image/stack exceeds
        # the actual 24 MiB address-space limit, before the scalar fill loop.
        run.call([operation(dtype, action, *handles)],
                 label=f"oom-one-32MiB-half-output-{action}", error=3)
        records = run.call([operation(dtype, action, handles[0], handles[0]),
            (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))], label=f"same-process-small-recovery-{action}")
        output, _, _ = observe(run, records, f"control-recovery-{dtype}", action, f"recovery-owner-{action}")
        run.call([(147, 1, 5, output)], label=f"release-recovery-{action}")
    run.call([(147, 1, 5, h) for h in handles], label="oom-release-inputs")
    run.observer.Memory(run.owner("oom-reclaimed")["bytes"]).population([], [])
    return dict(real_allocation_failures=4, same_process_small_recoveries=4)


def run(binary, build_report, output, reference):
    binder = module(HERE / "check_build.py", "arithmetic_controls_build")
    bound = binder.bind_build(build_report, binary)
    reference_bound = bind_reference(reference)
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "arithmetic_controls_wire")
    observer = s.load("tests/rankn_views/observer.py", "arithmetic_controls_owner")
    storage = s.load("tests/rankn_views/owner_cas.py", "arithmetic_controls_store")
    output.mkdir(parents=True, exist_ok=False)
    sources = {str(p.relative_to(native.REPO)): s.sha(p.read_bytes()) for p in HERE.glob("*.py")}
    sources.update(s.PINS)
    s.save(output / "inputs.json", dict(build=bound, sources=sources, reference=reference_bound))
    cas, sessions, results, active = storage.Writer(output / "owner-cas"), [], {}, None
    try:
        for dtype in (5, 6):
            label = "f16" if dtype == 5 else "bf16"
            active = s.Run(binary, output / (label + "-controls"), cas, wire, observer)
            active.call([], label="initialize")
            refused, views = refusals(active, dtype), retained_views(active, dtype)
            sessions.append(dict(active.finish(), name=active.path.name))
            active = None
            limited = SimpleNamespace(**{key: getattr(wire, key) for key in ("packet", "parse", "Payload", "reference")},
                Session=lambda executable, directory: wire.Session(executable, directory=directory, address_limit=24 << 20))
            active = s.Run(binary, output / (label + "-resources"), cas, limited, observer)
            active.call([], label="initialize")
            limits = Path(f"/proc/{active.session.pid}/limits").read_bytes()
            (active.path / "child-limits.txt").write_bytes(limits)
            line = next(row for row in limits.decode().splitlines() if row.startswith("Max address space"))
            s.need(line.split()[-3:-1] == [str(24 << 20)] * 2, "actual child memory limit")
            resources = allocation_failure(active, dtype)
            sessions.append(dict(active.finish(), name=active.path.name))
            active = None
            results[label] = dict(refusal_transactions=refused, retained_view_calls=views,
                                  resources=resources, limits_sha256=s.sha(limits))
        s.need(all(s.sha((native.REPO / p).read_bytes()) == digest for p, digest in sources.items()), "control sources unchanged")
        s.need(binder.bind_build(build_report, binary) == bound, "entire selected cold build unchanged")
        report = dict(status="PASS_NATIVE_HALF_ARITHMETIC_CONTROLS", build=bound, results=results,
            sessions=sessions, owner_cas=cas.report(), native_executed=True, torch_executed=False,
            full_pytorch_rewrite_complete=False)
        s.save(output / "report.json", report)
        return report
    except BaseException:
        if active is not None:
            active.failure()
        s.save(output / "failure.json", dict(traceback=traceback.format_exc()))
        raise


def replay(execution, build_report, reference=None):
    binder = module(HERE / "check_build.py", "arithmetic_controls_replay_build")
    bound = binder.bind_build(build_report, build_report.parent / "heptatorch")
    report = json.loads((execution / "report.json").read_text())
    inputs = json.loads((execution / "inputs.json").read_text())
    reference_bound = bind_reference(Path(reference or inputs["reference"]["path"]))
    s.need(reference_bound["observations_sha256"] == inputs["reference"]["observations_sha256"]
           and reference_bound["population_sha256"] == inputs["reference"]["population_sha256"],
           "entire original actual Torch control observations")
    s.need(report["status"] == "PASS_NATIVE_HALF_ARITHMETIC_CONTROLS" and report["build"] == inputs["build"] == bound,
           "original successful build-bound control result")
    for path, digest in inputs["sources"].items():
        s.need(s.sha((native.REPO / path).read_bytes()) == digest, "original control source unchanged")
    wire = module(HERE.parent / "rankn_shape_views/native_replay.py", "arithmetic_controls_replay_wire")
    observer = module(HERE.parent / "rankn_views/observer.py", "arithmetic_controls_replay_owner")
    storage = module(HERE.parent / "rankn_views/owner_cas.py", "arithmetic_controls_replay_store")
    adapter = module(HERE.parent / "rankn_f64_division_v1/controls_replay.py", "arithmetic_controls_retained_adapter")
    cas = storage.Reader(execution / "owner-cas")
    names = ["f16-controls", "f16-resources", "bf16-controls", "bf16-resources"]
    s.need([row["name"] for row in report["sessions"]] == names, "every recorded native process in order")
    frames = owners = 0
    for name, process in zip(names, report["sessions"]):
        session = wire.Session(execution / name, bound, cas, observer, process)
        active = adapter.Retained(session, wire, observer)
        active.call([], label="initialize")
        family, kind = name.split("-")
        dtype, result = (5 if family == "f16" else 6), report["results"][family]
        if kind == "controls":
            s.need(refusals(active, dtype) == result["refusal_transactions"] == 64, "all refusal transactions")
            s.need(retained_views(active, dtype) == result["retained_view_calls"] == 20, "all retained-view arithmetics")
        else:
            limits = (execution / name / "child-limits.txt").read_bytes()
            s.need(s.sha(limits) == result["limits_sha256"], "original child resource limit bytes")
            s.need(allocation_failure(active, dtype) == result["resources"], "all real refusals and later recoveries")
        session.finish()
        frames += session.at
        owners += session.owner_at
    s.need({p.stem for p in (execution / "owner-cas/owners").iterdir()} == cas.used_owners
           and {p.stem for p in (execution / "owner-cas/blocks").iterdir()} == cas.used_blocks, "every retained Owner and block read")
    return dict(status="PASS_HALF_ARITHMETIC_CONTROLS_PHYSICAL_REPLAY", frames=frames, owner_observations=owners,
                results=report["results"], all_original_frames_and_owners_consumed=True,
                native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--replay", type=Path)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    s.need(__debug__ and ((args.binary is None) != (args.replay is None)), "choose native execution or retained replay")
    if args.binary:
        s.need(args.reference is not None, "actual Torch reference required for native controls")
        result = run(args.binary.resolve(), args.build_report.resolve(), args.output.resolve(), args.reference.resolve())
    else:
        result = replay(args.replay.resolve(), args.build_report.resolve(), args.reference.resolve() if args.reference else None)
        with args.output.open("x") as stream:
            stream.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("sessions", "owner_cas", "build")}, sort_keys=True))


if __name__ == "__main__":
    main()
