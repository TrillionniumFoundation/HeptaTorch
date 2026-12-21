#!/usr/bin/env python3
"""Offline restoration of current12 records and their complete custody evidence."""
import argparse
import base64
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import stat
import tarfile
import time
_spec=importlib.util.spec_from_file_location('record_restore',Path(__file__).with_name('restore.py'))
R=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(R)


def extract_evidence(packet,output):
    spec=json.loads((packet/'evidence.json').read_bytes())
    archive=output/'custody-evidence.tar.xz'
    h=hashlib.sha256();n=0
    with archive.open('xb') as f:
        for row in spec['parts']:
            raw=(packet/row['path']).read_bytes()
            assert len(raw)==row['bytes'] and R.sha(raw)==row['sha256']
            assert raw.endswith(b'\n') and b'\n' not in raw[:-1]
            data=base64.b64decode(raw[:-1],validate=True)
            assert len(data)==row['decoded_bytes'] and R.sha(data)==row['decoded_sha256']
            assert f.write(data)==len(data);h.update(data);n+=len(data)
    assert {'bytes':n,'sha256':h.hexdigest()}==spec['archive']
    expected={r['path']:r for r in spec['files']};seen=set();dest=output/'custody'
    dest.mkdir()
    with tarfile.open(archive,'r:xz') as tf:
        for m in tf:
            assert m.isfile() and m.name not in seen and m.name in expected
            seen.add(m.name);row=expected[m.name]
            p=R.checked_path(dest,m.name);p.parent.mkdir(parents=True,exist_ok=True)
            inp=tf.extractfile(m);assert inp is not None
            with p.open('xb') as f:shutil.copyfileobj(inp,f,1<<20)
            os.chmod(p,row['mode'])
            got=R.digest(p)
            assert (got['bytes'],got['sha256'],got['mode'])==(row['bytes'],row['sha256'],row['mode'])
    assert seen==set(expected)
    return {'files':len(seen),'bytes':sum(r['bytes'] for r in expected.values()),'all_bytes_mode_verified':True}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--package',required=True,help='Original immutable 286-file package')
    p.add_argument('--objects',required=True,help='Original 1,397 content-addressed objects')
    p.add_argument('--output',required=True,help='New directory')
    p.add_argument('--compare-originals',action='store_true')
    a=p.parse_args();started=time.monotonic();packet=Path(__file__).resolve().parent
    index=json.loads((packet/'files.json').read_bytes())
    before=[]
    for row in index['files']:
        f=R.checked_path(packet,row['path']);got=R.digest(f)
        assert (got['bytes'],got['sha256'],got['mode'])==(row['bytes'],row['sha256'],int(row['mode'],8)&0o777)
        b=f.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_oid']
        before.append({'source':str(f),**got})
    out=Path(a.output).absolute()
    report=R.restore(packet,a.package,a.objects,out,a.compare_originals)
    evidence=extract_evidence(packet,out)
    # Explicitly cover link modes, while preserving historical targets in the ledger.
    m=json.loads((out/'manifest.json').read_bytes())
    for row in m['symlinks']:
        f=R.checked_path(out/'restored',row['path'])
        assert stat.S_IMODE(os.lstat(f).st_mode)==row['mode']
        if a.compare_originals:assert R.physical(row['source'])==row['physical']
    R.verify_snapshots(before)
    result={'schema':'heptatorch.loadstate.current12.reference-cas.public.v1','status':'PASS',
            'records':report,'custody':evidence,'package_files':len(before)+1,
            'package_inputs_physical_unchanged':True,'link_modes_verified':True,
            'native_executed':False,'Torch_executed':False,'compiler_executed':False,
            'original_passed_readers_reexecuted':False,'seconds':time.monotonic()-started}
    R.write_json(out/'verification.json',result)
    print(json.dumps(result,sort_keys=True))


if __name__=='__main__':
    main()
