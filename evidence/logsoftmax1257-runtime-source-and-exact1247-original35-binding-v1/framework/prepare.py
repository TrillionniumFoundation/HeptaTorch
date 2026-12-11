#!/usr/bin/env python3
"""Create only seven explicit runtime-admission files; run pure local source checks."""
import hashlib,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
P=B/"continuation-inputs/logsoftmax-private-nan1257-runtime-framework-payload-v1.json"
PIN="f1b082b826c52180dac42aa23e72cfc06205eee065689ebc5c711619a70fe2c5"
OUT=B/"logsoftmax-private-nan1257-runtime-source-install-v1"
Q=B/"HeptaTorch/tools/current_runtime/logsoftmax_private_nan1257_runtime_qualification_v1"
PURE=B/"native-activation-oracle-v1/python-base/bin/python3.12"
CONTRACT="e5cb942f3665da9e593b6c14315e1e96c06bc679607210fcc2412e238aa5a793"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def read(p,pin=None):
 a=p.lstat();raw=p.read_bytes();z=p.lstat();key=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
 need(p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and key(a)==key(z)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"complete stable input "+str(p));return raw
def emit(p,x):
 with p.open("x")as f:f.write(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated actual source preparation")
 OUT.mkdir(exist_ok=False);report={"schema":"heptatorch.logsoftmax1257.runtime-framework-prepare.v1","status":"RUNNING","native_executed":False,"Torch_executed":False,"compiler_executed":False,"HIA_modified":False}
 try:
  raw=read(P,PIN);v=json.loads(raw);need(v["directory"]==str(Q)and len(v["files"])==7,"exact new source directory and census")
  need(not Q.exists(),"create-only new source directory");Q.mkdir(mode=0o700);(Q/"origin").mkdir(mode=0o700)
  names=set()
  for row in v["files"]:
   name=Path(row["name"]);need(not name.is_absolute()and ".."not in name.parts and str(name)not in names,"unique relative whole source");names.add(str(name))
   body=row["text"].encode();need(len(body)==row["bytes"]and sha(body)==row["sha256"],"whole source payload")
   if name.suffix==".py":compile(body,str(Q/name),"exec",dont_inherit=True,optimize=0)
   with(Q/name).open("xb")as f:f.write(body)
   (Q/name).chmod(0o644);need(read(Q/name,row["sha256"])==body,"exact installed source")
  need(names=={"source_profile.py","run.py","run-derivation.json","origin/run.py","source_controls.py","README.md","source-contract.json"},"complete production file set")
  argv=[str(PURE),"-I","-S","-B",str(Q/"source_controls.py"),"--output",str(OUT/"local"),"--expected-contract-sha256",CONTRACT,"--local-only"]
  emit(OUT/"local.intent.json",dict(argv=argv,timeout_seconds=600))
  stamp=time.monotonic()
  with(OUT/"local.stdout").open("xb")as o,(OUT/"local.stderr").open("xb")as e:
   r=subprocess.run(argv,cwd=B,env=dict(PATH="",PYTHONDONTWRITEBYTECODE="1"),stdout=o,stderr=e,timeout=600)
  out,err=read(OUT/"local.stdout"),read(OUT/"local.stderr")
  receipt=dict(argv=argv,timeout_seconds=600,exit_code=r.returncode,stdout_bytes=len(out),stderr_bytes=len(err),stdout_sha256=sha(out),stderr_sha256=sha(err),stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-stamp)
  emit(OUT/"local.receipt.json",receipt);need(r.returncode==0 and not err,"actual local source controls failed")
  for row in v["files"]:need(read(Q/row["name"],row["sha256"])==row["text"].encode(),"all installed source unchanged")
  report.update(status="PASS_RUNTIME_FRAMEWORK_PREPARATION_AND_LOCAL_CONTROLS_ONLY",directory=str(Q),files=7,source_contract_sha256=CONTRACT,local_report_sha256=sha(read(OUT/"local/report.json")),local_receipt=receipt)
 except BaseException as e:
  report.update(status="FAIL",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()));emit(OUT/"failure.json",report)
 emit(OUT/"report.json",report)
 print(json.dumps(report,sort_keys=True),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
