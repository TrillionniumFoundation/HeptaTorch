"""Recompute the length-callback successor from every recorded wire frame."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import sys

IMAGE = {'bytes': 14041088, 'sha256': 'a3694c00ff6b36d35fd0878da80bc23ab436df922db04a381689753f68eabae2'}

def pin(raw): return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--root', type=Path, required=True); ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--bindings', type=Path, required=True)
    ap.add_argument('--binding-profile', type=Path, required=True)
    a = ap.parse_args(); root = a.root.resolve(); a.output.mkdir(parents=True, exist_ok=False)
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    primitive = load('module_dict_record_primitives', root / 'source/record_primitives.py')
    assert pin((root / 'source/record_primitives.py').read_bytes()) == json.loads(
        (root / 'review/record-primitives-derivation.json').read_bytes())['output']
    sys.addaudithook(primitive.deny_execution)
    profile = json.loads((root / 'plans/native-profile-v2.json').read_bytes()); assert profile['image'] == IMAGE
    bindings = root / 'candidate-v2/bindings/python/heptatorch'
    assert {p.name: pin(p.read_bytes()) for p in bindings.glob('*.py')} == profile['bindings']
    active_profile = json.loads(a.binding_profile.read_bytes())
    assert active_profile['schema'] == 'heptatorch.module-dict.current-client.v1'
    bindings = a.bindings.resolve()
    assert {p.name: pin(p.read_bytes()) for p in bindings.glob('*.py')} == active_profile['bindings']
    def active_identity(path):
        assert path.is_file() and not path.is_symlink()
        st = path.stat()
        return {**pin(path.read_bytes()), 'physical_decimal': [str(getattr(st, key)) for key in
                ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')]}
    active_before = {p.name: active_identity(p) for p in bindings.glob('*.py')}
    groups = []
    for version, filename, frames, returned in ((3, 'probe_v2.py', 474, 8),):
        actual = root / ('native-v' + str(version))
        original = json.loads((actual / 'report.json').read_bytes())
        plan = json.loads((root / 'plans/frozen-plan-v2.json').read_bytes())
        assert original['inputs_before'] == original['inputs_after'] and original['profile'] == profile
        assert pin((root / 'source' / filename).read_bytes()) == plan['probe']
        ht = primitive.package(bindings); native = sys.modules['heptatorch._native']; tensor = sys.modules['heptatorch._tensor']
        sessions = []
        class Replay(native.NativeSession):
            def __init__(self, binary, *, expected_sha256, trace_directory, **kwargs):
                assert expected_sha256 == IMAGE['sha256'] and not kwargs
                self.directory = Path(trace_directory); self.directory.relative_to(actual)
                self.original = primitive.complete_trace(self.directory, native, IMAGE)
                self.events = (self.directory / 'frames.jsonl').open()
                self.requests = (self.directory / 'requests.frames.bin').open('rb')
                self.responses = (self.directory / 'responses.frames.bin').open('rb')
                self._closed, self.count = False, 0; sessions.append(self)
            def exchange(self, body, *, expected_opcodes=None):
                assert not self._closed and isinstance(body, (bytes, bytearray, memoryview))
                assert len(body) <= native.MAX_BODY_BYTES
                event = json.loads(next(self.events)); self.count += 1; assert event['frame'] == self.count
                request = self.requests.read(event['request']['bytes']); response = self.responses.read(event['response']['bytes'])
                assert pin(request) == event['request'] and pin(response) == event['response']
                assert request == b'HTOWNR01' + struct.pack('<Q', len(body)) + bytes(body)
                try: rows = native._parse_response(response[16:])
                except native.NativeError as error:
                    assert error.status == event['status']; raise
                assert event['status'] == 0
                if expected_opcodes is not None:
                    assert tuple(row.opcode for row in rows) == tuple(map(native._word, expected_opcodes))
                return rows
            def close(self):
                assert not self._closed and self.count == self.original['completed_frames']
                assert not self.events.read(1) and not self.requests.read(1) and not self.responses.read(1)
                self.events.close(); self.requests.close(); self.responses.close(); self._closed = True
            def __exit__(self, kind, error, tb):
                self.close(); return False
        tensor.NativeSession = Replay
        probe = load('recorded_module_dict_probe_' + str(version), root / 'source' / filename)
        assert probe.api_cases() == plan['api_cases']
        assert [list(x) for x in probe.TENSOR_CASES] == plan['tensor_cases']
        api = probe.observe_api(ht.nn, plan['api_cases']); assert api == original['api_observations']
        assert api == json.loads((actual / 'api-observations.json').read_bytes())
        rows = []
        for dtype, case in probe.TENSOR_CASES:
            case_id = dtype + '__' + case; folder = actual / case_id
            with ht.TensorSession(Path('/recorded-native-not-executed'), expected_sha256=IMAGE['sha256'],
                                  trace_directory=folder / 'trace') as session:
                row = {'id': case_id}
                try: row.update(status='RETURNED', observation=probe.observe_tensor_case(ht, session, dtype, case))
                except Exception as error:
                    row.update(status='RAISED', exception_type=type(error).__name__, message=str(error))
                row['audit_before_session_close'] = session.audit()
            row = probe.canonical(row)
            assert row == json.loads((folder / 'observation.json').read_bytes()), case_id
            rows.append(row)
        assert rows == original['tensor_observations']
        assert probe.acyclic_controls(ht.nn) == original['acyclic_registration_controls']
        assert len(sessions) == original['sessions'] == 8
        assert sum(s.count for s in sessions) == original['frames'] == frames
        assert all(s.closed for s in sessions)
        assert sum(row['status'] == 'RETURNED' for row in rows) == original['tensor_returned'] == returned
        groups.append({'version': version, 'api_cases': len(api), 'sessions': len(sessions),
                       'frames': frames, 'tensor_returned': returned,
                       'failures': [row['id'] for row in rows if row['status'] != 'RETURNED'],
                       'all_request_and_response_bytes_consumed': True})
    report = {'status': 'PASS_COMPLETE_NATIVE_RECORD_REPLAY', 'groups': groups,
              'sessions': 8, 'frames': 474, 'native_executed': False, 'Torch_executed': False,
              'original_two_attribute_errors_preserved': False}
    assert active_before == {p.name: active_identity(p) for p in bindings.glob('*.py')}
    report['current_client_bindings'] = active_profile['bindings']
    report['current_client_inputs_physically_unchanged'] = True
    with (a.output / 'current-client-inputs.json').open('xb') as stream:
        stream.write((json.dumps(active_before, sort_keys=True, indent=2) + '\n').encode())
        stream.flush(); os.fsync(stream.fileno())
    with (a.output / 'report.json').open('xb') as f:
        f.write((json.dumps(report, sort_keys=True, indent=2) + '\n').encode()); f.flush(); os.fsync(f.fileno())
    print(json.dumps(report))

if __name__ == '__main__':
    main()
