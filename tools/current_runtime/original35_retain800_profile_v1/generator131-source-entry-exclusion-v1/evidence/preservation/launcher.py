import base64,hashlib,json,lzma,os,stat,tarfile
from pathlib import Path
ROOT=Path('/var/tmp/HeptaTorch-original-generator131-source-entry-exclusion-v1')
OUT=Path('/var/tmp/HeptaTorch-generator131-source-entry-exclusion-preserved-v1')
JOB=Path('/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a291869f53-774e-ae7f')
PINS={'analysis.json':(5454463,'04dff8e68353f8c3cb62ab3c8fa03d9abb2d8f85782d1ee1c42167e6133a21de'),'raw-readback.json':(11859306,'420db4d32fbc2ee90bd8487f9ecb8ce63b83a9bbb30e043851ae93cf85ae6f06')}
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def sha(b):return hashlib.sha256(b).hexdigest()
def stable(p):
 assert p.absolute()==p.resolve(strict=True)
 before=p.lstat();assert stat.S_ISREG(before.st_mode)
 raw=p.read_bytes();after=p.lstat();physical={k:getattr(after,k) for k in FIELDS}
 assert all(getattr(before,k)==physical[k] for k in FIELDS)
 return raw,physical
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
OUT.mkdir(mode=0o700,exist_ok=False)
members=[];originals={}
for prefix,base in [('analysis',ROOT),('actual-job',JOB)]:
 files=sorted(p for p in base.rglob('*') if p.is_file()) if prefix=='analysis' else [base/name for name in ['request.json','started.json','child.json','exit.json','exit.witness.json','stdout.log','stderr.log','stdin.bin']]
 for p in files:
  raw,physical=stable(p);name=prefix+'/'+p.relative_to(base).as_posix()
  if prefix=='analysis' and p.name in PINS:assert (len(raw),sha(raw))==PINS[p.name]
  row={'path':name,'original_path':str(p),'bytes':len(raw),'sha256':sha(raw),'mode':stat.S_IMODE(physical['st_mode']),'physical':physical,'durable_metadata':prefix=='actual-job'}
  members.append(row);originals[name]=(p,physical)
assert len({x['path'] for x in members})==len(members)
analysis=json.loads((ROOT/'analysis.json').read_bytes());raw_readback=json.loads((ROOT/'raw-readback.json').read_bytes())
assert len(analysis['records'])==4113 and analysis['counts']=={'PROVED_NO_CORE_ENTRY':4107,'HOLD_ENTRY_OR_ALLOCATION_PATH':3,'HOLD_SOURCE_INTERPRETATION':3}
membership={r['pid']:r for r in raw_readback['original_sessions']+raw_readback['original_ABI_probes']}
unresolved=[dict(r,population_membership=membership[r['pid']]) for r in analysis['records'] if r['analysis']['status']!='PROVED_NO_CORE_ENTRY'];assert len(unresolved)==6
save(OUT/'unresolved-six.json',{'original_analysis':{'bytes':PINS['analysis.json'][0],'sha256':PINS['analysis.json'][1]},'records':unresolved,'classification_pending':True})
archive=OUT/'complete-source-entry-exclusion-v1.tar.xz'
with tarfile.open(archive,'w:xz',preset=6,format=tarfile.PAX_FORMAT) as tar:
 for row in members:
  p,physical=originals[row['path']];raw,now=stable(p);assert now==physical and (len(raw),sha(raw))==(row['bytes'],row['sha256'])
  item=tarfile.TarInfo(row['path']);item.size=row['bytes'];item.mode=row['mode'];item.mtime=0
  with p.open('rb') as f:tar.addfile(item,f)
expected={r['path']:r for r in members};seen=set();n=0
with tarfile.open(archive,'r|xz') as tar:
 for item in tar:
  assert item.name in expected and item.name not in seen and item.isfile();row=expected[item.name];assert item.mode==row['mode'] and item.size==row['bytes']
  h=hashlib.sha256();size=0
  with tar.extractfile(item) as f:
   while b:=f.read(1024*1024):h.update(b);size+=len(b)
  assert size==row['bytes'] and h.hexdigest()==row['sha256'];seen.add(item.name);n+=size
assert seen==set(expected)
with lzma.open(archive,'rb') as f:
 while f.read(1024*1024):pass
for row in members:
 raw,physical=stable(Path(row['original_path']));assert physical==row['physical'] and (len(raw),sha(raw))==(row['bytes'],row['sha256'])
archive_bytes=archive.read_bytes();parts=[];piece_root=OUT/'parts';piece_root.mkdir(mode=0o700)
for index,offset in enumerate(range(0,len(archive_bytes),48000)):
 raw=archive_bytes[offset:offset+48000];encoded=base64.b64encode(raw);p=piece_root/('%06d.b64'%index)
 with p.open('xb') as f:f.write(encoded)
 p.chmod(0o400);actual,physical=stable(p);assert actual==encoded
 version=':'.join(str(physical[k]) for k in ['st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns'])
 parts.append({'index':index,'path':str(p),'offset':offset,'bytes':len(encoded),'sha256':sha(encoded),'raw_bytes':len(raw),'raw_sha256':sha(raw),'version':version})
manifest={'schema':'heptatorch.generator131.source-entry-exclusion.complete-preservation.v1','status':'PASS_COMPLETE_NEW_ANALYSIS_SOURCE_REPORTS_AND_ACTUAL_JOB_PRESERVATION','original_job_id':'1a291869f53-774e-ae7f','original_request_digest':'0efad0a41dd5c1eb2d8e097fc5b11051b8bd86ab55e3816afb3abe088523db32','archive':{'path':str(archive),'bytes':len(archive_bytes),'sha256':sha(archive_bytes)},'member_count':len(members),'original_bytes':n,'members':members,'parts':parts,'classification_pending':True,'general_classifier_complete':False,'original_reader_qualification_transferred':False,'no_native_application_or_Torch_executed':True,'all_originals_unchanged':True,'whole35_qualified':False,'full_pytorch_rewrite_complete':False}
save(OUT/'manifest.json',manifest);raw=(OUT/'manifest.json').read_bytes();print(json.dumps({'status':manifest['status'],'manifest':{'path':str(OUT/'manifest.json'),'bytes':len(raw),'sha256':sha(raw)},'archive':manifest['archive'],'members':len(members),'original_bytes':n,'parts':len(parts)},sort_keys=True),flush=True)
