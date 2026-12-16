"""Actual720 F32 view/clear/private-graph lifetimes; original transport and numerical comparator."""
import collections
import struct

import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_admission_path = HERE / "admission.py"
_admission_raw = _admission_path.read_bytes()
assert hashlib.sha256(_admission_raw).hexdigest() == "ea508d28b2efb1dca094d0665c303896c568a1715651afc5236c94d691d4bded"
_admission_spec = importlib.util.spec_from_file_location("capacity2409_F32_lifecycle_exact_admission", _admission_path)
admission = importlib.util.module_from_spec(_admission_spec)
exec(compile(_admission_raw, str(_admission_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _admission_path.read_bytes() == _admission_raw

fixtures = admission.load(HERE / "cases.py", "f32_lifecycle_frozen720_cases",
                          "49d8e8a8abd6017f6fa0c3c94158948187f185e74c063d0eed389bab4d9b7242")
reader = admission.load(HERE / "reference_rows.py", "f32_lifecycle_full_actual_reader",
                        "a73a4bba938bf10e79580ae8edc5dae36064ed124b22cdeab5f978e0b160bd7f")
observer = admission.load(HERE / "observer.py", "f32_lifecycle_full_owner",
                          "a377baf5c34de0beb5dd1b939d176ad8ac9e6149d48a5b8f56f060f59549c59a")
_original_path = ROOT / "tests/rankn_triangle_autograd_v1/native.py"
_replay_path = ROOT / "tests/rankn_triangle_autograd_v1/replay.py"
original_replay = admission.load(_replay_path, "f32_lifecycle_unchanged_physical_replay",
                                admission.ORIGINAL_PINS[_replay_path.relative_to(ROOT).as_posix()])
original = original_replay.native
admission.need(Path(original.__file__).resolve(strict=True) == _original_path.resolve(strict=True)
               and admission.sha(_original_path.read_bytes()) ==
                   admission.ORIGINAL_PINS[_original_path.relative_to(ROOT).as_posix()]
               and original.s is original_replay.s
               and original.s.wire.Payload is original_replay.s.wire.Payload,
               "one complete unchanged native/transport/Protocol.Payload module for live and replay")
s, need, compare = original.s, original.s.need, original.compare
SUCCESS = "PASS_NATIVE_F32_V2_COMPLETE_LIFECYCLE720_EXPLICIT_OWNERSHIP_V4"
REPLAY_SUCCESS = "PASS_COMPLETE_F32_V2_LIFECYCLE720_PHYSICAL_READBACK_EXPLICIT_OWNERSHIP_V4"
WORKSPACE_NATIVE_SOURCE = {"functions":2413,"sha256":"74b4dbd2960db22d76bccaff91a7997281e6a7583a41d2905e0d9657012eada9"}


class Runner(original.Runner):
    def memory(self, label):
        return observer.Memory(self.owner(label)["bytes"])


class Replay(original_replay.Replay):
    def memory(self, label):
        return observer.Memory(self.owner(label)["bytes"])


def public_count(word):
    need(type(word) is int and (word in (0, 1) or
         word >> 32 == 1 and 2 <= (word & 0xffffffff) <= 0xffffffff),
         "literal zero/one or original encoded multiple public references")
    return word if word in (0, 1) else word & 0xffffffff


def decode(memory, token, public):
    row = memory.row(1, token)
    node = memory.node(row[6])
    parent_row = node[5] != 60011 or memory.node(node[6])[30] == 1
    return memory.tensor(token, require_public=public, require_parent_tensor_row=parent_row)


def backward(entry, target, seed, keep):
    need(entry in fixtures.ENTRIES and keep in (0, 1), "one fixed actual public backward entry")
    return (57, target, seed, keep) if entry == 57 else (entry, 2, 1, target, seed, keep, 0, 0)


def getter(entry, target):
    need(entry in fixtures.ENTRIES, "one fixed actual public gradient getter")
    return (91, target) if entry == 57 else (entry, 2, 2, target, 0, 0, 0, 0)


def clear(entry, target):
    need(entry in fixtures.ENTRIES, "one fixed actual public gradient clear")
    return (92, target, 0) if entry == 57 else (entry, 2, 3, target, 0, 0, 0, 0)


def view(target, geometry):
    shape, strides = geometry["shape"], geometry["strides"]
    need(2 <= len(shape) == len(strides) <= 4, "complete native80-byte F32 view geometry")
    raw = struct.pack("<10Q", len(shape), *shape, *([0] * (4 - len(shape))),
                      *strides, *([0] * (4 - len(strides))), geometry["offset"])
    return (221, 2, 7, target, s.wire.Payload(raw), len(raw), 0, 0)


def release(target, entry):
    need(entry in (41, 6, 10), "one original or explicit v2 public release entry")
    return (41, target) if entry == 41 else (221, 2, entry, target, 0, 0, 0, 0)


def acquire_command(token):
    need(type(token) is int and token > 0, "one actual public F32 Tensor handle")
    return (221, 2, 12, token, 0, 0, 0, 0)


def bound_gradient_ownership(memory, target):
    target_row = memory.row(1, target)
    node = memory.node(target_row[6])
    need(node[24] == target and node[30] == node[38] == 1 and public_count(node[25]) > 0,
         "actual public target before the original gradient getters")
    need(node[45] in (0, 1), "literal original gradient-presence flag")
    if not node[45]:
        need(node[48] == node[49] == 0, "absent binding has no gradient node or incarnation")
        return None
    gradient = memory.node(node[48])
    row = memory.row(1, gradient[24])
    need(gradient[30] == gradient[38] == 1 and gradient[40] == node[49]
         and row[6] == node[48] and gradient[72] == 0 and 2 <= gradient[0] <= 4,
         "complete actually bound F32 gradient node, incarnation and real Tensor row")
    return dict(node=node[48], incarnation=gradient[40], token=gradient[24],
                public=public_count(gradient[25]))


def acquire_public(run, tokens, label):
    """Execute real native acquisitions; compare every Owner byte against only the exact count-word delta."""
    tokens = list(tokens)
    need(tokens and all(type(token) is int and token > 0 for token in tokens),
         "nonempty actual explicit public-acquire request population")
    before = run.owner(label + ":before-explicit-acquire")
    memory = observer.Memory(before["bytes"])
    expected = bytearray(before["bytes"])
    groups = collections.Counter(tokens)
    identities = {}
    for token, amount in groups.items():
        row = memory.row(1, token)
        index = row[6]
        node = memory.node(index)
        count = public_count(node[25])
        need(node[24] == token and node[30] == node[38] == 1 and count > 0
             and node[72] == 0 and 2 <= node[0] <= 4
             and amount > 0 and count + amount <= 0xffffffff,
             "whole already-public F32 rank2-to4 descriptor and bounded added references")
        page = memory.q(4096 + (index >> 8) * 8)
        need(page & observer.base.TAG, "actual descriptor page is in the Owner arena")
        offset = memory.start + (page & (observer.base.TAG - 1)) + (index & 255) * 672 + 25 * 8
        need(memory.q(offset) == node[25], "exact public-count word in the full actual descriptor")
        struct.pack_into("<Q", expected, offset, (1 << 32) | (count + amount))
        identities[token] = (index, node[40], count, amount)
    replies = run.call([acquire_command(token) for token in tokens], label)
    need(len(replies) == len(tokens)
         and all(reply["value"] == token and reply["payload"] == b""
                 for token, reply in zip(tokens, replies)),
         "every real acquire returns the same actual Tensor handle without a payload")
    after = run.owner(label + ":after-explicit-acquire")
    need(before["live"] == after["live"] == 1 and before["length"] == after["length"]
         and after["bytes"] == bytes(expected),
         "entire committed Owner differs only at the actual acquired public-count words")
    actual = observer.Memory(after["bytes"])
    for token, (index, incarnation, count, amount) in identities.items():
        row, node = actual.row(1, token), actual.node(index)
        need(row[6] == index and node[24] == token and node[40] == incarnation
             and public_count(node[25]) == count + amount,
             "each acquired descriptor retains its complete handle and incarnation")
    return replies


def three_exports(run, target, schedule, label):
    before = bound_gradient_ownership(run.memory(label + ":before-getters"), target)
    need(before is not None and before["public"] == 0,
         "first caller ownership starts with the actual privately bound gradient")
    replies = run.call([getter(entry, target) for entry in schedule], label)
    handles = [reply["value"] for reply in replies]
    need(len(handles) == 3 and len(set(handles)) == 1 and handles[0] > 0
         and all(reply["payload"] == b"" for reply in replies),
         "all three actual public entries export the same live gradient Tensor handle")
    published = run.memory(label + ":after-idempotent-getters")
    value = decode(published, handles[0], True)
    need((value["identity"]["node"], value["identity"]["incarnation"]) ==
             (before["node"], before["incarnation"])
         and public_count(value["descriptor_words"][25]) == 1,
         "three original getters publish the same gradient once without implicitly acquiring references")
    acquire_public(run, [handles[0], handles[0]], label + ":acquire-two-owned-references")
    return handles[0]


def checked_getters(run, public, schedule, reference, label):
    before = run.memory(label + ":before-temporary-getters")
    bound_before = {name: bound_gradient_ownership(before, token) for name, token in public.items()}
    commands, names = [], []
    for name, token in public.items():
        names.append(name)
        commands.extend([(59, token), *(getter(entry, token) for entry in schedule)])
    replies = run.call(commands, label + ":all-three-getters")
    exports, records = [], {}
    for index, name in enumerate(names):
        present, *gradients = replies[4 * index:4 * index + 4]
        values = [row["value"] for row in gradients]
        expected = reference["gradients"].get(name)
        need(present["value"] in (0, 1) and bool(present["value"]) == (expected is not None)
             and len(set(values)) == 1 and bool(values[0]) == bool(present["value"])
             and all(row["payload"] == b"" for row in (present, *gradients)),
             "all original presence and three actual getter interfaces agree with actual Torch None/bound state")
        if values[0]:
            exports.extend(values)
        records[name] = dict(present=present["value"], entries=list(schedule), handles=values)
    if exports:
        published = run.memory(label + ":after-idempotent-temporary-getters")
        groups, prior, acquire = collections.Counter(exports), {}, []
        for name, record in records.items():
            token = record["handles"][0]
            old = bound_before[name]
            if not token:
                need(old is None, "absent gradient getters do not create an actual gradient")
                continue
            need(old is not None, "successful getters observe an already bound gradient")
            value = decode(published, token, True)
            key = (value["identity"]["node"], value["identity"]["incarnation"])
            need(key == (old["node"], old["incarnation"])
                 and public_count(value["descriptor_words"][25]) == max(old["public"], 1)
                 and (old["public"] == 0 or token == old["token"]),
                 "original getters preserve existing owned references and only publish a private gradient once")
            need(token not in prior or prior[token] == old["public"],
                 "all roles sharing one actual gradient agree on its prior public ownership")
            prior[token] = old["public"]
        need(set(prior) == set(groups), "all temporary exports have complete actual prior-ownership records")
        for token, amount in groups.items():
            additional = amount - int(prior[token] == 0)
            need(amount >= 3 and additional > 0, "publication contributes at most one temporary reference")
            acquire.extend([token] * additional)
        acquire_public(run, acquire, label + ":acquire-temporary-getter-references")
        held = run.memory(label + ":temporary-owned-counts")
        for token, amount in groups.items():
            value = decode(held, token, True)
            need(public_count(value["descriptor_words"][25]) == prior[token] + amount,
                 "temporary getter references are added without consuming existing caller holds")
        replies = run.call([(41, token) for token in exports], label + ":release-temporary-getters")
        need(all(row["value"] == 1 and row["payload"] == b"" for row in replies),
             "every real temporary export releases exactly one reference")
        restored = run.memory(label + ":after-temporary-releases")
        for name, old in bound_before.items():
            current = bound_gradient_ownership(restored, public[name])
            need((old is None and current is None) or
                 (old is not None and current is not None
                  and (current["node"], current["incarnation"], current["public"]) ==
                      (old["node"], old["incarnation"], old["public"])
                  and (old["public"] == 0 or current["token"] == old["token"])),
                 "all actual prior gradient bindings and caller-owned public references restored")
    return records


def public_queries(run, decoded, before, label):
    unique = {value["identity"]["tensor_handle"]: value for value in decoded.values()}
    commands = []
    for token, value in unique.items():
        commands.extend(((13, token), (39, token, 0, value["numel"]),
            (221, 2, 4, token, 0, 0, 0, 0), (221, 2, 5, token, 0, 0, 0, 0),
            (221, 2, 8, token, 0, 0, 0, 0), (221, 2, 9, token, 0, 0, 0, 0)))
    replies = run.call(commands, label + ":original-and-v2-public-query")
    for index, (token, value) in enumerate(unique.items()):
        legacy, logical, query4, read5, query8, read9 = replies[6 * index:6 * index + 6]
        original.check_wire(value, legacy, logical)
        node = value["descriptor_words"]
        expected = (1, 0, value["rank"], value["numel"], value["offset"], value["storage_bytes"] // 4,
            value["identity"]["storage_handle"], value["identity"]["version_handle"], value["version"],
            int(value["identity"]["requires_grad"]), int(value["identity"]["is_view"]),
            node[83], 0, 0, *value["shape"], *value["strides"])
        for query in (query4, query8):
            need(query["opcode"] == 221 and query["value"] == 1
                 and len(query["payload"]) == 112 + 16 * value["rank"]
                 and struct.unpack("<" + "Q" * len(expected), query["payload"]) == expected,
                 "all actual v2 rankN metadata words, including retention flag83 rather than a synthetic base handle")
        for read in (read5, read9):
            need(read["opcode"] == 221 and read["value"] == 1
                 and read["payload"].hex() == value["logical_hex"],
                 "entire actual v2 value response uses native value1 and complete logical bytes")
    after = run.owner(label + ":public-query-after")
    need(after["bytes"] == before["bytes"] and after["length"] == before["length"],
         "all six public query interfaces preserve every complete Owner byte")
    return dict(tensors=len(unique), queries=len(commands),
                owner_sha256=s.sha(before["bytes"]), all_owner_bytes_unchanged=True)


def wire_abi():
    need(original is original_replay.native and s is original_replay.s
         and s.wire.Payload is original_replay.s.wire.Payload,
         "one actual original producer/reader Protocol.Payload class")
    records, payloads, total_bytes = [], 0, 0
    for row in fixtures.cases():
        commands = [s.create(row["input"]), (202, 1, 1, s.wire.reference(1)),
                    s.create(row["seed"]), view(101, row["view"])]
        actual_payloads = [value for command in commands for value in command
                           if isinstance(value, s.wire.Payload)]
        need(len(actual_payloads) == 5
             and all(isinstance(value, original_replay.s.wire.Payload) for value in actual_payloads),
             "all actual source/seed geometry/data and v2 view payload objects match the physical reader class")
        live = s.wire.packet(commands)
        retained = original_replay.s.wire.packet(commands)
        need(live == retained, "entire original serializers agree without payload conversion or repacking")
        records.append(dict(id=row["id"], packet=admission.gate_identity(live)))
        payloads += len(actual_payloads)
        total_bytes += len(live)
    need(len(records) == 720 and payloads == 3600, "all720 construction geometries and3600 real Payload instances")
    return dict(status="PASS_COMPLETE_LIFECYCLE720_SHARED_PAYLOAD_ABI",
        cases=720, actual_payload_objects=payloads, complete_request_bytes=total_bytes,
        complete_packet_identities_sha256=fixtures.digest(records),
        original_native_module_shared=True, original_Payload_class_shared=True,
        actual_original_serializers_executed=True, payload_repacking_used=False,
        native_executed=False, torch_executed=False)


def predicate_modules():
    return dict(native=original, original_replay=original_replay,
        replay_native=original_replay.native, transport=original.s, wire=original.s.wire,
        process_transport=original.s.wire.transport, primitive_owner=original.observer.base,
        original_owner=original.observer, original_view_owner=original.s.observer,
        original_reference=original.reader, original_cases=original.cases, original_cas=original_replay.cas,
        current_observer=observer, current_reference=reader, current_cases=fixtures)


def predicate_census():
    derivation = admission.load(HERE / "derive.py", "f32_lifecycle_complete_code_value_binding",
                                "9fbcd2d1ef06af47167f6b2e64928db98c8f4b81b69a977be9a7840c7f54a722")
    rows = {}
    for label, module in predicate_modules().items():
        path = Path(module.__file__).resolve(strict=True)
        raw = path.read_bytes()
        relative = path.relative_to(ROOT).as_posix()
        expected = admission.ORIGINAL_PINS.get(relative)
        need(expected is None or s.sha(raw) == expected, "entire actual original predicate module")
        rows[label] = derivation.assert_actual_module(module)
    return rows


def resource_census(memory, tables, all_tables, nodes, data_counts, version_counts):
    """Bind every private F32 workspace to its live descriptor, Buffer and Storage."""
    page_storages, page_buffers = tables.descriptor_pages()
    workspaces, workspace_counts, buffer_owners, storage_owners = {}, collections.Counter(), {}, {}
    for index, node in sorted(nodes.items()):
        need(memory.node(index) == node and node[38] == 1,
             "workspace classification uses the actual complete live descriptor")
        pointer, handle = node[20], node[32]
        if not (pointer or handle):
            continue
        need(pointer and handle and node[72] == 0 and node[4] == 1,
             "every F32 gradient workspace has both its actual pointer and private hold")
        need(handle in all_tables[6] and handle not in page_buffers and handle not in buffer_owners,
             "each private workspace Buffer has one exact descriptor reverse owner")
        hold = memory.row(6, handle)
        need(hold == all_tables[6][handle] and hold[3:] == (1, 0, 0, 0, 0),
             "all complete workspace Buffer words have the original private allocation ABI")
        token = hold[2]
        need(token in all_tables[2] and token not in page_storages and token not in storage_owners,
             "each workspace allocation has one exact private Storage and never a descriptor page")
        storage, physical = memory.storage(token)
        length = 4 * node[1]
        need(storage == all_tables[2][token] and storage[3] == len(physical) == length
             and storage[4] == (length + 15) // 16 * 16
             and storage[2] % 16 == 0 and storage[2] + storage[4] <= memory.pool
             and storage[6:] == (1, 0)
             and pointer == observer.base.TAG + storage[2],
             "complete F32 workspace Storage length, capacity, pointer, extent, implicit weak reference and live state")
        workspace_counts[token] += 1
        buffer_owners[handle], storage_owners[token] = index, index
        workspaces[str(index)] = dict(descriptor=index, incarnation=node[40],
            buffer_handle=handle, storage_handle=token, pointer=pointer,
            complete_buffer_row=list(hold), complete_storage_row=list(storage),
            physical_hex=physical.hex(), physical_bytes=len(physical), physical_sha256=s.sha(physical))
    complete_counts = data_counts + workspace_counts
    need(not set(complete_counts).intersection(page_storages)
         and set(all_tables[2]) == set(complete_counts) | page_storages
         and set(all_tables[3]) == set(version_counts)
         and set(all_tables[6]) == set(buffer_owners) | page_buffers,
         "all complete Storage, Version and Buffer rows have exact declared data, workspace or descriptor-page owners")
    need(all(not all_tables[kind] for kind in (4, 5, 7, 8)) and not memory.geometry_holds(),
         "this low-rank no-value-saving graph has no undeclared weak/SavedTensor/Generator/event/geometry resources")
    for token, count in complete_counts.items():
        storage = all_tables[2][token]
        need(storage[5] == count and storage[6:] == (1, 0),
             "exact data plus workspace Storage strong references, implicit weak reference and live state")
    for token, count in version_counts.items():
        version = all_tables[3][token]
        need(version[3] == count and version[4:] == (0, 0, 0, 0),
             "exact complete Version owner census without unrelated state")
    return dict(schema="heptatorch.f32-lifecycle-complete-workspace-ownership.v3",
        workspaces=workspaces,
        Buffer_to_descriptor={str(token): index for token, index in sorted(buffer_owners.items())},
        Storage_to_workspace_descriptor={str(token): index for token, index in sorted(storage_owners.items())},
        data_Storage_references={str(token): count for token, count in sorted(data_counts.items())},
        workspace_Storage_references={str(token): count for token, count in sorted(workspace_counts.items())},
        complete_Storage_references={str(token): count for token, count in sorted(complete_counts.items())},
        complete_Version_references={str(token): count for token, count in sorted(version_counts.items())},
        descriptor_page_Storages=sorted(page_storages), descriptor_page_Buffers=sorted(page_buffers),
        all_complete_resource_sets_equal=True, all_complete_reference_counts_equal=True,
        every_private_workspace_has_exact_reverse_owner=True,
        original_Version_and_other_table_and_geometry_predicates_preserved=True)


def workspace_source_abi(candidate):
    """Bind all workspace and explicit-ownership predicates to the complete admitted current image."""
    candidate_path = Path(candidate).resolve(strict=True)
    application = candidate_path.parent
    gate = admission.current_binding()
    inputs = gate.Inputs()
    artifact, inverse, binary, cold = gate.admit_application(application, inputs)
    report = inputs.json(candidate_path)
    proof_raw = inputs.read(application / "composed/source-admission.json")
    proof = __import__("json").loads(proof_raw)
    raw = inputs.read(application / "composed/aggregate.hepta", proof["source"])
    need(candidate_path == application / "candidate.json"
         and report["schema"] == "heptatorch.nested-options-int32-public-ad-acquire.cold-build.v1"
         and report["status"] == "PASS_COMPLETE2440_PUBLIC_ACQUIRE_NATIVE_BUILD_ONLY"
         and proof["schema"] == "heptatorch.nested-options-int32-public-ad-acquire.source.v1"
         and proof["status"] == "PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_INVERSES"
         and report["functions"] == proof["functions"] == artifact["functions"] == 2440
         and report["prefix"] == proof["prefix"] == "hianestedint32publicadacquire"
         and report["source_sha256"] == proof["source_sha256"] == artifact["source_sha256"] == s.sha(raw)
         and report["native_sha256"] == artifact["native_sha256"]
         and report["native_explicit_public_acquire_changed_functions"] == 1
         and report["native_explicit_public_acquire_added_functions"] == 0
         and proof["changed_parent_functions"] == ["f32_public_ad_v2_command"]
         and proof["added_functions"] == [] and proof["unchanged_parent_functions"] == 2439
         and proof["complete_original2440_and_every_ancestor_constructor_reexecuted"] is True
         and proof["complete_original2440_admission_equal_without_omitting_fields"] is True
         and proof["complete_parent_inverse"] is True
         and proof["original_all_getters_and_existing_acquire_and_drop_bodies_unchanged"] is True
         and proof["complete_original_clone_planner_and_Owner10_19_preserved"] is True,
         "whole original2440 constructor, one complete acquire edit, both cold builds and actual native artifacts")
    regex = __import__("re")
    pattern = regex.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", regex.M)
    header = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"

    def complete_functions(source, count, label):
        matches = list(pattern.finditer(source))
        functions = {match[1].decode(): match[0] for match in matches}
        need(source.startswith(header) and len(matches) == len(functions) ==
             len(regex.findall(rb"^fn ", source, regex.M)) == count,
             "every complete unique actual HIA declaration: " + label)
        position = len(header)
        for match in matches:
            need(match.start() == position, "every complete source byte has a function owner: " + label)
            position = match.end()
        need(position == len(source), "no unparsed source suffix: " + label)
        return functions

    functions = complete_functions(raw, 2440, "actual acquire2440")
    clone_proof = inputs.json(application / "clone2413/source-admission.json")
    clone_raw = inputs.read(application / "clone2413/aggregate.hepta", clone_proof["source"])
    need(clone_proof["status"] == "PASS_COMPLETE2413_CLONE_SOURCE_INVERSES"
         and clone_proof["functions"] == WORKSPACE_NATIVE_SOURCE["functions"] == 2413
         and clone_proof["source_sha256"] == report["complete_clone2413_parent_source_sha256"] ==
             WORKSPACE_NATIVE_SOURCE["sha256"] == s.sha(clone_raw),
         "whole frozen clone workspace source in the complete current constructor lineage")
    clone = complete_functions(clone_raw, 2413, "complete frozen clone2413")
    names = ("scalar_previous_typed_descriptor", "ensure_backward_work", "alloc", "hold_release",
             "incoming_drop_cache", "incoming_clear", "incoming_adopt_gradient",
             "gradient_accumulate", "dtype_original_graph_node_release")
    need(all(name in functions and name in clone for name in names)
         and all(functions[name] == clone[name] for name in names[:-1]),
         "all eight actual workspace construction, adoption and gradient bodies remain completely unchanged")
    old_name = "dtype_original_graph_node_release"
    alias_name = "tt60011_previous_graph_node_release"
    old_gc = clone[old_name]
    need(old_gc.count(("fn " + old_name + "(").encode()) == 1
         and (b'{"function":"' + old_name.encode() + b'"}') not in old_gc,
         "the complete original GC fallback has one definition and no renamed self-call")
    alias = old_gc.replace(("fn " + old_name + "(").encode(), ("fn " + alias_name + "(").encode())
    need(functions[alias_name] == alias
         and alias.replace(("fn " + alias_name + "(").encode(), ("fn " + old_name + "(").encode()) == old_gc,
         "every original F32 release predicate survives in the exact whole native fallback")
    gateways = inputs.read(ROOT / "tools/current_runtime/typed_triangle60011_v2/gateways.hepta",
        dict(sha256="f998d173d7f1aa8cacedd9a998bd30c32beb42edf5a684225ac68bdd91a94982"))
    kernels = inputs.read(ROOT / "tools/current_runtime/typed_triangle60011_v2/kernels.hepta",
        dict(bytes=37456, sha256="6fb91b8175bceb14fd15651678d20f1d63d74409c4e95d7d625823d4bd356f7e"))
    gateway_functions = {match[1].decode(): match[0] for match in pattern.finditer(gateways)}
    kernel_functions = {match[1].decode(): match[0] for match in pattern.finditer(kernels)}
    need(functions[old_name] == gateway_functions[old_name]
         and functions["tt60011_is_triangle"] == kernel_functions["tt60011_is_triangle"]
         and admission.gate_identity(functions[old_name]) ==
             dict(bytes=558, sha256="22e7f781d9448411d1ee58f278390d7e6b8995634655f474edc863e59d481aa2")
         and functions["rankn_adview_common_write_query"] == clone["rankn_adview_common_write_query"],
         "whole typed-only GC selector and gateway preserve the complete F32 fallback and public query ABI")
    acquisition = inputs.read(ROOT / "tools/current_runtime/f32_public_acquire_v1/changes.hepta",
        dict(bytes=15637, sha256="a361c797664d8f36d868d3212edcc703a7ad56f046ddf2edb982d0be58530e79"))
    acquire_functions = {match[1].decode(): match[0] for match in pattern.finditer(acquisition)}
    need(set(acquire_functions) == {"f32_public_ad_v2_command"}
         and functions["f32_public_ad_v2_command"] == acquire_functions["f32_public_ad_v2_command"],
         "the actual compiled F32 dispatcher implements the complete explicit221v2 action12 contract")
    ownership_names = ("gradient_get_public", "publish_tensor", "retained_publish_original",
        "native_softmin_protocol_public_count", "native_softmin_protocol_public_acquire",
        "drop_tensor", "finish_command", "public_node", "scalar_peek_public")
    need(all(functions[name] == clone[name] for name in ownership_names),
         "all nine original getters, exact count decoder, native acquire and drop policies remain whole")
    result = dict(schema="heptatorch.f32-native-workspace-source-binding.owned-v4",
        complete_actual_source=admission.gate_identity(raw), functions=len(functions),
        complete_actual_source_admission=admission.gate_identity(proof_raw),
        complete_actual_native=artifact["artifacts"]["heptatorch"],
        complete_actual_artifact_proof=admission.gate_identity(admission.canonical(artifact)),
        complete_actual_cold_pair=admission.gate_identity(admission.canonical(cold)),
        complete_actual_artifact_inverse=admission.gate_identity(admission.canonical(inverse)),
        complete_actual_policy_bodies={name: admission.gate_identity(functions[name]) for name in names},
        complete_original_clone_source=admission.gate_identity(clone_raw),
        complete_eight_original_workspace_bodies_unchanged=True,
        complete_original_GC_body=admission.gate_identity(old_gc),
        complete_original_GC_fallback=admission.gate_identity(functions[alias_name]),
        complete_typed_GC_gateway=admission.gate_identity(functions[old_name]),
        complete_typed_only_GC_predicate=admission.gate_identity(functions["tt60011_is_triangle"]),
        complete_original_GC_inverse=True, F32_uses_complete_original_GC_fallback=True,
        complete_original_query_body=admission.gate_identity(functions["rankn_adview_common_write_query"]),
        complete_original_ownership_policy_bodies={
            name: admission.gate_identity(functions[name]) for name in ownership_names},
        complete_actual_explicit_acquire_dispatcher=admission.gate_identity(functions["f32_public_ad_v2_command"]),
        explicit_acquire=dict(opcode=221, version=2, action=12, amount=1),
        exact_descriptor_pointer_word=20, exact_descriptor_private_Buffer_word=32,
        exact_descriptor_public_count_word=25, bytes_per_logical_element=4,
        every_complete_source_byte_bound=True, original_getters_remain_idempotent=True,
        native_source_modified_by_reader=False, old_numerical_qualification_transferred=False,
        all_inputs_unchanged=True, complete_inputs=inputs.recheck())
    need(inputs.recheck() == result["complete_inputs"], "entire source, artifact and original-policy inputs unchanged")
    return result


def capture_phase(run, context, reference, label):
    """Decode every actual live row and descriptor; no native numerical simulation."""
    row, public = context["row"], context["public"]
    expected = reference
    need(expected["label"] == label, "exact next actual-reference lifecycle phase")
    getter_records = checked_getters(run, public, row["entry_order"], expected, row["id"] + ":" + label)
    before = run.owner(row["id"] + ":" + label + ":whole-owner")
    memory, tables = observer.Memory(before["bytes"]), s.observer.Memory(before["bytes"])
    all_tables = {kind: tables.live_rows(kind) for kind in range(1, 9)}
    graph_alive = "result" in public
    nodes, tensors, forward, private_graph, counts = {}, {}, {}, {}, {}
    stable_fields = (0, 1, 4, 5, 6, 7, 9, 10, 22, 23, 29, 40, 72)

    def register(index, expected_public):
        node = memory.node(index)
        need(node[38] == 1 and node[30] in (0, 1)
             and public_count(node[25]) == expected_public,
             "exact live descriptor and original public reference count")
        if index in nodes:
            need(nodes[index] == node and counts[index] == expected_public, "same actual declared live descriptor")
        nodes[index], counts[index] = node, expected_public
        if node[30]:
            token = node[24]
            need(token in all_tables[1] and all_tables[1][token][6] == index,
                 "every declared Tensor-backed node owns its exact actual live row")
            tensors[token] = decode(memory, token, bool(expected_public))
        else:
            need(expected_public == 0 and not any(value[6] == index for value in all_tables[1].values()),
                 "rowless graph node owns no public Tensor or dangling row")
        return node

    if graph_alive:
        for name, initial in context["initial"].items():
            index = initial["identity"]["node"]
            node = register(index, int(name in public))
            old = initial["descriptor_words"]
            rank = initial["rank"]
            need(all(node[field] == old[field] for field in stable_fields)
                 and node[12:12 + rank] == tuple(initial["shape"])
                 and node[16:16 + rank] == tuple(initial["strides"]),
                 "entire retained graph geometry, edges, immutable operation and incarnation")
            if name in public:
                actual = tensors[public[name]]
                need(observer.stable(actual) == observer.stable(initial),
                     "every public forward Tensor is stable across complete lifetime transitions")
                compare(actual, expected["public_forward"][name], row["id"] + ":" + label + ":" + name)
                forward[name] = actual
            else:
                value = tensors.get(node[24]) if node[30] else None
                if value is not None:
                    need(observer.stable(value) == observer.stable(initial),
                         "all privately retained Tensor bytes, geometry, Storage and Version remain unchanged")
                private_graph[name] = dict(node=index, incarnation=node[40], descriptor_words=list(node),
                    tensor_row_present=bool(node[30]), tensor=value,
                    public_permission=False, physical_data_claimed_only_when_tensor_row_exists=True)
    need(set(forward) == set(public) == set(expected["public_forward"]), "complete actual public forward census")
    seed = None
    if context["seed"] is not None:
        seed_node = context["seed_initial"]["identity"]["node"]
        register(seed_node, 1)
        seed = tensors[context["seed"]]
        need(observer.stable(seed) == observer.stable(context["seed_initial"]),
             "entire actual seed data, geometry, identity and Version remain unchanged")
        compare(seed, expected["seed"], row["id"] + ":" + label + ":seed")
    else:
        need(expected["seed"] is None, "actual reference released its seed too")

    bound = {"root": None, "result": None}
    bound_nodes = {}
    if graph_alive:
        for name, initial in context["initial"].items():
            node = nodes[initial["identity"]["node"]]
            present = context["backwards"] > 0 and name in ("root", "result")
            if name == "root" and context["root_cleared"]:
                present = False
            need(node[45] == int(present), "exact retained/leaf gradient presence; no intermediate retained gradient")
            if not present:
                need(node[48] == node[49] == 0, "absent actual binding has zero node and incarnation")
                continue
            gradient_index = node[48]
            gradient = memory.node(gradient_index)
            need(gradient_index > 0 and gradient[38] == gradient[30] == 1
                 and gradient[40] == node[49], "complete bound gradient node/incarnation and real Tensor row")
            held = 0
            if name == "root":
                kind = "new" if context["new_node"] is not None else "old"
                held = context[kind + "_references"]
                need((gradient_index, gradient[40]) == context[kind + "_node"],
                     "all backwards retain the exact original caller-held leaf gradient node and incarnation")
            register(gradient_index, held)
            bound[name] = tensors[gradient[24]]
            bound_nodes[name] = gradient_index

    held_gradients = {}
    for kind in ("old", "new"):
        count = context[kind + "_references"]
        value = None
        if count:
            token = context[kind + "_handle"]
            index, incarnation = context[kind + "_node"]
            node = register(index, count)
            need(node[30] == 1 and node[40] == incarnation and node[24] == token,
                 "actual caller-held gradient keeps its complete Tensor handle and incarnation")
            value = tensors[token]
            compare(value, expected[kind + "_public_gradient"], row["id"] + ":" + label + ":" + kind)
            if kind == "old" and context["old_frozen"] is not None:
                need(observer.stable(value) == context["old_frozen"],
                     "cleared old gradient physical/logical bytes, identity and Version never change")
        else:
            need(expected[kind + "_public_gradient"] is None, "reference has the same released public export population")
        held_gradients[kind] = value

    root_observer = "public-root-grad" if "root" in public else \
                    "retained-public-gradient" if context["new_references"] else "unobservable-without-public-reference"
    need(root_observer == expected["root_gradient_observer"], "same actual observable public-reference access")
    gradients = dict(root=bound["root"] if "root" in public else held_gradients["new"],
                     result=bound["result"] if "result" in public else None)
    for name in ("root", "result"):
        need((gradients[name] is None) == (expected["gradients"][name] is None),
             "exact actual observable gradient None state")
        if gradients[name] is not None:
            compare(gradients[name], expected["gradients"][name], row["id"] + ":" + label + ":" + name + "-grad")
    if graph_alive and context["new_references"] == 0 and context["new_node"] is not None:
        need(bound["root"] is not None and context["final_new"] is not None
             and observer.stable(bound["root"]) == context["final_new"],
             "native bound-private gradient preserves its last actual observed value through public-reference releases")

    expected_nodes = set(nodes)
    actual_nodes = {index for index in range(1, memory.q(8)) if memory.node(index)[38]}
    need(actual_nodes == expected_nodes, "complete live graph, seed, bound-gradient and exported-gradient descriptor population")
    need(set(all_tables[1]) == set(tensors), "every complete actual Tensor row belongs to the declared lifetime population")
    data_counts = collections.Counter(value["identity"]["storage_handle"] for value in tensors.values())
    version_counts = collections.Counter(value["identity"]["version_handle"] for value in tensors.values())
    resource_owners = resource_census(memory, tables, all_tables, nodes, data_counts, version_counts)

    graph_refs, view_refs, grad_refs = collections.Counter(), collections.Counter(), collections.Counter()
    if graph_alive:
        for name, initial in context["initial"].items():
            index = initial["identity"]["node"]
            node = nodes[index]
            if node[5]:
                need(node[6] in expected_nodes and node[9] == 1, "one enabled actual graph-parent edge")
                graph_refs[node[6]] += 1
                if node[7]:
                    need(node[7] in expected_nodes and node[10] == 1, "second enabled shared-leaf graph edge")
                    graph_refs[node[7]] += 1
            if node[83]:
                need(name.startswith("view_") and node[83] == 1 and node[30] == 1
                     and node[80] in expected_nodes and nodes[node[80]][40] == node[81],
                     "every remaining true-view root edge owns a live exact ultimate root")
                view_refs[node[80]] += 1
            elif name.startswith("view_"):
                need(node[30] == 0, "a live view Tensor retains its root edge until its row is released")
            if node[48]:
                grad_refs[node[48]] += 1
    for index, node in nodes.items():
        need(node[26] == graph_refs[index] + view_refs[index] + grad_refs[index]
             and node[75] == view_refs[index] and node[50] == grad_refs[index],
             "every internal node/true-view-root/gradient reference has its complete actual reverse owner")
        if node[30]:
            retain = 1 if graph_alive and index == context["initial"]["result"]["identity"]["node"] else 0
            need(all_tables[1][node[24]][7] == retain,
                 "only the declared result retains gradients; no temporary reference flag survives a frame")
    public_decoded = dict(forward)
    if seed is not None:
        public_decoded["seed"] = seed
    for kind, value in held_gradients.items():
        if value is not None:
            public_decoded[kind + "-public-gradient"] = value
    queries = public_queries(run, public_decoded, before, row["id"] + ":" + label)
    return dict(label=label, public_forward=forward, private_graph=private_graph, seed=seed,
        gradients=gradients, private_or_public_bindings=bound,
        old_public_gradient=held_gradients["old"], new_public_gradient=held_gradients["new"],
        old_public_references=context["old_references"], new_public_references=context["new_references"],
        root_public="root" in public, result_public="result" in public,
        root_gradient_observer=root_observer, actual_three_getters=getter_records,
        complete_nodes={str(index): list(node) for index, node in sorted(nodes.items())},
        complete_tables={str(kind): {str(token): list(value) for token, value in sorted(rows.items())}
                         for kind, rows in all_tables.items()},
        exact_live_node_count=len(nodes), exact_live_tensor_count=len(tensors),
        whole_owner_bytes=len(before["bytes"]), whole_owner_sha256=s.sha(before["bytes"]),
        public_queries=queries, complete_internal_reference_census=True,
        complete_resource_ownership=resource_owners,
        Python_wrapper_liveness_not_equated_with_native_descriptor_lifetime=True)


def clone_source_abi(candidate):
    candidate_path = Path(candidate).resolve(strict=True)
    proof_path = candidate_path.parent / "capacity2409/source-admission.json"
    source_path = candidate_path.parent / "capacity2409/aggregate.hepta"
    gate = admission.current_binding()
    inputs = gate.Inputs()
    proof_raw = inputs.read(proof_path)
    proof = __import__("json").loads(proof_raw)
    candidate_report = inputs.json(candidate_path)
    raw = inputs.read(source_path, proof["source"])
    expected = dict(bytes=3811, sha256="ff53186bfe853f145f95c7e0be4c6827cf1b36640719fd5768b2c5efbe8c6dab")
    need(proof["status"] == "PASS_COMPLETE2409_CAPACITY_SOURCE_INVERSES"
         and proof["functions"] == 2409 and candidate_report["functions"] == 2440
         and proof["source_sha256"] == s.sha(raw)
         and candidate_report["complete_clone2413_parent_source_sha256"] == WORKSPACE_NATIVE_SOURCE["sha256"]
         and proof["changed_parent_functions"] == ["storage_capacity"]
         and proof["added_functions"] == [] and proof["unchanged_parent_functions"] == 2408
         and proof["complete_original2409_source_reconstructed"] is True
         and proof["complete_original2409_admission_reexecuted"] is True
         and proof["complete_original2405_and_F32_2388_and_common2384_inverses_reexecuted"] is True
         and proof["original_numerical_VJP_dispatch_root_Storage_Version_and_release_bodies_unchanged"] is True,
         "complete actual capacity2409 aggregate and current source/candidate identities")
    parent = proof["complete_original2409_source_admission"]
    donor = parent["complete_original_F32_2388_source_admission"]
    need(parent["status"] == "PASS_COMPLETE_INT32_AND_F32_PUBLIC_AD_SOURCE_INVERSES"
         and parent["functions"] == 2409 and parent["donor_functions"] == 2388
         and parent["complete_original_F32_donor_inverse"] is True
         and parent["complete_original_F32_graph_root_Storage_Version_release_and_I64_bodies_unchanged"] is True
         and parent["complete_interacting_call_closures"]["f32_public_ad_v2_command"]
                    ["complete_body_identities"]["rankn_adview_common_write_query"] == expected,
         "the entire current parent closure binds the unchanged complete query body")
    need(donor["status"] == "PASS_COMPLETE_F32_PUBLIC_AD_V2_SOURCE_INVERSES"
         and donor["functions"] == 2388
         and donor["complete_unchanged_parent_population"]["rankn_adview_common_write_query"] == expected
         and donor["complete_interacting_call_closures"]["f32_public_ad_v2_command"]
                    ["complete_body_identities"]["rankn_adview_common_write_query"] == expected,
         "complete original donor query function is the exact original14-word-plus-axes ABI")
    regex = __import__("re")
    pattern = regex.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", regex.M)
    found = list(pattern.finditer(raw))
    functions = {match[1].decode(): match[0] for match in found}
    header = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
    need(raw.startswith(header)
         and len(found) == len(functions) == len(regex.findall(rb"^fn ", raw, regex.M)) == 2409,
         "all complete current HIA functions have unique declarations")
    position = len(header)
    for match in found:
        need(match.start() == position, "no unparsed current aggregate bytes")
        position = match.end()
    need(position == len(raw)
         and admission.gate_identity(functions["rankn_adview_common_write_query"]) == expected,
         "actual current aggregate query bytes equal the full original query, not a donor-only assertion")

    current_proof_raw = inputs.read(candidate_path.parent / "clone2413/source-admission.json")
    current_proof = __import__("json").loads(current_proof_raw)
    current_raw = inputs.read(candidate_path.parent / "clone2413/aggregate.hepta", current_proof["source"])
    original2413 = current_proof["complete_original2413_source_admission"]
    need(current_proof["status"] == "PASS_COMPLETE2413_CLONE_SOURCE_INVERSES"
         and current_proof["functions"] == 2413 and candidate_report["functions"] == 2440
         and current_proof["source_sha256"] == candidate_report["complete_clone2413_parent_source_sha256"] ==
             WORKSPACE_NATIVE_SOURCE["sha256"] == s.sha(current_raw)
         and current_proof["changed_parent_functions"] == ["storage_capacity"]
         and current_proof["added_functions"] == [] and current_proof["unchanged_parent_functions"] == 2412
         and current_proof["complete_original2413_source_and_admission_reexecuted"] is True
         and current_proof["complete_parent_inverse"] is True
         and current_proof["complete_original_alloc_clone_migrate_release_bodies_unchanged"] is True
         and current_proof["original_numerical_VJP_dispatch_true225_Storage_Version_layout_and_release_bodies_unchanged"] is True
         and original2413["status"] == "PASS_COMPLETE2413_CAPACITY_LAYOUT_SOURCE_INVERSES"
         and original2413["functions"] == 2413 and original2413["parent_functions"] == 2409
         and original2413["parent"] == admission.gate_identity(raw)
         and original2413["complete_capacity_parent_admission"] == proof
         and original2413["complete_both_parent_sources_and_all_ancestor_admissions_reexecuted"] is True
         and original2413["original_current_dispatch_graph_true225_root_Storage_Version_and_release_bodies_unchanged"] is True,
         "current clone image and the entire frozen capacity source/query admission are the actual retained parent chain")
    current_found = list(pattern.finditer(current_raw))
    current_functions = {match[1].decode(): match[0] for match in current_found}
    need(current_raw.startswith(header) and len(current_found) == len(current_functions) ==
         len(regex.findall(rb"^fn ", current_raw, regex.M)) == 2413,
         "all current clone source functions have complete unique declarations")
    position = len(header)
    for match in current_found:
        need(match.start() == position, "no omitted current clone source byte")
        position = match.end()
    need(position == len(current_raw)
         and admission.gate_identity(current_functions["rankn_adview_common_write_query"]) == expected,
         "actual complete clone query body preserves the entire original public response ABI")
    workspace_names = ("scalar_previous_typed_descriptor", "ensure_backward_work", "alloc", "hold_release",
                       "incoming_drop_cache", "incoming_clear", "incoming_adopt_gradient",
                       "gradient_accumulate", "dtype_original_graph_node_release")
    need(all(current_functions[name] == functions[name] for name in workspace_names),
         "all nine actual current workspace construction, adoption and release bodies equal the full frozen capacity bodies")

    inventory = inputs.recheck()
    result = dict(whole_source_admission=admission.gate_identity(current_proof_raw),
        complete_current_aggregate_source=admission.gate_identity(current_raw),
        current_functions=len(current_functions), complete_query_function=expected,
        complete_frozen_capacity_source_admission=admission.gate_identity(proof_raw),
        complete_frozen_capacity_aggregate_source=admission.gate_identity(raw),
        complete_frozen_capacity_functions=len(functions),
        complete_original2413_source_admission_value=admission.gate_identity(admission.canonical(original2413)),
        complete_nine_workspace_bodies_unchanged=True,
        complete_parent_source_admission_value=admission.gate_identity(admission.canonical(parent)),
        complete_original_F32_source_admission_value=admission.gate_identity(admission.canonical(donor)),
        entire_current_HIA_function_extent_decoded=True, complete_bound_inputs=inventory,
        all_bound_inputs_unchanged=True, actual_response_headers_never_projected=True,
        complete_workspace_source_binding=workspace_source_abi(candidate))
    need(inputs.recheck() == inventory, "complete query ABI source/candidate inputs remain unchanged")
    return result


def source_abi(candidate):
    original = clone_source_abi(candidate)
    workspace = original["complete_workspace_source_binding"]
    need(original["complete_nine_workspace_bodies_unchanged"] is True
         and original["current_functions"] == 2413
         and workspace["functions"] == 2440
         and original["complete_current_aggregate_source"] == workspace["complete_original_clone_source"]
         and original["complete_query_function"] == workspace["complete_original_query_body"]
         and workspace["complete_eight_original_workspace_bodies_unchanged"] is True
         and workspace["complete_original_GC_inverse"] is True
         and workspace["F32_uses_complete_original_GC_fallback"] is True
         and workspace["original_getters_remain_idempotent"] is True,
         "all original clone workspace/query predicates and the complete actual typed/acquire source bridge")
    return dict(
        whole_source_admission=workspace["complete_actual_source_admission"],
        complete_current_aggregate_source=workspace["complete_actual_source"], current_functions=2440,
        complete_query_function=original["complete_query_function"],
        complete_original_clone_query_source_ABI=original,
        complete_eight_workspace_bodies_and_original_GC_fallback_unchanged=True,
        entire_current_HIA_function_extent_decoded=True, actual_response_headers_never_projected=True,
        all_bound_inputs_unchanged=True, complete_workspace_source_binding=workspace,
        complete_bound_inputs=workspace["complete_inputs"],
        explicit_owned_references_required=True, original_exact_three_and_three_releases_required=True,
        old_numerical_qualification_transferred=False)


def execute(run, row, observed):
    label = row["id"]
    need(observed["recipe"] == row and observed["outcome"]["status"] == "success",
         "complete actual successful lifecycle reference required")
    expected = {phase["label"]: phase for phase in observed["outcome"]["phases"]}
    replies = run.call([s.create(row["input"]), (202, 1, 1, s.wire.reference(1)),
                        s.create(row["seed"])], label + ":create")
    root, seed = replies[0]["value"], replies[2]["value"]
    need(root > 0 and seed > 0 and root != seed, "actual independent public leaf and seed")
    graph = dict(root=root)
    source = root
    if row["pattern"] == "triangle_view_triangle":
        source = run.call([original.command(root, 1, 1)], label + ":pre-triangle")[0]["value"]
        graph["pre"] = source
    if row["pattern"] == "nested_view_triangle":
        source = run.call([view(source, row["view"])], label + ":outer-view")[0]["value"]
        graph["view_outer"] = source
    graph["view_a"] = run.call([view(source, row["view"])], label + ":first-view")[0]["value"]
    if row["pattern"] == "shared_leaf":
        graph["a"] = run.call([original.command(graph["view_a"], 1, 0)], label + ":lower-branch")[0]["value"]
        graph["view_b"] = run.call([view(root, row["view"])], label + ":second-view")[0]["value"]
        graph["b"] = run.call([original.command(graph["view_b"], 2, 1)], label + ":upper-branch")[0]["value"]
        graph["result"] = run.call([(2, 1, graph["a"], graph["b"])], label + ":shared-leaf-add")[0]["value"]
    else:
        graph["result"] = run.call([original.command(graph["view_a"], 1, 0)], label + ":final-triangle")[0]["value"]
    need(tuple(graph) == fixtures.graph_names(row) and len(set(graph.values())) == len(graph),
         "complete distinct actual graph and true-view role population")
    result = graph["result"]
    retained = run.call([(93, result)], label + ":retain-result-gradient")
    need(retained[0]["value"] == 1 and retained[0]["payload"] == b"", "only result explicitly retains gradients")
    initial = original.states(run, graph, label + ":initial-forward")
    seed_initial = original.states(run, dict(seed=seed), label + ":initial-seed")["seed"]
    for name in graph:
        compare(initial[name], observed["outcome"]["initial_tensors"][name], label + ":initial:" + name)
    compare(seed_initial, observed["seed_before"], label + ":initial-seed")
    for name, sources in observed["outcome"]["view_sources"].items():
        value = initial[name]["identity"]
        parent, ultimate = initial[sources["immediate"]]["identity"], initial[sources["ultimate"]]["identity"]
        need(value["is_view"] and value["requires_grad"] and not value["is_leaf"]
             and value["graph_code"] == 44 and value["parent_node"] == parent["node"]
             and value["root_node"] == ultimate["node"] and value["root_incarnation"] == ultimate["incarnation"]
             and value["storage_handle"] == ultimate["storage_handle"]
             and value["version_handle"] == ultimate["version_handle"],
             "native view records the declared construction operand and the actual ultimate shared Storage/Version")
    context = dict(row=row, public=dict(graph), initial=initial, seed=seed, seed_initial=seed_initial,
        old_handle=None, new_handle=None, old_node=None, new_node=None,
        old_references=0, new_references=0, old_frozen=None, final_new=None,
        backwards=0, root_cleared=False)
    phases, attempts = [], []

    def phase(name):
        value = capture_phase(run, context, expected[name], name)
        phases.append(value)
        return value

    def actual_backward(index):
        target = observed["outcome"]["backward"][index]
        need(target["status"] == "success" and target["retain_graph"] is row["keeps"][index],
             "actual successful reference backward and exact retain flag")
        entry = row["entry_order"][index % 3]
        reply = run.call([backward(entry, result, seed, int(row["keeps"][index]))],
                         label + f":commit-backward-{index}")[0]
        need(reply["value"] == 1 and reply["payload"] == b"", "literal successful actual backward completion")
        context["backwards"] += 1
        context["root_cleared"] = False
        if index in (0, 3):
            kind = "old" if index == 0 else "new"
            token = three_exports(run, root, row["entry_order"], label + ":" + kind + "-three-exports")
            memory = run.memory(label + ":" + kind + "-export-identity")
            value = decode(memory, token, True)
            context[kind + "_handle"] = token
            context[kind + "_node"] = (value["identity"]["node"], value["identity"]["incarnation"])
            context[kind + "_references"] = 3
            need(public_count(value["descriptor_words"][25]) == 3, "exact native triple public-reference count")
            if kind == "new":
                need(token != context["old_handle"] and context["new_node"] != context["old_node"]
                     and value["identity"]["storage_handle"] !=
                         context["old_frozen"]["identity"]["storage_handle"],
                     "clear creates a distinct actual new gradient while all old public references remain live")
        value = phase(f"backward-{index}")
        attempts.append(dict(index=index, entry=entry, retain_graph=row["keeps"][index],
            status="success", gradients=value["gradients"],
            public_root_released=index >= 4, public_intermediates_released=index >= 5))

    phase("constructed")
    for index in range(3):
        actual_backward(index)
    context["old_frozen"] = observer.stable(phases[-1]["old_public_gradient"])
    rollback_commands = [backward(entry, result, seed, 1) for entry in row["entry_order"]]
    rollback_commands.extend((clear(row["entry_order"][1], root), getter(row["entry_order"][2], root),
                              view(root, row["view"]), acquire_command(context["old_handle"]),
                              (221, 2, 11, result, 0, 0, 0, 0)))
    run.call(rollback_commands, label + ":three-backwards-clear-get-view-late-rollback", status=7)
    cleared = run.call([clear(row["entry_order"][1], root)], label + ":clear-root-binding")[0]
    need(cleared["value"] == 1 and cleared["payload"] == b"", "actual selected-entry clear completes")
    context["root_cleared"] = True
    phase("cleared-root")
    actual_backward(3)
    release_order = [41, 6, 10] if row["lifetime"] == "public_grad_first" else [10, 6, 41]
    for index, entry in enumerate(release_order):
        reply = run.call([release(context["old_handle"], entry)], label + f":old-release-{index}")[0]
        need(reply["value"] == 1 and reply["payload"] == b"", "exact one old caller reference released")
        context["old_references"] -= 1
        phase(f"old-public-release-{index}")
    run.call([(13, context["old_handle"])], label + ":old-final-export-stale", status=1)
    reply = run.call([release(root, release_order[0])], label + ":release-public-root")[0]
    need(reply["value"] == 1, "actual root public permission released")
    del context["public"]["root"]
    run.call([(13, root)], label + ":public-root-stale-private-graph-live", status=1)
    phase("root-public-release")
    actual_backward(4)
    middle = [name for name in context["public"] if name != "result"]
    if row["lifetime"] == "graph_first":
        middle.reverse()
    replies = run.call([release(context["public"][name], release_order[index % 3])
                        for index, name in enumerate(middle)], label + ":release-all-public-intermediates")
    need(all(reply["value"] == 1 and reply["payload"] == b"" for reply in replies),
         "each intermediate loses exactly its actual public permission")
    for name in middle:
        del context["public"][name]
    phase("intermediate-public-release")
    actual_backward(5)
    context["final_new"] = observer.stable(phases[-1]["new_public_gradient"])
    endings = [("new", index) for index in range(3)]
    endings = endings + [("graph", 0)] if row["lifetime"] == "public_grad_first" else [("graph", 0)] + endings
    for kind, index in endings:
        if kind == "new":
            reply = run.call([release(context["new_handle"], release_order[index])],
                             label + f":new-release-{index}")[0]
            need(reply["value"] == 1 and reply["payload"] == b"", "exact one new caller reference released")
            context["new_references"] -= 1
            phase(f"new-public-release-{index}")
        else:
            reply = run.call([release(result, release_order[-1])], label + ":release-public-graph")[0]
            need(reply["value"] == 1 and reply["payload"] == b"", "last public graph reference released")
            context["public"].clear()
            phase("graph-public-release")
    reply = run.call([(41, seed)], label + ":release-seed")[0]
    need(reply["value"] == 1 and reply["payload"] == b"", "actual final seed reference released")
    context["seed"] = None
    phase("seed-release")
    original.empty(run, label + ":complete-reclamation")
    for name, token in (("root", root), ("result", result), ("old", context["old_handle"]),
                        ("new", context["new_handle"]), ("seed", seed)):
        run.call([(13, token)], label + ":final-stale-" + name, status=1)
    need([value["label"] for value in phases] == fixtures.phase_names(row)
         and len(attempts) == context["backwards"] == 6,
         "all eighteen native lifetime phases and six committed backwards")
    return dict(id=label, recipe_sha256=fixtures.digest(row), status="PASS",
        native_executed=True, actual_torch_comparison=True, initial_tensors=initial, seed=seed_initial,
        phases=phases, backward=attempts, entry_order=list(row["entry_order"]),
        successful_backwards=6, rolled_back_backward_requests=3,
        rollback_entries=list(row["entry_order"]), full_late_rollback=True,
        original_presence_and_all_three_gradient_getters=True,
        both_v2_metadata_and_value_interfaces=True,
        all_tensor_owners_reclaimed=True, complete_owner_and_pointer_rollback=True,
        whole_raw_owner_retained=True, host_VJP_computation=False)


def controls(run):
    inherited = original.controls(run)
    recipe = original.cases.recipe([2, 3], "contiguous", finite=True)
    root = run.call([s.create(recipe), (202, 1, 1, s.wire.reference(1))],
                    "v2-control:create")[0]["value"]
    geometry = dict(shape=[2, 2], strides=[3, 1], offset=0)
    handle = run.call([view(root, geometry)], "v2-control:successful-view")[0]["value"]
    run.call([(41, handle)], "v2-control:successful-view-release")
    bad = [
        ("217-action0", (217, 2, 0, root, 0, 0, 0, 0)),
        ("217-action4", (217, 2, 4, root, 0, 0, 0, 0)),
        ("221-action0", (221, 2, 0, root, 0, 0, 0, 0)),
        ("221-action11", (221, 2, 11, root, 0, 0, 0, 0)),
    ]
    for entry in (217, 221):
        for word in (6, 7):
            command = list(getter(entry, root))
            command[word] = 1
            bad.append((f"{entry}-reserved-{word}", tuple(command)))
        for action in (2, 3):
            for word in (4, 5):
                command = [entry, 2, action, root, 0, 0, 0, 0]
                command[word] = 1
                bad.append((f"{entry}-action{action}-argument-{word}", tuple(command)))
        bad.append((f"{entry}-keep2", (entry, 2, 1, root, 0, 2, 0, 0)))
    command = list(view(root, geometry))
    command[5] = 79
    bad.append(("view-length79", tuple(command)))
    for rank in (1, 5):
        payload = struct.pack("<10Q", rank, 2, 2, 0, 0, 3, 1, 0, 0, 0)
        bad.append((f"view-created-rank{rank}", (221, 2, 7, root, s.wire.Payload(payload), 80, 0, 0)))
    need(len(bad) == 21, "complete explicit selected-version2 protocol refusal population")
    for name, command in bad:
        run.call([command], "v2-control:" + name, status=7)
    run.call([view(root, geometry), (221, 2, 11, root, 0, 0, 0, 0)],
             "v2-control:valid-view-prefix-format-rollback", status=7)
    run.call([(41, root)], "v2-control:release-root")
    original.empty(run, "v2-control:complete-reclamation")
    return dict(complete_unchanged_original_controls=inherited,
                selected_version2_protocol_refusals=len(bad),
                selected_version2_successful_view_prefix_rollbacks=1,
                original_refusal_expectations_changed=False)
