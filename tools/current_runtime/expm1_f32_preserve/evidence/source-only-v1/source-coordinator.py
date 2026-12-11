#!/usr/bin/env python3
"""Run actual preserve source controls, all fixed compiler units, then complete800 seal."""
from pathlib import Path
import hashlib,json,stat,subprocess,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch";D=R/"tools/current_runtime/expm1_f32_preserve"
O=B/"expm1-preserve1104-source-v1/formal-v1"
PARENT=B/"expm11104-independent-cold-v3/aggregate.hepta"
SOURCE="649ecc98f4077218d774096e7860e5e7669db6ade4c4a55d2478d9b01177ffdb"
PROJECT="2c4994f783be7e3fce251e26814806b73e670e893b81f5b21cce56fdfe507214"
CONTRACT="e63dcefb89d558aac18adbea29ee58d117e1a4590cb42d26b0a88aa9b4f2c43e"
COMPILER=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def read(path,pin=None):
 a=path.lstat();need(path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"complete regular input")
 raw=path.read_bytes();z=path.lstat()
 need((a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_mode,z.st_size,z.st_mtime_ns,z.st_ctime_ns) and (pin is None or sha(raw)==pin),"complete source identity")
 return raw
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
 with path.open("xb") as f:f.write(raw)
 return sha(raw)
def main():
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize,"fixed pure source interpreter")
 O.mkdir(parents=True,exist_ok=False);logs=O/"logs";logs.mkdir();processes=[];stage_name="initial"
 c=json.loads(read(D/"source-contract.json",CONTRACT));read(D/"project.py",PROJECT);read(PARENT,c["parent_source_sha256"])
 inputs={D/"source-contract.json":read(D/"source-contract.json",CONTRACT)}
 for group in ("body_inputs","local_inputs"):
  for name,pin in c[group].items():inputs[D/name]=read(D/name,pin)
 inputs[Path(__file__).resolve()]=read(Path(__file__).resolve())
 def unchanged():need(all(read(p)==raw for p,raw in inputs.items()),"every whole input unchanged")
 def stage(name,args,timeout):
  nonlocal stage_name
  stage_name=name;unchanged();args=[str(x) for x in args];out=logs/(name+".stdout");err=logs/(name+".stderr")
  print(json.dumps(dict(stage=name,status="RUNNING",argv=args)),flush=True);t=time.monotonic();timed=False;code=None
  with out.open("xb") as so,err.open("xb") as se:
   try:code=subprocess.run(args,cwd=R,stdin=subprocess.DEVNULL,stdout=so,stderr=se,timeout=timeout,check=False).returncode
   except subprocess.TimeoutExpired:timed=True
  row=dict(name=name,argv=args,cwd=str(R),exit_code=code,timed_out=timed,timeout_seconds=timeout,seconds=time.monotonic()-t,
   stdout_EOF=True,stderr_EOF=True,stdout_bytes=out.stat().st_size,stderr_bytes=err.stat().st_size,
   stdout_sha256=sha(read(out)),stderr_sha256=sha(read(err)))
  processes.append(row);save(logs/(name+".process.json"),row);print(json.dumps(row,sort_keys=True),flush=True)
  need(not timed and code==0,"actual source stage failed: "+name);unchanged()
 core=[sys.executable,"-I","-S","-B"]
 try:
  stage("complete-preserve-and247-parent-source-controls",[*core,D/"source_controls.py","--parent-source",PARENT,"--output",O/"source-controls.json"],1800)
  controls=json.loads(read(O/"source-controls.json"));need(controls["status"]=="PASS_EXPM1_PRESERVE_LOCAL_SOURCE_CONTROLS_ONLY" and controls["inherited_expm1104_corruptions"]==247 and controls["source_sha256"]==SOURCE,"actual all inherited+new controls")
  stage("all-original-fixed-compiler-units",[*core,D/"preflight.py","--parent-source",PARENT,"--compiler",COMPILER,"--output",O/"compiler-preflight"],3600)
  preflight=json.loads(read(O/"compiler-preflight/report.json"));need(preflight["status"]=="PASS_COMPLETE_FIXED_COMPILER_PREFLIGHT_ONLY" and preflight["functions"]==1104 and preflight["source_sha256"]==SOURCE,"all actual compiler units")
  stage("complete-original800-source-seal",[*core,D/"seal.py","--parent-source",PARENT,"--output-source",O/"sealed/aggregate.hepta"],7200)
  seal=json.loads(read(logs/"complete-original800-source-seal.stdout"));proof=json.loads(read(O/"sealed/aggregate.source-proof.json"))
  need(seal["status"]=="SEALED_SOURCE_ONLY" and seal["source_sha256"]==SOURCE and seal["source_contract_sha256"]==CONTRACT and
   seal["functions"]==1104 and proof["whole_actual_to_original800_source_chain_verified"],"complete original800 fresh seal")
  unchanged()
  result=dict(status="PASS_COMPLETE_PRESERVE_SOURCE_COMPILER_AND_ORIGINAL800_ONLY",source_sha256=SOURCE,project_sha256=PROJECT,
   source_contract_sha256=CONTRACT,functions=1104,units=preflight["units"],changed_functions=c["changed_functions"],added_functions=[],
   original_functions_unchanged=1103,source_input_files=seal["source_input_files"],
   corrupted_candidates=controls["corrupted_candidates"],production_refusals=controls["production_refusals"],
   complete_marker_model=controls["complete_marker_model"],semantic_mutations_refused=controls["semantic_mutations_refused"],
   source_controls_sha256=sha(read(O/"source-controls.json")),compiler_preflight_sha256=sha(read(O/"compiler-preflight/report.json")),
   source_proof_sha256=sha(read(O/"sealed/aggregate.source-proof.json")),processes=processes,
   original111_ancestor_controls_executed=False,linker_executed=False,native_runtime_executed=False,Torch_executed=False,
   numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  save(O/"failure.json",dict(status="FAIL",stage=stage_name,traceback=traceback.format_exc(),processes=processes,
    native_runtime_executed=False,automatic_retry=False));raise
if __name__=="__main__":main()
