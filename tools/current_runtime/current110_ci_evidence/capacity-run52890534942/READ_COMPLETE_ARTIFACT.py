#!/usr/bin/env python3
"""Read every member of the fixed successful capacity artifact without extracting code."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import zipfile

SOURCE = Path('/tmp/heptatorch-capacity-success-52890534942/complete.zip')
OUTPUT = Path('/workspace/heptatorch-capacity-success-review-v1')
EXPECTED = {'bytes': 49127382, 'sha256': '6e18088757d129118055712b0e85d0fb274b2a323d59cfdf5753d76732a29162'}
STAGES = ('source', 'toolchain', 'native', 'machine', 'capacity-semantics', 'capacity-prepare', 'capacity-native', 'capacity-machine', 'capacity-readback')

def pin(data):
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

def save(name, raw):
    target = OUTPUT / name
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        assert target.read_bytes() == raw
    else:
        with target.open('xb') as stream:
            stream.write(raw)
    return {'path': name, **pin(raw)}

def main():
    data = SOURCE.read_bytes()
    assert pin(data) == EXPECTED
    selected = {f'{stage}/{name}' for stage in STAGES for name in ('REPORT.json', 'OBSERVED_LIMITS.json', 'CHILD.json', 'REQUEST.json', 'child.stdout', 'child.stderr')}
    selected.update(f'{stage}/result/REPORT.json' for stage in STAGES)
    selected.update({'capacity-semantics/result/RUNNER_REPORT.json', 'capacity-native/result/cold/build.json', 'native/result/cold/build.json', '_capacity-collection/REPORT.json', '_capacity-collection/COMPLETE_ARTIFACT_INVENTORY.json', '_capacity-collection/SERVICE_OBSERVATIONS_BEFORE.json', '_capacity-collection/SERVICE_OBSERVATIONS_AFTER.json'})
    members = []
    captured = []
    names = set()
    with zipfile.ZipFile(SOURCE) as archive:
        for info in archive.infolist():
            name = info.filename
            path = PurePosixPath(name)
            assert name not in names and not path.is_absolute() and '\\' not in name
            assert all(part not in ('', '.', '..') for part in name.rstrip('/').split('/'))
            assert str(path) == name.rstrip('/')
            names.add(name)
            mode = info.external_attr >> 16
            assert not stat.S_ISLNK(mode)
            if info.is_dir():
                continue
            assert not stat.S_IFMT(mode) or stat.S_ISREG(mode)
            digest = hashlib.sha256()
            count = 0
            collected = [] if name in selected else None
            with archive.open(info) as stream:
                while True:
                    chunk = stream.read(1048576)
                    if not chunk:
                        break
                    digest.update(chunk)
                    count += len(chunk)
                    if collected is not None:
                        collected.append(chunk)
            assert count == info.file_size
            members.append({'path': name, 'bytes': count, 'sha256': digest.hexdigest(), 'crc32': f'{info.CRC:08x}', 'compressed_bytes': info.compress_size})
            if collected is not None:
                captured.append(save('actual/' + name, b''.join(collected)))
    value = {'schema': 'heptatorch.root.capacity-success-complete-artifact-read.v1', 'run': 52890534942, 'artifact_id': 18299112630, 'head': 'e87b1aa09c82c3008b2cc6cc9624d9a6e54caed8', 'zip': EXPECTED, 'file_count': len(members), 'uncompressed_bytes': sum(row['bytes'] for row in members), 'all_members_complete_CRC_and_SHA256_checked': True, 'members': members, 'captured_original_files': captured, 'captured_code_executed': False}
    save('COMPLETE_ARTIFACT.json', (json.dumps(value, sort_keys=True, indent=2) + '\n').encode())
    result = json.loads((OUTPUT / 'actual/capacity-readback/result/REPORT.json').read_bytes())
    print(json.dumps({'file_count': len(members), 'uncompressed_bytes': value['uncompressed_bytes'], 'captured_original_files': len(captured), 'complete_readback_result': result}, sort_keys=True))

if __name__ == '__main__':
    main()
