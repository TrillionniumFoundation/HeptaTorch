"""Independent complete original100 wire/Owner replay, joined to observed Torch rows."""
import collections
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import stat
import struct

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def identity(path):
    path = Path(path).absolute()
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink(), 'whole ordinary original file')
    digest = hashlib.sha256()
    count = 0
    with path.open('rb') as stream:
        while block := stream.read(1 << 20):
            count += len(block)
            digest.update(block)
    b = path.lstat()
    fields = lambda s: [s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns]
    need(fields(a) == fields(b) and count == b.st_size, 'complete input stable to EOF')
    return dict(path=str(path), bytes=count, sha256=digest.hexdigest(), mode=stat.S_IMODE(b.st_mode),
                identity=fields(b), nlink=b.st_nlink)

class Inputs:
    def __init__(self):
        self.rows = {}
    def read(self, path, expected=None):
        path = Path(path).absolute()
        row = identity(path)
        if isinstance(expected, str):
            need(row['sha256'] == expected, 'explicit full input digest')
        elif expected is not None:
            need({k: row[k] for k in ('bytes', 'sha256')} == {k: expected[k] for k in ('bytes', 'sha256')},
                 'complete explicitly fixed input bytes')
        raw = path.read_bytes()
        need(pin(raw) == {k: row[k] for k in ('bytes', 'sha256')} and identity(path) == row,
             'complete materialized input remains unchanged')
        need(str(path) not in self.rows or self.rows[str(path)] == row, 'same original input identity')
        self.rows[str(path)] = row
        return raw
    def unchanged(self):
        for path, row in self.rows.items():
            need(identity(path) == row, 'all complete replay inputs unchanged')

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(Path(result.__file__).resolve(strict=True) == Path(path).resolve(strict=True), 'real module source path')
    return result

def admit_codec(directory, manifest_sha, inputs):
    directory = Path(directory).resolve(strict=True)
    raw = inputs.read(directory / 'source-manifest.json', manifest_sha)
    manifest = json.loads(raw)
    paths = list(directory.rglob('*'))
    need(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in paths), 'ordinary complete codec tree')
    need({p.relative_to(directory).as_posix() for p in paths if p.is_file()}
         == set(manifest['files']) | {'source-manifest.json'}, 'all and only complete codec38 sources')
    for name, expected in manifest['files'].items():
        data = inputs.read(directory / name, expected)
        need(hashlib.sha1(('blob ' + str(len(data)) + '\0').encode() + data).hexdigest() == expected['blob'],
             'whole immutable codec Git source')
    proof = json.loads(inputs.read(directory / 'owner-derivation.json'))
    basis = inputs.read(directory / 'basis-complete-chain-owner.py', proof['original'])
    source = basis.decode()
    for edit in proof['edits']:
        need(source.count(edit['before']) == edit['count'] and edit['after'] not in source,
             'entire original counted Owner specialization')
        source = source.replace(edit['before'], edit['after'])
    need(pin(source.encode()) == proof['derived'], 'whole exact typed/clone-base decoder')
    inverse = source
    for edit in reversed(proof['edits']):
        need(inverse.count(edit['after']) == edit['count'], 'whole Owner inverse count')
        inverse = inverse.replace(edit['after'], edit['before'])
    need(inverse.encode() == basis, 'all original21147 Owner predicates recovered')
    whole_population = lambda s: s.split('    def population(', 1)[1].split('    def snapshot(', 1)[0]
    whole84 = lambda s: s.split('        expected = [0] * 84', 1)[1].split('        return dict(', 1)[0]
    need(whole_population(source) == whole_population(basis.decode()) and whole84(source) == whole84(basis.decode()),
         'complete Storage/Version/Hold/edge census and all84 descriptor equations unchanged')
    codec = module(directory / 'typed_observer.py', 'complete_original100_owner_codec')
    wire = module(directory / 'protocol.py', 'complete_original100_wire_reader')
    need(pin(inputs.read(directory / 'protocol.py'))['sha256'] == '7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9',
         'entire original packet/response codec')
    return codec, wire, dict(manifest=pin(raw), original_owner=pin(basis), derived_owner=proof['derived'],
                            previous_qualification_transferred=False)

def envelopes(raw, magic):
    rows = []
    at = 0
    while at < len(raw):
        need(at + 16 <= len(raw), 'complete transport envelope header')
        tag, size = struct.unpack_from('<8sQ', raw, at)
        need(tag == magic and 32 <= size <= 1 << 20 and at + 16 + size <= len(raw), 'whole exact frame envelope')
        rows.append(raw[at + 16:at + 16 + size])
        at += 16 + size
    need(at == len(raw), 'complete original transport EOF')
    return rows

def geometry(case, shape, strides, storage):
    return struct.pack('<' + 'Q' * (4 + 2 * case['rank']), case['dtype'], case['rank'], 0, storage, *shape, *strides)

def dense(shape):
    answer = []
    size = 1
    for axis in reversed(shape):
        answer.append(size)
        size *= max(axis, 1)
    return list(reversed(answer))

class Comparisons:
    def __init__(self, case, blobs):
        self.case, self.blobs = case, blobs
        self.tensor_identities = {}
        self.storage_identities = {}
        self.snapshots = 0
        self.differences = []
    def check(self, path, native, actual):
        if native != actual:
            self.differences.append(dict(path=path, native=native, actual_Torch=actual))
    def tensor(self, native, actual, path):
        self.snapshots += 1
        expected = dict(dtype={5: 'torch.float16', 6: 'torch.bfloat16'}[native['dtype']], device='cpu',
            element_size=native['width'], shape=native['shape'], strides=native['strides'],
            numel=native['numel'], storage_offset=native['offset'], storage_bytes=native['storage_bytes'],
            version=native['version'], requires_grad=native['requires_grad'],
            is_leaf=not native['requires_grad'] or not (native['is_view'] or native['is_clone']),
            is_view=native['is_view'], retains_grad=native['retains_grad'],
            history_present=native['is_view'] or native['is_clone'],
            grad_is_none=native['bound_gradient_node'] == 0)
        for key, value in expected.items():
            self.check(path + '.' + key, value, actual[key])
        self.check(path + '.logical_hex', native['logical_hex'], self.blobs[actual['logical']['sha256']].hex())
        self.check(path + '.physical_hex', native['physical_hex'], self.blobs[actual['storage']['sha256']].hex())
        identity_pair = (native['node'], native['incarnation'])
        actual_id = actual['tensor_identity']
        if actual_id in self.tensor_identities:
            self.check(path + '.same_observed_tensor_identity', identity_pair, self.tensor_identities[actual_id])
        else:
            for other, previous in self.tensor_identities.items():
                self.check(path + '.distinct_observed_tensor_identity:' + other, identity_pair != previous, True)
            self.tensor_identities[actual_id] = identity_pair
        storage_id = actual['storage_identity']
        if storage_id in self.storage_identities:
            self.check(path + '.same_observed_storage_identity', native['storage'], self.storage_identities[storage_id])
        else:
            for other, previous in self.storage_identities.items():
                self.check(path + '.distinct_observed_storage_identity:' + other, native['storage'] != previous, True)
            self.storage_identities[storage_id] = native['storage']
        base_id = actual['base_tensor_identity']
        if base_id is None:
            self.check(path + '.base_incarnation', (native['base_node'], native['base_incarnation']), (0, 0))
        else:
            need(base_id in self.tensor_identities, 'actual view base was fully observed before its view')
            self.check(path + '.base_incarnation', (native['base_node'], native['base_incarnation']), self.tensor_identities[base_id])

def replay_case(root, case, actual, blobs, codec, wire, inputs, expected_result, initial_owner):
    directory = root / case['case_id']
    result = json.loads(inputs.read(directory / 'result.json'))
    recipe = json.loads(inputs.read(directory / 'independent-recipe.json'))
    frames = json.loads(inputs.read(directory / 'frames.json'))
    owners = json.loads(inputs.read(directory / 'owners.json'))
    transport = json.loads(inputs.read(directory / 'transport/transport.json'))
    need(result['result'] == expected_result and result['error'] is None and result['actual_exit_code'] == 0
         and recipe == expected_result['case'] and expected_result['status'] == 'PASS_ACTUAL_NATIVE_EXACT_INTEGER_CHAIN',
         'whole original native result, independent recipe input and child terminal agree')
    need(all(recipe[key] == case[key] for key in ('dtype', 'rank', 'chain', 'kind'))
         and recipe['shapes'] == [case['leaf_shape']] + [s['output_shape'] for s in case['steps']]
         and expected_result['graph_release_order'] == case['graph_release_order'],
         'entire original literal input population and release order')
    for edge, step in zip(recipe['edges'], case['steps']):
        need(all(edge[key] == step[key] for key in ('operation', 'input_shape', 'output_shape')), 'every literal native edge')
        if step['operation'] == 'V':
            need(edge['strides'] == step['strides'], 'no requested original view geometry changed')
    requests = envelopes(inputs.read(directory / 'transport/requests.frames.bin'), b'HTOWNR01')
    responses = envelopes(inputs.read(directory / 'transport/responses.frames.bin'), b'HTOWNS01')
    need(len(requests) == len(responses) == len(frames) == result['frames'] == transport['frames']
         and len(owners) == len(frames) + 1 == result['owner_snapshots']
         and len(transport['rows']) == len(frames)
         and transport['pid'] == result['actual_pid'] and transport['exit_code'] == 0
         and transport['responses_before_stdin_eof'] is True,
         'all original wire frames, Owner endpoints, actual PID and complete process terminal')
    expected_owner_names = {row['sha256'] + '.bin.gz' for row in owners}
    paths = list((directory / 'owners').iterdir())
    need(all(p.is_file() and not p.is_symlink() for p in paths)
         and {p.name for p in paths} == expected_owner_names, 'all and only complete original Owner gzip files')
    complete_paths = {p.relative_to(directory).as_posix() for p in directory.rglob('*') if p.is_file()}
    need(complete_paths == {'result.json', 'independent-recipe.json', 'frames.json', 'owners.json',
            'transport/requests.frames.bin', 'transport/responses.frames.bin', 'transport/transport.json'}
            | {'owners/' + n for n in expected_owner_names}, 'all original numerical case files consumed')
    raw_owners = {}
    for name in sorted(expected_owner_names):
        compressed = inputs.read(directory / 'owners' / name)
        raw = gzip.decompress(compressed)
        need(hashlib.sha256(raw).hexdigest() == name[:-7], 'all complete uncompressed Owner bytes')
        raw_owners[name[:-7]] = raw
    comparisons = Comparisons(case, blobs)
    nodes, held, groups = [], [], []
    public_nodes = set()
    public_held = set()
    seed = None
    frame_index = 0
    owner_bytes = 0
    tensor_decodes = 0
    final_descriptor_count = 0
    row_census = []
    initial_proof = None
    def read_owner(index, expected_label, expected_frame):
        nonlocal owner_bytes
        row = owners[index]
        need(row['label'] == expected_label and row['frame'] == expected_frame
             and row['pid'] == result['actual_pid'] and row['length'] == row['bytes']
             and row['live'] == 1 and row['pointer'] > 0, 'exact actual Owner source endpoint')
        raw = raw_owners[row['sha256']]
        need(pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}, 'whole Owner endpoint digest and extent')
        owner_bytes += len(raw)
        return codec.Memory(raw), raw
    def census(memory):
        nonlocal tensor_decodes
        surviving = list(range(max(public_nodes) + 1)) if public_nodes else []
        owned = [nodes[i] for i in surviving] + ([seed] if seed is not None else []) + sorted(public_held)
        owned = list(dict.fromkeys(owned))
        public = [nodes[i] for i in sorted(public_nodes)] + ([seed] if seed is not None else []) + sorted(public_held)
        tensors = memory.population(owned, public, include_gradients=True)
        tensor_decodes += len(tensors)
        return tensors
    def call(label, commands, transition=None):
        nonlocal frame_index, initial_proof
        i = frame_index
        frame_index += 1
        need(i < len(frames), 'all expected normal commands have original frames')
        row = frames[i]
        need(row['label'] == label and row['status'] == 0 and row['request'] == pin(requests[i])
             and row['response'] == pin(responses[i]) and requests[i] == wire.packet(commands),
             'every complete original request equals independently reconstructed literal commands')
        status, replies = wire.parse(responses[i])
        need(status == 0 and [r['opcode'] for r in replies] == [c[0] for c in commands]
             and [dict(opcode=r['opcode'], value=r['value'], payload_hex=r['payload'].hex()) for r in replies] == row['replies'],
             'complete original response bytes independently parsed and fully joined to frame record')
        need(transport['rows'][i] == dict(frame=i+1, pid=result['actual_pid'], response_bytes=len(responses[i]), stdin_open=True),
             'original actual transport observation for every frame')
        if transition:
            transition(replies)
        memory, raw = read_owner(i, label, i+1)
        if i == 0:
            need(label == 'initialize' and commands == [] and not nodes and not public_nodes
                 and seed is None and not held and not public_held,
                 'the exact zero-Tensor admission is restricted to the single first empty request')
            initial_proof = initial_owner.validate(memory, raw)
            tensors = {}
        else:
            tensors = census(memory)
        row_census.append(dict(label=label, frame=i+1, tensor_rows=len(tensors), complete_owner=pin(raw)))
        return replies, memory, tensors
    def compare_group(tensors, native_tokens, actual_tensors, label):
        need(len(native_tokens) == len(actual_tensors), 'entire corresponding Tensor endpoint population')
        for i, (token, value) in enumerate(zip(native_tokens, actual_tensors)):
            need(token in tensors, 'actual native Tensor endpoint is part of the complete live Owner population')
            comparisons.tensor(tensors[token], value, label + '.' + str(i))
    def create(shape, logical, label, transition):
        raw = bytes.fromhex(logical)
        g = geometry(case, shape, dense(shape), len(raw)//2)
        return call(label, [(147, 1, 1, wire.Payload(g), len(g), wire.Payload(raw), len(raw), 0)], transition)
    def add_node(replies):
        token = replies[0]['value']
        need(token > 0 and token not in nodes and replies[0]['payload'] == b'', 'fresh complete public graph handle')
        public_nodes.add(len(nodes)); nodes.append(token)
    call('initialize', [])
    create(case['leaf_shape'], case['leaf_literal_hex'], 'leaf', add_node)
    _, _, tensors = call('requires-grad', [(202, 1, 1, nodes[0])])
    compare_group(tensors, nodes, actual['forward'][0]['nodes'], 'forward.leaf')
    for edge, step in enumerate(case['steps']):
        if step['operation'] == 'C':
            call('clone-%d' % edge, [(60020, 1, 1, nodes[-1])], add_node)
        else:
            g = bytes.fromhex(step['native_wire_geometry_hex'])
            need(g == geometry(case, step['output_shape'], step['strides'], step['native_requested_storage_elements']),
                 'whole original view request bytes and independent structured literal')
            call('view-%d' % edge, [(211, 1, 1, nodes[-1], wire.Payload(g), len(g))], add_node)
        call('retain-%d' % edge, [(60025, 1, 8, nodes[-1])])
        replies, _, tensors = call('retains-%d' % edge, [(60025, 1, 9, nodes[-1])])
        need(replies[0]['value'] == 1 and replies[0]['payload'] == b'', 'actual retained nonleaf permission')
        compare_group(tensors, nodes, actual['forward'][edge+1]['nodes'], 'forward.step%d' % edge)
    def add_seed(replies):
        nonlocal seed
        seed = replies[0]['value']
        need(seed > 0 and seed not in nodes and replies[0]['payload'] == b'', 'independent actual seed handle')
    _, _, tensors = create(case['seed_shape'], case['seed_literal_hex'], 'seed', add_seed)
    compare_group(tensors, [seed], [actual['seed']], 'seed')
    n = len(nodes)
    def inspect(token, label, actual_gradient):
        replies, memory, tensors = call(label, [(147, 1, 2, token), (147, 1, 3, token)])
        value = tensors[token]
        words = list(struct.unpack('<' + 'Q' * (len(replies[0]['payload'])//8), replies[0]['payload']))
        need(len(words) == 14 + 2*case['rank'] and words[1] == case['dtype'] and words[2] == case['rank']
             and words[3] == value['numel'] and words[14:14+case['rank']] == value['shape']
             and words[14+case['rank']:] == value['strides']
             and replies[1]['payload'].hex() == value['logical_hex'],
             'entire reported public gradient shape/strides and logical bytes match complete independently decoded Owner')
        comparisons.check(label + '.public_logical_hex', replies[1]['payload'].hex(), blobs[actual_gradient['logical']['sha256']].hex())
        return memory, tensors, dict(token=token, shape=value['shape'], logical_hex=replies[1]['payload'].hex(), query_words=words)
    for cycle in range(2):
        command = (217, 1, 1, nodes[-1], seed) if case['chain'][-1] == 'V' else (60025, 1, 2, nodes[-1], seed, 1)
        replies, _, _ = call('backward-%d' % cycle, [command])
        need(replies[0]['value'] == 1 and replies[0]['payload'] == b'', 'actual completed backward command')
        group, observations = [], []
        for i, node in enumerate(nodes):
            family = 60020 if i == 0 else 60025
            def hold(replies):
                token = replies[0]['value']
                need(token and token not in nodes and token != seed and replies[0]['payload'] == b'', 'complete public held gradient')
                if cycle:
                    need(token != groups[0][i], 'new binding cannot reuse a still-held old gradient')
                group.append(token); held.append(token); public_held.add(token)
            _, memory, tensors = call('gradient-%d-%d' % (cycle, i), [(family, 1, 3, node)], hold)
            need(tensors[node]['bound_gradient_node'] == tensors[group[-1]]['node']
                 and tensors[node]['bound_gradient_incarnation'] == tensors[group[-1]]['incarnation'],
                 'actual public getter binds the complete current gradient incarnation')
            memory, tensors, observed = inspect(group[-1], 'gradient-values-%d-%d' % (cycle, i), actual['cycles'][cycle]['gradients'][i])
            observations.append(observed)
        groups.append(group)
        need(observations == expected_result['gradients'][cycle], 'all original native gradient result bytes joined')
        compare_group(tensors, nodes, actual['cycles'][cycle]['nodes'], 'cycle%d.nodes' % cycle)
        compare_group(tensors, group, actual['cycles'][cycle]['gradients'], 'cycle%d.gradients' % cycle)
        compare_group(tensors, held, actual['cycles'][cycle]['held_all'], 'cycle%d.held' % cycle)
        if cycle == 0:
            for i, node in enumerate(nodes):
                family = 60020 if i == 0 else 60025
                replies, _, _ = call('clear-%d' % i, [(family, 1, 4, node)])
                need(replies[0]['value'] == 1 and replies[0]['payload'] == b'', 'ordinary exact clear response')
                replies, _, tensors = call('cleared-get-%d' % i, [(family, 1, 3, node)])
                need(replies[0]['value'] == 0 and replies[0]['payload'] == b'', 'clear removes the public binding')
                compare_group(tensors, [node], [actual['clears'][i]['node']], 'clear%d.node' % i)
                compare_group(tensors, held, actual['clears'][i]['held_all'], 'clear%d.held' % i)
            for i, token in enumerate(held):
                inspect(token, 'held-after-clear-%d' % i, actual['cycles'][0]['gradients'][i])
        else:
            compare_group(tensors, held, actual['held_final'], 'held_final')
    for j, token in enumerate(held):
        inspect(token, 'held-final-%d' % j, actual['held_final'][j])
        call('drop-held-%d' % j, [(147, 1, 5, token)], lambda replies, token=token: public_held.remove(token))
    for i in case['graph_release_order']:
        command = (60025, 1, 7, nodes[i]) if i and case['chain'][i-1] == 'C' else (211, 1, 4, nodes[i])
        call('drop-graph-%d' % i, [command], lambda replies, i=i: public_nodes.remove(i))
    def drop_seed(replies):
        nonlocal seed
        seed = None
    call('drop-seed', [(147, 1, 5, seed)], drop_seed)
    memory, raw = read_owner(len(frames), 'complete-reclaimed-state', len(frames))
    need(census(memory) == {}, 'complete final Tensor/gradient/Storage/Version/Hold/graph population released')
    final_descriptor_count = memory.q(8) - 1
    need(pin(raw) == expected_result['reclaimed']['complete_owner']
         and final_descriptor_count == expected_result['reclaimed']['descriptors_scanned'], 'whole original final reclaim endpoint joined')
    need(frame_index == len(frames) and comparisons.snapshots == actual['tensor_snapshots'],
         'all original frames and every actual Tensor snapshot consumed')
    return dict(index=case['index'], case_id=case['case_id'],
        status='PASS_COMPLETE_NATIVE_AND_REAL_TORCH_JOIN' if not comparisons.differences else 'FAIL_COMPLETE_NATIVE_AND_REAL_TORCH_JOIN',
        complete_frames=len(frames), complete_owner_endpoints=len(owners), complete_observed_owner_bytes=owner_bytes,
        complete_tensor_decodes=tensor_decodes, actual_Torch_tensor_snapshots=comparisons.snapshots,
        original_view_requests=sum(s['operation']=='V' for s in case['steps']), differences=comparisons.differences,
        actual_native_pid=result['actual_pid'], actual_native_exit_code=0,
        complete_initial_owner_admission=initial_proof,
        final_live_tensor_rows=0, final_descriptor_count=final_descriptor_count,
        complete_original_owner_population_and84word_equations_checked=True,
        exact_all_literal_request_bytes_checked=True, complete_all_original_case_files_read=True,
        native_numerical_oracle_executed=False, actual_Torch_rerun=False,
        Python_wrapper_liveness_not_equaled_to_native_Owner_lifetime=True,
        descriptor_pages_retained_not_full_heap_unmapped=True, owner_census=row_census)
