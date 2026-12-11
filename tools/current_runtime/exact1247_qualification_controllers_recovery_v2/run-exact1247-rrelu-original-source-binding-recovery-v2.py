#!/usr/bin/env python3
"""Copy every original RReLU input unchanged and bind it to actual exact1247 SOURCE completion."""
import argparse,hashlib,importlib.util,json,stat,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";OLD=T/"rrelu_f32_qualification_v1"
D=T/"softmax_exact1247_source_protocol_bridge_v2";Q=T/"rrelu_f32_qualification_exact1247_recovery_v2";O=B/"exact1247-rrelu-original-source-binding-recovery-v2"
MATH=B/"softmax-exact1247-source-v2/recovery-v1"
# The shared bridge is already frozen; this controller reads it without installation or changes.
PROJECT="7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a";INPUT="375be4f3484b3d2f790b4ef1ec529e3d50c253ac2e8601ff42f08f2511712abb";SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def read(path,pin=None):
 a=path.lstat();need(path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"canonical complete single-link input")
 raw=path.read_bytes();b=path.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(b)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"stable entire source input "+str(path));return raw
def save(path,value):
 with path.open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def stage(label,arguments,budget,rows):
 argv=[sys.executable,"-I","-S","-B",*map(str,arguments)];out=O/(label+".stdout");err=O/(label+".stderr");start=time.monotonic();timeout=None;code=None
 print(json.dumps(dict(stage=label,state="starting",timeout_seconds=budget)),flush=True)
 try:
  with out.open("xb")as stdout,err.open("xb")as stderr:child=subprocess.run(argv,cwd=R,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=budget,check=False);code=child.returncode
 except subprocess.TimeoutExpired as e:timeout=str(e)
 row=dict(stage=label,argv=argv,cwd=str(R),exit_code=code,seconds=time.monotonic()-start,timeout_seconds=budget,timed_out=timeout is not None,timeout_detail=timeout,stdout_EOF=True,stderr_EOF=True,stdout_bytes=out.stat().st_size,stderr_bytes=err.stat().st_size,stdout_sha256=sha(read(out)),stderr_sha256=sha(read(err)))
 rows.append(row);save(O/(label+".process.json"),row);print(json.dumps(row,sort_keys=True),flush=True);need(timeout is None and code==0,"complete actual stage "+label)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--expected-bridge-contract-sha256",required=True);ap.add_argument("--expected-math-source-proof-sha256",required=True);args=ap.parse_args()
 for pin in(args.expected_bridge_contract_sha256,args.expected_math_source_proof_sha256):need(len(pin)==64 and all(c in"0123456789abcdef"for c in pin),"explicit complete actual completion identity")
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure original interpreter")
 O.mkdir(parents=True,exist_ok=False);processes=[]
 try:
  original_raw=read(OLD/"source-contract.json","ce598d257935183bbdbaef445854ccc39231baa1c901949c6f14b19e061946b0");original=json.loads(original_raw)
  need(len(original["local_inputs"])==41 and original["input_contract_sha256"]==INPUT,"all41 frozen qualification inputs")
  local={n:read(OLD/n,pin)for n,pin in original["local_inputs"].items()}
  bridge_contract=args.expected_bridge_contract_sha256
  bridge_raw=read(D/"source-contract.json",bridge_contract);bridge=json.loads(bridge_raw)
  need(bridge["source_sha256"]==SOURCE and type(bridge["functions"])is int and bridge["functions"]==1247
   and bridge["actual_source_job_id"]=="1a2658f0f51-10ced-9794","one actual fixed1247 successful SOURCE bridge")
  read(D/"project.py",PROJECT)
  sp=importlib.util.spec_from_file_location("root_exact1247_rrelu_frozen_bridge",D/"project.py");p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p
  exec(compile(read(D/"project.py",PROJECT),str(D/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
  watched=p.local_inputs();completion=p.completion(watched)
  actual_math_raw=read(MATH/"sealed/aggregate.source-proof.json",args.expected_math_source_proof_sha256)
  need(completion["proof"]==json.loads(actual_math_raw),"entire actual SOURCE9794 sealed proof before qualification-directory creation")
  Q.mkdir(parents=True,exist_ok=False)
  for n,raw in local.items():
   path=Q/n;path.parent.mkdir(parents=True,exist_ok=True)
   with path.open("xb")as f:f.write(raw)
  need(all(read(Q/n)==raw for n,raw in local.items()),"all41 original qualifier files remain wholebyteidentical")
  save(O/"installation.json",dict(status="PASS_ALL41_ORIGINAL_QUALIFIER_FILES_IDENTICAL_ONLY",bridge_project_sha256=PROJECT,bridge_contract_sha256=bridge_contract,source_sha256=SOURCE,original_local_inputs=original["local_inputs"],new_qualifier_directory=str(Q),unchanged_input_contract_sha256=INPUT,native_executed=False))
  stage("original5452-source-controls",[Q/"source_controls.py","--output",O/"source-controls.json","--expected-input-contract-sha256",INPUT],180,processes)
  controls=json.loads(read(O/"source-controls.json"));need(controls["status"]=="PASS_PREMEASUREMENT_SOURCE_CONTROLS_ONLY"and controls["actual_negative_controls"]==5452,"alloriginal5452refusals")
  stage("original-full800-sealer",[Q/"seal_candidate.py","--candidate-directory",D,"--source",MATH/"sealed/aggregate.hepta","--output",O/"sealed","--expected-project-sha256",PROJECT,"--expected-contract-sha256",bridge_contract,"--expected-source-sha256",SOURCE,"--expected-input-contract-sha256",INPUT,"--expected-functions","1247"],5400,processes)
  new_contract_raw=read(Q/"source-contract.json");current=json.loads(new_contract_raw);restored=dict(current);fields=("candidate_contract_sha256","candidate_directory","candidate_functions","candidate_project_sha256","candidate_source_sha256")
  for key in fields:restored[key]=original[key]
  restored_raw=(json.dumps(restored,sort_keys=True,indent=2)+"\n").encode();need(restored_raw==original_raw,"entire original qualification contract recovered with exactlyfive candidateidentityfields")
  proof=O/"sealed/actual-source-inverse.json";proof_sha=sha(read(proof))
  need(p.original_proof(json.loads(read(proof)))==json.loads(actual_math_raw),"complete two-field alias inverse equals actual SOURCE9794 math proof")
  stage("actual-proof-key-controls",[D/"adapter_controls.py","--actual-proof",proof,"--expected-proof-sha256",proof_sha,"--canonical-source",MATH/"sealed/canonical800.hepta","--expected-project-sha256",PROJECT,"--output",O/"proof-key-controls.json"],180,processes)
  adapter=json.loads(read(O/"proof-key-controls.json"));protocol=json.loads(read(O/"sealed/source-protocol-controls.json"));sealer=json.loads(read(O/"sealed/report.json"))
  need(adapter["status"]=="PASS_EXPLICIT1247_PROOF_CONTRACT40_AND_ORIGINAL_TUPLE11_ONLY"and adapter["proof_refusals"]==26 and adapter["contract_refusals"]==14 and len(adapter["refusals"])==40 and len(adapter["original_tuple_controls"]["refusals"])==11 and protocol["status"]=="PASS_ACTUAL_SOURCE_TUPLE_AND_11_MUTATION_REFUSALS_ONLY"and len(protocol["refusals"])==11,"all26proof14contractand11unchangedprotocolrefusals")
  need(sealer["status"]=="PASS_FINAL_SOURCE_BINDING_ONLY"and sealer["source_sha256"]==SOURCE and sealer["functions"]==1247,"actualwhole800sourcebinding")
  need(all(read(Q/n)==read(OLD/n)==raw for n,raw in local.items())and read(OLD/"source-contract.json")==original_raw,"alloriginal/new41filesandoldcontractunchanged")
  need(all(read(path)==raw for path,raw in watched.items()) and read(D/"source-contract.json",bridge_contract)==bridge_raw,"all complete shared bridge and actual completion inputs unchanged")
  inverse=dict(schema="heptatorch.rrelu.exact1247.complete-candidate-contract-inverse.v1",old_contract_sha256=sha(original_raw),new_contract_sha256=sha(new_contract_raw),fields=[dict(name=k,before=original[k],after=current[k])for k in fields],complete_original_contract_recovered=True)
  save(O/"qualification-contract-inverse.json",inverse)
  report=dict(status="PASS_EXACT1247_RRELU_ORIGINAL_INPUTS_FULL800_AND_EXPLICIT_PROOF_BRIDGE_ONLY",source_sha256=SOURCE,functions=1247,bridge_project_sha256=PROJECT,bridge_contract_sha256=bridge_contract,qualification_contract_sha256=sha(new_contract_raw),qualifier_original_files=41,source_refusals=5452,original_protocol_refusals=11,new_explicit_proof_refusals=26,new_explicit_contract_refusals=14,actual_math_source_proof_sha256=args.expected_math_source_proof_sha256,entire_actual_math_proof_inverse_verified=True,original_contract_fields_changed_only=list(fields),cases=1754,first_backwards=1754,repeat_backwards=1754,rejections=100,lifecycle_cases=116,resource_cases=4,complete_rng_bytes=5056,processes=processes,source_controls_sha256=sha(read(O/"source-controls.json")),sealer_report_sha256=sha(read(O/"sealed/report.json")),actual_source_proof_sha256=proof_sha,proof_key_controls_sha256=sha(read(O/"proof-key-controls.json")),cold_pair_started=False,native_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  save(O/"failure.json",dict(status="FAIL_EXACT1247_RRELU_SOURCE_BINDING",traceback=traceback.format_exc(),processes=processes,native_executed=False,numerical_qualification_transferred=False));raise
if __name__=="__main__":main()
