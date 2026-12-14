#!/usr/bin/env python3
"""Four original Half/BF16 AD-view cases on exact1542; full base ownership and original observations."""
import copy
import itertools
import math
import struct
import arena
import cases
import adview_observer
import native

need = native.need
sha = native.sha
ROLES = cases.ROLES
SNAPSHOT_FIELDS = cases.SNAPSHOT_FIELDS
DTYPES = {0: ('torch.float32', 4), 1: ('torch.bool', 1), 2: ('torch.int64', 8),
          4: ('torch.float64', 8), 5: ('torch.float16', 2), 6: ('torch.bfloat16', 2)}

def contiguous(shape,strides):
    if math.prod(shape)==0:return True
    z=1
    for size,stride in zip(reversed(shape),reversed(strides)):
        if size!=1:
            if stride!=z:return False
            z*=size
    return True
def channels_last(shape,strides):
    if len(shape)!=4:return False
    z=1
    for axis in(1,3,2,0):
        size=shape[axis]
        if size!=1:
            if strides[axis]!=z:return False
            z*=size
    return True

def capture(memory, handle, *, adview=False, base_public=None):
    seen = memory.view(handle, base_public=base_public) if adview else memory.tensor(handle)
    node = memory.node(seen["node"])
    need(seen["dtype"] in DTYPES, "one of six public physical dtypes")
    name, width = DTYPES[seen["dtype"]]
    need(seen["width"] == width, "exact physical dtype width")
    if adview:
        need(node[5] == 44 and node[4] == node[9] == node[51] == node[83] == 1,
             "real AsStrided graph edge and independently retained ViewInfo")
    else:
        need(node[3] == node[4] == node[5] == node[51] == node[83] == 0,
             "unchanged original noAD reader and descriptor state")
    result = dict(shape=seen["shape"], strides=seen["strides"], numel=seen["numel"],
        storage_offset=seen["offset"]*width, storage_bytes=seen["storage_bytes"], version=seen["version"],
        requires_grad=int(node[4]), is_leaf=node[5] == 0,
        grad_fn="AsStridedBackward0" if adview else None,
        physical_hex=seen["physical_hex"], logical_hex=seen["logical_hex"],
        contiguous=contiguous(seen["shape"], seen["strides"]),
        channels_last=channels_last(seen["shape"], seen["strides"]),
        dtype=name, element_width=width, is_view=bool(node[51]), base_is_none=node[83] == 0)
    need(set(result) == SNAPSHOT_FIELDS, "all original observable snapshot fields")
    return result, seen

def compare_capture(actual,expected,label):
    need(set(actual)==set(expected)==SNAPSHOT_FIELDS,(label,"complete snapshot schema"))
    for key in sorted(SNAPSHOT_FIELDS):
        need(actual[key]==expected[key],(label,key,actual[key],expected[key]))

def relations(handles, physical):
    names = [role for role in ROLES if role in handles]
    return {left + '--' + right: dict(same_tensor=handles[left] == handles[right],
        same_storage=physical[left]['storage'] == physical[right]['storage'],
        left_version=physical[left]['version'], right_version=physical[right]['version'])
        for left, right in itertools.combinations(names, 2)}

def wire_expected(expected):
    result = dict(expected)
    need(expected['storage_offset'] % expected['element_width'] == 0, 'exact byte-to-element offset')
    result['offset'] = expected['storage_offset'] // expected['element_width']
    return result

def adview_metadata(query, read, handle, expected, physical, label):
    q = native.words(query["payload"])
    rank = len(expected["shape"])
    dtype = {"torch.float16": 5, "torch.bfloat16": 6}.get(expected["dtype"])
    width = 2
    need(dtype in (5, 6) and expected["element_width"] == width,
         (label, "selected original Half/BF16 view dtype and width"))
    need(query["opcode"] == read["opcode"] == 165 and query["value"] == read["value"] == handle,
         (label, "actual wire165 query and read identify the real view"))
    need(len(q) == 14 + 2*rank and q[:6] == (1, dtype, rank, expected["numel"],
         expected["storage_offset"]//width, expected["storage_bytes"]//width),
         (label, "complete query shape and Storage extent"))
    need(q[8:12] == (expected["version"], 1, 1, 1)
         and list(q[14:14+rank]) == expected["shape"] and list(q[14+rank:]) == expected["strides"],
         (label, "requires-grad, differentiable view, ViewInfo and exact Version"))
    need((handle >> 24 & 255) == 1 and (q[6] >> 24 & 255) == 2 and (q[7] >> 24 & 255) == 3,
         (label, "real Tensor, Storage and Version handles"))
    need(rank == 5 and (q[12] >> 24 & 255) == 6 and q[13] == 64 + 16*rank,
         (label, "complete original rank-five private geometry"))
    need(read["payload"].hex() == expected["logical_hex"], (label, "all original fixed Torch bytes"))
    compare_identity(q, physical, label)
    return q

def compare_identity(query,physical,label):
    need(query[6]==physical["storage"]and query[7]==physical["version_handle"]
         and query[12]==physical["geometry_hold"]and query[13]==physical["geometry_bytes"],
         (label,"all queried identities match the actual complete Owner"))

def full_witnesses(memory, handles):
    return {role: native.input_witness(memory, handle) for role, handle in handles.items()}

def audit_memory(memory, handles, physical):
    identity = arena.inspect(memory, reclaimed=not handles)
    tables = arena.live_tables(memory)
    arena_storage = {row['storage_token'] for row in identity['descriptor_pages']}
    arena_holds = {row['hold_token'] for row in identity['descriptor_pages']}
    data = {row['storage'] for row in physical.values()}
    versions = {row['version_handle'] for row in physical.values()}
    holds = {row['geometry_hold'] for row in physical.values() if row['geometry_hold']}
    geometry_storage = {memory.row(6, token)[2] for token in holds}
    need(len(physical) == len(handles) and {x['token'] for x in physical.values()} == set(handles.values()),
         'every live role has exactly its actual Tensor')
    need(len({x['node'] for x in physical.values()}) == len(handles) and len(holds) == len(handles),
         'every actual live rank-five descriptor has its own private geometry')
    need(not (data & geometry_storage) and not ((data | geometry_storage) & arena_storage),
         'data, private geometry and descriptor arena Storage have disjoint roles')
    expected = {'1': set(handles.values()), '2': data | geometry_storage | arena_storage,
                '3': versions, '4': set(), '5': set(), '6': holds | arena_holds, '7': set(), '8': set()}
    for kind, tokens in expected.items():
        need(set(tables[kind]) == tokens, ('complete live eight-table identity', kind))
    need(memory.geometry_holds() == {row['geometry_hold']: row['node'] for row in physical.values()},
         'all and only the surviving rank-five geometry holds')
    for role, row in physical.items():
        same_data = sum(other['storage'] == row['storage'] for other in physical.values())
        same_version = sum(other['version_handle'] == row['version_handle'] for other in physical.values())
        storage, _ = memory.storage(row['storage'])
        version = memory.row(3, row['version_handle'])
        need(storage[5:8] == (same_data, 1, 0) and version[3] == same_version,
             (role, 'exact shared Storage and Version references'))
    return dict(descriptor_arena=identity,
        complete_live_tables={kind: {str(token): list(value) for token, value in rows.items()}
                              for kind, rows in tables.items()})

def owned_roles(memory, handles, state):
    need(state["base_alive"] == (state["base_public"] or "input" in handles),
         "a base lives exactly while its public wrapper or original view owns it")
    owned_handles = dict(handles)
    physical = {}
    for role, handle in handles.items():
        physical[role] = memory.view(handle, base_public=state["base_public"]) if role == "input" else memory.tensor(handle)
    if state["base_alive"]:
        owned_handles["base"] = state["base"]
        base = memory.base(state["base"], public=state["base_public"])
        incoming = int("input" in handles)
        need(base["graph_incoming"] == base["viewinfo_incoming"] == incoming
             and base["total_incoming"] == 2*incoming,
             "one exact graph edge plus one separately owned ViewInfo reference")
        if incoming:
            view = physical["input"]
            need(view["base_token"] == state["base"] and view["base_node"] == base["node"]
                 and view["base_incarnation"] == base["incarnation"],
                 "both real view references bind the original base UID")
        physical["base"] = base
    need(len(set(owned_handles.values())) == len(owned_handles),
         "all reference wrappers and the separate native base have distinct Tensor identities")
    return owned_handles, physical

def query_owner(run, commands, handles, state, label):
    before = run.owner(label + "-query-original-owner", True)
    memory = adview_observer.Memory(before["bytes"])
    expected = bytearray(before["bytes"])
    refresh = None
    if "input" in handles:
        view = memory.view(handles["input"], base_public=state["base_public"])
        at = memory.node_offset(view["node"]) + 656
        need(0 <= at <= len(expected)-8 and view["attr_version"] <= view["version"],
             "one bounded refreshable attr-version word")
        struct.pack_into("<Q", expected, at, view["version"])
        refresh = dict(node=view["node"], byte_offset=at, old=view["attr_version"], new=view["version"])
    results = run.call(commands, label=label) if commands else []
    after = run.owner(label + "-query-complete-owner", True)
    need(before["length"] == after["length"] and bytes(expected) == after["bytes"],
         (label, "whole Owner is unchanged except the declared view attr-version refresh"))
    if refresh and refresh["old"] != refresh["new"]:
        run.view_counts["lazy_refreshes"] += 1
    else:
        need(before["bytes"] == after["bytes"], (label, "fresh query is fully byte invariant"))
        run.readonly_bytes += before["length"]
    run.structural.append(dict(label=label + "-query-identity", frame=run.session.frames,
        refresh=refresh, owner_before_sha256=sha(before["bytes"]), owner_after_sha256=sha(after["bytes"]),
        owner_length=after["length"], entire_owner_compared=True))
    return results, after

def observe_group(run, handles, state, expected, expected_relations, label):
    need(set(handles) == set(expected), (label, "same complete original surviving roles"))
    names = [role for role in ROLES if role in handles]
    commands = []
    for role in names:
        opcode = 165 if role == "input" else 147
        commands.extend(((opcode, 1, 2, handles[role], 0, 0, 0, 0),
                         (opcode, 1, 3, handles[role], 0, 0, 0, 0)))
    results, owner = query_owner(run, commands, handles, state, label)
    memory = adview_observer.Memory(owner["bytes"])
    snapshots, reference_physical = {}, {}
    for index, role in enumerate(names):
        value, seen = capture(memory, handles[role], adview=role == "input",
                              base_public=state["base_public"])
        compare_capture(value, expected[role], (label, role))
        query, read = results[2*index:2*index+2]
        if role == "input":
            adview_metadata(query, read, handles[role], expected[role], seen, (label, role))
        else:
            q = run.metadata(query, read, handles[role], wire_expected(expected[role]), (label, role))
            compare_identity(q, seen, (label, role))
        snapshots[role], reference_physical[role] = value, seen
    seen_relations = relations(handles, reference_physical)
    need(seen_relations == expected_relations, (label, "complete original relation map"))
    owned_handles, physical = owned_roles(memory, handles, state)
    audit = audit_memory(memory, owned_handles, physical)
    witness = full_witnesses(memory, owned_handles)
    run.structural.append(dict(label=label, frame=run.session.frames, snapshots=snapshots,
        relations=seen_relations, physical=physical, witnesses=witness, audit=audit,
        native_base_state=state.copy(), owner_sha256=sha(owner["bytes"]), owner_length=owner["length"]))
    run.view_counts["snapshots"] += len(names)
    run.view_counts["AD_view_snapshots"] += int("input" in names)
    run.view_counts["noAD_snapshots"] += len(names)-int("input" in names)
    return memory, snapshots, physical, witness

def constructor(snapshot, dtype):
    width = snapshot['element_width']
    need(snapshot['storage_bytes'] % width == snapshot['storage_offset'] % width == 0,
         'exact constructor extents')
    return dict(dtype=dtype, shape=snapshot['shape'], strides=snapshot['strides'],
        offset=snapshot['storage_offset'] // width, storage_elements=snapshot['storage_bytes'] // width,
        physical_hex=snapshot['physical_hex'])

def begin_case(run, row):
    original = row["original"]
    owner = run.owner("initial-empty-owner", True)
    if owner["length"] == 0:
        need(owner["pointer"] == 0 and owner["bytes"] == b"" and owner["live"] == 1,
             "the fresh transport Owner is exactly unmaterialized before its first request")
        initial = dict(unmaterialized=True, pointer=0, length=0, sha256=sha(b""))
    else:
        initial = audit_memory(adview_observer.Memory(owner["bytes"]), {}, {})
    spec = original["spec"]["input"]
    need(spec["physical_hex"] == original["before"]["input"]["physical_hex"], "original construction bytes")
    control_recipe = constructor(original["before"]["control"], spec["dtype"])
    result = run.call((run.create(spec), run.create(control_recipe)), label="create-base-and-independent-control")
    base, control = result[0]["value"], result[1]["value"]
    need(base != control and all(not x["payload"] for x in result), "two real created handles")
    owner = run.owner("pre-enable-complete-state", True)
    memory = adview_observer.Memory(owner["bytes"])
    first_handles = dict(base=base, control=control)
    pre = full_witnesses(memory, first_handles)
    audit_memory(memory, first_handles, {name: memory.tensor(token) for name, token in first_handles.items()})
    result = run.call(((164, 1, 1, base, 0, 0, 0, 0),), label="enable-original-strict-base")
    need(result[0]["value"] == base and not result[0]["payload"], "enable returns the same real base handle")
    owner = run.owner("post-enable-complete-state", True)
    memory = adview_observer.Memory(owner["bytes"])
    post = full_witnesses(memory, first_handles)
    expected_enable = copy.deepcopy(pre)
    need(expected_enable["base"]["descriptor"][4] == 0, "original noAD base before enabling")
    expected_enable["base"]["descriptor"][4] = 1
    need(post == expected_enable, "base enable changes only requires-grad in every owned byte")
    audit_memory(memory, first_handles, dict(base=memory.base(base, public=True), control=memory.tensor(control)))
    geometry = native.geometry(spec)
    create = (165, 1, 1, base, run.wire.Payload(geometry), len(geometry), 0, 0)
    run.call((create, (165, 1, 99, base, 0, 0, 0, 0)),
             label="valid-view-create-followed-by-late-invalid-action", error=7)
    run.view_counts["late_create_rollbacks"] += 1
    after_rollback = run.owner("post-late-create-rollback", True)
    need(after_rollback["bytes"] == owner["bytes"] and after_rollback["pointer"] == owner["pointer"]
         and after_rollback["length"] == owner["length"],
         "late refusal retains the original complete base/control Owner and its identity")
    result = run.call((create,), label="create-real-op44-differentiable-view")
    view = result[0]["value"]
    need(view not in (base, control) and not result[0]["payload"], "distinct actual committed view handle")
    state = dict(base=base, base_alive=True, base_public=True, release_order=row["native_base_release_order"])
    handles = dict(input=view, control=control)
    owner = run.owner("post-view-create-complete-state", True)
    memory = adview_observer.Memory(owner["bytes"])
    owned, physical = owned_roles(memory, handles, state)
    audit_memory(memory, owned, physical)
    need(physical["input"]["attr_version"] == physical["input"]["version"] == 0,
         "new view records the actual initial shared Version")
    aliases = run.call(((165, 1, 5, view, run.wire.Payload(geometry), len(geometry), 0, 0),
                        (165, 1, 5, view, run.wire.Payload(geometry), len(geometry), 0, 0)),
                       label="create-two-detached-aliases-of-real-view")
    need(all(not item["payload"] for item in aliases), "detached aliases return handles without payload")
    handles.update(alias_a=aliases[0]["value"], alias_b=aliases[1]["value"])
    need(len(set([base, *handles.values()])) == 5, "five independently accounted Tensor roles")
    run.structural.append(dict(label="setup-roles", original_index=row["index"],
        initial_allocator=initial, handles=handles.copy(), native_base_state=state.copy(),
        pre_enable_witnesses=pre, post_enable_witnesses=post, source_dtype=spec["dtype"],
        reference_alias_b_is_detached_as_strided=True,
        native_alias_b_uses_same_geometry_detached_alias=True,
        native_late_control_has_no_injected_allocator_failure=True))
    run.view_counts["tensors_created"] += 5
    run.view_counts["committed_views"] += 1
    if state["release_order"] == "base-first":
        handles, state = release_step(run, handles, state, "base", "release-base-before-view")
        run.view_counts["base_first_orders"] += 1
    else:
        need(state["release_order"] == "view-first", "one of two frozen release orders")
        run.view_counts["view_first_orders"] += 1
    return handles, state

def mutation_witnesses(before, after, expected_before, expected_after, success):
    need(set(before) == set(after) == set(ROLES) | {"base"}, "all five native mutation roles retained")
    if not success:
        need(after == before, "refused fill preserves all public/descriptor/Storage/Version/geometry words and bytes")
        return
    for role in (*ROLES, "base"):
        reference_role = "input" if role == "base" else role
        expected = copy.deepcopy(before[role])
        expected["data_hex"] = expected_after[reference_role]["physical_hex"]
        expected["version_row"][2] += expected_after[reference_role]["version"]-expected_before[reference_role]["version"]
        need(after[role] == expected, (role, "fill changes only exact physical data and shared Version counter"))
    need(after["control"] == before["control"], "independent noAD control remains byte-for-byte unchanged")
    need(after["input"]["descriptor"][82] == before["input"]["descriptor"][82]
         and after["input"]["version_row"][2] == before["input"]["version_row"][2]+1,
         "successful no_grad fill leaves one genuine stale attr-version for the later lazy refresh")

def raw_slot(memory, kind, token):
    slot = token & 0xffffff
    need((token >> 24 & 255) == kind and 0 < slot <= memory.slots, 'released typed slot remains addressable')
    return struct.unpack_from('<8Q', memory.raw,
        139264 + 128 + ((kind-1)*memory.slots + slot-1)*64)

def release_step(run, handles, state, role, label):
    need(role in handles or role == "base" and state["base_public"], "release one existing public wrapper")
    before_owner = run.owner(label + "-complete-pre-release", True)
    before_memory = adview_observer.Memory(before_owner["bytes"])
    owned_before, physical = owned_roles(before_memory, handles, state)
    witnesses = full_witnesses(before_memory, owned_before)
    handle = state["base"] if role == "base" else handles[role]
    opcode, action = (165, 4) if role in ("input", "base") else (147, 5)
    response = run.call(((opcode, 1, action, handle, 0, 0, 0, 0),), label=label)
    need(response[0]["value"] == 1 and not response[0]["payload"], "exact original release acknowledgement")
    handles, state = dict(handles), dict(state)
    retired = []
    if role == "base":
        state["base_public"] = False
        if "input" not in handles:
            state["base_alive"] = False
            retired.append("base")
    else:
        del handles[role]
        retired.append(role)
        if role == "input" and not state["base_public"]:
            state["base_alive"] = False
            retired.append("base")
    owner = run.owner(label + "-complete-post-release", True)
    memory = adview_observer.Memory(owner["bytes"])
    owned_after, physical_after = owned_roles(memory, handles, state)
    remaining = full_witnesses(memory, owned_after)
    retired_rows = {}
    for name in retired:
        victim, witness = physical[name], witnesses[name]
        token = owned_before[name]
        dead = memory.node(victim["node"])
        need(raw_slot(memory, 1, token)[1] == 0 and dead[25] == dead[30] == dead[38] == 0,
             (label, name, "retired Tensor slot and all descriptor ownership flags"))
        geometry_storage = witness["geometry_hold"][2]
        need(raw_slot(memory, 6, victim["geometry_hold"])[1] == 0
             and raw_slot(memory, 2, geometry_storage)[1] == 0,
             (label, name, "private geometry hold and its Storage are both reclaimed"))
        if name == "input":
            need(dead[80:84] == (0, 0, 0, 0), "retired view releases and clears its complete ViewInfo")
        if name == "base":
            need(dead[11] == dead[26] == dead[75] == 0, "both independent base references finally reach zero")
        retired_rows[name] = dict(handle=token, descriptor=list(dead),
            tensor_slot=list(raw_slot(memory, 1, token)),
            geometry_hold_slot=list(raw_slot(memory, 6, victim["geometry_hold"])),
            geometry_storage_slot=list(raw_slot(memory, 2, geometry_storage)))
    for name, actual in remaining.items():
        expected = copy.deepcopy(witnesses[name])
        expected["data_row"][5] -= sum(physical[r]["storage"] == physical[name]["storage"] for r in retired)
        expected["version_row"][3] -= sum(physical[r]["version_handle"] == physical[name]["version_handle"] for r in retired)
        if name == "base" and role == "base":
            expected["descriptor"][25] = 0
        if name == "base" and role == "input":
            expected["descriptor"][11] -= 1
            expected["descriptor"][75] -= 1
            expected["descriptor"][26] -= 2
        need(actual == expected, (label, name, "complete survivor bytes change only exact released ownership"))
    seen_objects = set()
    shared_rows = []
    for name in retired:
        victim, witness = physical[name], witnesses[name]
        for kind, token, field, source_row, identity in (
            (2, victim["storage"], 5, witness["data_row"], "storage"),
            (3, victim["version_handle"], 3, witness["version_row"], "version_handle")):
            if (kind, token) in seen_objects:
                continue
            seen_objects.add((kind, token))
            released_count = sum(physical[r][identity] == token for r in retired)
            current = raw_slot(memory, kind, token)
            need(source_row[field] >= released_count > 0, "exact nonnegative shared release count")
            if source_row[field] == released_count:
                need(current[1] == 0, (label, "last shared object is reclaimed", kind))
            else:
                expected = list(source_row)
                expected[field] -= released_count
                need(list(current) == expected, (label, "all shared row words with exact release count", kind))
            shared_rows.append(dict(kind=kind, token=token, released_count=released_count, row=list(current)))
    audit = audit_memory(memory, owned_after, physical_after)
    run.structural.append(dict(label=label + "-physical-release", frame=run.session.frames,
        released_wrapper=role, released_handle=handle, retired=retired_rows, shared_rows=shared_rows,
        native_base_state=state.copy(), complete_survivor_witnesses=remaining, audit=audit,
        owner_sha256=sha(owner["bytes"]), owner_length=owner["length"]))
    run.view_counts["tensors_released"] += len(retired)
    return handles, state

def release_one(run, handles, state, event, label):
    role = event["released"]
    handles, state = release_step(run, handles, state, role, label)
    if role == "input" and state["base_public"]:
        need(state["release_order"] == "view-first", "the second frozen order keeps the base public until view release")
        handles, state = release_step(run, handles, state, "base", label + "-then-original-base")
    need(event["tensor_wrapper_alive"] == {name: name in handles for name in ROLES},
         "the original four-wrapper weak-lifetime observation remains exact")
    return handles, state

def execute_case(run, row):
    """Original four-view observation replay over one explicitly admitted native child."""
    run.view_counts = dict(snapshots=0, AD_view_snapshots=0, noAD_snapshots=0,
        tensors_created=0, tensors_released=0, successful_fill_calls=0, AD_view_grad_refusals=0,
        late_create_rollbacks=0, committed_views=0, base_first_orders=0, view_first_orders=0, lazy_refreshes=0)
    original = row["original"]
    handles, state = begin_case(run, row)
    _, _, _, before = observe_group(run, handles, state, original["before"], original["initial_relations"], "before")
    step = original["fill_steps"][0]
    _, snapshots_before, physical_before, witnesses_before = observe_group(
        run, handles, state, step["before"], step["relations_before"], "step-before")
    need(witnesses_before == before, "two original pre-operation captures see identical complete owned states")
    command = (163, 1, 1, handles["input"], row["scalar_word"], int(step["spec"]["no_grad"]), 0, 0)
    response = run.call((command,), label="original-view-AD-boundary-fill", error=row["expected_native_status"])
    success = row["expected_native_status"] == 0
    if success:
        need(response[0]["value"] == 1 and not response[0]["payload"],
             "wire163 returns its frozen bump acknowledgement")
        need(step["return_is_input"] is True, "original upstream returns the same input wrapper")
        run.view_counts["successful_fill_calls"] += 1
    else:
        run.view_counts["AD_view_grad_refusals"] += 1
    raw_owner = run.owner("post-fill-before-lazy-query", True)
    raw_memory = adview_observer.Memory(raw_owner["bytes"])
    raw_handles, raw_physical = owned_roles(raw_memory, handles, state)
    raw_witnesses = full_witnesses(raw_memory, raw_handles)
    mutation_witnesses(witnesses_before, raw_witnesses, step["before"], step["after"], success)
    audit_memory(raw_memory, raw_handles, raw_physical)
    run.structural.append(dict(label="fill-before-lazy-refresh", witnesses=raw_witnesses,
        physical=raw_physical, owner_sha256=sha(raw_owner["bytes"]), owner_length=raw_owner["length"]))
    _, snapshots_after, physical_after, witnesses_after = observe_group(
        run, handles, state, step["after"], step["relations_after"], "step-after")
    expected_after_query = copy.deepcopy(raw_witnesses)
    expected_after_query["input"]["descriptor"][82] = raw_physical["input"]["version"]
    need(witnesses_after == expected_after_query, "only the single attr-version word refreshes on observation")
    for role in ROLES:
        need(physical_after[role]["token"] == physical_before[role]["token"]
             and all(physical_after[role][key] == physical_before[role][key]
                 for key in ("node", "incarnation", "storage", "version_handle", "geometry_hold", "geometry_bytes")),
             (role, "same real input and aliases across fill; no output allocation"))
        need(snapshots_after[role]["version"]-snapshots_before[role]["version"] == step["version_delta_by_name"][role],
             (role, "original exact Version delta"))
        need((snapshots_after[role]["physical_hex"] == snapshots_before[role]["physical_hex"])
             == step["physical_unchanged_by_name"][role], (role, "original full physical-data equality"))
    width = snapshots_after["input"]["element_width"]
    need(snapshots_after["input"]["logical_hex"][:2*width] == step["observed_first_element_word_hex"],
         "original scalar word observation is retained")
    _, _, _, witnesses = observe_group(run, handles, state, original["after_all_fills"],
                                      original["final_relations"], "after-all")
    need(witnesses == witnesses_after, "complete post-operation states persist through the second original capture")
    for index, event in enumerate(original["release_events"]):
        handles, state = release_one(run, handles, state, event, "release-" + str(index))
        if handles:
            observe_group(run, handles, state, event["survivors"], event["survivor_relations"],
                          "release-" + str(index) + "-survivors")
        else:
            need(not state["base_alive"] and not state["base_public"], "original base is fully reclaimed")
            owner = run.owner("final-complete-reclamation", True)
            audit = audit_memory(adview_observer.Memory(owner["bytes"]), {}, {})
            need(event["survivors"] == event["survivor_relations"] == {}, "original final survivors are empty")
            run.structural.append(dict(label="final-complete-reclamation", audit=audit,
                owner_sha256=sha(owner["bytes"]), owner_length=owner["length"]))
    need(run.view_counts["snapshots"] == row["original_snapshot_count"] == 22
         and run.view_counts["tensors_created"] == run.view_counts["tensors_released"] == 5,
         "complete original snapshot denominator and five real native roles")
    need(run.view_counts["late_create_rollbacks"] == run.view_counts["committed_views"] == 1
         and run.view_counts["base_first_orders"] + run.view_counts["view_first_orders"] == 1
         and run.view_counts["lazy_refreshes"] == int(success), "exact per-case finite controls and lazy refresh")
    need(len(run.frames) == 18, "fixed four-case protocol and the three explicit ownership checks")
    return dict(index=row["index"], original_line_sha256=row["original_line_sha256"],
        actual_counts=run.view_counts.copy(), frames=len(run.frames), owners=len(run.owners),
        readonly_bytes=run.readonly_bytes, rollback_bytes=run.rollback_bytes,
        original_return_identity_observed_in_reference=bool(success),
        native_mutation_keeps_same_Tensor_identity=True, wire_success_value_is_acknowledgement=True,
        reference_wrapper_roles=4, native_base_roles=1, release_order=state["release_order"],
        internal_allocator_faults_not_executed=True, numerical_backward_not_executed=True,
        complete_release=True)

