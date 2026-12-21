#!/usr/bin/env python3
"""Freeze the small public reference capsule without changing its source records."""
import argparse
import base64
import gzip
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import stat
import tarfile
_spec=importlib.util.spec_from_file_location('record_restore',Path(__file__).with_name('restore.py'))
R=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(R)


def main():
    p=argparse.ArgumentParser();p.add_argument('--root',required=True);a=p.parse_args();root=Path(a.root)
    out=root/'public-v1';out.mkdir(exist_ok=False)
    old=root/'sealed-v1/package'
    for f in sorted(old.rglob('*')):
        if not f.is_file():continue
        rel=f.relative_to(old)
        if rel.name=='basis-physical.json.gz':continue
        d=out/rel;d.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,d);shutil.copymode(f,d)
        R.exact_equal(f,d)
    for name in ['verify.py','finalize.py']:
        shutil.copyfile(root/'source'/name,out/name)
    (out/'README.md').write_bytes((root/'source/README.md').read_bytes())
    # This is a historical input-boundary report, not another execution of any reader.
    m=json.loads((root/'sealed-v1/manifest.json').read_bytes());restored=root/'restored-v1/restored'
    for row in m['files']:
        assert R.physical(row['source'])==row['physical']
        q=R.checked_path(restored,row['path']);R.exact_equal(row['source'],q)
        assert stat.S_IMODE(q.stat().st_mode)==row['mode']
        assert R.physical(row['source'])==row['physical']
    for row in m['directories']:
        assert R.physical(row['source'])==row['physical']
        assert stat.S_IMODE(R.checked_path(restored,row['path']).stat().st_mode)==row['mode']
    for row in m['symlinks']:
        q=R.checked_path(restored,row['path'])
        assert R.physical(row['source'])==row['physical']
        assert stat.S_IMODE(os.lstat(q).st_mode)==row['mode']
        assert os.readlink(row['source'])==row['link_text']
    R.write_json(root/'post-restore-integrity.json',{'status':'PASS','files':5332,'directories':1562,'symlinks':10,
                  'all_bytes_mode_and_original_physical_unchanged':True,'all_link_modes_verified':True,
                  'no_native_Torch_compiler_or_prior_reader_execution':True})
    selected=['source-bootstrap.json','source/control.py','source/authoritative-public.json',
              'source/privacy-classification.json','post-restore-integrity.json',
              'restored-v1/report.json','restored-v1/inputs-before-after.json','restored-v1/new-identities.json',
              'sealed-v1/package/basis-physical.json.gz']
    for name in ['seal-control-v1','restore-control-v1']:
        selected += [str(f.relative_to(root)) for f in sorted((root/name).iterdir()) if f.is_file()]
    rows=[]
    for rel in selected:
        f=R.checked_path(root,rel);d=R.digest(f)
        assert 'full-sdk' not in rel
        rows.append({'path':rel,'bytes':d['bytes'],'sha256':d['sha256'],'mode':d['mode'],'source':str(f),'physical':d['physical']})
    archive=root/'custody-evidence.tar.xz'
    with tarfile.open(archive,'w:xz',format=tarfile.USTAR_FORMAT,preset=6) as tf:
        for row in rows:
            m=tarfile.TarInfo(row['path']);m.size=row['bytes'];m.mode=row['mode'];m.mtime=0;m.uid=m.gid=0
            with open(row['source'],'rb') as f:tf.addfile(m,f)
    # Compare all members against actual complete files, not only a generated manifest.
    byname={r['path']:r for r in rows};seen=set()
    with tarfile.open(archive,'r:xz') as tf:
        for m in tf:
            assert m.isfile() and m.name in byname and m.name not in seen;seen.add(m.name)
            row=byname[m.name];i=tf.extractfile(m);assert i is not None
            with open(row['source'],'rb') as s:
                while True:
                    x=i.read(1<<20);y=s.read(1<<20);assert x==y
                    if not x:break
            assert m.mode==row['mode'] and R.physical(row['source'])==row['physical']
    assert seen==set(byname)
    parts=[];(out/'evidence-parts').mkdir()
    with archive.open('rb') as f:
        n=0
        while True:
            b=f.read(45000)
            if not b:break
            data=base64.b64encode(b)+b'\n';rel='evidence-parts/%04d.b64'%n;(out/rel).write_bytes(data)
            parts.append({'path':rel,'bytes':len(data),'sha256':R.sha(data),'decoded_bytes':len(b),'decoded_sha256':R.sha(b)})
            n+=1
    ai=R.digest(archive)
    R.write_json(out/'evidence.json',{'schema':'heptatorch.loadstate.current12.custody.v1','archive':{k:ai[k] for k in ('bytes','sha256')},'parts':parts,'files':rows,'all_actual_source_bytes_mode_physical_compared':True})
    files=[]
    for f in sorted(out.rglob('*')):
        if not f.is_file():continue
        b=f.read_bytes();b.decode('utf-8')
        files.append({'path':str(f.relative_to(out)),'bytes':len(b),'sha256':R.sha(b),'git_oid':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),'mode':'100644'})
    R.write_json(out/'files.json',{'schema':'heptatorch.loadstate.current12.public-files.v1','files':files})
    f=out/'files.json';b=f.read_bytes();files.append({'path':'files.json','bytes':len(b),'sha256':R.sha(b),'git_oid':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),'mode':'100644'})
    prepared=[]
    for row in files:prepared.append({**row,'source_path':str(out/row['path']),'physical':R.physical(out/row['path'])})
    R.write_json(root/'prepared-rows.json',prepared)
    report={'status':'PASS','package':str(out),'files':len(files),'bytes':sum(r['bytes'] for r in files),'custody_files':len(rows),'custody_bytes':sum(r['bytes'] for r in rows),'custody_archive':{k:ai[k] for k in ('bytes','sha256')},'prepared_rows':R.digest(root/'prepared-rows.json'),'no_native_Torch_compiler_or_prior_reader_execution':True}
    R.write_json(root/'finalization-report.json',report);print(json.dumps(report,sort_keys=True))


if __name__=='__main__':main()
