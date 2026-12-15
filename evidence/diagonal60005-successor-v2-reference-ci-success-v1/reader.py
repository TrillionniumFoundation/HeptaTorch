#!/usr/bin/env python3
"""Read the one original diagonal official compact without running its contents."""
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parent
ZIP = ROOT / 'original-compact.zip'
OUT = ROOT / 'complete-read-v2'
EXPECTED = '195b7cbb6605efebe6f6c8e0f0dd215fad5a9432c610f3fad863aa247cd7d095'


def fact(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())


def sig(s):
    return tuple(getattr(s,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    assert path.read_bytes() == raw
    return fact(raw)


def main():
    OUT.mkdir(mode=0o700, exist_ok=False)
    before=ZIP.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1
    digest=hashlib.sha256()
    with ZIP.open('rb') as stream:
        while block := stream.read(1024*1024):
            digest.update(block)
    assert before.st_size == 47899289 and digest.hexdigest() == EXPECTED
    zip_files={}
    with zipfile.ZipFile(ZIP) as archive:
        assert archive.testzip() is None
        assert sorted(archive.namelist()) == ['archive-report.json','compact-reference.tar.gz']
        for name in archive.namelist():
            raw=archive.read(name)
            zip_files[name]=write(OUT/'zip-members'/name,raw)
    original=json.loads((OUT/'zip-members/archive-report.json').read_bytes())
    members={}
    directories=[]
    symlinks={}
    with tarfile.open(OUT/'zip-members/compact-reference.tar.gz',mode='r:gz') as archive:
        for member in archive:
            path=PurePosixPath(member.name)
            assert not path.is_absolute() and '..' not in path.parts and str(path)==member.name.rstrip('/')
            assert member.name not in members and member.name not in directories and member.name not in symlinks
            if member.isdir():
                directories.append(member.name)
                continue
            if member.issym():
                assert member.size == 0 and member.linkname == '/usr/local/bin/node' and member.mode == 0o777
                assert len(path.parts) == 5 and path.parts[:2] == ('payload','stage-processes')
                assert path.parts[3:] == ('runtime-bin','node')
                assert path.parts[2] in ('after','collect','compare','install','private','recheck','restore_originals','stage')
                symlinks[member.name]=dict(target=member.linkname,original_tar_mode=member.mode,
                                          restored=False,followed=False)
                continue
            assert member.isfile() and not member.issym() and not member.islnk()
            stream=archive.extractfile(member)
            assert stream is not None
            raw=stream.read()
            assert len(raw)==member.size
            pin=write(OUT/'tar-members'/str(path),raw)
            members[member.name]=dict(**pin,original_tar_mode=member.mode)
    assert len(symlinks) == 8
    assert sig(ZIP.lstat()) == sig(before)
    inventory=dict(schema='heptatorch.diagonal-reference.complete-compact-read.v1',
                   status='PASS_WHOLE_ZIP_AND_ALL_COMPACT_MEMBERS_READ',
                   artifact_id=16935437695,run_id=49654630249,job_id=152936470159,
                   zip=dict(bytes=before.st_size,sha256=EXPECTED),zip_members=zip_files,
                   tar_directories=directories,tar_regular_files=members,original_symlink_metadata=symlinks,
                   regular_count=len(members),member_bytes=sum(x['bytes']for x in members.values()),
                   original_archive_report_keys=sorted(original),
                   new_native_or_Torch_or_compiler_execution=False,
                   historical_physical_identity_recreated=False)
    raw=(json.dumps(inventory,sort_keys=True,indent=2)+'\n').encode()
    result=write(OUT/'complete-member-inventory.json',raw)
    relevant=[dict(path=k,**v) for k,v in members.items()
              if any(x in k for x in ('comparison.json','observations','cases.jsonl','runner.json','inventory','terminal'))]
    print(json.dumps(dict(status=inventory['status'],result=result,regular_count=len(members),
                         member_bytes=inventory['member_bytes'],tar_directories=len(directories),symlinks_recorded_only=len(symlinks),
                         zip_members=zip_files,original_archive_report_keys=sorted(original),
                         relevant=relevant),sort_keys=True))


if __name__=='__main__':
    main()
