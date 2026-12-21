"""Restore this complete DAG capsule using only exact, checked public archive parts."""
import argparse
import base64
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def physical(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink()
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def restore(packet, output):
    output.mkdir(parents=True, exist_ok=False)
    inputs = {}
    def read(path):
        before = physical(path); raw = path.read_bytes(); assert physical(path) == before
        inputs[str(path)] = {'physical': before, **pin(raw)}
        return raw
    read(Path(__file__).resolve())
    index = json.loads(read(packet/'archive/index.json'))
    pieces = []
    for row in index['parts']:
        raw = read(packet/row['path']); assert pin(raw) == {k:row[k] for k in ('bytes','sha256')}
        assert raw.endswith(b'\n')
        decoded = base64.b64decode(raw[:-1], validate=True)
        assert len(decoded) == row['decoded_bytes']; pieces.append(decoded)
    compressed = b''.join(pieces); assert pin(compressed) == index['archive']
    restored = []
    with lzma.LZMAFile(io.BytesIO(compressed),'r') as decoded:
        with tarfile.open(fileobj=decoded,mode='r|') as archive:
            iterator=iter(archive)
            first=next(iterator); assert first.name=='manifest.json' and first.isfile()
            manifest_raw=archive.extractfile(first).read(); assert pin(manifest_raw)==index['manifest']
            manifest=json.loads(manifest_raw); rows=manifest['files']
            assert len(rows)==index['files_count']==manifest['files_count']
            expected={row['member']:row for row in rows}; assert len(expected)==len(rows)
            for member in iterator:
                path=PurePosixPath(member.name)
                assert member.isfile() and not path.is_absolute() and '..' not in path.parts
                row=expected.pop(member.name); assert member.size==row['bytes'] and member.mode==row['mode']
                raw=archive.extractfile(member).read(); assert pin(raw)=={k:row[k] for k in ('bytes','sha256')}
                dest=output.joinpath(*path.parts);dest.parent.mkdir(parents=True,exist_ok=True)
                with dest.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
                dest.chmod(row['mode'])
                assert pin(dest.read_bytes())=={k:row[k] for k in ('bytes','sha256')}
                restored.append({'member':member.name,'original':row,'restored_physical':physical(dest)})
            assert not expected
    assert sum(row['original']['bytes'] for row in restored)==index['file_bytes']
    for path,row in inputs.items():
        assert physical(Path(path))==row['physical'] and pin(Path(path).read_bytes())=={k:row[k] for k in ('bytes','sha256')}
    report={'status':'PASS_COMPLETE_DAG_CAPSULE_RESTORE','files':len(restored),'bytes':index['file_bytes'],
            'restored':restored,'inputs':inputs,'all_public_inputs_unchanged':True,
            'original_physical_identity_inherited':False,'native_executed':False,'compiler_executed':False,
            'torch_executed':False,'source33_qualified':False,'original35_qualified':False}
    raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
    with (output/'restore-report.json').open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    return report


def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    report=restore(Path(__file__).resolve().parent,args.output)
    print(json.dumps({k:report[k] for k in ('status','files','bytes','original_physical_identity_inherited')}))


if __name__=='__main__':main()
