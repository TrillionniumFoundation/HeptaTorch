"""Read every preserved public-entry output using explicit complete-byte recovery recipes."""
import argparse
import importlib.util
import json
import lzma
from pathlib import Path
import sys
import tarfile

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--base-restoration', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--restore-record', action='store_true')
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    spec = importlib.util.spec_from_file_location('depth2_public_restore_primitives', HERE / 'restore.py')
    R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
    out = a.output.resolve(); out.mkdir(parents=True, exist_ok=False)
    base = a.base_restoration.resolve(strict=True)
    manifest_path = HERE / 'public-execution.json'
    manifest = json.loads(manifest_path.read_bytes())
    assert manifest['schema'] == 'heptatorch.f64-depth2.public-execution.v1'
    inputs = {str(path): R.identity(path) for path in (manifest_path, HERE / 'restore.py', Path(__file__).resolve())}
    R.decode(manifest['index_parts'], manifest['compressed_index'], out / 'record-index.json.xz', inputs)
    raw = lzma.decompress((out / 'record-index.json.xz').read_bytes()); assert R.pin(raw) == manifest['index']
    index = json.loads(raw); assert index['schema'] == 'heptatorch.f64-depth2.public-execution-index.v1'
    base_index = base / 'original-index.json.xz'; inputs[str(base_index)] = R.identity(base_index)
    assert R.pin(lzma.decompress(base_index.read_bytes())) == index['base_index']
    rows = index['files']; assert len(rows) == manifest['files']
    assert sum(row['bytes'] for row in rows) == manifest['bytes']
    assert len({row['path'] for row in rows}) == len(rows)
    R.decode(manifest['parts'], manifest['archive'], out / 'record.cas.tar.xz', inputs)
    blobs = {}
    with lzma.open(out / 'record.cas.tar.xz', 'rb') as compressed:
        with tarfile.open(fileobj=compressed, mode='r|') as archive:
            for member in archive:
                assert member.isfile() and member.name.startswith('objects/') and member.mode == 0o644
                digest = member.name[8:]; assert len(digest) == 64 and digest not in blobs
                payload = archive.extractfile(member); assert payload is not None
                value = payload.read(); assert R.pin(value) == {'bytes': member.size, 'sha256': digest}
                blobs[digest] = value
        assert compressed.read() == b''
    assert len(blobs) == manifest['new_objects']
    used, originals, small = set(), [], {}
    for row in rows:
        R.relative(row['path']); recipe = row['recovery']; kind = recipe['kind']
        if kind == 'record-object':
            value = blobs[recipe['sha256']]; used.add(recipe['sha256'])
        else:
            if kind == 'base-file':
                path = base / 'originals' / R.relative(recipe['path'])
            elif kind == 'public-file':
                path = HERE / R.relative(recipe['path'])
            elif kind == 'base-archive':
                path = base / 'originals.cas.tar.xz'
            elif kind == 'base-index':
                path = base / 'original-index.json.xz'
            else:
                raise AssertionError(kind)
            before = R.identity(path); value = path.read_bytes(); assert before == R.identity(path)
            assert str(path) not in inputs or inputs[str(path)] == before
            inputs[str(path)] = before
        assert R.pin(value) == {key: row[key] for key in ('bytes', 'sha256')}
        assert row['mode'] == row['physical'][2] & 0o777 and row['bytes'] == row['physical'][4]
        if a.restore_record:
            target = out / 'originals' / R.relative(row['path']); R.save(target, value, row['mode'])
            originals.append({'path': row['path'], 'original_physical': row['physical'], 'restored': R.identity(target)})
        if row['path'].startswith(('controller/', 'output/processes/')) or row['path'] == 'output/report.json':
            small[row['path']] = value
    assert used == set(blobs)
    report = json.loads(small['output/report.json'])
    assert R.pin(small['output/report.json']) == manifest['entry']
    assert report['status'] == 'PASS_COMPLETE_BOUNDED_F64_DEPTH2_PUBLIC_REPLAY'
    assert (report['all_sessions'], report['all_frames'], report['cold_products'], report['cold_tools']) == (294, 9021, 66, 32)
    assert sum(p['sessions'] for p in report['populations']) == 294
    assert sum(p['frames'] for p in report['populations']) == 9021
    assert len(report['processes']) == 11
    stages = [name for name in small if name.startswith('output/processes/') and name.endswith('/terminal.json')]
    assert len(stages) == 11
    for name in ['controller/terminal.json', *stages]:
        terminal = json.loads(small[name]); folder = name.rsplit('/', 1)[0]
        assert terminal['exit_code'] == 0 and not terminal['timed_out']
        assert terminal['stdout_EOF'] and terminal['stderr_EOF']
        assert terminal['stdout'] == R.pin(small[folder + '/stdout.bin'])
        assert terminal['stderr'] == R.pin(small[folder + '/stderr.bin']) and terminal['stderr']['bytes'] == 0
    assert R.pin(small['controller/terminal.json']) == manifest['controller']
    assert inputs == {path: R.identity(Path(path)) for path in inputs}
    R.save(out / 'input-identities.json', R.enc(inputs))
    if a.restore_record:
        R.save(out / 'restored-identities.json', R.enc(originals))
    result = {'status': 'PASS_COMPLETE_PUBLIC_EXECUTION_RECORD', 'files': len(rows),
              'bytes': manifest['bytes'], 'new_objects': len(blobs), 'all_payloads_fully_read': True,
              'actual_entry_processes': 11, 'actual_entry_exit_code': 0, 'actual_entry_stderr_bytes': 0,
              'all_original_output_bytes_and_modes_recoverable': True,
              'old_physical_identity_not_transferred': True, 'base_inputs_physically_unchanged': True,
              'new_native_execution': False, 'new_compiler_execution': False, 'new_Torch_execution': False}
    R.save(out / 'report.json', R.enc(result)); print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
