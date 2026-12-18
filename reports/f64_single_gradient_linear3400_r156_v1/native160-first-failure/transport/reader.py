#!/usr/bin/env python3
"""Preserve completed failed160 data without running any tensor/reference/observer code."""
import decimal,gzip,hashlib,io,json,os,stat,sys,tarfile,zlib
from pathlib import Path
R=Path("/data/heptatorch-ng6-singlelinear160-native-r156-v1")
O=Path("/data/heptatorch-ng6-singlelinear160-failure-transport-r156-v1")
A=R/"native160/execution"
EXPECTED=dict(bytes=90748439,sha256="8df22a77f9fa392db933e42504419d67ec46c6e635a6abddb8cce49a79dca1ff")
BOUND={}
AUDIT=dict(process_attempts=0,network_attempts=0)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and a.st_size<=134217728,"bounded ordinary input")
 with p.open("rb") as f:need(identity(a)==identity(os.fstat(f.fileno())),"opened complete identity");b=f.read(134217729)
 need(len(b)==a.st_size and identity(a)==identity(p.lstat()),"whole stable input");BOUND[str(p)]={**pin(b),"mode":stat.S_IMODE(a.st_mode)}
 return b
def parse(b):return json.loads(b,parse_int=int,parse_float=decimal.Decimal,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"whole output readback");return pin(b)
def js(o):return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def compress(p,b):
 q=gzip.compress(b,compresslevel=9,mtime=0);z=zlib.decompressobj(31);x=z.decompress(q,len(b)+1);need(x==b and z.eof and not z.unused_data and not z.unconsumed_tail and not z.flush(),"complete gzip roundtrip")
 return dict(raw=pin(b),gzip=save(p,q),path=str(p))
def audit(e,a):
 if e.startswith(("subprocess.","os.exec","os.spawn","os.fork","os.posix_spawn")) or e=="os.system":AUDIT["process_attempts"]+=1;raise RuntimeError("data-only")
 if e.startswith("socket."):AUDIT["network_attempts"]+=1;raise RuntimeError("data-only")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"checked isolated data reader")
 O.mkdir(parents=True,exist_ok=False);sys.addaudithook(audit)
 raw=read(A/"report.json");need(pin(raw)==EXPECTED,"whole completed original aggregate")
 d=parse(raw);need(d["status"]=="FAIL_160_F64_ADD_SUB_CASES_RETAINED" and d["cases"]==d["sessions"]==len(d["results"])==160 and d["failed_cases"]==4,"complete actual failure population")
 need(d["source_sha256"]=="b753218da1294f561fe1f30659121ac32884c63bbe20d7a73185bbf3d0e3f05e" and d["native_sha256"]=="65137821c392096a084912089177388a11b5103acdee2e15554d6dbb6820fa43","whole source/native identity")
 aggregate=compress(O/"complete-native-report.json.gz",raw);cases=json.loads(read(R/"probe/cases.json"));failures=[];files={}
 for i,row in enumerate(d["results"]):
  p=A/("result-%03d.json"%i);b=read(p);need(parse(b)==row,"whole160 individual versus aggregate typed equality")
  if row["result"]["status"]!="PASS_BOUNDED_F64_BINARY_AD_CASE":
   need(row["result"]["status"]=="FAIL_NATIVE_F64_BINARY_CASE","known original failure type")
   failures.append(dict(id=i,sample=cases[i],result=row["result"],individual=pin(b),transport_frames=row["transport"]["frames"],transport_Owner_reads=row["transport"]["owner_reads"]))
   files[p.relative_to(R).as_posix()]=b
   directory=A/("case-%03d"%i)
   for root,dirs,names in os.walk(directory,followlinks=False):
    for name in dirs:need(not (Path(root)/name).is_symlink(),"ordinary case directory")
    for name in names:
     f=Path(root)/name;n=f.relative_to(R).as_posix();need(n not in files,"unique complete failure file");files[n]=read(f)
 need(len(failures)==4 and len(files)<=4096 and sum(len(b) for b in files.values())<=268435456,"bounded complete failure population")
 for name in ["report.json","source-admission.json","processes/preflight/request.json","processes/preflight/receipt.json","processes/preflight/runner.stdout","processes/preflight/runner.stderr","processes/native160/request.json","processes/native160/receipt.json","processes/native160/runner.stdout","processes/native160/runner.stderr","native160/report.json","native160/control/runner.json","native160/control/runner.stdout","native160/control/runner.stderr"]:
  files[name]=read(R/name)
 manifest={name:{**pin(b),"mode":BOUND[str(R/name)]["mode"]} for name,b in files.items()}
 buffer=io.BytesIO()
 with tarfile.open(fileobj=buffer,mode="w",format=tarfile.USTAR_FORMAT) as tar:
  for name,b in sorted(files.items()):
   t=tarfile.TarInfo(name);t.size=len(b);t.mode=manifest[name]["mode"];t.uid=t.gid=t.mtime=0;t.uname=t.gname="";tar.addfile(t,io.BytesIO(b))
 archived=compress(O/"complete-four-failures.tar.gz",buffer.getvalue())
 summary=dict(schema="heptatorch.singlelinear160.complete-four-failures.r156.v1",status="COMPLETE_ORIGINAL_FAILING_RUN_PRESERVED",original_status=d["status"],aggregate=aggregate,whole160_individuals_equal_aggregate=True,failures=failures,failed_case_files=manifest,failure_archive=archived,frames=d["frames"],Owner_reads=d["owner_reads"],native_reexecuted=False,Torch_reexecuted=False,observer_or_replay_executed=False,expectations_modified=False,audit=AUDIT)
 for p,want in list(BOUND.items()):
  b=read(p);need({**pin(b),"mode":stat.S_IMODE(Path(p).stat().st_mode)}==want,"all complete data inputs reread")
 summary["inputs"]=BOUND;summary["all_inputs_reread"]=True
 report=save(O/"report.json",js(summary));brief=dict(status=summary["status"],report=report,aggregate=aggregate,failure_archive=archived,failures=[dict(id=r["id"],name=r["sample"]["name"],error=r["result"]["error"],traceback=r["result"]["traceback"]) for r in failures])
 save(O/"brief.json",js(brief));print(json.dumps(brief,sort_keys=True),flush=True)
if __name__=="__main__":main()
