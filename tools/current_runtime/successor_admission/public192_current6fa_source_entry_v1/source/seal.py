"""Stream-seal all current source-entry and return-audit originals without replaying a target."""
import base64,hashlib,json,lzma,pathlib,stat,tarfile,time
P=pathlib.Path('/var/tmp/HeptaTorch-public192-current-source-entry-publication-v1')
C=pathlib.Path('/var/tmp/HeptaTorch-public192-current-binding-compat-v1')
AF=pathlib.Path('/var/tmp/HeptaTorch-source33-sibling-return-audit-compat-final-v1')
NS='tools/current_runtime/successor_admission/public192_current6fa_source_entry_v1'
Q=P/'repository'/NS
def need(x,m):
 if not x:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  while b:=f.read(65536):h.update(b);n+=len(b)
 return n,h.hexdigest()
def physical(p):
 s=p.lstat();return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def save(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x') as f:json.dump(obj,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
class TarHash:
 def __init__(self,f):self.f=f;self.h=hashlib.sha256();self.n=0
 def write(self,b):self.h.update(b);self.n+=len(b);return self.f.write(b)
 def flush(self):self.f.flush()
begun=time.monotonic();Q.mkdir(parents=True,exist_ok=False)
roots=[('current',C)]+[('audit-v'+str(i),pathlib.Path('/var/tmp/HeptaTorch-source33-sibling-return-audit-compat-v'+str(i))) for i in range(1,5)]+[('audit-final',AF),('package-tools',P/'package-source')]
rows=[];unique={}
for label,root in roots:
 need(root.is_dir(),'original root '+str(root))
 for p in sorted(root.rglob('*')):
  before=physical(p)
  if stat.S_ISDIR(before[2]):continue
  need(stat.S_ISREG(before[2]) and before[-1]==1,'single regular original '+str(p))
  n,h=digest(p);need(physical(p)==before,'original changed during whole read '+str(p))
  rel=label+'/'+p.relative_to(root).as_posix()
  row={'path':rel,'original_path':str(p),'bytes':n,'sha256':h,'mode':stat.S_IMODE(before[2]),'physical':before};rows.append(row)
  if h in unique:need(unique[h]['bytes']==n,'CAS extent collision')
  else:unique[h]={'sha256':h,'bytes':n,'source':str(p)}
need(len({x['path'] for x in rows})==len(rows),'unique original names')
observed=json.loads((C/'real-entry-v1/actual-v1/complete-inputs.json').read_bytes());need(len(observed)==731,'actual observed population')
expected={x['path']:x for x in rows}
for old,row in observed.items():
 key='current/real-entry-v1/actual-v1/'+row['cas'];need(key in expected,'complete observed CAS')
 need((expected[key]['bytes'],expected[key]['sha256'])==(row['bytes'],row['sha256']),'complete observed captured bytes')
 p=pathlib.Path(old);need(physical(p)==row['physical'] and digest(p)==(row['bytes'],row['sha256']),'actual input unchanged at seal '+old)
save(P/'source-physical-before.json',rows)
archive=P/'complete-originals.tar.xz'
with lzma.open(archive,'xb',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=3) as xf:
 sink=TarHash(xf)
 with tarfile.open(fileobj=sink,mode='w|',format=tarfile.USTAR_FORMAT) as tf:
  for h,row in sorted(unique.items()):
   p=pathlib.Path(row['source']);original=next(x for x in rows if x['original_path']==str(p))
   need(physical(p)==original['physical'],'identity before CAS member')
   info=tarfile.TarInfo('cas/'+h);info.size=row['bytes'];info.mode=0o644;info.uid=0;info.gid=0;info.mtime=0;info.uname='';info.gname=''
   with p.open('rb') as f:tf.addfile(info,f)
   need(physical(p)==original['physical'],'identity after CAS member')
 tar={'bytes':sink.n,'sha256':sink.h.hexdigest()}
archive_n,archive_sha=digest(archive)
# Independently inspect every complete decompressed member; public reader also checks single XZ EOF.
seen=set()
with lzma.open(archive,'rb') as xf,tarfile.open(fileobj=xf,mode='r|') as tf:
 for info in tf:
  need(info.isfile() and info.name.startswith('cas/') and len(info.name)==68,'CAS member kind')
  h=info.name[4:];need(h in unique and h not in seen and info.mode==0o644 and info.size==unique[h]['bytes'],'CAS member population/extent')
  mh=hashlib.sha256();n=0
  with tf.extractfile(info) as f:
   while b:=f.read(65536):mh.update(b);n+=len(b)
  need(n==unique[h]['bytes'] and mh.hexdigest()==h,'independent full member bytes');seen.add(h)
need(seen==set(unique),'all CAS members present')
for row in rows:
 p=pathlib.Path(row['original_path']);need(physical(p)==row['physical'] and digest(p)==(row['bytes'],row['sha256']),'whole original unchanged after seal')
for old,row in observed.items():
 p=pathlib.Path(old);need(physical(p)==row['physical'] and digest(p)==(row['bytes'],row['sha256']),'observed input unchanged after seal')
save(P/'source-physical-after.json',rows)
(Q/'archive').mkdir();parts=[]
with archive.open('rb') as f:
 i=0
 while b:=f.read(180000):
  encoded=base64.b64encode(b)+b'\n';rel=f'archive/part-{i:04d}.b64';(Q/rel).write_bytes(encoded)
  parts.append({'path':rel,'bytes':len(b),'sha256':sha(b),'encoded_bytes':len(encoded),'encoded_sha256':sha(encoded)});i+=1
index={'schema':'heptatorch.public192-current6fa.complete-custody.v1','members':rows,'members_count':len(rows),'logical_bytes':sum(x['bytes'] for x in rows),'cas':[{'sha256':h,'bytes':r['bytes']} for h,r in sorted(unique.items())],'archive':{'bytes':archive_n,'sha256':archive_sha,'parts':parts},'tar':tar,'observed_inputs':observed,'observed_inputs_count':len(observed),'registered_inputs_count':717,'all_observed_inputs_physically_unchanged_at_seal':True,'source33_qualified':False,'original35_qualified':False,'default_promoted':False,'native_executed':False,'Torch_executed':False}
save(Q/'complete-index.json',index)
copies={
 'README.md':P/'package-source/README.md','verify.py':P/'package-source/verify.py','source/seal.py':P/'package-source/seal.py',
 'source/prepare-v1.py':C/'control-capture-v1/source-history/prepare-v1.py',
 'source/prepare-v2.py':C/'control-capture-v1/source-history/prepare-v2.py',
 'source/prepare-v3.py':C/'control-capture-v1/source-history/prepare-v3.py',
 'source/run_actual.before.py':C/'real-entry-v1/source/run_actual.before.py',
 'source/run_actual.py':C/'real-entry-v1/source/run_actual.py',
 'source/preflight.before.py':C/'real-entry-v1/source/before.py',
 'source/preflight.after.py':C/'real-entry-v1/source/after.py',
 'source/apply.py':C/'real-entry-v1/source/apply.py',
 'source/return_audit.py':AF/'source/audit.py',
 'source/return_review_input.json':AF/'source/review-input.json',
 'source-driver-inverse.json':C/'real-entry-v1/source-driver-inverse.json',
 'evidence/actual-report.json':C/'real-entry-v1/actual-v1/report.json',
 'evidence/strict-build-reader-gap.json':C/'prepared-v3/strict-build-reader-gap.json',
 'evidence/return-audit.json':AF/'actual-v1/report.json',
 'evidence/whole-file-inverses.json':C/'prepared-v3/whole-file-inverses.json'
}
for dst,src in copies.items():
 p=Q/dst;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(src.read_bytes());p.chmod(0o644)
report={'status':'PASS_COMPLETE_CURRENT_SOURCE_ENTRY_CUSTODY_SEAL','members':len(rows),'logical_bytes':index['logical_bytes'],'unique_cas':len(unique),'unique_bytes':sum(x['bytes'] for x in unique.values()),'observed_inputs':731,'registered_inputs':717,'actual_derivation_returns':2,'archive':{'bytes':archive_n,'sha256':archive_sha,'parts':len(parts)},'tar':tar,'all_original_bytes_modes_physical_unchanged':True,'all_observed_inputs_physically_unchanged':True,'native_executed':False,'Torch_executed':False,'source33_qualified':False,'original35_qualified':False,'default_promoted':False,'public192_numeric_executed':False,'elapsed_seconds':time.monotonic()-begun}
save(P/'seal-report.json',report);save(Q/'evidence/seal-report.json',report)
members=[]
for p in sorted(Q.rglob('*')):
 if p.is_file():
  b=p.read_bytes();members.append({'path':p.relative_to(Q).as_posix(),'bytes':len(b),'sha256':sha(b)})
save(Q/'publication-manifest.json',{'schema':'heptatorch.public192-current6fa.publication.v1','namespace':NS,'members':members,'members_count':len(members),'native_executed':False,'source33_qualified':False,'original35_qualified':False})
print(json.dumps({'status':report['status'],'members':len(rows),'logical_bytes':index['logical_bytes'],'unique_cas':len(unique),'archive':report['archive'],'public_files':len(members)+1,'manifest':digest(Q/'publication-manifest.json')},sort_keys=True))
