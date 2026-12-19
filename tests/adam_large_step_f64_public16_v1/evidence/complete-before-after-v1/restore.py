#!/usr/bin/env python3
"""Restore all pinned records from adjacent parts using bounded-memory streams."""
import argparse,gzip,hashlib,json,shutil,tarfile
from pathlib import Path,PurePosixPath
def identity(path):
    h=hashlib.sha256();n=0
    with path.open('rb') as f:
        for b in iter(lambda:f.read(262144),b''):n+=len(b);h.update(b)
    return dict(bytes=n,sha256=h.hexdigest())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    here=Path(__file__).resolve().parent;index=json.loads((here/'archive-index.json').read_bytes())
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    archive=out/'complete.tar.gz'
    with archive.open('xb') as dst:
        for row in index['parts']:
            name=PurePosixPath(row['path']);assert len(name.parts)==1 and str(name)==row['path']
            source=here/str(name);assert source.is_file() and not source.is_symlink()
            assert identity(source)=={k:row[k] for k in ('bytes','sha256')}
            with source.open('rb') as f:shutil.copyfileobj(f,dst,262144)
    assert identity(archive)==index['archive']
    manifest=json.loads((here/'manifest.json').read_bytes());bysha={}
    for row in manifest['files']:
        name=PurePosixPath(row['path']);assert name.is_absolute() and '..' not in name.parts
        target=out/'files'/str(name).lstrip('/');assert target.resolve().is_relative_to(out)
        bysha.setdefault(row['sha256'],[]).append((target,row))
    seen=set()
    with gzip.open(archive,'rb') as gz:
        with tarfile.open(fileobj=gz,mode='r|') as tar:
            for member in tar:
                assert member.isfile() and member.uid==member.gid==member.mtime==0
                if member.name=='manifest.json':
                    assert tar.extractfile(member).read()==(here/'manifest.json').read_bytes();continue
                assert member.name.startswith('blobs/')
                sha=member.name[6:];assert sha in bysha and sha not in seen;seen.add(sha)
                targets=bysha[sha];first,row=targets[0];first.parent.mkdir(parents=True,exist_ok=True)
                with tar.extractfile(member) as source,first.open('xb') as dst:shutil.copyfileobj(source,dst,262144)
                assert identity(first)=={k:row[k] for k in ('bytes','sha256')}
                for path,r in targets:
                    assert r['bytes']==member.size
                    if path!=first:
                        path.parent.mkdir(parents=True,exist_ok=True);assert not path.exists();shutil.copyfile(first,path)
                    path.chmod(int(r['mode'],8))
        for _ in iter(lambda:gz.read(262144),b''):pass
    assert seen==set(bysha) and len(manifest['files'])==index['whole_files']
    report=dict(status='PASS_ALL_ORIGINAL_BYTES_AND_MODES_RESTORED',files=len(manifest['files']),unique_blobs=len(seen),archive=index['archive'],output=str(out))
    (out/'restoration.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
