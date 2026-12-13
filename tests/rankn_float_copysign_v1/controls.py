#!/usr/bin/env python3
"""Execute and replay copysign refusal, retained-view and allocation controls."""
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


native = module(HERE / "native.py", "copysign_control_numerical_helpers")
s, fixtures = native.s, native.fixtures


def operation(dtype, action, left, right):
    return (fixtures.OPCODES[dtype], 1, action, left, right, 0, 0, 0)


def observe(run, records, sample, action, label):
    handle = records[0]["value"]
    memory = run.observer.Memory(run.owner(label)["bytes"])
    value = memory.tensor(handle)
    expected = fixtures.expected(sample, action)
    s.need(value["dtype"] == sample["left"]["dtype"] and all(value[key] == expected[key] for key in ("shape", "width", "numel", "logical_hex")),
           "independent raw-bit copysign values on retained inputs")
    expected_full = {key: value[key] for key in ("shape", "strides", "offset", "numel", "width", "storage_bytes", "physical_hex", "logical_hex")}
    expected_full.update(dtype=expected["dtype"], version=0, is_view=False)
    s.observed_tensor(memory, handle, expected_full, records[1], records[2], is_view=False, base_handle=0)
    return handle, memory, value


def refusals(run, dtype):
    source, other = fixtures.base.operand(dtype, [2, 3], phase=1), fixtures.base.operand(dtype, [2, 3], phase=19)
    left, right = [r["value"] for r in run.call([s.create(run.wire, source), s.create(run.wire, other)], label="refusal-inputs")]
    initial = run.observer.Memory(run.owner("refusal-original-inputs")["bytes"])
    witnesses = {h: run.observer.source_witness(initial, h) for h in (left, right)}
    baseline, count = operation(dtype, 1, left, right), 0

    def reject(label, commands, status):
        nonlocal count
        run.call(commands, label=label, error=status)
        count += 1

    for field, values in ((1, (0, 2, s.MASK)), (2, (0, 2, 3, 4, 5, 6, 7, s.MASK)),
                          (5, (1, s.MASK)), (6, (1, s.MASK)), (7, (1, s.MASK))):
        for value in values:
            command = list(baseline)
            command[field] = value
            reject(f"format-{field}-{value}", [tuple(command)], 7)
    for position, source_handle in ((3, left), (4, right)):
        tensor = initial.tensor(source_handle)
        invalid = (0, s.MASK, tensor["storage"], tensor["version_handle"], tensor["geometry_hold"], run.wire.reference(1))
        for number, handle in enumerate(invalid):
            command = list(baseline)
            command[position] = handle
            reject(f"invalid-handle-{position}-{number}", [tuple(command)], 1)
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
        reject(f"wrong-dtype-{code}-left", [operation(dtype, 1, handle, right)], 7)
        reject(f"wrong-dtype-{code}-right", [operation(dtype, 1, left, handle)], 7)
    mismatch = run.call([s.create(run.wire, fixtures.base.operand(dtype, [4], phase=3))], label="incompatible-create")[0]["value"]
    reject("incompatible-shapes", [operation(dtype, 1, left, mismatch)], 2)
    reject("late-created-output-bad-handle", [baseline, operation(dtype, 1, left, 0)], 1)
    reject("late-created-output-bad-shape", [baseline, operation(dtype, 1, left, mismatch)], 2)
    reject("late-created-output-bad-action", [baseline, operation(dtype, 2, left, right)], 7)
    reject("late-release-left-then-use", [(147, 1, 5, left), baseline], 1)
    reject("late-release-right-then-use", [(147, 1, 5, right), baseline], 1)
    after = run.observer.Memory(run.owner("refusal-inputs-preserved")["bytes"])
    s.need(all(run.observer.source_witness(after, h) == witness for h, witness in witnesses.items()),
           "complete original source bytes survive every refusal")
    run.call([(147, 1, 5, h) for h in [left, right, mismatch, *wrong]], label="refusal-cleanup")
    run.observer.Memory(run.owner("refusal-reclaimed")["bytes"]).population([], [])
    s.need(count == 47, "complete per-dtype refusal matrix")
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
        scalar = fixtures.base.operand(dtype, [], phase=25)
        peer = run.call([s.create(run.wire, scalar)], label=f"view-{rank}-scalar-peer")[0]["value"]
        run.call([(147, 1, 5, root)], label=f"view-{rank}-release-root")
        memory = run.observer.Memory(run.owner(f"view-{rank}-private-root")["bytes"])
        memory.population([root, view, peer], [view, peer])
        witnesses = {handle: run.observer.source_witness(memory, handle) for handle in (view, peer)}
        storages = {memory.tensor(handle)["storage"] for handle in (view, peer)}
        versions = {memory.tensor(handle)["version_handle"] for handle in (view, peer)}
        outputs, samples = [], []
        for number, (left, right, left_recipe, right_recipe) in enumerate((
                (view, peer, transformed, scalar), (peer, view, scalar, transformed),
                (view, view, transformed, transformed), (view, peer, transformed, scalar))):
            records = run.call([operation(dtype, 1, left, right), (147, 1, 2, run.wire.reference(1)),
                                (147, 1, 3, run.wire.reference(1))], label=f"view-{rank}-copysign-{number}")
            sample = dict(left=left_recipe, right=right_recipe)
            handle, after, value = observe(run, records, sample, 1, f"view-{rank}-result-{number}")
            s.need(all(run.observer.source_witness(after, h) == witness for h, witness in witnesses.items()),
                   "entire retained view and scalar peer stay unchanged")
            s.need(value["storage"] not in storages and value["version_handle"] not in versions,
                   "each simultaneously live copysign output owns independent Storage and Version")
            for previous in outputs:
                s.need(run.observer.source_witness(after, previous) == run.observer.source_witness(memory, previous),
                       "earlier output bytes survive a later copysign")
            storages.add(value["storage"])
            versions.add(value["version_handle"])
            outputs.append(handle)
            samples.append(sample)
            after.population([root, view, peer, *outputs], [view, peer, *outputs])
            memory = after
            calls += 1
        run.call([(147, 1, 5, view), (147, 1, 5, peer)], label=f"view-{rank}-release-last-inputs")
        memory = run.observer.Memory(run.owner(f"view-{rank}-root-reclaimed")["bytes"])
        memory.population(outputs, outputs)
        for number, (handle, sample) in enumerate(zip(outputs, samples)):
            records = run.call([(147, 1, 2, handle), (147, 1, 3, handle)], label=f"view-{rank}-surviving-output-{number}")
            after = run.observer.Memory(run.owner(f"view-{rank}-surviving-owner-{number}")["bytes"])
            s.need(after.raw == memory.raw, "whole Owner unchanged by retained output queries")
            value = after.tensor(handle)
            expected = fixtures.expected(sample, 1)
            s.need(all(value[key] == expected[key] for key in ("shape", "width", "numel", "logical_hex")),
                   "copysign values survive all input releases")
            full = {key: value[key] for key in ("shape", "strides", "offset", "numel", "width", "storage_bytes", "physical_hex", "logical_hex")}
            full.update(dtype=expected["dtype"], version=0, is_view=False)
            s.observed_tensor(after, handle, full, records[0], records[1], is_view=False, base_handle=0)
        run.call([(147, 1, 5, h) for h in outputs], label=f"view-{rank}-release-outputs")
        run.observer.Memory(run.owner(f"view-{rank}-fully-reclaimed")["bytes"]).population([], [])
    return calls


def allocation_failure(run, dtype):
    width = 4 if dtype == 0 else 8
    one = 0x3f800000 if dtype == 0 else 0x3ff0000000000000
    template = dict(dtype=dtype, width=width, strides=[0, 0], offset=0, storage_elements=1,
                    physical_hex=one.to_bytes(width, "little").hex())
    left, right, large = (dict(template, shape=shape) for shape in ([4096, 1], [1, 4096], [4096, 4096]))
    handles = [r["value"] for r in run.call([s.create(run.wire, recipe) for recipe in (left, right, large)], label="oom-tiny-inputs")]
    for number, pair in enumerate(((handles[0], handles[1]), (handles[1], handles[0]), (handles[2], handles[2]))):
        # Every result is within the 2**24-element admission bound but needs
        # 64 MiB F32 or 128 MiB F64, exceeding the actual 24 MiB child limit.
        run.call([operation(dtype, 1, *pair)], label=f"oom-float-output-{number}", error=3)
        records = run.call([operation(dtype, 1, handles[0], handles[0]),
            (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))], label=f"same-process-small-recovery-{number}")
        output, _, _ = observe(run, records, dict(left=left, right=left), 1, f"recovery-owner-{number}")
        run.call([(147, 1, 5, output)], label=f"release-recovery-{number}")
    run.call([(147, 1, 5, h) for h in handles], label="oom-release-inputs")
    run.observer.Memory(run.owner("oom-reclaimed")["bytes"]).population([], [])
    return dict(real_allocation_failures=3, same_process_small_recoveries=3)


def run(binary, build_report, output):
    binder = module(HERE / "check_build.py", "copysign_controls_build")
    bound = binder.bind_build(build_report, binary)
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "copysign_controls_wire")
    observer = s.load("tests/rankn_views/observer.py", "copysign_controls_owner")
    storage = s.load("tests/rankn_views/owner_cas.py", "copysign_controls_store")
    output.mkdir(parents=True, exist_ok=False)
    sources = {str(p.relative_to(native.REPO)): s.sha(p.read_bytes()) for p in HERE.glob("*.py")}
    sources.update(s.PINS)
    for relative in ("tests/rankn_index_views/support.py", "tests/rankn_float_unary_v1/cases.py",
                     "tests/rankn_f64_binary_v1/native_replay.py", "tests/rankn_f64_division_v1/controls_replay.py",
                     "tests/rankn_shape_views/native_replay.py"):
        sources[relative] = s.sha((native.REPO / relative).read_bytes())
    for relative, digest in sources.items():
        raw = (native.REPO / relative).read_bytes()
        s.need(s.sha(raw) == digest, "fixed retained control producer")
        path = output / "producer" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    s.save(output / "inputs.json", dict(build=bound, sources=sources))
    cas, sessions, results, active = storage.Writer(output / "owner-cas"), [], {}, None
    try:
        for dtype in (0, 4):
            label = "f32" if dtype == 0 else "f64"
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
        report = dict(status="PASS_NATIVE_FLOAT_COPYSIGN_CONTROLS", build=bound, results=results,
            sessions=sessions, owner_cas=cas.report(), native_executed=True, torch_executed=False,
            full_pytorch_rewrite_complete=False)
        s.save(output / "report.json", report)
        return report
    except BaseException:
        if active is not None:
            active.failure()
        s.save(output / "failure.json", dict(traceback=traceback.format_exc()))
        raise


def replay(execution, build_report):
    binder = module(HERE / "check_build.py", "copysign_controls_replay_build")
    bound = binder.bind_build(build_report, build_report.parent / "heptatorch")
    report = json.loads((execution / "report.json").read_text())
    inputs = json.loads((execution / "inputs.json").read_text())
    s.need(report["status"] == "PASS_NATIVE_FLOAT_COPYSIGN_CONTROLS" and report["build"] == inputs["build"] == bound,
           "original successful build-bound control result")
    for path, digest in inputs["sources"].items():
        s.need(s.sha((native.REPO / path).read_bytes()) == digest == s.sha((execution / "producer" / path).read_bytes()), "entire original retained control source unchanged")
    wire = module(HERE.parent / "rankn_shape_views/native_replay.py", "copysign_controls_replay_wire")
    observer = module(HERE.parent / "rankn_views/observer.py", "copysign_controls_replay_owner")
    storage = module(HERE.parent / "rankn_views/owner_cas.py", "copysign_controls_replay_store")
    adapter = module(HERE.parent / "rankn_f64_division_v1/controls_replay.py", "copysign_controls_retained_adapter")
    cas = storage.Reader(execution / "owner-cas")
    names = ["f32-controls", "f32-resources", "f64-controls", "f64-resources"]
    s.need([row["name"] for row in report["sessions"]] == names, "every recorded native process in order")
    frames = owners = 0
    for name, process in zip(names, report["sessions"]):
        session = wire.Session(execution / name, bound, cas, observer, process)
        active = adapter.Retained(session, wire, observer)
        active.call([], label="initialize")
        family, kind = name.split("-")
        dtype, result = (0 if family == "f32" else 4), report["results"][family]
        if kind == "controls":
            s.need(refusals(active, dtype) == result["refusal_transactions"] == 47, "all refusal transactions")
            s.need(retained_views(active, dtype) == result["retained_view_calls"] == 20, "all retained-view copysigns")
        else:
            limits = (execution / name / "child-limits.txt").read_bytes()
            s.need(s.sha(limits) == result["limits_sha256"], "original child resource limit bytes")
            s.need(allocation_failure(active, dtype) == result["resources"], "all real refusals and later recoveries")
        session.finish()
        frames += session.at
        owners += session.owner_at
    s.need({p.stem for p in (execution / "owner-cas/owners").iterdir()} == cas.used_owners
           and {p.stem for p in (execution / "owner-cas/blocks").iterdir()} == cas.used_blocks, "every retained Owner and block read")
    return dict(status="PASS_FLOAT_COPYSIGN_CONTROLS_PHYSICAL_REPLAY", frames=frames, owner_observations=owners,
                results=report["results"], all_original_frames_and_owners_consumed=True,
                native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--replay", type=Path)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    s.need(__debug__ and ((args.binary is None) != (args.replay is None)), "choose native execution or retained replay")
    if args.binary:
        result = run(args.binary.resolve(), args.build_report.resolve(), args.output.resolve())
    else:
        result = replay(args.replay.resolve(), args.build_report.resolve())
        with args.output.open("x") as stream:
            stream.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("sessions", "owner_cas", "build")}, sort_keys=True))


if __name__ == "__main__":
    main()
