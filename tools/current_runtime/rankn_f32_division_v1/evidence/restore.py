#!/usr/bin/env python3
"""Restore every original evidence byte and mode into an absent directory."""
import argparse
import hashlib
import json
import io
from pathlib import Path, PurePosixPath
import os
import tarfile

HERE=Path(__file__).resolve().parent


def need(ok,message):
    if not ok:
        raise ValueError(message)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    need(__debug__,'assertions required')
    manifest_raw=(HERE/'archive.json').read_bytes()
    index=json.loads(manifest_raw)
    parts=index['parts']
    need(len({p['path'] for p in parts})==len(parts) and bool(parts),'unique archive parts')
    part_bytes=[]
    for number,part in enumerate(parts):
        need(part['path']==index['archive']+f'.part{number:03d}','ordered archive part names')
        raw=(HERE/part['path']).read_bytes()
        need(len(raw)==part['bytes'] and hashlib.sha256(raw).hexdigest()==part['sha256'],'whole archive part identity')
        part_bytes.append(raw)
    need({p.name for p in HERE.glob(index['archive']+'.part*')}=={p['path'] for p in parts},'exact archive part population')
    archive_raw=b''.join(part_bytes)
    need(len(archive_raw)==index['archive_bytes']
         and hashlib.sha256(archive_raw).hexdigest()==index['archive_sha256'],'entire original archive identity')
    expected={row['path']:row for row in index['members']}
    need(len(expected)==len(index['members'])==index['files'],'unique complete original paths')
    for name,row in expected.items():
        path=PurePosixPath(name)
        need(not path.is_absolute() and '..' not in path.parts and str(path)==name,'relative regular member path')
        need(type(row['mode']) is int and row['mode'] & ~0o777==0,'ordinary original POSIX mode')
    args.output.mkdir(parents=True,exist_ok=False)
    seen=set();total=0
    with tarfile.open(fileobj=io.BytesIO(archive_raw),mode='r:xz') as source:
        for member in source:
            need(member.isfile() and member.name in expected and member.name not in seen,'one regular declared archive member')
            row=expected[member.name]
            need(member.size==row['bytes'] and member.mode==row['mode'],'original archive size and mode')
            stream=source.extractfile(member)
            raw=stream.read()
            need(len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],'original entire member bytes')
            path=args.output/member.name
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as target:target.write(raw)
            path.chmod(row['mode'])
            need(hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
                 and path.stat().st_mode & 0o777==row['mode'],'restored byte and mode identity')
            total+=len(raw);seen.add(member.name)
    need(seen==set(expected) and total==index['original_bytes'],'every original member restored')
    need((HERE/'archive.json').read_bytes()==manifest_raw
         and all((HERE/p['path']).read_bytes()==raw for p,raw in zip(parts,part_bytes)), 'archive inputs unchanged')
    report=dict(status='PASS_COMPLETE_DIVISION_ARCHIVE_RESTORATION',files=len(seen),original_bytes=total,
                archive_sha256=index['archive_sha256'],output=str(args.output.resolve()),
                all_original_bytes_and_modes_verified=True,native_executed=False,torch_executed=False)
    (args.output/'restoration.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps(report,sort_keys=True))


if __name__=='__main__':
    main()
