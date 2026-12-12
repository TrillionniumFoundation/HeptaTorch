#!/usr/bin/env python3
"""Compare actual Torch view chains with one frozen native1477 HIA image."""
import argparse
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct
import time
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("chain_frozen_support", HERE / "support.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def observe(memory, token, expected, query, read, root):
    actual, literal, identity = memory.tensor(token), expected["snapshot"], expected["identity"]
    for key in ("shape", "strides", "offset", "numel", "width", "storage_bytes", "physical_hex", "logical_hex"):
        s.need(actual[key] == literal[key], ("actual Torch chain", key))
    s.need(actual["dtype"] == s.DTYPE[literal["dtype"]] and actual["version"] == identity["version"]
           and actual["is_view"] is identity["is_view"] and actual["base_handle"] == root,
           "actual dtype, shared Version and flattened base")
    wanted = [1, actual["dtype"], actual["rank"], actual["numel"], actual["offset"],
              actual["storage_bytes"] // actual["width"], actual["storage"], actual["version_handle"],
              actual["version"], 0, int(identity["is_view"]), root, actual["geometry_hold"], actual["geometry_bytes"],
              *literal["shape"], *literal["strides"]]
    s.need(query["opcode"] == read["opcode"] == 147 and query["value"] == read["value"] == token
           and query["payload"] == struct.pack("<" + "Q" * len(wanted), *wanted)
           and read["payload"].hex() == literal["logical_hex"], "all public metadata and raw bytes bind physical identities")
    return actual


def address_set(recipe):
    if math.prod(recipe["shape"]) == 0:
        return set()
    return {recipe["offset"] + sum(i * step for i, step in zip(coordinates, recipe["strides"]))
            for coordinates in itertools.product(*(range(size) for size in recipe["shape"]))}


def mutation_alias(recipe):
    result = dict(recipe)
    if math.prod(recipe["shape"]) == 0:
        result.update(shape=[0], strides=[1])
    else:
        axes = [(size, stride) for size, stride in zip(recipe["shape"], recipe["strides"]) if size != 1]
        result.update(shape=[size for size, stride in axes], strides=[stride for size, stride in axes])
        if len(axes) > 4:
            addresses = address_set(recipe)
            s.need(addresses == set(range(recipe["offset"], recipe["offset"] + len(addresses))),
                   "higher-rank channels-last fixture has one exact contiguous physical address set")
            result.update(shape=[len(addresses)], strides=[1])
    s.need(len(result["shape"]) <= 4 and address_set(result) == address_set(recipe),
           "temporary legacy-fill alias covers exactly every original root physical address")
    return result


def unchanged_existing(observer, before, after, tokens, root, views=1, aliases=0):
    for token in tokens:
        old = observer.source_witness(before, token)
        expected = dict(old)
        node, storage, version = list(old["node"]), list(old["storage"]), list(old["version"])
        if token == root:
            node[26] += views
            node[75] += views
        storage[5] += views + aliases
        version[3] += views + aliases
        expected.update(node=tuple(node), storage=tuple(storage), version=tuple(version))
        s.need(expected == observer.source_witness(after, token),
               "every existing source-owned byte has only exact root-edge and shared ownership increments")


def phase(run, sample, number, handles, root, owned, public, prefix=()):
    stage = sample["stages"][number]
    names = sorted(stage["tensors"])
    commands = list(prefix)
    for name in names:
        commands += [(147, 1, 2, handles[name]), (147, 1, 3, handles[name])]
    label = sample["case"]["input"]["id"] + "/" + stage["name"]
    results = run.call(commands, label=label)
    s.need(all(row["value"] == 1 and row["payload"] == b"" for row in results[:len(prefix)]), "public releases acknowledged")
    memory = run.observer.Memory(run.owner(label + "/owner")["bytes"])
    memory.population(owned, public)
    for index, name in enumerate(names):
        offset = len(prefix) + 2 * index
        observe(memory, handles[name], stage["tensors"][name], results[offset], results[offset + 1], 0 if name == "root" else root)
    return memory


def execute(run, sample, number):
    recipe = sample["case"]["input"]
    label, wire = recipe["id"], run.wire
    replies = run.call([s.create(wire, recipe), (147, 1, 2, wire.reference(1)),
                        (147, 1, 3, wire.reference(1))], label=label + "/create")
    root = replies[0]["value"]
    s.need(replies[0]["payload"] == b"", "root returns one capability")
    current = run.observer.Memory(run.owner(label + "/created")["bytes"])
    root_tensor = observe(current, root, sample["stages"][0]["tensors"]["root"], replies[1], replies[2], 0)
    current.population([root], [root])
    handles, owned, public = {"root": root}, [root], [root]

    def add_view(index, before):
        operation = sample["operations"][index]
        request = operation["request"]
        name = request["name"]
        response = run.call([s.operation(wire, handles[request["parent"]], request),
                             (147, 1, 2, wire.reference(1)), (147, 1, 3, wire.reference(1))],
                            label=label + "/view/" + name)
        s.need(response[0]["opcode"] == 159 and response[0]["payload"] == b"", "one real view output")
        token = response[0]["value"]
        after = run.observer.Memory(run.owner(label + "/view-owner/" + name)["bytes"])
        value = observe(after, token, operation["result"], response[1], response[2], root)
        s.need(token not in handles.values() and value["base_node"] == root_tensor["node"]
               and value["base_incarnation"] == root_tensor["incarnation"]
               and value["version_snapshot"] == operation["result"]["identity"]["version"],
               "fresh view flattens to the exact original root and takes the current Version snapshot")
        unchanged_existing(run.observer, before, after, owned, root)
        handles[name] = token
        owned.append(token)
        public.append(token)
        after.population(owned, public)
        return after

    for index in range(4):
        current = add_view(index, current)
    after = phase(run, sample, 1, handles, root, owned, public)
    s.need(after.raw == current.raw, "all first-stage public reads preserve the complete Owner")
    current = after
    alias_recipe = mutation_alias(recipe)
    geometry = s.geometry(alias_recipe)
    replies = run.call([(147, 1, 6, root, wire.Payload(geometry), len(geometry), 0, 0)], label=label + "/fill-alias")
    alias = replies[0]["value"]
    s.need(replies[0]["payload"] == b"" and alias not in handles.values(), "fresh temporary detached alias")
    alias_memory = run.observer.Memory(run.owner(label + "/fill-alias-owner")["bytes"])
    alias_value = alias_memory.tensor(alias)
    s.need(not alias_value["is_view"] and alias_value["base_handle"] == 0 and alias_value["shape"] == alias_recipe["shape"]
           and alias_value["strides"] == alias_recipe["strides"] and alias_value["offset"] == recipe["offset"]
           and alias_value["storage"] == root_tensor["storage"] and alias_value["version_handle"] == root_tensor["version_handle"],
           "bounded legacy-fill alias is detached and shares the exact root Storage/Version")
    unchanged_existing(run.observer, current, alias_memory, owned, root, views=0, aliases=1)
    alias_memory.population(owned + [alias], public + [alias])
    word = {0: 0x3f400000, 1: 1, 2: (-7) & s.MASK, 4: 0x3fe8000000000000, 5: 0x3a00, 6: 0x3f40}[recipe["dtype"]]
    result = run.call([(100, alias, word, 0)], label=label + "/fill-shared-version")
    s.need(result[0]["value"] == 1 and result[0]["payload"] == b"", "one native typed_fill success")
    mutated = run.observer.Memory(run.owner(label + "/mutated-owner")["bytes"])
    expected = bytearray(alias_memory.raw)
    storage, _ = alias_memory.storage(root_tensor["storage"])
    start = alias_memory.start + storage[2]
    literal = bytes.fromhex(sample["stages"][2]["tensors"]["root"]["snapshot"]["physical_hex"])
    s.need(len(literal) == storage[3], "literal mutated Torch Storage extent")
    expected[start:start + len(literal)] = literal
    at = run.observer.base.BASE + 128 + (2 * alias_memory.slots + (root_tensor["version_handle"] & 0xffffff) - 1) * 64 + 16
    struct.pack_into("<Q", expected, at, 1)
    s.need(bytes(expected) == mutated.raw, "complete fill Owner changes only actual Torch Storage bytes and one shared Version")
    mutated.population(owned + [alias], public + [alias])
    current = phase(run, sample, 2, handles, root, owned, public, [(147, 1, 5, alias)])
    unchanged_existing(run.observer, mutated, current, owned, root, views=0, aliases=-1)
    public.remove(root)
    public.remove(handles["transposed"])
    owned.remove(handles["transposed"])
    current = phase(run, sample, 3, handles, root, owned, public,
                    [(147, 1, 5, root), (147, 1, 5, handles["transposed"])])
    retained = current.tensor(root, require_public=False)
    s.need(retained["public_count"] == 0 and retained["view_children"] == 3,
           "released root remains internally retained by exactly three flattened views")
    literal = sample["stages"][2]["tensors"]["root"]["snapshot"]
    for key in ("shape", "strides", "offset", "numel", "width", "storage_bytes", "physical_hex", "logical_hex"):
        s.need(retained[key] == literal[key], "private root retains complete actual Torch " + key)
    for stale in ("root", "transposed"):
        run.call([(147, 1, 2, handles[stale])], label=label + "/stale-query/" + stale, error=1)
        run.call([(159, 1, 1, handles[stale], 0, 0, 0, 0)], label=label + "/stale-view/" + stale, error=1)
    current = add_view(4, current)
    after = phase(run, sample, 4, handles, root, owned, public)
    s.need(after.raw == current.raw, "post-parent-release reads preserve complete Owner bytes")
    current = after
    for name in ("permuted", "identity"):
        owned.remove(handles[name])
        public.remove(handles[name])
    current = phase(run, sample, 5, handles, root, owned, public,
                    [(147, 1, 5, handles[name]) for name in ("permuted", "identity")])
    for name in ("permuted", "identity"):
        run.call([(147, 1, 2, handles[name])], label=label + "/stale-query/" + name, error=1)
    cleanup = run.call([(147, 1, 5, handles[name]) for name in ("descendant", "survivor")],
                       label=label + "/release-final")
    s.need(all(row["value"] == 1 and row["payload"] == b"" for row in cleanup), "both final views released")
    final = run.observer.Memory(run.owner(label + "/reclaimed")["bytes"])
    final.population([], [])
    for kind, token in ((2, root_tensor["storage"]), (3, root_tensor["version_handle"])):
        at = run.observer.base.BASE + 128 + ((kind - 1) * final.slots + (token & 0xffffff) - 1) * 64
        s.need(final.q(at) != token >> 32 or final.q(at + 8) != 1, "final shared Storage and Version reclaimed")
    for name in ("descendant", "survivor"):
        run.call([(147, 1, 2, handles[name])], label=label + "/stale-query/" + name, error=1)
    return dict(index=number, id=label, handles=handles, mutation_alias=alias,
                mutation_alias_shape=alias_recipe["shape"], mutation_alias_strides=alias_recipe["strides"],
                exact_mutation_address_set=True, actual_reference_views=5, shared_version_mutations=1,
                retained_root_permission_refusals=2, stale_refusals=8, all_owners_reclaimed=True,
                end_frame=run.session.frames, status="PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--case-id", action="append", default=[])
    args = parser.parse_args()
    s.need(__debug__, "qualification requires assertions enabled")
    s.pin_helpers()
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "chain_frozen_wire")
    observer = s.load("tests/rankn_views/observer.py", "chain_owner_decoder")
    cas_module = s.load("tests/rankn_views/owner_cas.py", "chain_owner_cas")
    reader = s.load("tests/rankn_views/chain_readback.py", "chain_actual_reference_reader")
    binder = s.load("tests/rankn_views/build_binding.py", "chain_cold_binding")
    bound = binder.bind_build(args.build_report.resolve(), args.binary.resolve())
    samples, reference_audit = reader.load_reference(args.reference.resolve(), s.REPO / "tests")
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {}
    owned_sources = ["native_replay.py", "support.py", "observer.py", "owner_cas.py", "build_binding.py",
                     "chain_native.py", "chain_replay.py", "chain_readback.py"]
    inventory = set(s.PINS) | {"tests/" + name for name in reader.PRODUCERS}
    inventory |= {"tests/rankn_views/" + name for name in owned_sources}
    for relative in sorted(inventory):
        raw = (s.REPO / relative).read_bytes()
        target = args.output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        sources[relative] = s.sha(raw)
    s.save(args.output / "inputs.json", dict(build=bound, sources=sources, reference_audit=reference_audit,
                                            selected_case_ids=args.case_id, batch_cases=16))
    cas = cas_module.Writer(args.output / "owner-cas")
    active, completed, sessions = None, 0, []
    started = time.monotonic()
    try:
        with (args.output / "cases.jsonl").open("x") as records:
            for number, sample in enumerate(samples):
                if args.case_id and sample["case"]["input"]["id"] not in args.case_id:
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
                    terminal = active.finish()
                    terminal["name"] = active.path.name
                    sessions.append(terminal)
                    active = None
                    print(json.dumps(dict(stage="native-view-chains", cases=completed, owner_cas=cas.report())), flush=True)
            if active is not None:
                terminal = active.finish()
                terminal["name"] = active.path.name
                sessions.append(terminal)
                active = None
        complete = not args.case_id
        s.need(completed == (208 if complete else len(set(args.case_id))), "every selected actual chain fixture")
        s.need(binder.bind_build(args.build_report.resolve(), args.binary.resolve()) == bound, "cold image/build unchanged")
        for name, digest in sources.items():
            s.need(s.sha((s.REPO / name).read_bytes()) == digest, "executed producer changed: " + name)
        frames = sum(row["frames"] for row in sessions)
        observations = sum(row["owner_observations"] for row in sessions)
        s.need(frames == 22 * completed + len(sessions) and observations == 30 * completed,
               "complete predetermined frame and whole Owner observation census")
        report = dict(schema="heptatorch.rankn-views-chain-native.v1",
                      status="PASS_RANKN_VIEWS_CHAIN_NATIVE_MATRIX" if complete else "PASS_RANKN_VIEWS_CHAIN_NATIVE_SMOKE",
                      cases=completed, actual_reference_views=5 * completed, shared_version_mutations=completed,
                      retained_root_permission_refusals=2 * completed, stale_refusals=8 * completed,
                      lifetime_cases=completed, logical_output_reads=25 * completed,
                      frames=frames, owner_observations=observations, sessions=sessions,
                      rollback_bytes=sum(row["rollback_bytes"] for row in sessions), build=bound, owner_cas=cas.report(),
                      complete_reference_matrix=complete, native_executed=True, torch_executed=False,
                      model_execution_used=False, full_pytorch_rewrite_complete=False,
                      mutation_via_exact_address_set_legacy_alias=True, direct_rankn_fill_api_claimed=False,
                      elapsed_seconds=time.monotonic() - started)
        s.save(args.output / "report.json", report)
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        if active is not None:
            active.failure()
        s.save(args.output / "failure.json", dict(status="FAIL_RANKN_VIEWS_CHAIN_NATIVE", cases_completed=completed,
                                                 owner_cas=cas.report(), traceback=traceback.format_exc(),
                                                 elapsed_seconds=time.monotonic() - started))
        raise


if __name__ == "__main__":
    main()
