# Recovery ai395-v1: original complete controller, only build selection and the
# explicit six old constructor refusals replaced by original positive unary cases.
#!/usr/bin/env python3
"""Exercise both float families, unchanged refusal/view/OOM checks and mixed transactions."""
import argparse
import json
from pathlib import Path
import traceback
from types import SimpleNamespace
import importlib.util

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), value.__dict__)
    return value


import argparse
import importlib.util
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("float_complete_adapters", HERE / "adapters.py")
a = importlib.util.module_from_spec(spec)
exec(compile((HERE / "adapters.py").read_bytes(), str(HERE / "adapters.py"), "exec"), a.__dict__)

q = None


def mixed(run):
    s = q.module(HERE.parent / "rankn_index_views/support.py", "mixed_support")
    def operand(dtype, width, shape, strides, bits):
        count = 6 if shape else 1
        return dict(dtype=dtype, width=width, shape=shape, strides=strides, offset=0,
                    storage_elements=count, physical_hex=(bits.to_bytes(width, "little") * count).hex())
    recipes = [operand(0, 4, [2, 3], [3, 1], 0x41000000), operand(0, 4, [], [], 0x40000000),
               operand(4, 8, [2, 3], [3, 1], 0x4020000000000000), operand(4, 8, [], [], 0x4000000000000000)]
    inputs = [row["value"] for row in run.call([s.create(run.wire, row) for row in recipes], label="mixed-create")]
    before = run.observer.Memory(run.owner("mixed-inputs")["bytes"])
    before.population(inputs, inputs)
    operations = [(164, 1, 0, 0x41200000), (165, 1, 2, 0x4024000000000000),
                  (167, 1, 0, 0x40800000), (166, 1, 2, 0x4010000000000000),
                  (164, 2, 0, 0x40c00000), (165, 2, 2, 0x4018000000000000),
                  (164, 3, 0, 0x41800000), (165, 3, 2, 0x4030000000000000),
                  (169, 1, 0, 0xc1000000), (170, 1, 2, 0xc020000000000000),
                  (169, 2, 0, 0x41000000), (170, 2, 2, 0x4020000000000000),
                  (169, 3, 0, 0x3f800000), (170, 3, 2, 0x3ff0000000000000)]
    commands = [(opcode, 1, action, inputs[side], 0 if opcode in (169, 170) else inputs[side + 1], 0, 0, 0)
                for opcode, action, side, bits in operations]
    outputs = [row["value"] for row in run.call(commands, label="mixed-fourteen-operations-one-transaction")]
    memory = run.observer.Memory(run.owner("mixed-results")["bytes"])
    memory.population(inputs + outputs, inputs + outputs)
    storage, versions = set(), set()
    for handle, (_, _, side, bits) in zip(outputs, operations):
        value = memory.tensor(handle)
        width, dtype = (4, 0) if side == 0 else (8, 4)
        s.need(value["dtype"] == dtype and value["width"] == width and value["shape"] == [2, 3]
               and value["strides"] == [3, 1] and value["numel"] == 6 and value["offset"] == 0
               and value["storage_bytes"] == 6 * width and value["version"] == 0
               and not value["is_view"] and not value["requires_grad"], "complete mixed output geometry")
        s.need(value["physical_hex"] == value["logical_hex"] == (bits.to_bytes(width, "little") * 6).hex(), "exact mixed output words")
        s.need(value["storage"] not in storage and value["version_handle"] not in versions, "independent output ownership")
        storage.add(value["storage"])
        versions.add(value["version_handle"])
    for handle in inputs:
        s.need(run.observer.source_witness(memory, handle) == run.observer.source_witness(before, handle), "unchanged mixed inputs")
    for first, second in ((commands[0], (166, 1, 1, run.wire.reference(1), inputs[3], 0, 0, 0)),
                          (commands[1], (167, 1, 1, run.wire.reference(1), inputs[1], 0, 0, 0))):
        run.call([first, second], label="mixed-late-dtype-rollback-" + str(first[0]), error=7)
    run.call([(147, 1, 5, h) for h in inputs], label="mixed-release-inputs")
    after = run.observer.Memory(run.owner("mixed-outputs-survive")["bytes"])
    after.population(outputs, outputs)
    for handle in outputs:
        s.need(run.observer.source_witness(memory, handle) == run.observer.source_witness(after, handle), "outputs survive both input dtypes")
    run.call([(147, 1, 5, h) for h in outputs], label="mixed-release-outputs")
    run.observer.Memory(run.owner("mixed-reclaimed")["bytes"]).population([], [])
    return dict(calls=14, output_words=84, cross_dtype_rollback_transactions=2)


EMPTY_ROWS = []
PROFILE = None
UNARY_REFERENCE = None

def transition():
    return dict(historical_constructor_refusals_superseded=6, constructor_successes=6,
                empty_unary_calls=18, other_original_control_domain_changes=[],
                changed_cases=[dict(id=name, old_error=2, new_error=0)
                               for name in q.UNARY_CONSTRUCTION_BOUNDARIES])

def empty_successes(run):
    global EMPTY_ROWS
    native,unused,inventory=q.inputs("unary")
    reader=a.load(HERE.parent/"rankn_float_unary_v1/read_reference.py","empty_original_reference")
    reference_report,reference_rows=reader.read(UNARY_REFERENCE)
    join=a.load(a.CORE/"compare_reference.py","empty_original_snapshots")
    samples=native.fixtures.cases()
    selected=[(index,row) for index,row in enumerate(samples) if row["id"] in q.UNARY_CONSTRUCTION_BOUNDARIES]
    q.need(len(reference_rows)==570 and [row["id"] for index,row in selected]==list(q.UNARY_CONSTRUCTION_BOUNDARIES),
           "all six exact original constructor recipes")
    EMPTY_ROWS=[]
    for index,sample in selected:
        expected=reference_rows[index]
        q.need(join.typed_equal(expected["input"],sample)
               and expected["input_sha256"]==native.fixtures.digest(sample)
               and len(expected["calls"])==3,"same original empty input and reference index")
        row=native.execute(run,sample,index)
        for action,call in enumerate(expected["calls"],1):
            q.need(call["action"]==action and call["operation"]==native.fixtures.ACTIONS[action],"original unary operation")
            join.compare_snapshots(row["outputs"][str(action)],call["snapshot"])
        EMPTY_ROWS.append(row)
    return len(EMPTY_ROWS)

def context(build_report, binary):
    a.fixed_reference("unary", UNARY_REFERENCE)
    parent, unused, inventory = q.inputs("f32_div")
    inventory.update(q.inputs("f64_div")[2])
    inventory.update(q.inputs("unary")[2])
    inventory["tests/rankn_float_complete_v1/controls.py"] = q.sha(Path(__file__).read_bytes())
    binder = a.binding(PROFILE)
    bound = binder.bind_build(build_report, binary)
    return parent.s, inventory, bound


def run(binary, build_report, output):
    s, inventory, bound = context(build_report, binary)
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "mixed_live_wire")
    observer = s.load("tests/rankn_views/observer.py", "mixed_live_owner")
    storage = s.load("tests/rankn_views/owner_cas.py", "mixed_live_store")
    output.mkdir(parents=True, exist_ok=False)
    q.retain_sources(output, inventory)
    s.save(output / "inputs.json", dict(build=bound, sources=inventory))
    cas, sessions, results, active = storage.Writer(output / "owner-cas"), [], {}, None
    try:
        for dtype in ("f32", "f64"):
            checker = module(HERE.parent / ("rankn_" + dtype + "_division_v1/controls.py"), dtype + "_original_controls")
            active = s.Run(binary, output / (dtype + "-controls"), cas, wire, observer)
            active.call([], label="initialize")
            refused, views = checker.refusals(active), checker.retained_views(active)
            sessions.append(dict(active.finish(), name=active.path.name))
            active = None
            limited = SimpleNamespace(**{key: getattr(wire, key) for key in ("packet", "parse", "Payload", "reference")},
                Session=lambda executable, directory: wire.Session(executable, directory=directory, address_limit=56 << 20))
            active = s.Run(binary, output / (dtype + "-resources"), cas, limited, observer)
            active.call([], label="initialize")
            limits = Path(f"/proc/{active.session.pid}/limits").read_bytes()
            (active.path / "child-limits.txt").write_bytes(limits)
            line = next(row for row in limits.decode().splitlines() if row.startswith("Max address space"))
            s.need(line.split()[-3:-1] == [str(56 << 20)] * 2, "actual child 56MiB soft/hard limits")
            oom = checker.allocation_failure(active)
            sessions.append(dict(active.finish(), name=active.path.name))
            active = None
            s.need((refused, views, oom) == (33, 5, 1), "complete original per-dtype controls")
            results[dtype] = dict(refusal_transactions=refused, retained_view_calls=views,
                                  real_oom_refusals=oom, limits_sha256=s.sha(limits))
        unary = module(HERE.parent / "rankn_float_unary_v1/controls.py", "original_unary_controls")
        active = s.Run(binary, output / "unary-controls", cas, wire, observer)
        active.call([], label="initialize")
        refused = unary.refusals(active)
        boundaries = empty_successes(active)
        views = unary.retained_views(active)
        sessions.append(dict(active.finish(), name=active.path.name))
        active = None
        limited = SimpleNamespace(**{key: getattr(wire, key) for key in ("packet", "parse", "Payload", "reference")},
            Session=lambda executable, directory: wire.Session(executable, directory=directory, address_limit=56 << 20))
        active = s.Run(binary, output / "unary-resources", cas, limited, observer)
        active.call([], label="initialize")
        limits = Path(f"/proc/{active.session.pid}/limits").read_bytes()
        (active.path / "child-limits.txt").write_bytes(limits)
        line = next(row for row in limits.decode().splitlines() if row.startswith("Max address space"))
        s.need(line.split()[-3:-1] == [str(56 << 20)] * 2, "actual unary child56MiB limits")
        oom = unary.allocation_failure(active)
        sessions.append(dict(active.finish(), name=active.path.name))
        active = None
        s.need((refused, boundaries, views, oom) == (76, 6, 30, 6), "all original unary controls")
        results["unary"] = dict(refusal_transactions=refused, constructor_successes=boundaries,
            retained_view_calls=views, real_oom_refusals=oom, limits_sha256=s.sha(limits))
        active = s.Run(binary, output / "mixed", cas, wire, observer)
        active.call([], label="initialize")
        results["mixed"] = mixed(active)
        sessions.append(dict(active.finish(), name=active.path.name))
        active = None
        s.need(context(build_report, binary)[1:] == (inventory, bound), "all source and build bytes unchanged")
        report = dict(status="PASS_SHARED_FLOAT_COMPLETE_CONTROLS", build=bound, results=results,
            domain_transition=transition(), constructor_success_case_records=list(EMPTY_ROWS),
            successor_adapter=a.scope(PROFILE,"controls"),
            sessions=sessions, owner_cas=cas.report(), native_executed=True, torch_executed=False,
            full_pytorch_rewrite_complete=False, resource_recovery_is_same_request=False)
        s.save(output / "report.json", report)
        return report
    except BaseException:
        if active is not None:
            active.failure()
        s.save(output / "failure.json", dict(status="FAIL_SHARED_FLOAT_COMPLETE_CONTROLS", traceback=traceback.format_exc()))
        raise


def replay(execution, build_report):
    s, inventory, bound = context(build_report, build_report.parent / "heptatorch")
    report = json.loads((execution / "report.json").read_bytes())
    inputs = json.loads((execution / "inputs.json").read_bytes())
    s.need(report["status"] == "PASS_SHARED_FLOAT_COMPLETE_CONTROLS" and report["native_executed"] is True
           and report["torch_executed"] is False and report["full_pytorch_rewrite_complete"] is False
           and report["resource_recovery_is_same_request"] is False, "exact limited claims")
    s.need(inputs["sources"] == inventory and inputs["build"] == report["build"], "complete original sources and selected build")
    for key, value in bound.items():
        if key != "report_path":
            s.need(inputs["build"][key] == value, "same exact complete native build")
    for path, digest in inventory.items():
        s.need(q.sha((execution / "producer" / path).read_bytes()) == digest, "original checker bytes retained")
    wire = module(HERE.parent / "rankn_shape_views/native_replay.py", "mixed_independent_wire")
    observer = module(HERE.parent / "rankn_views/observer.py", "mixed_replay_owner")
    storage = module(HERE.parent / "rankn_views/owner_cas.py", "mixed_replay_store")
    adapter = module(HERE.parent / "rankn_f64_division_v1/controls_replay.py", "mixed_original_replay_adapter")
    cas = storage.Reader(execution / "owner-cas")
    names = ["f32-controls", "f32-resources", "f64-controls", "f64-resources", "unary-controls", "unary-resources", "mixed"]
    s.need([row["name"] for row in report["sessions"]] == names, "all seven native processes in order")
    frames = owners = cumulative = 0
    for name, process in zip(names, report["sessions"]):
        session = wire.Session(execution / name, bound, cas, observer, process)
        active = adapter.Retained(session, wire, observer)
        active.call([], label="initialize")
        if name == "mixed":
            s.need(mixed(active) == report["results"]["mixed"], "all mixed operations and late refusals")
        elif name.startswith("unary-"):
            checker = module(HERE.parent / "rankn_float_unary_v1/controls.py", "unchanged_unary_replay_controls")
            result = report["results"]["unary"]
            if name.endswith("-controls"):
                s.need(checker.refusals(active) == result["refusal_transactions"] == 76, "all original unary refusals")
                s.need(empty_successes(active) == result["constructor_successes"] == 6, "six original constructor boundaries")
                s.need(checker.retained_views(active) == result["retained_view_calls"] == 30, "all original unary view calls")
            else:
                limits = (execution / name / "child-limits.txt").read_bytes()
                s.need(s.sha(limits) == result["limits_sha256"], "complete unary child limits")
                line = next(row for row in limits.decode().splitlines() if row.startswith("Max address space"))
                s.need(line.split()[-3:-1] == [str(56 << 20)] * 2, "actual unary56MiB limit")
                s.need(checker.allocation_failure(active) == result["real_oom_refusals"] == 6, "six actual unary OOM and recovery calls")
        else:
            dtype, kind = name.split("-")
            checker = module(HERE.parent / ("rankn_" + dtype + "_division_v1/controls.py"), dtype + "_original_replayed_controls")
            result = report["results"][dtype]
            if kind == "controls":
                s.need(checker.refusals(active) == result["refusal_transactions"] == 33, "all original refusals")
                s.need(checker.retained_views(active) == result["retained_view_calls"] == 5, "all retained roots")
            else:
                limits = (execution / name / "child-limits.txt").read_bytes()
                s.need(s.sha(limits) == result["limits_sha256"], "complete child limits bytes")
                line = next(row for row in limits.decode().splitlines() if row.startswith("Max address space"))
                s.need(line.split()[-3:-1] == [str(56 << 20)] * 2, "actual captured resource limits")
                s.need(checker.allocation_failure(active) == result["real_oom_refusals"] == 1, "actual OOM and same-process later recovery")
        session.finish()
        frames += session.at
        owners += session.owner_at
        cumulative += sum(row["length"] for row in session.owners)
    s.need({p.stem for p in (execution / "owner-cas/owners").iterdir()} == cas.used_owners
           and {p.stem for p in (execution / "owner-cas/blocks").iterdir()} == cas.used_blocks, "every physical Owner block consumed")
    s.need(report["owner_cas"]["actual_observations"] == owners
           and report["owner_cas"]["cumulative_raw_bytes"] == cumulative, "complete observed Owner population")
    q.need(report["domain_transition"] == transition() and report["constructor_success_case_records"] == EMPTY_ROWS, "explicit six positive cases fully replayed")
    return dict(status="PASS_SHARED_FLOAT_COMPLETE_CONTROLS_PHYSICAL_REPLAY", frames=frames,
        domain_transition=transition(), constructor_success_case_records=list(EMPTY_ROWS),
        successor_adapter=a.scope(PROFILE,"controls"),
        owner_observations=owners, results=report["results"], build=bound, native_executed=False,
        torch_executed=False, full_pytorch_rewrite_complete=False,
        all_original_frames_and_owners_consumed=True, resource_recovery_is_same_request=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--unary-reference", type=Path, required=True)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--replay", type=Path)
    parser.add_argument("--build-report", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    global q, PROFILE, UNARY_REFERENCE
    PROFILE = args.profile
    UNARY_REFERENCE = args.unary_reference.resolve()
    q = a.core(PROFILE)
    q.need(__debug__ and ((args.binary is None) != (args.replay is None)), "choose real execution or replay")
    if args.binary is not None:
        report = run(args.binary.resolve(), args.build_report.resolve(), args.output.resolve())
    else:
        report = replay(args.replay.resolve(), args.build_report.resolve())
        with args.output.open("x") as out:
            out.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("sessions", "owner_cas")}, sort_keys=True))


if __name__ == "__main__":
    main()
