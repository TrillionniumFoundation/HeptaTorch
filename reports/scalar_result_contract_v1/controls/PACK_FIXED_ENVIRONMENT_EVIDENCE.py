#!/usr/bin/env python3
"""Archive the complete fixed restoration manifests and supporting receipts."""
import hashlib,json,stat,sys,zipfile
from pathlib import Path
ROOT=Path('/home/qq/HeptaTorch-work/scalar-result-contract-v1')
RESTORED=ROOT/'oracle-restored-r46-v2'
OUT=ROOT/'oracle-restored-r46-v2-evidence'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def version(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
files={}
def add(name,p,expected):
 s=p.lstat();assert stat.S_ISREG(s.st_mode);raw=p.read_bytes();assert pin(raw)==expected and version(s)==version(p.lstat());files[name]=(raw,version(s));return raw
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
raw=add('restoration/REPORT.json',RESTORED/'REPORT.json',{'bytes':9464,'sha256':'7cb4be01c38b2309642af298269729a6151836bb775dfb8e5b33530f9eaea489'});report=json.loads(raw)
for name,key in {'COMPLETE_PREFIX_MANIFEST.json':'complete_prefix_manifest','INTERPRETER_SOURCE_MANIFEST.json':'interpreter_source_manifest','WHEEL_CENSUS.json':'wheel_census','ORIGINAL_INSTALL.json':'original_install','ORIGINAL_ORACLE_LOCK.json':'original_oracle_lock'}.items():add('restoration/'+name,RESTORED/name,report[key])
probe=(RESTORED/'python-probe.stdout').read_bytes();assert json.loads(probe)==report['python_probe']['value'];assert (RESTORED/'python-probe.stderr').read_bytes()==b''
for name in ('python-probe.stdout','python-probe.stderr'):
 p=RESTORED/name;add('restoration/'+name,p,pin(p.read_bytes()))
pre=ROOT/'oracle-input-preflight-v1';doc=json.loads(add('preflight/REPORT.json',pre/'REPORT.json',report['preflight']))
for row in doc['exact_metadata']:
 p=Path(row['metadata_path']);add('preflight/'+p.name,p,row['metadata'])
add('previous-failure/FAILURE.json',ROOT/'oracle-restored-r46-v1/FAILURE.json',{'bytes':4979,'sha256':'2a9a70471760b641aeb7cae17e6ab0aaa778f606f90262080e2508ee9c2f91b3'})
assert sum(len(x[0]) for x in files.values())<32*1024**2;OUT.mkdir(exist_ok=False);path=OUT/'COMPLETE.zip';rows=[]
with zipfile.ZipFile(path,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for name,(raw,v) in sorted(files.items()):
  info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.external_attr=0o100644<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,raw,compresslevel=6);rows.append({'path':name,'physical_source_version':v,**pin(raw)})
assert path.stat().st_size<16*1024**2
with zipfile.ZipFile(path) as z:
 assert len(z.infolist())==len(rows)
 for row in rows:assert pin(z.read(row['path']))=={k:row[k] for k in ('bytes','sha256')}
census={'schema':'heptatorch.scalar-result.fixed-r46-environment-complete-evidence.v1','archive':pin(path.read_bytes()),'members':rows,'member_count':len(rows),'decoded_bytes':sum(x['bytes'] for x in rows),'all_member_CRC_SHA256_readback_equal':True,'Torch_executed':False,'runtime_qualified':False}
(OUT/'CENSUS.json').write_text(json.dumps(census,indent=2,sort_keys=True)+'\n')
print(json.dumps({'output':str(path),'archive':census['archive'],'members':len(rows),'decoded_bytes':census['decoded_bytes'],'census':pin((OUT/'CENSUS.json').read_bytes())}),flush=True)
