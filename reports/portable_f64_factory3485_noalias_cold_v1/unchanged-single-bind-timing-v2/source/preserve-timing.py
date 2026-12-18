"""Preserve fixed existing timing originals; no source reader rerun."""
import gzip,hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path('/tmp/heptatorch-noalias-pair6178-timings-originals-c10d-v1')
BASE=Path('/tmp/heptatorch-noalias-pair605d-unchanged-bind-timing-c10d-v2')
FILES={
 'report.json':(BASE/'report.json',713818,'408d80769a90b222fcb374ed8412c28517bd5096a983bdb34e5b2efb0784ee55',0o644),
 'all-call-timings.json':(BASE/'all-call-timings.json',14527428,'400bd4f7fe6714e2688bea642eedcf5c61f522417fb6bb4c5eabf3aae6f9f0ab',0o644),
 'executed-timing.py':(Path(str(BASE)+'.py'),8960,'66ba6593b83483817302d8cad97a927374cd80d5099c8b9ebaa21bfa1cdec730',0o600)}
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def need(v,m):
 if not v:raise AssertionError(m)
def physical(s):return {k:getattr(s,k) for k in FIELDS}
def read(path,size,digest,mode):
 before=path.lstat();need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==mode,'ordinary fixed input')
 with path.open('rb') as f:
  need(physical(os.fstat(f.fileno()))==physical(before),'same opened input');raw=f.read()
  need(physical(os.fstat(f.fileno()))==physical(before),'same complete descriptor')
 need(physical(path.lstat())==physical(before) and len(raw)==size and hashlib.sha256(raw).hexdigest()==digest,'whole pinned original')
 return raw,dict(path=str(path),bytes=size,sha256=digest,mode=mode,physical_identity=physical(before))
def save(path,raw):
 with path.open('xb') as f:f.write(raw)
 path.chmod(0o644)
 return read(path,len(raw),hashlib.sha256(raw).hexdigest(),0o644)[1]
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated ordinary preservation process')
need(not ROOT.exists() and not ROOT.is_symlink(),'fresh bounded preservation root')
os.umask(0o022);ROOT.mkdir(mode=0o755);rows={}
for name,request in FILES.items():
 raw,before=read(*request);compressed=gzip.compress(raw,compresslevel=9,mtime=0)
 record=save(ROOT/(name+'.gz'),compressed)
 need(gzip.decompress((ROOT/(name+'.gz')).read_bytes())==raw,'whole independent gzip CRC and decoded bytes')
 ending,after=read(*request);need(ending==raw and after==before,'complete input physical identity unchanged')
 rows[name]=dict(original=before,gzip=record,complete_decoded_bytes_equal=True)
report=dict(schema='heptatorch.noalias3485.unchanged-bind-timing-originals.v1',
 status='PASS_COMPLETE_EXISTING_TIMING_ORIGINALS_PRESERVED_ONLY',originals=rows,
 source_reader_reexecuted=False,compiler_executed=False,native_executed=False,Torch_executed=False,
 original605d_timeout_unchanged=True,original6178_result='PASS_UNCHANGED_SINGLE_BIND_TIMING_ONLY')
record=save(ROOT/'preservation.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(dict(status=report['status'],report=record,compressed=rows),sort_keys=True),flush=True)
