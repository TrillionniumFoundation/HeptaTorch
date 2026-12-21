"""Replay all three ordinary depth-two captures without starting a process.

Every request is reconstructed by the actual capture source and unchanged
Tensor client. Every complete response is checked by the existing public
parser. The failed observer and baseline numerical refusals stay explicit.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import sys


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def identity(path):
    s = path.lstat()
    return {**pin(path.read_bytes()), 'physical': [s.st_dev, s.st_ino, s.st_mode, s.st_nlink,
                                                 s.st_size, s.st_mtime_ns, s.st_ctime_ns]}


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def save(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with path.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    root = a.root.resolve()
    bindings = root / 'baseline-inputs/candidate/bindings/python/heptatorch'
    primitive_path = root / 'module-reader-root-v1/source/record_primitives.py'
    assert pin(primitive_path.read_bytes()) == {'bytes': 10098, 'sha256': 'b94e2bbadc498f1e0a9e54da0f1f51772ee116a131fc8d0ec7d185433c6dd079'}
    primitive = load('depth2_complete_record_primitives', primitive_path)
    sys.addaudithook(primitive.deny_execution)
    ht = primitive.package(bindings)
    native = sys.modules['heptatorch._native']
    tensor = sys.modules['heptatorch._tensor']
    fixture_path = root / 'frozen-tests-v1/cases.json'
    fixture = json.loads(fixture_path.read_bytes())
    assert pin(fixture_path.read_bytes())['sha256'] == '8ab683d81a89c5a15d12d735cf6a10dee8050ec98e2330d9c581a46d5ba3daa5'
    populations = [
        ('baseline-actual-v1', 'run_cases.py', 'f250d0cc5bdf55a67452643a730963d83f289ea2c039adc33883f2c321f283f5', 0, 452),
        ('baseline-actual-v2', 'run_cases_v2.py', '943f678bd7c057fa201db3464da837ad367c6688b3f3c195d3f2e42b4affb947', 4, 568),
        ('candidate-actual-v1', 'run_cases_v2.py', '943f678bd7c057fa201db3464da837ad367c6688b3f3c195d3f2e42b4affb947', 44, 2918),
    ]
    input_files = {fixture_path, primitive_path, Path(__file__).resolve(), *bindings.glob('*.py')}
    for folder, script, _, _, _ in populations:
        input_files.add(root / 'source' / script)
        input_files.update(path for path in (root / folder).rglob('*') if path.is_file())
    before = {str(path): identity(path) for path in sorted(input_files)}
    sessions, totals = [], []
    image, actual = None, None

    class Replay(native.NativeSession):
        def __init__(self, binary, *, expected_sha256, trace_directory, **kwargs):
            assert not kwargs and expected_sha256 == image['sha256']
            self.directory = Path(trace_directory)
            self.directory.relative_to(actual)
            self.original = primitive.complete_trace(self.directory, native, image)
            self.events = (self.directory / 'frames.jsonl').open()
            self.requests = (self.directory / 'requests.frames.bin').open('rb')
            self.responses = (self.directory / 'responses.frames.bin').open('rb')
            self._closed, self.count, self._attempted, self._completed = False, 0, 0, 0
            sessions.append(self)

        def exchange(self, body, *, expected_opcodes=None):
            assert not self._closed and isinstance(body, (bytes, bytearray, memoryview))
            assert len(body) <= native.MAX_BODY_BYTES
            event = json.loads(next(self.events))
            self.count += 1
            self._attempted += 1
            assert event['frame'] == self.count
            request = self.requests.read(event['request']['bytes'])
            response = self.responses.read(event['response']['bytes'])
            assert pin(request) == event['request'] and pin(response) == event['response']
            assert request == b'HTOWNR01' + struct.pack('<Q', len(body)) + bytes(body), (self.directory, self.count)
            self._completed += 1
            try:
                rows = native._parse_response(response[16:])
            except native.NativeError as error:
                assert error.status == event['status']
                raise
            assert event['status'] == 0
            if expected_opcodes is not None:
                assert tuple(row.opcode for row in rows) == tuple(map(native._word, expected_opcodes))
            return rows

        def close(self):
            assert not self._closed and self.count == self.original['completed_frames']
            assert not self.events.read(1) and not self.requests.read(1) and not self.responses.read(1)
            self.events.close(); self.requests.close(); self.responses.close()
            self._closed = True

        def __exit__(self, kind, error, tb):
            self.close()
            return False

    tensor.NativeSession = Replay
    for folder, script, script_sha, expected_passed, expected_frames in populations:
        actual = root / folder
        capture_path = root / 'source' / script
        assert pin(capture_path.read_bytes())['sha256'] == script_sha
        capture = load('depth2_capture_' + folder.replace('-', '_'), capture_path)
        old = json.loads((actual / 'report.json').read_bytes())
        profile = old['profile']
        image = {key: profile['image'][key] for key in ('bytes', 'sha256')}
        for module in bindings.glob('*.py'):
            assert pin(module.read_bytes()) == profile['modules'][module.name]
        original_before = json.loads((actual / 'inputs-before.json').read_bytes())
        assert original_before == json.loads((actual / 'inputs-after.json').read_bytes())
        bound_capture = [row for path, row in original_before.items() if path.endswith('/source/' + script)]
        assert len(bound_capture) == 1 and bound_capture[0]['sha256'] == script_sha
        previous_session_count = len(sessions)
        rows = []
        for case, saved_row in zip(fixture['cases'], old['results']):
            assert case['id'] == saved_row['id']
            row = {'id': case['id'], 'mode': case['mode']}
            with ht.TensorSession('/not-executed-recorded-native', expected_sha256=image['sha256'],
                                  trace_directory=actual / case['id'] / 'trace') as session:
                try:
                    capture.capture_case(ht, session, case, row, fixture)
                    row['status'] = 'PASS'
                except Exception as error:
                    row.update(status='FAIL', exception_type=type(error).__name__, message=str(error))
                    if hasattr(error, 'status'):
                        row['native_status'] = error.status
                row['audit_before_close'] = session.audit()
            row['terminal_valid'] = True
            row['frames'] = sessions[-1].count
            row = json.loads(json.dumps(row, allow_nan=False))
            # Traceback call-stack text differs under an offline adapter. The
            # original full traceback remains preserved and byte-pinned.
            comparable = {key: value for key, value in saved_row.items() if key != 'traceback'}
            assert row == comparable, (folder, case['id'])
            assert saved_row == json.loads((actual / case['id'] / 'result.json').read_bytes())
            rows.append(row)
        selected = sessions[previous_session_count:]
        passed = sum(row['status'] == 'PASS' for row in rows)
        frames = sum(session.count for session in selected)
        assert passed == old['passed'] == expected_passed
        assert len(rows) == old['cases'] == old['sessions'] == len(selected) == 44
        assert frames == old['frames'] == expected_frames
        assert old['status'] == ('PASS' if passed == 44 else 'FAIL')
        assert all(session.closed for session in selected)
        totals.append({'population': folder, 'passed': passed, 'cases': 44, 'frames': frames,
                       'original_status': old['status'], 'complete_request_observation_replay': True})
    assert len(sessions) == 132 and sum(session.count for session in sessions) == 3938
    assert before == {str(path): identity(path) for path in sorted(input_files)}
    a.output.mkdir(parents=True, exist_ok=False)
    save(a.output / 'input-identities.json', before)
    report = {'status': 'PASS_COMPLETE_DEPTH2_HISTORY_REPLAY', 'populations': totals,
              'sessions': len(sessions), 'frames': sum(session.count for session in sessions),
              'all_complete_requests_byte_identical': True, 'all_responses_parsed': True,
              'all_observations_and_refusals_matched': True, 'all_inputs_physically_unchanged': True,
              'native_executed': False, 'Torch_executed': False, 'source33_qualified': False,
              'original35_qualified': False}
    save(a.output / 'report.json', report)
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
