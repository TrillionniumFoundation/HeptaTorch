#!/usr/bin/env python3
"""One source-only common1217 local-controls/compiler/full800 pipeline; never cold or native."""
import hashlib,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
D=T/"integrated_activation1217_common_inputs_v2";O=B/"common1217-source-v2/formal-v1"
PARENT=B/"view-saved1177-source-v1/source-only-v1/sealed/aggregate.hepta"
DRAFT=B/"common1217-composition-draft-v1/aggregate.hepta"
FIXED=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/candidate/aggregate.hepta")
SOURCE="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
PROJECT="7867c67d06d1d57e087254cdfaca59b6f85b72eeb3e1e720dfb4ec4d6c09b219"
CONTRACT="abd85099b8e8a64f6b65a91c7a90de70f5ec0c1f21687d0ada6b5f34efc43ce9"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def save(p,v):
 with p.open("x") as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def read(p,pin):
 a=p.lstat();raw=p.read_bytes();z=p.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and (a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns) and sha(raw)==pin,"whole stable source identity "+str(p));return raw
def main():
 need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed pure CPython3.12")
 O.mkdir(parents=True,exist_ok=False);logs=O/"logs";logs.mkdir();processes=[]
 try:
  read(D/"project.py",PROJECT);raw=read(D/"source-contract.json",CONTRACT);contract=json.loads(raw)
  watched={D/"project.py":PROJECT,D/"source-contract.json":CONTRACT}
  for n,pin in contract["local_inputs"].items():read(D/n,pin);watched[D/n]=pin
  read(PARENT,"9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36")
  read(FIXED,"6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd")
  candidate=read(DRAFT,SOURCE);(O/"aggregate-input.hepta").write_bytes(candidate)
  mem={x.split(":")[0]:int(x.split()[1])*1024 for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")}
  fs=os.statvfs(B);free=fs.f_bavail*fs.f_frsize
  need(mem["MemAvailable"]>=4*1024**3 and free>=8*1024**3,"real source-only resource capacity")
  save(O/"resource-admission.json",dict(mem_available_bytes=mem["MemAvailable"],filesystem_available_bytes=free,minimum_memory=4*1024**3,minimum_disk=8*1024**3,native_execution=False))
  stages=[
   ("local65-controls",[str(D/"source_controls.py"),"--parent-source",str(PARENT),"--fixed858-source",str(FIXED),"--output",str(O/"local-controls.json"),"--local-only"],1800),
   ("all-physical-compiler-units",[str(D/"preflight.py"),"--source",str(O/"aggregate-input.hepta"),"--expected-source-sha256",SOURCE,"--output",str(O/"compiler-preflight")],3600),
   ("whole800-source-seal",[str(D/"seal.py"),"--parent-source",str(PARENT),"--output",str(O/"sealed")],5400)]
  for label,args,budget in stages:
   argv=[sys.executable,"-I","-S","-B",*args];out=logs/(label+".stdout");err=logs/(label+".stderr")
   print(json.dumps(dict(stage=label,state="starting",timeout_seconds=budget)),flush=True);begin=time.monotonic()
   with out.open("xb") as stdout,err.open("xb") as stderr:
    child=subprocess.run(argv,cwd=R,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=budget,check=False)
   row=dict(stage=label,argv=argv,cwd=str(R),exit_code=child.returncode,seconds=time.monotonic()-begin,timeout_seconds=budget,timed_out=False,
    stdout_EOF=True,stderr_EOF=True,stdout_bytes=out.stat().st_size,stderr_bytes=err.stat().st_size,stdout_sha256=sha(out.read_bytes()),stderr_sha256=sha(err.read_bytes()))
   processes.append(row);save(logs/(label+".process.json"),row)
   print(json.dumps(row,sort_keys=True),flush=True);need(child.returncode==0,"source-only stage failed: "+label)
  controls=json.loads((O/"local-controls.json").read_bytes());compiler=json.loads((O/"compiler-preflight/report.json").read_bytes());seal=json.loads((O/"sealed/report.json").read_bytes())
  need(controls["status"]=="PASS_LOCAL_SOURCE_CONTROLS_ONLY" and controls["corrupted_candidates"]==65 and controls["production_refusals"]==130 and controls["inherited111_executions"]==0 and controls["all_inputs_unchanged"] and controls["local_controls"]["actual_terminal_refusals"]==32 and controls["local_controls"]["actual_common_model_receipts_bound"]==4,"all local source predicates; no repeated inherited861")
  need(compiler["source_sha256"]==SOURCE and compiler["functions"]==1217 and len(compiler["processes"])==compiler["units"]==compiler["original_parser_partition_report"]["units"] and all(x["exit_code"]==0 and x["stderr_bytes"]==0 for x in compiler["processes"]),"all actual native compiler units")
  need(seal["source_sha256"]==SOURCE and seal["whole_actual_to_original800_source_chain_verified"] and seal["source_contract_sha256"]==CONTRACT and seal["project_sha256"]==PROJECT,"complete frozen actual source and800 chain")
  for p,pin in watched.items():read(p,pin)
  result=dict(status="PASS_COMMON1217_SOURCE_CONTROLS_ALL_COMPILER_AND_COMPLETE800_ONLY",source_sha256=SOURCE,project_sha256=PROJECT,source_contract_sha256=CONTRACT,functions=1217,blocks=seal["blocks"],compiler_units=compiler["units"],processes=processes,local_controls_sha256=sha((O/"local-controls.json").read_bytes()),compiler_report_sha256=sha((O/"compiler-preflight/report.json").read_bytes()),seal_report_sha256=sha((O/"sealed/report.json").read_bytes()),source_proof_sha256=seal["source_proof_sha256"],complete_source_files=seal["complete_source_files"],whole_actual_to_original800_source_chain_verified=True,inherited861_controls_deferred_to_single_combined_cold=True,native_runtime_executed=False,numerical_qualification_transferred=False)
  save(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  save(O/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes,source_sha256=SOURCE,native_runtime_executed=False));raise
if __name__=="__main__":main()
