#!/usr/bin/env python3
"""Create-only independent runtime source v2; no compiler, Torch or native execution."""
import argparse,ast,hashlib,json,os,stat,sys,time,traceback,types
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,pin=None):
 p=Path(p);a=p.lstat();assert p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1
 b=p.read_bytes();z=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 assert key(a)==key(z)and len(b)==a.st_size and(pin is None or sha(b)==pin);return b
def emit(path,x):
 with Path(path).open("xb")as f:f.write(enc(x))
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--payload",type=Path,required=True);ap.add_argument("--expected-payload-sha256",required=True)
 ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 out=a.output;out.mkdir(parents=True,exist_ok=False);start=time.monotonic();r={"status":"RUNNING"}
 try:
  raw=read(a.payload,a.expected_payload_sha256);v=json.loads(raw)
  assert v["schema"]=="heptatorch.logsoftmax1257.runtime-scoped-input-install-payload.v2"
  q=Path(v["target_directory"]);assert q.name=="logsoftmax_private_nan1257_runtime_qualification_v2" and q.parent==Path(v["original_directory"]).parent
  original=Path(v["original_directory"]);old_before={str(p):read(p)for p in sorted(original.rglob("*"))if p.is_file()}
  assert len(old_before)==7 and sha(old_before[str(original/"source-contract.json")])==v["original_source_contract_sha256"]
  allbytes={}
  for name,row in v["files"].items():
   rel=Path(name);assert not rel.is_absolute()and".."not in rel.parts and row["mode"]==384
   data=row["text"].encode()if"text"in row else read(Path(row["copy_from"]),row["sha256"])
   assert len(data)==row["bytes"]and sha(data)==row["sha256"]
   if name.endswith(".py"):ast.parse(data,filename=str(q/rel))
   allbytes[name]=data
  assert len(allbytes)==15
  contract=json.loads(allbytes["source-contract.json"])
  assert contract["local_inputs"]=={name:sha(data)for name,data in allbytes.items()if name!="source-contract.json"}
  q.mkdir(exist_ok=False)
  for name,data in allbytes.items():
   dst=q/name;dst.parent.mkdir(parents=True,exist_ok=True)
   with dst.open("xb")as f:f.write(data);f.flush();os.fsync(f.fileno())
   dst.chmod(0o600);assert read(dst)==data
  m=types.ModuleType("runtime1257_independent_v2_installed_profile");m.__file__=str(q/"source_profile.py");sys.modules[m.__name__]=m
  exec(compile(allbytes["source_profile.py"],m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
  captured={}
  def bind(path,pin=None):
   raw=read(path,pin);assert str(path)not in captured or captured[str(path)]==raw;captured[str(path)]=raw;return raw
  actual,old,baseline=m.verify_framework(bind);assert actual==contract
  assert old_before=={str(p):read(p)for p in sorted(original.rglob("*"))if p.is_file()}
  for p,data in captured.items():assert read(Path(p))==data
  r=dict(status="PASS_CREATE_ONLY_SCOPED_INPUT_RUNTIME15_FULL_INVERSES_SOURCE_ONLY",
   directory=str(q),source_files=15,source_sha256=m.SOURCE,functions=1257,
   source_contract_sha256=sha(allbytes["source-contract.json"]),source_profile_sha256=sha(allbytes["source_profile.py"]),
   original7_files_unchanged=True,whole_runner_inverse=True,whole_engine_inverse=True,whole_controls_inverse=True,
   payload_sha256=sha(raw),captured_inputs={p:{"bytes":len(data),"sha256":sha(data),"mode":stat.S_IMODE(Path(p).stat().st_mode)}for p,data in captured.items()},
   native_executed=False,Torch_executed=False,compiler_executed=False,full_source_profiles_executed=0,runtime_qualification_granted=False)
 except BaseException as e:
  r=dict(status="FAIL",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
  emit(out/"failure.json",r)
 r["elapsed_seconds"]=time.monotonic()-start;emit(out/"report.json",r)
 print(json.dumps({k:r.get(k)for k in("status","directory","source_files","source_contract_sha256","source_profile_sha256","elapsed_seconds","error")},sort_keys=True),flush=True)
 return 0 if r["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
