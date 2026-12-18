#!/usr/bin/env python3
"""Prepare an independent controller snapshot from the complete failed-run inputs."""
import ast
import hashlib
import json
from pathlib import Path
import stat

BASE = Path('/dev/shm/heptatorch-root-v26/joint')
OLD = Path('/dev/shm/heptatorch-joint50187419430-inputs-c10d-v1/original-inputs/controller-inputs')
FIX = Path('/dev/shm/heptatorch-joint50187419430-inputs-c10d-v1/candidate-fix-v1')
REPO = BASE / 'candidate-repository'
CTRL = 'tools/ci/full35_joint2831_v1/'
HELPER = 'tools/current_runtime/generator131_full35_tools_v1/source.py'
PREPARER = 'tools/current_runtime/successor_image16_v1/prepare_full35_process_sources.py'

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def fact(raw):
    return dict(bytes=len(raw), sha256=sha(raw), mode=0o644,
                git_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    path.chmod(0o644)
    assert path.read_bytes() == raw and path.stat().st_nlink == 1

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def main():
    assert not REPO.exists()
    old_lock_raw = (OLD / CTRL / 'inputs.json').read_bytes()
    assert sha(old_lock_raw) == '52905dae73c6901fe3a717e4527b377120a485f742c78aa39a7eadbf877adbb0'
    lock = json.loads(old_lock_raw)
    assert len(lock['files']) == 69
    for name, row in lock['files'].items():
        raw = (OLD / name).read_bytes()
        actual = fact(raw)
        assert all(actual[k] == row[k] for k in ('bytes', 'sha256', 'mode', 'git_sha1')), name
        write(REPO / name, raw)
    write(REPO / CTRL / 'inputs.json', old_lock_raw)
    readme = (BASE / 'README-original.md').read_bytes()
    assert sha(readme) == '946374f01e9ea36fbcdcb8c573cd1d8cfdb6decf8e08462f3e4425885c2937ee'
    write(REPO / CTRL / 'README.md', readme)
    changes = {}
    candidate_hashes = {
        HELPER: 'a66d507decfe1381a2ea1409436466b555098318c5c53395e6bda88b6e3ef940',
        PREPARER: 'e9e33fbd47b060d13e94a0b2a4c7a63eabefa4e3a3dd9c4aa76f311dd5e97408',
        CTRL + 'run.py': '24c467afd77445a816c7fd3f25569103f86d233737540dfe4146c904c96f85b4',
    }
    edits = {
        HELPER: [("         'LINKER = \"' + COLD_LINKER + '\"', 'LINKER = \"' + ENTROPY + '\"')",
                  "         'LINKER = \"' + OLD_ENTROPY + '\"', 'LINKER = \"' + ENTROPY + '\"')")],
        PREPARER: [('bb60fc84a4a7400e325755c8029e6ea14a2adb1fa12f7630fa5fe94173356db6',
                    candidate_hashes[HELPER])],
        CTRL + 'run.py': [(e['before'], e['after']) for e in json.loads((BASE.parent / 'joint-error-observability-inverse.json').read_bytes())['edits']],
    }
    for name, expected in candidate_hashes.items():
        old = (REPO / name).read_bytes()
        raw = ((FIX / 'repository' / name) if name != CTRL + 'run.py' else (BASE.parent / 'joint-run-candidate.py')).read_bytes()
        assert sha(raw) == expected
        derived = old.decode()
        for before, after in edits[name]:
            assert derived.count(before) == 1, name
            derived = derived.replace(before, after)
        assert derived.encode() == raw
        restored = raw.decode()
        for before, after in reversed(edits[name]):
            assert restored.count(after) == 1, name
            restored = restored.replace(after, before)
        assert restored.encode() == old
        write(BASE / 'source-basis' / name, old)
        (REPO / name).write_bytes(raw)
        lock['files'][name] = fact(raw)
        changes[name] = dict(before=fact(old), after=fact(raw), edits=[dict(before=a, after=b, count=1) for a,b in edits[name]], whole_inverse=True)
    (REPO / CTRL / 'inputs.json').write_bytes(encoded(lock))
    readme += b'''\n## Source preparation repair after run50187419430\n\nThe first hosted attempt failed in `01-prepare-remaining` before the fresh original33 and numerical gates. Its original complete archive and failure remain evidence of that attempt. Independent execution of the source producer on the three exact predecessor files exposed an incorrect old entropy anchor: the qualifier contains entropy761a941f, while the producer expected the distinct cold linker63ccc847. The producer now replaces the actual old entropy binding with the separately built entropy02efd321; the original cold binding remains unchanged. Four malformed-input controls are rejected, and all23 qualifier function bodies remain byte-identical.\n\nThe caller pins the repaired producer's complete SHA256. The controller mirrors each existing child stderr and prints its own caught traceback while retaining the same durable streams, original receipts, predicates, process counts and deadlines. This repair does not itself qualify original33, F64 or original35. A new explicit execution request is required after checking the complete updated input closure.\n'''
    (REPO / CTRL / 'README.md').write_bytes(readme)
    actual_files = {}
    for path in sorted(REPO.rglob('*')):
        if path.is_file():
            assert not path.is_symlink() and path.stat().st_nlink == 1 and stat.S_IMODE(path.stat().st_mode) == 0o644
            raw = path.read_bytes()
            if path.suffix == '.py':
                ast.parse(raw, filename=str(path)); compile(raw, str(path), 'exec', dont_inherit=True, optimize=0)
            actual_files[path.relative_to(REPO).as_posix()] = fact(raw)
    assert len(actual_files) == 71
    prior = json.loads((BASE / 'prior-source-check-inputs.json').read_bytes())
    write(BASE / 'candidate-input-manifest.json', encoded(dict(
        schema='heptatorch.joint501874.repaired-controller-source-inputs.v1',
        repository=str(REPO), original_run_id=50187419430, old_input_lock_sha256=sha(old_lock_raw),
        controller_changes=changes, files=actual_files,
        closure_entrypoints=prior['closure_entrypoints'],
        previous_controller_source_audit_inputs=fact((BASE / 'prior-source-check-inputs.json').read_bytes()),
        unchanged_original_gate_counts=True, numerical_or_native_execution=False)))
    print(json.dumps(dict(status='PREPARED_COMPLETE_REPAIRED_CONTROLLER_SOURCE_ONLY', files=len(actual_files), changed_code_paths=sorted(changes))))

if __name__ == '__main__':
    main()
