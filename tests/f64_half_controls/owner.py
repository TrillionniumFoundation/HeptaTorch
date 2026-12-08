"""Original complete owner model with explicit Half dtype/width and support retention."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
from f64_view.native import Memory, indexed_node, live_rows, descriptor_only_contract, require, MASK

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sha=lambda raw:hashlib.sha256(raw).hexdigest()


def owner_body(raw):
    node=next(n for n in ast.parse(raw).body if isinstance(n,ast.ClassDef) and n.name=='OwnerModel')
    return b''.join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])


def admit(inputs):
    proof=json.loads(inputs.bind(HERE/'owner-derivation.json'))
    actual=inputs.bind(ROOT/proof['original_path'])
    if sha(actual)==proof['original_file_sha256']:
        original=actual
        inverse=dict(whole_file_inverse_exact=True,native_execution_performed=False,stages=0)
    else:
        path=ROOT/'tools/current_runtime/canonical933_admission/runtime.py';inputs.bind(path)
        spec=importlib.util.spec_from_file_location('f64_half_original_owner_admission',path)
        current=importlib.util.module_from_spec(spec);spec.loader.exec_module(current)
        original,inverse=current.restore_observer(proof['original_path'],actual,inputs.bind)
    require(sha(original)==proof['original_file_sha256'] and inverse['whole_file_inverse_exact'] is True,
            'complete original F64 owner source after actual-to-original metadata/control inverse')
    before=owner_body(original);current=owner_body(inputs.bind(Path(__file__).resolve()))
    require(owner_body(actual)==before and sha(before)==proof['original_class_sha256']
            and sha(current)==proof['derived_class_sha256'],
            'actual F64 owner class stays exact and every copied Half class byte is declared')
    restored=current
    for site in reversed(proof['replacements']):
        a,b=site['before'].encode(),site['after'].encode()
        require(restored.count(b)==site['expected_count']==1,'exact owner-class inverse replacement')
        restored=restored.replace(b,a,1)
    require(restored==before,'whole owner-class inverse preserves every original assertion and finish function')
    return dict(proof,actual_source_inverse=inverse,actual_native_module_sha256=sha(actual),
        native_execution_performed=False,descriptor_only_finish_called_for_mixed_inventory=False)


class OwnerModel:
    """All84 words of every live descriptor and all live rows of all8 tables.

Opaque capability tokens and relative allocations are observed identities.
Their relationships, complete descriptor fields and reference counts are
derived from the unchanged HIA constructors/root-retain/alias/release bodies.
No expected tensor bytes are computed here.
"""
    def __init__(self, n, root, reference_root, previous_counter, *, extra_views=0):
        memory = Memory(n.s.owner()['bytes'])
        row = memory.row(1, root)
        node = memory.node(root)
        n.check('factory publishes exactly the next native incarnation', node[40], previous_counter + 1)
        n.check('factory and any same-frame view consume exact constructor incarnations',
                memory.q(120), previous_counter + 1 + extra_views)
        self.root = root
        self.root_index, self.root_incarnation = row[6], node[40]
        self.storage, self.version = node[27:29]
        self.storage_geometry = memory.row(2, self.storage)[2:5]
        self.base = reference_root
        self.known = {'root': dict(handle=root, index=self.root_index, incarnation=self.root_incarnation,
                                   geometry=reference_root, created_version=reference_root['version'])}
        self.support = {kind: live_rows(memory, kind) for kind in range(1, 9)}
        self.support[1].pop(root)
        self.support[2].pop(self.storage)
        self.support[3].pop(self.version)

    def register(self, n, name, token, expected, previous_counter, *, remaining_views=0):
        memory = Memory(n.s.owner()['bytes'])
        row = memory.row(1, token)
        node = memory.node(token)
        n.check('each view publishes exactly the next incarnation', node[40], previous_counter + 1)
        n.check('every view constructor increments the complete native incarnation counter once',
                memory.q(120), previous_counter + 1 + remaining_views)
        n.check('new view capability differs from every previous Tensor identity',
                token not in [item['handle'] for item in self.known.values()], True)
        self.known[name] = dict(handle=token, index=row[6], incarnation=node[40], geometry=expected,
                                created_version=expected['version'])

    def observe(self, n, handles, stage):
        # Audit before metadata reads, so a read cannot normalize an invalid flag.
        n.check('actual command53 audit before any public metadata refresh', n.one(53)['value'], 1)
        n.check('all declared live public Tensor names', set(handles), set(stage['tensors']))
        for name, token in handles.items():
            actual, _ = n.tensor(token)
            n.check('complete actual Torch bits/geometry/version/flags: ' + name,
                    actual, n.expected(stage['tensors'][name]))
        memory = Memory(n.s.owner()['bytes'])
        liveness = stage['actual_Torch_Tensor_liveness']
        n.check('all created Tensor lifetimes have actual Torch weak-reference observations', set(liveness), set(self.known))
        active = {}
        for name, item in self.known.items():
            node = indexed_node(memory, item['index'])
            alive = node[38] > 0 and node[40] == item['incarnation']
            n.check('actual Tensor lifetime and incarnation match Torch: ' + name, alive, liveness[name])
            if alive:
                active[name] = item
        children = len(active) - int('root' in active)
        n.check('every surviving view keeps the original root alive', bool(children) <= ('root' in active), True)
        expected_rows = {kind: dict(rows) for kind, rows in self.support.items()}
        # Descriptor pages are permanent runtime bookkeeping. A larger alias
        # family may allocate another page; its complete rows are constrained
        # by the unchanged page allocator, not copied from arbitrary live rows.
        for page_index in range((memory.q(8) + 255) // 256):
            page = memory.q(4096 + page_index * 8)
            buffer = memory.q(6144 + page_index * 8)
            require(page >> 63 == 1, 'complete native descriptor-page table')
            storage = memory.row(6, buffer)[2]
            page_storage = (storage >> 32, 1, page & (MASK >> 1), 172032, 172032, 1, 1, 0)
            page_buffer = (buffer >> 32, 1, storage, 1, 0, 0, 0, 0)
            require(storage != self.storage and storage not in expected_rows[3]
                    and buffer not in expected_rows[1], 'descriptor pages do not alias the Tensor family')
            if storage in expected_rows[2]:
                n.check('prior descriptor-page Storage stays exact', expected_rows[2][storage], page_storage)
            if buffer in expected_rows[6]:
                n.check('prior descriptor-page Buffer stays exact', expected_rows[6][buffer], page_buffer)
            expected_rows[2][storage] = page_storage
            expected_rows[6][buffer] = page_buffer
        if active:
            require('root' in active and handles, 'live alias family has one retained true root')
            observed_version = next(iter(stage['tensors'].values()))['version']
            n.check('all independent Torch aliases expose the same version',
                    {value['version'] for value in stage['tensors'].values()}, {observed_version})
            storage_row = memory.row(2, self.storage)
            version_row = memory.row(3, self.version)
            expected_rows[2][self.storage] = (self.storage >> 32, 1, *self.storage_geometry, len(active), 1, 0)
            expected_rows[3][self.version] = (self.version >> 32, 1, observed_version, len(active), 0, 0, 0, 0)
            n.check('all original Storage geometry and strong/weak counts', storage_row, expected_rows[2][self.storage])
            n.check('complete shared Version object and strong count', version_row, expected_rows[3][self.version])
            for name, item in active.items():
                geometry = self.base if name == 'root' else stage['tensors'][name]
                shape, strides = geometry['shape'], geometry['strides']
                offset = geometry['storage_offset'] * self.base['element_size']
                token = item['handle']
                expected = [0] * 84
                expected[0:3] = [len(shape), geometry['numel'], (1 << 63) + self.storage_geometry[0] + offset]
                expected[8] = self.root_index
                expected[12:12 + len(shape)] = shape
                expected[16:16 + len(strides)] = strides
                expected[24:31] = [token, int(name in handles), children if name == 'root' else 0,
                                   self.storage, self.version, offset, 1]
                expected[38] = 1
                expected[40] = item['incarnation']
                expected[72] = {'torch.float16':5,'torch.bfloat16':6}[self.base['dtype']]
                if name == 'root':
                    expected[75] = children
                else:
                    expected[51] = 1
                    expected[80:84] = [self.root_index, self.root_incarnation, item['created_version'], 1]
                n.check('all84 independently derived no-AD descriptor words: ' + name,
                        list(indexed_node(memory, item['index'])), expected)
                expected_rows[1][token] = (token >> 32, 1, self.storage, self.version, offset,
                    max(self.base['storage_bytes'] - offset, 0), item['index'], 0)
        for kind in range(1, 9):
            n.check('entire live inventory of native owner table%d' % kind,
                    live_rows(memory, kind), expected_rows[kind])
        n.check('each actual Torch alias has the retained original Storage and true root',
                all(value['shared_original_storage'] and value['original_root_base'] for value in stage['aliases'].values()), True)

    def finish(self, n):
        n.check('all original family capabilities and owner references are released',
                descriptor_only_contract(n.s.owner()['bytes'], self.root_index, self.storage, self.version), True)

