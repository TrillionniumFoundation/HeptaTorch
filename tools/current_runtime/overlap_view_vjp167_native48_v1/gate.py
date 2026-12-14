#!/usr/bin/env python3
"""Fixed48 direct-view VJP over the frozen1565 wire167; no Python gradient calculation."""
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
DTYPES = {0: ('torch.float32', 4), 4: ('torch.float64', 8),
          5: ('torch.float16', 2), 6: ('torch.bfloat16', 2)}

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

def capture(memory, handle, *, role, base_public):
    if role == 'view':
        seen = memory.view(handle, base_public=base_public)
    elif role == 'base':
        seen = memory.base(handle, public=base_public)
    else:
        need(role in ('seed','export_grad'), 'one explicit noAD observation role')
        seen = memory.tensor(handle)
    node = memory.node(seen['node'])
    need(seen['dtype'] in DTYPES, 'one of four floating public dtypes')
    name, width = DTYPES[seen['dtype']]
    need(seen['width'] == width, 'exact physical dtype width')
    if role == 'view':
        need(node[5] == 44 and node[4] == node[9] == node[51] == node[83] == 1,
             'real AsStrided graph edge and independently retained ViewInfo')
    elif role == 'base':
        need(node[4] == 1 and node[3] == node[5] == node[51] == node[83] == 0,
             'real strict leaf base; no numerical .grad side effect')
    else:
        need(node[3] == node[4] == node[5] == node[51] == node[83] == 0,
             'unchanged original noAD reader and descriptor state')
    result = dict(shape=seen['shape'], strides=seen['strides'], numel=seen['numel'],
        storage_offset=seen['offset']*width, storage_bytes=seen['storage_bytes'], version=seen['version'],
        requires_grad=int(node[4]), is_leaf=node[5] == 0,
        grad_fn='AsStridedBackward0' if role == 'view' else None,
        physical_hex=seen['physical_hex'], logical_hex=seen['logical_hex'],
        contiguous=contiguous(seen['shape'], seen['strides']),
        channels_last=channels_last(seen['shape'], seen['strides']),
        dtype=name, element_width=width, is_view=bool(node[51]), base_is_none=node[83] == 0)
    need(set(result) == SNAPSHOT_FIELDS, 'all seventeen observable snapshot fields')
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
    q = native.words(query['payload'])
    rank = len(expected['shape'])
    typed = {name:(dtype,width) for dtype,(name,width) in DTYPES.items()}
    need(expected['dtype'] in typed, (label,'four floating public dtypes'))
    dtype,width = typed[expected['dtype']]
    need(expected['element_width'] == width and expected['storage_offset']%width == 0
         and expected['storage_bytes']%width == 0, (label,'whole typed Storage and byte offset'))
    need(query['opcode'] == read['opcode'] == 165 and query['value'] == read['value'] == handle,
         (label,'actual wire165 query/read identify the live AD role'))
    need(len(q) == 14+2*rank and q[:6] == (1,dtype,rank,expected['numel'],
         expected['storage_offset']//width,expected['storage_bytes']//width),
         (label,'complete query shape and Storage extent'))
    need(q[8:12] == (expected['version'],expected['requires_grad'],
         int(expected['is_view']),int(not expected['base_is_none']))
         and list(q[14:14+rank]) == expected['shape'] and list(q[14+rank:]) == expected['strides'],
         (label,'real AD flags and exact shared Version'))
    need((handle>>24&255) == 1 and (q[6]>>24&255) == 2 and (q[7]>>24&255) == 3,
         (label,'actual typed Tensor, Storage and Version handles'))
    need(5<=rank<=64 and (q[12]>>24&255) == 6 and q[13] == 64+16*rank,
         (label,'complete rank5..64 private geometry'))
    need(read['payload'].hex() == expected['logical_hex'], (label,'all fixed Torch bytes'))
    compare_identity(q,physical,label)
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
    need(state['base_alive'] == (state['base_public'] or 'view' in handles),
         'a base lives exactly while its public wrapper or original view owns it')
    owned_handles = dict(handles)
    physical = {}
    for role,handle in handles.items():
        need(role in ('view','seed','export_grad'),'one declared native role')
        physical[role] = memory.view(handle,base_public=state['base_public']) if role=='view' else memory.tensor(handle)
    if state['base_alive']:
        owned_handles['base'] = state['base']
        base = memory.base(state['base'],public=state['base_public'])
        incoming = int('view' in handles)
        need(base['graph_incoming'] == base['viewinfo_incoming'] == incoming
             and base['total_incoming'] == 2*incoming,
             'one exact graph edge plus one independently owned ViewInfo reference')
        if incoming:
            view = physical['view']
            need(view['base_token'] == state['base'] and view['base_node'] == base['node']
                 and view['base_incarnation'] == base['incarnation'],
                 'both real view references bind the original base UID')
        physical['base'] = base
    need(len(set(owned_handles.values())) == len(owned_handles),
         'all native roles have distinct Tensor identities')
    return owned_handles,physical

def observe_group(run, handles, state, reference_group, reference_relations, label, success):
    public = dict(handles)
    if state['base_public']:public['base'] = state['base']
    expected = {name:value for name,value in reference_group.items()
                if name in ROLES and (success or name!='export_grad')}
    need(set(public) == set(expected),(label,'all native counterparts of the original surviving roles'))
    names = [role for role in ROLES if role in public]
    commands = []
    for role in names:
        opcode = 165 if role in ('view','base') else 147
        commands.extend(((opcode,1,2,public[role],0,0,0,0),(opcode,1,3,public[role],0,0,0,0)))
    # The VJP must not stale or refresh any input. All queries are required to
    # preserve the complete Owner; a hidden refresh is a failure, not an allowance.
    results = run.call(commands,label=label,readonly=True) if commands else []
    owner = run.owner(label+'-complete-owner',True)
    memory = adview_observer.Memory(owner['bytes'])
    snapshots,reference_physical = {},{}
    for index,role in enumerate(names):
        actual,seen = capture(memory,public[role],role=role,base_public=state['base_public'])
        compare_capture(actual,expected[role],(label,role))
        query,read = results[2*index:2*index+2]
        if role in ('base','view'):
            adview_metadata(query,read,public[role],expected[role],seen,(label,role))
        else:
            q = run.metadata(query,read,public[role],wire_expected(expected[role]),(label,role))
            compare_identity(q,seen,(label,role))
        snapshots[role],reference_physical[role] = actual,seen
    seen_relations = relations(public,reference_physical)
    projected_relations = cases.relation_projection(reference_relations,set(expected))
    need(seen_relations == projected_relations,(label,'all original relations between native counterparts'))
    owned,physical = owned_roles(memory,handles,state)
    audit = audit_memory(memory,owned,physical)
    witness = full_witnesses(memory,owned)
    run.structural.append(dict(label=label,frame=run.session.frames,snapshots=snapshots,
        relations=seen_relations,physical=physical,witnesses=witness,audit=audit,
        complete_reference_relations=reference_relations,reference_only_roles=sorted(set(reference_group)-set(expected)),
        native_base_state=state.copy(),owner_sha256=sha(owner['bytes']),owner_length=owner['length']))
    run.view_counts['snapshots'] += len(names)
    run.view_counts['AD_view_snapshots'] += int('view' in names)
    run.view_counts['AD_base_snapshots'] += int('base' in names)
    run.view_counts['noAD_snapshots'] += sum(n in ('seed','export_grad') for n in names)
    return memory,snapshots,physical,witness

def constructor(geometry):
    result = dict(geometry)
    result['offset'] = result.pop('storage_offset_elements')
    return result

def begin_case(run, row):
    spec = row['spec']; original = row['original']
    owner = run.owner('initial-empty-owner',True)
    if owner['length']==0:
        need(owner['pointer']==0 and owner['bytes']==b'' and owner['live']==1,
             'the fresh transport Owner is exactly unmaterialized')
        initial = dict(unmaterialized=True,pointer=0,length=0,sha256=sha(b''))
    else:initial = audit_memory(adview_observer.Memory(owner['bytes']),{}, {})
    result = run.call((run.create(constructor(spec['base'])),run.create(constructor(spec['seed']))),
                      label='create-complete-base-and-independent-seed')
    base,seed = [item['value'] for item in result]
    need(base!=seed and all(not x['payload'] for x in result),'two actual created handles')
    owner = run.owner('before-base-requires-grad',True)
    memory = adview_observer.Memory(owner['bytes'])
    created = dict(base=base,seed=seed)
    before = full_witnesses(memory,created)
    audit_memory(memory,created,{role:memory.tensor(token) for role,token in created.items()})
    result = run.call(((164,1,1,base,0,0,0,0),),label='enable-original-strict-base')
    need(result[0]['value']==base and not result[0]['payload'],'same real strict base handle')
    owner = run.owner('after-base-requires-grad',True)
    memory = adview_observer.Memory(owner['bytes'])
    after = full_witnesses(memory,created); expected=copy.deepcopy(before)
    need(expected['base']['descriptor'][4]==0,'fresh noAD base')
    expected['base']['descriptor'][4]=1
    need(after==expected,'enable changes only requires-grad in complete base/seed witnesses')
    audit_memory(memory,created,dict(base=memory.base(base,public=True),seed=memory.tensor(seed)))
    view_geometry = dict(dtype=spec['base']['dtype'],storage_elements=spec['base']['storage_elements'],
                         **constructor(spec['view']))
    raw = native.geometry(view_geometry)
    create=(165,1,1,base,run.wire.Payload(raw),len(raw),0,0)
    run.call((create,(165,1,99,base,0,0,0,0)),
             label='real-view-create-then-late-invalid-action',error=7)
    run.view_counts['late_create_rollbacks']+=1
    rollback=run.owner('post-view-create-rollback',True)
    need(rollback==owner,'whole committed Owner identity and all bytes after late creation refusal')
    result=run.call((create,),label='create-real-op44-view')
    view=result[0]['value']
    need(view not in (base,seed) and not result[0]['payload'],'distinct actual view handle')
    handles=dict(view=view,seed=seed)
    state=dict(base=base,base_alive=True,base_public=True,release_order=spec['release_order'])
    owner=run.owner('post-view-create-complete-owner',True)
    memory=adview_observer.Memory(owner['bytes']);owned,physical=owned_roles(memory,handles,state)
    audit_memory(memory,owned,physical)
    need(physical['view']['attr_version']==physical['view']['version']==0,
         'new view binds actual initial shared Version')
    need(physical['seed']['storage']!=physical['base']['storage'] and
         physical['seed']['version_handle']!=physical['base']['version_handle'],
         'seed has independent actual Storage and Version')
    run.view_counts['tensors_created']+=3;run.view_counts['committed_views']+=1
    run.structural.append(dict(label='setup-roles',index=row['index'],initial_allocator=initial,
        handles=handles.copy(),native_base_state=state.copy(),
        pre_enable_witnesses=before,post_enable_witnesses=after,
        geometry=row['geometry'],no_allocator_fault_injected=True))
    return handles,state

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
    opcode, action = (165, 4) if role in ("view", "base") else (147, 5)
    response = run.call(((opcode, 1, action, handle, 0, 0, 0, 0),), label=label)
    need(response[0]["value"] == 1 and not response[0]["payload"], "exact original release acknowledgement")
    handles, state = dict(handles), dict(state)
    retired = []
    if role == "base":
        state["base_public"] = False
        if "view" not in handles:
            state["base_alive"] = False
            retired.append("base")
    else:
        del handles[role]
        retired.append(role)
        if role == "view" and not state["base_public"]:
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
        if name == "view":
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
        if name == "base" and role == "view":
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

def release_event(run, handles, state, event, label, success):
    role=event['released']
    absent_native=(role=='raw_grad' or role=='export_grad' and not success)
    if absent_native:
        before=run.owner(label+'-reference-only-before',True)
        after=run.owner(label+'-reference-only-after',True)
        need(before==after,'reference-only wrapper release does not fabricate a native object or mutate Owner')
        run.readonly_bytes+=before['length']
        run.structural.append(dict(label=label,reference_only_release=role,
            native_action=None,owner_sha256=sha(before['bytes']),owner_length=before['length']))
    else:handles,state=release_step(run,handles,state,role,label)
    weak=event['weak_liveness']
    for name in ('base','view','seed'):
        expected=state['base_alive'] if name=='base' else name in handles
        need(weak[name] is expected,(label,name,'original weak lifetime and actual owned role'))
    if success:
        need(weak['export_grad'] is ('export_grad' in handles),
             (label,'export wrapper lifetime is the independently owned native output'))
    observe_group(run,handles,state,event['survivors'],event['relations'],
                  label+'-survivors',success)
    return handles,state

def execute_case(run, row):
    """No derivative is computed by this producer; all output words come from the native wire."""
    run.view_counts=dict(snapshots=0,AD_view_snapshots=0,AD_base_snapshots=0,noAD_snapshots=0,
        tensors_created=0,tensors_released=0,committed_views=0,late_create_rollbacks=0,
        late_vjp_rollbacks=0,numerical_vjp_successes=0,implementation_domain_refusals=0,
        base_first_orders=0,view_first_orders=0)
    original=row['original'];spec=row['spec'];success=row['expected_native_status']==0
    handles,state=begin_case(run,row)
    _,_,physical_before,before=observe_group(run,handles,state,original['before'],
        original['relations_before'],'before-seeded-vjp',success)
    command=(167,1,1,handles['view'],state['base'],handles['seed'],0,0)
    if spec['late_valid_then_malformed_control']:
        run.call((command,(167,1,99,handles['view'],state['base'],handles['seed'],0,0)),
                 label='valid-full-vjp-then-late-invalid-action',error=7)
        run.view_counts['late_vjp_rollbacks']+=1
    response=run.call((command,),label='independent-seeded-overlap-vjp',error=row['expected_native_status'])
    if success:
        result=response[0]['value']
        need(not response[0]['payload'] and result not in (state['base'],*handles.values()),
             'real distinct output Tensor, never a Python-generated result')
        handles['export_grad']=result
        run.view_counts['tensors_created']+=1;run.view_counts['numerical_vjp_successes']+=1
    else:run.view_counts['implementation_domain_refusals']+=1
    # Inspect before issuing any query: the readonly lookup must not silently
    # refresh the original ViewInfo, mutate Version, install .grad, or change any input.
    owner=run.owner('vjp-result-before-any-query',True)
    memory=adview_observer.Memory(owner['bytes']);owned,physical=owned_roles(memory,handles,state)
    witnesses=full_witnesses(memory,owned)
    need({name:witnesses[name] for name in before}==before,
         'all original public/84-descriptor/data/Version/private-geometry input bytes unchanged')
    for name in before:
        need(all(physical[name][key]==physical_before[name][key] for key in
             ('token','node','incarnation','storage','version_handle','geometry_hold','geometry_bytes')),
             (name,'all exact original input object identities unchanged'))
    audit=audit_memory(memory,owned,physical)
    if success:
        output=physical['export_grad']
        need(all(output['storage']!=physical[name]['storage'] and
                 output['version_handle']!=physical[name]['version_handle'] for name in before),
             'result owns independent actual Storage and Version')
        need(output['storage_references']==1 and memory.row(3,output['version_handle'])[3]==1,
             'new result Storage/Version each have exactly one reference')
    run.structural.append(dict(label='post-vjp-before-query',physical=physical,witnesses=witnesses,
        audit=audit,owner_sha256=sha(owner['bytes']),owner_length=owner['length'],
        original_raw_gradient_is_reference_only=True,
        normalized_gradient_compared=success,native_domain_status=row['expected_native_status']))
    _,_,_,after=observe_group(run,handles,state,original['after'],
        original['relations_after'],'after-seeded-vjp',success)
    need({name:after[name] for name in before}==before,
         'complete input witnesses remain identical after all query/read observations')
    events=original['release']['steps']
    for index,event in enumerate(events):
        handles,state=release_event(run,handles,state,event,'release-'+str(index),success)
    need(not handles and not state['base_alive'] and not state['base_public'],
         'all original native roles, private geometry, graph edge and ViewInfo are reclaimed')
    need(all(value is False for value in original['release']['final_weak_liveness'].values()),
         'complete original final Torch weak-wrapper observations')
    run.view_counts['view_first_orders']+=int(spec['release_order']=='view_then_base')
    run.view_counts['base_first_orders']+=int(spec['release_order']=='base_then_view')
    need(run.view_counts['snapshots']==row['native_snapshot_count'],
         'all original projected seventeen-field positions, including both release orders')
    need(run.view_counts['tensors_created']==run.view_counts['tensors_released']==(4 if success else 3),
         'all committed Tensor roles created and reclaimed exactly once')
    need(run.view_counts['late_create_rollbacks']==run.view_counts['committed_views']==1 and
         run.view_counts['late_vjp_rollbacks']==int(success),'complete bounded rollback controls')
    need(len(run.frames)==row['planned_exchange_frames'],'fixed actual exchange denominator')
    return dict(index=row['index'],original_line_sha256=row['original_line_sha256'],
        actual_counts=run.view_counts.copy(),frames=len(run.frames),owners=len(run.owners),
        readonly_bytes=run.readonly_bytes,rollback_bytes=run.rollback_bytes,
        complete_release=True,reference_raw_gradient_compared_as_native=False,
        normalized_reference_gradient_compared=success,
        implementation_refusal_is_not_a_Torch_error=not success,
        release_order=state['release_order'],geometry=row['geometry'],
        injected_allocator_failures_executed=False)

