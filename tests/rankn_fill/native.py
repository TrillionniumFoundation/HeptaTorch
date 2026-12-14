#!/usr/bin/env python3
"""Execute ordinary direct rank-N fill_ and verify bytes, aliases and lifetime."""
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


s = module(HERE.parent / "rankn_index_views/support.py", "fill_native_transport")
fixtures = module(HERE / "cases.py", "fill_cartesian_inputs")


def observe(memory, handle, expected, query, read, base_handle):
    actual = memory.tensor(handle)
    for key in ("shape", "strides", "offset", "numel", "width", "storage_bytes", "physical_hex", "logical_hex", "version", "is_view"):
        s.need(actual[key] == expected[key], ("Cartesian fill expectation", handle, key))
    s.need(actual["dtype"] == s.DTYPE[expected["dtype"]] and actual["base_handle"] == base_handle,
           "exact dtype and flattened real root")
    wanted = [1, actual["dtype"], actual["rank"], actual["numel"], actual["offset"],
              actual["storage_bytes"] // actual["width"], actual["storage"], actual["version_handle"],
              actual["version"], 0, int(bool(base_handle)), base_handle, actual["geometry_hold"],
              actual["geometry_bytes"], *expected["shape"], *expected["strides"]]
    s.need(query["opcode"] == read["opcode"] == 147 and query["value"] == read["value"] == handle
           and query["payload"] == struct.pack("<" + "Q" * len(wanted), *wanted)
           and read["payload"].hex() == expected["logical_hex"], "entire public metadata and logical bytes")
    return actual


def mutation_only(observer, before, after, handle, physical, version):
    tensor = before.tensor(handle)
    expected = bytearray(before.raw)
    storage, old = before.storage(tensor["storage"])
    s.need(len(old) == len(physical) == storage[3], "same entire physical Storage extent")
    start = before.start + storage[2]
    expected[start:start + len(physical)] = physical
    at = observer.base.BASE + 128 + (2 * before.slots + (tensor["version_handle"] & 0xffffff) - 1) * 64 + 16
    struct.pack_into("<Q", expected, at, version)
    s.need(bytes(expected) == after.raw, "whole fill Owner changes only destination data and one shared Version word")


def execute(run, sample, number):
    recipe, name = sample["input"], sample["input"]["id"]
    first = run.call([s.create(run.wire, recipe), (147, 1, 2, run.wire.reference(1)),
                      (147, 1, 3, run.wire.reference(1))], label=name + "/create")
    root = first[0]["value"]
    s.need(first[0]["payload"] == b"", "root creation returns one public handle")
    current = run.observer.Memory(run.owner(name + "/created")["bytes"])
    original = observe(current, root, sample["stages"][0]["tensors"]["root"], first[1], first[2], 0)
    current.population([root], [root])
    handles, owned, public = {"root": root}, [root], [root]

    def fill(index, target, before, stage):
        label = name + f"/fill-{index + 1}"
        reply = run.call([(163, 1, 1, handles[target], sample["scalar_words"][index], 0, 0, 0)], label=label)[0]
        s.need(reply["value"] == handles[target] and reply["payload"] == b"", "fill_ returns the same original public handle")
        changed = run.observer.Memory(run.owner(label + "/changed")["bytes"])
        physical = bytes.fromhex(stage["tensors"][target]["physical_hex"])
        mutation_only(run.observer, before, changed, handles[target], physical, index + 1)
        changed.population(owned, public)
        names = sorted(stage["tensors"])
        commands = [command for n in names for command in ((147, 1, 2, handles[n]), (147, 1, 3, handles[n]))]
        results = run.call(commands, label=label + "/queries")
        after = run.observer.Memory(run.owner(label + "/queried")["bytes"])
        s.need(after.raw == changed.raw, "successful metadata/data queries preserve complete Owner bytes")
        after.population(owned, public)
        for i, n in enumerate(names):
            value = observe(after, handles[n], stage["tensors"][n], results[2 * i], results[2 * i + 1], 0 if n == "root" else root)
            s.need(value["storage"] == original["storage"] and value["version_handle"] == original["version_handle"],
                   "every live public alias shares original data and Version")
        return after

    current = fill(0, "root", current, sample["stages"][1])
    for name_of_view, parent, operation in (("a", "root", sample["operation_a"]), ("b", "a", sample["operation_b"])):
        command = (operation["opcode"], 1, operation["action"], handles[parent], *operation["dims"])
        result = run.call([command, (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))],
                          label=name + "/view-" + name_of_view)
        token = result[0]["value"]
        s.need(token not in handles.values() and result[0]["payload"] == b"", "new ordinary view identity")
        after = run.observer.Memory(run.owner(name + "/viewed-" + name_of_view)["bytes"])
        actual = observe(after, token, sample["view_snapshots"][name_of_view], result[1], result[2], root)
        s.need(actual["base_node"] == original["node"] and actual["base_incarnation"] == original["incarnation"]
               and actual["version_snapshot"] == 1 and actual["storage"] == original["storage"]
               and actual["version_handle"] == original["version_handle"], "view retains exact original root after its first mutation")
        for existing in owned:
            before_witness = run.observer.source_witness(current, existing)
            wanted = dict(before_witness)
            node, storage, version = list(wanted["node"]), list(wanted["storage"]), list(wanted["version"])
            if existing == root:
                node[26] += 1
                node[75] += 1
            storage[5] += 1
            version[3] += 1
            wanted.update(node=tuple(node), storage=tuple(storage), version=tuple(version))
            s.need(wanted == run.observer.source_witness(after, existing), "view changes only exact source ownership counts")
        handles[name_of_view] = token
        owned.append(token)
        public.append(token)
        after.population(owned, public)
        current = after
    current = fill(1, "a", current, sample["stages"][2])
    result = run.call([(147, 1, 5, root), (147, 1, 5, handles["a"]),
                       (147, 1, 2, handles["b"]), (147, 1, 3, handles["b"])], label=name + "/release-parents")
    s.need(all(row["value"] == 1 and row["payload"] == b"" for row in result[:2]), "two public parent releases")
    public = [handles["b"]]
    owned = [root, handles["b"]]
    current = run.observer.Memory(run.owner(name + "/parents-released")["bytes"])
    population = current.population(owned, public)
    s.need(population[root]["public_count"] == 0 and population[root]["view_children"] == 1,
           "one descendant retains the real private root")
    observe(current, handles["b"], sample["stages"][2]["tensors"]["b"], result[2], result[3], root)
    for key in ("shape", "strides", "offset", "physical_hex", "logical_hex", "version"):
        s.need(population[root][key] == sample["stages"][2]["tensors"]["root"][key], "private root preserves " + key)
    current = fill(2, "b", current, sample["stages"][3])
    current = fill(3, "b", current, sample["stages"][4])
    result = run.call([(147, 1, 5, handles["b"])], label=name + "/release-final")
    s.need(result[0]["value"] == 1 and result[0]["payload"] == b"", "last public view release")
    final = run.observer.Memory(run.owner(name + "/reclaimed")["bytes"])
    final.population([], [])
    for kind, token in ((2, original["storage"]), (3, original["version_handle"])):
        at = run.observer.base.BASE + 128 + ((kind - 1) * final.slots + (token & 0xffffff) - 1) * 64
        s.need(final.q(at) != token >> 32 or final.q(at + 8) != 1, "last release reclaims original Storage and Version")
    return dict(index=number, id=name, handles=handles, fills=4, version=4,
                input_sha256=fixtures.digest(sample), root_retained_after_parent_release=True,
                all_owners_reclaimed=True, end_frame=run.session.frames, status="PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--case-id", action="append", default=[])
    args = parser.parse_args()
    s.need(__debug__, "assertions enabled")
    s.pin_helpers()
    binder = module(HERE / "build_binding.py", "fill_complete_cold_binding")
    bound = binder.bind_build(args.build_report.resolve(), args.binary.resolve())
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "fill_wire")
    observer = s.load("tests/rankn_views/observer.py", "fill_physical_owner")
    cas_module = s.load("tests/rankn_views/owner_cas.py", "fill_owner_store")
    samples = fixtures.cases()
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {}
    inventory = set(s.PINS) | {"tests/rankn_index_views/support.py", "tests/rankn_shape_views/native_replay.py"}
    inventory |= {"tests/rankn_fill/" + name for name in ("cases.py", "native.py", "native_replay.py", "build_binding.py")}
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
                if args.case_id and sample["input"]["id"] not in args.case_id:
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
                    print(json.dumps(dict(stage="direct-rankn-fill", cases=completed)), flush=True)
            if active is not None:
                sessions.append(dict(active.finish(), name=active.path.name))
                active = None
        complete = not args.case_id
        s.need(completed == (168 if complete else len(set(args.case_id))), "entire selected fixed population")
        frames = sum(row["frames"] for row in sessions)
        owners = sum(row["owner_observations"] for row in sessions)
        s.need(frames == 13 * completed + len(sessions) and owners == 13 * completed, "complete ordinary frame and Owner census")
        s.need(binder.bind_build(args.build_report.resolve(), args.binary.resolve()) == bound, "complete cold build unchanged")
        for relative, digest in sources.items():
            s.need(s.sha((REPO / relative).read_bytes()) == digest, "producer unchanged: " + relative)
        report = dict(schema="heptatorch.rankn-fill-native.v1", status="PASS_DIRECT_RANKN_FILL_ORDINARY_NATIVE" if complete else "PASS_DIRECT_RANKN_FILL_NATIVE_SMOKE",
                      cases=completed, fills=4 * completed, views=2 * completed, lifetime_cases=completed,
                      logical_reads=10 * completed, frames=frames, owner_observations=owners, sessions=sessions,
                      build=bound, owner_cas=cas.report(), complete_fixed_population=complete, native_executed=True,
                      torch_executed=False, actual_torch_comparison=False, expected_values="independent Cartesian byte addresses",
                      scalar_conversion_supported=False, full_pytorch_rewrite_complete=False,
                      elapsed_seconds=time.monotonic() - start)
        s.save(args.output / "report.json", report)
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        if active is not None:
            active.failure()
        s.save(args.output / "failure.json", dict(status="FAIL_DIRECT_RANKN_FILL", cases_completed=completed,
                                                 traceback=traceback.format_exc(), owner_cas=cas.report()))
        raise


if __name__ == "__main__":
    main()
