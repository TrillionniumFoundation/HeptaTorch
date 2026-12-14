#!/usr/bin/env python3
"""Execute and replay unary refusal, retained-view and allocation controls."""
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


def operation(dtype, action, source):
    return (fixtures.OPCODES[dtype], 1, action, source, 0, 0, 0, 0)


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
    s.need(value["dtype"] in fixtures.base.DTYPES and value["width"] == fixtures.base.DTYPES[value["dtype"]][0],
           "exact actual Torch clone on retained inputs")
    return handle, memory, value


def refusals(run, dtype):
    recipe = fixtures.base.operand(dtype, [2, 3], phase=1)
    source = run.call([s.create(run.wire, recipe)], label="refusal-input")[0]["value"]
    first = run.observer.Memory(run.owner("refusal-input-owner")["bytes"])
    witness, tensor = run.observer.source_witness(first, source), first.tensor(source)
    baseline, count = operation(dtype, 1, source), 0

    def reject(label, commands, status):
        nonlocal count
        run.call(commands, label=label, error=status)
        count += 1

    for field, values in ((1, (0, 2, s.MASK)), (2, (0, 2, 3, 4, s.MASK)),
                          (4, (1, s.MASK)), (5, (1, s.MASK)), (6, (1, s.MASK)), (7, (1, s.MASK))):
        for value in values:
            command = list(baseline)
            command[field] = value
            reject(f"format-{field}-{value}", [tuple(command)], 7)
    for index, handle in enumerate((0, s.MASK, tensor["storage"], tensor["version_handle"],
                                    tensor["geometry_hold"], run.wire.reference(1))):
        reject(f"invalid-handle-{index}", [operation(dtype, 1, handle)], 1)
    stale = run.call([s.create(run.wire, recipe)], label="create-stale")[0]["value"]
    run.call([(147, 1, 5, stale)], label="release-stale")
    reject("stale-handle", [operation(dtype, 1, stale)], 1)
    reject("late-created-output-bad-action", [baseline, operation(dtype, 4, source)], 7)
    reject("late-release-then-use", [(147, 1, 5, source), baseline], 1)
    after = run.observer.Memory(run.owner("refusal-input-preserved")["bytes"])
    s.need(run.observer.source_witness(after, source) == witness, "entire source unchanged by all refusals")
    run.call([(147, 1, 5, source)], label="refusal-cleanup")
    run.observer.Memory(run.owner("refusal-reclaimed")["bytes"]).population([], [])
    s.need(count == 25, "complete per-dtype refusal matrix")
    return count


def retained_views(run, dtype):
    calls = 0
    for rank in (0, 1, 4, 8, 64):
        shape = [] if rank == 0 else [65] if rank == 1 else [3] + [1] * (rank - 2) + [33]
        recipe = fixtures.base.operand(dtype, shape, phase=27)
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
        for copy_number in range(2):
            action = 1
            records = run.call([operation(dtype, action, view), (147, 1, 2, run.wire.reference(1)),
                                (147, 1, 3, run.wire.reference(1))], label=f"view-{rank}-clone-{copy_number}")
            handle, after, value = observe(run, records, fixtures.base.DTYPE_LABELS[dtype]+f"-control-retained-{rank}", action,
                                          f"view-{rank}-result-{copy_number}")
            s.need(run.observer.source_witness(after, view) == witness, "complete retained view unchanged")
            s.need(value["storage"] != after.tensor(view)["storage"] and value["version_handle"] != after.tensor(view)["version_handle"],
                   "retained view produces independent output ownership")
            s.need(handle not in [root,view,*outputs], "fresh clone handle")
            for old in outputs:
                s.need(run.observer.source_witness(after,old) == run.observer.source_witness(memory,old), "previous clone entirely unchanged")
                s.need(value["storage"] != memory.tensor(old)["storage"] and value["version_handle"] != memory.tensor(old)["version_handle"], "all clone outputs independent")
            outputs.append(handle)
            memory = after
            after.population([root, view, *outputs], [view, *outputs])
            calls += 1
        run.call([(147, 1, 5, view)], label=f"view-{rank}-release-last-view")
        memory = run.observer.Memory(run.owner(f"view-{rank}-root-reclaimed")["bytes"])
        memory.population(outputs, outputs)
        records = run.call([c for h in outputs for c in ((147,1,2,h),(147,1,3,h))], label=f"view-{rank}-surviving-clones")
        survived = run.observer.Memory(run.owner(f"view-{rank}-surviving-owner")["bytes"])
        s.need(survived.raw == memory.raw, "successful queries preserve the entire Owner")
        expected = ORACLE[fixtures.base.DTYPE_LABELS[dtype]+f"-control-retained-{rank}"]["outputs"]["1"]
        for index, handle in enumerate(outputs):
            s.observed_tensor(survived,handle,expected,records[2*index],records[2*index+1],is_view=False,base_handle=0)
        run.call([(147, 1, 5, h) for h in outputs], label=f"view-{rank}-release-outputs")
        run.observer.Memory(run.owner(f"view-{rank}-fully-reclaimed")["bytes"]).population([], [])
    return calls


def allocation_failure(run, dtype):
    width = fixtures.base.DTYPES[dtype][0]
    one = {0:0x3f800000, 1:1, 2:1, 4:0x3ff0000000000000, 5:0x3c00, 6:0x3f80}[dtype]
    template = dict(dtype=dtype, width=width, strides=[0, 0], offset=0, storage_elements=1,
                    physical_hex=one.to_bytes(width, "little").hex())
    large, small = dict(template, shape=[4096, 4096]), dict(template, shape=[4096, 1])
    handles = [r["value"] for r in run.call([s.create(run.wire, large), s.create(run.wire, small)], label="oom-tiny-storage-inputs")]
    for action in fixtures.ACTIONS:
        # The admitted 2**24 elements require a fresh 16/32/64/128 MiB storage;
        # with the native image/stack this exceeds the actual 20 MiB limit.
        run.call([operation(dtype, action, handles[0])], label=f"oom-{width * 16}MiB-output-{action}", error=3)
        records = run.call([operation(dtype, action, handles[1]),
            (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))], label=f"same-process-small-recovery-{action}")
        output, _, _ = observe(run, records, fixtures.base.DTYPE_LABELS[dtype]+"-control-recovery", action, f"recovery-owner-{action}")
        run.call([(147, 1, 5, output)], label=f"release-recovery-{action}")
    run.call([(147, 1, 5, h) for h in handles], label="oom-release-inputs")
    run.observer.Memory(run.owner("oom-reclaimed")["bytes"]).population([], [])
    return dict(real_allocation_failures=len(fixtures.ACTIONS), same_process_small_recoveries=len(fixtures.ACTIONS))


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
    for relative in ("tests/rankn_clone_common_v1/reference-manifest.json", "tests/rankn_index_views/support.py", "tests/rankn_shape_views/native_replay.py", "tests/rankn_f64_division_v1/controls_replay.py", "tests/rankn_half_arithmetic_v1/private_inventory.py", "tools/current_runtime/rankn_clone_common_v1/check_build.py", "tools/current_runtime/rankn_clone_common_v1/profile.json"):
        sources[relative]=s.sha((native.REPO/relative).read_bytes())
    for relative,digest in sources.items():
        raw=(native.REPO/relative).read_bytes();s.need(s.sha(raw)==digest,"complete source snapshot")
        target=output/"producer"/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
    s.save(output / "inputs.json", dict(build=bound, sources=sources, reference=reference_bound))
    cas, sessions, results, active = storage.Writer(output / "owner-cas"), [], {}, None
    try:
        for dtype in (0, 1, 2, 4, 5, 6):
            label = fixtures.base.DTYPE_LABELS[dtype]
            active = s.Run(binary, output / (label + "-controls"), cas, wire, observer)
            active.call([], label="initialize")
            refused, views = refusals(active, dtype), retained_views(active, dtype)
            sessions.append(dict(active.finish(), name=active.path.name))
            active = None
            limited = SimpleNamespace(**{key: getattr(wire, key) for key in ("packet", "parse", "Payload", "reference")},
                Session=lambda executable, directory: wire.Session(executable, directory=directory, address_limit=20 << 20))
            active = s.Run(binary, output / (label + "-resources"), cas, limited, observer)
            active.call([], label="initialize")
            limits = Path(f"/proc/{active.session.pid}/limits").read_bytes()
            (active.path / "child-limits.txt").write_bytes(limits)
            line = next(row for row in limits.decode().splitlines() if row.startswith("Max address space"))
            s.need(line.split()[-3:-1] == [str(20 << 20)] * 2, "actual child memory limit")
            resources = allocation_failure(active, dtype)
            sessions.append(dict(active.finish(), name=active.path.name))
            active = None
            results[label] = dict(refusal_transactions=refused, retained_view_calls=views,
                                  resources=resources, limits_sha256=s.sha(limits))
        s.need(all(s.sha((native.REPO / p).read_bytes()) == digest for p, digest in sources.items()), "control sources unchanged")
        s.need(binder.bind_build(build_report, binary) == bound, "entire selected cold build unchanged")
        report = dict(status="PASS_NATIVE_RANKN_CLONE_COMMON_CONTROLS", build=bound, results=results,
            sessions=sessions, owner_cas=cas.report(), actual_torch_comparison=True, frames=sum(r["frames"] for r in sessions), owner_observations=sum(r["owner_observations"] for r in sessions), native_executed=True, torch_executed=False,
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
    s.need(report["status"] == "PASS_NATIVE_RANKN_CLONE_COMMON_CONTROLS" and report["build"] == inputs["build"] == bound,
           "original successful build-bound control result")
    for path, digest in inputs["sources"].items():
        s.need(s.sha((native.REPO / path).read_bytes()) == digest == s.sha((execution / "producer" / path).read_bytes()), "original control source unchanged and fully retained")
    wire = module(HERE.parent / "rankn_shape_views/native_replay.py", "arithmetic_controls_replay_wire")
    observer = module(HERE.parent / "rankn_views/observer.py", "arithmetic_controls_replay_owner")
    storage = module(HERE.parent / "rankn_views/owner_cas.py", "arithmetic_controls_replay_store")
    adapter = module(HERE.parent / "rankn_f64_division_v1/controls_replay.py", "arithmetic_controls_retained_adapter")
    cas = storage.Reader(execution / "owner-cas")
    names = [fixtures.base.DTYPE_LABELS[d]+"-"+kind for d in (0,1,2,4,5,6) for kind in ("controls","resources")]
    s.need([row["name"] for row in report["sessions"]] == names, "every recorded native process in order")
    frames = owners = 0
    for name, process in zip(names, report["sessions"]):
        session = wire.Session(execution / name, bound, cas, observer, process)
        active = adapter.Retained(session, wire, observer)
        active.call([], label="initialize")
        family, kind = name.split("-")
        dtype, result = ({v:k for k,v in fixtures.base.DTYPE_LABELS.items()}[family]), report["results"][family]
        if kind == "controls":
            s.need(refusals(active, dtype) == result["refusal_transactions"] == 25, "all refusal transactions")
            s.need(retained_views(active, dtype) == result["retained_view_calls"] == 10, "all retained-view clones")
        else:
            limits = (execution / name / "child-limits.txt").read_bytes()
            s.need(s.sha(limits) == result["limits_sha256"], "original child resource limit bytes")
            s.need(allocation_failure(active, dtype) == result["resources"], "all real refusals and later recoveries")
        session.finish()
        frames += session.at
        owners += session.owner_at
    s.need({p.stem for p in (execution / "owner-cas/owners").iterdir()} == cas.used_owners
           and {p.stem for p in (execution / "owner-cas/blocks").iterdir()} == cas.used_blocks, "every retained Owner and block read")
    return dict(status="PASS_RANKN_CLONE_COMMON_CONTROLS_PHYSICAL_REPLAY", frames=frames, owner_observations=owners,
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
