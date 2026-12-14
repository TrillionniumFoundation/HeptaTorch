#!/usr/bin/env python3
"""Actual binary64 true-division protocol refusal, retained-view and allocation recovery tests."""
import argparse
import importlib.util
import json
from pathlib import Path
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


native = module(HERE / "native.py", "f64_division_control_numerical_checks")
s = native.s
base = native.fixtures.baseline()
math_oracle = native.fixtures.load(HERE / "oracle.py", "f64_division_control_rational")
fixtures = SimpleNamespace(ACTIONS={1: "div"}, operand=base.operand, base_shape=base.base_shape,
                           expected=lambda sample, action: math_oracle.expected(sample),
                           cases=native.fixtures.cases)


def operation(action, left, right):
    return (166, 1, action, left, right, 0, 0, 0)


def refusals(run):
    source = fixtures.operand([2, 3], phase=1)
    other = fixtures.operand([2, 3], phase=5)
    initial = run.call([s.create(run.wire, source), s.create(run.wire, other)], label="control-inputs")
    left, right = [entry["value"] for entry in initial]
    first = run.observer.Memory(run.owner("control-inputs-created")["bytes"])
    witnesses = {handle: run.observer.source_witness(first, handle) for handle in (left, right)}
    baseline = list(operation(1, left, right))
    count = 0

    def reject(label, commands, status):
        nonlocal count
        run.call(commands, label=label, error=status)
        count += 1

    for field, values in ((1, (0, 2, (1 << 64) - 1)), (2, (0, 2, 3, 4, (1 << 64) - 1)),
                          (5, (1, (1 << 64) - 1)), (6, (1, (1 << 64) - 1)), (7, (1, (1 << 64) - 1))):
        for value in values:
            command = list(baseline)
            command[field] = value
            reject(f"format-word-{field}-{value}", [tuple(command)], 7)
    reject("invalid-left", [operation(1, 0, right)], 1)
    reject("invalid-right", [operation(1, left, 0)], 1)
    stale = run.call([s.create(run.wire, source)], label="create-stale")[0]["value"]
    run.call([(147, 1, 5, stale)], label="release-stale")
    reject("stale-left", [operation(1, stale, right)], 1)
    reject("stale-right", [operation(1, left, stale)], 1)
    wrong = []
    for dtype, width in ((0, 4), (1, 1), (2, 8), (5, 2), (6, 2)):
        recipe = dict(dtype=dtype, width=width, shape=[2, 3], strides=[3, 1], offset=0,
                      storage_elements=6, physical_hex=(b"\0" * (width * 6)).hex())
        handle = run.call([s.create(run.wire, recipe)], label=f"create-dtype-{dtype}")[0]["value"]
        wrong.append(handle)
        for action in fixtures.ACTIONS:
            reject(f"dtype-{dtype}-left-{action}", [operation(action, handle, right)], 7)
            reject(f"dtype-{dtype}-right-{action}", [operation(action, left, handle)], 7)
    mismatch = run.call([s.create(run.wire, fixtures.operand([4], phase=3))], label="create-incompatible")[0]["value"]
    for action in fixtures.ACTIONS:
        reject(f"incompatible-shape-{action}", [operation(action, left, mismatch)], 2)
    reject("late-result-then-bad-handle", [operation(1, left, right), operation(1, left, 0)], 1)
    reject("late-result-then-bad-shape", [operation(1, left, right), operation(1, left, mismatch)], 2)
    reject("late-release-left-then-use", [(147, 1, 5, left), operation(1, left, right)], 1)
    reject("late-release-right-then-use", [(147, 1, 5, right), operation(1, left, right)], 1)
    after = run.observer.Memory(run.owner("inputs-after-all-refusals")["bytes"])
    for handle, expected in witnesses.items():
        s.need(run.observer.source_witness(after, handle) == expected, "entire surviving source unchanged")
    run.call([(147, 1, 5, h) for h in [left, right, *wrong, mismatch]], label="refusal-cleanup")
    run.observer.Memory(run.owner("refusals-reclaimed")["bytes"]).population([], [])
    s.need(count == 33, "complete fixed refusal population")
    return count


def retained_views(run):
    calls = 0
    for rank in (0, 1, 4, 8, 64):
        recipe = fixtures.operand(fixtures.base_shape(rank), phase=rank % 12)
        root = run.call([s.create(run.wire, recipe)], label=f"view-r{rank}-root")[0]["value"]
        view = run.call([(159, 1, 1, root, 0, max(0, rank - 1), 0, 0)], label=f"view-r{rank}-transpose")[0]["value"]
        expected_recipe = dict(recipe, shape=list(recipe["shape"]), strides=list(recipe["strides"]))
        if rank:
            for name in ("shape", "strides"):
                expected_recipe[name][0], expected_recipe[name][-1] = expected_recipe[name][-1], expected_recipe[name][0]
        run.call([(147, 1, 5, root)], label=f"view-r{rank}-release-public-root")
        memory = run.observer.Memory(run.owner(f"view-r{rank}-retained-root")["bytes"])
        memory.population([root, view], [view])
        view_before = run.observer.source_witness(memory, view)
        source = memory.tensor(view)
        s.need(source["is_view"] and source["base_handle"] == root, "actual private root retained by view")
        outputs = []
        for action in fixtures.ACTIONS:
            rows = run.call([operation(action, view, view), (147, 1, 2, run.wire.reference(1)),
                             (147, 1, 3, run.wire.reference(1))], label=f"view-r{rank}-binary-{action}")
            handle = rows[0]["value"]
            after = run.observer.Memory(run.owner(f"view-r{rank}-result-{action}")["bytes"])
            expected = fixtures.expected(dict(left=expected_recipe, right=expected_recipe), action)
            actual = native.observe(after, handle, expected, rows[1], rows[2])
            s.need(actual["storage"] != source["storage"] and actual["version_handle"] != source["version_handle"],
                   "arithmetic from retained view owns its result")
            s.need(run.observer.source_witness(after, view) == view_before, "entire view unchanged by arithmetic")
            outputs.append(handle)
            after.population([root, view, *outputs], [view, *outputs])
            calls += 1
        run.call([(147, 1, 5, view)], label=f"view-r{rank}-release-last-view")
        run.observer.Memory(run.owner(f"view-r{rank}-root-reclaimed")["bytes"]).population(outputs, outputs)
        for action, handle in zip(fixtures.ACTIONS, outputs):
            rows = run.call([(147, 1, 2, handle), (147, 1, 3, handle)], label=f"view-r{rank}-surviving-{action}")
            after = run.observer.Memory(run.owner(f"view-r{rank}-surviving-owner-{action}")["bytes"])
            native.observe(after, handle, fixtures.expected(dict(left=expected_recipe, right=expected_recipe), action), *rows)
        run.call([(147, 1, 5, h) for h in outputs], label=f"view-r{rank}-cleanup")
        run.observer.Memory(run.owner(f"view-r{rank}-reclaimed")["bytes"]).population([], [])
    return calls


def allocation_failure(run):
    template = dict(dtype=4, width=8, strides=[0, 0], offset=0, storage_elements=1,
                    physical_hex=(0x3ff0000000000000).to_bytes(8, "little").hex())
    left, right = dict(template, shape=[4096, 1]), dict(template, shape=[1, 4096])
    handles = [row["value"] for row in run.call([s.create(run.wire, left), s.create(run.wire, right)], label="oom-tiny-operands")]
    for action in fixtures.ACTIONS:
        run.call([operation(action, *handles)], label=f"oom-128MiB-output-{action}", error=3)
    run.call([(147, 1, 5, h) for h in handles], label="oom-release-operands")
    run.observer.Memory(run.owner("oom-no-leak")["bytes"]).population([], [])
    native.execute(run, fixtures.cases()[0], 0)
    return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    s.need(__debug__, "assertions enabled")
    s.pin_helpers()
    binder = module(HERE / "build_binding.py", "f64_division_control_build")
    bound = binder.bind_build(args.build_report.resolve(), args.binary.resolve())
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "f64_division_control_wire")
    observer = s.load("tests/rankn_views/observer.py", "f64_division_control_owner")
    storage = s.load("tests/rankn_views/owner_cas.py", "f64_division_control_storage")
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {str(p.relative_to(REPO)): s.sha(p.read_bytes())
               for p in [HERE / name for name in ("controls.py", "controls_replay.py", "native.py", "cases.py", "oracle.py", "build_binding.py")]}
    sources.update(s.PINS)
    sources["tests/rankn_f64_binary_v1/cases.py"] = s.sha((REPO / "tests/rankn_f64_binary_v1/cases.py").read_bytes())
    sources["tests/rankn_f64_binary_v1/oracle.py"] = s.sha((REPO / "tests/rankn_f64_binary_v1/oracle.py").read_bytes())
    for relative in ("tests/rankn_index_views/support.py", "tests/rankn_shape_views/native_replay.py"):
        sources[relative] = s.sha((REPO / relative).read_bytes())
    s.save(args.output / "inputs.json", dict(build=bound, sources=sources))
    cas = storage.Writer(args.output / "owner-cas")
    active = None
    try:
        active = s.Run(args.binary.resolve(), args.output / "controls", cas, wire, observer)
        active.call([], label="initialize")
        count = refusals(active)
        views = retained_views(active)
        first = dict(active.finish(), name=active.path.name)
        active = None
        limited = SimpleNamespace(**{name: getattr(wire, name) for name in ("packet", "parse", "Payload", "reference")},
                                  Session=lambda executable, directory: wire.Session(executable, directory=directory, address_limit=56 << 20))
        active = s.Run(args.binary.resolve(), args.output / "resources", cas, limited, observer)
        active.call([], label="initialize")
        limits = Path(f"/proc/{active.session.pid}/limits").read_bytes()
        (active.path / "child-limits.txt").write_bytes(limits)
        line = next(row for row in limits.decode().splitlines() if row.startswith("Max address space"))
        s.need(line.split()[-3:-1] == [str(56 << 20)] * 2, "actual post-response child RLIMIT_AS")
        oom = allocation_failure(active)
        second = dict(active.finish(), name=active.path.name)
        active = None
        for relative, digest in sources.items():
            s.need(s.sha((REPO / relative).read_bytes()) == digest, "control source unchanged")
        s.need(binder.bind_build(args.build_report.resolve(), args.binary.resolve()) == bound, "complete cold build unchanged")
        report = dict(status="PASS_F64_DIVISION_PROTOCOL_VIEW_AND_RESOURCE_CONTROLS", build=bound,
                      refusal_transactions=count, retained_view_binary_calls=views, real_oom_refusals=oom,
                      small_recovery_binary_calls=1, resource_recovery_is_same_request=False,
                      sessions=[first, second], owner_cas=cas.report(), native_executed=True,
                      resource_limits_sha256=s.sha(limits),
                      torch_executed=False, full_pytorch_rewrite_complete=False)
        s.save(args.output / "report.json", report)
        print(json.dumps({k: v for k, v in report.items() if k not in ("sessions", "owner_cas", "build")}, sort_keys=True))
    except BaseException:
        if active is not None:
            active.failure()
        s.save(args.output / "failure.json", dict(status="FAIL_F64_DIVISION_CONTROLS", traceback=traceback.format_exc()))
        raise


if __name__ == "__main__":
    main()
