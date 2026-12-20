"""Restore complete originals and replay complete typed writer inventories unchanged."""
from pathlib import Path, PurePosixPath
import argparse
import base64
import gzip
import hashlib
import json
import lzma
import os
import re
import subprocess
import sys
import tarfile
import time

HERE = Path(__file__).resolve().parent


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + '\n')


def safe(name):
    p = PurePosixPath(name)
    assert not p.is_absolute() and '..' not in p.parts and p.as_posix() == name
    return p


def run(out, label, argv):
    request = dict(argv=argv, timeout_seconds=1200, native_executed=False)
    dump(out / (label + '-request.json'), request)
    started = time.monotonic()
    timed_out = False
    with (out / (label + '.stdout')).open('xb') as stdout:
        with (out / (label + '.stderr')).open('xb') as stderr:
            child = subprocess.Popen(argv, cwd='/', stdout=stdout, stderr=stderr)
            try:
                code = child.wait(timeout=1200)
            except subprocess.TimeoutExpired:
                timed_out = True
                child.kill()
                code = child.wait()
    result = dict(exit_code=code, timed_out=timed_out,
                  elapsed_seconds=time.monotonic() - started,
                  stdout=pin((out / (label + '.stdout')).read_bytes()),
                  stderr=pin((out / (label + '.stderr')).read_bytes()))
    dump(out / (label + '-terminal.json'), result)
    assert code == 0 and not timed_out and result['stderr']['bytes'] == 0
    return result


def compare_gzip(left, right, identity):
    h = hashlib.sha256()
    count = 0
    with gzip.open(left, 'rb') as a, gzip.open(right, 'rb') as b:
        while True:
            x = a.read(65536)
            y = b.read(65536)
            assert x == y
            if not x:
                break
            h.update(x)
            count += len(x)
    assert dict(bytes=count, sha256=h.hexdigest()) == identity


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    assert __debug__
    started = time.monotonic()
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    config = json.loads((HERE / 'container.json').read_text())
    assert config['schema'] == 'heptatorch.ng-protected-writers-complete-container.v1'
    archive = out / 'complete-originals.tar.xz'
    h = hashlib.sha256()
    count = 0
    with archive.open('xb') as target:
        for row in config['parts']:
            safe(row['path'])
            encoded = (HERE / row['path']).read_bytes()
            assert pin(encoded) == row['encoded']
            raw = base64.b64decode(encoded, validate=True)
            assert pin(raw) == row['decoded']
            target.write(raw)
            h.update(raw)
            count += len(raw)
    assert dict(bytes=count, sha256=h.hexdigest()) == config['archive']
    dec = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    raw_h = hashlib.sha256()
    raw_count = 0
    with archive.open('rb') as source:
        while chunk := source.read(65536):
            assert not dec.eof
            clear = dec.decompress(chunk)
            raw_h.update(clear)
            raw_count += len(clear)
            assert not dec.unused_data
    assert dec.eof and dec.check == lzma.CHECK_CRC64
    restored = out / 'restored'
    restored.mkdir()
    index = None
    seen = set()
    total = 0
    with tarfile.open(archive, 'r|xz') as stream:
        for member in stream:
            assert member.isfile()
            raw = stream.extractfile(member).read()
            if index is None:
                assert member.name == 'index.json' and pin(raw) == config['index']
                index = json.loads(raw)
                (out / 'index.json').write_bytes(raw)
                assert index['schema'] == 'heptatorch.ng-protected-writers-complete-originals.v1'
                assert index['native_executed'] is False
                assert index['source33_qualified'] is False
                paths = [row['path'] for row in index['members']]
                assert len(paths) == len(set(paths)) == config['members']
                objects = {}
                for row in index['members']:
                    safe(row['path'])
                    assert 0 <= row['mode'] <= 511
                    objects.setdefault(row['sha256'], []).append(row)
                assert len(objects) == config['unique_objects']
                continue
            assert member.name.startswith('objects/')
            digest = member.name[8:]
            assert re.fullmatch('[0-9a-f]{64}', digest)
            assert digest in objects and digest not in seen
            assert hashlib.sha256(raw).hexdigest() == digest
            seen.add(digest)
            for row in objects[digest]:
                assert pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}
                dst = restored / row['path']
                dst.parent.mkdir(parents=True, exist_ok=True)
                with dst.open('xb') as target:
                    target.write(raw)
                os.chmod(dst, row['mode'])
                assert dst.read_bytes() == raw
                assert dst.stat().st_mode & 511 == row['mode']
                total += len(raw)
    assert index is not None and seen == set(objects)
    assert total == config['logical_bytes'] == index['logical_bytes']
    aliases = {}
    for row in index['members']:
        identity = {k: row[k] for k in ('bytes', 'sha256', 'mode')}
        for name in row['original_paths']:
            assert name not in aliases or aliases[name] == identity
            aliases[name] = identity
    assert index['registered_reports'] == config['registered_reports']
    registered = {}
    for name in config['registered_reports']:
        safe(name)
        report = json.loads((restored / name).read_text())
        for path, identity in report['inputs'].items():
            assert path not in registered or registered[path] == identity
            assert aliases[path] == identity
            registered[path] = identity
    assert len(registered) == config['registered_inputs'] == index['registered_inputs']
    for directory in ('source',):
        for source in sorted((HERE / directory).glob('*.py')):
            assert source.read_bytes() == (restored / 'work' / directory / source.name).read_bytes()
    for name in ('run_inventory.py', 'run_origins.py', 'execute.py'):
        assert (HERE / name).read_bytes() == (restored / 'work' / name).read_bytes()
    replay = None
    if args.replay:
        common = ['--artifact', str(restored / 'work/inputs/native'),
                  '--source', str(restored / 'work/source')]
        replay = {}
        for label, script in (('inventory', 'run_inventory.py'), ('origins', 'run_origins.py')):
            argv = [sys.executable, '-I', '-B', str(restored / 'work' / script)] + common
            if label == 'origins':
                argv += ['--previous', str(out / 'inventory-replay')]
            argv += ['--output', str(out / (label + '-replay'))]
            replay[label] = run(out, label, argv)
            old_phase = 'inventory' if label == 'inventory' else 'origin'
            old = restored / 'work' / (old_phase + '-process-v1/actual')
            original = json.loads((old / 'report.json').read_text())
            for row in original['artifacts'].values():
                compare_gzip(out / (label + '-replay') / row['path'], old / row['path'], row['original'])
        controls = (out / 'origins-replay/controls/report.json').read_bytes()
        assert controls == (restored / 'work/origin-process-v1/actual/controls/report.json').read_bytes()
        assert json.loads(controls)['status'] == 'PASS_ALL_18_TYPED_ORIGIN_AND_LINKAGE_CONTROLS'
        replay['all_nine_complete_outputs_and_18_control_report_byte_identical'] = True
    report = dict(status='PASS_COMPLETE_CUSTODY_AND_WRITER_CENSUS_REPLAY' if replay else 'PASS_COMPLETE_CUSTODY',
                  members=len(index['members']), logical_bytes=total,
                  unique_objects=len(objects), registered_inputs=len(registered),
                  archive=config['archive'], raw_tar=dict(bytes=raw_count, sha256=raw_h.hexdigest()),
                  single_crc64_xz=True, replay=replay, native_executed=False,
                  source33_qualified=False, elapsed_seconds=time.monotonic() - started)
    dump(out / 'report.json', report)
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
