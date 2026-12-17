#!/usr/bin/env python3
"""Restore the entire frozen553 seed, apply ten files, and prepare exactly once."""
from pathlib import Path
import hashlib
import io
import json
import shutil
import stat
import sys
import tarfile
import types

ROOT=Path('/tmp/heptatorch-resource7-image16-c10d-v1')
BASE=ROOT/'source-v6'
TARGET=ROOT/'source-v7'
PREPARED=ROOT/'prepared-v7'
PACKAGE=ROOT/'incoming/resource7-v7-source-update.tar.xz'
PACKAGE_SHA='fe8f0f25905a1b64df4cf32919c40829484e273ecd1fbf8bbcddc10cdbd7526b'
BEFORE='80278acb9942d9b7d5ac311cbfd48b3c2f53241f6567d5e5f0650ba87490e1af'
AFTER='908161c77d1605032d6017b56a21605b42d18739d18e9cfd1f7ec671df588b28'
RUNNER='bd0582c4ccf8831a173f6c76d2ee0bd3a01bc56a47b9ce4add3b70bab67c3b60'
ADMISSION=Path('/data/heptatorch-original35-root-c10d/image16-admission-desktop-v2/admitted/admission.json')
ADMISSION_SHA='681aa0ddfff8bc73282a11eba47bed84347975697e0bc07239d39a9455bf84ab'

def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(path,expected=None):
    assert path.resolve(strict=True)==path and not path.is_symlink()
    first=path.stat();assert stat.S_ISREG(first.st_mode) and first.st_nlink==1
    raw=path.read_bytes();last=path.stat()
    assert all(getattr(first,n)==getattr(last,n) for n in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
    assert expected is None or sha(raw)==expected
    return raw
def write(path,raw,mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(raw)
    path.chmod(mode)

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.implementation.name=='cpython' and sys.version_info[:2]==(3,12)
    assert ROOT.resolve(strict=True)==ROOT and ROOT.stat().st_dev!=Path('/data').stat().st_dev
    free=shutil.disk_usage(ROOT).free
    assert free>=22*(1<<30),'preserve original20GiB floor plus2GiB preparation reserve'
    assert not TARGET.exists() and not PREPARED.exists()
    old_raw=read(BASE/'seed-manifest.json',BEFORE);old=json.loads(old_raw)
    assert len(old['files'])==553 and sum(row['bytes'] for row in old['files'].values())==10240268
    assert {p.relative_to(BASE/'repository').as_posix() for p in (BASE/'repository').rglob('*') if p.is_file()}==set(old['files'])
    original={}
    for relative,row in old['files'].items():
        path=BASE/'repository'/relative;raw=read(path,row['sha256'])
        assert len(raw)==row['bytes'] and stat.S_IMODE(path.stat().st_mode)==row['mode']
        original[relative]=raw
    packed=read(PACKAGE,PACKAGE_SHA);members={}
    with tarfile.open(fileobj=io.BytesIO(packed),mode='r:xz') as archive:
        for member in archive:
            path=Path(member.name)
            assert member.isfile() and not path.is_absolute() and '..' not in path.parts
            assert path.as_posix()==member.name and member.name not in members and member.mode==0o644
            raw=archive.extractfile(member).read();assert len(raw)==member.size
            members[member.name]=(raw,member.mode)
    assert len(members)==14
    manifest_raw=members.pop('seed-manifest.json')[0];assert sha(manifest_raw)==AFTER
    patch_raw=members.pop('delta-manifest.json')[0]
    runner_raw=members.pop('run_resource7_v7.py')[0]
    runner_inverse=members.pop('runner-v7-inverse.json')[0]
    manifest,patch=json.loads(manifest_raw),json.loads(patch_raw)
    assert patch['before_manifest_sha256']==BEFORE and patch['after_manifest_sha256']==AFTER
    assert patch['before_members']==553 and patch['after_members']==558 and len(patch['files'])==10
    assert sum(row['before'] is None for row in patch['files'].values())==5
    assert set(members)=={'repository/'+name for name in patch['files']}
    desired=dict(original)
    for name,row in patch['files'].items():
        assert old['files'].get(name)==row['before']
        raw,mode=members['repository/'+name]
        assert dict(bytes=len(raw),sha256=sha(raw),mode=mode)==row['after']==manifest['files'][name]
        desired[name]=raw
    assert len(manifest['files'])==558 and set(desired)==set(manifest['files'])
    assert manifest['file_count']==manifest['files_count']==558
    assert manifest['bytes']==sum(row['bytes'] for row in manifest['files'].values())==10335306
    assert manifest['source_manifest_sha256']==old['source_manifest_sha256']
    assert all(manifest['files'][name]==old['files'][name] for name in set(original)-set(patch['files']))
    inverse=json.loads(runner_inverse)
    assert inverse['whole_inverse_exact'] is True and inverse['actual_sha256']==sha(runner_raw)==RUNNER
    recovered=runner_raw.decode().splitlines(True)
    for row in reversed(inverse['edits']):
        start,end=row['after_lines'];assert type(start) is int and type(end) is int
        assert ''.join(recovered[start:end])==row['after']
        recovered[start:end]=row['before'].splitlines(True)
    previous_runner=read(BASE/'run_resource7_v6.py',inverse['original_sha256'])
    assert ''.join(recovered).encode()==previous_runner
    read(ADMISSION,ADMISSION_SHA)
    TARGET.mkdir();repository=TARGET/'repository'
    for name,raw in sorted(desired.items()):
        row=manifest['files'][name];assert (len(raw),sha(raw))==(row['bytes'],row['sha256'])
        write(repository/name,raw,row['mode'])
    write(TARGET/'seed-manifest.json',manifest_raw)
    write(TARGET/'seed-delta-manifest.json',patch_raw)
    write(TARGET/'run_resource7_v7.py',runner_raw)
    write(TARGET/'runner-v7-inverse.json',runner_inverse)
    for name,row in manifest['files'].items():
        path=repository/name;raw=read(path,row['sha256'])
        assert len(raw)==row['bytes'] and stat.S_IMODE(path.stat().st_mode)==row['mode']
    assert {p.relative_to(repository).as_posix() for p in repository.rglob('*') if p.is_file()}==set(manifest['files'])
    for name,raw in original.items():assert read(BASE/'repository'/name)==raw
    assert read(BASE/'seed-manifest.json')==old_raw and read(BASE/'run_resource7_v6.py')==previous_runner
    write(TARGET/'complete-source-restoration.json',enc(dict(
        schema='heptatorch.original7.complete-v7-source-restoration.v1',status='PASS_COMPLETE558_SOURCE_RESTORATION_ONLY',
        source_package_sha256=PACKAGE_SHA,old_manifest_sha256=BEFORE,new_manifest_sha256=AFTER,
        original_files=553,new_files=558,changed_or_added=10,whole_old_seed_unchanged=True,
        original194_manifest_retained=True,free_bytes_before=free,
        old_native_failure_job='1a2848cbbce-774e-252c',old_native_job_restarted=False,native_executed=False)))
    path=repository/'tests/current_runtime_process.py'
    supervisor=types.ModuleType('original_full_source_supervisor_v7');supervisor.__file__=str(path)
    sys.modules[supervisor.__name__]=supervisor
    exec(compile(read(path,manifest['files']['tests/current_runtime_process.py']['sha256']),str(path),'exec',dont_inherit=True),supervisor.__dict__)
    process=TARGET/'prepare-process';process.mkdir()
    argv=[sys.executable,'-I','-S','-B',str(repository/'tools/current_runtime/successor_image16_v1/prepare_resource7.py'),
        '--admission',str(ADMISSION),'--expected-admission-sha256',ADMISSION_SHA,
        '--seed-manifest',str(TARGET/'seed-manifest.json'),'--expected-seed-manifest-sha256',AFTER,
        '--output',str(PREPARED)]
    receipt=supervisor.execute(argv,process,1800,cwd=repository)
    assert receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
    assert receipt['stderr_bytes']==0 and not receipt.get('timed_out') and not receipt['forced_cleanup']
    assert not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
    report_raw=read(PREPARED/'preparation.json');report=json.loads(report_raw)
    assert report['complete_original37_source_preflight']['full_source_proof_executed'] is True
    assert report['complete_original24_backward_source_preflight']['full_source_proof_executed'] is True
    assert report['complete_original24_backward_source_preflight']['complete_runtime_graph_join_pending'] is True
    print(json.dumps(dict(status='PASS_SOURCE_V7_PREPARATION_ONLY',preparation=str(PREPARED/'preparation.json'),
        preparation_bytes=len(report_raw),preparation_sha256=sha(report_raw),new_manifest_sha256=AFTER,
        native_executed=False,complete_original37_source_preflight=report['complete_original37_source_preflight'],
        complete_original24_backward_source_preflight=report['complete_original24_backward_source_preflight']),sort_keys=True))

if __name__=='__main__':main()
