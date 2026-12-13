#!/usr/bin/env python3
"""Execute real-root view gather/fill interoperability on exact1660."""
import argparse
import collections
import importlib.util
import itertools
import json
from pathlib import Path
import struct
import time
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gather_view_native_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
fixtures = c.load_path(HERE / "cases.py", "gather_view_native_cases")
s = c.external("tests/rankn_index_views/support.py", "gather_view_native_transport")


def observe(memory, handle, expected, metadata, handles, query=None, read=None):
    actual = memory.tensor(handle, require_public=query is not None)
    for key in fixtures.SNAPSHOT_KEYS:
        wanted = s.DTYPE[expected[key]] if key == "dtype" else expected[key]
        c.need(actual[key] == wanted, ("literal actual Torch snapshot", handle, key, actual[key], wanted))
    base = 0 if metadata["root"] is None else handles[metadata["root"]]
    c.need(actual["base_handle"] == base and actual["view_children"] == metadata["view_children"]
           and actual["version_snapshot"] == metadata["version_snapshot"], "exact flattened root and retained Version snapshot")
    if base:
        root = memory.tensor(base, require_public=False)
        c.need(actual["base_node"] == root["node"] and actual["base_incarnation"] == root["incarnation"],
               "view edge binds actual original root incarnation")
    if query is not None:
        wanted = [1, actual["dtype"], actual["rank"], actual["numel"], actual["offset"],
                  actual["storage_bytes"] // actual["width"], actual["storage"], actual["version_handle"],
                  actual["version"], 0, int(bool(base)), base, actual["geometry_hold"], actual["geometry_bytes"],
                  *expected["shape"], *expected["strides"]]
        c.need(query["opcode"] == read["opcode"] == 147 and query["value"] == read["value"] == handle
               and query["payload"] == struct.pack("<" + "Q" * len(wanted), *wanted)
               and read["payload"].hex() == expected["logical_hex"], "complete public metadata and logical data")
    return actual


def mutation_only(observer, before, after, handle, physical, version):
    tensor = before.tensor(handle)
    wanted = bytearray(before.raw)
    storage, old = before.storage(tensor["storage"])
    c.need(len(old) == len(physical) == storage[3], "same entire physical Storage extent")
    at = before.start + storage[2]
    wanted[at:at + len(physical)] = physical
    at = observer.base.BASE + 128 + (2 * before.slots + (tensor["version_handle"] & 0xffffff) - 1) * 64 + 16
    struct.pack_into("<Q", wanted, at, version)
    c.need(bytes(wanted) == after.raw, "whole fill Owner changes only destination bytes and one shared Version word")


def structural_only(observer, before, after, previous, stage, handles):
    before_groups = collections.Counter(m["group"] for m in previous["metadata"].values())
    after_groups = collections.Counter(m["group"] for m in stage["metadata"].values())
    for name in set(previous["owned"]) & set(stage["owned"]):
        witness = observer.source_witness(before, handles[name])
        expected = dict(witness)
        node, storage, version = (list(witness[key]) for key in ("node", "storage", "version"))
        node[25] += int(name in stage["public"]) - int(name in previous["public"])
        added_children = stage["metadata"][name]["view_children"] - previous["metadata"][name]["view_children"]
        node[26] += added_children; node[75] += added_children
        group = stage["metadata"][name]["group"]
        storage[5] += after_groups[group] - before_groups[group]
        version[3] += after_groups[group] - before_groups[group]
        expected.update(node=tuple(node), storage=tuple(storage), version=tuple(version))
        c.need(expected == observer.source_witness(after, handles[name]),
               ("every existing owned byte changes only exact ownership counts", stage["name"], name))


def execute(run, sample, reference, number):
    model = fixtures.stages(sample)
    c.need(reference["id"] == sample["id"] and reference["input_sha256"] == fixtures.digest(sample)
           and len(model) == len(reference["phases"]), "exact full actual-reference case")
    handles, current, previous, output_records = {}, None, None, []
    snapshot_count = 0
    for stage, recorded in zip(model, reference["phases"]):
        event, label = stage["event"], sample["id"] + "/" + stage["name"]
        op, name = event["op"], event["name"]
        if op == "create":
            command = s.create(run.wire, event["recipe"])
        elif op == "view":
            operation = event["operation"]
            command = (operation["opcode"], 1, operation["action"], handles[event["parent"]], *operation["dims"])
        elif op == "gather":
            command = (162, 1, 1, handles["source"], handles["indices"], event["dim"], 0, 0)
        elif op == "fill":
            command = (163, 1, 1, handles[name], event["word"], 0, 0, 0)
        else:
            c.need(op == "release", "explicit native lifetime event")
            command = (147, 1, 5, handles[name])
        commands = [command]
        created = op in ("create", "view", "gather")
        for public in stage["public"]:
            token = run.wire.reference(1) if created and public == name else handles[public]
            commands += [(147, 1, 2, token), (147, 1, 3, token)]
        results = run.call(commands, label=label)
        first = results[0]
        c.need(first["payload"] == b"", "single identity response without hidden payload")
        if created:
            c.need(first["value"] not in handles.values(), "new generation-aware native Tensor handle")
            handles[name] = first["value"]
        elif op == "fill":
            c.need(first["value"] == handles[name], "fill_ returns exact public target")
        else:
            c.need(first["value"] == 1, "one public reference released")
        after = run.observer.Memory(run.owner(label + "/observed")["bytes"])
        decoded = after.population([handles[key] for key in stage["owned"]], [handles[key] for key in stage["public"]])
        public_index = {key: i for i, key in enumerate(stage["public"])}
        c.need(recorded["name"] == stage["name"] and recorded["owned"] == stage["owned"]
               and recorded["public"] == stage["public"], "same actual-reference phase")
        for key in stage["owned"]:
            wanted = recorded["tensors"][key]["snapshot"]
            c.need(wanted == stage["snapshots"][key], "literal actual Torch and coordinate model agree")
            if key in public_index:
                i = public_index[key]
                observe(after, handles[key], wanted, stage["metadata"][key], handles, results[1 + 2*i], results[2 + 2*i])
            else:
                observe(after, handles[key], wanted, stage["metadata"][key], handles)
            snapshot_count += 1
        for first_name in stage["owned"]:
            for second_name in stage["owned"]:
                same_group = stage["metadata"][first_name]["group"] == stage["metadata"][second_name]["group"]
                first_tensor, second_tensor = decoded[handles[first_name]], decoded[handles[second_name]]
                c.need((first_tensor["storage"] == second_tensor["storage"]) is same_group
                       and (first_tensor["version_handle"] == second_tensor["version_handle"]) is same_group,
                       "exact independent/shared physical Storage and Version identity")
        if previous is not None:
            if op == "fill":
                expected = recorded["tensors"][name]["snapshot"]
                mutation_only(run.observer, current, after, handles[name], bytes.fromhex(expected["physical_hex"]), expected["version"])
            else:
                structural_only(run.observer, current, after, previous, stage, handles)
        if op == "gather":
            output_records.append(dict(id=sample["id"], name=name, snapshot=recorded["tensors"][name]["snapshot"]))
        if op == "release":
            # Same stale-public operation/status used by the original frozen
            # shape-view gate, including private roots which still own storage.
            run.call([(161, 1, 1, handles[name], 0, 0, 0, 0)], label=label + "/stale-public", error=1)
        current, previous = after, stage
    c.need(not previous["owned"], "every input/view/output resource fully reclaimed")
    return dict(index=number, id=sample["id"], status="PASS", input_sha256=fixtures.digest(sample),
                handles=handles, gather_calls=4, fill_calls=6, snapshots=snapshot_count,
                views=sum(e["op"] == "view" for e in sample["events"]),
                stale_public_refusals=sum(e["op"] == "release" for e in sample["events"]),
                shared_root=sample["shared_root"], exact_actual_torch_snapshots=True,
                outputs_survive_input_mutations_and_releases=True, output_mutation_is_independent=True,
                all_owners_reclaimed=True, output_population=output_records, end_frame=run.session.frames)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    sources = c.inventory()
    bound = c.bind(args.build_report, args.binary)
    reader = c.load_path(HERE / "reader.py", "gather_view_actual_reference_reader")
    audit = reader.verify(args.reference)
    samples = fixtures.population()
    census = fixtures.census(samples)
    wire = c.external("tests/differentiable_view_native_review/protocol.py", "gather_view_native_wire")
    observer = c.external("tests/rankn_views/observer.py", "gather_view_physical_owner")
    store = c.external("tests/rankn_views/owner_cas.py", "gather_view_owner_archive")
    args.output.mkdir(parents=True, exist_ok=False)
    c.retain_sources(args.output / "producer", sources)
    c.save(args.output / "inputs.json", dict(build=bound, sources=sources, reference=str(args.reference),
          reference_audit=audit, census=census, batch_cases=16))
    cas = store.Writer(args.output / "owner-cas")
    active, completed, sessions, snapshots, outputs = None, 0, [], 0, []
    start = time.monotonic()
    try:
        with (args.output / "cases.jsonl").open("x") as records:
            for number, pair in enumerate(itertools.zip_longest(samples, reader.rows(args.reference))):
                sample, reference = pair
                c.need(sample is not None and reference is not None, "entire fixed input/reference population")
                if active is None:
                    active = s.Run(args.binary, args.output / f"batch-{len(sessions):04d}", cas, wire, observer)
                    active.call([], label="initialize")
                result = execute(active, sample, reference, number)
                result["session"] = active.path.name
                records.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
                records.flush()
                snapshots += result["snapshots"]; outputs.extend(result["output_population"]); completed += 1
                if completed % 16 == 0:
                    sessions.append(dict(active.finish(), name=active.path.name)); active = None
                    print(json.dumps(dict(stage="genuine-view-gather-native", completed=completed)), flush=True)
        c.need(active is None and completed == 1312 and len(sessions) == 82, "complete population and process partition")
        frames = sum(row["frames"] for row in sessions)
        owners = sum(row["owner_observations"] for row in sessions)
        c.need(frames == census["frames_without_initialization"] + len(sessions)
               and owners == census["owner_observations"], "full event/stale-public/frame/Owner census")
        c.need(snapshots == audit["snapshots"] and fixtures.digest(outputs) == audit["output_population_sha256"],
               "all actual Torch output snapshots and every retained input/view snapshot joined")
        c.need(sources == c.inventory() and c.bind(args.build_report, args.binary) == bound
               and reader.verify(args.reference) == audit, "all whole inputs and exact image unchanged")
        report = dict(schema="heptatorch.gather-view-native.v1", status="PASS_GENUINE_VIEW_GATHER_NATIVE1660",
                      census=census, cases=completed, gather_calls=5248, fill_calls=7872, native_children=len(sessions),
                      frames=frames, owner_observations=owners, snapshots=snapshots, snapshot_field_checks=11*snapshots,
                      stale_public_refusals=census["operations"]["release"],
                      rollback_bytes=sum(row["rollback_bytes"] for row in sessions),
                      build=bound, sessions=sessions, owner_cas=cas.report(), reference_audit=audit,
                      output_population_sha256=fixtures.digest(outputs), complete_fixed_population=True,
                      exact_actual_torch_snapshots=True, actual_torch_reference_compared=True,
                      all_lifetimes_reclaimed=True, input_mutations_preserve_earlier_outputs=True,
                      output_mutation_preserves_other_outputs=True, native_executed=True, torch_executed=False,
                      sharing_only_no_autograd=True, runtime_fallback_used=False, full_pytorch_rewrite_complete=False,
                      elapsed_seconds=time.monotonic()-start)
        c.save(args.output / "report.json", report)
        print(json.dumps(dict(status=report["status"], cases=completed, frames=frames, owners=owners,
                    snapshots=snapshots, output_population_sha256=report["output_population_sha256"])), flush=True)
    except BaseException:
        if active is not None:
            active.failure()
        c.save(args.output / "failure.json", dict(status="FAIL_GENUINE_VIEW_GATHER_NATIVE1660", completed=completed,
                    traceback=traceback.format_exc(), owner_cas=cas.report()))
        raise


if __name__ == "__main__":
    main()
