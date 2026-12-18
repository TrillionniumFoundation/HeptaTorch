import gzip,hashlib,io,json,lzma,os,shutil,stat,sys,tarfile,traceback
from pathlib import Path
OUT=Path("/tmp/heptatorch-e891-ai395-double-cold-complete-originals-c10d-v2")
FENCED_OLD_OUT=Path("/tmp/heptatorch-e891-ai395-double-cold-complete-originals-c10d-v1")
A=Path("/tmp/heptatorch-e891-ai395-source-derived-cold-c10d-v1")
B=Path("/tmp/heptatorch-e891-ai395-source-derived-cold-b-c10d-v1")
PAIR=Path("/tmp/heptatorch-e891-ai395-source-derived-double-cold-binding-c10d-v1.json")
BIND=Path("/tmp/heptatorch-e891-ai395-source-derived-cold-binding-c10d-v1.json")
ROOTS={
"cold-a":A,"cold-b":B,
"source-input-repository":Path("/tmp/heptatorch-e891-ai395-source-inputs-http-c10d-v2/repository"),
"parent-source-prepared":Path("/tmp/heptatorch-e891-ai395-parent-source-c10d-v1"),
"successor-source-prepared":Path("/tmp/heptatorch-e891-ai395-successor-source-mode-c10d-v2"),
"successor-source-consumer-copy":Path("/tmp/heptatorch-e891-ai395-source-mode-consumer-copy-c10d-v2"),
"cold-consumer-deployment":Path("/tmp/heptatorch-e891-ai395-cold-mode-consumer-c10d-v2")}
SINGLES={
"reports/independent-cold-a-binding.json":BIND,
"reports/complete-double-cold-binding.json":PAIR,
"reports/independent-successor-source-verify.json":Path("/tmp/heptatorch-e891-ai395-source-mode-verify-c10d-v2.json")}
FIELDS=("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(x,m):
 if not x:raise AssertionError(m)
def identity(st):return {n:getattr(st,n) for n in FIELDS}
def digest(b):return hashlib.sha256(b).hexdigest()
def jb(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read_record(p,expected=None):
 p=Path(p);need(p.is_absolute() and p.resolve(strict=True)==p,"canonical whole input")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,"rb") as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary independent file")
  h=hashlib.sha256();count=0
  while True:
   b=f.read(1<<20)
   if not b:break
   h.update(b);count+=len(b)
  z=os.fstat(f.fileno())
 need(identity(a)==identity(z)==identity(p.lstat()) and count==a.st_size,"stable complete input")
 row={"source":str(p),"type":"file","bytes":count,"sha256":h.hexdigest(),"mode":stat.S_IMODE(a.st_mode),"physical":identity(a)}
 if expected is not None:need(row==expected,"all prior source bytes/mode/identity unchanged")
 return row
def save(path,b):
 b=b if type(b) is bytes else jb(b)
 need(not path.exists() and not path.is_symlink(),"fresh output")
 with path.open("xb") as f:f.write(b)
 path.chmod(0o644)
 row=read_record(path);need(row["bytes"]==len(b) and row["sha256"]==digest(b),"complete output readback")
 return row
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated exact reader")
need(not FENCED_OLD_OUT.exists() and not FENCED_OLD_OUT.is_symlink(),"fenced original output remains currently absent; historical execution unknown")
need(not OUT.exists() and OUT.parent.resolve(strict=True)==OUT.parent,"fresh archive root")
need(shutil.disk_usage(OUT.parent).free>=21*(1<<30),"retain original initial free-space floor")
OUT.mkdir()
need(type(_COMPLETE_PROGRAM_RAW) is bytes,"whole verified HTTP program supplied by fixed bootstrap")
save(OUT/"executed.py",_COMPLETE_PROGRAM_RAW)
try:
 pair_raw=PAIR.read_bytes()
 need(len(pair_raw)==11499875 and digest(pair_raw)=="2610755bbabce0fc3581165d3fb3c8d2f3cb54ea138bed72cffc723ec5e67c8a","entire actual pair result")
 pair=json.loads(pair_raw)
 need(pair["status"]=="PASS_COMPLETE_SOURCE_DERIVED_E891_DOUBLE_COLD_ONLY" and pair["source"]=={"bytes":11523263,"sha256":"e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"},"fixed complete pair scope")
 cp=pair["complete_original_pair_result"]
 need(type(cp["compared_files"]) is int and cp["compared_files"]==96 and cp["actual_artifacts_compared_byte_for_byte"] is True and cp["shared_artifact_inodes_rejected"] is True,"all96 original artifact comparisons")
 native="4d05c493224a0a060920f302c1b5c5073d69bc4d14eba1aa1ce3e8d8d5462d3d"
 need(pair["native_sha256"]==pair["first"]["native_sha256"]==pair["second"]["native_sha256"]==native,"same actual e891 images")
 primary={}
 for name,p in [("pair-binding",PAIR),("cold-a-binding",BIND),("cold-a-build",A/"build.json"),("cold-b-build",B/"build.json")]:
  row=read_record(p);raw=p.read_bytes();need(len(raw)==row["bytes"] and digest(raw)==row["sha256"],"complete primary raw")
  gz=gzip.compress(raw,compresslevel=9,mtime=0);need(gzip.decompress(gz)==raw,"entire original compressed report")
  zipped=save(OUT/(name+".json.gz"),gz);primary[name]={"original":row,"gzip":zipped}
 save(OUT/"primary-reports.json",primary)
 entries=[]
 for prefix,root in ROOTS.items():
  need(root.resolve(strict=True)==root and root.is_dir(),"canonical original root")
  for p in [root]+sorted(root.rglob("*")):
   rel=prefix+(("/"+p.relative_to(root).as_posix()) if p!=root else "")
   st=p.lstat();need(not stat.S_ISLNK(st.st_mode),"no linked original inputs")
   if stat.S_ISDIR(st.st_mode):
    entries.append({"path":rel+"/","source":str(p),"type":"directory","mode":stat.S_IMODE(st.st_mode),"physical":identity(st)})
   else:
    r=read_record(p);r["path"]=rel;entries.append(r)
 for rel,p in SINGLES.items():
  r=read_record(p);r["path"]=rel;entries.append(r)
 need(len({r["path"] for r in entries})==len(entries),"all unique archive names")
 manifest={"schema":"heptatorch.e891.ai395.complete-double-cold-originals.v1","profile":"SOURCE_DERIVED_FRESH_COLD_3478_INT64_ARGUMENT","roots":{k:str(v) for k,v in ROOTS.items()},"singles":{k:str(v) for k,v in SINGLES.items()},"entries":entries,"original_files":sum(r["type"]=="file" for r in entries),"original_bytes":sum(r.get("bytes",0) for r in entries),"exclusions":[],"historical_parent_physical_binding_transferred":False,"native_application_or_Torch_executed":False,"authority_evidence_repository":"TrillionniumFoundation/HeptaTorch","authority_first_checkpoint":"e719c2503b1e7e4cb8b70710f8f3427ec7def477"}
 mraw=jb(manifest);save(OUT/"manifest.json",mraw)
 class CheckedStream:
  def __init__(self,p,expected):
   self.p=Path(p);self.e=expected;self.f=os.fdopen(os.open(self.p,os.O_RDONLY|os.O_NOFOLLOW),"rb");self.before=os.fstat(self.f.fileno());self.h=hashlib.sha256();self.n=0
   need(identity(self.before)==expected["physical"],"same original before archive streaming")
  def read(self,n=-1):
   b=self.f.read(n);self.h.update(b);self.n+=len(b);return b
  def finish(self):
   need(self.f.read(1)==b"","entire original stream reached EOF")
   need(self.n==self.e["bytes"] and self.h.hexdigest()==self.e["sha256"],"whole streamed original hash")
   need(identity(os.fstat(self.f.fileno()))==identity(self.p.lstat())==self.e["physical"],"same original after stream")
   self.f.close()
 archive=OUT/"Complete_E891_AI395_DoubleCold_Originals_v1.tar.xz"
 with tarfile.open(archive,"x:xz",format=tarfile.PAX_FORMAT,preset=6) as tar:
  info=tarfile.TarInfo("__complete_original_manifest__.json");info.size=len(mraw);info.mode=0o644;info.mtime=0;tar.addfile(info,io.BytesIO(mraw))
  for r in entries:
   info=tarfile.TarInfo(r["path"]);info.mode=r["mode"];info.uid=r["physical"]["st_uid"];info.gid=r["physical"]["st_gid"];info.mtime=r["physical"]["st_mtime_ns"]/1e9
   if r["type"]=="directory":info.type=tarfile.DIRTYPE;tar.addfile(info)
   else:
    info.size=r["bytes"];s=CheckedStream(r["source"],r)
    try:tar.addfile(info,s)
    finally:s.finish()
 archive.chmod(0o644)
 expected={r["path"]:r for r in entries};seen=set()
 with lzma.open(archive,"rb") as raw_stream:
  with tarfile.open(fileobj=raw_stream,mode="r|") as tar:
   for i in tar:
    need(i.name not in seen,"no duplicate original tar members");seen.add(i.name)
    if i.name=="__complete_original_manifest__.json":
     need(i.isfile() and i.mode==0o644 and tar.extractfile(i).read()==mraw,"complete embedded manifest")
     continue
    key=i.name+("/" if i.isdir() and not i.name.endswith("/") else "")
    need(key in expected,"no extra tar member")
    r=expected[key];need(i.mode==r["mode"],"original member mode")
    if r["type"]=="directory":need(i.isdir() and i.size==0,"exact directory")
    else:
     need(i.isfile() and i.size==r["bytes"],"exact regular file")
     f=tar.extractfile(i);h=hashlib.sha256();n=0
     while True:
      b=f.read(1<<20)
      if not b:break
      h.update(b);n+=len(b)
     need(n==r["bytes"] and h.hexdigest()==r["sha256"],"full member bytes and XZ checks")
  need(raw_stream.read()==b"","complete XZ CRC/EOF")
 need({n.rstrip("/") for n in seen}=={r["path"].rstrip("/") for r in entries}|{"__complete_original_manifest__.json"},"bidirectional complete original population")
 for r in entries:
  if r["type"]=="file":read_record(r["source"],{k:v for k,v in r.items() if k!="path"})
  else:need(identity(Path(r["source"]).lstat())==r["physical"],"original directory identity unchanged")
 need(not FENCED_OLD_OUT.exists() and not FENCED_OLD_OUT.is_symlink(),"fenced original output still absent at archive completion")
 ar=read_record(archive)
 report={"schema":"heptatorch.e891.ai395.double-cold-complete-archive-readback.v1","status":"PASS_COMPLETE_E891_DOUBLE_COLD_ORIGINAL_ARCHIVE_ONLY","archive":ar,"manifest":read_record(OUT/"manifest.json"),"original_entries":len(entries),"original_files":manifest["original_files"],"original_bytes":manifest["original_bytes"],"primary_reports":primary,"all_original_inputs_unchanged":True,"all_member_bytes_modes_and_types_checked":True,"complete_tar_population_and_XZ_CRC_EOF":True,"native_sha256":native,"compiler_or_native_application_or_Torch_executed_by_archiver":False}
 save(OUT/"readback.json",report)
 print(json.dumps({"status":report["status"],"archive":ar,"manifest":report["manifest"],"original_entries":len(entries),"original_files":manifest["original_files"],"original_bytes":manifest["original_bytes"],"primary_reports":primary},sort_keys=True),flush=True)
except BaseException:
 p=OUT/"failure.json"
 if not p.exists():save(p,{"status":"FAIL_COMPLETE_ORIGINALS_ARCHIVER","traceback":traceback.format_exc()})
 raise
