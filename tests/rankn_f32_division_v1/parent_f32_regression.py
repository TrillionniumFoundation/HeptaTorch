#!/usr/bin/env python3
"""Run all unchanged F32 cases on the exact F32_DIVISION successor and replay all bytes.

The parent native.py execute function and cases.py are imported byte-for-byte.
Only candidate binding and outer collection select the new1531 image. No old
numeric, lifetime, ownership, framing, or EOF predicate is altered.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PARENT = HERE.parent / "rankn_f32_binary"
PINS = {
    "native.py": "6a16351d1209538328504ea49b1de097ec222a5684a7981f8e0298661a6d6196",
    "cases.py": "49a1ab227f6539ac903783930fd494ef273edb3d51f652c0558a5b8cf85d29c9",
    "native_replay.py": "1e559bf2436b50c1f912663a3c51161f61781607d34a61449ab52fac0b0eb8ff",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), value.__dict__)
    return value


def inputs():
    for name, digest in PINS.items():
        need(sha((PARENT / name).read_bytes()) == digest, "entire original F32 file " + name)
    parent = module(PARENT / "native.py", "unchanged_f32_binary_parent1531")
    parent.s.pin_helpers()
    samples = parent.fixtures.cases()
    need(len(samples) == 496 and parent.fixtures.digest(samples)
         == "9b4d58453fe1db364027065f37ad00b0443558342d9c5e4de7d6d10b61908bc7", "entire original F32 population")
    inventory = dict(parent.s.PINS)
    inventory.update({"tests/rankn_f32_binary/" + name: digest for name, digest in PINS.items()})
    for relative in ("tests/rankn_f32_division_v1/parent_f32_regression.py", "tests/rankn_f32_division_v1/build_binding.py",
                     "tests/rankn_index_views/support.py", "tests/rankn_shape_views/native_replay.py"):
        inventory[relative] = sha((REPO / relative).read_bytes())
    return parent, samples, inventory


def run(binary, build_report, output):
    parent, samples, inventory = inputs()
    s = parent.s
    binder = module(HERE / "build_binding.py", "parent_f32_new_candidate_binding")
    bound = binder.bind_build(build_report, binary)
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "parent_f32_live_wire")
    observer = s.load("tests/rankn_views/observer.py", "parent_f32_physical_owner")
    storage = s.load("tests/rankn_views/owner_cas.py", "parent_f32_cas")
    output.mkdir(parents=True, exist_ok=False)
    s.save(output / "inputs.json", dict(build=bound, source_files=inventory, case_population_sha256=parent.fixtures.digest(samples)))
    cas = storage.Writer(output / "owner-cas")
    active, completed, sessions = None, 0, []
    try:
        with (output / "cases.jsonl").open("x") as records:
            for number, sample in enumerate(samples):
                if active is None:
                    active = s.Run(binary, output / f"batch-{len(sessions):04d}", cas, wire, observer)
                    active.call([], label="initialize")
                row = parent.execute(active, sample, number)
                row["session"] = active.path.name
                records.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
                records.flush()
                completed += 1
                if completed % 16 == 0:
                    sessions.append(dict(active.finish(), name=active.path.name))
                    active = None
            if active is not None:
                sessions.append(dict(active.finish(), name=active.path.name))
                active = None
        need(completed == 496 and len(sessions) == 31, "all original cases and children")
        need(inputs()[2] == inventory and binder.bind_build(build_report, binary) == bound, "all sources and cold build unchanged")
        report = dict(status="PASS_ALL496_PARENT_F32_ON_F32_DIVISION_1531", build=bound, cases=completed,
                      calls=3 * completed, sessions=sessions, owner_cas=cas.report(),
                      parent_case_checker_unchanged=True, parent_input_population_unchanged=True,
                      native_executed=True, torch_executed=False, full_pytorch_rewrite_complete=False)
        s.save(output / "report.json", report)
        return report
    except BaseException:
        if active is not None:
            active.failure()
        s.save(output / "failure.json", dict(status="FAIL_PARENT_F32_ON_F32_DIVISION", completed=completed, traceback=traceback.format_exc()))
        raise


def replay(execution, build_report):
    parent, samples, inventory = inputs()
    old = json.loads((execution / "inputs.json").read_bytes())
    report = json.loads((execution / "report.json").read_bytes())
    need(old["source_files"] == inventory and old["case_population_sha256"] == parent.fixtures.digest(samples), "entire executed input/source inventory")
    binder = module(HERE / "build_binding.py", "parent_f32_replay_build")
    bound = binder.bind_build(build_report, build_report.parent / "heptatorch")
    need(old["build"] == report["build"], "selected original build receipt")
    for key in bound:
        if key != "report_path":
            need(bound[key] == old["build"][key], "exact F32_DIVISION candidate cold build")
    wire = module(HERE.parent / "rankn_shape_views/native_replay.py", "parent_f32_independent_wire")
    observer = module(HERE.parent / "rankn_views/observer.py", "parent_f32_replay_owner")
    storage = module(HERE.parent / "rankn_views/owner_cas.py", "parent_f32_replay_cas")
    # The adapter contains no semantic predicates: it feeds original wire and
    # whole-Owner bytes to the original F32 execute checker without modification.
    adapter = module(PARENT / "native_replay.py", "parent_f32_original_replay_adapter")
    cas = storage.Reader(execution / "owner-cas")
    records = [json.loads(row) for row in (execution / "cases.jsonl").read_bytes().splitlines()]
    need(len(records) == 496 and len(report["sessions"]) == 31, "whole actual parent execution")
    frames = owners = 0
    for batch in range(31):
        session = wire.Session(execution / f"batch-{batch:04d}", bound, cas, observer, report["sessions"][batch])
        session.call([], "initialize")
        for number in range(batch * 16, (batch + 1) * 16):
            row = parent.execute(adapter.RetainedRun(session, wire, observer), samples[number], number)
            row["session"] = session.path.name
            need(row == records[number], "entire original case reconstructed from original wire and Owner")
        session.finish()
        frames += session.at
        owners += session.owner_at
    need(frames == 3503 and owners == 3472, "every original frame and Owner consumed")
    need({p.stem for p in (execution / "owner-cas/owners").iterdir()} == cas.used_owners
         and {p.stem for p in (execution / "owner-cas/blocks").iterdir()} == cas.used_blocks, "entire original CAS consumed")
    need(report["status"] == "PASS_ALL496_PARENT_F32_ON_F32_DIVISION_1531" and report["cases"] == 496 and report["calls"] == 1488
         and report["parent_case_checker_unchanged"] is True and report["parent_input_population_unchanged"] is True
         and report["native_executed"] is True and report["torch_executed"] is False, "unchanged original execution claims")
    return dict(status="PASS_ALL496_PARENT_F32_ON_F32_DIVISION_PHYSICAL_REPLAY", cases=496, calls=1488,
                frames=frames, owner_observations=owners, all_original_parent_predicates_preserved=True,
                all_original_bytes_consumed=True, build=bound, native_executed=False, torch_executed=False,
                full_pytorch_rewrite_complete=False, execution_report_sha256=sha((execution / "report.json").read_bytes()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--replay", type=Path)
    args = parser.parse_args()
    need(__debug__ and ((args.binary is None) != (args.replay is None)), "choose actual native execution or pure replay")
    if args.replay is None:
        result = run(args.binary.resolve(), args.build_report.resolve(), args.output.resolve())
    else:
        result = replay(args.replay.resolve(), args.build_report.resolve())
        with args.output.open("x") as stream:
            stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("sessions", "owner_cas")}, sort_keys=True))


if __name__ == "__main__":
    main()
