#!/usr/bin/env python3
"""Independent pure replay of all native view-chain traffic and whole Owners."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


need(sha((HERE / "native_replay.py").read_bytes()) ==
     "8bb92ac25883b3fe7733cfc18d69a4ec935a9f9697aecce8ecd554132dbdf189", "frozen independent wire/EOF reader")
r = module(HERE / "native_replay.py", "chain_raw_transport_reader")


def observe(memory, handle, expected, query, read, root):
    physical = memory.tensor(handle)
    literal, identity = expected["snapshot"], expected["identity"]
    for name in ("shape", "strides", "offset", "numel", "width", "storage_bytes", "physical_hex", "logical_hex"):
        need(physical[name] == literal[name], "actual reference and whole physical Owner: " + name)
    need(physical["dtype"] == r.DTYPE[literal["dtype"]] and physical["version"] == identity["version"], "dtype and actual Version")
    need(physical["is_view"] is identity["is_view"] and physical["base_handle"] == root, "true root-flattened view")
    metadata = [1, physical["dtype"], physical["rank"], physical["numel"], physical["offset"],
                physical["storage_bytes"] // physical["width"], physical["storage"], physical["version_handle"],
                identity["version"], 0, int(identity["is_view"]), root,
                physical["geometry_hold"], physical["geometry_bytes"], *literal["shape"], *literal["strides"]]
    need(query["opcode"] == read["opcode"] == 147 and query["value"] == read["value"] == handle,
         "both actual public output records bind one physical Tensor")
    need(query["payload"] == struct.pack("<" + "Q" * len(metadata), *metadata)
         and read["payload"].hex() == literal["logical_hex"], "all public metadata and literal raw bytes")
    return physical


def addresses(recipe):
    if 0 in recipe["shape"]:
        return set()
    values = {recipe["offset"]}
    for count, stride in zip(recipe["shape"], recipe["strides"]):
        values = {at + index * stride for at in values for index in range(count)}
    return values


def fill_alias(recipe):
    value = dict(recipe)
    axes = [(n, stride) for n, stride in zip(recipe["shape"], recipe["strides"]) if n != 1]
    if 0 in recipe["shape"]:
        value.update(shape=[0], strides=[1])
    elif len(axes) <= 4:
        value.update(shape=[n for n, stride in axes], strides=[stride for n, stride in axes])
    else:
        positions = addresses(recipe)
        need(positions == set(range(recipe["offset"], recipe["offset"] + len(positions))), "exact contiguous channel-last footprint")
        value.update(shape=[len(positions)], strides=[1])
    need(len(value["shape"]) <= 4 and addresses(value) == addresses(recipe), "exact same physical write address set")
    return value


def ownership_delta(observer, before, after, tokens, root, views, aliases):
    for handle in tokens:
        expected = observer.source_witness(before, handle)
        nodes = list(expected["node"])
        storages, versions = list(expected["storage"]), list(expected["version"])
        if handle == root:
            nodes[26] += views
            nodes[75] += views
        storages[5] += views + aliases
        versions[3] += views + aliases
        expected.update(node=tuple(nodes), storage=tuple(storages), version=tuple(versions))
        need(expected == observer.source_witness(after, handle), "complete prior descriptor/resources changed only exact ownership counts")


def phase(session, sample, number, handles, root, owned, public, prefix=()):
    expected = sample["stages"][number]
    names = sorted(expected["tensors"])
    commands = list(prefix)
    for name in names:
        commands.extend([(147, 1, 2, handles[name]), (147, 1, 3, handles[name])])
    label = sample["case"]["input"]["id"] + "/" + expected["name"]
    responses = session.call(commands, label)
    need(all(row["value"] == 1 and row["payload"] == b"" for row in responses[:len(prefix)]), "exact public release acknowledgments")
    actual = session.memory(label + "/owner")
    actual.population(owned, public)
    for index, name in enumerate(names):
        at = len(prefix) + 2 * index
        observe(actual, handles[name], expected["tensors"][name], responses[at], responses[at + 1], 0 if name == "root" else root)
    return actual


def replay_case(session, sample, number, recorded):
    recipe = sample["case"]["input"]
    label = recipe["id"]
    reply = session.call([r.creation(recipe), (147, 1, 2, r.ref(1)), (147, 1, 3, r.ref(1))], label + "/create")
    root = reply[0]["value"]
    need(reply[0]["payload"] == b"", "one root capability")
    current = session.memory(label + "/created")
    original = observe(current, root, sample["stages"][0]["tensors"]["root"], reply[1], reply[2], 0)
    current.population([root], [root])
    handles, owned, public = {"root": root}, [root], [root]

    def create_view(index, before):
        operation = sample["operations"][index]
        request = operation["request"]
        name = request["name"]
        result = session.call([r.view(handles[request["parent"]], request),
                               (147, 1, 2, r.ref(1)), (147, 1, 3, r.ref(1))], label + "/view/" + name)
        token = result[0]["value"]
        need(result[0]["opcode"] == 159 and result[0]["payload"] == b"" and token not in handles.values(),
             "fresh actual view descriptor")
        after = session.memory(label + "/view-owner/" + name)
        physical = observe(after, token, operation["result"], result[1], result[2], root)
        need(physical["base_node"] == original["node"] and physical["base_incarnation"] == original["incarnation"]
             and physical["version_snapshot"] == operation["result"]["identity"]["version"], "original root incarnation and creation Version snapshot")
        ownership_delta(session.observer, before, after, owned, root, 1, 0)
        handles[name] = token
        owned.append(token)
        public.append(token)
        after.population(owned, public)
        return after

    for index in range(4):
        current = create_view(index, current)
    initial_read = phase(session, sample, 1, handles, root, owned, public)
    need(initial_read.raw == current.raw, "all initial reads are physically read-only")
    current = initial_read
    recipe_alias = fill_alias(recipe)
    metadata = [recipe_alias["dtype"], len(recipe_alias["shape"]), recipe_alias["offset"], recipe_alias["storage_elements"],
                *recipe_alias["shape"], *recipe_alias["strides"]]
    raw = struct.pack("<" + "Q" * len(metadata), *metadata)
    replies = session.call([(147, 1, 6, root, r.Payload(raw), len(raw), 0, 0)], label + "/fill-alias")
    alias = replies[0]["value"]
    need(alias not in handles.values() and replies[0]["payload"] == b"", "fresh temporary alias")
    before_fill = session.memory(label + "/fill-alias-owner")
    value = before_fill.tensor(alias)
    need(not value["is_view"] and value["base_handle"] == 0 and value["shape"] == recipe_alias["shape"]
         and value["strides"] == recipe_alias["strides"] and value["offset"] == recipe["offset"]
         and value["storage"] == original["storage"] and value["version_handle"] == original["version_handle"],
         "legacy-fill interop descriptor is detached with identical physical Storage/Version")
    ownership_delta(session.observer, current, before_fill, owned, root, 0, 1)
    before_fill.population(owned + [alias], public + [alias])
    word = {0: 0x3f400000, 1: 1, 2: (1 << 64) - 7, 4: 0x3fe8000000000000, 5: 0x3a00, 6: 0x3f40}[recipe["dtype"]]
    filled = session.call([(100, alias, word, 0)], label + "/fill-shared-version")
    need(filled[0]["value"] == 1 and filled[0]["payload"] == b"", "one actual typed fill")
    mutated = session.memory(label + "/mutated-owner")
    expected_bytes = bytearray(before_fill.raw)
    storage, physical = before_fill.storage(original["storage"])
    literal = bytes.fromhex(sample["stages"][2]["tensors"]["root"]["snapshot"]["physical_hex"])
    need(len(literal) == len(physical) == storage[3], "entire literal actual Torch Storage extent")
    start = before_fill.start + storage[2]
    expected_bytes[start:start + len(literal)] = literal
    version_slot = original["version_handle"] & 0xffffff
    version_offset = session.observer.base.BASE + 128 + (2 * before_fill.slots + version_slot - 1) * 64 + 16
    struct.pack_into("<Q", expected_bytes, version_offset, 1)
    need(mutated.raw == bytes(expected_bytes), "entire actual Owner differs only in actual Torch data bytes and one shared Version increment")
    mutated.population(owned + [alias], public + [alias])
    current = phase(session, sample, 2, handles, root, owned, public, [(147, 1, 5, alias)])
    ownership_delta(session.observer, mutated, current, owned, root, 0, -1)
    public.remove(root)
    public.remove(handles["transposed"])
    owned.remove(handles["transposed"])
    current = phase(session, sample, 3, handles, root, owned, public,
                    [(147, 1, 5, root), (147, 1, 5, handles["transposed"])])
    retained = current.tensor(root, require_public=False)
    need(retained["public_count"] == 0 and retained["view_children"] == 3, "exact private root retention without public permission")
    for key in ("shape", "strides", "offset", "numel", "width", "storage_bytes", "physical_hex", "logical_hex"):
        need(retained[key] == sample["stages"][2]["tensors"]["root"]["snapshot"][key], "exact retained actual Torch root " + key)
    for name in ("root", "transposed"):
        session.call([(147, 1, 2, handles[name])], label + "/stale-query/" + name, 1)
        session.call([(159, 1, 1, handles[name], 0, 0, 0, 0)], label + "/stale-view/" + name, 1)
    current = create_view(4, current)
    later = phase(session, sample, 4, handles, root, owned, public)
    need(later.raw == current.raw, "complete Owner unchanged after post-parent-release reads")
    current = later
    for name in ("permuted", "identity"):
        owned.remove(handles[name])
        public.remove(handles[name])
    current = phase(session, sample, 5, handles, root, owned, public,
                    [(147, 1, 5, handles[name]) for name in ("permuted", "identity")])
    for name in ("permuted", "identity"):
        session.call([(147, 1, 2, handles[name])], label + "/stale-query/" + name, 1)
    released = session.call([(147, 1, 5, handles[name]) for name in ("descendant", "survivor")], label + "/release-final")
    need(all(row["value"] == 1 and row["payload"] == b"" for row in released), "final releases")
    final = session.memory(label + "/reclaimed")
    final.population([], [])
    for kind, token in ((2, original["storage"]), (3, original["version_handle"])):
        at = session.observer.base.BASE + 128 + ((kind - 1) * final.slots + (token & 0xffffff) - 1) * 64
        need(final.q(at) != token >> 32 or final.q(at + 8) != 1, "former shared Storage/Version no longer live")
    for name in ("descendant", "survivor"):
        session.call([(147, 1, 2, handles[name])], label + "/stale-query/" + name, 1)
    expected_record = dict(index=number, id=label, handles=handles, mutation_alias=alias,
                           mutation_alias_shape=recipe_alias["shape"], mutation_alias_strides=recipe_alias["strides"],
                           exact_mutation_address_set=True, actual_reference_views=5, shared_version_mutations=1,
                           retained_root_permission_refusals=2, stale_refusals=8, all_owners_reclaimed=True,
                           end_frame=session.at, status="PASS", session=session.path.name)
    need(recorded == expected_record, "case summary reproduced from complete actual raw records")


def verify(execution, reference, build_report):
    report = r.json_file(execution / "report.json")
    inputs = r.json_file(execution / "inputs.json")
    need(report["schema"] == "heptatorch.rankn-views-chain-native.v1" and report["native_executed"] is True
         and report["torch_executed"] is False and report["model_execution_used"] is False,
         "native chain execution provenance")
    need(report["full_pytorch_rewrite_complete"] is False and report["direct_rankn_fill_api_claimed"] is False
         and report["mutation_via_exact_address_set_legacy_alias"] is True, "precise implemented API scope")
    reader = module(HERE / "chain_readback.py", "chain_actual_reference_audit")
    rows, audit = reader.load_reference(reference, REPO / "tests")
    need(audit == inputs["reference_audit"], "all actual pinned Torch reference records re-admitted")
    inventory = {"tests/differentiable_view_native_review/" + name for name in ("protocol.py", "owner_client.py")}
    inventory |= {"tests/rankn_tensor/observer.py", "tests/rankn_tensor/cases.py", "tests/rankn_views/cases.py"}
    inventory |= {"tests/" + name for name in reader.PRODUCERS}
    inventory |= {"tests/rankn_views/" + name for name in ("native_replay.py", "support.py", "observer.py", "owner_cas.py",
                  "build_binding.py", "chain_native.py", "chain_replay.py", "chain_readback.py")}
    need(set(inputs["sources"]) == inventory, "all19 complete producer/source records")
    for name, digest in inputs["sources"].items():
        need(sha((execution / "producer" / name).read_bytes()) == digest == sha((REPO / name).read_bytes()), "exact source " + name)
    binder = module(HERE / "build_binding.py", "chain_full_cold_binding")
    bound = binder.bind_build(build_report, build_report.parent / "heptatorch")
    for key, value in inputs["build"].items():
        if key != "report_path":
            need(bound[key] == value, "exact selected cold image: " + key)
    need(inputs["build"] == report["build"], "same build across captured records")
    observer = module(HERE / "observer.py", "chain_physical_owner_reader")
    cas_module = module(HERE / "owner_cas.py", "chain_lossless_owner_reader")
    cas = cas_module.Reader(execution / "owner-cas")
    records = r.json_lines(execution / "cases.jsonl")
    selection = inputs["selected_case_ids"]
    need(inputs["batch_cases"] == 16 and len(selection) == len(set(selection)), "fixed partition and unique explicit selection")
    session = None
    done = frames = owners = rollback = children = 0
    for number, sample in enumerate(rows):
        if selection and sample["case"]["input"]["id"] not in selection:
            continue
        if session is None:
            session = r.Session(execution / f"batch-{children:04d}", bound, cas, observer, report["sessions"][children])
            session.call([], "initialize")
        need(done < len(records), "complete ordered case records")
        replay_case(session, sample, number, records[done])
        done += 1
        if done % 16 == 0:
            session.finish()
            frames += session.at
            owners += session.owner_at
            rollback += session.rollback_bytes
            children += 1
            session = None
            print(json.dumps(dict(stage="pure-view-chain-replay", cases=done)), flush=True)
    if session is not None:
        session.finish()
        frames += session.at
        owners += session.owner_at
        rollback += session.rollback_bytes
        children += 1
    complete = not selection
    need(done == (208 if complete else len(selection)) and len(records) == done, "every selected actual reference row")
    need(children == (done + 15) // 16 == len(report["sessions"])
         and len({row["pid"] for row in report["sessions"]}) == children, "all distinct native child processes")
    need(report["cases"] == report["lifetime_cases"] == report["shared_version_mutations"] == done
         and report["actual_reference_views"] == 5 * done and report["logical_output_reads"] == 25 * done,
         "complete actual semantic and lifetime census")
    need(report["retained_root_permission_refusals"] == 2 * done and report["stale_refusals"] == 8 * done,
         "all stale public capability refusals")
    need(report["frames"] == frames == 22 * done + children and report["owner_observations"] == owners == 30 * done
         and report["rollback_bytes"] == rollback and report["complete_reference_matrix"] is complete, "all physical observations and rollback")
    need(report["status"] == ("PASS_RANKN_VIEWS_CHAIN_NATIVE_MATRIX" if complete else "PASS_RANKN_VIEWS_CHAIN_NATIVE_SMOKE"),
         "exact full/smoke qualification status")
    owner_paths = list((execution / "owner-cas/owners").iterdir())
    block_paths = list((execution / "owner-cas/blocks").iterdir())
    need({path.stem for path in owner_paths} == cas.used_owners
         and {path.stem for path in block_paths} == cas.used_blocks, "every retained Owner and physical block consumed")
    store = report["owner_cas"]
    raw_bytes = sum(row["length"] for number in range(children)
                    for row in r.json_lines(execution / f"batch-{number:04d}/owners.jsonl"))
    need(store["schema"] == "heptatorch.whole-owner-cas.v1" and store["block_bytes"] == 65536
         and store["unique_owners"] == len(owner_paths) and store["unique_blocks"] == len(block_paths)
         and store["actual_observations"] == owners and store["cumulative_raw_bytes"] == raw_bytes
         and store["full_raw_owner_bytes_retained"] is True
         and store["stored_compressed_block_bytes"] == sum(path.stat().st_size for path in block_paths), "complete lossless evidence population")
    for name, digest in inputs["sources"].items():
        need(sha((REPO / name).read_bytes()) == digest, "reader inputs remain unchanged: " + name)
    need(binder.bind_build(build_report, build_report.parent / "heptatorch") == bound, "entire cold binding unchanged after replay")
    return dict(status="PASS_RANKN_VIEWS_CHAIN_PURE_REPLAY" if complete else "PASS_RANKN_VIEWS_CHAIN_SMOKE_REPLAY",
                cases=done, actual_reference_views=5 * done, shared_version_mutations=done,
                lifetime_cases=done, logical_output_reads=25 * done, stale_refusals=8 * done,
                retained_root_permission_refusals=2 * done, native_children=children,
                frames=frames, owner_observations=owners, rollback_bytes=rollback,
                cumulative_owner_bytes=raw_bytes, unique_whole_owners=len(owner_paths), unique_raw_blocks=len(block_paths),
                complete_reference_matrix=complete, native_executed=False, torch_executed=False,
                raw_traffic_reconstructed=True, all_physical_owner_bytes_verified=True,
                mutation_via_exact_address_set_legacy_alias=True, direct_rankn_fill_api_claimed=False,
                source_sha256=bound["source_sha256"], native_sha256=bound["native_sha256"],
                execution_report_sha256=sha((execution / "report.json").read_bytes()),
                reader_sha256=sha(Path(__file__).read_bytes()), full_pytorch_rewrite_complete=False)


def deny_live(event, args):
    if event in ("subprocess.Popen", "os.system", "os.posix_spawn", "os.posix_spawnp", "os.fork", "os.forkpty"):
        raise RuntimeError("pure chain reader refuses live execution")
    if event == "import" and args and (args[0] == "torch" or args[0].startswith("torch.")):
        raise RuntimeError("pure chain reader refuses Torch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("execution", "reference", "build-report", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    need(__debug__ and "torch" not in sys.modules and not args.output.exists(), "pure assertions and fresh output")
    sys.addaudithook(deny_live)
    result = verify(args.execution.resolve(), args.reference.resolve(), args.build_report.resolve())
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
