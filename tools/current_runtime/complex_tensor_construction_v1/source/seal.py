#!/usr/bin/env python3
"""Complete selected construction source/observation custody; native product exclusions are explicit."""
import base64,gzip,hashlib,json,lzma,os,pathlib,stat,tarfile,time
R=pathlib.Path('/var/tmp/HeptaTorch-complex-tensor-construction-v1')
F=pathlib.Path('/var/tmp/HeptaTorch-complex-ieee640-root-v2/torch-v2')
PEER=pathlib.Path('/var/tmp/HeptaTorch-scan480-partition-capacity-v1/complex-construction-peer-review-v1')
P=pathlib.Path(__file__).resolve().parent.parent
NS='tools/current_runtime/complex_tensor_construction_v1'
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
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(encode(obj));f.flush();os.fsync(f.fileno())
class TarHash:
 def __init__(self,f):self.f=f;self.h=hashlib.sha256();self.n=0
 def write(self,b):self.h.update(b);self.n+=len(b);return self.f.write(b)
 def flush(self):self.f.flush()
begun=time.monotonic();Q.mkdir(parents=True,exist_ok=False);selected={};omitted=[]
def add(alias,p):
 need(alias not in selected or selected[alias]==p,'alias collision');need(p.is_file()and not p.is_symlink(),'required original '+str(p));selected[alias]=p
def tree(alias,root):
 need(root.is_dir()and not root.is_symlink(),'required tree '+str(root))
 for p in sorted(root.rglob('*')):
  if p.is_dir():continue
  add(alias+'/'+p.relative_to(root).as_posix(),p)
def row(alias,p):
 before=physical(p);need(stat.S_ISREG(before[2])and before[-1]==1,'regular single original');n,h=digest(p);need(physical(p)==before,'complete stable original read')
 return dict(path=alias,original_path=str(p),bytes=n,sha256=h,mode=stat.S_IMODE(before[2]),physical=before)
for f in sorted(R.rglob('*')):
 if f.is_dir():continue
 rel=f.relative_to(R).as_posix();excluded=(
  rel.startswith('materialized-v1/toolchain/')or
  rel.startswith('materialized-v1/candidate/tools/current_runtime/source/')and f.name!='manifest.json'or
  rel.startswith('original-check-only-v1/')and f.suffix=='.hepta'or
  rel.startswith('cold-v1/native/')and f.name!='build.json'and f.suffix!='.stderr')
 if excluded:omitted.append(row('construction/'+rel,f))
 else:add('construction/'+rel,f)
tree('reference640',F);tree('peer',PEER);tree('package-tools',P/'package-source');tree('additional-sdk',P/'additional-sdk')
save(P/'selected-exclusions.json',dict(reason='separate complete native-product custody; source and observations are selected complete members',members=omitted,members_count=len(omitted),bytes=sum(x['bytes']for x in omitted),full_native_custody_included=False))
add('package-context/selected-exclusions.json',P/'selected-exclusions.json')
rows=[];unique={}
for alias,p in sorted(selected.items()):
 r=row(alias,p);rows.append(r)
 if r['sha256']in unique:need(unique[r['sha256']]['bytes']==r['bytes'],'CAS identity')
 else:unique[r['sha256']]=dict(bytes=r['bytes'],source=str(p),physical=r['physical'])
save(P/'source-physical-before.json',rows);archive=P/'selected-originals.tar.xz'
with lzma.open(archive,'xb',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=3)as xf:
 sink=TarHash(xf)
 with tarfile.open(fileobj=sink,mode='w|',format=tarfile.USTAR_FORMAT)as tf:
  for h,r in sorted(unique.items()):
   f=pathlib.Path(r['source']);need(physical(f)==r['physical'],'identity before tar member');info=tarfile.TarInfo('cas/'+h);info.size=r['bytes'];info.mode=0o644;info.uid=info.gid=info.mtime=0;info.uname=info.gname=''
   with f.open('rb')as src:tf.addfile(info,src)
   need(physical(f)==r['physical'],'identity after tar member')
 tar=dict(bytes=sink.n,sha256=sink.h.hexdigest())
an,ah=digest(archive);seen=set()
with lzma.open(archive,'rb')as xf,tarfile.open(fileobj=xf,mode='r|')as tf:
 for info in tf:
  need(info.isfile()and info.name.startswith('cas/')and len(info.name)==68,'regular CAS member');h=info.name[4:];need(h in unique and h not in seen and info.size==unique[h]['bytes']and info.mode==0o644,'complete CAS population')
  mh=hashlib.sha256();n=0
  with tf.extractfile(info)as src:
   while b:=src.read(65536):mh.update(b);n+=len(b)
  need((n,mh.hexdigest())==(unique[h]['bytes'],h),'whole decoded CAS bytes');seen.add(h)
need(seen==set(unique),'all selected contents')
for r in rows+omitted:
 f=pathlib.Path(r['original_path']);need(physical(f)==r['physical']and digest(f)==(r['bytes'],r['sha256']),'all source originals stable')
save(P/'source-physical-after.json',rows)
def parts(raw_source,prefix):
 out=[]
 with raw_source.open('rb')as f:
  ordinal=0
  while data:=f.read(180000):
   encoded=base64.b64encode(data)+b'\n';rel=f'{prefix}/part-{ordinal:04d}.b64';dest=Q/rel;dest.parent.mkdir(parents=True,exist_ok=True)
   with dest.open('xb')as dst:dst.write(encoded)
   out.append(dict(path=rel,bytes=len(data),sha256=sha(data),encoded_bytes=len(encoded),encoded_sha256=sha(encoded)));ordinal+=1
 return out
archiveparts=parts(archive,'archive')
index=dict(schema='heptatorch.complex-construction.selected-source-custody.v1',members=rows,members_count=len(rows),logical_bytes=sum(r['bytes']for r in rows),cas=[dict(sha256=h,bytes=r['bytes'])for h,r in sorted(unique.items())],archive=dict(bytes=an,sha256=ah,parts=archiveparts),tar=tar,omitted_members=len(omitted),full_native_custody_included=False,source33_qualified=False,original35_qualified=False,default_promoted=False)
indexraw=encode(index);(P/'complete-index.json').write_bytes(indexraw);compressed=gzip.compress(indexraw,compresslevel=6,mtime=0);(P/'complete-index.json.gz').write_bytes(compressed)
save(Q/'index-envelope.json',dict(schema='heptatorch.gzip-index-envelope.v1',raw=dict(bytes=len(indexraw),sha256=sha(indexraw)),gzip=dict(bytes=len(compressed),sha256=sha(compressed)),parts=parts(P/'complete-index.json.gz','index')))
copies={
 'README.md':P/'package-source/README.md','verify.py':P/'package-source/verify.py','source/seal.py':P/'package-source/seal.py',
 'source/generate.py':R/'source-v1/generate.py',
 'source/constructor.before.hepta':R/'materialized-v1/delta/before/scalar_previous_typed_from_wire.hepta',
 'source/constructor.after.hepta':R/'materialized-v1/delta/after/scalar_previous_typed_from_wire.hepta',
 'source/source-change.json':R/'materialized-v1/delta/source-change.json',
 'source/unit27.before.hepta':R/'materialized-v1/delta/scan3920v1_27.before.hepta',
 'source/unit27.after.hepta':R/'materialized-v1/delta/scan3920v1_27.after.hepta',
 'source/manifest.before.json':R/'materialized-v1/delta/manifest.before.json',
 'source/manifest.after.json':R/'materialized-v1/delta/manifest.after.json',
 'source/verify_observations.py':R/'comparison-source-v2/verify.py',
 'source/verify_observations.before.py':R/'comparison-source-v1/verify.py',
 'source/verify_cold.py':R/'regression-controller-v1/verify_cold.py',
 'source/verify_cold.before.py':R/'regression-controller-v1/verify_cold.before.py',
 'source/cold-reader-inverse.json':R/'regression-controller-v1/cold-reader-inverse.json',
 'source/cold_controller.py':R/'cold-preparation-v1/cold_controller.py',
 'source/cold_controller.before.py':R/'cold-preparation-v1/cold_controller.before.py',
 'source/cold-controller-inverse.json':R/'cold-preparation-v1/controller-inverse.json',
 'source/python/source-change.json':R/'materialized-v1/python-delta/source-change.json',
 'fixtures/original75.json':R/'frozen-v3/matrix.json',
 'fixtures/canonical75.json':R/'frozen-v4/matrix.json',
 'fixtures/run.py':R/'frozen-v3/run.py',
 'fixtures/original-plan.json':R/'frozen-v3/frozen-plan.json',
 'fixtures/canonical-plan.json':R/'frozen-v4/frozen-plan.json',
 'fixtures/two-control-inverse.json':R/'frozen-v4/matrix-control-inverse.json',
 'evidence/source-report.json':R/'materialized-v1/source-report.json',
 'evidence/baseline-original75-report.json':R/'baseline-native-v1/report.json',
 'evidence/torch55-report.json':R/'torch-v1/report.json',
 'evidence/new-canonical75-report.json':R/'candidate-native-v1/report.json',
 'evidence/construction-comparison.json':R/'comparison-v2/report.json',
 'evidence/old-bindings640.json':R/'comparison640-v1/report.json',
 'evidence/old-bindings-forward32.json':R/'forward32-v1/report.json',
 'evidence/old-bindings-reverse32.json':R/'reverse32-v1/report.json',
 'evidence/new-bindings640.json':R/'new-bindings-comparison640-v1/report.json',
 'evidence/new-bindings-forward32.json':R/'new-bindings-forward32-v1/report.json',
 'evidence/new-bindings-reverse32.json':R/'new-bindings-reverse32-v1/report.json',
 'evidence/cold-build.json':R/'cold-v1/native/build.json',
 'evidence/cold-readback-report.json':R/'cold-readback-v1/report.json',
 'evidence/new-binding-pins.json':R/'new-bindings-regression-controller-v1/binding-pins.json',
 'evidence/selected-exclusions.json':P/'selected-exclusions.json'
}
for name in('_tensor.py','_rankn.py'):
 for state in('before','after'):copies['source/python/'+state+'/'+name]=R/'materialized-v1/python-delta'/state/name
 copies['source/python/'+name+'.diff']=R/'materialized-v1/python-delta'/(name+'.diff')
for f in sorted((R/'materialized-v1/bindings/python/heptatorch').glob('*.py')):copies['bindings/python/heptatorch/'+f.name]=f
for name in('run_native_subject.py','verify_new_subject.py','subject-binding.json'):
 for suffix in('', '.inverse.json', '.before'):
  f=R/'new-bindings-regression-inputs/ieee640'/(name+suffix)
  if f.is_file():copies['source/new-bindings/'+name+suffix]=f
copies['source/new-bindings/subject-binding.inverse.json']=R/'new-bindings-regression-inputs/ieee640/subject-binding.inverse.json'
for alias,f in copies.items():
 dest=Q/alias;dest.parent.mkdir(parents=True,exist_ok=True)
 with f.open('rb')as src,dest.open('xb')as dst:
  while b:=src.read(65536):dst.write(b)
 dest.chmod(0o644);need(digest(dest)==digest(f),'exact public source copy')
report=dict(status='PASS_SELECTED_COMPLEX_CONSTRUCTION_SOURCE_SEAL',selected_originals=len(rows),logical_bytes=index['logical_bytes'],unique_cas=len(unique),unique_bytes=sum(r['bytes']for r in unique.values()),archive=dict(bytes=an,sha256=ah,parts=len(archiveparts)),tar=tar,all_selected_original_bytes_modes_physical_unchanged=True,excluded_native_product_members=len(omitted),excluded_bytes=sum(x['bytes']for x in omitted),full_native_custody_included=False,source33_qualified=False,original35_qualified=False,default_promoted=False,elapsed_seconds=time.monotonic()-begun)
save(P/'seal-report.json',report);save(Q/'evidence/seal-report.json',report)
members=[]
for f in sorted(Q.rglob('*')):
 if f.is_file():
  n,h=digest(f);members.append(dict(path=f.relative_to(Q).as_posix(),bytes=n,sha256=h))
save(Q/'publication-manifest.json',dict(schema='heptatorch.complex-construction.source-publication.v1',namespace=NS,members=members,members_count=len(members),full_native_custody_included=False,source33_qualified=False,original35_qualified=False,default_promoted=False))
prepared=[]
for f in sorted(Q.rglob('*')):
 if f.is_file():
  b=f.read_bytes();prepared.append(dict(path=NS+'/'+f.relative_to(Q).as_posix(),source=str(f),bytes=len(b),sha256=sha(b),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),mode='100644'))
save(P/'prepared-rows.json',prepared)
print(json.dumps(dict(status=report['status'],selected_originals=len(rows),logical_bytes=index['logical_bytes'],archive=report['archive'],public_files=len(prepared),manifest=digest(Q/'publication-manifest.json'),prepared=digest(P/'prepared-rows.json')),sort_keys=True))
