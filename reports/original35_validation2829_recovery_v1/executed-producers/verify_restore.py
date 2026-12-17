from pathlib import Path, PurePosixPath
import gzip
import hashlib
import importlib.util
import json
import lzma
import os
import stat
import subprocess
import sys
import tarfile
import time
import zipfile

ROOT = Path(__file__).resolve().parent
BLOCK = 1024 * 1024

def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')

def hashed_file(path):
    h = hashlib.sha256()
    n = 0
    with path.open('rb') as f:
        while chunk := f.read(BLOCK):
            h.update(chunk)
            n += len(chunk)
    return dict(bytes=n, sha256=h.hexdigest())

index_path = ROOT / 'summary/summary/transport-index.json'
index = json.loads(index_path.read_text())
library = json.loads((ROOT / 'library-create.json').read_text())['structuredContent']['results']
all_rows = []
for page in ['downloads-01-03.json', 'downloads-04-06.json']:
    all_rows.extend(json.loads((ROOT / page).read_text()))
expected_artifacts = {r['delivery']['file_name']: r for r in all_rows}
part_receipts = {}
post = []
for row in library:
    assert row['status'] == 'succeeded'
    path = ROOT / row['file_name'] if 'Summary' in row['file_name'] else ROOT / 'artifacts' / row['file_name']
    for attr in row['xattrs']:
        os.setxattr(path, attr['name'], attr['value'].encode())
        assert os.getxattr(path, attr['name']) == attr['value'].encode()
    os.setxattr(path, 'user.library-file-id', row['library_file_id'].encode())
    assert os.getxattr(path, 'user.library-file-id').decode() == row['library_file_id']
    expected = ('6b5b1c3e19ac6600643d1beabf187a683142b84cbe4c4fc0b593ffd3d651bc51'
                if 'Summary' in row['file_name'] else expected_artifacts[row['file_name']]['digest'].removeprefix('sha256:'))
    actual = hashed_file(path)
    assert actual['bytes'] == row['file_size_bytes'] and actual['sha256'] == expected
    members = []
    with zipfile.ZipFile(path) as z:
        for item in z.infolist():
            assert not item.is_dir()
            with z.open(item) as member:
                h = hashlib.sha256()
                n = 0
                while chunk := member.read(BLOCK):
                    h.update(chunk)
                    n += len(chunk)
            assert n == item.file_size
            members.append(dict(path=item.filename, bytes=n, sha256=h.hexdigest(),
                                archive_mode=(item.external_attr >> 16) & 0xffff))
    if 'Summary' not in row['file_name']:
        number = int(row['file_name'].split('part-')[1][:2])
        prior = json.loads((ROOT / 'artifacts' / ('part-%02d-readback.json' % number)).read_text())
        assert [{k: m[k] for k in ['path', 'bytes', 'sha256']} for m in members] == prior['members']
        part_receipts[number] = (path, prior)
    post.append(dict(file_name=row['file_name'], library_file_id=row['library_file_id'], file_id=row['file_id'],
                     version=row['current_version_number'], **actual, xattrs_verified=True,
                     all_members_crc_sha_eof_verified=True, members=members))
save(ROOT / 'library-postsave-verification.json', dict(status='PASS_ALL_7_LIBRARY_FILES_FULL_POSTSAVE_READBACK', files=post))
print(json.dumps({'status': 'PASS_ALL_7_LIBRARY_FILES_FULL_POSTSAVE_READBACK', 'files': len(post),
                  'bytes': sum(x['bytes'] for x in post)}), flush=True)

archive_path = ROOT / 'complete-validation2829.tar.xz'
with archive_path.open('xb') as out:
    total = 0
    digest = hashlib.sha256()
    for part in index['parts']:
        assert part['offset'] == total
        path, receipt = part_receipts[part['index']]
        h = hashlib.sha256()
        n = 0
        with zipfile.ZipFile(path) as z, z.open(receipt['part_member']) as member:
            while chunk := member.read(BLOCK):
                n += len(chunk)
                h.update(chunk)
                digest.update(chunk)
                out.write(chunk)
        assert n == part['bytes'] and h.hexdigest() == part['sha256']
        total += n
assert total == index['archive']['bytes'] and digest.hexdigest() == index['archive']['sha256']
manifest_path = ROOT / 'summary/summary/frozen-validation-tree.json'
reader_path = ROOT / 'summary/summary/validation_inputs.py'
assert hashed_file(manifest_path)['sha256'] == '95f8b75a195b26c0cdb046d7eaa1b9f440d20e3c437b9fea9b067d5e7adac3fd'
assert hashed_file(reader_path)['sha256'] == '24ce4627ea27fbf4d299d71676a7e3253e5571ad9a77c301b55fe63c3b091c8a'
spec = importlib.util.spec_from_file_location('unchanged_original_validation_reader', reader_path)
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)
pins = reader.verify_manifest(json.loads(manifest_path.read_bytes()))
tree = ROOT / 'restored-fixed-validation'
tree.mkdir(exist_ok=False)
restored = {}
directories = set()
expected_directories = set()
for name in pins:
    expected_directories.update(str(p) for p in Path(name).parents)
with lzma.open(archive_path, 'rb') as compressed:
    with tarfile.open(fileobj=compressed, mode='r|') as archive:
        for member in archive:
            name = member.name
            path = PurePosixPath(name)
            assert name and not path.is_absolute() and '..' not in path.parts and str(path) == name
            if member.isdir():
                assert name in expected_directories and name not in directories
                directories.add(name)
                (tree / name).mkdir(parents=True, exist_ok=True)
                (tree / name).chmod(member.mode)
                continue
            assert member.isfile() and name in pins and name not in restored
            pin = pins[name]
            assert member.size == pin['size'] and member.mode == (int(pin['mode'], 8) & 0o777)
            target = tree / name
            assert target.parent.is_dir()
            h = hashlib.sha256()
            git = hashlib.sha1(b'blob ' + str(member.size).encode() + b'\0')
            n = 0
            with archive.extractfile(member) as stream, target.open('xb') as out:
                while chunk := stream.read(BLOCK):
                    n += len(chunk)
                    h.update(chunk)
                    git.update(chunk)
                    out.write(chunk)
            target.chmod(member.mode)
            assert n == pin['size'] and git.hexdigest() == pin['sha']
            actual = hashed_file(target)
            assert actual == dict(bytes=n, sha256=h.hexdigest())
            assert stat.S_IMODE(target.stat().st_mode) == member.mode
            restored[name] = dict(**actual, git_blob_sha1=git.hexdigest(), mode=member.mode)
    while compressed.read(BLOCK):
        pass
assert directories == expected_directories and set(restored) == set(pins)
assert len(restored) == 2829 and sum(x['bytes'] for x in restored.values()) == 708963896
hosted = json.loads(gzip.decompress((ROOT / 'summary/summary/complete-report.json.gz').read_bytes()))
assert restored == hosted['complete_archive_readback']['files']
print(json.dumps({'status': 'PASS_COMPLETE_ORIGINAL_TREE_RESTORED', 'files': len(restored),
                  'bytes': sum(x['bytes'] for x in restored.values()), 'archive_sha256': digest.hexdigest()}), flush=True)
process_dir = ROOT / 'original-reader-process'
process_dir.mkdir(exist_ok=False)
argv = [sys.executable, '-I', '-S', '-B', str(reader_path), '--fixture-source', str(tree),
        '--output', str(ROOT / 'original-reader-inventory.json')]
save(process_dir / 'request.json', dict(argv=argv, cwd=str(ROOT)))
started = time.monotonic()
process = subprocess.run(argv, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
(process_dir / 'stdout.bin').write_bytes(process.stdout)
(process_dir / 'stderr.bin').write_bytes(process.stderr)
save(process_dir / 'terminal.json', dict(exit_code=process.returncode, elapsed_seconds=time.monotonic()-started,
    stdout=dict(bytes=len(process.stdout), sha256=hashlib.sha256(process.stdout).hexdigest(), eof=True),
    stderr=dict(bytes=len(process.stderr), sha256=hashlib.sha256(process.stderr).hexdigest(), eof=True)))
assert process.returncode == 0 and not process.stderr
inventory = json.loads((ROOT / 'original-reader-inventory.json').read_bytes())
assert inventory['matched_files'] == 2829 and not inventory['missing'] and not inventory['mismatched']
result = dict(schema='heptatorch.original-validation2829.full-hosted-recovery.v1',
    status='PASS_COMPLETE_FIXED_ORIGINAL_TREE_AND_UNCHANGED_READER',
    files=restored, original_reader_inventory=inventory, all_modes_and_git_blobs_verified=True,
    complete_xz_checksum_and_EOF=True, archive=dict(bytes=total, sha256=digest.hexdigest()),
    Library_files=post, native_executed=False, Torch_executed=False, numerical_qualification_transferred=False)
save(ROOT / 'complete-restore-report.json', result)
raw=(ROOT/'complete-restore-report.json').read_bytes()
(ROOT/'complete-restore-report.json.gz').write_bytes(gzip.compress(raw,mtime=0))
print(json.dumps({'status':result['status'],'files':len(restored),'bytes':708963896,
                  'report_bytes':len(raw),'report_sha256':hashlib.sha256(raw).hexdigest(),
                  'restored_root':str(tree)}),flush=True)
