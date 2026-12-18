#!/usr/bin/env python3
"""Archive the already completed add/sub160 files without executing any observer, native or Torch."""
import decimal,gzip,hashlib,io,json,lzma,os,stat,sys,tarfile
from pathlib import Path
R=Path("/data/heptatorch-ng6-singlelinear160-native-r156-v4")
O=Path("/data/heptatorch-ng6-singlelinear160-v4-complete-transport-r156-v1")
EXPECTED_OUTER=dict(bytes=140503,sha256="288e7d67df791949ec0d68a6acabdcdd68cdad04cff825e42a865cdfecc7ff4e")
SOURCE=dict(bytes=11157158,sha256="b753218da1294f561fe1f30659121ac32884c63bbe20d7a73185bbf3d0e3f05e")
NATIVE=dict(bytes=12558336,sha256="65137821c392096a084912089177388a11b5103acdee2e15554d6dbb6820fa43")
NR=dict(bytes=93579210,sha256="b0eef123855e2af9096d6d2a5f455453c509c19535557dbf736b8116ce32f325")
PR=dict(bytes=93579227,sha256="9a7036a9d1c201c7107630757efe1cdb79e7c95dbfebfd147240724cde9c4afa")
AUDIT=dict(process_attempts=0,torch_import_attempts=0,network_attempts=0)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def signature(s):return tuple(getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
def ordinary(p):
 p=Path(p);a=p.lstat();need(p.is_absolute() and p.resolve()==p and stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary whole file "+str(p));return a
def read(p,limit=128<<20):
 p=Path(p);a=ordinary(p);need(a.st_size<=limit,"bounded whole input");b=p.read_bytes();z=p.lstat();need(signature(a)==signature(z) and len(b)==a.st_size,"stable complete input "+str(p));return b
def measure(p):
 p=Path(p);a=ordinary(p);h=hashlib.sha256();n=0
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):n+=len(b);h.update(b)
 need(signature(a)==signature(p.lstat()) and n==a.st_size,"stable measured input "+str(p))
 return dict(bytes=n,sha256=h.hexdigest())
def unique(pairs):
 r={}
 for k,v in pairs:need(k not in r,"duplicate JSON key");r[k]=v
 return r
def invalid(v):raise ValueError("nonfinite JSON")
def parse(b):return json.loads(b,parse_int=int,parse_float=decimal.Decimal,parse_constant=invalid,object_pairs_hook=unique)
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 need(read(p)==b,"whole saved output")
def save_json(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();save(p,b);return pin(b)
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty","pty.spawn") or event.startswith("os.exec"):
  AUDIT["process_attempts"]+=1;raise RuntimeError("data archive forbids processes")
 if event=="import" and args and (str(args[0])=="torch" or str(args[0]).startswith("torch.")):
  AUDIT["torch_import_attempts"]+=1;raise RuntimeError("data archive forbids Torch")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("data archive forbids network")
def tree():
 paths=[]
 for p in R.rglob("*"):
  a=p.lstat()
  if stat.S_ISDIR(a.st_mode):need(not p.is_symlink(),"ordinary directory");continue
  ordinary(p);paths.append(p.relative_to(R).as_posix())
 return sorted(paths)
class DigestWriter:
 def __init__(self,stream):self.stream=stream;self.h=hashlib.sha256();self.n=0
 def write(self,b):self.h.update(b);self.n+=len(b);return self.stream.write(b)
 def flush(self):return self.stream.flush()
 def identity(self):return dict(bytes=self.n,sha256=self.h.hexdigest())
def gzip_file(source,target):
 a=measure(source)
 with target.open("xb") as f:
  with gzip.GzipFile(filename="",mode="wb",fileobj=f,mtime=0,compresslevel=9) as g:
   with source.open("rb") as p:
    for b in iter(lambda:p.read(1<<20),b""):g.write(b)
 need(measure(source)==a,"compressed original unchanged")
 with gzip.open(target,"rb") as f:
  h=hashlib.sha256();n=0
  for b in iter(lambda:f.read(1<<20),b""):h.update(b);n+=len(b)
 need(dict(bytes=n,sha256=h.hexdigest())==a,"full gzip read CRC and exact original")
 return dict(path=str(target),gzip=measure(target),raw=a)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated pure-data archive")
 own=read(Path(__file__).resolve());need(hashlib.sha256(own).hexdigest()==sys.argv[1],"full pre-frozen archiver source")
 sys.addaudithook(audit)
 outer_raw=read(R/"report.json");need(pin(outer_raw)==EXPECTED_OUTER,"whole completed original outer")
 outer=parse(outer_raw)
 need(outer["status"]=="PASS_ALL160_ACTUAL_ADD_SUB_AND_FULL_ORIGINAL_RAW_REPLAY" and outer["error"] is None and outer["source"]==SOURCE and outer["native"]==NATIVE,"actual completed population")
 need((outer["cases"],outer["events"],outer["backwards"],outer["genuine_saved_errors"],outer["successful_backward_calls"],outer["mutations"],outer["frames"],outer["owner_reads"],outer["mapping_reads"])==(160,480,408,0,408,48,27556,77092,5392),"all complete actual counts")
 need(outer["all320_individual_case_reports_reread"] and outer["all_inputs_unchanged"],"original complete readback gates")
 for path,want in outer["inputs"].items():need(measure(Path(path))==want,"original bound source input before archive")
 O.mkdir(parents=True,exist_ok=False)
 names=tree();need(len(names)<30000,"bounded complete file population")
 files={};owners={};individual={};total=0
 for name in names:
  path=R/name;raw=read(path);a=ordinary(path);files[name]=dict(**pin(raw),mode=stat.S_IMODE(a.st_mode));total+=len(raw)
  if name.endswith(".owner.xz"):
   d=lzma.LZMADecompressor();b=d.decompress(raw,max_length=(16<<20)+1)
   need(d.eof and not d.unused_data and len(b)<=16<<20 and Path(name).name[:-9]==hashlib.sha256(b).hexdigest(),"entire original Owner bytes CRC EOF and name")
   owners[name]=pin(b)
  if name.startswith(("native160/execution/result-","pure160/execution/result-")) and name.endswith(".json"):individual[name]=pin(raw)
 need(len(individual)==320 and names==tree(),"all320 individual reports and full file census")
 for phase,want,status in (("native160",NR,"PASS_160_F64_ADD_SUB_BOUNDED_GATE"),("pure160",PR,"PASS_160_F64_ADD_SUB_BOUNDED_GATE_FULL_RAW_REPLAY")):
  raw=read(R/phase/"execution/report.json");need(pin(raw)==want,"whole original aggregate identity");doc=parse(raw)
  need(doc["status"]==status and doc["cases"]==doc["sessions"]==len(doc["results"])==160 and doc["failed_cases"]==0,"complete aggregate population")
  for i,row in enumerate(doc["results"]):
   p=R/phase/"execution"/("result-%03d.json"%i);need(parse(read(p))==row,"whole individual original case equals exact-integer aggregate")
  del raw,doc
 manifest=dict(schema="heptatorch.singlelinear160.complete-existing-artifact-manifest.r156.v1",source=SOURCE,native=NATIVE,outer_report=EXPECTED_OUTER,native_report=NR,pure_report=PR,
  original_runtime_job="1a28a90fd62-774e-624e",artifact_files=len(files),artifact_bytes=total,unique_owner_files=len(owners),logical_owner_bytes=sum(x["bytes"] for x in owners.values()),
  files=files,owners=owners,individual_reports=individual,all_inputs_reread_unchanged=True,native_executed_here=False,Torch_executed_here=False)
 manifest_pin=save_json(O/"manifest.json",manifest)
 with (O/"complete-runtime.tar.gz").open("xb") as f:
  with gzip.GzipFile(filename="",mode="wb",fileobj=f,mtime=0,compresslevel=9) as gz:
   tracked=DigestWriter(gz)
   with tarfile.open(fileobj=tracked,mode="w|",format=tarfile.GNU_FORMAT) as tar:
    for name in names:
     raw=read(R/name);want=files[name];need(pin(raw)=={k:want[k] for k in ("bytes","sha256")} and stat.S_IMODE(ordinary(R/name).st_mode)==want["mode"],"every complete original byte and mode during tar")
     info=tarfile.TarInfo(name);info.size=len(raw);info.mode=want["mode"];info.uid=info.gid=info.mtime=0;info.uname=info.gname="";tar.addfile(info,io.BytesIO(raw))
   tar_pin=tracked.identity()
 compressed=measure(O/"complete-runtime.tar.gz")
 with gzip.open(O/"complete-runtime.tar.gz","rb") as f:
  h=hashlib.sha256();n=0
  for b in iter(lambda:f.read(1<<20),b""):n+=len(b);h.update(b)
 need(dict(bytes=n,sha256=h.hexdigest())==tar_pin,"entire tar gzip decompression CRC EOF and byte identity")
 blobs={}
 for label,path in (("manifest",O/"manifest.json"),("native",R/"native160/execution/report.json"),("pure",R/"pure160/execution/report.json")):blobs[label]=gzip_file(path,O/(label+".json.gz"))
 need(names==tree(),"no original artifact added or missing")
 for name,want in files.items():need(dict(**measure(R/name),mode=stat.S_IMODE(ordinary(R/name).st_mode))==want,"every complete original artifact reread after archive")
 for path,want in outer["inputs"].items():need(measure(Path(path))==want,"original bound source input after archive")
 need(read(R/"report.json")==outer_raw and AUDIT==dict(process_attempts=0,torch_import_attempts=0,network_attempts=0),"unchanged outer and no execution")
 result=dict(schema="heptatorch.singlelinear160.complete-existing-artifact-transport.r156.v1",status="PASS_COMPLETE_EXISTING160_ARTIFACTS_AND_LOSSLESS_GZIP_ONLY",source=SOURCE,native=NATIVE,original_root=str(R),output_root=str(O),original_runtime_job="1a28a90fd62-774e-624e",
  outer=EXPECTED_OUTER,manifest=manifest_pin,archive=compressed,uncompressed_tar=tar_pin,compressed_reports=blobs,artifact_files=len(files),artifact_bytes=total,unique_owner_files=len(owners),logical_owner_bytes=sum(x["bytes"] for x in owners.values()),
  individual_reports=len(individual),all_full_files_and_modes_reread=True,all_original_source_inputs_reread=True,archiver=pin(own),audit=AUDIT,native_executed_here=False,Torch_executed_here=False)
 save_json(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
