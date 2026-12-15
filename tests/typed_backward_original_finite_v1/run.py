#!/usr/bin/env python3
"""Successor native regression over unchanged original136/148 inputs and math.
This is not a replay of the frozen original qualification or an actual Torch run.
"""
import argparse, copy, hashlib, importlib.util, itertools, json, math, struct, sys, time, traceback
from pathlib import Path
HERE = Path(__file__).resolve().parent
MIGRATIONS = {'leaf': [125, 126, 133, 134], 'chain': [135, 136, 143, 144]}

def need(value, message):
    if not value:
        raise AssertionError(message)

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

def frozen(repo):
    inventory = json.loads((HERE / 'frozen_inputs.json').read_bytes())
    result = {}
    for name, expected in inventory.items():
        raw = (repo / 'tests' / name).read_bytes()
        actual = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
            git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())
        need(actual == expected, (name, 'unchanged frozen input/math producer'))
    for kind in ('leaf', 'chain'):
        path = repo / 'tests' / ('typed_backward_' + kind + '_v1')
        saved = {n: sys.modules.get(n) for n in ('cases', 'support')}
        try:
            support = load(path / 'support.py', 'support')
            cases = load(path / 'cases.py', 'cases')
            model = load(path / 'model.py', 'frozen_' + kind + '_model')
            raw, rows = cases.load(path / 'recipes.jsonl')
            result[kind] = (cases, model, rows)
        finally:
            for name, module in saved.items():
                if module is None:
                    sys.modules.pop(name, None)
                else:
                    sys.modules[name] = module
    return result, inventory

def geometry(g):
    words = [g['dtype'], len(g['shape']), g['storage_offset_elements'], g['storage_elements'], *g['shape'], *g['strides']]
    return struct.pack('<' + 'Q' * len(words), *words)

class FrozenCase:
    """Uses the unchanged branching transport methods with original math oracles."""
    def __init__(self, spec, kind, cases, model, wire, observer, binary, output):
        self.spec, self.kind, self.cases, self.math = spec, kind, cases, model
        self.wire, self.observer, self.output = wire, observer, output
        output.mkdir()
        self.session = wire.Session(binary, directory=output / 'transport')
        self.tokens, self.calls, self.events, self.owners = {}, [], [], []
        self.rollbacks = self.refusals = self.backwards = self.clears = 0
        self.active = None
        self.gradwords, self.gradversions = {}, {}
        self.images = model.input_images(spec)
        self.public = list(self.images)
        self.parents, self.descriptors = {}, {'base': spec['base'], 'seed': spec['seed']}
        views = spec['views'] if kind == 'chain' else [spec['view']]
        parent = 'base'
        for i, g in enumerate(views):
            name = 'v' + str(i) if kind == 'chain' else 'view'
            self.parents[name] = parent
            self.descriptors[name] = dict(spec['base'], **g)
            parent = name
        self.root = parent
        self.op = 221 if kind == 'chain' else 220
        self.migrated = spec['index'] in MIGRATIONS[kind]
        self.supported = spec['implementation_domain'] == 'supported'
        need(self.migrated == (spec['refusal'] in ('nan_seed', 'infinite_seed')), 'explicit original index migration')
        self.contribution = model.scatter(spec) if self.supported else self.raw_scatter() if self.migrated else None

    def raw_scatter(self):
        root, base = self.descriptors[self.root], self.spec['base']
        data = bytes.fromhex(self.images['seed']['logical_hex'])
        words = struct.unpack('<' + 'H' * (len(data) // 2), data)
        result = [0] * math.prod(base['shape'])
        used = set()
        for ix, word in zip(itertools.product(*(range(n) for n in root['shape'])), words):
            at = root['storage_offset_elements'] - base['storage_offset_elements'] + sum(i * s for i, s in zip(ix, root['strides']))
            need(0 <= at < len(result) and at not in used, 'migration is exact injective raw scatter')
            used.add(at)
            result[at] = word
        need(len(used) == math.prod(root['shape']), 'whole raw migration seed')
        return result

    def construct(self, name, g):
        raw, data = geometry(g), bytes.fromhex(g['physical_hex'])
        row, = self.call([(147, 1, 1, self.wire.Payload(raw), len(raw), self.wire.Payload(data), len(data), 0)], 'create-' + name)
        need(row['value'] and not row['payload'] and row['value'] not in self.tokens.values(), 'distinct input')
        self.tokens[name] = row['value']

    def setup(self):
        self.construct('base', self.spec['base'])
        if self.kind == 'chain' and self.spec['seed_alias']:
            raw = geometry(self.spec['seed'])
            row, = self.call([(147, 1, 6, self.tokens['base'], self.wire.Payload(raw), len(raw), 0, 0)], 'create-aliased-seed')
            self.tokens['seed'] = row['value']
        if self.kind == 'chain' and self.spec['refusal'] == 'stale_view_version':
            raw = geometry(self.spec['base'])
            row, = self.call([(147, 1, 6, self.tokens['base'], self.wire.Payload(raw), len(raw), 0, 0)], 'create-version-mutator')
            self.tokens['mutator'] = row['value']
        row, = self.call([(202, 1, 1, self.tokens['base'], 0, 0, 0, 0)], 'enable-leaf')
        need(row['value'] == self.tokens['base'] and not row['payload'], 'same public leaf')
        for name, parent in self.parents.items():
            raw = geometry(self.descriptors[name])
            op, action = (221, 7) if self.kind == 'chain' else (211, 1)
            command = (op, 1, action, self.tokens[parent], self.wire.Payload(raw), len(raw), 0, 0)
            self.call([command, (self.op, 1, 99, 0, 0, 0, 0, 0)], 'create-' + name + '-rollback', error=7)
            self.rollbacks += 1
            row, = self.call([command], 'create-' + name)
            need(row['value'] and not row['payload'] and row['value'] not in self.tokens.values(), 'distinct real view')
            self.tokens[name] = row['value']
        if 'seed' not in self.tokens:
            if self.spec['seed_alias']:
                raw = geometry(self.spec['seed'])
                row, = self.call([(211, 1, 5, self.tokens[self.root], self.wire.Payload(raw), len(raw), 0, 0)], 'create-aliased-seed')
                self.tokens['seed'] = row['value']
            else:
                self.construct('seed', self.spec['seed'])
        if self.spec['refusal'] == 'stale_view_version':
            word = 0x3c00 if self.spec['base']['dtype'] == 5 else 0x3f80
            self.ack([(201, 1, 1, self.tokens.get('mutator', self.tokens['base']), word, 1, 0, 0)], 'invalidate-saved-Version')
            if 'mutator' in self.tokens:
                self.ack([(147, 1, 5, self.tokens.pop('mutator'), 0, 0, 0, 0)], 'release-mutator')

    def live_sources(self):
        live = {n for n in self.public if n == 'base' or n in self.parents}
        for name in list(live):
            while name in self.parents:
                name = self.parents[name]
                live.add(name)
        return live

    def binding(self):
        return self.active if 'base' in self.live_sources() else None

    def query(self, name):
        if name.startswith('grad'):
            return self.op, 4, 5
        if name == 'base' or name in self.parents:
            return (221, 8, 9) if self.kind == 'chain' else (211, 2, 3)
        return 147, 2, 3

    def audit(self, label):
        commands = []
        queried = [] if self.spec['refusal'] == 'stale_view_version' else self.public
        for name in queried:
            op, query, read = self.query(name)
            commands += [(op, 1, query, self.tokens[name], 0, 0, 0, 0), (op, 1, read, self.tokens[name], 0, 0, 0, 0)]
        rows = self.call(commands, label + '-public-read', readonly=True) if commands else []
        owner = self.session.owner()
        self.retain_owner(label, owner)
        memory = self.observer.Memory(owner['bytes'])
        sources = self.live_sources()
        owned = sources | set(self.public)
        bound = self.binding()
        if bound:
            owned.add(bound)
        physical = {n: B.decode(memory, self.tokens[n], n in self.public, self.observer) for n in owned}
        views = sources - {'base'}
        need(memory.live_tensor_count() == len(owned), (label, 'complete Tensor census'))
        need(memory.geometry_holds() == {p['descriptor'][13]: p['node'] for p in physical.values()}, 'complete private geometry census')
        actual = {}
        for name, p in physical.items():
            n, image = p['descriptor'], p['image']
            incoming = sum(self.parents[v] == name for v in views)
            strong = sum(v['descriptor'][27] == n[27] for v in physical.values())
            versions = sum(v['descriptor'][28] == n[28] for v in physical.values())
            need(p['storage'][5:8] == (strong, 1, 0) and p['version'][3] == versions, (label, name, 'exact Storage/Version retains'))
            if name == 'base':
                need(n[5] == 0 and n[11] == incoming and n[75] == len(views) and n[26] == incoming + len(views), 'leaf immediate edges and ViewInfo ownership')
                need(n[45] == int(bound is not None) and n[48] == (physical[bound]['node'] if bound else 0), 'real leaf.grad binding')
                need(n[49] == (physical[bound]['descriptor'][40] if bound else 0), 'gradient incarnation')
            elif name in views:
                parent, base = physical[self.parents[name]], physical['base']
                need(n[5] == 44 and n[6] == parent['node'] and n[9] == n[51] == n[83] == 1, 'real retained parent edge')
                need(n[11] == 0 and n[26] == incoming and n[80] == base['node'] and n[81] == base['descriptor'][40], 'private immediate parent and ultimate leaf')
                need(n[27:29] == base['descriptor'][27:29] and n[82] == 0, 'source sharing and original saved Version')
                if self.kind == 'chain':
                    depth, cursor = 0, name
                    while cursor != 'base':
                        depth += 1
                        cursor = self.parents[cursor]
                    hold = memory.row(6, n[34])
                    storage, raw = memory.storage(hold[2])
                    need(hold[3:] == (1, 0, 0, 0, 0) and storage[3] == 64 and storage[5:8] == (1, 1, 0), 'exact graph metadata ownership')
                    need(struct.unpack('<8Q', raw) == (B.CHAIN_MAGIC, 1, p['node'], n[40], parent['node'], parent['descriptor'][40], depth, base['node']), 'all eight chain metadata words')
                else:
                    need(n[34] == 0, 'original leaf view has no chain Hold')
            elif name.startswith('grad'):
                need(n[4] == n[5] == n[51] == n[83] == 0 and n[26] == n[50] == int(name == bound), 'real public/private gradient retain')
                if 'base' in physical:
                    need(n[27] != physical['base']['descriptor'][27] and n[28] != physical['base']['descriptor'][28], 'independent real gradient')
            else:
                need(n[4] == n[5] == n[26] == n[51] == n[83] == 0, 'original independent noAD seed')
            value = dict(shape=image['shape'], strides=image['strides'], numel=image['numel'],
                storage_offset=image['storage_offset_elements'] * 2, storage_bytes=len(p['data']),
                version=image['version'], requires_grad=n[4], is_leaf=n[5] == 0,
                grad_fn='AsStridedBackward0' if name in self.parents else None,
                physical_hex=p['data'].hex(), logical_hex=image['logical_hex'],
                contiguous=self.math.contiguous(image['shape'], image['strides']), channels_last=False,
                dtype=self.math.NAMES[image['dtype']], element_width=2, is_view=bool(n[51]), base_is_none=n[83] == 0)
            self.math.compare_images({name: value}, {name: self.images[name]}, label + '-physical')
            if name in self.public:
                actual[name] = value
        for i, name in enumerate(queried):
            query, read = rows[2 * i:2 * i + 2]
            p = physical[name]
            image, n = p['image'], p['descriptor']
            rank = len(image['shape'])
            words = struct.unpack('<' + 'Q' * (len(query['payload']) // 8), query['payload'])
            expected = (1, image['dtype'], rank, image['numel'], image['storage_offset_elements'], image['storage_elements'], n[27], n[28], image['version'], n[4], n[51], n[83], n[13], n[14], *image['shape'], *image['strides'])
            need(words == expected and read['payload'].hex() == image['logical_hex'], 'whole public query/read matches physical Owner')
            result = self.tokens[name] if query['opcode'] in (147, 211) else 1
            need(query['value'] == read['value'] == result, 'exact public result identity')
        expected_images = {n: self.images[n] for n in self.public}
        self.math.compare_images(actual, expected_images, label + '-public')
        relations = {}
        for key, relation in self.math.relation_map(expected_images, self.spec['seed_alias']).items():
            left, right = key.split('--')
            relations[key] = dict(same_tensor=self.tokens[left] == self.tokens[right],
                same_storage=physical[left]['descriptor'][27] == physical[right]['descriptor'][27],
                left_version=actual[left]['version'], right_version=actual[right]['version'])
            need(relations[key] == relation, 'all original Tensor/Storage/Version relations')
        arena = self.observer.arena.inspect(memory, reclaimed=not owned)
        tables = self.observer.arena.live_tables(memory)
        holds = {p['descriptor'][13] for p in physical.values()} | {page['hold_token'] for page in arena['descriptor_pages']}
        if self.kind == 'chain':
            holds |= {physical[n]['descriptor'][34] for n in views}
        storage = {p['descriptor'][27] for p in physical.values()} | {memory.row(6, h)[2] for h in holds}
        expected = {'1': {self.tokens[n] for n in owned}, '2': storage,
            '3': {p['descriptor'][28] for p in physical.values()}, '4': set(), '5': set(), '6': holds, '7': set(), '8': set()}
        for kind, tokens in expected.items():
            need(set(tables[kind]) == tokens, (label, kind, 'all eight ownership tables'))
        self.events.append(dict(label=label, images=actual, leaf_grad_role=bound, owned_roles=sorted(owned), owner_sha256=B.sha(owner['bytes'])))

    def backward(self, label):
        command = (self.op, 1, 1, self.tokens[self.root], self.tokens['seed'], 1, 0, 0)
        self.call([command, (self.op, 1, 99, 0, 0, 0, 0, 0)], label + '-late-rollback', error=7)
        self.rollbacks += 1
        self.ack([command], label)
        if self.active is None:
            need('base' in self.public, 'first publication has a public leaf')
            self.active = 'grad0' if 'grad0' not in self.gradwords else 'grad1'
            self.gradwords[self.active] = self.contribution.copy()
            self.gradversions[self.active] = 1
        else:
            need(self.supported, 'nonfinite migration only asserts raw first gradient')
            self.gradwords[self.active] = [self.math.add(a, b, self.spec['base']['dtype']) for a, b in zip(self.gradwords[self.active], self.contribution)]
            self.gradversions[self.active] += 1
        self.images[self.active] = self.math.grad_snapshot(self.spec, self.gradwords[self.active], self.gradversions[self.active])
        if 'base' in self.public:
            row, = self.call([(self.op, 1, 2, self.tokens['base'], 0, 0, 0, 0)], label + '-publish')
            need(row['value'] and not row['payload'], 'actual public gradient')
            if self.active in self.tokens:
                need(row['value'] == self.tokens[self.active], 'same real gradient identity')
            else:
                need(row['value'] not in self.tokens.values(), 'new independent gradient')
                self.tokens[self.active] = row['value']
                self.public.append(self.active)
            again, = self.call([(self.op, 1, 2, self.tokens['base'], 0, 0, 0, 0)], label + '-republish', readonly=True)
            need(row == again, 'republishing is completely readonly')
        self.backwards += 1

    def clear(self, label):
        command = (self.op, 1, 3, self.tokens['base'], 0, 0, 0, 0)
        self.call([command, (self.op, 1, 99, 0, 0, 0, 0, 0)], label + '-late-rollback', error=7)
        self.rollbacks += 1
        self.ack([command], label)
        self.active = None
        row, = self.call([(self.op, 1, 2, self.tokens['base'], 0, 0, 0, 0)], label + '-absent', readonly=True)
        need(row['value'] == 0 and not row['payload'], 'clear removes only binding')
        self.clears += 1

    def release(self, name):
        need(name in self.public, ('release public role', name))
        if name.startswith('grad'):
            op, action = self.op, 6
        elif name == 'base' or name in self.parents:
            op, action = (221, 10) if self.kind == 'chain' else (211, 4)
        else:
            op, action = 147, 5
        self.ack([(op, 1, action, self.tokens[name], 0, 0, 0, 0)], 'release-' + name)
        self.public.remove(name)

    def plan(self):
        if self.kind == 'chain':
            plan = self.cases.plan(self.spec)
            if self.migrated:
                plan = [('backward' if action == 'refused-backward' else action, label) for action, label in plan]
            return plan
        plan = [('observe', 'before')]
        if self.supported:
            plan += [('backward', 'backward' + str(i)) for i in range(1, 4)]
            if self.spec['clear_grad']:
                plan += [('clear', 'cleared'), ('backward', 'backward4')]
        else:
            plan += [('backward' if self.migrated else 'refused-backward', 'successor-domain-check')]
        order = ['base', 'view'] if self.spec['release_order'] == 'base_then_view' else ['view', 'base']
        for name in order:
            plan.append(('release', name))
            if name == 'base' and self.supported and self.spec['private_leaf_backward']:
                plan.append(('backward', 'private-leaf-backward'))
        plan.append(('release', 'seed'))
        if self.supported and self.spec['clear_grad']:
            plan.append(('release', 'grad1'))
        if self.supported or self.migrated:
            plan.append(('release', 'grad0'))
        return plan

    def execute(self):
        self.setup()
        for label, command in (
            ('retain_graph_false', (self.op, 1, 1, self.tokens[self.root], self.tokens['seed'], 0, 0, 0)),
            ('reserved_word', (self.op, 1, 1, self.tokens[self.root], self.tokens['seed'], 1, 1, 0)),
            ('unknown_action', (self.op, 1, 99, self.tokens[self.root], 0, 0, 0, 0))):
            self.call([command], label, error=7)
        for i, (action, label) in enumerate(self.plan()):
            if action == 'backward':
                self.backward(label)
            elif action == 'clear':
                self.clear(label)
            elif action in ('release', 'release-if-present'):
                if action == 'release-if-present' and label not in self.public:
                    continue
                self.release(label)
            elif action == 'refused-backward':
                root = 'base' if self.spec['refusal'] == 'root_leaf' else self.root
                retain = int(self.spec['refusal'] != 'retain_graph_false')
                error = 7 if self.kind == 'chain' or self.spec['refusal'] == 'stale_view_version' else 2
                self.call([(self.op, 1, 1, self.tokens[root], self.tokens['seed'], retain, 0, 0)], label, error=error)
                row, = self.call([(self.op, 1, 2, self.tokens['base'], 0, 0, 0, 0)], 'refusal-no-binding', readonly=True)
                need(row['value'] == 0 and not row['payload'], 'rejected backward never binds grad')
            else:
                need(action == 'observe', 'known original schedule')
            self.audit(str(i) + '-' + action + '-' + label)
        need(not self.public and not self.live_sources() and self.binding() is None, 'complete final reclamation')
        expected_back = (5 if self.kind == 'chain' else 3 + int(self.spec['private_leaf_backward'])) + int(self.spec['clear_grad']) if self.supported else int(self.migrated)
        need(self.backwards == expected_back and self.clears == int(self.supported and self.spec['clear_grad']), 'exact unchanged finite schedule')
        self.session.finish()
        self.save()
        return dict(kind=self.kind, index=self.spec['index'], name=self.spec['name'],
            original_implementation_domain=self.spec['implementation_domain'], original_refusal=self.spec['refusal'],
            status='PASS_NATIVE_FROZEN_FINITE' if self.supported else 'PASS_NATIVE_EXPLICIT_NONFINITE_MIGRATION' if self.migrated else 'PASS_NATIVE_RETAINED_REFUSAL',
            backwards=self.backwards, rollbacks=self.rollbacks, rejected_frames=self.refusals, frames=self.session.frames,
            observations=len(self.events), full17_images=sum(len(e['images']) for e in self.events),
            final_eight_tables_reclaimed=True, original_expected_result_changed=False,
            migrated_previous_status=7 if self.migrated else None, migrated_successor_status=0 if self.migrated else None)

def main():
    global B
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--repository', type=Path, default=HERE.parents[1])
    parser.add_argument('--case', action='append', help='Diagnostic selection such as leaf:0 or chain:66; never a full284 pass.')
    args = parser.parse_args()
    need(__debug__, 'assertions enabled')
    repo, binary = args.repository.resolve(strict=True), args.binary.resolve(strict=True)
    branch = repo / 'tests/typed_backward_branching_v1'
    sys.path.insert(0, str(branch))
    B = load(branch / 'run.py', 'frozen_branching_transport')
    Runner = type('Runner', (FrozenCase, B.Case), {})
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    report = dict(schema='heptatorch.typed-backward-original-finite.successor-regression.v1', status='RUNNING',
        binary=B.identity(binary), actual_torch_executed=False, frozen_original_qualification_replayed=False,
        original_results_modified=False, full_pytorch_rewrite_complete=False, migrations=MIGRATIONS, cases=[])
    current = None
    started = time.monotonic()
    try:
        corpora, inventory = frozen(repo)
        wire, observer, deps = B.dependencies(repo)
        report['frozen_inputs'] = inventory
        report['dependencies'] = deps
        report['producer_files'] = {str(p): B.identity(p) for p in (HERE / 'run.py', HERE / 'frozen_inputs.json', branch / 'run.py', branch / 'scenarios.py')}
        for path, expected in report['producer_files'].items():
            target = out / 'producer' / ('branching' if Path(path).parent == branch else 'regression') / Path(path).name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(Path(path).read_bytes())
        for name in inventory:
            target = out / 'producer/frozen' / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((repo / 'tests' / name).read_bytes())
        known = {kind + ':' + str(s['index']) for kind, (_, _, rows) in corpora.items() for s in rows}
        need(not args.case or set(args.case) <= known, 'all diagnostic selections exist')
        for kind, (cases, model, rows) in corpora.items():
            for spec in rows:
                if args.case and kind + ':' + str(spec['index']) not in args.case:
                    continue
                directory = out / (kind + '-' + str(spec['index']).zfill(3) + '-' + spec['name'])
                current = Runner(spec, kind, cases, model, wire, observer, binary, directory)
                row = current.execute()
                report['cases'].append(row)
                current = None
                print(json.dumps(row, sort_keys=True), flush=True)
                B.dump(out / 'report.json', report)
        need(B.identity(binary) == report['binary'], 'native executable unchanged')
        for path, expected in report['producer_files'].items():
            need(B.identity(path) == expected, 'regression producer unchanged')
        for expected in deps.values():
            need(B.identity(expected['path']) == expected, 'transport/reader unchanged')
        _, final_inputs = frozen(repo)
        need(final_inputs == inventory, 'frozen inputs and mathematical models unchanged after execution')
        counts = {}
        for kind in ('leaf', 'chain'):
            rows = [r for r in report['cases'] if r['kind'] == kind]
            counts[kind] = dict(cases=len(rows), original_finite=sum(r['status'] == 'PASS_NATIVE_FROZEN_FINITE' for r in rows),
                retained_refusals=sum(r['status'] == 'PASS_NATIVE_RETAINED_REFUSAL' for r in rows),
                explicit_nonfinite_migrations=sum(r['status'] == 'PASS_NATIVE_EXPLICIT_NONFINITE_MIGRATION' for r in rows))
        if not args.case:
            need(counts == {'leaf': dict(cases=136, original_finite=120, retained_refusals=12, explicit_nonfinite_migrations=4),
                'chain': dict(cases=148, original_finite=132, retained_refusals=12, explicit_nonfinite_migrations=4)}, 'complete fixed284 population with explicit successor mapping')
        report.update(status='PASS_NATIVE_ORIGINAL_FINITE_SUCCESSOR_REGRESSION', complete284=not bool(args.case),
            counts=counts, cases_executed=len(report['cases']), backwards=sum(r['backwards'] for r in report['cases']),
            full17_images=sum(r['full17_images'] for r in report['cases']),
            transaction_rollbacks=sum(r['rollbacks'] for r in report['cases']),
            frames=sum(r['frames'] for r in report['cases']), final_reclaimed_cases=len(report['cases']))
    except BaseException as error:
        report.update(status='FAIL_NATIVE_ORIGINAL_FINITE_SUCCESSOR_REGRESSION', error_type=type(error).__name__,
            error=str(error), traceback=traceback.format_exc())
        if current is not None:
            current.abort()
        raise
    finally:
        report['elapsed_seconds'] = time.monotonic() - started
        B.dump(out / 'report.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'complete284', 'counts', 'backwards', 'transaction_rollbacks', 'frames')}), flush=True)

if __name__ == '__main__':
    main()
