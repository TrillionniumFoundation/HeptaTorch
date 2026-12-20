"""Restore or stream-verify the complete bounded F64 nested-view originals.

Only immutable regular files listed in the manifest are accepted. Verification
reads every compressed, tar, and member byte without expanding a second tree.
"""
import argparse
import base64
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class HashReader:
    def __init__(self, stream):
        self.stream = stream
        self.bytes = 0
        self.digest = hashlib.sha256()

    def read(self, size=-1):
        raw = self.stream.read(size)
        self.bytes += len(raw); self.digest.update(raw)
        return raw


def physical(path):
    before = path.stat()
    assert not path.is_symlink() and stat.S_ISREG(before.st_mode)
    return (before.st_dev,before.st_ino,before.st_mode,before.st_nlink,
            before.st_size,before.st_mtime_ns,before.st_ctime_ns)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--manifest',type=Path,default=HERE/'originals-manifest.json')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--output',type=Path)
    group.add_argument('--verify-only',action='store_true')
    parser.add_argument('--compare-root',type=Path)
    parser.add_argument('--compressed',type=Path,help='Use a complete preserved XZ instead of encoded part files')
    parser.add_argument('--report',type=Path,required=True)
    args = parser.parse_args()
    assert not args.report.exists()
    manifest = json.loads(args.manifest.read_bytes())
    assert manifest['schema']=='heptatorch.f64.nested.complete-originals.v1'
    if 'members_index' in manifest:
        assert 'members' not in manifest
        members = []
        for row in manifest['members_index']:
            relative = PurePosixPath(row['path'])
            assert not relative.is_absolute() and str(relative)==row['path'] and '..' not in relative.parts
            path = args.manifest.parent/row['path']
            before = physical(path); raw = path.read_bytes()
            assert physical(path)==before
            assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
            assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob']
            chunk = json.loads(raw)
            assert isinstance(chunk,list) and len(chunk)==row['rows']
            members.extend(chunk)
        assert len(members)==manifest['member_count']
        manifest['members'] = members
    if 'parts_index' in manifest:
        assert 'parts' not in manifest
        parts = []
        for row in manifest['parts_index']:
            relative = PurePosixPath(row['path'])
            assert not relative.is_absolute() and str(relative)==row['path'] and '..' not in relative.parts
            path = args.manifest.parent/row['path']
            before = physical(path); raw = path.read_bytes()
            assert physical(path)==before
            assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
            assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob']
            chunk = json.loads(raw)
            assert isinstance(chunk,list) and len(chunk)==row['rows']
            parts.extend(chunk)
        assert len(parts)==manifest['part_count']
        manifest['parts'] = parts
    compressed_physical = None
    if args.compressed is not None:
        compressed_physical = physical(args.compressed)
        packed = args.compressed.read_bytes()
        assert physical(args.compressed) == compressed_physical
        offset = 0
        for row in manifest['parts']:
            assert row['offset'] == offset
            decoded = packed[offset:offset+row['bytes']]
            encoded = base64.b64encode(decoded)+b'\n'
            assert len(decoded)==row['bytes'] and sha(decoded)==row['sha256']
            assert len(encoded)==row['encoded_bytes'] and sha(encoded)==row['encoded_sha256']
            assert hashlib.sha1(b'blob '+str(len(encoded)).encode()+b'\0'+encoded).hexdigest()==row['git_blob']
            offset += len(decoded)
        assert offset == len(packed)
    else:
        encoded_parts = []
        offset = 0
        for row in manifest['parts']:
            assert row['offset'] == offset
            part = args.manifest.parent/row['path']
            before = physical(part)
            raw = part.read_bytes()
            assert physical(part) == before
            assert len(raw)==row['encoded_bytes'] and sha(raw)==row['encoded_sha256']
            assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob']
            decoded = base64.b64decode(raw.strip(),validate=True)
            assert len(decoded)==row['bytes'] and sha(decoded)==row['sha256']
            encoded_parts.append(decoded)
            offset += len(decoded)
        packed = b''.join(encoded_parts)
        del encoded_parts
    assert len(packed)==manifest['compressed_bytes'] and sha(packed)==manifest['compressed_sha256']
    expected = {row['path']:row for row in manifest['members']}
    assert len(expected)==len(manifest['members'])
    if args.output is not None:
        assert not args.output.exists() and not args.output.is_symlink()
        args.output.mkdir(parents=True,exist_ok=False)
    observed, compared, seen = [], [], set()
    with lzma.LZMAFile(io.BytesIO(packed),'rb') as decoded:
        reader = HashReader(decoded)
        with tarfile.open(fileobj=reader,mode='r|') as archive:
            for item in archive:
                relative = PurePosixPath(item.name)
                assert item.isfile() and not item.issym() and not item.islnk()
                assert item.uid==item.gid==item.mtime==0 and item.uname==item.gname==''
                assert not relative.is_absolute() and str(relative)==item.name
                assert '..' not in relative.parts and item.name not in seen and item.name in expected
                row = expected[item.name];seen.add(item.name)
                assert item.size==row['bytes'] and item.mode==row['mode'] and item.mode & ~0o777==0
                source = archive.extractfile(item); assert source is not None
                output = None
                compare = None
                if args.output is not None:
                    target = args.output/item.name
                    target.parent.mkdir(parents=True,exist_ok=True)
                    output = target.open('xb')
                if args.compare_root is not None:
                    original = args.compare_root/item.name
                    before = physical(original)
                    assert stat.S_IMODE(before[2])==item.mode
                    compare = original.open('rb')
                digest = hashlib.sha256(); count = 0
                try:
                    while True:
                        chunk = source.read(1024*1024)
                        if not chunk:
                            break
                        digest.update(chunk); count += len(chunk)
                        if output is not None:
                            output.write(chunk)
                        if compare is not None:
                            assert compare.read(len(chunk))==chunk
                    if compare is not None:
                        assert compare.read(1)==b''
                finally:
                    source.close()
                    if output is not None:
                        output.flush();os.fsync(output.fileno());output.close()
                    if compare is not None:
                        compare.close()
                assert count==row['bytes'] and digest.hexdigest()==row['sha256']
                if args.output is not None:
                    target.chmod(item.mode)
                    after = physical(target)
                    assert after[3]==1 and after[4]==count and stat.S_IMODE(after[2])==item.mode
                if args.compare_root is not None:
                    assert physical(original)==before
                    compared.append(item.name)
                observed.append(dict(path=item.name,bytes=count,sha256=digest.hexdigest(),mode=item.mode))
        while reader.read(1024*1024):
            pass
        assert reader.bytes==manifest['tar_bytes'] and reader.digest.hexdigest()==manifest['tar_sha256']
    assert seen==set(expected) and observed==manifest['members']
    assert sum(row['bytes'] for row in observed)==manifest['original_bytes']
    if args.compressed is not None:
        assert physical(args.compressed)==compressed_physical
    report = dict(compressed_copy_physical=compressed_physical,
                  preservation_copies_do_not_inherit_producer_identity=True,
                  status='PASS_FULL_STREAMING_VERIFY' if args.verify_only else 'PASS_FULL_RESTORATION',
                  members=len(observed),original_bytes=manifest['original_bytes'],
                  tar_bytes=manifest['tar_bytes'],tar_sha256=manifest['tar_sha256'],
                  compressed_bytes=len(packed),compressed_sha256=sha(packed),
                  all_members_complete=True,all_modes_match=True,
                  compared_to_originals=len(compared),original_physical_identities_unchanged=bool(args.compare_root),
                  output=str(args.output.resolve()) if args.output is not None else None,
                  native_executed=False,source33_qualified=False,original35_qualified=False,
                  full_pytorch_rewrite_complete=False)
    with args.report.open('x') as stream:
        stream.write(json.dumps(report,indent=2,sort_keys=True)+'\n')
        stream.flush();os.fsync(stream.fileno())
    print(json.dumps(report,sort_keys=True))


if __name__=='__main__':
    main()

