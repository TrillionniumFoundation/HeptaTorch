"""Restore and replay the complete bounded transpose-property packet; no native/Torch execution."""
import argparse
import base64
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys
import tarfile
import time

FIELDS = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
PRODUCTION = ('_tensor.py',)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def physical(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode), str(path)
    return {k: getattr(s, k) for k in FIELDS}


def write(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as out:
        assert out.write(raw) == len(raw)
        out.flush()
        os.fsync(out.fileno())
    path.chmod(mode)


def relative(name):
    p = PurePosixPath(name)
    assert p.parts and not p.is_absolute() and all(x not in ('', '.', '..') for x in p.parts)
    assert str(p) == name
    return p


def sdk(value):
    assert not value.get('isError', False)
    if value.get('structuredContent') is not None:
        return value['structuredContent']
    texts = [c['text'] for c in value['content'] if c['type'] == 'text']
    assert len(texts) == 1
    return json.loads(texts[0])


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    start = time.monotonic()
    root = Path(__file__).resolve().parent
    a.output = a.output.absolute()
    a.output.mkdir(parents=True, exist_ok=False)
    originals = a.output / 'originals'
    public, restored = {}, {}

    def read(path, ledger):
        path = path.absolute()
        before = physical(path)
        raw = path.read_bytes()
        assert before == physical(path), str(path)
        record = {**pin(raw), 'mode': stat.S_IMODE(before['st_mode']), 'physical': before}
        assert str(path) not in ledger or ledger[str(path)] == record, str(path)
        ledger[str(path)] = record
        return raw

    def jread(path, ledger):
        return json.loads(read(path, ledger))

    manifest = jread(root / 'manifest.json', public)
    assert manifest['schema'] == 'heptatorch.python-transpose-properties.public.v1'
    expected_files = set(manifest['files']) | {'manifest.json'}
    actual_files = {str(q.relative_to(root)) for q in root.rglob('*') if q.is_file() or q.is_symlink()}
    assert actual_files == expected_files
    for name, wanted in manifest['files'].items():
        relative(name)
        raw = read(root / name, public)
        assert pin(raw) == {k: wanted[k] for k in ('bytes', 'sha256')}, name
        assert stat.S_IMODE((root / name).lstat().st_mode) == wanted['mode'], name
    write(a.output / 'public-inputs-before.json', encoded(public))

    archive = jread(root / 'archive.json', public)
    seal = archive['seal']
    assert seal['status'] == 'PASS_COMPLETE_STREAMING_ARCHIVE'
    compressed = bytearray()
    for part in archive['parts']:
        raw = read(root / part['path'], public)
        assert pin(raw) == {k: part[k] for k in ('bytes', 'sha256')}
        decoded = base64.b64decode(raw, validate=True)
        assert pin(decoded) == part['decoded']
        compressed.extend(decoded)
    compressed = bytes(compressed)
    assert pin(compressed) == seal['archive']
    dec = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    tar_raw = dec.decompress(compressed)
    assert dec.eof and not dec.unused_data and dec.check == lzma.CHECK_CRC64
    assert pin(tar_raw) == seal['tar']
    write(a.output / 'complete-originals.tar.xz', compressed)
    with tarfile.open(fileobj=io.BytesIO(tar_raw), mode='r:') as tar:
        members = tar.getmembers()
        names = [m.name for m in members]
        assert len(names) == len(set(names)) and all(m.isfile() for m in members)
        assert all(relative(n) for n in names)
        index_raw = tar.extractfile('index.json').read()
        assert pin(index_raw) == seal['index']
        index = json.loads(index_raw)
        assert index['count'] == len(index['files']) == seal['original_files'] == 1582
        assert index['bytes'] == sum(x['bytes'] for x in index['files']) == seal['original_bytes']
        hashes = {x['sha256'] for x in index['files']}
        assert set(names) == {'index.json'} | {'blobs/' + h for h in hashes}
        assert len(hashes) == seal['unique_blobs']
        blobs = {}
        for h in sorted(hashes):
            b = tar.extractfile('blobs/' + h).read()
            assert hashlib.sha256(b).hexdigest() == h
            blobs[h] = b
        assert sum(map(len, blobs.values())) == seal['unique_bytes']
        logicals = set()
        identity = []
        for row in index['files']:
            relative(row['logical'])
            assert row['logical'] not in logicals
            logicals.add(row['logical'])
            raw = blobs[row['sha256']]
            assert len(raw) == row['bytes']
            target = originals / row['logical']
            write(target, raw, row['mode'])
            assert read(target, restored) == raw
            identity.append({'logical': row['logical'], 'original_path': row['original'],
                             'original_physical': row['physical'], 'restored_path': str(target),
                             'restored_physical': physical(target), **pin(raw), 'mode': row['mode']})
        for name in index['empty_directories']:
            relative(name)
            (originals / name).mkdir(parents=True, exist_ok=True)
    del tar_raw, compressed, blobs
    write(a.output / 'restoration-ledger.json', encoded(identity))
    write(a.output / 'restored-inputs-before.json', encoded(restored))
    C, N, V, T, B = (originals / n for n in ('code', 'native', 'validation', 'reference', 'products'))
    source = C / 'source'
    fixture = C / 'plans/frozen-plan.json'
    assert pin(read(fixture, restored)) == {'bytes': 21585, 'sha256': '5a8f9bee650870bd2bb88da1a3dd9719a714bde4ed6e706c4d8df3cad60af747'}
    assert read(root / 'fixtures/frozen-plan.json', public) == read(fixture, restored)
    for name in PRODUCTION:
        assert read(root / 'source/before' / name, public) == read(C / 'baseline/heptatorch' / name, restored)
        assert read(root / 'source/after' / name, public) == read(C / 'candidate-v1/heptatorch' / name, restored)
    for name in ('materialize.py', 'run.py', 'compare.py', 'observer.py', 'Tensor-properties.py', 'warning-helper.py'):
        assert read(root / 'source' / name, public) == read(source / name, restored)

    profile = jread(C / 'candidate-v1-profile.json', restored)
    expected = {
        'image': (14163968, 'ba739c958c5e2faae2de5e173d5c818ced17aadefdfe0ec438362b009dc5ca36'),
        'runtime': (12236159, 'd26e86e256d8437305ec8f87e61bc414d869b96c59a001cd8666ac97643f08c4'),
        'build': (49220, 'f7fed8bbd1d98bcaca03261167574d688d87034289f971b8671ddcbd0ebeb5ea'),
    }
    for name, (size, sha) in expected.items():
        product = profile['products'][name]
        assert (product['bytes'], product['sha256']) == (size, sha)
        assert pin(read(B / Path(product['path']).name, restored)) == {'bytes': size, 'sha256': sha}

    # Full authoritative historical capture receipts, not a new Torch invocation.
    status = sdk(jread(C / 'transport/torch-status.json', restored))
    streams = sdk(jread(C / 'transport/torch-streams.json', restored))
    assert status['job_id'] == streams['job_id'] == '1a29927caa4-d253-4235'
    assert status['state'] == 'succeeded' and status['exit_code'] == 0
    assert status['output_complete'] and status['output_durable'] and status['terminal_publication_confirmed']
    assert not status['timed_out'] and not status['cancelled']
    raw_streams = {}
    for name in ('stdout', 'stderr'):
        item = streams[name]
        raw = bytes.fromhex(item['bytes_hex'])
        assert raw.decode() == item['text'] and item['eof']
        assert item['offset'] == 0 and item['size'] == item['next_offset'] == len(raw)
        assert status['log_bytes'][name]['seen'] == status['log_bytes'][name]['stored'] == len(raw)
        assert status['log_synced'][name] and not status['log_truncated'][name] and status['log_errors'][name] is None
        raw_streams[name] = raw
    assert len(raw_streams['stdout']) == 798 and not raw_streams['stderr']
    receipt = json.loads(raw_streams['stdout'])
    assert receipt['oracle_lock_released'] and receipt['archive_full_readback'] and receipt['original_files'] == 95
    remote_archive = read(C / 'reference-v1/complete-originals.tar.xz', restored)
    assert pin(remote_archive) == {k: receipt['archive'][k] for k in ('bytes', 'sha256')}
    binary_sdk = sdk(jread(C / 'transport/archive-binary-read.json', restored))
    assert binary_sdk['offset'] == 0 and binary_sdk['eof']
    assert binary_sdk['size'] == binary_sdk['next_offset'] == len(remote_archive)
    assert binary_sdk['chunk_sha256'] == pin(remote_archive)['sha256']
    assert base64.b64decode(binary_sdk['data_base64'], validate=True) == remote_archive
    remote_index = jread(T / 'archive-index.json', restored)
    with tarfile.open(fileobj=io.BytesIO(remote_archive), mode='r:xz') as tar:
        members = tar.getmembers()
        assert len(members) == len({m.name for m in members}) == 95 and all(m.isfile() for m in members)
        for member in members:
            relative(member.name)
            assert tar.extractfile(member).read() == read(T / member.name, restored)
            assert member.mode == stat.S_IMODE((T / member.name).stat().st_mode)
    for row in remote_index['files']:
        raw = read(T / row['relative'], restored)
        assert pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}
        assert stat.S_IMODE(row['physical']['st_mode']) == stat.S_IMODE((T / row['relative']).stat().st_mode)
    assert receipt['report'] == jread(T / 'actual-v1/report.json', restored)
    for name, target in [('frozen-plan.json', fixture), ('observer.py', source / 'observer.py'), ('oracle.py', source / 'oracle.py')]:
        assert read(T / 'source' / name, restored) == read(target, restored)
    assert jread(T / 'actual-v1/inputs-before.json', restored) == jread(T / 'actual-v1/inputs-after.json', restored)

    def terminal(directory, expected_exit):
        t = jread(directory / 'terminal.json', restored)
        assert t['exit_code'] == expected_exit and not t['timed_out']
        assert t['stdout_eof'] and t['stderr_eof'] and t['stderr_bytes'] == 0
        for name in ('stdout', 'stderr'):
            assert pin(read(directory / (name + '.bin'), restored)) == {'bytes': t[name + '_bytes'], 'sha256': t[name + '_sha256']}
        return t

    # The first attempt never created a native process: its product path was absent.
    failed = jread(C / 'baseline-control-v1/terminal.json', restored)
    assert failed['exit_code'] == 1 and failed['stdout_eof'] and failed['stderr_eof'] and not failed['timed_out']
    assert failed['stdout_bytes'] == 0 and failed['stderr_bytes'] == 1144
    for stream in ('stdout', 'stderr'):
        assert pin(read(C / 'baseline-control-v1' / (stream + '.bin'), restored)) == {'bytes': failed[stream + '_bytes'], 'sha256': failed[stream + '_sha256']}
    assert b'FileNotFoundError' in read(C / 'baseline-control-v1/stderr.bin', restored)
    assert not list((N / 'baseline-v1').iterdir())
    for variant in ('baseline', 'candidate'):
        population = 'baseline-v2' if variant == 'baseline' else 'candidate-v1'
        terminal(C / ('baseline-control-v2' if variant == 'baseline' else 'candidate-control-v1'), 0)
        terminal(C / (variant + '-wire-control-v1'), 0)
        terminal(C / (variant + '-compare-control-v1'), 1 if variant == 'baseline' else 0)
        assert jread(N / population / 'inputs-before.json', restored) == jread(N / population / 'inputs-after.json', restored)
    for population in (T / 'actual-v1', N / 'baseline-v2', N / 'candidate-v1'):
        for observation in jread(population / 'case-results.json', restored):
            actual = [{'category': w['category'], 'message': w['message'].split('(Triggered internally at', 1)[0].rstrip()} for w in observation['warning_diagnostics']]
            assert actual == observation['semantic']['warnings']
    # An initial static audit guessed an escaping problem. The actual complete
    # prepared.json parses and equals authoritative stdout; preserve that correction.
    preparation = sdk(jread(C / 'transport/prepare-streams.json', restored))
    prep_stdout = bytes.fromhex(preparation['stdout']['bytes_hex'])
    assert prep_stdout.decode() == preparation['stdout']['text'] and preparation['stdout']['eof']
    assert preparation['stderr']['eof'] and not bytes.fromhex(preparation['stderr']['bytes_hex'])
    assert jread(T / 'prepared.json', restored) == json.loads(prep_stdout)
    correction = jread(root / 'source-audit-correction.json', public)
    assert correction['status'] == 'CORRECTED_STATIC_ESCAPE_INFERENCE'
    assert correction['prepared_json_valid'] and correction['exact_authoritative_stdout_object_equal']
    assert correction['prepared'] == pin(read(T / 'prepared.json', restored))

    children = []

    def child(label, argv, expected_exit):
        control = a.output / 'controls' / label
        record = source / 'record_process_v1.py'
        command = [sys.executable, '-I', '-S', '-B', str(record), '--output', str(control), '--timeout', '180', '--', *map(str, argv)]
        result = subprocess.run(command, cwd='/tmp', stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=200)
        write(a.output / 'controllers' / (label + '.stdout.bin'), result.stdout)
        write(a.output / 'controllers' / (label + '.stderr.bin'), result.stderr)
        t = json.loads((control / 'terminal.json').read_bytes())
        assert result.returncode == (0 if expected_exit == 0 else 1) and not result.stderr
        assert t['exit_code'] == expected_exit and t['stdout_eof'] and t['stderr_eof'] and not t['timed_out'] and t['stderr_bytes'] == 0
        for name in ('stdout', 'stderr'):
            assert pin((control / (name + '.bin')).read_bytes()) == {'bytes': t[name + '_bytes'], 'sha256': t[name + '_sha256']}
        children.append({'label': label, 'argv': list(map(str, argv)), 'terminal': t})

    # Execute the unchanged one-file materializer and its full AST inverse.
    M = a.output / 'materialization'
    for name in profile['modules']:
        write(M / 'baseline/heptatorch' / name, read(C / 'baseline/heptatorch' / name, restored))
    for name in ('materialize.py', 'Tensor-properties.py', 'warning-helper.py'):
        write(M / 'source' / name, read(source / name, restored))
    write(M / 'baseline-v2-profile.json', read(C / 'baseline-v2-profile.json', restored))
    child('source', [sys.executable, '-I', '-S', '-B', M / 'source/materialize.py'], 0)
    assert (M / 'delta/report.json').read_bytes() == read(C / 'delta/report.json', restored)
    for name in profile['modules']:
        assert (M / 'candidate-v1/heptatorch' / name).read_bytes() == read(C / 'candidate-v1/heptatorch' / name, restored)

    summaries = {}
    adaptations = []
    for variant, count, passed, fields in [('baseline', 1656, 8, 4059), ('candidate', 3790, 84, 11568)]:
        population = 'baseline-v2' if variant == 'baseline' else 'candidate-v1'
        raw_before = read(C / (population + '-profile.json'), restored)
        old = json.loads(raw_before)
        new = json.loads(raw_before)
        new['bindings'] = str(C / ('candidate-v1/heptatorch' if variant == 'candidate' else 'baseline/heptatorch'))
        for product in new['products'].values():
            product['path'] = str(B / Path(product['path']).name)
        inverse = json.loads(encoded(new))
        inverse['bindings'] = old['bindings']
        for key in inverse['products']:
            inverse['products'][key]['path'] = old['products'][key]['path']
        assert encoded(inverse) == raw_before
        adapted = a.output / 'profiles' / (variant + '.json')
        write(adapted, encoded(new))
        adaptations.append({'variant': variant, 'before': pin(raw_before), 'after': pin(encoded(new)), 'only_binding_and_product_paths': True, 'whole_file_inverse': True})
        replay = a.output / (variant + '-wire')
        child(variant + '-wire', [sys.executable, '-I', '-S', '-B', source / 'run.py', '--profile', adapted, '--plan', fixture, '--observer', source / 'observer.py', '--output', replay, '--replay', N / population], 0)
        replay_report = json.loads((replay / 'report.json').read_bytes())
        assert replay_report['sessions'] == replay_report['cases'] == 84 and replay_report['frames'] == count
        assert replay_report['all_sessions_clean'] and replay_report['all_inputs_unchanged'] and not replay_report['native_executed'] and not replay_report['Torch_executed']
        assert (replay / 'case-results.json').read_bytes() == read(N / population / 'case-results.json', restored)
        comparison = a.output / (variant + '-comparison')
        child(variant + '-compare', [sys.executable, '-I', '-S', '-B', source / 'compare.py', '--reference', T / 'actual-v1', '--native', replay, '--plan', fixture, '--output', comparison], 0 if passed == 84 else 1)
        for name in ('report.json', 'case-comparisons.json'):
            assert (comparison / name).read_bytes() == read(V / (variant + '-comparison-v1') / name, restored)
        comparison_report = json.loads((comparison / 'report.json').read_bytes())
        assert comparison_report['passed'] == passed and comparison_report['compared_fields'] == fields
        summaries[variant] = {'cases': 84, 'frames': count, 'passed': passed, 'compared_fields': fields, 'historical_comparison_bytes_identical': True}

    for ledger in (public, restored):
        for name, before in list(ledger.items()):
            read(Path(name), ledger)
            assert ledger[name] == before
    write(a.output / 'public-inputs-after.json', encoded(public))
    write(a.output / 'restored-inputs-after.json', encoded(restored))
    write(a.output / 'profile-inverses.json', encoded(adaptations))
    write(a.output / 'children.json', encoded(children))
    report = {'status': 'PASS_COMPLETE_RESTORE_SOURCE_AND_TRANSPOSE84_REPLAY',
              'public_files': len(public), 'original_files': len(index['files']), 'original_bytes': index['bytes'],
              'archive': seal['archive'], 'full_container_single_EOF_CRC64': True,
              'all_original_members_bytes_modes_verified': True, 'fresh_restore_identity_recorded': True,
              'source_whole_file_and_all_other_old_AST_inverses': True,
              'summaries': summaries, 'historical_Torch_cases': 84, 'native_sessions_replayed': 168,
              'native_frames_replayed': 5446, 'all_public_and_restored_inputs_unchanged': True,
              'new_native_execution': False, 'new_Torch_execution': False, 'new_compiler_execution': False,
              'source33': False, 'original35': False, 'default_changed': False,
              'integration_only_tensor_transpose_increment': list(PRODUCTION),
              'frozen_main12_nn': '10e555684a36a5ecce5f4e31eff364c2745bffdaed9bfbf434caf9f3da36b263',
              'preserve_live_nn_and_hooks': True,
              'elapsed_seconds': time.monotonic() - start}
    write(a.output / 'report.json', encoded(report))
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
