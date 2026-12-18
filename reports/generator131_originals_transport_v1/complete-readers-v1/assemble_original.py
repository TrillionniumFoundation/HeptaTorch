#!/usr/bin/env python3
"""Concatenate the fixed old prefix and exact, disjoint original tail intervals."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat

ORIGINALS={
 'original96':dict(bytes=17228048,sha256='47de50ee215b99696cff4a656bd5375e89cc7a8c4ed6836697f1b94973644e39',prefix_bytes=10076288,prefix_sha256='087a85e26b670e0105a309177d9a72a5d1768335ccad2a9b16a099b1468ed4fc'),
 'remaining35':dict(bytes=25427884,sha256='283e8b53b47ed981f535dec95e21c496ddbcfecdf0d286b4a2920feb11b9892a',prefix_bytes=10748288,prefix_sha256='c85e2c8ed71be8c990711562da6aac37a81ba351f6dc91186e6dcd6b983311eb'),
}

def need(v,m):
    if not v:raise RuntimeError(m)

def physical(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and p.resolve(strict=True)==p,'canonical single-link regular input')
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--tag',choices=ORIGINALS,required=True)
    p.add_argument('--prefix',type=Path,required=True)
    p.add_argument('--parts',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();want=ORIGINALS[a.tag]
    original_parts=a.parts.read_bytes();parts=json.loads(original_parts)
    need(type(parts)is list and len(parts)==(7 if a.tag=='original96' else 14),'complete original missing-tail interval population')
    rows=[dict(path=str(a.prefix),offset=0,bytes=want['prefix_bytes'],sha256=want['prefix_sha256'])]+parts
    h=hashlib.sha256();offset=0;seen=set();physical_rows=[]
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('xb') as target:
        for row in rows:
            source=Path(row['path']).absolute();before=physical(source)
            need(str(source) not in seen and type(row['offset'])is int and type(row['bytes'])is int
                 and row['offset']==offset and row['bytes']>0 and offset+row['bytes']<=want['bytes'],
                 'complete ordered distinct input span')
            seen.add(str(source));piece=hashlib.sha256();n=0
            git=hashlib.sha1(b'blob '+str(row['bytes']).encode()+b'\0')
            with source.open('rb') as f:
                while block:=f.read(1<<20):
                    n+=len(block);h.update(block);piece.update(block);git.update(block);target.write(block)
            need(n==row['bytes'] and piece.hexdigest()==row['sha256'] and physical(source)==before,
                 'every original span full SHA and stable physical identity')
            if 'git_sha' in row:need(git.hexdigest()==row['git_sha'],'every complete received tail Git object')
            physical_rows.append(dict(path=str(source),before=before,offset=offset,bytes=n,sha256=piece.hexdigest()))
            offset+=n
        target.flush();os.fsync(target.fileno())
    need(offset==want['bytes'] and h.hexdigest()==want['sha256'],'complete byte-identical original XZ')
    with a.output.open('rb') as f:need(hashlib.file_digest(f,'sha256').hexdigest()==want['sha256'],'entire assembled file readback')
    need(a.parts.read_bytes()==original_parts and all(physical(Path(r['path']))==r['before'] for r in physical_rows),
         'all source span identities and records unchanged')
    result=dict(status='PASS_ALL_ORIGINAL_COMPRESSED_ARCHIVE_BYTES_REASSEMBLED',tag=a.tag,path=str(a.output),
        bytes=offset,sha256=h.hexdigest(),input_spans=physical_rows,numerical_execution=False,
        archive_members_verified_by_this_stage=False)
    with a.output.with_suffix(a.output.suffix+'.assembly.json').open('x') as f:
        json.dump(result,f,sort_keys=True,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
    print(json.dumps(result,sort_keys=True),flush=True)

if __name__=='__main__':main()
