"""Replay the original old8/old6 and projected Linear2 using complete wire bytes.

Only transport creation is replaced with a recorded stream. Original capture
assertions, the public parser, fixtures and client bodies remain unchanged.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import sys
import traceback


def pin(data):
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def identity(path):
    s = path.lstat()
    return {**pin(path.read_bytes()), 'physical': [s.st_dev, s.st_ino, s.st_mode,
            s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]}


def save(path, obj):
    with path.open('xb') as f:
        f.write((json.dumps(obj, indent=2, sort_keys=True, allow_nan=False)+'\n').encode())
        f.flush(); os.fsync(f.fileno())


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--suite', choices=('old8', 'old6', 'linear2'), required=True)
    parser.add_argument('--image', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    a = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    root = a.root.resolve()
    a.output.mkdir(parents=True, exist_ok=False)
    primitive_path = root / 'replay-support/record_primitives.py'
    assert pin(primitive_path.read_bytes()) == {'bytes':10098, 'sha256':'b94e2bbadc498f1e0a9e54da0f1f51772ee116a131fc8d0ec7d185433c6dd079'}
    primitive = load('targeted_record_primitives', primitive_path)
    sys.addaudithook(primitive.deny_execution)
    folder = root / ('linear2-r1' if a.suite == 'linear2' else a.suite)
    actual = folder / 'actual-v1' if a.suite == 'linear2' else root / (a.suite+'-actual')
    bindings = folder / 'bindings/heptatorch'
    saved = json.loads((actual/'report.json').read_bytes())
    assert saved['inputs_before'] == saved['inputs_after']
    assert len(list(bindings.glob('*.py'))) == 11
    image = pin(a.image.read_bytes())
    if a.suite == 'linear2':
        assert image == saved['profile']['image']
        assert {p.name:pin(p.read_bytes()) for p in bindings.glob('*.py')} == saved['profile']['bindings']
    else:
        assert image == {k:root_image[k] for k in ('bytes','sha256') for root_image in [json.loads((root/'preparation.json').read_bytes())['products']['image']]}
        for p in bindings.glob('*.py'):
            original = [v for k,v in saved['inputs_before'].items() if Path(k).name == p.name]
            assert len(original) == 1 and pin(p.read_bytes()) == {k:original[0][k] for k in ('bytes','sha256')}
    input_files = {Path(__file__).resolve(), primitive_path, a.image.resolve()}
    input_files.update(p for p in folder.rglob('*') if p.is_file())
    input_files.update(p for p in actual.rglob('*') if p.is_file())
    before = {str(p):identity(p) for p in sorted(input_files)}
    ht = primitive.package(bindings)
    native = sys.modules['heptatorch._native']
    tensor = sys.modules['heptatorch._tensor']
    sessions = []
    mapped_output = a.output/'original-runner-replay'

    class Replay(native.NativeSession):
        def __init__(self, binary, *, expected_sha256, trace_directory, **kwargs):
            assert not kwargs and expected_sha256 == image['sha256']
            requested = Path(trace_directory)
            if a.suite == 'linear2':
                requested.relative_to(actual)
                self.directory = requested
            else:
                self.directory = actual / requested.relative_to(mapped_output)
            self.original = primitive.complete_trace(self.directory, native, image)
            self.events = (self.directory/'frames.jsonl').open()
            self.requests = (self.directory/'requests.frames.bin').open('rb')
            self.responses = (self.directory/'responses.frames.bin').open('rb')
            self.count = self._attempted = self._completed = 0
            self._closed = False
            sessions.append(self)

        def exchange(self, body, *, expected_opcodes=None):
            assert not self._closed and isinstance(body,(bytes,bytearray,memoryview))
            assert len(body) <= native.MAX_BODY_BYTES
            event = json.loads(next(self.events)); self.count += 1; self._attempted += 1
            assert event['frame'] == self.count
            request = self.requests.read(event['request']['bytes'])
            response = self.responses.read(event['response']['bytes'])
            assert pin(request) == event['request'] and pin(response) == event['response']
            assert request == b'HTOWNR01'+struct.pack('<Q',len(body))+bytes(body), (self.directory,self.count)
            self._completed += 1
            try:
                rows = native._parse_response(response[16:])
            except native.NativeError as error:
                assert error.status == event['status']
                raise
            assert event['status'] == 0
            if expected_opcodes is not None:
                assert tuple(row.opcode for row in rows) == tuple(map(native._word,expected_opcodes))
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
    if a.suite in ('old8','old6'):
        script = folder/('run.py' if a.suite=='old8' else 'run_extra.py')
        original_script = [v for k,v in saved['inputs_before'].items() if Path(k).name == script.name]
        assert len(original_script)==1 and pin(script.read_bytes()) == {k:original_script[0][k] for k in ('bytes','sha256')}
        assert saved['cases'] == [json.loads(line) for line in (actual/'cases.jsonl').read_text().splitlines()]
        capture = load('targeted_original_'+a.suite, script)
        original_verifier = capture.R.verify_transport

        def verify_transport_mapped(directory, supplied_image):
            assert {k:supplied_image[k] for k in ('bytes','sha256')} == image
            return original_verifier(actual/Path(directory).relative_to(mapped_output), supplied_image)

        capture.R.verify_transport = verify_transport_mapped
        argv = [str(script),'--binary',str(a.image),'--sha256',image['sha256'],'--output',str(mapped_output)]
        if a.suite == 'old8':
            argv += ['--matrix-sha256',pin((folder/'matrix.json').read_bytes())['sha256']]
        else:
            argv += ['--bindings',str(folder/'bindings')]
        sys.argv = argv
        assert capture.main() == 0
        replayed = json.loads((mapped_output/'report.json').read_bytes())
        # The original verifier records the current physical identity of four
        # trace files. A complete-byte restoration must have new identities.
        # Normalize exactly these metadata slots after checking their new actual
        # stat and unchanged mode/size/link count. No observation is normalized.
        canonical = json.loads(json.dumps(replayed['cases']))
        relocations = []
        if a.suite == 'old8':
            assert len(canonical) == len(saved['cases']) == len(sessions) == 8
            for index, (current, original, session) in enumerate(zip(canonical, saved['cases'], sessions)):
                assert current['name'] == original['name']
                slots = current['transport']['originals']
                old_slots = original['transport']['originals']
                assert set(slots) == set(old_slots) == {'frames.jsonl','requests.frames.bin','responses.frames.bin','transport.json'}
                for filename in sorted(slots):
                    path = session.directory / filename
                    data = path.read_bytes(); st = path.lstat()
                    now = {'device':st.st_dev,'inode':st.st_ino,'mode':st.st_mode,'links':st.st_nlink,
                           'bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'ctime_ns':st.st_ctime_ns}
                    assert slots[filename]['physical'] == now
                    assert pin(data) == {k:slots[filename][k] for k in ('bytes','sha256')}
                    assert pin(data) == {k:old_slots[filename][k] for k in ('bytes','sha256')}
                    was = old_slots[filename]['physical']
                    assert {k:now[k] for k in ('mode','links','bytes')} == {k:was[k] for k in ('mode','links','bytes')}
                    relocations.append({'case':current['name'],'file':filename,'before':was,'after':now,
                                        'complete_bytes_identical':True,'new_physical_identity':True})
                    slots[filename]['physical'] = was
        assert canonical == saved['cases']
        save(a.output/'restored-trace-identity-mapping.json',relocations)
        expected = 8 if a.suite=='old8' else 6
        assert replayed['passed'] == replayed['total'] == saved['passed'] == saved['total'] == len(sessions) == expected
        frames = sum(s.count for s in sessions)
        expected_frames = saved['total_frames'] if a.suite=='old8' else sum(r['frames'] for r in saved['cases'])
        assert frames == expected_frames
    else:
        probe_path = folder/'original/probe_v1.py'
        plan = json.loads((folder/'original/frozen-plan-v1.json').read_bytes())
        assert pin(probe_path.read_bytes()) == plan['probe']
        probe = load('targeted_original_linear_probe', probe_path)
        assert probe.cases() == plan['cases'] and probe.scope_cases() == plan['separate_scope_diagnostics']
        selected = [c for c in plan['cases'] if c['id'] in ('f64_dag_sum','f64_dag_mean')]
        assert [c['id'] for c in selected] == ['f64_dag_sum','f64_dag_mean']
        assert len(saved['rows']) == 2
        rows = []
        for case, old in zip(selected, saved['rows']):
            assert old['id']==case['id'] and old['case']==case
            assert old == json.loads((actual/case['id']/'observation.json').read_bytes())
            row = {'id':case['id'],'case':case}
            with ht.TensorSession('/not-executed-recorded-native',expected_sha256=image['sha256'],
                                  trace_directory=actual/case['id']/'trace') as session:
                try:
                    row.update(status='RETURNED',observation=probe.observe(ht,session,case))
                except Exception as error:
                    row.update(status='RAISED',exception_type=type(error).__name__,message=str(error),
                               traceback=traceback.format_exc(),native_status=getattr(error,'status',None))
                row['audit_before_close'] = session.audit()
            row = json.loads(json.dumps(row,allow_nan=False))
            assert row == old and row['status']=='RETURNED', case['id']
            rows.append(row)
        frames = sum(s.count for s in sessions)
        assert saved['cases'] == saved['sessions'] == len(sessions) == 2 and saved['scope_diagnostics']==0
        assert saved['frames'] == frames == sum(r['frames'] for r in saved['native_terminals'])
        save(a.output/'observations.json', rows)
    after = {str(p):identity(p) for p in sorted(input_files)}
    assert before == after and all(s._closed for s in sessions)
    report = {'status':'PASS','suite':a.suite,'sessions':len(sessions),'frames':frames,
              'all_requests_and_responses_consumed':True,'original_capture_assertions_preserved':True,
              'aggregate_bound_to_per_case_observations':True,'public_parser_unchanged':True,
              'inputs_before':before,'inputs_after':after,'native_executed':False,'Torch_executed':False}
    save(a.output/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','suite','sessions','frames','native_executed','Torch_executed')}))


if __name__ == '__main__':
    main()
