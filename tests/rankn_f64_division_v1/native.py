#!/usr/bin/env python3
"""Execute ordinary native F64 binary kernels with fixed Cartesian value checks."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import time
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


s = module(HERE.parent / "rankn_index_views/support.py", "f64_native_transport")
fixtures = module(HERE / "cases.py", "f64_cartesian_inputs")


def observe(memory, handle, expected, query, read):
    actual = memory.tensor(handle)
    for key in ("shape", "numel", "width", "logical_hex"):
        s.need(actual[key] == expected[key], ("Cartesian F64 expectation", handle, key))
    s.need(actual["dtype"] == 4 and actual["version"] == 0 and not actual["is_view"]
           and actual["base_handle"] == 0 and actual["requires_grad"] is False, "ordinary noAD F64 root")
    wanted = [1, actual["dtype"], actual["rank"], actual["numel"], actual["offset"],
              actual["storage_bytes"] // actual["width"], actual["storage"], actual["version_handle"],
              0, 0, 0, 0, actual["geometry_hold"], actual["geometry_bytes"],
              *actual["shape"], *actual["strides"]]
    s.need(query["opcode"] == read["opcode"] == 147 and query["value"] == read["value"] == handle
           and query["payload"] == struct.pack("<" + "Q" * len(wanted), *wanted)
           and read["payload"].hex() == expected["logical_hex"], "whole query and data bytes bind actual Owner")
    return actual


def snapshot(actual):
    keys = ("shape", "strides", "offset", "numel", "width", "storage_bytes", "physical_hex", "logical_hex", "version", "is_view")
    return dict(dtype="torch.float64", **{key: actual[key] for key in keys})


def execute(run, sample, number):
    name = sample["id"]
    commands = [s.create(run.wire, sample["left"])]
    if not sample["same_handle"]:
        commands.append(s.create(run.wire, sample["right"]))
    for slot in (1, 1 if sample["same_handle"] else 2):
        commands.extend([(147, 1, 2, run.wire.reference(slot)), (147, 1, 3, run.wire.reference(slot))])
    first = run.call(commands, label=name + "/create")
    left = first[0]["value"]
    right = left if sample["same_handle"] else first[1]["value"]
    current = run.observer.Memory(run.owner(name + "/created")["bytes"])
    inputs = list(dict.fromkeys((left, right)))
    current.population(inputs, inputs)
    for index, (side, handle) in enumerate((("left", left), ("right", right))):
        expected = fixtures.snapshot(sample[side])
        actual = observe(current, handle, expected, first[-4 + index * 2], first[-3 + index * 2])
        s.need(snapshot(actual) == expected, "entire physical input, geometry and Version")
    input_witnesses = {handle: run.observer.source_witness(current, handle) for handle in inputs}
    input_storage = {current.tensor(handle)["storage"] for handle in inputs}
    input_version = {current.tensor(handle)["version_handle"] for handle in inputs}
    outputs, observations = [], {}
    for action in fixtures.ACTIONS:
        result = run.call([(166, 1, action, left, right, 0, 0, 0),
                           (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))],
                          label=name + "/binary-" + str(action))
        handle = result[0]["value"]
        s.need(result[0]["payload"] == b"" and handle not in inputs + outputs, "fresh binary result handle")
        after = run.observer.Memory(run.owner(name + "/computed-" + str(action))["bytes"])
        actual = observe(after, handle, sample["expected"][str(action)], result[1], result[2])
        s.need(actual["offset"] == 0 and actual["storage_bytes"] == actual["numel"] * 8,
               "fresh dense output Storage with zero offset")
        s.need(actual["storage"] not in input_storage and actual["version_handle"] not in input_version,
               "output owns independent Storage and Version")
        for old in inputs + outputs:
            s.need(run.observer.source_witness(after, old) == run.observer.source_witness(current, old),
                   "later allocation and arithmetic preserve entire live source witnesses")
        for old in outputs:
            previous = after.tensor(old)
            s.need(actual["storage"] != previous["storage"] and actual["version_handle"] != previous["version_handle"],
                   "the output have independent Storage and Version")
        outputs.append(handle)
        observations[str(action)] = snapshot(actual)
        after.population(inputs + outputs, inputs + outputs)
        current = after
    for handle in inputs:
        s.need(run.observer.source_witness(current, handle) == input_witnesses[handle],
               "all input state remains unchanged after the division operation")
    released = run.call([(147, 1, 5, handle) for handle in inputs], label=name + "/release-inputs")
    s.need(all(row["value"] == 1 and row["payload"] == b"" for row in released), "all public input handles released")
    current = run.observer.Memory(run.owner(name + "/inputs-released")["bytes"])
    current.population(outputs, outputs)
    queried = run.call([command for handle in outputs for command in ((147, 1, 2, handle), (147, 1, 3, handle))],
                       label=name + "/output-queries")
    after = run.observer.Memory(run.owner(name + "/outputs-survive")["bytes"])
    s.need(after.raw == current.raw, "successful output queries preserve complete Owner bytes")
    after.population(outputs, outputs)
    for index, (action, handle) in enumerate(zip(fixtures.ACTIONS, outputs)):
        actual = observe(after, handle, sample["expected"][str(action)], queried[2 * index], queried[2 * index + 1])
        s.need(snapshot(actual) == observations[str(action)], "entire output survives both input releases")
    result = run.call([(147, 1, 5, handle) for handle in outputs], label=name + "/release-outputs")
    s.need(all(row["value"] == 1 and row["payload"] == b"" for row in result), "release every output")
    final = run.observer.Memory(run.owner(name + "/reclaimed")["bytes"])
    final.population([], [])
    return dict(index=number, id=name, input_sha256=fixtures.digest(sample), inputs=inputs, output_handles=outputs,
                outputs=observations, operations=1, inputs_unchanged=True, outputs_survive_inputs=True,
                all_owners_reclaimed=True, end_frame=run.session.frames, status="PASS")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--case-id", action="append", default=[])
    args = parser.parse_args()
    s.need(__debug__, "assertions enabled")
    s.pin_helpers()
    binder = module(HERE / "build_binding.py", "f64_complete_cold_binding")
    bound = binder.bind_build(args.build_report.resolve(), args.binary.resolve())
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "f64_wire")
    observer = s.load("tests/rankn_views/observer.py", "f64_physical_owner")
    cas_module = s.load("tests/rankn_views/owner_cas.py", "f64_owner_store")
    samples = fixtures.cases()
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {}
    inventory = set(s.PINS) | {"tests/rankn_index_views/support.py", "tests/rankn_shape_views/native_replay.py"}
    inventory |= {"tests/rankn_f64_division_v1/" + name for name in ("cases.py", "oracle.py", "native.py", "native_replay.py", "build_binding.py")}
    inventory.add("tests/rankn_f64_binary_v1/cases.py")
    inventory.add("tests/rankn_f64_binary_v1/oracle.py")
    for relative in sorted(inventory):
        raw = (REPO / relative).read_bytes()
        path = args.output / "producer" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        sources[relative] = s.sha(raw)
    s.save(args.output / "inputs.json", dict(build=bound, sources=sources, selected_case_ids=args.case_id,
                                            batch_cases=16, fixed_inputs_sha256=fixtures.digest(samples)))
    cas = cas_module.Writer(args.output / "owner-cas")
    active, completed, sessions = None, 0, []
    start = time.monotonic()
    try:
        with (args.output / "cases.jsonl").open("x") as records:
            for number, sample in enumerate(samples):
                if args.case_id and sample["id"] not in args.case_id:
                    continue
                if active is None:
                    active = s.Run(args.binary.resolve(), args.output / f"batch-{len(sessions):04d}", cas, wire, observer)
                    active.call([], label="initialize")
                result = execute(active, sample, number)
                result["session"] = active.path.name
                records.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
                records.flush()
                completed += 1
                if completed % 16 == 0:
                    sessions.append(dict(active.finish(), name=active.path.name))
                    active = None
                    print(json.dumps(dict(stage="direct-rankn-f64-division", cases=completed)), flush=True)
            if active is not None:
                sessions.append(dict(active.finish(), name=active.path.name))
                active = None
        complete = not args.case_id
        s.need(completed == (588 if complete else len(set(args.case_id))), "entire selected fixed population")
        frames = sum(row["frames"] for row in sessions)
        owners = sum(row["owner_observations"] for row in sessions)
        s.need(frames == 5 * completed + len(sessions) and owners == 5 * completed, "complete ordinary frame and Owner census")
        s.need(binder.bind_build(args.build_report.resolve(), args.binary.resolve()) == bound, "complete cold build unchanged")
        for relative, digest in sources.items():
            s.need(s.sha((REPO / relative).read_bytes()) == digest, "producer unchanged: " + relative)
        report = dict(schema="heptatorch.rankn-f64-division-native.v1", status="PASS_DIRECT_RANKN_F64_DIVISION_ORDINARY_NATIVE" if complete else "PASS_DIRECT_RANKN_F64_DIVISION_NATIVE_SMOKE",
                      cases=completed, binary_calls=completed, lifetime_cases=completed,
                      logical_reads=4 * completed, frames=frames, owner_observations=owners, sessions=sessions,
                      build=bound, owner_cas=cas.report(), complete_fixed_population=complete, native_executed=True,
                      torch_executed=False, actual_torch_comparison=False, expected_values="independent Cartesian byte addresses",
                      mixed_dtype_promotion_supported=False, rounding_mode="true_division", full_pytorch_rewrite_complete=False,
                      elapsed_seconds=time.monotonic() - start)
        s.save(args.output / "report.json", report)
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        if active is not None:
            active.failure()
        s.save(args.output / "failure.json", dict(status="FAIL_DIRECT_RANKN_F64_DIVISION", cases_completed=completed,
                                                 traceback=traceback.format_exc(), owner_cas=cas.report()))
        raise


if __name__ == "__main__":
    main()
