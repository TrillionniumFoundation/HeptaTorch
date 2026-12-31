#!/usr/bin/env python3
"""Preserve exact existing original3043 evidence and whole source records."""
import gzip,hashlib,io,json,os,re,resource,signal,tarfile,time
from pathlib import Path
BASE=Path('/tmp/heptatorch-numeric-bulk53010261956-phase-audit-v2')
OUT=Path('/tmp/heptatorch-numeric-bulk53010261956-phase-capsule-v1')
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 need(p.read_bytes()==b,'whole create-only readback '+str(p))
def functions(b):
 s=b.decode();m=list(re.finditer(r'^fn\s+([^\s(]+)',s,re.M))
 return {x[1]:s[x.start():m[i+1].start() if i+1<len(m) else len(s)] for i,x in enumerate(m)}
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19)
 signal.alarm(120);start=time.monotonic();need(not OUT.exists(),'fresh capsule destination');OUT.mkdir()
 report=BASE/'REPORT.json';need(pin(report.read_bytes())==dict(bytes=5002180,sha256='9c05ae75ff182c652fe559cad3383e631b922bde299c8343a367dd225da8f5'.replace('3a367dd','3a36767dd')),'whole actual v2 report')
 old_path='bootstrap/canonical110/source82/tools/current_runtime/source/units/owners.hepta';new_path='restored/source82/tools/current_runtime/source/units/owners.hepta'
 old=(BASE/'original'/old_path).read_bytes();new=(BASE/'original'/new_path).read_bytes()
 need(pin(old)==dict(bytes=20509,sha256='7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806'),'whole original canonical Owner')
 need(pin(new)==dict(bytes=47552,sha256='fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb'),'whole actual bulk Owner')
 of=functions(old);nf=functions(new)
 changed=sorted(n for n in of.keys()&nf.keys()if of[n]!=nf[n]);added=sorted(nf.keys()-of.keys());removed=sorted(of.keys()-nf.keys())
 relation=dict(schema='heptatorch.original-bulk-canonical-owner-complete-source-comparison.v1',source_only=True,native_executed=False,original_artifact=18357090323,
 original_zip=dict(bytes=291718593,sha256='0ef327f7b8981f8e1d54287bb62648120e0cd5dd15048cdefd00ce1097273794'),
 before=dict(pin(old),original_zip_member=old_path,whole_utf8=old.decode()),after=dict(pin(new),original_zip_member=new_path,whole_utf8=new.decode()),
 changed_existing_complete_declarations=changed,added_complete_declarations=added,removed_declarations=removed,
 all_original_declarations=[dict(name=n,before=pin(of[n].encode()),after=pin(nf[n].encode())if n in nf else None,whole_unchanged=n in nf and nf[n]==of[n])for n in sorted(of)],
 added_declarations=[dict(name=n,pin=pin(nf[n].encode()),whole_utf8=nf[n])for n in added],
 claims_no_semantic_equivalence_from_textual_comparison=True)
 put(BASE/'CANONICAL_TO_ACTUAL_BULK_OWNER_COMPLETE_RELATION.json',enc(relation))
 files=[report,BASE/'EXTERNAL_OWNER_STATIC_CLOSURE.json',BASE/'CANONICAL_TO_ACTUAL_BULK_OWNER_COMPLETE_RELATION.json']
 files+=sorted((BASE/'original').rglob('*'));files+=sorted((BASE/'controls').rglob('*'))
 files+=sorted(p for p in (BASE/'source-records').iterdir()if p.is_file())
 files+=sorted(BASE.glob('SESSION-*.json'));files=[p for p in files if p.is_file()]
 names=[p.relative_to(BASE).as_posix()for p in files];need(len(names)==len(set(names)),'unique capsule paths')
 rows=[]
 target=OUT/'COMPLETE_PHASE_SOURCE_EVIDENCE.tar.gz'
 with target.open('xb')as raw:
  with gzip.GzipFile(filename='',mode='wb',compresslevel=9,fileobj=raw,mtime=0)as gz:
   with tarfile.open(fileobj=gz,mode='w|',format=tarfile.PAX_FORMAT)as tar:
    for p,n in zip(files,names):
     b=p.read_bytes();t=tarfile.TarInfo(n);t.size=len(b);t.mode=0o644;t.uid=t.gid=t.mtime=0;t.uname=t.gname='';tar.addfile(t,io.BytesIO(b))
     rows.append(dict(path=n,**pin(b),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()))
 with tarfile.open(target,'r:gz')as tar:
  members=tar.getmembers();need([x.name for x in members]==names,'all capsule order and paths')
  for m,row,p in zip(members,rows,files):
   b=tar.extractfile(m).read();need(pin(b)=={k:row[k]for k in('bytes','sha256')}and p.read_bytes()==b,'full capsule readback '+m.name)
 raw=target.read_bytes();manifest=dict(schema='heptatorch.original-bulk-complete-phase-source-capsule.v1',status='PASS_COMPLETE_LOSSLESS_READBACK',
 native_executed=False,original_worker_rerun=False,raw_original_zip_included=False,
 original_artifact=18357090323,original_zip=relation['original_zip'],capsule=dict(path=target.name,**pin(raw)),files=rows,file_count=len(rows),logical_bytes=sum(x['bytes']for x in rows),
 first_analysis_status='ACTUAL_SIGALRM_AFTER_13_SESSIONS_EXIT_142_NO_FULL_REPORT',resumed_analysis_status='PASS_FINAL_ORIGINAL_CANONICAL0003_AND_ALL_OWNER_CENSUS',
 original_per_frame_wall_and_CPU=None,qualification_not_claimed=True,
 owner_comparison=dict(changed=changed,added=added,removed=removed),elapsed_seconds=time.monotonic()-start)
 put(OUT/'CAPSULE.MANIFEST.json',enc(manifest));signal.alarm(0)
 print(json.dumps({k:v for k,v in manifest.items()if k!='files'},sort_keys=True))
if __name__=='__main__':main()
