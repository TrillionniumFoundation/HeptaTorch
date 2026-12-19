"""Read and archive completed9595 records without executing any source or native code."""
from pathlib import Path
import base64,gzip,hashlib,json,os,stat
SRC=Path('/tmp/HeptaTorch-saved3840-complete-admission-H-v2')
OUT=Path('/tmp/HeptaTorch-saved3840-complete-admission-records-H-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644
 b=p.read_bytes();assert len(b)==s.st_size and ident(s)==ident(p.lstat());return b,ident(s)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
os.umask(0o022);assert not OUT.exists()
raw,_=read(SRC/'actual/admission.json');assert pin(raw)==dict(bytes=6499520,sha256='33fa1abf371a5583679f64c43bbaf481875b976c0a7fdfdb0d32f7112c7ed422');j=json.loads(raw)
assert j['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and j['audit']==dict(process_attempts=0,Torch_import_attempts=0)
assert (j['units'],j['products_per_side'],j['processes'],j['external_call_sites'])==(31,66,64,31609)
outer,op=read(SRC/'actual/report.json');assert pin(outer)==dict(bytes=4121,sha256='4093e092002b70dc039a05c5d5bb69652c1c5a37ce3da85ceb9184788147e64e')
q=json.loads(outer);assert q['status']=='PASS_COMPLETE_ACTUAL_READONLY_ADMISSION'and q['admission']==pin(raw)and q['terminal']['exit_code']==0
files=[];originals={}
for p in sorted(SRC.rglob('*')):
 assert not p.is_symlink()
 if not p.is_file():continue
 b,s=read(p);name=p.relative_to(SRC).as_posix();assert not name.startswith('/')and'..'not in Path(name).parts;files.append(dict(path=name,**pin(b),mode=0o644,physical=s,base64=base64.b64encode(b).decode()));originals[name]=b
assert len([r for r in files if r['path'].startswith('package/')])==78
payload=enc(dict(schema='heptatorch.saved3840.complete-readonly-J-records.v1',files=files));packed=gzip.compress(payload,mtime=0);OUT.mkdir()
with (OUT/'complete-records.json.gz').open('xb')as f:f.write(packed)
(OUT/'complete-records.json.gz').chmod(0o644);assert read(OUT/'complete-records.json.gz')[0]==packed
for row in files:
 b,s=read(SRC/row['path']);assert b==originals[row['path']]and s==row['physical']
report=dict(status='PASS_COMPLETE_ORIGINAL_READONLY_J_RECORDS_ARCHIVED',files=len(files),files_manifest=[{k:v for k,v in r.items()if k!='base64'}for r in files],gzip=pin(packed),uncompressed=pin(payload),original_admission=pin(raw),original_outer=pin(outer),source=j['source'],native=j['native'],original_physical_input_count=len(j['inputs']),units=31,products_per_side=66,compiler_linker_processes=64,external_call_sites=31609,all_original_files_reread_whole=True,original_current_J_job='1a28f8ad6da-774e-9595',source_or_native_executed=False,Torch_executed=False,numeric_qualification_granted=False)
with (OUT/'report.json').open('xb')as f:f.write(enc(report))
(OUT/'report.json').chmod(0o644);print(json.dumps({k:v for k,v in report.items()if k!='files_manifest'},sort_keys=True))
