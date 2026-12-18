import gzip,hashlib,json,os,stat,sys,traceback
from pathlib import Path
OUT=Path("/tmp/heptatorch-e891-ai395-double-cold-primary-preservation-c10d-v2")
SOURCES={
"pair-binding":Path("/tmp/heptatorch-e891-ai395-source-derived-double-cold-binding-c10d-v1.json"),
"cold-a-binding":Path("/tmp/heptatorch-e891-ai395-source-derived-cold-binding-c10d-v1.json"),
"cold-a-build":Path("/tmp/heptatorch-e891-ai395-source-derived-cold-c10d-v1/build.json"),
"cold-b-build":Path("/tmp/heptatorch-e891-ai395-source-derived-cold-b-c10d-v1/build.json")}
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_uid","st_gid","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def ident(s):return {n:getattr(s,n) for n in FIELDS}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 need(p.is_absolute() and p.resolve(strict=True)==p,"canonical source")
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"single-link ordinary file")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb") as f:
  need(ident(os.fstat(f.fileno()))==ident(a),"opened original identity")
  b=f.read()
  need(ident(os.fstat(f.fileno()))==ident(a),"complete original stable")
 need(ident(p.lstat())==ident(a) and len(b)==a.st_size,"whole unchanged source")
 return b,{"path":str(p),"bytes":len(b),"sha256":sha(b),"mode":stat.S_IMODE(a.st_mode),"physical":ident(a)}
def write(p,b):
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644);r,z=read(p);need(r==b,"whole saved original");return z
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated reader")
need(not OUT.exists() and not OUT.is_symlink(),"fresh separate preservation directory")
OUT.mkdir()
write(OUT/"executed.py",sys.orig_argv[sys.orig_argv.index("-c")+1].encode())
try:
 rows={}
 for name,path in SOURCES.items():
  raw,original=read(path)
  if name=="pair-binding":
   need(len(raw)==11499875 and sha(raw)=="2610755bbabce0fc3581165d3fb3c8d2f3cb54ea138bed72cffc723ec5e67c8a","entire observed pair report")
   obj=json.loads(raw)
   need(obj["status"]=="PASS_COMPLETE_SOURCE_DERIVED_E891_DOUBLE_COLD_ONLY","original actual pair status")
   need(obj["native_sha256"]=="4d05c493224a0a060920f302c1b5c5073d69bc4d14eba1aa1ce3e8d8d5462d3d","actual original native pin")
  gz=gzip.compress(raw,compresslevel=9,mtime=0)
  need(gzip.decompress(gz)==raw,"entire gzip including CRC and EOF")
  output=write(OUT/(name+".json.gz"),gz)
  again,after=read(path);need(again==raw and after==original,"original unchanged by preservation")
  rows[name]={"original":original,"gzip":output}
 report={"schema":"heptatorch.e891.actual-double-cold-primary-originals.v2","status":"PASS_FOUR_COMPLETE_ORIGINAL_REPORTS_PRESERVED_ONLY","reports":rows,"original_archive_job":"1a288b01168-774e-4f7c","original_archive_history":"UNKNOWN_FUTURE_FENCED","source_or_compiler_or_native_or_Torch_executed":False}
 rp=write(OUT/"report.json",enc(report))
 print(json.dumps({"status":report["status"],"report":rp,"reports":rows},sort_keys=True),flush=True)
except BaseException:
 write(OUT/"failure.json",enc({"status":"FAIL_PRIMARY_ORIGINAL_PRESERVATION","traceback":traceback.format_exc()}))
 raise
