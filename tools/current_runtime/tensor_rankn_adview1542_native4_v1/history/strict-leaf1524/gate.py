#!/usr/bin/env python3
"""Four fixed strict-leaf cases; original transport, noAD decoder and Owner captures are retained."""
import copy
import itertools
import math
import struct
import arena
import cases
import leaf_observer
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

def capture(memory,handle,*,strict_leaf=False):
    seen=memory.strict_leaf(handle) if strict_leaf else memory.tensor(handle);node=memory.node(seen["node"])
    need(seen["dtype"]in DTYPES,"one of six public physical dtypes")
    name,width=DTYPES[seen["dtype"]];need(seen["width"]==width,"exact physical dtype width")
    result=dict(shape=seen["shape"],strides=seen["strides"],numel=seen["numel"],
      storage_offset=seen["offset"]*width,storage_bytes=seen["storage_bytes"],version=seen["version"],
      requires_grad=int(node[4]),is_leaf=node[3]==0,grad_fn=None if node[3]==0 else int(node[3]),
      physical_hex=seen["physical_hex"],logical_hex=seen["logical_hex"],
      contiguous=contiguous(seen["shape"],seen["strides"]),channels_last=channels_last(seen["shape"],seen["strides"]),
      dtype=name,element_width=width,is_view=bool(node[51]),base_is_none=node[83]==0)
    need(set(result)==SNAPSHOT_FIELDS,"all observable snapshot fields")
    return result,seen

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

def leaf_metadata(query, read, handle, expected, physical, label):
    q = native.words(query['payload'])
    rank = len(expected['shape'])
    dtype, width = (0, 4) if expected['dtype'] == 'torch.float32' else (4, 8)
    need(expected['dtype'] in ('torch.float32', 'torch.float64') and expected['element_width'] == width,
         (label, 'selected strict-leaf dtype and width'))
    need(query['opcode'] == read['opcode'] == 164 and query['value'] == read['value'] == handle,
         (label, 'strict-leaf query and read refer to the real input handle'))
    need(len(q) == 14 + 2 * rank and q[:6] == (1, dtype, rank, expected['numel'],
         expected['storage_offset'] // width, expected['storage_bytes'] // width), (label, 'all query dimensions'))
    need(q[8:12] == (expected['version'], 1, 0, 0) and list(q[14:14+rank]) == expected['shape']
         and list(q[14+rank:]) == expected['strides'], (label, 'strict leaf, exact Version and geometry'))
    need((handle >> 24 & 255) == 1 and (q[6] >> 24 & 255) == 2 and (q[7] >> 24 & 255) == 3,
         (label, 'actual typed Tensor, Storage and Version handles'))
    need((q[12] == q[13] == 0) if rank <= 4 else
         ((q[12] >> 24 & 255) == 6 and q[13] == 64 + 16*rank), (label, 'actual private geometry role'))
    need(read['payload'].hex() == expected['logical_hex'], (label, 'original fixed Torch logical bytes'))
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
         'four rank-five descriptors and private geometries remain independently owned')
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

def observe_group(run, handles, expected, expected_relations, label):
    need(set(handles) == set(expected), (label, 'same complete surviving roles'))
    names = [role for role in ROLES if role in handles]
    commands = []
    for role in names:
        opcode = 164 if role == 'input' else 147
        commands.extend(((opcode, 1, 2, handles[role], 0, 0, 0, 0),
                         (opcode, 1, 3, handles[role], 0, 0, 0, 0)))
    results = run.call(commands, label=label, readonly=True) if commands else []
    owner = run.owner(label + '-complete-state', True)
    memory = leaf_observer.Memory(owner['bytes'])
    snapshots, physical = {}, {}
    for index, role in enumerate(names):
        value, seen = capture(memory, handles[role], strict_leaf=role == 'input')
        compare_capture(value, expected[role], (label, role))
        query, read = results[2*index:2*index+2]
        if role == 'input':
            leaf_metadata(query, read, handles[role], expected[role], seen, (label, role))
        else:
            q = run.metadata(query, read, handles[role], wire_expected(expected[role]), (label, role))
            compare_identity(q, seen, (label, role))
        snapshots[role], physical[role] = value, seen
    seen_relations = relations(handles, physical)
    need(seen_relations == expected_relations, (label, 'complete original relation map'))
    audit = audit_memory(memory, handles, physical)
    witness = full_witnesses(memory, handles)
    run.structural.append(dict(label=label, frame=run.session.frames, snapshots=snapshots,
        relations=seen_relations, physical=physical, witnesses=witness, audit=audit,
        owner_sha256=sha(owner['bytes']), owner_length=owner['length']))
    run.leaf_counts['snapshots'] += len(names)
    run.leaf_counts['strict_leaf_snapshots'] += int('input' in names)
    run.leaf_counts['noAD_snapshots'] += len(names) - int('input' in names)
    return memory, snapshots, physical, witness

def constructor(snapshot, dtype):
    width = snapshot['element_width']
    need(snapshot['storage_bytes'] % width == snapshot['storage_offset'] % width == 0,
         'exact constructor extents')
    return dict(dtype=dtype, shape=snapshot['shape'], strides=snapshot['strides'],
        offset=snapshot['storage_offset'] // width, storage_elements=snapshot['storage_bytes'] // width,
        physical_hex=snapshot['physical_hex'])

def begin_case(run, row):
    original = row['original']
    owner = run.owner('initial-empty-owner', True)
    if owner['length'] == 0:
        need(owner['pointer'] == 0 and owner['bytes'] == b'' and owner['live'] == 1,
             'the fresh transport Owner is exactly unmaterialized before its first request')
        initial = dict(unmaterialized=True, pointer=0, length=0, sha256=sha(b''))
    else:
        initial = audit_memory(leaf_observer.Memory(owner['bytes']), {}, {})
    spec = original['spec']['input']
    need(spec['physical_hex'] == original['before']['input']['physical_hex'], 'original construction bytes')
    control_recipe = constructor(original['before']['control'], spec['dtype'])
    result = run.call((run.create(spec), run.create(control_recipe)), label='create-input-and-independent-control')
    handles = dict(input=result[0]['value'], control=result[1]['value'])
    need(len(set(handles.values())) == 2 and all(not x['payload'] for x in result), 'two real created handles')
    owner = run.owner('pre-enable-complete-state', True)
    memory = leaf_observer.Memory(owner['bytes'])
    pre = full_witnesses(memory, handles)
    noad = {role: memory.tensor(handle) for role, handle in handles.items()}
    audit_memory(memory, handles, noad)
    result = run.call(((164, 1, 1, handles['input'], 0, 0, 0, 0),), label='enable-strict-input-leaf')
    need(result[0]['value'] == handles['input'] and not result[0]['payload'], 'enable returns the same input handle')
    owner = run.owner('post-enable-complete-state', True)
    memory = leaf_observer.Memory(owner['bytes'])
    post = full_witnesses(memory, handles)
    expected_enable = copy.deepcopy(pre)
    need(expected_enable['input']['descriptor'][4] == 0, 'original noAD input before enabling')
    expected_enable['input']['descriptor'][4] = 1
    need(post == expected_enable, 'enable changes only the requires-grad word in all input-owned bytes')
    physical = dict(input=memory.strict_leaf(handles['input']), control=memory.tensor(handles['control']))
    audit_memory(memory, handles, physical)
    geometry = native.geometry(spec)
    aliases = run.call(((164, 1, 5, handles['input'], run.wire.Payload(geometry), len(geometry), 0, 0),
                        (164, 1, 5, handles['input'], run.wire.Payload(geometry), len(geometry), 0, 0)),
                       label='create-two-detached-aliases-of-strict-leaf')
    need(all(not item['payload'] for item in aliases), 'detached aliases return handles without payload')
    handles.update(alias_a=aliases[0]['value'], alias_b=aliases[1]['value'])
    need(len(set(handles.values())) == 4, 'four independently releasable Tensor handles')
    run.structural.append(dict(label='setup-roles', original_index=row['index'],
        initial_allocator=initial, handles=handles.copy(), pre_enable_witnesses=pre,
        post_enable_witnesses=post, source_dtype=spec['dtype'],
        reference_alias_b_is_detached_as_strided=True,
        native_alias_b_uses_same_geometry_detached_alias=True))
    run.leaf_counts['tensors_created'] += 4
    return handles

def mutation_witnesses(before, after, expected_before, expected_after, success):
    need(set(before) == set(after) == set(ROLES), 'all four mutation witnesses retained')
    if not success:
        need(after == before, 'rejected fill preserves all public/descriptor/Storage/Version/geometry words and bytes')
        return
    for role in ROLES:
        expected = copy.deepcopy(before[role])
        expected['data_hex'] = expected_after[role]['physical_hex']
        expected['version_row'][2] += expected_after[role]['version'] - expected_before[role]['version']
        need(after[role] == expected, (role, 'only exact original physical data and Version counter may change'))
    need(after['control'] == before['control'], 'the independent noAD control is byte-for-byte unchanged')

def raw_slot(memory, kind, token):
    slot = token & 0xffffff
    need((token >> 24 & 255) == kind and 0 < slot <= memory.slots, 'released typed slot remains addressable')
    return struct.unpack_from('<8Q', memory.raw,
        139264 + 128 + ((kind-1)*memory.slots + slot-1)*64)

def release_one(run, handles, physical, witnesses, event, label):
    role = event['released']
    handle = handles[role]
    victim = physical[role]
    witness = witnesses[role]
    opcode, action = (164, 4) if role == 'input' else (147, 5)
    response = run.call(((opcode, 1, action, handle, 0, 0, 0, 0),), label=label)
    need(response[0]['value'] == 1 and not response[0]['payload'], 'exact original release acknowledgement and empty payload')
    handles = {name: token for name, token in handles.items() if name != role}
    owner = run.owner(label + '-raw-release-state', True)
    memory = leaf_observer.Memory(owner['bytes'])
    need(raw_slot(memory, 1, handle)[1] == 0, 'released public Tensor slot is dead')
    released_node = memory.node(victim['node'])
    need(released_node[25] == released_node[30] == released_node[38] == 0,
         'released descriptor public/storage/live ownership flags cleared')
    geometry_storage = witness['geometry_hold'][2]
    need(raw_slot(memory, 6, victim['geometry_hold'])[1] == 0 and
         raw_slot(memory, 2, geometry_storage)[1] == 0, 'released private geometry hold and Storage reclaimed')
    remaining = full_witnesses(memory, handles)
    for name, actual in remaining.items():
        expected = copy.deepcopy(witnesses[name])
        if physical[name]['storage'] == victim['storage']:
            expected['data_row'][5] -= 1
        if physical[name]['version_handle'] == victim['version_handle']:
            expected['version_row'][3] -= 1
        need(actual == expected, (label, name, 'complete survivor state changes only exact shared reference counts'))
    for kind, token, field, source_row in ((2, victim['storage'], 5, witness['data_row']),
                                         (3, victim['version_handle'], 3, witness['version_row'])):
        current = raw_slot(memory, kind, token)
        if source_row[field] == 1:
            need(current[1] == 0, (label, 'last shared object released', kind))
        else:
            expected = list(source_row)
            expected[field] -= 1
            need(list(current) == expected, (label, 'all shared object words with one exact decrement', kind))
    need(event['tensor_wrapper_alive'] == {name: name in handles for name in ROLES},
         'original wrapper liveness has the same explicitly released role set')
    run.structural.append(dict(label=label + '-physical-release', frame=run.session.frames,
        released_role=role, released_handle=handle, released_descriptor=list(released_node),
        tensor_slot=list(raw_slot(memory, 1, handle)), geometry_hold_slot=list(raw_slot(memory, 6, victim['geometry_hold'])),
        geometry_storage_slot=list(raw_slot(memory, 2, geometry_storage)),
        data_slot=list(raw_slot(memory, 2, victim['storage'])),
        version_slot=list(raw_slot(memory, 3, victim['version_handle'])), complete_survivor_witnesses=remaining,
        owner_sha256=sha(owner['bytes']), owner_length=owner['length']))
    run.leaf_counts['tensors_released'] += 1
    return handles

def execute_case(run, row):
    """Also reusable by an independent record session; no expectation is generated by the candidate."""
    run.leaf_counts = dict(snapshots=0, strict_leaf_snapshots=0, noAD_snapshots=0,
        tensors_created=0, tensors_released=0, successful_fill_calls=0, leaf_grad_refusals=0)
    original = row['original']
    handles = begin_case(run, row)
    _, _, _, before = observe_group(run, handles, original['before'], original['initial_relations'], 'before')
    step = original['fill_steps'][0]
    _, snapshots_before, physical_before, witnesses_before = observe_group(
        run, handles, step['before'], step['relations_before'], 'step-before')
    need(witnesses_before == before, 'two original pre-operation captures see identical complete owned states')
    command = (163, 1, 1, handles['input'], row['scalar_word'], int(step['spec']['no_grad']), 0, 0)
    response = run.call((command,), label='original-AD-boundary-fill', error=row['expected_native_status'])
    success = row['expected_native_status'] == 0
    if success:
        need(response[0]['value'] == 1 and not response[0]['payload'],
             'wire163 returns the frozen bump acknowledgement, not a fabricated Tensor result')
        need(step['return_is_input'] is True, 'original upstream returns its input wrapper')
        run.leaf_counts['successful_fill_calls'] += 1
    else:
        run.leaf_counts['leaf_grad_refusals'] += 1
    _, snapshots_after, physical_after, witnesses_after = observe_group(
        run, handles, step['after'], step['relations_after'], 'step-after')
    mutation_witnesses(witnesses_before, witnesses_after, step['before'], step['after'], success)
    for role in ROLES:
        need(physical_after[role]['token'] == physical_before[role]['token'] and
             all(physical_after[role][key] == physical_before[role][key]
                 for key in ('node', 'incarnation', 'storage', 'version_handle', 'geometry_hold', 'geometry_bytes')),
             (role, 'same real input and alias identities across fill; no output allocation'))
        need(snapshots_after[role]['version'] - snapshots_before[role]['version'] == step['version_delta_by_name'][role],
             (role, 'original exact Version delta'))
        need((snapshots_after[role]['physical_hex'] == snapshots_before[role]['physical_hex']) ==
             step['physical_unchanged_by_name'][role], (role, 'original full physical-data equality'))
    width = snapshots_after['input']['element_width']
    need(snapshots_after['input']['logical_hex'][:2*width] == step['observed_first_element_word_hex'],
         'original scalar word observation is retained')
    _, _, physical, witnesses = observe_group(run, handles, original['after_all_fills'],
                                               original['final_relations'], 'after-all')
    need(witnesses == witnesses_after, 'complete post-operation states persist through the second original capture')
    for index, event in enumerate(original['release_events']):
        handles = release_one(run, handles, physical, witnesses, event, 'release-' + str(index))
        if handles:
            _, _, physical, witnesses = observe_group(run, handles, event['survivors'],
                                                       event['survivor_relations'], 'release-' + str(index) + '-survivors')
        else:
            owner = run.owner('final-complete-reclamation', True)
            audit = audit_memory(leaf_observer.Memory(owner['bytes']), {}, {})
            need(event['survivors'] == event['survivor_relations'] == {}, 'original final survivors are empty')
            run.structural.append(dict(label='final-complete-reclamation', audit=audit,
                owner_sha256=sha(owner['bytes']), owner_length=owner['length']))
    need(run.leaf_counts['snapshots'] == row['original_snapshot_count'] == 22 and
         run.leaf_counts['tensors_created'] == run.leaf_counts['tensors_released'] == 4,
         'complete original per-case snapshot and lifetime denominator')
    need(len(run.frames) == 15, 'fixed four-case protocol has no extra optional matrix')
    return dict(index=row['index'], original_line_sha256=row['original_line_sha256'],
        actual_counts=run.leaf_counts.copy(), frames=len(run.frames), owners=len(run.owners),
        readonly_bytes=run.readonly_bytes, rollback_bytes=run.rollback_bytes,
        original_return_identity_observed_in_reference=bool(success),
        native_mutation_keeps_same_Tensor_identity=True,
        wire_success_value_is_acknowledgement=True, complete_release=True)
