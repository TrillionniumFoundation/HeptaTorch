#!/usr/bin/env python3
"""Verify the complete original ZIP/tar and replay only compact transport checks."""
import ast
import contextlib
from decimal import Decimal
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import tarfile
import traceback
import zipfile

ROOT=Path('/var/tmp/heptatorch_runtime_2075_v1').resolve(strict=True)
ACTUAL=ROOT/'baseline202'
FIX=ROOT/'baseline-compact-link-fix-v1'
OUT=ROOT/'baseline-compact-link-verification-v1'

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def write(path,raw,mode=0o600):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
    with os.fdopen(fd,'wb')as f:f.write(raw)
    assert path.read_bytes()==raw

def main():
    OUT.mkdir(mode=0o700)
    zipraw=(ACTUAL/'original-compact.zip').read_bytes()
    assert len(zipraw)==1944789 and hashlib.sha256(zipraw).hexdigest()=='f6cc9da001f9512eee950bee96ed171d8649d27d46e843a6fba5dd9683ca1a77'
    with zipfile.ZipFile(io.BytesIO(zipraw))as z:
        assert set(z.namelist())=={'manifest.json','SHA256SUMS','native-evidence.tar'}and len(z.infolist())==3
        payloads={n:z.read(n)for n in z.namelist()}
    manifest_raw=payloads['manifest.json'];m=json.loads(manifest_raw)
    assert m['schema']=='heptatorch-evidence-archive-v1'and m['qualification']=='transport-only'
    archive=payloads['native-evidence.tar']
    assert len(archive)==m['archive']['size']==13107200
    assert hashlib.sha256(archive).hexdigest()==m['archive']['sha256']=='eed0e157bd60db9d6778fb69db5b646db66a008c0884af58da413a58b5068282'
    assert payloads['SHA256SUMS']==(m['archive']['sha256']+'  native-evidence.tar\n'+hashlib.sha256(manifest_raw).hexdigest()+'  manifest.json\n').encode()
    rows=m['members'];names=[r['path']for r in rows]
    assert len(names)==len(set(names))==155
    byname={r['path']:r for r in rows};actualfiles={};links=[];directories=[]
    with tarfile.open(fileobj=io.BytesIO(archive),mode='r:')as tar:
        members=tar.getmembers()
        assert [t.name for t in members]==names
        for member in members:
            name=member.name;p=PurePosixPath(name);row=byname[name]
            assert str(p)==name and not p.is_absolute()and '..'not in p.parts and '.'not in p.parts
            assert member.uid==row['uid']and member.gid==row['gid']and format(member.mode,'04o')==row['mode']
            assert int(Decimal(member.pax_headers['mtime'])*1000000000)==row['mtime_ns']
            assert not member.islnk()and not row.get('hardlink_to')
            if row['kind']=='file':
                assert member.isreg()and member.size==row['size']
                stream=tar.extractfile(member);raw=stream.read();assert stream.read()==b''
                assert len(raw)==row['size']and hashlib.sha256(raw).hexdigest()==row['sha256']
                write(OUT/'original-regular'/p,raw,int(row['mode'],8))
                actualfiles[name]=pin(raw)
            elif row['kind']=='directory':
                assert member.isdir();directories.append(name)
            elif row['kind']=='symlink':
                assert member.issym()and member.linkname==row['target']
                assert hashlib.sha256(member.linkname.encode()).hexdigest()==row['target_sha256']
                links.append(row)
            else:raise AssertionError('unsupported original tar type')
    assert len(actualfiles)==130 and len(directories)==17 and len(links)==8
    before=(FIX/'compact-inline-before.py').read_text();after=(FIX/'compact-inline-after.py').read_text()
    review=json.loads((FIX/'review.json').read_bytes())
    edit=review['edit'];assert before.count(edit['before'])==after.count(edit['after'])==1
    assert before.replace(edit['before'],edit['after'])==after and after.replace(edit['after'],edit['before'])==before
    stage=OUT/'replay'/'typed-chain2073-reference-compact-evidence';stage.mkdir(parents=True)
    for name,raw in payloads.items():write(stage/name,raw)
    previous={k:os.environ.get(k)for k in ('RUNNER_TEMP','REFERENCE_OUTCOME')}
    os.environ['RUNNER_TEMP']=str(OUT/'replay');os.environ['REFERENCE_OUTCOME']='success'
    old_failure=None;stdout=io.StringIO()
    try:
        try:exec(compile(before,'original-compact-inline-before.py','exec'),{'__name__':'transport_original'})
        except AssertionError:old_failure=traceback.format_exc()
        else:raise AssertionError('old complete checker must reject original8symlink records')
        assert 'line 14' in old_failure
        with contextlib.redirect_stdout(stdout):exec(compile(after,'compact-inline-after.py','exec'),{'__name__':'transport_successor'})
    finally:
        for k,v in previous.items():
            if v is None:os.environ.pop(k,None)
            else:os.environ[k]=v
    report_raw=(stage/'compact-selection.json').read_bytes();report=json.loads(report_raw)
    assert report['status']=='COMPLETE_REFERENCE23_TRANSPORT'and report['reference23_complete'] is True
    referencefiles={n:p for n,p in actualfiles.items()if '/chain-reference/'in n}
    assert len(referencefiles)==23
    # Check the new metadata-only branch also rejects a link outside its exact prefix or to another target.
    guard=compile(edit['after'],'exact-node-metadata-guard','exec')
    controls=[]
    for name,field,value in [('other-path','path','workspace/runtime-bin/node'),('other-target','target','/tmp/other-node')]:
        bad=dict(links[0]);bad[field]=value
        try:exec(guard,{'rows':[bad],'hashlib':hashlib})
        except AssertionError:controls.append(name)
        else:raise AssertionError('metadata guard accepted '+name)
    observations=OUT/'original-regular'/'runner-temp/typed-chain2073-native-baseline-ci/chain-reference/reference/observations.jsonl'
    obsrows=[json.loads(x)for x in observations.read_bytes().splitlines()]
    assert len(obsrows)==30
    result=dict(schema='heptatorch.original2073.compact-full-transport-and-link-fix.v1',
       status='PASS_COMPLETE_ORIGINAL_ZIP_TAR_AND_NEW_METADATA_ONLY_TRANSPORT_CHECK',
       zip=pin(zipraw),archive=pin(archive),manifest=pin(manifest_raw),checksum_file=pin(payloads['SHA256SUMS']),
       rows=155,regular_files=130,directories=17,symlink_metadata_records=links,
       every_tar_member_header_and_regular_body_verified=True,symlink_targets_followed=False,symlinks_created=False,
       all_original_regular_files=actualfiles,original_reference23=referencefiles,
       all30_observation_rows_read=True,observation_top_keys=list(obsrows[0]),
       old_complete_checker_failure=old_failure,new_complete_checker_stdout=stdout.getvalue(),
       new_complete_checker_result=pin(report_raw),negative_metadata_controls=controls,
       product_and_reference_execution=False,full_installed_bodies_in_compact=False,
       original_failed_CI_relabelled=False,new_CI_executed=False)
    write(OUT/'old-checker-failure.txt',old_failure.encode())
    write(OUT/'new-checker.stdout',stdout.getvalue().encode())
    write(OUT/'result.json',encoded(result))
    print(json.dumps(dict(status=result['status'],result=pin(encoded(result)),reference23=23,observation_rows=30,symlinks_only_metadata=8,negative_metadata_controls=controls,new_compact_report=pin(report_raw),observations=pin(observations.read_bytes())),sort_keys=True))

if __name__=='__main__':main()
