#!/usr/bin/env python3
"""Reassemble frozen Git carrier bytes and census every retained tar member; never execute."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path,PurePosixPath
import stat
import tarfile

def need(ok,message):
    if not ok:raise AssertionError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def ident(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(path):
    path=Path(path).absolute();before=path.lstat()
    need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1,'canonical single-link input')
    with path.open('rb') as f:
        need(ident(os.fstat(f.fileno()))==ident(before),'same input fd');raw=f.read()
        need(ident(os.fstat(f.fileno()))==ident(before),'stable input fd')
    need(ident(path.lstat())==ident(before) and len(raw)==before.st_size,'whole stable input')
    return raw

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--index',type=Path,required=True);p.add_argument('--index-sha256',required=True)
    p.add_argument('--objects',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();raw=read(a.index);need(sha(raw)==a.index_sha256,'exact immutable index')
    index=json.loads(raw);out=a.output.absolute()
    need(out.parent.resolve(strict=True)==out.parent and not out.exists(),'fresh canonical output')
    out.mkdir();archive=out/'retained.tar.xz';offset=0;full=hashlib.sha256();inputs={str(a.index):pin(raw)}
    with archive.open('xb') as target:
        for number,row in enumerate(index['parts']):
            path=a.objects/row['git_blob_sha1'];payload=read(path)
            need(pin(payload)=={k:row[k] for k in ('bytes','sha256','git_blob_sha1')},'entire actual Git carrier')
            item=json.loads(payload)
            need(number==row['index']==item['index'] and offset==row['offset']==item['offset'],'exact ordered nonoverlapping parts')
            content=base64.b64decode(item['base64'],validate=True)
            need(len(content)==row['raw_bytes']==item['bytes'] and sha(content)==row['raw_sha256']==item['sha256'],
                 'entire raw original archive interval')
            target.write(content);full.update(content);offset+=len(content);inputs[str(path)]=pin(payload)
        target.flush();os.fsync(target.fileno())
    need(offset==index['archive']['bytes'] and full.hexdigest()==index['archive']['sha256'],'exact whole original archive')
    members={};total=0
    with tarfile.open(archive,mode='r|xz') as tar:
        for info in tar:
            path=PurePosixPath(info.name)
            need(not path.is_absolute() and '..' not in path.parts and str(path)==info.name.rstrip('/')
                 and info.name not in members,'unique ordinary original archive member')
            need(info.isfile() or info.isdir(),'no alias or special member')
            row=dict(kind='file' if info.isfile() else 'directory',bytes=info.size,mode=info.mode)
            if info.isfile():
                h=hashlib.sha256();size=0
                with tar.extractfile(info) as f:
                    while block:=f.read(1<<20):h.update(block);size+=len(block)
                need(size==info.size,'complete original retained member');row['sha256']=h.hexdigest();total+=size
            members[info.name]=row
    for path,expected in inputs.items():need(pin(read(path))==expected,'all frozen transport inputs unchanged')
    result=dict(schema='heptatorch.narrow-copy60002.archive-readback.v1',status='PASS_COMPLETE_ARCHIVE_BYTES_AND_MEMBER_CENSUS',
        archive=index['archive'],member_count=len(members),regular_files=sum(x['kind']=='file' for x in members.values()),
        total_file_bytes=total,members=members,inputs=inputs,native_executed=False,Torch_executed=False,
        original_inode_identity_recreated=False,product_qualification_transferred=False)
    with (out/'report.json').open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
    print(json.dumps({k:result[k] for k in ('status','member_count','regular_files','total_file_bytes')},sort_keys=True))

if __name__=='__main__':main()
