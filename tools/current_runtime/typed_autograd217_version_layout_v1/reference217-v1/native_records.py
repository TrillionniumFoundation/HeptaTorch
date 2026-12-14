"""Pure read/replay of all original217 frames, complete Owners and gate predicates.

No original gate main or real Session is called. An explicit ReplaySession is
passed into the original CapturedRun and checked through its EventSession.
"""
from pathlib import Path, PurePosixPath
import gzip
import json
import struct
import types

from reader_support import Inputs, module, need, sha

SOURCE = 'c068b18d6ac8c921d5b596874ce5d4e85b27cee13084cb6b2655931f76e6ba26'
ELF = '97fa28c104a41353418fc58435fcba5f630fc156853e0863568caf54889c1349'
GATE = '0dd1aa6efa5abd1902e7b5f673be8e15e91880f7a35aac29955ae71a2ae1420b'
CASES = [(5, 'base-first'), (5, 'view-first'), (6, 'base-first'), (6, 'view-first')]


def frames(raw, magic):
    out = []
    at = 0
    while at < len(raw):
        need(at + 16 <= len(raw), 'whole frame header')
        found, count = struct.unpack_from('<8sQ', raw, at)
        need(found == magic and at + 16 + count <= len(raw), 'complete framed body')
        out.append(raw[at + 16:at + 16 + count])
        at += 16 + count
    need(at == len(raw), 'whole stream EOF')
    return out


class ReplaySession:
    """Serve exactly the recorded event order; cannot launch a native child."""
    def __init__(self, events, owners, requests, responses, transport):
        self.events = events
        self.owners = owners
        self.requests = requests
        self.responses = responses
        self.transport = transport
        self.position = 0
        self.frames = 0
        self.exit_code = transport['exit_code']
        self.finished = False

    def event(self, kind):
        need(not self.finished and self.position < len(self.events), 'complete next recorded event')
        result = self.events[self.position]
        need(result['kind'] == kind, 'exact owner/exchange event order')
        self.position += 1
        return result

    def owner(self):
        row = self.event('owner')
        need(row['frame'] == self.frames and row['live'] == 1,
             'actual complete Owner at this frame')
        raw = self.owners[row['sha256']]
        need(len(raw) == row['length'], 'entire original Owner extent')
        return dict(pointer=row['pointer'], length=row['length'], bytes=raw, live=row['live'])

    def exchange(self, request):
        row = self.event('exchange')
        need(self.frames < len(self.requests) and request == self.requests[self.frames],
             'complete unchanged serialized original request')
        response = self.responses[self.frames]
        self.frames += 1
        need(row['frame'] == self.frames and row['request_bytes'] == len(request)
             and row['response_bytes'] == len(response) and row['request_sha256'] == sha(request)
             and row['response_sha256'] == sha(response), 'exact original exchange bytes')
        return response

    def finish(self):
        need(self.position == len(self.events) and self.frames == len(self.requests) == len(self.responses)
             and self.frames == self.transport['frames'] and self.exit_code == 0,
             'complete original events/streams and actual child terminal')
        self.finished = True


def relative_file(root, name):
    part = PurePosixPath(name)
    need(not part.is_absolute() and '..' not in part.parts and str(part) == name,
         'ordinary declared evidence path')
    path = root.joinpath(*part.parts)
    need(path.resolve(strict=True).is_relative_to(root.resolve(strict=True)), 'bounded evidence path')
    return path


def read_all(native_root, gate_path, build_root, inputs):
    native_root = Path(native_root).resolve(strict=True)
    gate_path = Path(gate_path).resolve(strict=True)
    build_root = Path(build_root).resolve(strict=True)
    binary = build_root / 'heptatorch'
    build = inputs.json(build_root / 'build.json')
    source = inputs.read(build_root / 'runtime.hepta')
    elf = inputs.read(binary)
    need(build['status'] == 'PASS_NATIVE_BUILD_ONLY' and build['functions'] == 2044
         and build['source_sha256'] == sha(source) == SOURCE
         and build['native_sha256'] == sha(elf) == ELF and len(elf) == 7860224
         and not build['objects_reused'] and build['all_inputs_unchanged'],
         'own complete2044 candidate and actual new ELF')
    gate = module(gate_path, 'autograd217_frozen_gate_readonly', GATE, inputs)
    complete = inputs.json(native_root / 'report.json')
    need(complete['schema'] == 'heptatorch.typed-autograd217.local-native.v1'
         and complete['status'] == 'PASS_FINITE_NATIVE' and complete['source_sha256'] == SOURCE
         and complete['native_sha256'] == ELF and not complete['Torch_executed']
         and not complete['general_DAG_qualified'], 'exact finite native report')
    source_files = {str(p.relative_to(gate_path.parent)) for p in gate_path.parent.rglob('*')
                    if p.is_file() and p.suffix in ('.py', '.json') and '__pycache__' not in p.parts}
    need(source_files == set(complete['source_inputs']), 'whole executed gate/support source set')
    for name, expected in complete['source_inputs'].items():
        inputs.read(relative_file(gate_path.parent, name), expected)
    native, arena, audit, wire, observer = gate.framework()
    need([(c['dtype'], c['order']) for c in complete['cases']] == CASES, 'complete native case order')
    wanted = {native_root / 'report.json'}
    counts = dict(children=0, frames=0, owners=0, owner_unique=0, snapshots=0,
                  complete_gate_replays=0, rollback_bytes=0, readonly_bytes=0)
    for dtype, order in CASES:
        folder = native_root / (str(dtype) + '-' + order)
        def read(name):
            path = relative_file(folder, name)
            wanted.add(path)
            return inputs.read(path)
        case = json.loads(read('case-report.json'))
        observation = json.loads(read('observations.json'))
        objects = json.loads(read('owner-objects.json'))
        events = json.loads(read('events.json'))
        transport = json.loads(read('transport/transport.json'))
        need(case == next(c for c in complete['cases'] if (c['dtype'], c['order']) == (dtype, order))
             and case['status'] == 'PASS' and case['child_exit'] == transport['exit_code'] == 0
             and transport['executable_sha256'] == ELF and transport['responses_before_stdin_eof'],
             'whole actual native child and complete successful case')
        requests = frames(read('transport/requests.frames.bin'), b'HTOWNR01')
        responses = frames(read('transport/responses.frames.bin'), b'HTOWNS01')
        need(len(requests) == len(responses) == len(observation['frames']) == transport['frames']
             == case['frames'] == len(transport['rows']), 'full actual child frame census')
        for index, (request, response, row, tr) in enumerate(zip(requests, responses,
                observation['frames'], transport['rows']), 1):
            status, records = wire.parse(response)
            need(row['frame'] == tr['frame'] == index and row['request_sha256'] == sha(request)
                 and row['response_sha256'] == sha(response)
                 and status == row['observed_status'] == row['expected_status']
                 and tr['pid'] == transport['pid'] and tr['stdin_open']
                 and tr['response_bytes'] == len(response), 'all original status/transport fields')
        owners = {}
        for digest, row in objects.items():
            need(row['file'] == 'owners/' + digest + '.bin.gz', 'complete content-addressed Owner name')
            compressed = read(row['file'])
            raw = gzip.decompress(compressed)
            need(len(compressed) == row['compressed_bytes'] and sha(compressed) == row['compressed_sha256']
                 and len(raw) == row['bytes'] and sha(raw) == digest == row['sha256'],
                 'whole original compressed and decompressed Owner')
            owners[digest] = raw
        need(len(observation['owners']) == case['owners']
             and [dict(row, kind='owner') for row in observation['owners']]
                 == [row for row in events if row['kind'] == 'owner'], 'every original Owner event')
        replay = ReplaySession(events, owners, requests, responses, transport)
        constructed = []
        def captured(w, o, executable, directory):
            need(w is wire and o is observer and Path(executable) == binary and Path(directory) == folder,
                 'exact original gate constructor arguments')
            result = native.CapturedRun(w, o, executable, directory, session=replay, persist=False)
            need(result.session.session is replay, 'original EventSession wraps this exact ReplaySession')
            constructed.append(result)
            return result
        proxy = types.SimpleNamespace(CapturedRun=captured, geometry=native.geometry)
        check = gate.Check(proxy, arena, audit, wire, observer, binary, folder, dtype, order)
        reproduced = check.execute()
        need(len(constructed) == 1 and replay.finished and reproduced == case,
             'every original numerical/Owner/error/lifetime predicate and entire case result replayed')
        run = constructed[0]
        need(run.frames == observation['frames'] and run.owners == observation['owners']
             and run.events == events and run.structural == observation['structural']
             and run.rollback_bytes == observation['rollback_bytes']
             and run.readonly_bytes == observation['readonly_bytes'], 'whole original logical capture reproduced')
        need(set(run.owner_objects) == set(objects), 'complete original Owner digest set')
        for digest, row in run.owner_objects.items():
            # Compression metadata has already been verified against the whole
            # original compressed object. A new zlib encoding is not original evidence.
            need({k: row[k] for k in ('file', 'bytes', 'sha256')} ==
                 {k: objects[digest][k] for k in ('file', 'bytes', 'sha256')}, 'same whole raw Owner identity')
        for snapshot in case['snapshots']:
            memory = observer.Memory(owners[snapshot['owner_sha256']])
            physical = {name: gate.layout(memory, item['node']) for name, item in snapshot['roles'].items()}
            need(physical == snapshot['roles'] and audit(memory,
                {name: item['token'] for name, item in physical.items()}, physical) == snapshot['audit'],
                'every full physical snapshot and eight-table audit independently decoded')
        counts['children'] += 1
        counts['complete_gate_replays'] += 1
        counts['frames'] += len(requests)
        counts['owners'] += len(observation['owners'])
        counts['owner_unique'] += len(objects)
        counts['snapshots'] += len(case['snapshots'])
        counts['rollback_bytes'] += run.rollback_bytes
        counts['readonly_bytes'] += run.readonly_bytes
    actual = {p.resolve() for p in native_root.rglob('*') if p.is_file()}
    need(actual == {p.resolve() for p in wanted}, 'entire original native evidence file population')
    need(counts['children'] == counts['complete_gate_replays'] == 4 and counts['frames'] == 118
         and counts['owners'] == 384 and counts['owner_unique'] == 94 and counts['snapshots'] == 106,
         'all original finite native denominators retained')
    return complete, dict(counts=counts, native_files=len(wanted), source_sha256=SOURCE, native_sha256=ELF,
        full_record_replay=True, fresh_Torch_comparison=False, native_executed=False, Torch_executed=False)
