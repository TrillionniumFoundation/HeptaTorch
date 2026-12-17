#!/usr/bin/env python3
"""Run the unchanged original SGD32 population against the exact public3131 cold image."""
from pathlib import Path
import difflib,hashlib,importlib.util,inspect,json,os,shutil,sys,zipfile
ROOT=Path('/data/heptatorch-public3131-original32-r121-v1')
PACKAGE=Path('/data/heptatorch-public3131-original32-r121-v1-source47.zip')
PAIRED=Path('/data/heptatorch-f64-computed-clone3131-public-r121-v3/paired')
SOURCE_SHA='4885d3225ad799a300c9ae4480e7877c884cfd159909be60f8081c08090b5004'
IMAGE_SHA='3c79b6dbd7d9470d361f46076374e5e82acf43d4b75915af7c521a9f5bfdaca0'
def need(v,m):
 if not v:raise ValueError(m)
def rawpin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def pin(p):
 p=Path(p);a=p.lstat();need(p.is_file() and not p.is_symlink() and a.st_nlink==1,'whole ordinary input')
 with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable whole input')
 return dict(bytes=z.st_size,sha256=h)
def dump(p,v):
 with Path(p).open('x') as f:json.dump(v,f,sort_keys=True,indent=2);f.write('\n')
need(pin(PACKAGE)==dict(bytes=218068,sha256='5c5f4e9c3bcbd046e61299b5f86574a8976045bafe689ab8488acaeeb9c5563e'),'whole original source47 package')
source=pin(PAIRED/'native-first/runtime.hepta');image=pin(PAIRED/'native-first/heptatorch');pairpin=pin(PAIRED/'report.json');pair=json.loads((PAIRED/'report.json').read_bytes())
need(source==dict(bytes=10233316,sha256=SOURCE_SHA) and image['sha256']==IMAGE_SHA and pair['source']==source and pair['native_sha256']==IMAGE_SHA and pair['functions']==3131 and pair['status']=='PASS_F64_COMPUTED_CLONE3131_PAIRED_COLD_BUILD_ONLY' and pair['complete_products_identical'] and pair['all_inputs_unchanged'],'exact actual public3131 pair')
need(not ROOT.exists(),'new actual original32 scope');ROOT.mkdir();SOURCE=ROOT/'source';SOURCE.mkdir()
with zipfile.ZipFile(PACKAGE) as z:
 m=json.loads(z.read('input-manifest.json'));rows=m['rows'];need(len(rows)==47 and len(z.infolist())==48 and set(z.namelist())=={'input-manifest.json',*(r['path'] for r in rows)},'all and only original47 members')
 for row in rows:
  rel=Path(row['path']);need(not rel.is_absolute() and '..' not in rel.parts,'safe original path');b=z.read(row['path']);need(rawpin(b)=={k:row[k] for k in ('bytes','sha256')} and ((z.getinfo(row['path']).external_attr>>16)&4095)==row['mode']==420,'whole original CRC/SHA/mode')
  p=SOURCE/rel;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb') as f:f.write(b)
  p.chmod(420);need(pin(p)==rawpin(b),'whole original physical restoration')
dump(ROOT/'source-materialization.json',dict(package=pin(PACKAGE),rows=rows,all_original47_restored=True,native_executed=False))
need(pin(SOURCE/'run32.py')==dict(bytes=10844,sha256='d6862c38f89037640a1ae00d15299ea954fa288d43ebcf6f97b8abead3189cd0'),'entire original32 controller')
basis=(SOURCE/'run32.py').read_text();derived=basis
edits=[('957b0f7dea1b1acfc70182a81a8f11dcf57781705129a6861513253176afb342',SOURCE_SHA),('e65ff30adedb248158b15a8d89f07d5ce0e8645befd93fc2c2e7eec170e54e85',IMAGE_SHA),('121474',str(pairpin['bytes'])),('a543e05b6c02e725080e602a9a9d5aa2ca6d71cec523df48d124bf893c499bd3',pairpin['sha256']),('10215323','10233316'),('11694080',str(image['bytes'])),('PASS_UNIFIED3128_PAIRED_COLD_BUILD_ONLY','PASS_F64_COMPUTED_CLONE3131_PAIRED_COLD_BUILD_ONLY'),('3128','3131')]
records=[]
for before,after in edits:
 count=derived.count(before);need(count>0,'whole old32 identity token');derived=derived.replace(before,after);records.append(dict(before=before,after=after,count=count))
spans=[]
for tag,a,b,c,d in difflib.SequenceMatcher(None,basis,derived,autojunk=False).get_opcodes():
 if tag!='equal':spans.append(dict(before_start=a,before_end=b,after_start=c,after_end=d,before=basis[a:b],after=derived[c:d]))
undo=derived
for row in reversed(spans):
 need(undo[row['after_start']:row['after_end']]==row['after'],'whole inverse span');undo=undo[:row['after_start']]+row['before']+undo[row['after_end']:]
need(undo==basis,'whole original32 controller inverse')
(SOURCE/'basis-run32-common3128.py').write_text(basis);(SOURCE/'run32.py').write_text(derived)
(SOURCE/'cold').rename(SOURCE/'basis-cold3128');(SOURCE/'cold').mkdir()
for old,new in [('report.json','report.json'),('native-first/build.json','native-first-build.json'),('native-second/build.json','native-second-build.json')]:
 b=(PAIRED/old).read_bytes();p=SOURCE/'cold'/new;p.write_bytes(b);p.chmod(420);need(pin(p)==pin(PAIRED/old),'complete actual cold record copy')
(SOURCE/'source-index.json').rename(SOURCE/'basis-source-index3128.json')
dump(SOURCE/'public3131-controller-inverse.json',dict(schema='heptatorch.public3131.original32-controller-inverse.v1',basis=rawpin(basis.encode()),derived=rawpin(derived.encode()),edits=records,exact_position_inverse=spans,whole_inverse=True,all_original_numerical_cases_reference_denominators_and_predicates_unchanged=True,source=source,native=image,pair=pairpin,previous_numerical_qualification_transferred=False))
for p in SOURCE.rglob('*'):
 if p.is_file():p.chmod(420)
newindex=dict(schema='heptatorch.public3131.original32-complete-source.v1',files={p.relative_to(SOURCE).as_posix():pin(p) for p in sorted(SOURCE.rglob('*')) if p.is_file()})
dump(SOURCE/'source-index.json',newindex);(SOURCE/'source-index.json').chmod(420);indexpin=pin(SOURCE/'source-index.json')
(ROOT/'controller.py').write_bytes(Path(__file__).read_bytes())
dump(ROOT/'image-identity.json',dict(source=source,native=image,pair=pairpin,functions=3131,source_index=indexpin))
sup=SOURCE/'process.py';need(pin(sup)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original9586 process')
spec=importlib.util.spec_from_file_location('whole_original32_process',sup);process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
command=['/usr/bin/python3','-I','-S','-B',str(SOURCE/'run32.py'),'--paired',str(PAIRED),'--source-index-sha256',indexpin['sha256'],'--output',str(ROOT/'actual32')]
d=ROOT/'run32-process';d.mkdir();dump(d/'request-intent.json',dict(argv=command,cwd=str(SOURCE),timeout_seconds=1800))
inspect.signature(process.execute).bind(command,d,1800,cwd=SOURCE);receipt=process.execute(command,d,1800,cwd=SOURCE);dump(ROOT/'run32-receipt.json',receipt)
archive=Path('/data/heptatorch-native-mixed3130-r121-v1/observer/archive.py');need(pin(archive)==dict(bytes=3880,sha256='555fde8fa7066697560a6ad98953d369d8be335e5b0447d5e563f6b07661b128'),'whole original finished-scope capture')
out=ROOT/'archive/HeptaTorch_PublicComputed3131_Original32_r121_v1.zip';out.parent.mkdir()
ac=['/usr/bin/python3','-I','-S','-B',str(archive),'--root',str(ROOT/'actual32'),'--output',str(out)]
for p in [SOURCE,ROOT/'controller.py',ROOT/'source-materialization.json',ROOT/'image-identity.json',ROOT/'run32-process',ROOT/'run32-receipt.json',PAIRED,PAIRED.parent/'repository',archive]:ac+=['--include',str(p)]
ad=ROOT/'archive-process';ad.mkdir();inspect.signature(process.execute).bind(ac,ad,900,cwd=ROOT);ar=process.execute(ac,ad,900,cwd=ROOT);dump(ROOT/'archive-receipt.json',ar)
def good(r):return r['exit_code']==0 and r['stdout_EOF'] and r['stderr_EOF'] and r['stderr_bytes']==0 and not r['forced_cleanup'] and not r['cleanup_errors']
need(good(ar),'complete original32 actual capture and independent readback')
report=ROOT/'actual32/report.json';summary=dict(schema='heptatorch.public3131.original32.actual-controller.v1',source=source,native=image,functions=3131,receipt=receipt,archive=pin(out),manifest=pin(out.with_suffix('.manifest.json')),readback=pin(out.with_suffix('.readback.json')),numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
if report.is_file():
 q=json.loads(report.read_bytes());summary['actual32']=dict(report=pin(report),**{k:q.get(k) for k in ('status','cases','passed','failed','frames','complete_Owner_endpoints','differences','errors')})
dump(ROOT/'summary.json',summary);print(json.dumps(summary,sort_keys=True),flush=True)
need(good(receipt),'complete actual original32 result')
