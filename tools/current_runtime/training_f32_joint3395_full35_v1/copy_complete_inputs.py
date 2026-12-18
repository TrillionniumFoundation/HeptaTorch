#!/usr/bin/env python3
"""Independently recover the full original35 frozen input closure from its actual cache."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import time

CACHE = Path('/data/heptatorch-original35-declared-inputs-r138-v3')
OUT = Path('/tmp/HeptaTorch-joint3395-full35-complete-inputs-v1')
REPORT = (8039, 'f34131763e4ae4256be89fbffab377666ee7dae5069dc51ac007d702714dd0a4')
CATALOG = (3481348, '316b01b975817761e15e56f1af516a17f3975a7fa5b5032aa92fcf0d188c1ef0')
REF = '2d3671e70f3cb322a9e9c24e3b266601300be361'

def need(ok, message):
    if not ok:
        raise ValueError(message)

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()

def digest(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def fields(st):
    return dict(device=st.st_dev,inode=st.st_ino,bytes=st.st_size,mode=stat.S_IMODE(st.st_mode),
                links=st.st_nlink,mtime_ns=st.st_mtime_ns,ctime_ns=st.st_ctime_ns)

def read(path, expected=None, destination=None):
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True)==path and
         stat.S_ISREG(before.st_mode) and before.st_nlink==1, 'canonical ordinary original input: '+str(path))
    h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(before.st_size).encode()+b'\0');count=0
    output=None
    if destination is not None:
        destination.parent.mkdir(parents=True,exist_ok=True);output=destination.open('xb')
    try:
        with path.open('rb') as stream:
            while chunk := stream.read(1 << 16):
                count+=len(chunk);h.update(chunk);g.update(chunk)
                if output is not None:output.write(chunk)
        if output is not None:output.flush();os.fsync(output.fileno())
    finally:
        if output is not None:output.close()
    need(fields(before)==fields(path.lstat()) and count==before.st_size,'whole original unchanged during read')
    result=dict(bytes=count,sha256=h.hexdigest(),git_blob=g.hexdigest(),mode=stat.S_IMODE(before.st_mode))
    if expected is not None:
        need(all(result[k]==expected[k] for k in ('bytes','sha256','git_blob','mode')),
             'all whole original bytes, Git blob and mode: '+str(path))
    if destination is not None:
        destination.chmod(result['mode'])
        copied, identity=read(destination, result)
        need(copied==result,'entire independent copy was reread')
    return result, fields(before)

def small(path, pair):
    row, identity=read(path)
    need((row['bytes'],row['sha256'])==pair,'entire frozen declaration: '+str(path))
    raw=path.read_bytes()
    need(digest(raw)=={k:row[k] for k in ('bytes','sha256')} and fields(path.lstat())==identity,
         'whole small declaration identity')
    return raw,identity

def reserve(minimum):
    rows=[x.split() for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')]
    need(len(rows)==1 and rows[0][2]=='kB','actual memory units')
    result=dict(memory_available_bytes=int(rows[0][1])*1024,disk_free_bytes=shutil.disk_usage(OUT.parent).free)
    need(min(result.values())>=minimum,'new complete-copy resource reserve')
    return result

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'unmodified asserted isolated source reader')
    os.umask(0o022);started=time.monotonic();initial=reserve(2 << 30)
    report_raw,report_identity=small(CACHE/'report.json',REPORT)
    report=json.loads(report_raw)
    need(report['status']=='PASS_DECLARED_ORIGINAL_SOURCE_AND_FIXTURE_MATERIALIZATION_ONLY' and report['ref']==REF,
         'completed original materialization identity')
    need((report['repository_files'],report['repository_bytes'],report['original_observers'],
          report['original_execution_inputs'],report['validation_files'],report['validation_bytes'])==
         (3310,126219155,206,221,2829,708963896),'all original source/fixture populations')
    raw,catalog_identity=small(CACHE/'materialized-files.json',CATALOG);catalog=json.loads(raw)
    need(len(catalog)==6139,'all original catalog entries')
    frozen_raw,frozen_identity=small(CACHE/'repository/tools/current_runtime/successor_admission/frozen-validation-tree.json',
        (743177,'95f8b75a195b26c0cdb046d7eaa1b9f440d20e3c437b9fea9b067d5e7adac3fd'))
    validation=json.loads(frozen_raw)
    need(validation['validation_tree_sha1']=='1ecf4a6266a0f580cdd93d4cf43eba8dec5ef544'
         and validation['commit']=='a626a7d368b6ffc3440fbeb1bffc5db7ffc6df5a','fixed immutable validation tree')
    vrows={x['path']:x for x in validation['entries'] if x['type']=='blob'}
    need(len(vrows)==2829 and sum(x['size'] for x in vrows.values())==708963896,'every original validation byte')
    need({k.removeprefix('validation/') for k in catalog if k.startswith('validation/')}==set(vrows),
         'complete frozen validation membership')
    need(sum(k.startswith('repository/') for k in catalog)==3310,'complete original repository population')
    need(shutil.disk_usage(OUT.parent).free >= 835183051+(2 << 30),'copy bytes plus original two GiB reserve')
    OUT.mkdir(exist_ok=False)
    (OUT/'repository').mkdir();(OUT/'validation-source').mkdir()
    (OUT/'original-materialization-report.json').write_bytes(report_raw)
    (OUT/'original-materialized-files.json').write_bytes(raw)
    captured={}
    for i,(key,want) in enumerate(sorted(catalog.items()),1):
        p=PurePosixPath(key);need(not p.is_absolute() and p.as_posix()==key and '..' not in p.parts and '\\' not in key,
                               'safe literal original input name')
        if key.startswith('repository/'):
            relative=Path(key);need(want['ref']==REF,'original complete repository commit')
        else:
            need(key.startswith('validation/'),'only repository and validation inputs')
            name=key.removeprefix('validation/');relative=Path('validation-source')/name
            frozen=vrows[name]
            need(want['ref']==validation['commit'] and want['git_blob']==frozen['sha']
                 and want['bytes']==frozen['size'] and want['mode']==int(frozen['mode'],8)&0o777,
                 'all frozen validation identity fields')
        source=CACHE/relative;target=OUT/relative
        item,identity=read(source,want,target)
        captured[key]=dict(source=str(source),destination=str(target),physical=identity,content=item,
                           copied_physical=fields(target.lstat()))
        if i%500==0 or i==len(catalog):
            (OUT/'copy-progress.json').write_bytes(encoded(dict(files=i,total=len(catalog),complete=False)))
            print(json.dumps(dict(phase='whole-file-copy-and-independent-readback',files=i,total=len(catalog))),flush=True)
    git='/bin/git'
    cp=subprocess.run([git,'init','--quiet',str(OUT/'repository')],cwd='/tmp',stdin=subprocess.DEVNULL,
                      stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=300)
    need(cp.returncode==0 and cp.stdout==b'' and cp.stderr==b'','actual fresh metadata-only Git init')
    metadata={}
    for name in ('index','HEAD'):
        row,ident=read(CACHE/'repository/.git'/name,None,OUT/'repository/.git'/('original-'+name))
        metadata[name]=dict(source=str(CACHE/'repository/.git'/name),content=row,physical=ident)
        destination=OUT/'repository/.git'/name
        if destination.exists():
            need(name=='HEAD','only fresh Git HEAD may already exist')
            destination.unlink()
        (OUT/'repository/.git'/('original-'+name)).rename(destination)
    need((OUT/'repository/.git/HEAD').read_bytes()==(REF+'\n').encode(),'original exact detached HEAD identity')
    names=subprocess.run([git,'ls-files','-z'],cwd=OUT/'repository',stdin=subprocess.DEVNULL,
                         stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=300)
    need(names.returncode==0 and names.stderr==b'' and digest(names.stdout)==dict(bytes=4340741,
         sha256='6bb0501a32babe6f1998e9d5ebdf97f92a663af151680480894389f57125a82e'),
         'complete actual 55374-name frozen Git index')
    need(len(names.stdout.split(b'\0'))-1==55374,'all original Git tracked names')
    (OUT/'git-names.stdout').write_bytes(names.stdout);(OUT/'git-names.stderr').write_bytes(names.stderr)
    for key,row in captured.items():
        original,identity=read(Path(row['source']),row['content'])
        copied,copied_identity=read(Path(row['destination']),row['content'])
        need(identity==row['physical'] and copied_identity==row['copied_physical'],
             'all original and copied physical identities remain unchanged')
    for name,row in metadata.items():
        _,identity=read(Path(row['source']),row['content'])
        read(OUT/'repository/.git'/name,row['content'])
        need(identity==row['physical'],'whole original Git metadata remained unchanged')
    need(small(CACHE/'report.json',REPORT)==(report_raw,report_identity)
         and small(CACHE/'materialized-files.json',CATALOG)==(raw,catalog_identity)
         and small(CACHE/'repository/tools/current_runtime/successor_admission/frozen-validation-tree.json',
             (len(frozen_raw),hashlib.sha256(frozen_raw).hexdigest()))==(frozen_raw,frozen_identity),
         'all complete original declarations remain unchanged')
    (OUT/'complete-copy-inputs.json').write_bytes(encoded(captured))
    result=dict(schema='heptatorch.full35.actual3395.original-input-copy.v1',
        status='PASS_ALL6139_ORIGINAL_SOURCE_AND_VALIDATION_COPIES_ONLY',
        original_repository=str(CACHE/'repository'),repository=str(OUT/'repository'),
        validation_source=str(OUT/'validation-source'),original_declaration=digest(report_raw),original_catalog=digest(raw),
        repository_files=3310,repository_bytes=126219155,validation_files=2829,validation_bytes=708963896,
        original_observers=206,original_execution_inputs=221,original_groups=35,original_cases=16365,
        mandatory_F64_cases=1124,mandatory_F64_sessions=1175,all_originals_and_copies_unchanged=True,
        all_complete_bytes_Git_blobs_modes_verified=True,git_metadata=metadata,
        actual_Git_index_names=digest(names.stdout),copy_input_ledger=digest((OUT/'complete-copy-inputs.json').read_bytes()),
        resource_before=initial,resource_after=reserve(1 << 30),elapsed_seconds=time.monotonic()-started,
        original33_source_gate_executed=False,native_executed=False,Torch_executed=False,
        numerical_qualification_transferred=False)
    (OUT/'report.json').write_bytes(encoded(result))
    print(json.dumps(dict(status=result['status'],copied_files=len(captured),report=digest((OUT/'report.json').read_bytes()))),flush=True)

if __name__=='__main__':
    main()
