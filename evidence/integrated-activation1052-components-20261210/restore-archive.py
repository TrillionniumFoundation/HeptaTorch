#!/usr/bin/env python3
"""Restore all original regular files from a verified component evidence archive."""
import argparse, hashlib, json, os
from pathlib import Path
import shutil, tarfile

def sha(raw): return hashlib.sha256(raw).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive',type=Path,required=True)
    p.add_argument('--expected-archive-sha256',required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    with a.archive.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==a.expected_archive_sha256
    assert not a.output.exists()
    a.output.mkdir(parents=True)
    blobs=a.output/'content'; blobs.mkdir()
    manifest=None; observed={}
    with tarfile.open(a.archive,mode='r:xz') as archive:
        for member in archive:
            assert member.isfile() and member.name not in observed
            raw=archive.extractfile(member).read()
            assert len(raw)==member.size
            observed[member.name]=dict(bytes=len(raw),sha256=sha(raw))
            if member.name=='file-manifest.json':
                manifest=json.loads(raw)
                (a.output/'file-manifest.json').write_bytes(raw)
            elif member.name=='restore.py':
                assert raw==Path(__file__).read_bytes()
            else:
                parts=Path(member.name).parts
                assert len(parts)==2 and parts[0]=='blobs' and len(parts[1])==64
                assert set(parts[1])<=set('0123456789abcdef') and sha(raw)==parts[1]
                with (blobs/parts[1]).open('xb') as out:out.write(raw)
    assert manifest is not None
    rows=manifest['files']; expected={row['sha256'] for row in rows}
    assert set(observed)=={'file-manifest.json','restore.py'}|{'blobs/'+x for x in expected}
    records=a.output/'records'; records.mkdir()
    for row in rows:
        name=Path(row['path'])
        assert not name.is_absolute() and '..' not in name.parts
        blob=blobs/row['sha256']; raw=blob.read_bytes()
        assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
        target=records/name; target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as out:out.write(raw)
        target.chmod(row['mode'])
        assert target.stat().st_nlink==1
    result=dict(status='RESTORED_EVERY_ORIGINAL_FILE_BYTE',files=len(rows),unique_blobs=len(expected),
                raw_bytes=sum(row['bytes'] for row in rows),native_executed=False,Torch_executed=False)
    (a.output/'restoration.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result))
if __name__=='__main__': main()
