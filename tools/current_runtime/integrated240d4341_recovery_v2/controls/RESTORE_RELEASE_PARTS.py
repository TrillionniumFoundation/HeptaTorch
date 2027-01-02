#!/usr/bin/env python3
"""Reconstruct the published release transport from its retained exact ZIP."""
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import stat
import time
import base64

B = Path('/workspace/library-files/heptatorch-execution-cp175/root-integrated-runtime-v7')
CARRIER = Path('/tmp/heptatorch-root-240d-recovery-v2/release-carrier')
ARCHIVE = B / 'offline-release-v2/durable-release.zip'

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def physical(path):
    assert not any(p.is_symlink() for p in (path,*path.parents))
    s=path.stat();assert stat.S_ISREG(s.st_mode)
    return {k:str(getattr(s,'st_'+k)) for k in ('dev','ino','mode','nlink','size','mtime_ns','ctime_ns')}

def main():
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20))
    signal.alarm(15);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
    before=physical(ARCHIVE);body=ARCHIVE.read_bytes();assert physical(ARCHIVE)==before
    assert len(body)==9429737 and hashlib.sha256(body).hexdigest()=='dd227050de2b2e472d916b83110b8891bb470669fcffd693897ad7bcba15f62b'
    mp=CARRIER/'MANIFEST.json';mbefore=physical(mp);mraw=mp.read_bytes()
    assert len(mraw)==61688 and hashlib.sha256(mraw).hexdigest()=='09d78b1aa238da321bd1842a52ce8ae69a6e5c52ce87916082128d60a5243022'
    m=json.loads(mraw);assert m['file_count']==132 and m['source_file_count']==113 and m['client_file_count']==16
    assert len(m['parts'])==48 and m['archive']=={k:pin(body)[k] for k in ('bytes','sha256')}
    rows=[];offset=0
    for n,row in enumerate(m['parts']):
        assert row['path']=='parts/part-%04d.json'%n and row['offset']==offset
        chunk=body[offset:offset+196608]
        assert row['decoded']=={k:pin(chunk)[k] for k in ('bytes','sha256')}
        obj=dict(schema='heptatorch.offline-release-part.v1',archive_sha256=m['archive']['sha256'],
                 offset=offset,decoded=row['decoded'],base64=base64.b64encode(chunk).decode())
        raw=(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
        assert pin(raw)=={k:row[k] for k in ('bytes','sha256','git_blob_sha')}
        path=CARRIER/row['path'];path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as f:assert f.write(raw)==len(raw)
        assert path.read_bytes()==raw
        rows.append(dict(path=str(path),**pin(raw),physical_decimal=physical(path)))
        offset+=len(chunk)
    assert offset==len(body) and physical(ARCHIVE)==before and ARCHIVE.read_bytes()==body
    assert physical(mp)==mbefore and mp.read_bytes()==mraw
    report=dict(schema='heptatorch.240d.release-carrier.recovery.v1',status='PASS_ALL48_PUBLISHED_PARTS_EXACT',
                archive=pin(body),manifest=pin(mraw),parts=rows,source_archive_unchanged=True,
                original_physical_identity_inherited=False,native_or_Torch_or_compiler_executed=False,
                CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
    raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with Path('/tmp/heptatorch-root-240d-recovery-v2/controls/RELEASE_CARRIER_RESTORATION.json').open('xb') as f:assert f.write(raw)==len(raw)
    print(json.dumps(dict(status=report['status'],parts=len(rows),report=pin(raw),CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'])))
    signal.alarm(0)

if __name__=='__main__':main()
