"""Archive complete actual source-gate records and explicit candidate deltas."""
import hashlib
import json
from pathlib import Path
import stat
import sys
import tarfile

OUT=Path('/tmp/HeptaTorch-original35-ai395-reader-owner-complete-records-v1')
ROOTS=[('reader-v'+str(i),Path('/tmp/HeptaTorch-original35-retain800-ai395-reader-integration-v'+str(i)))for i in(1,2,3)]
ROOTS += [('owner-v'+str(i),Path('/tmp/HeptaTorch-original35-retain800-ai395-owner-domains-v'+str(i)))for i in(1,2,3)]
ROOTS += [('owner-integration-v1',Path('/tmp/HeptaTorch-original35-retain800-ai395-owner-integration-v1'))]

def info(path):
    s=path.lstat();assert stat.S_ISREG(s.st_mode)and not path.is_symlink()
    h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(s.st_size).encode()+b'\0')
    with path.open('rb')as f:
        while b:=f.read(1048576):h.update(b);g.update(b)
    t=path.lstat();assert(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns)
    return dict(bytes=s.st_size,sha256=h.hexdigest(),git_blob=g.hexdigest(),mode=stat.S_IMODE(s.st_mode),source_identity=[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns])

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    OUT.mkdir(exist_ok=False);selected={};omitted=[]
    payload=json.load(sys.stdin)
    (OUT/'controller').mkdir()
    for row in payload['original_tools']:
        name=row['name'];assert '/'not in name and name.endswith('.json')
        raw=row['text'].encode();assert len(raw)==row['bytes']and hashlib.sha256(raw).hexdigest()==row['sha256']
        p=OUT/'controller'/name;p.write_bytes(raw);p.chmod(0o644);selected['original-tool-records/'+name]=p
    program=Path(__file__).read_bytes();p=OUT/'controller/archive.py';p.write_bytes(program);p.chmod(0o644);selected['controller/archive.py']=p
    for label,root in ROOTS:
        assert root.is_dir(),str(root)
        skip='actual-v1/integrated/candidate'
        for p in sorted(root.rglob('*')):
            if p.is_dir():continue
            rel=p.relative_to(root).as_posix()
            if rel==skip or rel.startswith(skip+'/'):continue
            assert '.git'not in p.relative_to(root).parts
            selected[label+'/'+rel]=p
        candidate=root/skip
        if not candidate.exists():continue
        report=root/'actual-v1/integrated/report.json';proof=json.loads(report.read_bytes())
        old=proof['basis_files'];new=proof['derived_files'];basis=Path(proof['basis_candidate'])
        assert {p.relative_to(candidate).as_posix()for p in candidate.rglob('*')if p.is_file()}==set(new)
        changed=[];unchanged=[]
        for rel,want in new.items():
            fact=info(candidate/rel);assert {k:fact[k]for k in('bytes','sha256','mode')}==want
            if rel not in old or old[rel]!=want:
                selected[label+'/complete-candidate-delta/'+rel]=candidate/rel;changed.append(rel)
            else:
                previous=info(basis/rel);assert {k:previous[k]for k in('bytes','sha256','mode')}==want
                unchanged.append(dict(path=rel,basis_path=str(basis/rel),**want))
        assert set(new)==set(changed)|{r['path']for r in unchanged}
        omitted.append(dict(label=label,physical_candidate=str(candidate),basis_candidate=str(basis),complete_integration_report=label+'/actual-v1/integrated/report.json',candidate_files=len(new),complete_delta_files=len(changed),all_unchanged_files_reread_against_complete_basis=True,unchanged_source_files=unchanged))
    records=[dict(path=rel,original_path=str(p),**info(p))for rel,p in sorted(selected.items())]
    required=[(2735948,'4b79f1b8d33e53308154413db122e78461b034552def9792adfb05b91bc23c27'),(2670091,'bf580b6b905fecc76a05dad15882ffe04fb496794d46ec69ee6ea78d14bdfd62'),(3823,'9e6fac1daf82480b150930efe24704fba3be87235d51b760e2c4676f5347ad91')]
    for item in required:assert any((r['bytes'],r['sha256'])==item for r in records),item
    archive=OUT/'complete-records.tar.xz'
    with tarfile.open(archive,'x:xz',preset=6)as tar:
        for r in records:
            p=selected[r['path']];t=tarfile.TarInfo(r['path']);t.size=r['bytes'];t.mode=r['mode'];t.mtime=0
            with p.open('rb')as f:tar.addfile(t,f)
            assert info(p)=={k:v for k,v in r.items()if k not in('path','original_path')}
    archive.chmod(0o644);unread={r['path']:r for r in records}
    with tarfile.open(archive,'r:xz')as tar:
        members=tar.getmembers();assert len(members)==len(records)
        for m in members:
            assert m.isfile()and m.name in unread;r=unread.pop(m.name);assert m.size==r['bytes']and m.mode==r['mode']
            h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(m.size).encode()+b'\0')
            with tar.extractfile(m)as f:
                while b:=f.read(1048576):h.update(b);g.update(b)
            assert h.hexdigest()==r['sha256']and g.hexdigest()==r['git_blob']
    assert not unread
    index=dict(schema='heptatorch.original35.ai395-reader-owner-complete-records.v1',status='PASS_ALL_SELECTED_ORIGINAL_BYTES_ARCHIVED_AND_INDEPENDENTLY_REREAD',archive={k:v for k,v in info(archive).items()if k!='source_identity'},member_count=len(records),member_bytes=sum(r['bytes']for r in records),files=records,omitted_unchanged_candidate_copies=omitted,whole_failed_reader_v1_v2_v3_and_owner_v1_v2_preserved=True,owner_v3='PASS_ALL99_FE_AND_ALL27_CONSTRUCTOR_SOURCE_DOMAINS_ONLY',owner_integration_v1='PASS_ALL206_ORIGINAL_SOURCE_INVERSES_AND_COMPLETE_OWNER_HELPER_INTEGRATION_ONLY',original_light7='FAIL_TWO_SOURCE_COMMAND_DOMAINS_BLOCKED_FIVE_PASS',original_source_domain=206,original_group_count=35,original_case_count=16365,original_F64_view_cases=1124,original_F64_view_sessions=1175,changed_original_receipt_bytes=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,complete_PyTorch_rewrite=False)
    p=OUT/'index.json'
    with p.open('x')as f:f.write(json.dumps(index,sort_keys=True,indent=2)+'\n')
    p.chmod(0o644)
    print(json.dumps(dict(status=index['status'],member_count=len(records),member_bytes=index['member_bytes'],archive=info(archive),index=info(p)),sort_keys=True),flush=True)

if __name__=='__main__':main()
