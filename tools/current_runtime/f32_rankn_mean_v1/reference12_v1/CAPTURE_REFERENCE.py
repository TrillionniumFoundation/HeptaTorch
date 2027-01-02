#!/usr/bin/env python3
"""Read-only complete capture of an already completed fixed reference. Executes no archive member."""
from pathlib import Path
import base64,hashlib,json,os,resource,signal,stat,time,zipfile
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
os.nice(max(0,19-os.nice(0)))
ROOT=Path('/tmp/heptatorch-f32-rankn-mean-reference-r72-v1')
OUT=ROOT/'custody-v1'
FIXED=[{"path":"ACTUAL_REFERENCE_REPORT.v1.json","bytes":294676,"sha256":"cdb7cf082b9c271fde912d0b37c41e10e4b089d87f2200ddcc571ce4b1d82f41"},{"path":"MATERIALIZATION_LF_REPAIR.json","bytes":2644,"sha256":"2394f16c0dae5f1742409c91266b3a53237d103fa91689c41d6cffd91dc62fd4"},{"path":"REQUEST_REFERENCE.v1.json","bytes":3851,"sha256":"ff18a02b0a1807cd28e0b0acd856f8dbefb6bccdc2c7fbc2e91f9c3bea5f7ccd"},{"path":"controls/CHECK_MEAN12_REFERENCE.py","bytes":16068,"sha256":"0c5bcb55d734ee178af55b6daf41747c07ba3775af1a098027589792b93b0864"},{"path":"controls/PLAN12_MEAN.json","bytes":44983,"sha256":"5ff607e3bf86fe7454af6e7dc70cb5a3f82349a9936e09f0bde4153d8012cbde"},{"path":"controls/PROC_EXIT_PIPE_SUPERVISOR.v3.py","bytes":15445,"sha256":"26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0"},{"path":"controls/RUN_MEAN12_REFERENCE_ONCE.py","bytes":4584,"sha256":"3a75c8e1d4d2616824bfae83b056b1226eda6e42d1623f4488b9c76a9100995d"},{"path":"controls/SUM_COMMON.py","bytes":5118,"sha256":"262d9fe64d3b5815987c9bd599d1363f89cee555f3e144d19dcf1aabd403e74c"},{"path":"process-v1/REQUEST.json","bytes":3851,"sha256":"ff18a02b0a1807cd28e0b0acd856f8dbefb6bccdc2c7fbc2e91f9c3bea5f7ccd"},{"path":"process-v1/TERMINAL.json","bytes":2885,"sha256":"4a32444bdd11a641f6f4c0bbea9c46781ccb284bb82b0cb984646bac51432a99"},{"path":"process-v1/stderr.original.log","bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},{"path":"process-v1/stdout.original.log","bytes":1511,"sha256":"e407b1cdf049380aae4a3e133e44cbf86701076aa53eb548e9bc407ca2bb893e"},{"path":"result-v1/REPORT.json","bytes":294676,"sha256":"cdb7cf082b9c271fde912d0b37c41e10e4b089d87f2200ddcc571ce4b1d82f41"},{"path":"result-v1/case-00.RESULT.json","bytes":14294,"sha256":"284d3b3eb2616632c98cc12238b8c6a8aff4486593a2e1f78e77630ef6669d2f"},{"path":"result-v1/case-01.RESULT.json","bytes":37638,"sha256":"05ac247a599eb6e84c28a0ec5e6b57dc5095dd86fe233f1d82e50206f4a5e92c"},{"path":"result-v1/case-02.RESULT.json","bytes":24571,"sha256":"763ce9d84a8786aeb8a95013dbe03a8ef6f86149bc390a6c7be13084f2c46b63"},{"path":"result-v1/case-03.RESULT.json","bytes":20448,"sha256":"91360650ff4c72799f1cf412201876b967bb84c07a4806ff90b4eaedc0e0a6b4"},{"path":"result-v1/case-04.RESULT.json","bytes":30817,"sha256":"a752d89e4b8df6aa651923a8ff44c1121eec5be3acc2d6cba6600f0f7c78911a"},{"path":"result-v1/case-05.RESULT.json","bytes":39684,"sha256":"2742c0902fc3f26ac703104401cc2ba34c9239ad1c9b8eefa9481a0c8c92f0ce"},{"path":"result-v1/case-06.RESULT.json","bytes":16331,"sha256":"0f9ddaff1091c6595caeb5abe8e9ef89d74f1c9bd9d217bc397877fddd6c6c55"},{"path":"result-v1/case-07.RESULT.json","bytes":10629,"sha256":"32332b900c45181ea2cbd0147fde441cc88e62312aa356b207b1eebb71e1d0a1"},{"path":"result-v1/case-08.RESULT.json","bytes":20374,"sha256":"f6ad31db57aaa1cf79bf6a778459250f726acbb7a036d4ab3f23b4caef835ed1"},{"path":"result-v1/case-09.RESULT.json","bytes":26033,"sha256":"deff59942a65d50aeb9bfea71a8437e2fa672d697d2b8996c08c804f366e8c38"},{"path":"result-v1/case-10.RESULT.json","bytes":9973,"sha256":"d4b863a9fdc468f02d0fa1bea332a3ff1fe98228080c57123451675e2aa3234f"},{"path":"result-v1/case-11.RESULT.json","bytes":10599,"sha256":"c0e03aff4d4bf808c0e58b791d83ea01b6387d8b481cb8ba733cb186c4dd642e"}]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def version(p):
 s=p.lstat()
 assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
 return [str(getattr(s,k)) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]
start=time.monotonic();before={};files=[]
assert not OUT.exists()
for x in FIXED:
 p=ROOT/x['path'];v=version(p);b=p.read_bytes()
 assert pin(b)['bytes']==x['bytes'] and pin(b)['sha256']==x['sha256'] and version(p)==v
 before[x['path']]=v
 files.append(dict(path=x['path'],content=pin(b),mode=stat.S_IMODE(p.stat().st_mode),physical_version_decimal=v))
assert set(before)=={str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file()}
OUT.mkdir()
manifest=enc(dict(schema='heptatorch.mean12.reference.complete-capture.v1',files=files,original_root=str(ROOT),original_exec_session=17471,archive_members_executed=False))
save(OUT/'MANIFEST.json',manifest)
with zipfile.ZipFile(OUT/'complete.zip','x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for x in files+[dict(path='CAPTURE_MANIFEST.json',mode=0o644)]:
  b=manifest if x['path']=='CAPTURE_MANIFEST.json' else (ROOT/x['path']).read_bytes()
  i=zipfile.ZipInfo(x['path'],date_time=(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|x['mode'])<<16;i.compress_type=zipfile.ZIP_DEFLATED
  z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
restored=OUT/'restored';restored.mkdir();records=[]
with zipfile.ZipFile(OUT/'complete.zip') as z:
 assert len(z.infolist())==len(files)+1
 for i in z.infolist():
  b=z.read(i);p=restored/i.filename;p.parent.mkdir(parents=True,exist_ok=True);save(p,b)
  mode=(i.external_attr>>16)&0o777;os.chmod(p,mode)
  assert p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==mode
  if i.filename!='CAPTURE_MANIFEST.json':
   x=next(x for x in files if x['path']==i.filename)
   assert pin(b)==x['content'] and mode==x['mode']
  else:assert b==manifest
  records.append(dict(path=i.filename,content=pin(b),mode=mode,CRC32=f'{i.CRC:08x}'))
for x in files:
 p=ROOT/x['path'];assert version(p)==before[x['path']] and pin(p.read_bytes())==x['content']
archive=(OUT/'complete.zip').read_bytes()
report=dict(schema='heptatorch.mean12.reference.complete-capture-result.v1',status='PASS',ZIP=pin(archive),ZIP_members=len(records),expanded_bytes=sum(x['content']['bytes'] for x in records),members=records,manifest=pin(manifest),all_originals_unchanged=True,independent_V8_DEFLATE_EOF_required=True,archive_members_executed=False,CPU_seconds=time.process_time(),wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19))
save(OUT/'REPORT.json',enc(report))
print(json.dumps(dict(report=report,archive_base64=base64.b64encode(archive).decode())))
