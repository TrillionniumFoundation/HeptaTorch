"""Complete saved-frame replay and analytic bit contracts, without Torch or native execution.

The unchanged public encoder, response parser, Tensor metadata decoder and
native-only capture worker reconstruct every request and observation from the
fixed fixture. Saved replies supply the transport. This is not a replacement
for the unavailable original Torch report.
"""
import argparse
import collections
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import stat
import struct
import sys

FIXTURE = 'da95dec60db1d5d7dd45c5f7eaac933ed04dcafee37880031bb443ede21bc135'
POLICY = 'b96d4bb47b68cca98d8c86ba6bdd597ac8d9e1a36e0e01c0afcdd7428f46ac24'
WORKER = '89a4e07e185ee44a990aa865f1f50290e636eb7e9588d70574e5a462eba4206f'
IMAGE = dict(bytes=13983744, sha256='4de6e917abca1e8b339dd472034342b2e2d6c18e12ebad04943dea745430057c')
SOURCE = dict(bytes=12060288, sha256='cd465e1cf3eae5680eb112a898e30770c3140a56d5edffb10f52f6698cb95764')
ATTRS = ('st_dev', 'st_ino', 'st_size', 'st_mode', 'st_nlink', 'st_mtime_ns', 'st_ctime_ns')
WIDTH = {'float32':4, 'float64':8, 'bool':1, 'int64':8, 'complex64':8, 'complex128':16}

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def physical(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink(), str(path)
    return {k:getattr(s,k) for k in ATTRS}

class Reader:
    def __init__(self):
        self.inputs = {}
    def read(self, path, wanted=None):
        path = Path(path).resolve(strict=True)
        before = physical(path)
        raw = path.read_bytes()
        assert before == physical(path), str(path)
        identity = pin(raw)
        if wanted is not None:
            assert identity == wanted, (str(path), identity, wanted)
        record = dict(**identity, physical=before)
        assert str(path) not in self.inputs or self.inputs[str(path)] == record
        self.inputs[str(path)] = record
        return raw
    def json(self, path, wanted=None):
        return json.loads(self.read(path, wanted))
    def finish(self):
        for name, record in self.inputs.items():
            path = Path(name)
            assert physical(path) == record['physical'], name
            assert pin(path.read_bytes()) == {k:record[k] for k in ('bytes','sha256')}, name

def app_commands(request):
    assert len(request) >= 48 and request[:8] == b'HTOWNR01'
    assert struct.unpack_from('<Q', request, 8)[0] == len(request) - 16
    body = request[16:]
    magic, count, extent, version = struct.unpack_from('<8s3Q', body)
    assert extent == len(body) and 32 + 64*count <= extent <= 1 << 20
    assert magic in (b'HTORCH03', b'HTOPT066', b'HTINSP01', b'HTSTOR01')
    assert version == (magic != b'HTORCH03')
    if version:
        assert count == 1
    return [struct.unpack_from('<8Q', body, 32 + 64*i) for i in range(count)]

class Transcript:
    def __init__(self, reader, folder, native):
        self.terminal_raw = reader.read(folder / 'transport.json')
        self.terminal = tr = json.loads(self.terminal_raw)
        assert tr['exit_code'] == 0 and tr['process_stopped'] and tr['clean_eof']
        assert tr['cleanup_errors'] == [] and tr['error'] is None
        assert tr['automatic_request_retry'] is False
        assert tr['binary_before'] == tr['binary_after'] == IMAGE
        for filename, key in [('stderr.bin','stderr'), ('stdout-after-responses.bin','stdout_after_responses')]:
            assert reader.read(folder / filename, tr[key]) == b''
        events = reader.read(folder / 'frames.jsonl', tr['frames.jsonl'])
        requests = reader.read(folder / 'requests.frames.bin', tr['requests.frames.bin'])
        responses = reader.read(folder / 'responses.frames.bin', tr['responses.frames.bin'])
        assert events.endswith(b'\n')
        events = [json.loads(line) for line in events.splitlines()]
        assert len(events) == tr['attempted_frames'] == tr['completed_frames']
        qi = ri = 0
        self.frames = []
        for ordinal, event in enumerate(events, 1):
            assert event['frame'] == ordinal and 'transport_error' not in event
            qn, rn = event['request']['bytes'], event['response']['bytes']
            assert qn >= 48 and rn >= 48
            q, r = requests[qi:qi+qn], responses[ri:ri+rn]
            qi += qn; ri += rn
            assert pin(q) == event['request'] and pin(r) == event['response']
            commands = app_commands(q)
            assert r[:8] == b'HTOWNS01' and struct.unpack_from('<Q', r, 8)[0] == rn - 16
            assert rn - 16 <= 1 << 20
            magic, version, count, status = struct.unpack_from('<8s3Q', r, 16)
            assert magic == b'HTORSP03' and version == 3 and status == event['status']
            if status:
                assert count == 0 and rn == 48
                try:
                    native._parse_response(r[16:])
                except native.NativeError as error:
                    assert error.status == status
                else:
                    raise AssertionError('refusal did not raise the original NativeError')
            else:
                rows = native._parse_response(r[16:])
                assert tuple(row.opcode for row in rows) == tuple(c[0] for c in commands)
            self.frames.append(dict(event=event, request=q, response=r, commands=commands))
        assert qi == len(requests) and ri == len(responses)

def stride(shape):
    steps = []; current = 1
    for extent in reversed(shape):
        steps.append(current); current *= max(extent, 1)
    return list(reversed(steps))

def expected_input(case):
    """Fixture address transforms; the only product has exact small integral lanes."""
    dtype = case.get('source_dtype', case['dtype'])
    raw = bytes.fromhex(case['raw_hex'])
    width = WIDTH[dtype]
    shape = list(case['shape']); steps = stride(shape); offset = 0
    assert len(raw) == math.prod(shape)*width
    for transform in case.get('transforms', []):
        op, args = transform['op'], transform['args']
        if op == 'transpose':
            left, right = args
            shape[left], shape[right] = shape[right], shape[left]
            steps[left], steps[right] = steps[right], steps[left]
        elif op == 'permute':
            assert sorted(args) == list(range(len(shape)))
            shape = [shape[i] for i in args]; steps = [steps[i] for i in args]
        elif op == 'as_strided':
            shape, steps, offset = list(args[0]), list(args[1]), args[2]
        else:
            raise AssertionError(op)
    parts = []
    for coordinates in itertools.product(*(range(n) for n in shape)):
        index = offset + sum(i*s for i,s in zip(coordinates, steps, strict=True))
        assert 0 <= index < len(raw)//width
        parts.append(raw[index*width:(index+1)*width])
    if 'complex_product' in case:
        assert case['complex_product'] == [1, -2] and dtype in ('float32','float64')
        fmt = 'f' if dtype == 'float32' else 'd'
        transformed = []
        for part in parts:
            value = struct.unpack('<'+fmt, part)[0]
            assert math.isfinite(value) and value.is_integer() and abs(value) < 1 << 20
            # All products/additions are exactly representable in both widths;
            # keeping both zero terms also preserves the specified signed-zero result.
            real = value*1.0 - 0.0*(-2.0)
            imag = value*(-2.0) + 0.0*1.0
            transformed.append(struct.pack('<'+fmt+fmt, real, imag))
        parts = transformed
    return shape, b''.join(parts)

def conjugate(raw, dtype):
    width = WIDTH[dtype]; lane = width//2
    assert dtype in ('complex64','complex128') and len(raw) % width == 0
    data = bytearray(raw)
    for offset in range(0, len(data), width):
        data[offset + lane*2 - 1] ^= 0x80
    return bytes(data)

def stable(observation):
    return {key:value for key,value in observation.items() if key != 'wire_frames'}

def analytic_case(case, row):
    shape, raw = expected_input(case)
    before = row['input_before']
    assert before['shape'] == shape and before['dtype'] == case['dtype']
    assert before['numel'] == math.prod(shape) and before['raw_hex'] == raw.hex()
    assert before['requires_grad'] == case.get('requires_grad', False)
    assert stable(before) == stable(row['input_after'])
    assert row['double_raw_identity'] and row['second_output']['raw_hex'] == raw.hex()
    output, second = row['output'], row['second_output']
    if case['category'] == 'complex':
        assert output['raw_hex'] == conjugate(raw, case['dtype']).hex()
        assert stable(output) == stable(row['after_input_release'])
        for result in (output, second):
            for key in ('shape','strides','dtype','numel','requires_grad','is_leaf'):
                assert result[key] == before[key], (case['id'], key)
            assert result['storage_offset_bytes'] == 0
        stores = [before['storage_id'], output['storage_id'], second['storage_id']]
        assert all(stores) and len(set(stores)) == 3
        assert not any(row[key] for key in ('same_object','same_storage','second_same_object','second_same_storage','second_same_input_storage'))
    else:
        assert case['category'] == 'identity'
        assert stable(before) == stable(output) == stable(second)
        assert all(row[key] for key in ('same_object','same_storage','second_same_object','second_same_storage','second_same_input_storage'))
    assert row['post_probe'] == dict(value_hex='00004040', audit=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--capture', type=Path, required=True)
    ap.add_argument('--inputs', type=Path, required=True)
    ap.add_argument('--worker', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    reader = Reader()
    reader.read(Path(__file__))
    fixture_raw = reader.read(a.inputs / 'fixture.json', dict(bytes=63731, sha256=FIXTURE))
    policy_raw = reader.read(a.inputs / 'policy.json', dict(bytes=1324, sha256=POLICY))
    fixture = json.loads(fixture_raw)
    assert len(fixture['cases']) == 64 and len(fixture['native_controls']) == 16
    pins = reader.json(a.inputs / 'binding-pins.json', dict(bytes=1400, sha256='98d8a64c0ae94d2f3e0fed6910c4e00631975ff9db569a434dd1d1aa1c42c0d1'))
    assert len(pins) == 11
    bindings = a.inputs / 'bindings/python'
    assert {p.name for p in (bindings / 'heptatorch').glob('*.py')} == set(pins)
    for name, wanted in sorted(pins.items()):
        reader.read(bindings / 'heptatorch' / name, wanted)
    worker_raw = reader.read(a.worker, dict(bytes=16627, sha256=WORKER))
    profile_raw = reader.read(a.inputs / 'profile.json')
    profile = json.loads(profile_raw)
    reader.read(a.inputs / 'native/heptatorch', IMAGE)
    reader.read(a.inputs / 'native/runtime.hepta', SOURCE)
    assert {k:profile['image'][k] for k in IMAGE} == IMAGE
    assert {k:profile['source'][k] for k in SOURCE} == SOURCE
    assert profile['bindings'] == pins
    sys.path.insert(0, str(bindings))
    import heptatorch as ht
    import heptatorch._native as native
    import heptatorch._tensor as tensor
    spec = importlib.util.spec_from_file_location('frozen_conj_worker_for_saved_replay', a.worker)
    worker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(worker)
    report = reader.json(a.capture / 'report.json')
    request = reader.json(a.capture / 'request.json')
    before_inputs = reader.json(a.capture / 'inputs-before.json')
    assert reader.json(a.capture / 'inputs-after.json') == before_inputs
    captured_identities = collections.Counter((row['bytes'], row['sha256']) for row in before_inputs)
    actual_identities = [pin(worker_raw), pin(fixture_raw), pin(policy_raw), pin(profile_raw), IMAGE, SOURCE, *pins.values()]
    assert len(before_inputs) == len({row['path'] for row in before_inputs}) == 17
    assert captured_identities == collections.Counter((row['bytes'], row['sha256']) for row in actual_identities)
    assert report['backend'] == request['backend'] == 'native' and report['oracle'] is None
    assert report['profile'] == request['profile'] == profile
    assert report['fixture_sha256'] == FIXTURE and report['policy_sha256'] == POLICY
    assert report['cases'] == report['cases_passed'] == 64
    assert report['controls'] == report['controls_passed'] == 16
    assert report['status'] == 'PASS' and report['failures'] == [] and report['inputs_stable']
    assert all(report[key] is False for key in ('source33_qualified','original35_qualified','default_changed'))
    for name, rows in [('cases', report['observations']), ('native_controls', report['native_controls'])]:
        assert [row['id'] for row in rows] == [case['id'] for case in fixture[name]]
    context = {}
    transcripts = []
    class ReplaySession(native.NativeSession):
        def __init__(self, binary, *, timeout=120, expected_sha256=None, trace_directory=None):
            assert expected_sha256 == IMAGE['sha256'] and str(binary) == profile['image']['path']
            self._trace = Path(trace_directory)
            assert self._trace.parent.name == context['id']
            self._trace.mkdir(parents=True, exist_ok=False)
            self.saved = Transcript(reader, a.capture / context['id'] / 'transport', native)
            transcripts.append(self.saved)
            self._attempted = self._completed = 0
            self._closed = False
            self.cleanup_errors = []
        def exchange(self, body, *, expected_opcodes=None):
            assert not self._closed and self._attempted < len(self.saved.frames)
            saved = self.saved.frames[self._attempted]
            self._attempted += 1
            rebuilt = b'HTOWNR01' + struct.pack('<Q', len(body)) + bytes(body)
            assert rebuilt == saved['request'], (context['id'], self._attempted, 'complete encoded request differs')
            try:
                rows = native._parse_response(saved['response'][16:])
            except native.NativeError as error:
                assert error.status == saved['event']['status']
                self._completed += 1
                raise
            assert saved['event']['status'] == 0
            if expected_opcodes is not None:
                assert tuple(row.opcode for row in rows) == tuple(native._word(n) for n in expected_opcodes)
            self._completed += 1
            return rows
        def close(self):
            if self._closed:
                return
            assert self._attempted == self._completed == len(self.saved.frames)
            self._closed = True
            # This file is an exact copied historical terminal used for replay,
            # not a claim that its old PID ran again.
            (self._trace / 'transport.json').write_bytes(self.saved.terminal_raw)
        def _abort(self):
            self._closed = True
            raise AssertionError('saved transcript replay aborted')
    native.NativeSession = ReplaySession
    tensor.NativeSession = ReplaySession
    results = []
    exact_fields = 0
    for case, saved in zip(fixture['cases'] + fixture['native_controls'], report['observations'] + report['native_controls'], strict=True):
        context['id'] = case['id']
        original = reader.json(a.capture / case['id'] / 'case.json')
        assert original == saved and original['status'] == 'PASS'
        out = a.output / 'case-replay' / case['id']; out.mkdir(parents=True)
        if 'category' in case:
            reconstructed = worker.run_case(case, 'native', ht, out, profile)
        else:
            reconstructed = worker.run_control(case, ht, out, profile)
        assert reconstructed == original, (case['id'], 'complete saved case differs from frozen-code replay')
        if 'category' in case:
            analytic_case(case, original)
        else:
            shape, raw = expected_input(case)
            assert original['input_before']['shape'] == shape
            assert original['input_before']['raw_hex'] == raw.hex()
            assert original['expected_status'] == original['observed_status'] == case['expected_status']
            assert original['post_probe'] == dict(value_hex='00004040', audit=True)
        for value in original.values():
            if isinstance(value, dict) and 'raw_hex' in value:
                exact_fields += len(value)
        results.append(dict(id=case['id'], complete_request_and_observation_replay=True,
                            frames=len(transcripts[-1].frames)))
    statuses = collections.Counter(frame['event']['status'] for tr in transcripts for frame in tr.frames)
    opcodes = collections.Counter(c[0] for tr in transcripts for frame in tr.frames for c in frame['commands'])
    assert len(transcripts) == 80 and sum(statuses.values()) == 1964
    assert statuses == {0:1950, 1:2, 5:2, 7:10}
    reader.finish()
    answer = dict(schema='heptatorch.conj.fresh80.saved-replay.v2', status='PASS_NATIVE_TRANSCRIPT_AND_ANALYTIC_CONTRACT',
        cases=64, controls=16, sessions=80, frames=sum(statuses.values()), frame_status_counts=dict(statuses),
        request_opcode_counts=dict(opcodes), complete_case_results_equal=80, complete_observation_fields=exact_fields,
        fixture_input_raw_checks=80, direct_case_input_bytes=52, exact_complex_sign_bit_checks=44,
        complex_three_storage_checks=44, unchanged_identity_cases=20, clean_terminal_required=True,
        old_torch_full_report_available=False, torch_comparison_qualified=False, new_torch_capture=False,
        new_native_execution=False, copied_terminal_pids_are_historical=True,
        source33_qualified=False, original35_qualified=False, default_changed=False,
        scope='The frozen native fixture, encoder, parser, full transcripts, bit rules and lifetime assertions replay exactly. Original Torch report text remains unavailable.',
        results=results, input_count=len(reader.inputs), inputs_physically_unchanged=True,
        all_17_captured_input_contents_present=True, exact_11_binding_pins_locked=True)
    (a.output / 'complete-inputs.json').write_bytes(enc(reader.inputs))
    (a.output / 'report.json').write_bytes(enc(answer))
    print(json.dumps({k:v for k,v in answer.items() if k != 'results'}, sort_keys=True))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
