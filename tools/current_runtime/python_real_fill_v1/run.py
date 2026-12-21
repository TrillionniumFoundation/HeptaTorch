"""Restore the complete real-fill increment and replay its exact wire histories."""
import argparse, ast, base64, hashlib, io, json, lzma, os, stat, subprocess, sys, tarfile
from pathlib import Path, PurePosixPath

def pin(data):
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

def identity(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink()
    return {**pin(path.read_bytes()), 'physical': [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]}

def norm(raw):
    if raw.get('structuredContent') is not None:
        return raw['structuredContent']
    for block in raw.get('content', []):
        if block.get('type') == 'text':
            try:
                return json.loads(block['text'])
            except ValueError:
                pass
    return raw

def clean_name(name):
    p = PurePosixPath(name)
    assert name and not p.is_absolute() and '..' not in p.parts and str(p) == name
    return name

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    a = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    here, out = Path(__file__).resolve().parent, a.output.absolute()
    assert not out.exists()
    out.mkdir(parents=True)

    def save(name, value):
        target = out / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as f:
            f.write((json.dumps(value, indent=2, sort_keys=True) + '\n').encode())
            f.flush()
            os.fsync(f.fileno())

    manifest_path = here / 'manifest.json'
    manifest = json.loads(manifest_path.read_bytes())
    assert manifest['schema'] == 'heptatorch.public-real-fill.v1'
    public_before = {str(manifest_path): identity(manifest_path)}
    for name, expected in manifest['files'].items():
        path = here / clean_name(name)
        got = identity(path)
        assert {k: got[k] for k in ('bytes', 'sha256')} == expected, name
        public_before[str(path)] = got
    actual = {p.relative_to(here).as_posix() for p in here.rglob('*') if p.is_file()}
    assert actual == set(manifest['files']) | {'manifest.json'}
    assert all(not p.is_symlink() for p in here.rglob('*'))
    descriptor = json.loads((here / 'archive.json').read_bytes())
    parts = []
    for row in descriptor['parts']:
        raw = (here / clean_name(row['path'])).read_bytes()
        assert pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}
        parts.append(base64.b64decode(raw.strip(), validate=True))
    compressed = b''.join(parts)
    assert pin(compressed) == descriptor['compressed']
    tar_bytes = lzma.decompress(compressed)
    assert pin(tar_bytes) == descriptor['tar']
    restored = out / 'originals'
    restored.mkdir()
    fresh, seen = {}, set()
    with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode='r:') as tf:
        first = tf.next()
        assert first.isfile() and first.name == 'index.json'
        index_bytes = tf.extractfile(first).read()
        assert pin(index_bytes) == descriptor['index']
        index = json.loads(index_bytes)
        rows = {clean_name(r['path']): r for r in index['files']}
        assert len(rows) == len(index['files']) == descriptor['original_files']
        for member in tf:
            if member.name == 'index.json':
                continue
            name = clean_name(member.name)
            assert member.isfile() and name in rows and name not in seen
            seen.add(name)
            row = rows[name]
            data = tf.extractfile(member).read()
            assert pin(data) == {k: row[k] for k in ('bytes', 'sha256')} and member.mode == row['mode']
            target = restored / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            target.chmod(row['mode'])
            fresh[str(target)] = identity(target)
        assert seen == set(rows)
    save('originals-index.json', index)
    save('restored-identities.json', fresh)
    source = restored / 'source'
    before = (restored / 'baseline/heptatorch/_tensor.py').read_text()
    v1 = (restored / 'candidate-v1/heptatorch/_tensor.py').read_text()
    v2 = (restored / 'candidate-v2/heptatorch/_tensor.py').read_text()
    old = (source / 'fill-before.py').read_text()
    new = (source / 'fill-candidate-v1.py').read_text()
    assert before.count(old) == v1.count(new) == 1
    assert before.replace(old, new, 1) == v1 and v1.replace(new, old, 1) == before
    correction = json.loads((restored / 'candidate-v2/inverse.json').read_bytes())
    assert pin(v1.encode()) == correction['before'] and pin(v2.encode()) == correction['after']
    assert v1.count(correction['old']) == v2.count(correction['new']) == 1
    assert v1.replace(correction['old'], correction['new'], 1) == v2
    assert v2.replace(correction['new'], correction['old'], 1) == v1
    assert pin(v2.encode())['sha256'] == 'e059e766b996a587cdf5910b2ca49a1f7e6d0aa1e28e034b73d9d2c41dfcc4c7'

    def without_fill(text):
        tree = ast.parse(text)
        owner = [x for x in tree.body if isinstance(x, ast.ClassDef) and x.name == 'Tensor']
        assert len(owner) == 1
        methods = [x for x in owner[0].body if isinstance(x, ast.FunctionDef) and x.name == 'fill_']
        assert len(methods) == 1
        owner[0].body.remove(methods[0])
        return ast.dump(tree, include_attributes=False)

    assert without_fill(before) == without_fill(v1) == without_fill(v2)
    bindings = ['baseline', 'candidate-v1', 'candidate-v2']
    names = {p.name for p in (restored / 'baseline/heptatorch').glob('*.py')}
    assert len(names) == 11
    for folder in bindings:
        assert {p.name for p in (restored / folder / 'heptatorch').glob('*.py')} == names
    for name in names - {'_tensor.py'}:
        contents = [(restored / folder / 'heptatorch' / name).read_bytes() for folder in bindings]
        assert contents[0] == contents[1] == contents[2]
    assert (here / 'source/_tensor.py').read_bytes() == v2.encode()
    image, hia = restored / 'inputs/heptatorch', restored / 'inputs/runtime.hepta'
    assert pin(image.read_bytes())['sha256'] == '461d80c3eaa3eb0d217dd4576985b8fc2a0c665a8f60aa6ba0acd32c6ed0bd7c'
    assert pin(hia.read_bytes())['sha256'] == 'a3c330d6d93b2ecf8086b0625701411b6c4aa1e8b119dc48216f4eb77dc43de5'
    reference_dir = restored / 'torch-reference-v1'
    sdk = json.loads(lzma.decompress((reference_dir / 'complete-process-and-readback-sdk.json.xz').read_bytes()))
    start, status, read = [norm(sdk[k]) for k in ('start', 'status', 'read')]
    assert start['job']['id'] == status['job_id'] == read['job_id'] == '1a297f1d554-d253-309d'
    assert status['state'] == 'succeeded' and status['exit_code'] == 0
    assert status['output_complete'] and status['output_durable'] and not status['timed_out']
    for stream in ('stdout', 'stderr'):
        s = read[stream]
        assert s['eof'] and s['offset'] == 0 and s['next_offset'] == s['size']
        assert bytes.fromhex(s['bytes_hex']).decode() == s['text']
    assert read['stderr']['size'] == 0
    lines = [json.loads(line) for line in read['stdout']['text'].splitlines()]
    assert len(lines) == 2 and lines[0]['cases'] == 64 and lines[1]['files'] == 67
    assert lines[1]['lock_released'] and lines[0]['construction_failures'] == 0
    reference = reference_dir / 'originals/actual/report.json'
    assert pin(reference.read_bytes()) == lines[0]['report']
    remote = norm(sdk['archive_read'])
    remote_info = norm(sdk['archive_info'])
    data = base64.b64decode(remote['data_base64'], validate=True)
    archive_pin = {k: lines[1][k] for k in ('bytes', 'sha256')}
    assert pin(data) == archive_pin and data == (reference_dir / 'capture.tar.xz').read_bytes()
    assert remote['eof'] and remote['offset'] == 0 and remote['next_offset'] == len(data)
    assert remote['version'] == remote_info['version'] and remote['chunk_sha256'] == archive_pin['sha256']
    assert remote_info['sha256'] == archive_pin['sha256'] and remote_info['size'] == len(data)
    recovered = set()
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:xz') as tf:
        for member in tf:
            name = clean_name(member.name)
            assert member.isfile() and name not in recovered
            recovered.add(name)
            assert tf.extractfile(member).read() == (reference_dir / 'originals' / name).read_bytes()
    assert len(recovered) == 67
    assert (reference_dir / 'originals/probe.py').read_bytes() == (source / 'probe_v1.py').read_bytes()
    assert (reference_dir / 'originals/plan.json').read_bytes() == (restored / 'plan.json').read_bytes()
    terminals = {}

    def run(label, argv, expected=0):
        command = [sys.executable, '-I', '-S', '-B', str(source / 'control_v1.py'),
                   '--control', str(out / (label + '-control')), '--timeout', '120', '--',
                   sys.executable, '-I', '-S', '-B', *map(str, argv)]
        result = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=150, cwd='/tmp', check=False)
        terminal = json.loads((out / (label + '-control/terminal.json')).read_bytes())
        assert result.returncode == terminal['exit_code'] == expected, (label, result.stderr.decode())
        assert terminal['process_stopped'] and not terminal['timed_out']
        assert terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['stderr']['bytes'] == 0
        assert result.stderr == (b'\n' if expected else b'')
        terminals[label] = terminal
        save(label + '-controller.json', {'argv': command, 'exit_code': result.returncode,
             'stdout_utf8': result.stdout.decode(), 'stderr_utf8': result.stderr.decode()})

    real_replays, comparisons = {}, {}
    for version in (1, 2):
        label = 'real-replay-v' + str(version)
        run(label, [source / 'replay_real_fill_v1.py', '--capture', restored / ('native-v' + str(version)),
            '--bindings', restored / ('candidate-v' + str(version)) / 'heptatorch',
            '--image', image, '--plan', restored / 'plan.json', '--output', out / label])
        real_replays[version] = json.loads((out / label / 'replay-proof.json').read_bytes())
        compare_label = 'real-comparison-v' + str(version)
        run(compare_label, [source / 'compare_v1.py', '--reference', reference,
            '--candidate', out / label / 'report.json', '--plan', restored / 'plan.json',
            '--output', out / compare_label], expected=1 if version == 1 else 0)
        comparisons[version] = json.loads((out / compare_label / 'report.json').read_bytes())
    run('complex-replay', [source / 'complex/capture_native_fill_v1.py',
        '--bindings', restored / 'candidate-v2/heptatorch', '--image', image, '--source', hia,
        '--build', restored / 'inputs/build.json', '--plan', source / 'complex/reference-plan-v1.json',
        '--replay', restored / 'complex44-v2', '--output', out / 'complex-replay'])
    run('complex-comparison', [source / 'complex/compare_fill_v2.py',
        '--torch', source / 'complex/torch44-report.json',
        '--native', out / 'complex-replay/report.json', '--plan', source / 'complex/reference-plan-v1.json',
        '--output', out / 'complex-comparison'])
    complex_replay = json.loads((out / 'complex-replay/report.json').read_bytes())
    complex_comparison = json.loads((out / 'complex-comparison/report.json').read_bytes())
    first, final = comparisons[1], comparisons[2]
    assert (first['passed'], first['failed'], first['exact_checks']) == (59, 5, 3637)
    assert (final['passed'], final['failed'], final['exact_checks']) == (64, 0, 3643)
    assert first['rows'] == json.loads((restored / 'comparison-v1/report.json').read_bytes())['rows']
    assert final['rows'] == json.loads((restored / 'comparison-v2/report.json').read_bytes())['rows']
    assert (complex_comparison['passed'], complex_comparison['checks']) == (44, 5334)
    assert complex_replay['all_recorded_requests_and_observations_replayed']
    assert not complex_replay['native_executed'] and not complex_replay['torch_executed']
    assert [real_replays[v]['frames'] for v in (1, 2)] == [1603, 1605]
    assert complex_replay['frames'] == 1338
    assert all(not real_replays[v]['actual_native_execution'] and not real_replays[v]['actual_Torch_execution'] for v in (1, 2))
    for path, expected in {**public_before, **fresh}.items():
        assert identity(Path(path)) == expected, path
    save('controller-terminals.json', terminals)
    report = {'schema': 'heptatorch.public-real-fill.replay.v1',
        'status': 'PASS_COMPLETE_REAL_FILL_REPLAY', 'original_files': len(rows),
        'original_bytes': sum(row['bytes'] for row in rows.values()), 'whole_method_inverse': True,
        'all_other_python_AST_nodes_unchanged': True, 'other_ten_bindings_unchanged': True,
        'original_five_failures_reproduced': True, 'final_real_cases': 64, 'final_real_checks': 3643,
        'complex_regression_cases': 44, 'complex_regression_checks': 5334,
        'replayed_sessions_including_original_failures': 172, 'replayed_frames': 4546,
        'all_requests_responses_and_observations_exact': True, 'unique_real_Torch_capture_recovered': True,
        'prior_complex_Torch_reference_reused': True, 'all_public_and_restored_inputs_unchanged': True,
        'new_native_execution': False, 'new_Torch_execution': False, 'HIA_changed': False,
        'default_changed': False, 'full_pytorch_qualification': False,
        'exception_messages_qualified': False,
        'remaining_scope': ['int64 and bool targets', 'tensor-valued fills', 'general autograd',
                            'all rounding modes', 'full PyTorch API and backend qualification']}
    save('report.json', report)
    print(json.dumps(report, sort_keys=True), flush=True)

if __name__ == '__main__':
    main()
