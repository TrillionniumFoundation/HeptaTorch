"""Restore a new original-version prefix without importing Torch or changing old files."""
from pathlib import Path, PurePosixPath
import csv
import base64
import hashlib
import json
import shutil
import stat
import sys
import venv
import zipfile

OLD=Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1')
ROOT=Path('/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1')
WHEEL=Path('/tmp/HeptaTorch-original35-ai395-official-wheel-recovery-v1/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl')
ANCHOR=Path('/tmp/HeptaTorch-original35-ai395-oracle-readiness-v1/original-inputs/official-wheel-members.json')

def identity(path):
    s=path.lstat();assert stat.S_ISREG(s.st_mode)and not path.is_symlink()
    h=hashlib.sha256()
    with path.open('rb')as f:
        while chunk:=f.read(1048576):h.update(chunk)
    return dict(bytes=s.st_size,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode),device=s.st_dev,inode=s.st_ino,nlink=s.st_nlink)

def emit(name,obj):
    raw=(json.dumps(obj,sort_keys=True,indent=2)+'\n').encode();path=ROOT/name
    with path.open('xb')as f:f.write(raw)
    return dict(path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert tuple(sys.version_info[:3])==(3,12,16)
    assert identity(WHEEL)['bytes']==209530490 and identity(WHEEL)['sha256']=='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3'
    raw=ANCHOR.read_bytes();assert hashlib.sha256(raw).hexdigest()=='0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0'
    anchor=json.loads(raw);assert anchor['member_count']==len(anchor['members'])==13337
    ROOT.mkdir(exist_ok=False);assert shutil.disk_usage(ROOT).free>3*1024**3
    venv.EnvBuilder(with_pip=False,symlinks=False).create(ROOT/'oracle')
    site=ROOT/'oracle/lib/python3.12/site-packages';oldsite=OLD/'oracle/lib/python3.12/site-packages'
    copied={}
    for source in sorted(oldsite.rglob('*')):
        assert not source.is_symlink()
        rel=source.relative_to(oldsite);destination=site/rel
        if source.is_dir():destination.mkdir(parents=True,exist_ok=True);continue
        before=identity(source);assert not destination.exists()
        destination.parent.mkdir(parents=True,exist_ok=True)
        with source.open('rb')as src,destination.open('xb')as dst:shutil.copyfileobj(src,dst,1048576)
        destination.chmod(before['mode']);after=identity(destination)
        assert all(after[k]==before[k]for k in('bytes','sha256','mode'))
        assert after['nlink']==1 and(after['device'],after['inode'])!=(before['device'],before['inode'])
        copied[rel.as_posix()]=dict(original=before,copied=after)
    copied_report=emit('copied-original-site.json',dict(original_site=str(oldsite),new_site=str(site),files=copied,member_count=len(copied),member_bytes=sum(v['original']['bytes']for v in copied.values())))
    original_record=anchor['captured_core_members']['original-wheel-RECORD'];restored=[];checked={}
    with zipfile.ZipFile(WHEEL)as archive:
        assert set(archive.namelist())==set(anchor['members'])
        for name,row in anchor['members'].items():
            rel=PurePosixPath(name);assert not rel.is_absolute()and'..'not in rel.parts
            if row['kind']!='file':continue
            raw=archive.read(name);assert len(raw)==row['bytes']and hashlib.sha256(raw).hexdigest()==row['sha256']
            if name==original_record:continue
            destination=site/name;mode=row['mode']&~0o022
            if not destination.exists():
                destination.parent.mkdir(parents=True,exist_ok=True)
                with destination.open('xb')as f:f.write(raw)
                destination.chmod(mode);restored.append(name)
            observed=identity(destination)
            assert observed['bytes']==row['bytes']and observed['sha256']==row['sha256']and observed['mode']==mode and observed['nlink']==1
            checked[name]=observed
    assert len(checked)==12567 and sum(r['bytes']for r in checked.values())==751277549
    assert len(restored)==47
    for name,row in copied.items():
        now=identity(oldsite/name)
        assert now==row['original'],'old source changed: '+name
    wheel_report=emit('complete-official-installed-members.json',dict(anchor_sha256=hashlib.sha256(ANCHOR.read_bytes()).hexdigest(),wheel=identity(WHEEL),installed_members=checked,installed_count=len(checked),installed_bytes=751277549,restored_original_47=restored,all_original_old_site_files_unchanged=True))
    missing=[];changed=[];records={}
    for record in sorted(site.glob('*.dist-info/RECORD')):
        entries=[]
        for name,hashword,size in csv.reader(record.read_text().splitlines()):
            destination=(site/name).resolve();destination.relative_to(ROOT/'oracle')
            if not destination.exists():
                missing.append(dict(distribution=record.parent.name,path=name,record_sha256=identity(record)['sha256'],hash=hashword,bytes=size));continue
            actual=identity(destination)
            if hashword:
                algorithm,encoded=hashword.split('=',1);assert algorithm=='sha256'
                expected=base64.urlsafe_b64decode(encoded+'='*((-len(encoded))%4)).hex()
                if actual['sha256']!=expected or str(actual['bytes'])!=size:
                    changed.append(dict(distribution=record.parent.name,path=name,actual=actual,expected_sha256=expected,expected_bytes=size))
            entries.append(dict(path=name,actual=actual))
        records[record.parent.name]=dict(record=identity(record),existing_members=entries)
    support_report=emit('support-record-readiness.json',dict(original_records=records,missing=missing,changed=changed))
    report=dict(schema='heptatorch.original35.new-physical-original-oracle-prefix.v1',
                status='PASS_ALL12567_ORIGINAL_TORCH_MEMBERS_RESTORED_SUPPORT_READINESS_RECORDED',
                new_prefix=str(ROOT/'oracle'),new_python=str(ROOT/'oracle/bin/python3.12'),
                original_python_base=sys.executable,actual_base_version=sys.version,
                copied_original_site=copied_report,original_torch_members=wheel_report,
                support_readiness=support_report,support_missing_members=len(missing),support_changed_members=len(changed),
                Torch_executed=False,native_executed=False,original_oracle_qualification_transferred=False)
    receipt=emit('report.json',report);print(json.dumps(dict(**report,receipt=receipt),sort_keys=True),flush=True)

if __name__=='__main__':main()
