#!/usr/bin/env python3
"""Run and replay both unchanged binary parents on exact F64 division1545.

The original F32/F64 native.execute functions, case populations and replay
adapters are imported from SHA-pinned complete files. Only the outer collector
and cold-build selection change. No numeric, lifetime, physical-owner, framing
or EOF predicate in those original case checkers is modified. Each execution
retains complete source originals, fixed inputs, raw traffic and whole Owners.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PINS = {
    "tests/rankn_f32_binary/native.py": "6a16351d1209538328504ea49b1de097ec222a5684a7981f8e0298661a6d6196",
    "tests/rankn_f32_binary/cases.py": "49a1ab227f6539ac903783930fd494ef273edb3d51f652c0558a5b8cf85d29c9",
    "tests/rankn_f32_binary/native_replay.py": "1e559bf2436b50c1f912663a3c51161f61781607d34a61449ab52fac0b0eb8ff",
    "tests/rankn_f64_binary_v1/native.py": "b96318b9a45ef72a11d3372e972482af62ecfbfd00d1a25da09c5bc90f65651e",
    "tests/rankn_f64_binary_v1/cases.py": "9d61a32342452c5f7d5f3e6c991c26d070f1f2a56c874807699c0340b72e4cd8",
    "tests/rankn_f64_binary_v1/native_replay.py": "f9ab5727c1aac720bb9aa57e8ead4ceab5f6b375f02cd8429c6ac8887db2954d",
    "tests/rankn_f64_binary_v1/oracle.py": "98c143ce249dc41fb00dcb6611cb7863d81f0b1c7d94bb5dcbf8afbe46c66aec",
    "tests/rankn_index_views/support.py": "5532413f1e3121e76a9786c2fdbab23385b9e4d98c3e924bf1738deb48c8b98c",
    "tests/rankn_shape_views/native_replay.py": "40665cce304da46d58f6d2a648a5474803c5a4a27e7464a079b2eff1a8777f63",
    "tests/rankn_f64_division_v1/build_binding.py": "71f6923397f43c79d9c8cb2228d95371286c12fad84953a7389eac571ea4a5b6",
    "tests/rankn_f64_division_v1/oracle.py": "38456e7ce678472964335a71fb529d2f5e4f8e0cd354e4c249048fcbe29cc988",
}
PROFILES = {
    "f32": dict(directory="rankn_f32_binary", cases=496, sessions=31, frames=3503,
                owners=3472, population="9b4d58453fe1db364027065f37ad00b0443558342d9c5e4de7d6d10b61908bc7"),
    "f64": dict(directory="rankn_f64_binary_v1", cases=512, sessions=32, frames=3616,
                owners=3584, population="742a5ff88b5cb31354c45b8cb523a2d50ecc05be8c1aee2b14b6b7b8b206f5a2"),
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


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def inputs(dtype):
    profile = PROFILES[dtype]
    for relative, digest in PINS.items():
        need(sha((REPO / relative).read_bytes()) == digest, "entire frozen dependency " + relative)
    parent = module(HERE.parent / profile["directory"] / "native.py", "unchanged_" + dtype + "_parent1545")
    parent.s.pin_helpers()
    samples = parent.fixtures.cases()
    need(len(samples) == profile["cases"] and parent.fixtures.digest(samples) == profile["population"],
         "entire original " + dtype + " input population")
    need(parent.fixtures.ACTIONS == {1: "add", 2: "sub", 3: "mul"}, "exact three parent operations")
    inventory = dict(PINS)
    inventory.update(parent.s.PINS)
    inventory["tests/rankn_f64_division_v1/parent_regression.py"] = sha(Path(__file__).read_bytes())
    for relative, digest in inventory.items():
        need(sha((REPO / relative).read_bytes()) == digest, "complete dependency inventory " + relative)
    return parent, samples, inventory


def retain_sources(output, inventory):
    for relative, digest in sorted(inventory.items()):
        raw = (REPO / relative).read_bytes()
        need(sha(raw) == digest, "frozen source retained " + relative)
        path = output / "producer" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)


def status(dtype, replay=False):
    return "PASS_ALL" + str(PROFILES[dtype]["cases"]) + "_PARENT_" + dtype.upper() + "_ON_F64_DIVISION_1545" + ("_PHYSICAL_REPLAY" if replay else "")


def run(dtype, binary, build_report, output):
    profile = PROFILES[dtype]
    parent, samples, inventory = inputs(dtype)
    s = parent.s
    binder = module(HERE / "build_binding.py", "parent_new_candidate_binding")
    bound = binder.bind_build(build_report, binary)
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "parent_live_wire")
    observer = s.load("tests/rankn_views/observer.py", "parent_physical_owner")
    storage = s.load("tests/rankn_views/owner_cas.py", "parent_cas")
    output.mkdir(parents=True, exist_ok=False)
    retain_sources(output, inventory)
    population = canonical(samples)
    need(sha(population) == profile["population"], "whole literal input population")
    (output / "case-population.json").write_bytes(population)
    s.save(output / "inputs.json", dict(build=bound, source_files=inventory,
                                        dtype=dtype, batch_cases=16,
                                        case_population_sha256=profile["population"]))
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
                    print(json.dumps(dict(stage="parent-" + dtype + "-on-f64-division1545", cases=completed)), flush=True)
            if active is not None:
                sessions.append(dict(active.finish(), name=active.path.name))
                active = None
        frames = sum(row["frames"] for row in sessions)
        owners = sum(row["owner_observations"] for row in sessions)
        need(completed == profile["cases"] and len(sessions) == profile["sessions"], "all original cases and children")
        need(frames == profile["frames"] and owners == profile["owners"], "all original frames and physical observations")
        need(inputs(dtype)[2] == inventory and binder.bind_build(build_report, binary) == bound,
             "all sources and complete cold build unchanged")
        for relative, digest in inventory.items():
            need(sha((output / "producer" / relative).read_bytes()) == digest, "retained source unchanged " + relative)
        need((output / "case-population.json").read_bytes() == population, "retained original case bytes unchanged")
        report = dict(schema="heptatorch.f64-division-parent-regression.v1", status=status(dtype),
                      build=bound, dtype=dtype, cases=completed, calls=3 * completed,
                      frames=frames, owner_observations=owners, sessions=sessions, owner_cas=cas.report(),
                      parent_case_checker_unchanged=True, parent_input_population_unchanged=True,
                      parent_replay_adapter_unchanged=True, native_executed=True, torch_executed=False,
                      original35_qualified=False, autograd_qualified=False,
                      whole_native_image_qualified=False, full_pytorch_rewrite_complete=False)
        s.save(output / "report.json", report)
        return report
    except BaseException:
        if active is not None:
            active.failure()
        s.save(output / "failure.json", dict(status="FAIL_PARENT_ON_F64_DIVISION_1545", dtype=dtype,
                                             completed=completed, traceback=traceback.format_exc()))
        raise


def replay(dtype, execution, build_report):
    profile = PROFILES[dtype]
    parent, samples, inventory = inputs(dtype)
    old = json.loads((execution / "inputs.json").read_bytes())
    report = json.loads((execution / "report.json").read_bytes())
    need(old["dtype"] == dtype and old["batch_cases"] == 16 and old["source_files"] == inventory
         and old["case_population_sha256"] == profile["population"], "entire executed input/source inventory")
    for relative, digest in inventory.items():
        need(sha((execution / "producer" / relative).read_bytes()) == digest,
             "complete retained source original " + relative)
    need((execution / "case-population.json").read_bytes() == canonical(samples), "entire original fixed input bytes")
    binder = module(HERE / "build_binding.py", "parent_replay_build")
    bound = binder.bind_build(build_report, build_report.parent / "heptatorch")
    need(old["build"] == report["build"], "selected original build receipt")
    for key in bound:
        if key != "report_path":
            need(bound[key] == old["build"][key], "exact F64 division1545 candidate cold build: " + key)
    wire = module(HERE.parent / "rankn_shape_views/native_replay.py", "parent_independent_wire")
    observer = module(HERE.parent / "rankn_views/observer.py", "parent_replay_owner")
    storage = module(HERE.parent / "rankn_views/owner_cas.py", "parent_replay_cas")
    adapter = module(HERE.parent / profile["directory"] / "native_replay.py", "parent_original_replay_adapter")
    cas = storage.Reader(execution / "owner-cas")
    records = [json.loads(row) for row in (execution / "cases.jsonl").read_bytes().splitlines()]
    need(len(records) == profile["cases"] and len(report["sessions"]) == profile["sessions"], "whole actual parent execution")
    frames = owners = cumulative = 0
    for batch in range(profile["sessions"]):
        session = wire.Session(execution / f"batch-{batch:04d}", bound, cas, observer, report["sessions"][batch])
        session.call([], "initialize")
        for number in range(batch * 16, min((batch + 1) * 16, profile["cases"])):
            row = parent.execute(adapter.RetainedRun(session, wire, observer), samples[number], number)
            row["session"] = session.path.name
            need(row == records[number], "entire original case reconstructed from original wire and Owner")
        session.finish()
        frames += session.at
        owners += session.owner_at
        cumulative += sum(row["length"] for row in session.owners)
    need(frames == report["frames"] == profile["frames"]
         and owners == report["owner_observations"] == profile["owners"], "every original frame and Owner consumed")
    owner_paths = list((execution / "owner-cas/owners").iterdir())
    block_paths = list((execution / "owner-cas/blocks").iterdir())
    need({p.stem for p in owner_paths} == cas.used_owners and {p.stem for p in block_paths} == cas.used_blocks,
         "entire original CAS consumed")
    store = report["owner_cas"]
    need(store["schema"] == "heptatorch.whole-owner-cas.v1" and store["block_bytes"] == 65536
         and store["unique_owners"] == len(owner_paths) and store["unique_blocks"] == len(block_paths)
         and store["actual_observations"] == owners and store["full_raw_owner_bytes_retained"] is True
         and store["stored_compressed_block_bytes"] == sum(path.stat().st_size for path in block_paths)
         and store["cumulative_raw_bytes"] == cumulative, "complete physical evidence store census")
    need(report["schema"] == "heptatorch.f64-division-parent-regression.v1"
         and report["status"] == status(dtype) and report["dtype"] == dtype
         and report["cases"] == profile["cases"] and report["calls"] == 3 * profile["cases"]
         and report["parent_case_checker_unchanged"] is True and report["parent_input_population_unchanged"] is True
         and report["parent_replay_adapter_unchanged"] is True
         and report["native_executed"] is True and report["torch_executed"] is False
         and report["original35_qualified"] is False and report["autograd_qualified"] is False
         and report["whole_native_image_qualified"] is False and report["full_pytorch_rewrite_complete"] is False,
         "unchanged bounded original execution claims")
    need(inputs(dtype)[2] == inventory, "frozen replay source inventory unchanged")
    return dict(status=status(dtype, True), dtype=dtype, cases=profile["cases"], calls=3 * profile["cases"],
                frames=frames, owner_observations=owners, cumulative_owner_bytes=cumulative,
                all_original_parent_predicates_preserved=True, all_original_bytes_consumed=True,
                independent_wire_reconstruction=True, semantic_checker_shared_with_native_controller=True,
                second_independent_numerical_oracle=False, build=bound, native_executed=False,
                torch_executed=False, original35_qualified=False, autograd_qualified=False,
                whole_native_image_qualified=False, full_pytorch_rewrite_complete=False,
                execution_report_sha256=sha((execution / "report.json").read_bytes()),
                reader_sha256=sha(Path(__file__).read_bytes()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dtype", choices=tuple(PROFILES), required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--replay", type=Path)
    args = parser.parse_args()
    need(__debug__ and ((args.binary is None) != (args.replay is None)), "choose actual native execution or pure replay")
    if args.replay is None:
        result = run(args.dtype, args.binary.resolve(), args.build_report.resolve(), args.output.resolve())
    else:
        result = replay(args.dtype, args.replay.resolve(), args.build_report.resolve())
        with args.output.open("x") as stream:
            stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("sessions", "owner_cas")}, sort_keys=True))


if __name__ == "__main__":
    main()
