#!/usr/bin/env python3
"""Run independent incoming-cache source refusal, full physical compiler, and original800 inverse gates."""
from pathlib import Path
import hashlib,json,os,stat,subprocess,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch";T=R/"tools/current_runtime/integrated_activation1179_incoming_cache_v2"
P=B/"native-activation-oracle-v1/python-base/bin/python3.12"
OUT=B/"input4-incoming-cache1179-source-v2/formal-v1"
PARENT=B/"view-saved1177-source-v1/source-only-v1/sealed/aggregate.hepta"
SOURCE=B/"input4-incoming-cache1179-source-v2/aggregate.hepta"
SHA="2f97263d65a3766dbcd6a5035d0fe6074e31287b7105ba1839999720b119a4bc"
PROJECT="b16f8040b50ee782c4d4470151b9b38c0d6a73e14547503475858c7ed48602f8"
CONTRACT="92edf8ddae1c558e7a5eede38e54385e0dbb2da35c1519c6363be85ba3b1e727"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(v,msg):
 if not v:raise AssertionError(msg)
def read(path,pin=None):
 st=path.lstat();need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,"complete regular source input")
 raw=path.read_bytes();en=path.lstat()
 need((st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns)==(en.st_dev,en.st_ino,en.st_size,en.st_mtime_ns,en.st_ctime_ns)
  and (pin is None or sha(raw)==pin),"whole stable source identity")
 return raw
def save(path,obj):
 with path.open("x") as f:json.dump(obj,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed source process")
 OUT.mkdir(exist_ok=False);logs=OUT/"logs";logs.mkdir();rows=[];started=time.monotonic();stage="source-identities"
 try:
  contract=json.loads(read(T/"source-contract.json",CONTRACT));read(T/"project.py",PROJECT);read(SOURCE,SHA)
  watched={T/n:read(T/n,pin) for n,pin in contract["local_inputs"].items()}
  watched[T/"source-contract.json"]=read(T/"source-contract.json",CONTRACT);watched[SOURCE]=read(SOURCE,SHA)
  stages=[
   ("local31-complete-source-controls",[str(T/"source_controls.py"),"--parent-source",str(PARENT),"--output",str(OUT/"local-source-controls")],1800),
   ("all-physical-native-compiler-units",[str(T/"preflight.py"),"--source",str(SOURCE),"--expected-source-sha256",SHA,"--output",str(OUT/"compiler-preflight")],3600),
   ("whole-original800-source-inverse",[str(T/"seal.py"),"--parent-source",str(PARENT),"--output",str(OUT/"sealed")],5400)]
  for stage,args,timeout in stages:
   print(json.dumps(dict(stage=stage,event="start",timeout_seconds=timeout),sort_keys=True),flush=True)
   command=[str(P),"-I","-S","-B",*args];out=logs/(stage+".stdout");err=logs/(stage+".stderr");begin=time.monotonic()
   with out.open("xb") as fo,err.open("xb") as fe:
    child=subprocess.run(command,cwd=R,stdin=subprocess.DEVNULL,stdout=fo,stderr=fe,timeout=timeout,check=False)
   row=dict(stage=stage,argv=command,cwd=str(R),exit_code=child.returncode,seconds=time.monotonic()-begin,
    timeout_seconds=timeout,timed_out=False,stdout_EOF=True,stderr_EOF=True,
    stdout_path=str(out),stdout_bytes=out.stat().st_size,stdout_sha256=sha(read(out)),
    stderr_path=str(err),stderr_bytes=err.stat().st_size,stderr_sha256=sha(read(err)))
   rows.append(row);save(logs/(stage+".process.json"),row)
   if out.stat().st_size:print(read(out).decode(),end="",flush=True)
   need(child.returncode==0 and not read(err),"actual complete source stage failed: "+stage)
  controls=json.loads(read(OUT/"local-source-controls/report.json"))
  preflight=json.loads(read(OUT/"compiler-preflight/report.json"))
  seal=json.loads(read(OUT/"sealed/report.json"))
  need(controls["corrupted_candidates"]==31 and controls["production_refusals"]==62 and len(controls["contract_refusals"])==5,"all declared original local gates completed")
  need(preflight["source_sha256"]==SHA and preflight["functions"]==1179
   and preflight["units"]==len(preflight["processes"]) and all(x["exit_code"]==0 and x["stderr_bytes"]==0 for x in preflight["processes"]),"every complete physical unit compiled with the fixed compiler")
  need(seal["source_sha256"]==SHA and seal["functions"]==1179 and seal["project_sha256"]==PROJECT
   and seal["source_contract_sha256"]==CONTRACT and seal["whole_actual_to_original800_source_chain_verified"]
   and not seal["native_execution_performed"],"whole actual original800 inverse and final physical source pins")
  need(read(OUT/"sealed/aggregate.hepta",SHA)==watched[SOURCE],"sealed source is the exact initial candidate")
  for path,raw in watched.items():need(read(path)==raw,"no source input changed during source gate execution")
  report=dict(status="PASS_INCOMING_CACHE1179_COMPLETE_SOURCE_LOCAL_REFUSALS_ALL_COMPILER_UNITS_AND_ORIGINAL800",
   source_sha256=SHA,functions=1179,project_sha256=PROJECT,source_contract_sha256=CONTRACT,
   local_corrupted_candidates=31,local_production_refusals=62,contract_refusals=5,
   units=preflight["units"],compiler_sha256=preflight["compiler_sha256"],
   source_inputs=seal["complete_source_files"],whole_actual_to_original800_source_chain_verified=True,
   reports={str(path.relative_to(OUT)):dict(bytes=path.stat().st_size,sha256=sha(read(path))) for path in
    (OUT/"local-source-controls/report.json",OUT/"compiler-preflight/report.json",OUT/"sealed/report.json",OUT/"sealed/aggregate.source-proof.json",OUT/"sealed/source-inputs.json")},
   processes=rows,seconds=time.monotonic()-started,native_runtime_or_Torch_or_linker_executed=False,
   cold_build_started=False,qualification_from_other_images_transferred=False,full_pytorch_rewrite_complete=False)
  save(OUT/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  save(OUT/"failure.json",dict(status="FAIL_SOURCE_ONLY",stage=stage,processes=rows,traceback=traceback.format_exc(),native_runtime_executed=False));raise
if __name__=="__main__":main()
