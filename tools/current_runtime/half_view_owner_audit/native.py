"""Actual native owner observations and exact replay; no expected Tensor arithmetic."""
import hashlib
import importlib.util
import inspect
from pathlib import Path
import struct

from f64_view import native as original
from f64_view import family_native
from numeric_predicates.native import Observer

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('half_owner_case_contract', HERE / 'cases.py')
cases = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cases)
Memory, Live, Replay, load_wire = original.Memory, original.Live, original.Replay, original.load_wire
need = original.require

OWNER_SOURCE = inspect.getsource(original.OwnerModel)
SUBSTITUTIONS = [
    ("                offset = geometry['storage_offset'] * 8",
     "                offset = geometry['storage_offset'] * self.base['element_size']"),
    ("                expected[72] = 4",
     "                expected[72] = {'torch.float32': 0, 'torch.float64': 4, 'torch.float16': 5, 'torch.bfloat16': 6}[self.base['dtype']]"),
]
DERIVED_OWNER = OWNER_SOURCE
for before, after in SUBSTITUTIONS:
    need(DERIVED_OWNER.count(before) == 1, 'one exact owner representation substitution')
    DERIVED_OWNER = DERIVED_OWNER.replace(before, after, 1)
INVERSE = DERIVED_OWNER
for before, after in reversed(SUBSTITUTIONS):
    need(INVERSE.count(after) == 1, 'one exact owner representation inverse')
    INVERSE = INVERSE.replace(after, before, 1)
need(INVERSE == OWNER_SOURCE, 'all original84-word and8-table predicates are retained')
owner_context = dict(original.__dict__)
exec(compile(DERIVED_OWNER, '<exact owner dtype/width representation>', 'exec'), owner_context)
OwnerModel = owner_context['OwnerModel']


def owner_proof():
    sha = lambda text: hashlib.sha256(text.encode()).hexdigest()
    return dict(original_sha256=sha(OWNER_SOURCE), derived_sha256=sha(DERIVED_OWNER),
        whole_class_inverse_exact=True, substitutions=[dict(before=a, after=b) for a, b in SUBSTITUTIONS],
        all84_descriptor_comparisons_retained=True, all8_owner_table_inventories_retained=True,
        complete_root_lifetime_and_final_owner_predicates_retained=True)


def start(n, row):
    counter = Memory(n.s.owner()['bytes']).q(120)
    spec = row['spec']
    root = n.create(spec['dtype'], [spec['base']], cases.raw_input(spec['dtype'], spec['base']))
    model = OwnerModel(n, root, row['stages'][0]['tensors']['root'], counter)
    handles = {'root': root}
    model.observe(n, handles, row['stages'][0])
    return model, handles


def execute_operation(n, model, handles, row, at):
    operation = row['operations'][at]
    name, kind = operation['name'], operation['kind']
    if kind == 'view':
        counter = Memory(n.s.owner()['bytes']).q(120)
        geometry = {key: row['spec'][key] for key in ('shape', 'strides', 'offset')}
        status, records, _, _ = n.issue(original.view_packet(n.wire, handles[operation['source']], geometry))
        n.check('native view matches actual strict Torch acceptance', status, 0)
        n.check('one matching newly created view result', [r['opcode'] for r in records], [111])
        handles[name] = records[0]['value']
        model.register(n, name, handles[name], row['stages'][at + 1]['tensors'][name], counter)
    elif kind == 'write':
        n.one(12, handles[name], 0, operation['word'])
    else:
        need(kind == 'release', 'fixed original operation kind')
        n.one(41, handles.pop(name))
    model.observe(n, handles, row['stages'][at + 1])


def compare(n, row):
    generator, rng = n.begin()
    model, handles = start(n, row)
    for at in range(len(row['operations'])):
        execute_operation(n, model, handles, row, at)
    n.check('all successful root and view handles explicitly released', handles, {})
    n.end(generator, rng)
    model.finish(n)
    return dict(name=row['spec']['name'], accepted=True, stages=len(row['stages']),
        exact_Torch_bits_metadata_alias_and_version=True, actual_Torch_root_liveness=True,
        all84_live_descriptor_words=True, all8_live_owner_tables=True)


def descriptor_offset(memory, token, field):
    index = memory.row(1, token)[6]
    page = memory.q(4096 + (index >> 8) * 8)
    need(page >> 63 == 1 and field % 8 == 0 and 0 <= field < 672, 'one owned descriptor word')
    return memory.start + (page & ((1 << 63) - 1)) + (index & 255) * 672 + field


def row_offset(memory, kind, token, field):
    slot = token & 0xffffff
    need(0 < slot <= memory.slots and field % 8 == 0 and 0 <= field < 64, 'one owned table row word')
    return 139264 + 128 + ((kind - 1) * memory.slots + slot - 1) * 64 + field


def fault_words(memory, handles, fault):
    kind = fault['kind']
    root = handles['root']
    root_node = memory.node(root)
    view = handles.get('view')
    if kind == 'descriptor':
        return [(descriptor_offset(memory, handles[fault['target']], fault['field']), fault['value'])]
    if kind == 'view_flags':
        target = handles[fault['target']]
        return [(descriptor_offset(memory, target, 408), fault['view']),
                (descriptor_offset(memory, target, 664), fault['flag'])]
    view_node = memory.node(view)
    if kind in ('odd-offset', 'out-of-storage'):
        storage = memory.row(2, view_node[27])
        offset = 1 if kind == 'odd-offset' else storage[3]
        return [(descriptor_offset(memory, view, 232), offset),
                (descriptor_offset(memory, view, 16), (1 << 63) + storage[2] + offset),
                (row_offset(memory, 1, view, 32), offset),
                (row_offset(memory, 1, view, 40), max(storage[3] - offset, 0))]
    if kind == 'missing-root-index':
        return [(descriptor_offset(memory, view, 640), 0)]
    if kind == 'wrong-root-incarnation':
        return [(descriptor_offset(memory, view, 648), view_node[81] + 1)]
    if kind == 'future-version':
        return [(descriptor_offset(memory, view, 656), memory.row(3, view_node[28])[2] + 1)]
    if kind in ('root-children-zero', 'root-children-two'):
        return [(descriptor_offset(memory, root, 600), 0 if kind.endswith('zero') else 2)]
    if kind in ('root-retains-zero', 'root-retains-two'):
        return [(descriptor_offset(memory, root, 208), 0 if kind.endswith('zero') else 2)]
    if kind == 'storage-strong-plus-one':
        token = root_node[27]
        return [(row_offset(memory, 2, token, 40), memory.row(2, token)[5] + 1)]
    if kind == 'version-strong-plus-one':
        token = root_node[28]
        return [(row_offset(memory, 3, token, 24), memory.row(3, token)[3] + 1)]
    need(kind == 'tensor-span-plus-one', 'complete explicit fault inventory')
    return [(row_offset(memory, 1, view, 40), memory.row(1, view)[5] + 1)]


def audit_fault(n, row, fault):
    generator, rng = n.begin()
    model, handles = start(n, row)
    stage = row['stages'][0]
    if fault['with_view']:
        for at, operation in enumerate(row['operations']):
            execute_operation(n, model, handles, row, at)
            stage = row['stages'][at + 1]
            if operation['kind'] == 'view':
                break
    memory = Memory(n.s.owner()['bytes'])
    replacements = [(offset, value) for offset, value in fault_words(memory, handles, fault)
                    if memory.q(offset) != value]
    need(replacements, 'every fault changes at least one actual word')
    saved, before = family_native.replace_words(n, replacements)
    maps = n.s.maps()
    try:
        status, records, _, _ = n.issue(n.wire.packet([(53,)]))
        n.check('actual native owner audit rejects the exact invalid state: ' + fault['name'], status, 9)
        n.check('refused owner audit publishes no capabilities', records, [])
        n.check('failed audit restores every actual mapping', n.s.maps(), maps)
    finally:
        changed, _ = family_native.replace_words(n, saved)
        n.check('restore exactly all injected diagnostic words', changed, replacements)
        n.check('restore the complete original owner bytes and identities', n.s.owner(), before)
    model.observe(n, handles, stage)
    for name in reversed(list(handles)):
        n.one(41, handles.pop(name))
    n.end(generator, rng)
    model.finish(n)
    return dict(name=fault['name'], status=9, fault=fault, injected_words=len(replacements),
        candidate_binary_modified=False, exact_original_owner_restored=True,
        complete_owner_rollback=True, complete_mapping_rollback=True, recovered_actual_Torch_state=True)


def factory_view_failure(wire, dtype):
    count = 3
    end = 32 + count * 64
    data = end + 64
    raw = cases.raw_input(dtype, 1)
    view_at = (data + len(raw) + 7) & ~7
    commands = struct.pack('<8Q', 97, dtype, end, 0, 0, 0, 0, 0)
    commands += struct.pack('<8Q', 111, wire.reference(1), view_at, 80, 0, 0, 0, 0)
    commands += struct.pack('<8Q', 125, wire.reference(2), 0, 0, 0, 0, 0, 0)
    config = struct.pack('<8Q', 1, 0, 1, 0, 0, 0, data, len(raw))
    geometry = original.view_config(dict(shape=[1], strides=[1], offset=0))
    return b'HTORCH03' + struct.pack('<3Q', count, view_at + 80, 0) + commands + config + raw + b'\0' * (view_at - data - len(raw)) + geometry


def rollback(n, row, same_frame):
    generator, rng = n.begin()
    model, handles = start(n, row)
    root = handles['root']
    maps = n.s.maps()
    request = factory_view_failure(n.wire, row['spec']['dtype']) if same_frame else n.wire.packet([
        (111, root, n.wire.Payload(original.view_config(dict(shape=[1], strides=[1], offset=0))), 80),
        (125, root)])
    status, records, _, _ = n.issue(request)
    n.check('registered conv_bias_forward rejects the first non-F32 argument with exact dtype error', status, 7)
    n.check('failed successful-prefix transaction publishes no partial capability', records, [])
    n.check('failed successful-prefix transaction restores every actual mapping', n.s.maps(), maps)
    model.observe(n, handles, row['stages'][0])
    n.one(41, handles.pop('root'))
    n.end(generator, rng)
    model.finish(n)
    return dict(dtype=row['spec']['dtype'], same_frame=same_frame, status=7,
                complete_owner_rollback=True, complete_mapping_rollback=True, original_request_family_retained=True)


def recipes(reference):
    rows = reference['report']['rows']
    by_dtype = {dtype: next(row for row in rows if row['spec']['dtype'] == dtype
                           and row['spec']['name'].endswith('/singleton')) for dtype in (5, 6)}
    plans = [('legal-%03d' % i, compare, (row,)) for i, row in enumerate(rows)]
    plans += [('fault-%03d' % i, audit_fault, (by_dtype[fault['dtype']], fault)) for i, fault in enumerate(cases.FAULTS)]
    plans += [('rollback-%d-%d' % (dtype, int(same)), rollback, (by_dtype[dtype], same))
              for dtype in (5, 6) for same in (False, True)]
    need(len(plans) == cases.COUNTS['native_sessions'] == 140, 'complete frozen140 session denominator')
    return plans
