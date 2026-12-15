#!/usr/bin/env python3
"""Native shared-leaf regressions with optional fresh actual Torch comparison."""
import argparse, gzip, hashlib, importlib.util, itertools, json, math, os, signal, struct, subprocess, sys, time, traceback
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenarios as S
PINS = {'wire/protocol.py': '7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9', 'wire/owner_client.py': 'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b', 'observer.py': '59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547', 'arena.py': '9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45'}
CHAIN_MAGIC = 5208766201260552753

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def identity(path):
    p = Path(path)
    raw = p.read_bytes()
    return dict(path=str(p.resolve()), bytes=len(raw), sha256=sha(raw))

def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')

def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def dependencies(repository):
    root = repository / 'tests/typed_view_vjp_common_v1/original'
    inventory = {name: identity(root / name) for name in PINS}
    for name, digest in PINS.items():
        S.need(inventory[name]['sha256'] == digest, (name, 'unchanged transport/reader'))
    observer = load_module(root / 'observer.py', 'branching_owner')
    observer.arena = load_module(root / 'arena.py', 'branching_arena')
    return (load_module(root / 'wire/protocol.py', 'branching_wire'), observer, inventory)

def geometry(desc):
    words = [desc['dtype'], len(desc['shape']), desc['offset'], len(desc['data']), *desc['shape'], *desc['strides']]
    return struct.pack('<' + 'Q' * len(words), *words)

def decode(memory, token, public, observer):
    row = memory.row(1, token)
    n = memory.node(row[6])
    rank = n[0]
    S.need(n[24] == token and n[25] == int(public) and (n[30] == n[38] == 1), 'descriptor/public binding')
    S.need(5 <= rank <= 64 and n[72] in (5, 6), 'rank/dtype')
    S.need(n[12] == observer.UNION_TAG and n[15:20] == (row[6], n[40], rank, 0, 0), 'rankN union')
    hold = memory.row(6, n[13])
    S.need(n[14] == 64 + 16 * rank and hold[3:] == (1, 4, row[6], n[40], n[14]), 'geometry hold')
    gr, raw = memory.storage(hold[2])
    g = struct.unpack('<' + 'Q' * (len(raw) // 8), raw)
    S.need(g[:8] == (observer.GEOMETRY_MAGIC, 1, rank, row[6], n[40], n[1], n[14], 0), 'geometry header')
    dims, step = (list(g[8:8 + rank]), list(g[8 + rank:]))
    storage, data = memory.storage(n[27])
    version = memory.row(3, n[28])
    S.need(math.prod(dims) == n[1] and n[29] % 2 == 0 and (row[2:5] == (n[27], n[28], n[29])), 'shape/offset/table binding')
    offset = n[29] // 2
    logical = bytearray()
    for coords in itertools.product(*(range(n) for n in dims)):
        at = 2 * (offset + sum((i * s for i, s in zip(coords, step))))
        S.need(0 <= at <= len(data) - 2, 'logical address')
        logical += data[at:at + 2]
    image = dict(dtype=n[72], shape=dims, strides=step, numel=n[1], storage_offset_elements=offset, storage_elements=len(data) // 2, version=version[2], requires_grad=n[4], is_view=n[51], has_base=n[83], logical_hex=logical.hex())
    return dict(node=row[6], descriptor=n, storage=storage, version=version, data=data, image=image)

class Case:

    def __init__(self, spec, wire, observer, binary, output):
        self.spec, self.wire, self.observer = (spec, wire, observer)
        self.output = output
        output.mkdir()
        self.session = wire.Session(binary, directory=output / 'transport')
        self.model = S.Model(spec)
        self.tokens, self.calls, self.events, self.owners = ({}, [], [], [])
        self.rollbacks = 0
        self.refusals = 0

    def retain_owner(self, label, owner):
        digest = sha(owner['bytes'])
        root = self.output / 'owners'
        root.mkdir(exist_ok=True)
        target = root / (digest + '.bin.gz')
        if not target.exists():
            target.write_bytes(gzip.compress(owner['bytes'], compresslevel=1, mtime=0))
        self.owners.append(dict(label=label, sha256=digest, bytes=owner['length'], pointer=owner['pointer'], file='owners/' + target.name))

    def call(self, commands, label, error=0, readonly=False):
        before = self.session.owner() if error or readonly else None
        packet = self.wire.packet(commands)
        response = self.session.exchange(packet)
        status, records = self.wire.parse(response)
        self.calls.append(dict(label=label, status=status, expected_status=error, request_sha256=sha(packet), response_sha256=sha(response)))
        S.need(status == error, (self.spec['name'], label, status, error))
        if error or readonly:
            after = self.session.owner()
            S.need(before['length'] == after['length'] and before['bytes'] == after['bytes'], (label, 'complete Owner unchanged'))
            if error:
                S.need(before == after and (not records), (label, 'exact rollback'))
                self.retain_owner(label + '-rollback', before)
                self.refusals += 1
        if not error:
            S.need(len(records) == len(commands) and [r['opcode'] for r in records] == [c[0] for c in commands], 'response census')
        return records

    def ack(self, commands, label):
        rows = self.call(commands, label)
        S.need(all((r['value'] == 1 and (not r['payload']) for r in rows)), (label, 'acknowledgement'))

    def construct(self, name, desc):
        raw, data = (geometry(desc), S.quarter_bytes(desc['data'], desc['dtype']))
        row, = self.call([(147, 1, 1, self.wire.Payload(raw), len(raw), self.wire.Payload(data), len(data), 0)], 'create-' + name)
        S.need(row['value'] and (not row['payload']) and (row['value'] not in self.tokens.values()), 'distinct input')
        self.tokens[name] = row['value']

    def setup(self):
        self.construct('base', self.spec['base'])
        for name, desc in self.spec['seeds'].items():
            self.construct(name, desc)
        row, = self.call([(202, 1, 1, self.tokens['base'], 0, 0, 0, 0)], 'enable-leaf')
        S.need(row['value'] == self.tokens['base'] and (not row['payload']), 'same real leaf')
        for name, desc in self.spec['views'].items():
            raw = geometry(desc)
            command = (221, 1, 7, self.tokens[desc['parent']], self.wire.Payload(raw), len(raw), 0, 0)
            if name == 'right':
                self.call([command, (221, 1, 99, 0, 0, 0, 0, 0)], 'sibling-create-late-refusal', error=7)
                self.rollbacks += 1
            row, = self.call([command], 'create-' + name)
            S.need(row['value'] and (not row['payload']) and (row['value'] not in self.tokens.values()), 'distinct graph child')
            self.tokens[name] = row['value']

    def audit(self, label):
        commands = []
        for name in self.model.public:
            opcode, query, read = (221, 4, 5) if name.startswith('grad') else (221, 8, 9) if name == 'base' or name in self.spec['views'] else (147, 2, 3)
            commands += [(opcode, 1, query, self.tokens[name], 0, 0, 0, 0), (opcode, 1, read, self.tokens[name], 0, 0, 0, 0)]
        rows = self.call(commands, label + '-read', readonly=True) if commands else []
        owner = self.session.owner()
        self.retain_owner(label, owner)
        memory = self.observer.Memory(owner['bytes'])
        owned, sources = (self.model.owned(), self.model.live_sources())
        physical = {name: decode(memory, self.tokens[name], name in self.model.public, self.observer) for name in owned}
        S.need(memory.live_tensor_count() == len(owned), (label, 'whole live Tensor census'))
        S.need(memory.geometry_holds() == {v['descriptor'][13]: v['node'] for v in physical.values()}, 'all exact geometry holds')
        views = sources - {'base'}
        for name, value in physical.items():
            n = value['descriptor']
            S.need(value['data'] == S.quarter_bytes(self.model.descriptors[name]['data'], self.spec['dtype']), (label, name, 'complete physical data'))
            strong = sum((v['descriptor'][27] == n[27] for v in physical.values()))
            versions = sum((v['descriptor'][28] == n[28] for v in physical.values()))
            S.need(value['storage'][5:8] == (strong, 1, 0) and value['version'][3] == versions, (name, 'Storage/Version references'))
            incoming = sum((self.spec['views'][child]['parent'] == name for child in views))
            if name == 'base':
                S.need(n[5] == 0 and n[11] == incoming and (n[75] == len(views)) and (n[26] == incoming + len(views)), 'leaf sibling edges and ViewInfo retains')
                bound = self.model.binding()
                S.need(n[45] == int(bound is not None) and n[48] == (physical[bound]['node'] if bound else 0), 'real gradient binding')
                S.need(n[49] == (physical[bound]['descriptor'][40] if bound else 0), 'gradient incarnation')
            elif name in views:
                parent = self.spec['views'][name]['parent']
                p, b = (physical[parent], physical['base'])
                S.need(n[5] == 44 and n[6] == p['node'] and (n[9] == n[51] == n[83] == 1), 'actual parent edge and ViewInfo')
                S.need(n[11] == 0 and n[26] == incoming and (n[80] == b['node']) and (n[81] == b['descriptor'][40]), 'sibling/private parent counts')
                S.need(n[27:29] == b['descriptor'][27:29] and n[82] == value['image']['version'], 'shared Storage and saved Version')
                depth, cursor = (0, name)
                while cursor != 'base':
                    depth += 1
                    cursor = self.spec['views'][cursor]['parent']
                hold = memory.row(6, n[34])
                storage, raw = memory.storage(hold[2])
                S.need(hold[3:] == (1, 0, 0, 0, 0) and storage[3] == 64 and (storage[5:8] == (1, 1, 0)), 'owned chain Hold')
                S.need(struct.unpack('<8Q', raw) == (CHAIN_MAGIC, 1, value['node'], n[40], p['node'], p['descriptor'][40], depth, b['node']), 'all chain metadata words')
            elif name.startswith('grad'):
                bound = int(name == self.model.binding())
                S.need(n[4] == n[5] == n[51] == n[83] == 0 and n[26] == n[50] == bound, 'gradient binding/lifetime')
                if 'base' in physical:
                    S.need(n[27] != physical['base']['descriptor'][27] and n[28] != physical['base']['descriptor'][28], 'independent gradient Storage/Version')
            else:
                S.need(n[4] == n[5] == n[26] == n[51] == n[83] == 0, 'unchanged independent seed')
        images = {}
        for i, name in enumerate(self.model.public):
            query, read = rows[2 * i:2 * i + 2]
            value, n = (physical[name]['image'], physical[name]['descriptor'])
            q = struct.unpack('<' + 'Q' * (len(query['payload']) // 8), query['payload'])
            rank = len(value['shape'])
            expected = (1, value['dtype'], rank, value['numel'], value['storage_offset_elements'], value['storage_elements'], n[27], n[28], value['version'], value['requires_grad'], value['is_view'], value['has_base'], n[13], n[14], *value['shape'], *value['strides'])
            S.need(q == expected and read['payload'].hex() == value['logical_hex'], (label, name, 'all public fields equal actual Owner'))
            result = self.tokens[name] if query['opcode'] == 147 else 1
            S.need(query['value'] == read['value'] == result, 'response handle/result')
            images[name] = value
        S.need(images == self.model.images(), (self.spec['name'], label, 'exact independent dyadic images', images, self.model.images()))
        arena = self.observer.arena.inspect(memory, reclaimed=not owned)
        tables = self.observer.arena.live_tables(memory)
        data = {v['descriptor'][27] for v in physical.values()}
        versions = {v['descriptor'][28] for v in physical.values()}
        geometry_holds = {v['descriptor'][13] for v in physical.values()}
        chain_holds = {physical[n]['descriptor'][34] for n in views}
        arena_holds = {p['hold_token'] for p in arena['descriptor_pages']}
        all_holds = geometry_holds | chain_holds | arena_holds
        all_storage = data | {memory.row(6, h)[2] for h in all_holds}
        expected = {'1': {self.tokens[n] for n in owned}, '2': all_storage, '3': versions, '4': set(), '5': set(), '6': all_holds, '7': set(), '8': set()}
        for kind, tokens in expected.items():
            S.need(set(tables[kind]) == tokens, (label, kind, 'complete eight-table ownership census'))
        self.events.append(dict(label=label, images=images, leaf_grad_role=self.model.binding()))

    def execute(self):
        self.setup()
        self.audit('initial')
        for index, action in enumerate(S.steps(self.spec)):
            kind, name, *rest = action
            label = f'{index:02d}-{kind}-{name}'
            handle = self.tokens[name]
            if kind in ('backward', 'reject_shape'):
                command = (221, 1, 1, handle, self.tokens[rest[0]], 1, 0, 0)
                if kind == 'reject_shape':
                    self.call([command], label, error=7)
                else:
                    self.call([command, (221, 1, 99, handle, 0, 0, 0, 0)], label + '-late-rollback', error=7)
                    self.rollbacks += 1
                    self.ack([command], label)
            elif kind == 'clear':
                command = (221, 1, 3, handle, 0, 0, 0, 0)
                self.call([command, (221, 1, 99, handle, 0, 0, 0, 0)], label + '-late-rollback', error=7)
                self.rollbacks += 1
                self.ack([command], label)
                row, = self.call([(221, 1, 2, handle, 0, 0, 0, 0)], 'cleared-grad-is-None', readonly=True)
                S.need(row['value'] == 0 and (not row['payload']), 'clear removes binding')
            elif kind == 'release':
                opcode, op = (221, 6) if name.startswith('grad') else (221, 10) if name == 'base' or name in self.spec['views'] else (147, 5)
                self.ack([(opcode, 1, op, handle, 0, 0, 0, 0)], label)
            self.model.apply(action)
            if kind == 'backward' and 'base' in self.model.public:
                row, = self.call([(221, 1, 2, self.tokens['base'], 0, 0, 0, 0)], label + '-publish-gradient')
                active = self.model.active
                S.need(row['value'] and (not row['payload']), 'actual public grad')
                if active in self.tokens:
                    S.need(self.tokens[active] == row['value'], 'same grad for both roots')
                else:
                    S.need(row['value'] not in self.tokens.values(), 'distinct clear/rebind gradient')
                    self.tokens[active] = row['value']
                again, = self.call([(221, 1, 2, self.tokens['base'], 0, 0, 0, 0)], label + '-republish', readonly=True)
                S.need(again == row, 'same published handle without another retain')
            self.audit(label)
        S.need(self.rollbacks == 9 and self.refusals == 10, 'whole rollback/control denominator')
        self.session.finish()
        self.save()
        return dict(name=self.spec['name'], status='PASS_NATIVE_BRANCHING_CASE', events=self.events, frames=self.session.frames, rollbacks=self.rollbacks, shape_refusals=1, final_non_arena_tables_empty=True)

    def save(self):
        dump(self.output / 'calls.json', self.calls)
        dump(self.output / 'owners.json', self.owners)
        dump(self.output / 'events.json', self.events)

    def abort(self):
        self.save()
        try:
            self.session.finish()
        except BaseException:
            if self.session.poll() is None:
                os.kill(self.session.pid, signal.SIGTERM)
                os.waitpid(self.session.pid, 0)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--repository', type=Path, default=HERE.parents[1])
    p.add_argument('--torch-python', type=Path)
    p.add_argument('--require-torch', action='store_true')
    p.add_argument('--case', action='append', dest='selected')
    a = p.parse_args()
    S.need(__debug__, 'assertions enabled')
    if a.require_torch and a.torch_python is None:
        p.error('--require-torch requires --torch-python')
    binary, repo = (a.binary.resolve(strict=True), a.repository.resolve(strict=True))
    out = a.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    report = dict(schema='heptatorch.typed-backward-branching.regression.v1', status='RUNNING', binary=identity(binary), cases=[], actual_torch_executed=False, original148_replayed=False, complete_pytorch_contract=False)
    start = time.monotonic()
    current = None
    try:
        wire, observer, inputs = dependencies(repo)
        report['dependencies'] = inputs
        report['producer_files'] = {name: identity(HERE / name) for name in ('run.py', 'reference.py', 'scenarios.py')}
        reference = None
        (out / 'producer').mkdir()
        for name in report['producer_files']:
            (out / 'producer' / name).write_bytes((HERE / name).read_bytes())
        if a.torch_python:
            env = dict(os.environ, ATEN_CPU_CAPABILITY='avx2', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')
            torch_python = a.torch_python.expanduser().absolute()
            S.need(torch_python.is_file(), 'actual Torch interpreter exists')
            command = [str(torch_python), '-I', '-B', str(HERE / 'reference.py'), '--output', str(out / 'reference.json')]
            result = subprocess.run(command, capture_output=True, env=env, timeout=300)
            (out / 'reference.stdout').write_bytes(result.stdout)
            (out / 'reference.stderr').write_bytes(result.stderr)
            report['reference_process'] = dict(argv=command, exit_code=result.returncode, stdout_sha256=sha(result.stdout), stderr_sha256=sha(result.stderr))
            S.need(result.returncode == 0, 'actual Torch reference failed; no model fallback')
            reference = json.loads((out / 'reference.json').read_bytes())
            S.need(reference['status'] == 'PASS_ACTUAL_TORCH_REFERENCE' and reference['actual_torch_executed'] and (reference['cases'] == 12), 'whole actual reference')
            report.update(actual_torch_executed=True, torch_version=reference['torch_version'], reference=identity(out / 'reference.json'))
        specs = S.specs()
        if a.selected:
            S.need(set(a.selected) <= {s['name'] for s in specs}, 'selected cases exist')
            specs = [s for s in specs if s['name'] in a.selected]
        for spec in specs:
            current = Case(spec, wire, observer, binary, out / spec['name'])
            row = current.execute()
            if reference is not None:
                expected, = [r for r in reference['observations'] if r['name'] == spec['name']]
                S.need(row['events'] == expected['events'], (spec['name'], 'actual Torch/native images and bindings agree'))
                row['actual_torch_differential_passed'] = True
            report['cases'].append(row)
            current = None
            print(json.dumps(dict(name=row['name'], status=row['status'], frames=row['frames'])), flush=True)
            dump(out / 'report.json', report)
        S.need(identity(binary) == report['binary'], 'native executable unchanged')
        for name, expected in report['producer_files'].items():
            S.need(identity(HERE / name) == expected and sha((out / 'producer' / name).read_bytes()) == expected['sha256'], (name, 'complete producer unchanged'))
        for name, expected in inputs.items():
            S.need(identity(expected['path']) == expected, (name, 'dependency unchanged'))
        report.update(status='PASS_TORCH_AND_NATIVE_BRANCHING_REGRESSION' if reference is not None else 'PASS_NATIVE_EXACT_BRANCHING_REGRESSION', case_count=len(specs), complete12=len(specs) == 12, backward_calls=7 * len(specs), transaction_rollbacks=9 * len(specs), final_reclaimed_cases=len(specs), torch_differential_passed=reference is not None, all_source_seed_values_and_versions_unchanged=True)
    except BaseException as error:
        report.update(status='FAIL_BRANCHING_REGRESSION', error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        if current is not None:
            current.abort()
        raise
    finally:
        report['elapsed_seconds'] = time.monotonic() - start
        dump(out / 'report.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'case_count', 'complete12', 'actual_torch_executed', 'backward_calls', 'transaction_rollbacks')}))
if __name__ == '__main__':
    main()
