#!/usr/bin/env python3
"""Seal selected complete source/report records; full native custody follows separately."""
import base64,hashlib,json,lzma,os,pathlib,stat,tarfile,time
R=pathlib.Path('/var/tmp/HeptaTorch-complex-ieee640-semantic-fix-v1')
F=pathlib.Path('/var/tmp/HeptaTorch-complex-ieee640-root-v2')
A=pathlib.Path('/var/tmp/HeptaTorch-complex-ieee640-compat-review-v1')
P=pathlib.Path(__file__).resolve().parent.parent
NS='tools/current_runtime/complex_ieee640_operation_order_v1'
Q=P/'repository'/NS
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
 h=hashlib.sha256();n=0
 with p.open('rb')as f:
  while b:=f.read(65536):n+=len(b);h.update(b)
 return n,h.hexdigest()
def physical(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def save(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x')as f:json.dump(obj,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
class TarHash:
 def __init__(self,f):self.f=f;self.h=hashlib.sha256();self.n=0
 def write(self,b):self.h.update(b);self.n+=len(b);return self.f.write(b)
 def flush(self):self.f.flush()
begun=time.monotonic();Q.mkdir(parents=True,exist_ok=False);selected={}
def add(alias,p):
 need(alias not in selected or selected[alias]==p,'alias collision');need(p.is_file()and not p.is_symlink(),'required original '+str(p));selected[alias]=p
def tree(alias,root):
 need(root.is_dir()and not root.is_symlink(),'required tree '+str(root))
 for p in sorted(root.rglob('*')):
  if p.is_dir():continue
  add(alias+'/'+p.relative_to(root).as_posix(),p)
def direct(alias,root):
 need(root.is_dir(),'required direct root')
 for p in sorted(root.iterdir()):
  if p.is_file():add(alias+'/'+p.name,p)
for rel in('source','materialized-v1/delta','model-v1','source-preparation-v1','cold-readback-control-v1','cold-readback-v1','candidate-test-controller-v1','actual640-and64-control-v1','tests','selection143-control-v1','regression346-control-v1','upstream'):
 tree('semantic/'+rel,R/rel)
for rel in('materialized-v1','check-only-v1','cold-v1','comparison640-v1','native640-v1','forward32-v1','reverse32-v1','selection143-v1','regressions322-v1','nested24-v1'):
 direct('semantic/'+rel,R/rel)
add('semantic/cold-v1/native/build.json',R/'cold-v1/native/build.json')
tree('original-differential',A)
for name in('cases-v1.json','run_ieee.py','verify_ieee.py','frozen-plan.json'):
 add('reference/'+name,F/name)
for rel in('comparison-v1','torch-v2'):
 direct('reference/'+rel,F/rel)
tree('package-tools',P/'package-source')
rows=[];unique={}
for alias,p in sorted(selected.items()):
 b=physical(p);need(stat.S_ISREG(b[2])and b[-1]==1,'regular single original');n,h=digest(p);need(physical(p)==b,'stable complete read')
 row=dict(path=alias,original_path=str(p),bytes=n,sha256=h,mode=stat.S_IMODE(b[2]),physical=b);rows.append(row)
 if h in unique:need(unique[h]['bytes']==n,'CAS identity')
 else:unique[h]=dict(bytes=n,source=str(p),physical=b)
save(P/'source-physical-before.json',rows);archive=P/'selected-source-originals.tar.xz'
with lzma.open(archive,'xb',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=3)as xf:
 sink=TarHash(xf)
 with tarfile.open(fileobj=sink,mode='w|',format=tarfile.USTAR_FORMAT)as tf:
  for h,row in sorted(unique.items()):
   p=pathlib.Path(row['source']);need(physical(p)==row['physical'],'identity before archive member')
   info=tarfile.TarInfo('cas/'+h);info.size=row['bytes'];info.mode=0o644;info.uid=info.gid=info.mtime=0;info.uname=info.gname=''
   with p.open('rb')as f:tf.addfile(info,f)
   need(physical(p)==row['physical'],'identity after archive member')
 tar=dict(bytes=sink.n,sha256=sink.h.hexdigest())
an,ah=digest(archive);seen=set()
with lzma.open(archive,'rb')as xf,tarfile.open(fileobj=xf,mode='r|')as tf:
 for info in tf:
  need(info.isfile()and info.name.startswith('cas/')and len(info.name)==68,'regular CAS member');h=info.name[4:];need(h in unique and h not in seen and info.size==unique[h]['bytes']and info.mode==0o644,'CAS population');mh=hashlib.sha256();mn=0
  with tf.extractfile(info)as f:
   while b:=f.read(65536):mh.update(b);mn+=len(b)
  need((mn,mh.hexdigest())==(unique[h]['bytes'],h),'whole decoded member');seen.add(h)
need(seen==set(unique),'all content')
for row in rows:
 p=pathlib.Path(row['original_path']);need(physical(p)==row['physical']and digest(p)==(row['bytes'],row['sha256']),'all selected originals unchanged')
save(P/'source-physical-after.json',rows)
(Q/'archive').mkdir();parts=[]
with archive.open('rb')as f:
 i=0
 while b:=f.read(180000):
  encoded=base64.b64encode(b)+b'\n';rel=f'archive/part-{i:04d}.b64';(Q/rel).write_bytes(encoded);parts.append(dict(path=rel,bytes=len(b),sha256=sha(b),encoded_bytes=len(encoded),encoded_sha256=sha(encoded)));i+=1
index=dict(schema='heptatorch.complex-ieee640.selected-source-custody.v1',members=rows,members_count=len(rows),logical_bytes=sum(r['bytes']for r in rows),cas=[dict(sha256=h,bytes=r['bytes'])for h,r in sorted(unique.items())],archive=dict(bytes=an,sha256=ah,parts=parts),tar=tar,full_native_custody_included=False,source33_qualified=False,original35_qualified=False,default_promoted=False)
save(Q/'complete-index.json',index)
copies={
 'README.md':P/'package-source/README.md','verify.py':P/'package-source/verify.py','source/seal.py':P/'package-source/seal.py',
 'source/generate.py':R/'source/generate.py','source/model.py':R/'source/model.py',
 'source/forward.before.hepta':R/'materialized-v1/delta/before/complex_scalar_binary_forward_v1.hepta',
 'source/forward.after.hepta':R/'materialized-v1/delta/after/complex_scalar_binary_forward_v1.hepta',
 'source/source-change.json':R/'materialized-v1/delta/source-change.json',
 'source/manifest.before.json':R/'materialized-v1/delta/manifest.before.json',
 'source/manifest.after.json':R/'materialized-v1/delta/manifest.after.json',
 'source/div64-import.hepta':R/'materialized-v1/delta/div64-import.hepta',
 'source/run_ieee.original.py':R/'tests/ieee640-v1/run_ieee.py',
 'source/run_native_subject.py':R/'tests/ieee640-v1/run_native_subject.py',
 'source/verify_ieee.original.py':R/'tests/ieee640-v1/verify_ieee.py',
 'source/verify_new_subject.py':R/'tests/ieee640-v1/verify_new_subject.py',
 'source/whole-file-inverses.json':R/'tests/ieee640-v1/whole-file-inverses.json',
 'source/subject-binding.json':R/'tests/ieee640-v1/subject-binding.json',
 'source/cold_controller.original.py':R/'source/cold_controller.original.py',
 'source/cold_controller.py':R/'source/cold_controller.py',
 'source/cold-controller-inverse.json':R/'source/cold-controller-inverse.json',
 'source/verify_cold.original.py':R/'source/verify_cold.original.py',
 'source/verify_cold.py':R/'source/verify_cold.py',
 'source/verify-cold-inverse.json':R/'source/verify-cold-inverse.json',
 'source/run_candidate_tests.py':R/'source/run_candidate_tests.py',
 'evidence/source-report.json':R/'materialized-v1/source-report.json',
 'evidence/model-report.json':R/'model-v1/report.json',
 'evidence/original-526-of-640-report.json':F/'comparison-v1/report.json',
 'evidence/original114-failed-cases.json':A/'failed-cases-compact.json',
 'evidence/new640-report.json':R/'comparison640-v1/report.json',
 'evidence/new-forward32-report.json':R/'forward32-v1/report.json',
 'evidence/new-reverse32-report.json':R/'reverse32-v1/report.json',
 'evidence/new-selection143-report.json':R/'selection143-v1/report.json',
 'evidence/new-regressions322-report.json':R/'regressions322-v1/report.json',
 'evidence/new-nested24-report.json':R/'nested24-v1/report.json',
 'evidence/cold-build.json':R/'cold-v1/native/build.json',
 'evidence/cold-readback-report.json':R/'cold-readback-v1/report.json',
 'evidence/upstream-provenance.json':R/'upstream/provenance.json',
 'upstream/LICENSE':R/'upstream/LICENSE'
}
for alias,p in copies.items():
 q=Q/alias;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes());q.chmod(0o644);need(digest(q)==digest(p),'exact public copy')
report=dict(status='PASS_SELECTED_IEEE640_SOURCE_SEAL',selected_originals=len(rows),logical_bytes=index['logical_bytes'],unique_cas=len(unique),unique_bytes=sum(r['bytes']for r in unique.values()),archive=dict(bytes=an,sha256=ah,parts=len(parts)),tar=tar,all_selected_original_bytes_modes_physical_unchanged=True,full_native_custody_included=False,source33_qualified=False,original35_qualified=False,default_promoted=False,elapsed_seconds=time.monotonic()-begun)
save(P/'seal-report.json',report);save(Q/'evidence/seal-report.json',report)
members=[]
for p in sorted(Q.rglob('*')):
 if p.is_file():
  n,h=digest(p);members.append(dict(path=p.relative_to(Q).as_posix(),bytes=n,sha256=h))
save(Q/'publication-manifest.json',dict(schema='heptatorch.complex-ieee640.source-publication.v1',namespace=NS,members=members,members_count=len(members),full_native_custody_included=False,source33_qualified=False,original35_qualified=False,default_promoted=False))
prepared=[]
for p in sorted(Q.rglob('*')):
 if p.is_file():
  b=p.read_bytes();prepared.append(dict(path=NS+'/'+p.relative_to(Q).as_posix(),source=str(p),bytes=len(b),sha256=sha(b),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()))
save(P/'prepared-rows.json',prepared)
print(json.dumps(dict(status=report['status'],selected_originals=len(rows),logical_bytes=index['logical_bytes'],archive=report['archive'],public_files=len(prepared),manifest=digest(Q/'publication-manifest.json'),prepared=digest(P/'prepared-rows.json')),sort_keys=True))
