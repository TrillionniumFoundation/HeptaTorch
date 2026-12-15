"""Read the complete original failed-reference compact archive, without execution."""
from pathlib import Path, PurePosixPath
import decimal
import hashlib
import io
import json
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parent


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())


original = (ROOT / 'original.zip').read_bytes()
assert len(original) == 3799595
assert pin(original)['sha256'] == 'ffefa9f75795ba5458fafa7c2ed48947d16ea6671f577769314b34b394a8cdfd'
with zipfile.ZipFile(io.BytesIO(original)) as archive:
    assert archive.namelist() == ['native-evidence.tar', 'manifest.json', 'SHA256SUMS']
    actual = {name: archive.read(name) for name in archive.namelist()}
    assert all((ROOT / name).read_bytes() == raw for name, raw in actual.items())
manifest = json.loads(actual['manifest.json'])
assert manifest['schema'] == 'heptatorch-evidence-archive-v1'
assert manifest['qualification'] == 'transport-only'
assert manifest['archive'] == dict(path='native-evidence.tar', size=11304960,
    sha256='8a4d7fdb6a8b4e59e860a045496e5af390f26852973bc634a2043a9788e914fa')
assert pin(actual['native-evidence.tar'])['sha256'] == manifest['archive']['sha256']
assert actual['SHA256SUMS'].decode() == ''.join(
    pin(actual[name])['sha256'] + '  ' + name + '\n' for name in ('native-evidence.tar', 'manifest.json'))
assert manifest['missing_inputs'] == ['runner-temp/successor2044-owned-sgd-reference-ci/after.json']
observed = []
bodies = {}
with tarfile.open(fileobj=io.BytesIO(actual['native-evidence.tar']), mode='r:') as tar:
    members = tar.getmembers()
    assert len(members) == len(manifest['members']) == 151
    assert len({member.name for member in members}) == 151
    for member, expected in zip(members, manifest['members']):
        relative = PurePosixPath(member.name)
        assert not relative.is_absolute() and '..' not in relative.parts
        assert relative.as_posix() == member.name == expected['path']
        assert member.uid == expected['uid'] and member.gid == expected['gid']
        assert member.mode == int(expected['mode'], 8)
        assert decimal.Decimal(member.pax_headers['mtime']) * 1000000000 == expected['mtime_ns']
        if expected['kind'] == 'directory':
            assert member.isdir() and member.size == 0
        elif expected['kind'] == 'file':
            assert member.isfile() and member.size == expected['size']
            stream = tar.extractfile(member)
            raw = stream.read()
            assert stream.read(1) == b''
            assert len(raw) == expected['size'] and pin(raw)['sha256'] == expected['sha256']
            bodies[member.name] = raw
        elif expected['kind'] == 'symlink':
            assert member.issym() and member.size == 0
            assert member.linkname == expected['target']
            assert hashlib.sha256(member.linkname.encode()).hexdigest() == expected['target_sha256']
        else:
            raise AssertionError(('unexpected original kind', expected))
        observed.append(expected)

prefix = 'runner-temp/successor2044-owned-sgd-reference-ci/reference/'
context = json.loads(bodies[prefix + 'original24/reference-context.json'])
runner = json.loads(bodies[prefix + 'original24-execution/runner.json'])
outer = json.loads(bodies[prefix + 'reference-results.json'])
assert context['status'] == 'FAIL_REFERENCE_WRAPPER' and context['phase'] == 'original24'
assert context['error']['type'] == 'FileNotFoundError'
assert context['target_exit'] is None and context['execute_calls'] == 1
assert context['changed_inputs'] == []
assert outer['status'] == 'FAIL_INDEPENDENT_REFERENCE' and outer['native_values_compared'] == 0
assert not any(name.endswith('/observations.json') for name in bodies)
assert not any('/schedule5/' in name for name in bodies)
assert prefix + 'original24/observations-provenance.json' not in bodies
for stream_name in ('stdout', 'stderr'):
    raw = bodies[prefix + 'original24-execution/runner.' + stream_name]
    assert len(raw) == runner[stream_name + '_bytes']
    assert pin(raw)['sha256'] == runner[stream_name + '_sha256']
assert runner['exit_code'] == 1 and runner['started'] is True
assert runner['stdout_EOF'] is True and runner['stderr_EOF'] is True

selected = {}
for name, raw in bodies.items():
    if name.startswith(prefix) and not name.endswith('.bin'):
        selected[name] = dict(**pin(raw), text=raw.decode())
result = dict(schema='heptatorch.owned-sgd.original49460219108-compact-verification.v1',
    status='PASS_COMPLETE_ORIGINAL_FAILURE_EVIDENCE_ONLY', original_zip=pin(original),
    complete_tar=pin(actual['native-evidence.tar']), complete_manifest=pin(actual['manifest.json']),
    original_manifest_text=actual['manifest.json'].decode(), all_members=observed,
    selected_complete_original_bodies=selected, regular_files=len(bodies), members=151,
    original_terminal_exit_code=1, original_stdout_bytes=runner['stdout_bytes'],
    original_stderr_bytes=runner['stderr_bytes'], complete_original_stdout_stderr=True,
    first_original_recipe_completed=False, actual_original24=None, actual_schedule5=None,
    wrapper_execute_callback_entered_once=True, numerical_execute_not_reached=True,
    qualification_credit=False, original_failure_preserved=True, new_Torch_or_native_execution=False)
out = ROOT / 'complete-failure-verification.json'
with out.open('x') as stream:
    json.dump(result, stream, indent=2, sort_keys=True)
    stream.write('\n')
print(json.dumps(dict(result=pin(out.read_bytes()), members=151, regular_files=len(bodies),
    selected_original_bodies=len(selected), exit_code=runner['exit_code'],
    stdout=runner['stdout_bytes'], stderr=runner['stderr_bytes'], status=result['status']), sort_keys=True))
