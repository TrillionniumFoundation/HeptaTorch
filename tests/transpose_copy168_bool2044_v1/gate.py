#!/usr/bin/env python3
"""Finite wire168 observations over a real native child and its complete Owner.

The integer coordinate model checks typed copy behavior, including canonical
Bool output bytes. It is not an upstream Torch measurement. All 72 original
recipes and both lifetime orders are retained; CapturedRun remains unchanged.
"""
import copy
import hashlib
import importlib.util
import itertools
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN_SHA = 'bb511358c915f4d1ffbb162ee0bb904414eb649a8e3c65da96e3e55da5073b72'
DTYPES = {0: ('torch.float32', 4), 1: ('torch.bool', 1), 2: ('torch.int64', 8),
          4: ('torch.float64', 8), 5: ('torch.float16', 2), 6: ('torch.bfloat16', 2)}
SNAPSHOT_FIELDS = {'shape', 'strides', 'numel', 'storage_offset', 'storage_bytes', 'version',
    'requires_grad', 'is_leaf', 'grad_fn', 'physical_hex', 'logical_hex', 'contiguous',
    'channels_last', 'dtype', 'element_width', 'is_view', 'base_is_none'}
ORDERS = ('source_then_output', 'output_then_source')
IDENTITY_FIELDS = ('token', 'node', 'incarnation', 'storage', 'version_handle',
                   'geometry_hold', 'geometry_bytes')
FILL_WORDS = {0: (0x40000000, 0x40400000), 1: (0, 1), 2: (2, 3),
              4: (0x4000000000000000, 0x4008000000000000), 5: (0x4000, 0x4200),
              6: (0x4000, 0x4040)}

def need(condition, description):
    if not condition:
        raise AssertionError(description)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()

def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result

def support():
    lineage = json.loads((HERE / 'support-lineage.json').read_bytes())
    for row in lineage['files']:
        raw = (HERE / row['local_path']).read_bytes()
        need(len(raw) == row['bytes'] and sha(raw) == row['sha256'],
             ('complete unchanged support source', row['local_path']))
    native = load_module(HERE / 'support/native.py', 'transpose2026_native_capture')
    arena = load_module(HERE / 'support/arena.py', 'transpose2026_original_arena')
    raw = (HERE / 'original-audit-memory.py').read_bytes()
    row = lineage['audit_memory']
    need(len(raw) == row['body_bytes'] and sha(raw) == row['body_sha256'],
         'entire original eight-table audit body')
    namespace = {'arena': arena, 'need': need}
    exec(compile(raw, str(HERE / 'original-audit-memory.py'), 'exec'), namespace)
    wire, observe = native.framework()
    return native, arena, namespace['audit_memory'], wire, observe

def recipes():
    raw = (HERE / 'original-validation-plan.json').read_bytes()
    need(sha(raw) == PLAN_SHA and len(raw) == 129508, 'original whole recipe document')
    plan = json.loads(raw)
    rows = plan['finite_cases']
    need(len(rows) == 72 and [row['case_id'] for row in rows] == list(range(72)),
         'all and only the 72 frozen recipes in original order')
    for row in rows:
        expected = expected_result(row)
        old = row['intended_result']
        legacy_output = bytes.fromhex(old['raw_hex'])
        copied_hex = (bytes(int(value != 0) for value in legacy_output).hex()
                      if row['dtype'] == 1 else old['raw_hex'])
        need(expected['shape'] == old['shape'] and expected['strides'] == old['strides']
             and expected['numel'] == old['numel'] and expected['logical_hex'] == copied_hex
             and expected['storage_offset'] == old['storage_offset'] == 0,
             (row['case_id'], 'coordinate model and frozen legacy output with Bool copy semantics'))
    return rows

def contiguous(shape, strides):
    if math.prod(shape) == 0:
        return True
    step = 1
    for size, stride in zip(reversed(shape), reversed(strides)):
        if size != 1:
            if stride != step:
                return False
            step *= size
    return True

def dense_strides(shape):
    result = [0] * len(shape)
    step = 1
    for axis in range(len(shape) - 1, -1, -1):
        result[axis] = step
        step *= max(shape[axis], 1)
    return result

def logical_bytes(raw, shape, strides, offset, width):
    result = bytearray()
    for coordinate in itertools.product(*(range(n) for n in shape)):
        at = (offset + sum(i * stride for i, stride in zip(coordinate, strides))) * width
        need(0 <= at <= len(raw) - width, 'independent logical address in actual storage extent')
        result.extend(raw[at:at + width])
    return bytes(result)

def expected_snapshot(dtype, shape, strides, offset, raw, version=0):
    name, width = DTYPES[dtype]
    need(len(raw) % width == 0, 'whole typed storage')
    result = dict(shape=list(shape), strides=list(strides), numel=math.prod(shape),
        storage_offset=offset * width, storage_bytes=len(raw), version=version,
        requires_grad=0, is_leaf=True, grad_fn=None, physical_hex=raw.hex(),
        logical_hex=logical_bytes(raw, shape, strides, offset, width).hex(),
        contiguous=contiguous(shape, strides), channels_last=False, dtype=name,
        element_width=width, is_view=False, base_is_none=True)
    need(set(result) == SNAPSHOT_FIELDS and len(shape) >= 5, 'complete rank-N noAD snapshot model')
    return result

def expected_input(row):
    g = row['input']
    raw = bytes.fromhex(g['storage_hex'])
    need(len(raw) == row['width'] * g['storage_elements'], 'frozen entire physical input')
    return expected_snapshot(row['dtype'], g['shape'], g['strides'], g['storage_offset'], raw)

def expected_result(row):
    g = row['input']; rank = len(g['shape'])
    dims = [int(row['arguments'][name]) for name in ('dim0', 'dim1')]
    need(all(-rank <= dim < rank for dim in dims), 'original positive recipe dimensions')
    d0, d1 = [dim + rank if dim < 0 else dim for dim in dims]
    shape = list(g['shape']); shape[d0], shape[d1] = shape[d1], shape[d0]
    physical = bytes.fromhex(g['storage_hex']); width = row['width']
    copied = bytearray()
    for output_coordinate in itertools.product(*(range(n) for n in shape)):
        original_coordinate = list(output_coordinate)
        original_coordinate[d0], original_coordinate[d1] = original_coordinate[d1], original_coordinate[d0]
        at = (g['storage_offset'] + sum(i * stride for i, stride in
              zip(original_coordinate, g['strides']))) * width
        need(0 <= at <= len(physical) - width, 'transpose source coordinate is in original extent')
        if row['dtype'] == 1:
            need(width == 1, 'frozen Bool element width')
            copied.append(1 if physical[at] != 0 else 0)
        else:
            copied.extend(physical[at:at + width])
    return expected_snapshot(row['dtype'], shape, dense_strides(shape), 0, bytes(copied))

def constructor(dtype, image):
    width = DTYPES[dtype][1]
    need(image['storage_offset'] % width == image['storage_bytes'] % width == 0,
         'constructor byte-to-element conversion is exact')
    return dict(dtype=dtype, shape=image['shape'], strides=image['strides'],
        offset=image['storage_offset'] // width, storage_elements=image['storage_bytes'] // width,
        physical_hex=image['physical_hex'])

def capture(memory, handle):
    physical = memory.tensor(handle)
    name, width = DTYPES[physical['dtype']]
    node = memory.node(physical['node'])
    result = dict(shape=physical['shape'], strides=physical['strides'], numel=physical['numel'],
        storage_offset=physical['offset'] * width, storage_bytes=physical['storage_bytes'],
        version=physical['version'], requires_grad=int(node[4]), is_leaf=node[5] == 0,
        grad_fn=None, physical_hex=physical['physical_hex'], logical_hex=physical['logical_hex'],
        contiguous=contiguous(physical['shape'], physical['strides']), channels_last=False,
        dtype=name, element_width=width, is_view=bool(node[51]), base_is_none=node[83] == 0)
    need(set(result) == SNAPSHOT_FIELDS, 'all 17 physical fields captured')
    return result, physical

def relations(handles, physical):
    return {a + '--' + b: dict(same_tensor=handles[a] == handles[b],
        same_storage=physical[a]['storage'] == physical[b]['storage'],
        same_version=physical[a]['version_handle'] == physical[b]['version_handle'])
        for a, b in itertools.combinations(handles, 2)}

def observe_group(run, native, audit, handles, expected, label):
    need(set(handles) == set(expected), (label, 'all live roles have complete expected states'))
    commands = []
    for handle in handles.values():
        commands.extend(((147, 1, 2, handle, 0, 0, 0, 0),
                         (147, 1, 3, handle, 0, 0, 0, 0)))
    result = run.call(commands, label=label + '-query-and-read', readonly=True) if commands else []
    owner = run.owner(label + '-complete-physical', True)
    memory = run.observe.Memory(owner['bytes'])
    snapshots, physical, witnesses = {}, {}, {}
    for index, (role, handle) in enumerate(handles.items()):
        value, seen = capture(memory, handle)
        need(value == expected[role], (label, role, 'complete 17-field value/geometry/version comparison',
                                      value, expected[role]))
        wire_expected = dict(expected[role], offset=expected[role]['storage_offset'] // seen['width'])
        query, read = result[2 * index:2 * index + 2]
        q = run.metadata(query, read, handle, wire_expected, (label, role))
        need(q[6:8] == (seen['storage'], seen['version_handle'])
             and q[12:14] == (seen['geometry_hold'], seen['geometry_bytes']),
             (label, role, 'wire and independently decoded physical identities'))
        snapshots[role], physical[role] = value, seen
        witnesses[role] = native.input_witness(memory, handle)
    audit_result = audit(memory, handles, physical)
    event = dict(label=label, frame=run.session.frames, snapshots=snapshots, physical=physical,
        witnesses=witnesses, relations=relations(handles, physical), audit=audit_result,
        owner_sha256=sha(owner['bytes']), owner_length=owner['length'])
    run.structural.append(event)
    return event

def copy_command(handle, row):
    return (168, 1, 1, handle, int(row['arguments']['dim0']), int(row['arguments']['dim1']), 0, 0)

def check_new_independent_copy(physical):
    source, source_alias, output, output_alias = [physical[name] for name in
        ('source', 'source_alias', 'output', 'output_alias')]
    need(len({item['token'] for item in (source, source_alias, output, output_alias)}) == 4,
         'four genuinely separate public Tensor wrappers')
    need(source['storage'] == source_alias['storage'] and source['version_handle'] == source_alias['version_handle'],
         'source alias shares actual Storage and Version')
    need(output['storage'] == output_alias['storage'] and output['version_handle'] == output_alias['version_handle'],
         'output alias shares actual Storage and Version')
    need(source['storage'] != output['storage'] and source['version_handle'] != output['version_handle'],
         'copy has independent actual Storage and Version even for empty or equal dimensions')

def add_storage_proxy(run, handles, expected, dtype, role, parent):
    image = expected[parent]; count = image['storage_bytes'] // image['element_width']
    proxy = expected_snapshot(dtype, [count, 1, 1, 1, 1], [1, 1, 1, 1, 1], 0,
                              bytes.fromhex(image['physical_hex']), image['version'])
    record, = run.call((run.alias(handles[parent], constructor(dtype, proxy)),), label='create-' + role)
    need(not record['payload'] and record['value'] not in handles.values(), 'real independent proxy wrapper')
    handles[role], expected[role] = record['value'], proxy

def mutate_storage(run, native, audit, handles, expected, dtype, family, word, label):
    before = observe_group(run, native, audit, handles, expected, label + '-before')
    proxy = family + '_proxy'
    record, = run.call(((201, 1, 1, handles[proxy], word, 1, 0, 0),), label=label + '-fill-actual-base-proxy')
    need(record['value'] == 1 and not record['payload'], 'original rank-N fill Version bump acknowledgement')
    width = DTYPES[dtype][1]; raw_word = word.to_bytes(width, 'little')
    for role in expected:
        if role.startswith(family):
            old = expected[role]
            raw = raw_word * (old['storage_bytes'] // width)
            expected[role] = expected_snapshot(dtype, old['shape'], old['strides'],
                old['storage_offset'] // width, raw, old['version'] + 1)
    after = observe_group(run, native, audit, handles, expected, label + '-after')
    for role in handles:
        need(all(after['physical'][role][field] == before['physical'][role][field]
                 for field in IDENTITY_FIELDS), (label, role, 'mutation preserves every physical identity'))
        if not role.startswith(family):
            need(after['witnesses'][role] == before['witnesses'][role],
                 (label, role, 'all other-family owned bytes exactly unchanged'))
    return after

def release_role(run, native, audit, handles, expected, role, label):
    before = observe_group(run, native, audit, handles, expected, label + '-before')
    token = handles[role]
    result, = run.call(((147, 1, 5, token, 0, 0, 0, 0),), label=label + '-release')
    need(not result['payload'], (label, 'release has no payload'))
    del handles[role]; del expected[role]
    after = observe_group(run, native, audit, handles, expected, label + '-survivors')
    for name in handles:
        need(before['snapshots'][name] == after['snapshots'][name]
             and all(before['physical'][name][field] == after['physical'][name][field]
                     for field in IDENTITY_FIELDS),
             (label, name, 'survivor full17 and every physical identity unchanged'))
    return after

def execute_case(native, audit, wire, observe, binary, directory, row, order):
    need(order in ORDERS, 'one of the two frozen lifetime orders')
    run = native.CapturedRun(wire, observe, binary, directory)
    try:
        handles, expected = {}, {'source': expected_input(row)}
        result, = run.call((run.create(constructor(row['dtype'], expected['source'])),), label='create-source')
        handles['source'] = result['value']; need(not result['payload'], 'constructor result has no payload')
        expected['source_alias'] = copy.deepcopy(expected['source'])
        result, = run.call((run.alias(handles['source'], constructor(row['dtype'], expected['source'])),),
                          label='create-source-alias')
        handles['source_alias'] = result['value']
        before = observe_group(run, native, audit, handles, expected, 'before-copy')
        operation = copy_command(handles['source_alias'], row)
        # The first record allocates and copies. A later record rejects. The
        # original capture enforces pointer/length/live/full-byte Owner equality.
        run.call((operation, (168, 1, 99, handles['source_alias'], 0, 0, 0, 0)),
                 label='late-copy-then-malformed-action-whole-Owner-rollback', error=7)
        result, = run.call((operation,), label='actual-transpose-copy')
        need(result['value'] not in handles.values() and not result['payload'],
             'new actual wire168 result handle and no synthetic output payload')
        handles['output'] = result['value']; expected['output'] = expected_result(row)
        after = observe_group(run, native, audit, handles, expected, 'after-copy')
        for role in ('source', 'source_alias'):
            need(after['witnesses'][role] == before['witnesses'][role],
                 (role, 'copy leaves entire original input-owned bytes unchanged'))
        result, = run.call((run.alias(handles['output'], constructor(row['dtype'], expected['output'])),),
                          label='create-output-alias')
        need(result['value'] not in handles.values() and not result['payload'], 'new output alias wrapper')
        handles['output_alias'] = result['value']; expected['output_alias'] = copy.deepcopy(expected['output'])
        initial = observe_group(run, native, audit, handles, expected, 'four-independent-wrapper-roles')
        check_new_independent_copy(initial['physical'])
        for family in ('source', 'output'):
            add_storage_proxy(run, handles, expected, row['dtype'], family + '_proxy', family)
        mutate_storage(run, native, audit, handles, expected, row['dtype'], 'source',
                       FILL_WORDS[row['dtype']][0], 'mutate-source-only')
        mutate_storage(run, native, audit, handles, expected, row['dtype'], 'output',
                       FILL_WORDS[row['dtype']][1], 'mutate-output-only')
        for name in ('source_proxy', 'output_proxy'):
            release_role(run, native, audit, handles, expected, name, 'release-' + name)
        release_order = (['source', 'source_alias', 'output', 'output_alias'] if order == ORDERS[0]
                         else ['output', 'output_alias', 'source', 'source_alias'])
        for role in release_order:
            release_role(run, native, audit, handles, expected, role, 'release-' + role)
        need(not handles and not expected, 'all six committed Tensor wrappers released')
        # A stale released public handle is a real generation failure; no made-up handle fixture.
        stale = initial['physical']['output']['token']
        run.call((copy_command(stale, row),), label='real-released-handle-refusal', error=1)
        run.finish()
        return dict(case_id=row['case_id'], order=order, recipe_sha256=sha(canonical(row)),
            status='PASS_NATIVE_INTEGER_MODEL_AND_LIFECYCLE_ONLY',
            snapshots=sum(len(event.get('snapshots', {})) for event in run.structural),
            snapshot_fields=17, frames=len(run.frames), owners=len(run.owners),
            committed_tensors_created=6, committed_tensors_released=6, copy_calls=1,
            late_copy_transaction_rollbacks=1, stale_handle_refusals=1,
            initial_snapshots=initial['snapshots'], initial_physical=initial['physical'],
            readonly_bytes=run.readonly_bytes, rollback_bytes=run.rollback_bytes,
            original_request_response_frames_retained=True, complete_Owner_CAS_retained=True,
            internal_allocator_faults_executed=False, upstream_reference_compared=False)
    except BaseException:
        run.failure()
        raise

def execute_protocol_controls(native, arena, wire, observe, binary, directory, row):
    run = native.CapturedRun(wire, observe, binary, directory)
    refusals = []
    try:
        source = expected_input(row)
        result, = run.call((run.create(constructor(row['dtype'], source)),), label='protocol-source')
        handle = result['value']; rank = len(source['shape'])
        command = list(copy_command(handle, row))
        cases = []
        for name, slot, value in [('version', 1, 2), ('action', 2, 0),
                                  ('reserved6', 6, 1), ('reserved7', 7, 1)]:
            new = command.copy(); new[slot] = value; cases.append((name, new, 7))
        for dimension in (rank, -rank-1, -(1 << 63), (1 << 63)-1):
            for slot in (4, 5):
                new = command.copy(); new[slot] = dimension
                cases.append(('dimension-%s-%s' % (slot, dimension), new, 2))
        new = command.copy(); new[3] = 0; cases.append(('null-handle', new, 1))
        for label, packet, status in cases:
            run.call((packet,), label=label, error=status); refusals.append(dict(label=label, status=status))
        # This is an actual valid rank-four input followed by the operation's
        # domain refusal, not a rank65 constructor failure relabelled as wire168.
        low = dict(dtype=0, shape=[1, 1, 1, 1], strides=[1, 1, 1, 1], offset=0,
                   storage_elements=1, physical_hex='0000803f')
        result, = run.call((run.create(low),), label='create-real-low-rank-fixture')
        low_handle = result['value']
        run.call(((168, 1, 1, low_handle, 0, 3, 0, 0),), label='real-rank4-domain-refusal', error=7)
        refusals.append(dict(label='real-rank4-domain-refusal', status=7))
        run.call(((147, 1, 5, low_handle, 0, 0, 0, 0),), label='release-low-rank-fixture')
        run.call(((147, 1, 5, handle, 0, 0, 0, 0),), label='release-protocol-source')
        # Real strict leaves in both supported half dtypes; raw witness is used
        # for AD fixtures. The strict noAD observer is never weakened or called
        # on an AD handle. Unified2019 maps this old management API to wire202.
        for dtype, word in ((5, '003c'), (6, '803f')):
            leaf = dict(dtype=dtype, shape=[1, 1, 1, 1, 1], strides=[1, 1, 1, 1, 1],
                        offset=0, storage_elements=1, physical_hex=word)
            result, = run.call((run.create(leaf),), label='create-leaf-%s' % dtype)
            token = result['value']
            run.call(((202, 1, 1, token, 0, 0, 0, 0),), label='enable-real-strict-leaf-%s' % dtype)
            owner = run.owner('real-AD-fixture-%s' % dtype, True)
            memory = observe.Memory(owner['bytes']); witness = native.input_witness(memory, token)
            need(witness['descriptor'][4] == 1 and witness['descriptor'][5] == 0,
                 'genuine requires-grad leaf without history')
            run.call(((168, 1, 1, token, 0, 4, 0, 0),),
                     label='requires-grad-domain-refusal-%s' % dtype, error=7)
            after = observe.Memory(run.owner('AD-after-refusal-%s' % dtype, True)['bytes'])
            need(native.input_witness(after, token) == witness, 'all actual AD fixture owned words unchanged')
            run.structural.append(dict(label='AD-domain-refusal-%s' % dtype, witness=witness,
                                       complete_before_after_witness_equal=True))
            refusals.append(dict(label='requires-grad-domain-refusal-%s' % dtype, status=7))
            run.call(((202, 1, 4, token, 0, 0, 0, 0),), label='release-real-strict-leaf-%s' % dtype)
        memory = observe.Memory(run.owner('protocol-final-reclamation', True)['bytes'])
        audit = arena.inspect(memory, reclaimed=True)
        run.structural.append(dict(label='protocol-final-reclamation', audit=audit))
        run.finish()
        return dict(status='PASS_FINITE_PROTOCOL_REFUSALS_ONLY', refusals=refusals,
            frames=len(run.frames), owners=len(run.owners), rollback_bytes=run.rollback_bytes,
            real_AD_fixtures=2, strict_noAD_observer_unchanged=True,
            rank65_and_private_dtype_fixtures_not_constructed=True,
            allocator_capacity_fault_injection_not_executed=True)
    except BaseException:
        run.failure()
        raise
