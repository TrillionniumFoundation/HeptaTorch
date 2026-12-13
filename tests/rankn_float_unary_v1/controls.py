#!/usr/bin/env python3
"""Execute dtype/protocol rollback, retained-root views and real unary allocation failures."""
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


native = module(HERE / "native.py", "unary_control_checks")
scope = module(HERE / "scope.py", "unary_control_scope")
s, fixtures = native.s, native.fixtures


def operation(dtype, action, source):
    return (fixtures.DTYPES[dtype][2], 1, action, source, 0, 0, 0, 0)


def refusals(run):
    count = 0
    def reject(label, commands, status):
        nonlocal count
        run.call(commands, label=label, error=status)
        count += 1
    for dtype in fixtures.DTYPES:
        label = f"dtype{dtype}"
        recipe = fixtures.operand(dtype, [2, 3], phase=1)
        source = run.call([s.create(run.wire, recipe)], label=label + "-input")[0]["value"]
        first = run.observer.Memory(run.owner(label + "-created")["bytes"])
        witness = run.observer.source_witness(first, source)
        tensor = first.tensor(source)
        for field, values in ((1, (0, 2, s.MASK)), (2, (0, 4, s.MASK)),
                              (4, (1, s.MASK)), (5, (1, s.MASK)), (6, (1, s.MASK)), (7, (1, s.MASK))):
            for value in values:
                command = list(operation(dtype, 1, source))
                command[field] = value
                reject(label + f"-invalid-word{field}-{value}", [command], 7)
        for number, handle in enumerate((0, s.MASK, tensor["storage"], tensor["version_handle"], tensor["geometry_hold"], run.wire.reference(1))):
            reject(label + f"-invalid-handle{number}", [operation(dtype, 1, handle)], 1)
        stale = run.call([s.create(run.wire, recipe)], label=label + "-create-stale")[0]["value"]
        run.call([(147, 1, 5, stale)], label=label + "-release-stale")
        reject(label + "-stale", [operation(dtype, 1, stale)], 1)
        for wrong_dtype, width in ((0, 4), (1, 1), (2, 8), (4, 8), (5, 2), (6, 2)):
            if wrong_dtype == dtype:
                continue
            wrong = dict(dtype=wrong_dtype, width=width, shape=[2, 3], strides=[3, 1], offset=0,
                         storage_elements=6, physical_hex=(b"\0" * (6 * width)).hex())
            handle = run.call([s.create(run.wire, wrong)], label=label + f"-wrong-dtype{wrong_dtype}-create")[0]["value"]
            for action in fixtures.ACTIONS:
                reject(label + f"-wrong-dtype{wrong_dtype}-action{action}", [operation(dtype, action, handle)], 7)
            run.call([(147, 1, 5, handle)], label=label + f"-wrong-dtype{wrong_dtype}-release")
        reject(label + "-late-output-then-error", [operation(dtype, 1, source), operation(dtype, 4, source)], 7)
        reject(label + "-late-release-then-use", [(147, 1, 5, source), operation(dtype, 1, source)], 1)
        after = run.observer.Memory(run.owner(label + "-after-refusals")["bytes"])
        s.need(run.observer.source_witness(after, source) == witness, "all source bytes unchanged across every rejection")
        run.call([(147, 1, 5, source)], label=label + "-release")
        run.observer.Memory(run.owner(label + "-reclaimed")["bytes"]).population([], [])
    s.need(count == 76, "all 76 fixed protocol/dtype/rollback refusals")
    return count


def constructor_boundaries(run):
    rows = [row for row in fixtures.cases() if row["id"] in scope.CONSTRUCTION_BOUNDARIES]
    s.need([row["id"] for row in rows] == list(scope.CONSTRUCTION_BOUNDARIES), "all exact original huge-empty inputs retained")
    for row in rows:
        run.call([s.create(run.wire, row["input"])], label="open-constructor-boundary-" + row["id"], error=2)
    return len(rows)


def retained_views(run):
    calls = 0
    for dtype in fixtures.DTYPES:
        for rank in (0, 1, 4, 8, 64):
            label = f"view-f{fixtures.DTYPES[dtype][0] * 8}-r{rank}"
            recipe = fixtures.operand(dtype, fixtures.base_shape(rank), phase=rank)
            root = run.call([s.create(run.wire, recipe)], label=label + "-root")[0]["value"]
            view = run.call([(159, 1, 1, root, 0, max(0, rank - 1), 0, 0)], label=label + "-transpose")[0]["value"]
            expected_recipe = dict(recipe, shape=list(recipe["shape"]), strides=list(recipe["strides"]))
            if rank:
                for key in ("shape", "strides"):
                    expected_recipe[key][0], expected_recipe[key][-1] = expected_recipe[key][-1], expected_recipe[key][0]
            run.call([(147, 1, 5, root)], label=label + "-release-public-root")
            memory = run.observer.Memory(run.owner(label + "-private-root")["bytes"])
            memory.population([root, view], [view])
            before = run.observer.source_witness(memory, view)
            source = memory.tensor(view)
            s.need(source["is_view"] and source["base_handle"] == root, "actual live view retains private root")
            outputs = []
            for action in fixtures.ACTIONS:
                rows = run.call([operation(dtype, action, view), (147, 1, 2, run.wire.reference(1)),
                                 (147, 1, 3, run.wire.reference(1))], label=label + f"-unary{action}")
                handle = rows[0]["value"]
                after = run.observer.Memory(run.owner(label + f"-output{action}")["bytes"])
                actual = native.observe(after, handle, fixtures.expected(expected_recipe, action), rows[1], rows[2])
                s.need(actual["storage"] != source["storage"] and actual["version_handle"] != source["version_handle"],
                       "retained-view unary result owns Storage/Version")
                s.need(run.observer.source_witness(after, view) == before, "entire view unchanged")
                outputs.append(handle)
                after.population([root, view, *outputs], [view, *outputs])
                calls += 1
            run.call([(147, 1, 5, view)], label=label + "-release-last-view")
            run.observer.Memory(run.owner(label + "-root-reclaimed")["bytes"]).population(outputs, outputs)
            for action, handle in zip(fixtures.ACTIONS, outputs):
                rows = run.call([(147, 1, 2, handle), (147, 1, 3, handle)], label=label + f"-survives{action}")
                after = run.observer.Memory(run.owner(label + f"-surviving{action}")["bytes"])
                native.observe(after, handle, fixtures.expected(expected_recipe, action), *rows)
            run.call([(147, 1, 5, handle) for handle in outputs], label=label + "-cleanup")
            run.observer.Memory(run.owner(label + "-all-reclaimed")["bytes"]).population([], [])
    s.need(calls == 30, "ten retained-root views and thirty actual unary calls")
    return calls


def allocation_failure(run):
    count = 0
    for dtype in fixtures.DTYPES:
        width = fixtures.DTYPES[dtype][0]
        unit = 0x3f800000 if dtype == 0 else 0x3ff0000000000000
        recipe = dict(dtype=dtype, width=width, shape=[4096, 4096], strides=[0, 0], offset=0,
                      storage_elements=1, physical_hex=unit.to_bytes(width, "little").hex())
        source = run.call([s.create(run.wire, recipe)], label=f"oom-dtype{dtype}-tiny-storage")[0]["value"]
        for action in fixtures.ACTIONS:
            run.call([operation(dtype, action, source)], label=f"oom-dtype{dtype}-action{action}", error=3)
            count += 1
        run.call([(147, 1, 5, source)], label=f"oom-dtype{dtype}-release")
        run.observer.Memory(run.owner(f"oom-dtype{dtype}-reclaimed")["bytes"]).population([], [])
        sample = next(row for row in fixtures.cases() if row["input"]["dtype"] == dtype)
        native.execute(run, sample, 0)
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    s.need(__debug__, "assertions enabled")
    s.pin_helpers()
    binder = module(HERE / "build_binding.py", "f64_control_build")
    bound = binder.bind_build(args.build_report.resolve(), args.binary.resolve())
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "f64_control_wire")
    observer = s.load("tests/rankn_views/observer.py", "f64_control_owner")
    storage = s.load("tests/rankn_views/owner_cas.py", "f64_control_storage")
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {str(p.relative_to(REPO)): s.sha(p.read_bytes())
               for p in [HERE / name for name in ("controls.py", "controls_replay.py", "native.py", "cases.py", "scope.py", "build_binding.py")]}
    sources.update(s.PINS)
    for relative in ("tests/rankn_index_views/support.py", "tests/rankn_shape_views/native_replay.py"):
        sources[relative] = s.sha((REPO / relative).read_bytes())
    s.save(args.output / "inputs.json", dict(build=bound, sources=sources))
    cas = storage.Writer(args.output / "owner-cas")
    active = None
    try:
        active = s.Run(args.binary.resolve(), args.output / "controls", cas, wire, observer)
        active.call([], label="initialize")
        count = refusals(active)
        boundaries = constructor_boundaries(active)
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
        report = dict(status="PASS_FLOAT_UNARY_PROTOCOL_VIEW_AND_RESOURCE_CONTROLS", build=bound,
                      refusal_transactions=count, constructor_domain_refusals=boundaries,
                      open_constructor_boundaries=list(scope.CONSTRUCTION_BOUNDARIES), retained_view_unary_calls=views, real_oom_refusals=oom,
                      small_recovery_unary_calls=6, resource_recovery_is_same_request=False,
                      sessions=[first, second], owner_cas=cas.report(), native_executed=True,
                      resource_limits_sha256=s.sha(limits),
                      torch_executed=False, full_pytorch_rewrite_complete=False)
        s.save(args.output / "report.json", report)
        print(json.dumps({k: v for k, v in report.items() if k not in ("sessions", "owner_cas", "build")}, sort_keys=True))
    except BaseException:
        if active is not None:
            active.failure()
        s.save(args.output / "failure.json", dict(status="FAIL_FLOAT_UNARY_CONTROLS", traceback=traceback.format_exc()))
        raise


if __name__ == "__main__":
    main()
