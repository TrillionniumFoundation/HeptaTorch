from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath
import hashlib
import json
import os
import stat
import sys
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parent
index = json.loads((ROOT / 'summary/summary/transport-index.json').read_text())
rows = json.loads(Path(sys.argv[1]).read_text())
download_root = ROOT / 'artifacts'
download_root.mkdir(exist_ok=True)

def digest_stream(stream):
    h = hashlib.sha256()
    n = 0
    while True:
        chunk = stream.read(1024 * 1024)
        if not chunk:
            break
        h.update(chunk)
        n += len(chunk)
    return n, h.hexdigest()

def one(row):
    number = int(row['name'].rsplit('-', 1)[1])
    expected = next(p for p in index['parts'] if p['index'] == number)
    path = download_root / row['delivery']['file_name']
    assert not path.exists()
    capacity = os.statvfs(download_root)
    assert capacity.f_bavail * capacity.f_frsize > 2 * row['size_in_bytes']
    with urllib.request.urlopen(row['delivery']['file_uri']['download_url'], timeout=45) as remote, path.open('xb') as out:
        h = hashlib.sha256()
        n = 0
        while True:
            chunk = remote.read(1024 * 1024)
            if not chunk:
                break
            n += len(chunk)
            assert n <= row['size_in_bytes']
            h.update(chunk)
            out.write(chunk)
    assert n == row['size_in_bytes']
    assert h.hexdigest() == row['digest'].removeprefix('sha256:')
    entries = []
    seen = set()
    matched = []
    with zipfile.ZipFile(path) as archive:
        for info in archive.infolist():
            name = PurePosixPath(info.filename)
            assert not name.is_absolute() and '..' not in name.parts
            assert info.filename not in seen
            seen.add(info.filename)
            mode = (info.external_attr >> 16) & 0xffff
            assert not stat.S_ISLNK(mode)
            if info.is_dir():
                continue
            with archive.open(info) as member:
                size, sha = digest_stream(member)
            assert size == info.file_size
            entries.append({'path': info.filename, 'bytes': size, 'sha256': sha})
            if name.name == expected['file']:
                assert size == expected['bytes'] and sha == expected['sha256']
                matched.append(info.filename)
    assert len(matched) == 1
    result = {'schema': 'heptatorch.original-validation2829.artifact-readback.v1',
              'status': 'PASS_WHOLE_ARTIFACT_AND_ALL_MEMBERS_SHA_CRC_EOF',
              'artifact_id': row['id'], 'artifact_name': row['name'],
              'file': str(path), 'bytes': n, 'sha256': h.hexdigest(),
              'part_index': number, 'part_member': matched[0], 'expected_part': expected,
              'members': entries, 'native_executed': False, 'Torch_executed': False,
              'numerical_qualification_transferred': False}
    (download_root / ('part-%02d-readback.json' % number)).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: result[k] for k in ['status', 'artifact_id', 'part_index', 'bytes', 'sha256', 'part_member']}), flush=True)
    return result

with ThreadPoolExecutor(max_workers=3) as pool:
    results = list(pool.map(one, rows))
print(json.dumps({'status': 'PASS_ALL_REQUESTED_PARTS', 'parts': len(results),
                  'bytes': sum(x['bytes'] for x in results)}), flush=True)
