#!/usr/bin/env python3
"""Restore the exact complete F64 review sources, preserving the separate fixed binary archive."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import stat
import zlib

def need(ok,message):
    if not ok:raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),'ordinary complete carrier input')
    raw=path.read_bytes();b=path.lstat()
    sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
    need(sig(a)==sig(b)and len(raw)==a.st_size,'full stable carrier input')
    return raw

def unique(pairs):
    d={}
    for k,v in pairs:
        need(k not in d,'duplicate source member')
        d[k]=v
    return d

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--carrier',type=Path,required=True)
    p.add_argument('--original-binary-archive',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    c=json.loads(read(a.carrier),object_pairs_hook=unique)
    need(c['schema']=='heptatorch.f64-view2077.zlib-source-carrier.v1'and c['text_files']==86,'full86 carrier schema')
    compressed=base64.b64decode(c['base64'],validate=True)
    need(pin(compressed)==c['zlib_identity'],'whole compressed stream identity')
    size=c['raw_identity']['bytes']
    need(type(size)is int and 0<size<=64*1024*1024,'bounded complete source payload')
    d=zlib.decompressobj();raw=d.decompress(compressed,size+1)
    need(len(raw)==size and d.eof and not d.unused_data and not d.unconsumed_tail
         and pin(raw)==c['raw_identity'],'whole bounded complete source stream')
    payload=json.loads(raw,object_pairs_hook=unique)
    need(payload['schema']=='heptatorch.f64-view2077.complete86-utf8-source-carrier.v1'
         and len(payload['files'])==86 and payload['binary_original_inputs']==c['binary_inputs']
         and len(c['binary_inputs'])==1,'all original source and binary input declarations')
    binary=read(a.original_binary_archive)
    name,expected=next(iter(c['binary_inputs'].items()))
    need(name=='evidence/combined2044-native-v1/combined2044-complete.tar.xz'
         and pin(binary)==expected,'entire unchanged original compressed tool archive')
    output=Path(os.path.abspath(a.output))
    need(output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink(),
         'new independent restore namespace')
    output.mkdir(mode=0o700)
    entries={name:binary}
    entries.update({k:v.encode('utf-8')for k,v in payload['files'].items()})
    need(len(entries)==87,'whole finite87 restore population')
    inventory={}
    for relative,data in sorted(entries.items()):
        need(not Path(relative).is_absolute()and '..'not in Path(relative).parts,'safe exact relative source path')
        dst=output/relative;dst.parent.mkdir(parents=True,exist_ok=True)
        fd=os.open(dst,os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_WRONLY,0o644)
        with os.fdopen(fd,'wb')as f:os.fchmod(f.fileno(),0o644);f.write(data)
        need(read(dst)==data and dst.lstat().st_nlink==1
             and stat.S_IMODE(dst.stat().st_mode)==0o644,'whole fresh regular source')
        inventory[relative]=pin(data)
    need({x.relative_to(output).as_posix()for x in output.rglob('*')if not x.is_dir()}==set(entries),
         'complete finite restore with no extra leaf')
    print(json.dumps(dict(status='PASS_COMPLETE86_TEXT_AND_ONE_BINARY_SOURCE_RESTORE',files=87,
                         carrier=pin(read(a.carrier)),input_payload=pin(raw),files_identity=inventory,
                         native_executed=False,Torch_executed=False),sort_keys=True),flush=True)
    return 0

if __name__=='__main__':
    raise SystemExit(main())
