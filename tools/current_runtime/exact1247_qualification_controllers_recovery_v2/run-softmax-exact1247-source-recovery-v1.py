#!/usr/bin/env python3
"""One source-only exact1247 local-controls/compiler/full800 pipeline; never cold or native."""
import hashlib,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
D=T/"softmax_exact_f32_v2";O=B/"softmax-exact1247-source-v2/recovery-v1"
PARENT=B/"softmin-protocol-canonical-source-v1/sealed/aggregate.hepta"
DRAFT=B/"softmax-exact-words-draft-v1/source-v2/aggregate.hepta"
FIXED=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/candidate/aggregate.hepta")
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
PROJECT="0b5622b96e1f3444e5c2e0196dac11296532797bd532844b50e325ca7c558d6e"
CONTRACT="44726b8272aa5edeaae4c399438649240b953b3e59a14549919f3eb89f5a51b9"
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
  read(PARENT,"7c743e8df6d17fcf199548970967e9d0af1bf9a88d0cf5960efb170a9af923d9")
  read(FIXED,"6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd")
  candidate=read(DRAFT,SOURCE);(O/"aggregate-input.hepta").write_bytes(candidate)
  mem={x.split(":")[0]:int(x.split()[1])*1024 for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")}
  fs=os.statvfs(B);free=fs.f_bavail*fs.f_frsize
  need(mem["MemAvailable"]>=4*1024**3 and free>=8*1024**3,"real source-only resource capacity")
  save(O/"resource-admission.json",dict(mem_available_bytes=mem["MemAvailable"],filesystem_available_bytes=free,minimum_memory=4*1024**3,minimum_disk=8*1024**3,native_execution=False))
  stages=[
   ("local46-controls",[str(D/"source_controls.py"),"--parent-source",str(PARENT),"--fixed858-source",str(FIXED),"--output",str(O/"local-controls"),"--local-only"],1800),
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
  controls=json.loads((O/"local-controls/report.json").read_bytes());compiler=json.loads((O/"compiler-preflight/report.json").read_bytes());seal=json.loads((O/"sealed/report.json").read_bytes());proof=json.loads(read(O/"sealed/aggregate.source-proof.json",seal["complete_proof_sha256"]))
  need(controls["status"]=="PASS_LOCAL_COMPLETE_SOURCE_REFUSALS_ONLY" and controls["source_sha256"]==SOURCE and controls["functions"]==1247 and controls["corrupted_candidates"]==46 and controls["production_refusals"]==92 and controls["actual_model_receipt_refusals"]==32 and controls["all_four_same_source_model_receipts_verified"] is True and controls["complete_source_inverse_positive"] is True and controls["original_parser_and_global_SSA_positive"] is True,"all local source predicates; complete inherited984 controls deferred to one cold stage")
  need(compiler["source_sha256"]==SOURCE and compiler["functions"]==1247 and len(compiler["processes"])==compiler["units"]==compiler["original_parser_partition_report"]["units"] and all(x["exit_code"]==0 and x["stderr_bytes"]==0 for x in compiler["processes"]),"all actual native compiler units")
  need(seal["status"]=="PASS_COMPLETE_SOFTMAX_EXACT_F32_SOURCE_TO_ORIGINAL800_ONLY" and seal["source_sha256"]==proof["source_sha256"]==SOURCE and seal["functions"]==proof["functions"]==1247 and proof["whole_actual_to_original800_source_chain_verified"] is True and seal["canonical800_source_sha256"]==proof["canonical800_source_sha256"]=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c" and seal["source_contract_sha256"]==CONTRACT and seal["project_sha256"]==PROJECT and seal["native_executed"] is False,"complete frozen actual source and800 chain")
  for p,pin in watched.items():read(p,pin)
  result=dict(status="PASS_SOFTMAX_EXACT1247_SOURCE_CONTROLS_ALL_COMPILER_AND_COMPLETE800_ONLY",source_sha256=SOURCE,project_sha256=PROJECT,source_contract_sha256=CONTRACT,functions=1247,blocks=proof["blocks"],compiler_units=compiler["units"],processes=processes,local_controls_sha256=sha((O/"local-controls/report.json").read_bytes()),compiler_report_sha256=sha((O/"compiler-preflight/report.json").read_bytes()),seal_report_sha256=sha((O/"sealed/report.json").read_bytes()),source_proof_sha256=seal["complete_proof_sha256"],complete_source_files=seal["source_input_files"],source_input_manifest_sha256=seal["source_input_manifest_sha256"],whole_actual_to_original800_source_chain_verified=True,inherited984_controls_deferred_to_single_combined_cold=True,combined_cold_variants=1030,combined_cold_refusals=2060,original111_executions_in_this_source_stage=0,original111_executions_in_combined_cold=1,native_runtime_executed=False,numerical_qualification_transferred=False)
  save(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  save(O/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes,source_sha256=SOURCE,native_runtime_executed=False));raise
if __name__=="__main__":main()
