#!/usr/bin/env python3
"""Exercise PAX/ZIP preservation and real corruption rejection; no native tests."""
import argparse
import gzip
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import zipfile

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    assert not a.output.exists() and __debug__
    a.output.mkdir(parents=True)
    root = a.output / 'original'
    root.mkdir()
    (root / 'empty').mkdir()
    (root / 'binary:data.bin').write_bytes(bytes(range(256)) + b'\x00\xff')
    (root / 'binary:data.bin').chmod(0o751)
    (root / '.hidden').write_bytes(b'complete hidden original\n')
    (root / 'link').symlink_to('binary:data.bin')
    scripts = Path(__file__).resolve().parent
    result = subprocess.run([sys.executable, '-I', '-S', '-B', str(scripts / 'package_evidence_v1.py'),
        '--root', str(root), '--output', str(a.output / 'evidence.tar.gz')], capture_output=True)
    (a.output / 'packager.stdout.bin').write_bytes(result.stdout)
    (a.output / 'packager.stderr.bin').write_bytes(result.stderr)
    assert result.returncode == 0 and result.stderr == b''
    package = json.loads((a.output / 'evidence.tar.gz.verification.json').read_bytes())
    spec = importlib.util.spec_from_file_location('artifact_reader', scripts / 'read_composed2506_artifact_v1.py')
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    source = {name: (a.output / name).read_bytes() for name in reader.NAMES}

    def wrapped(name, inner):
        path = a.output / (name + '.zip')
        with zipfile.ZipFile(path, 'x', compression=zipfile.ZIP_STORED) as z:
            for key, value in source.items():
                z.writestr(key, inner if key == 'evidence.tar.gz' else value)
        return path

    good = wrapped('original', source['evidence.tar.gz'])
    manifest, selected, census = reader.read_archive(good, package, {'.hidden', 'binary:data.bin'})
    assert selected['binary:data.bin'] == (root / 'binary:data.bin').read_bytes()
    assert manifest['binary:data.bin']['mode'] == 0o751
    assert manifest['link']['type'] == 'symlink' and manifest['link']['target'] == 'binary:data.bin'
    assert manifest['empty']['type'] == 'directory' and manifest['.hidden']['type'] == 'file'
    raw = gzip.decompress(source['evidence.tar.gz'])
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:') as tar:
        offset = tar.getmember('binary:data.bin').offset_data
    changed = bytearray(raw)
    changed[offset] ^= 1
    damaged_data = wrapped('changed-original-byte', gzip.compress(bytes(changed)))
    mode_buffer = io.BytesIO()
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:') as before, tarfile.open(fileobj=mode_buffer, mode='w:', format=tarfile.PAX_FORMAT) as after:
        for member in before:
            if member.name == 'binary:data.bin':
                member.mode = 0o750
            after.addfile(member, before.extractfile(member) if member.isfile() else None)
    damaged_mode = wrapped('changed-original-mode', gzip.compress(mode_buffer.getvalue()))
    truncated = wrapped('truncated-gzip-footer', source['evidence.tar.gz'][:-8])
    failures = []
    for name, path in [('byte', damaged_data), ('mode', damaged_mode), ('gzip-footer', truncated)]:
        try:
            reader.read_archive(path, package)
        except (ValueError, EOFError, OSError, tarfile.TarError, zipfile.BadZipFile) as error:
            failures.append({'control': name, 'type': type(error).__name__, 'message': str(error)})
        else:
            raise AssertionError('corrupt archive accepted: ' + name)
    assert all('all original bytes, mode and link' in x['message'] for x in failures[:2])
    assert failures[2]['type'] == 'EOFError'
    report = {'schema': 'heptatorch.composed2506.archive-reader-fixture.v1',
        'status': 'PASS_COMPLETE_PAX_ZIP_FIXTURE_AND_THREE_CORRUPTION_REJECTIONS',
        'census': census, 'controls': failures, 'reader': reader.identity(scripts / 'read_composed2506_artifact_v1.py'),
        'native_or_torch_executed': False, 'runtime_qualification_added': False}
    reader.save(a.output / 'report.json', report)
    print(json.dumps(report, sort_keys=True))

if __name__ == '__main__':
    main()
