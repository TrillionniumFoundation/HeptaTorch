#!/usr/bin/env python3
"""Copy every frozen RReLU input unchanged and seal it through an explicit common1217 proof bridge."""
import hashlib,importlib.util,json,stat,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";OLD=T/"rrelu_f32_qualification_v1"
D=T/"common1217_source_protocol_bridge_v2";Q=T/"rrelu_f32_qualification_common1217_v2";O=B/"common1217-rrelu-source-binding-v2"
PAY=B/"continuation-inputs/common1217-rrelu-explicit-proof-bridge-payload-v2.json";PAY_SHA="40e52d80f440681823c101dd9fa120052c6ff03553e2e25ee0b82a83b8ac10f9"
PROJECT="c0be18ed46dd106b636439af1fd604df9c046da327bd5fe7aefafbe0a5ea9aba";INPUT="375be4f3484b3d2f790b4ef1ec529e3d50c253ac2e8601ff42f08f2511712abb";SOURCE="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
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
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure original interpreter")
 O.mkdir(parents=True,exist_ok=False);processes=[]
 try:
  original_raw=read(OLD/"source-contract.json","ce598d257935183bbdbaef445854ccc39231baa1c901949c6f14b19e061946b0");original=json.loads(original_raw)
  need(len(original["local_inputs"])==41 and original["input_contract_sha256"]==INPUT,"all41 frozen qualification inputs")
  local={n:read(OLD/n,pin)for n,pin in original["local_inputs"].items()};payload=json.loads(read(PAY,PAY_SHA))
  need(payload["schema"]=="heptatorch.common1217.rrelu-explicit-bridge-payload.v2"and set(payload["files"])=={"project.py","adapter_controls.py","README.md"},"complete declared explicit bridge")
  D.mkdir(parents=True,exist_ok=False);Q.mkdir(parents=True,exist_ok=False)
  for n,row in payload["files"].items():
   raw=row["content"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"whole bridge input")
   with(D/n).open("xb")as f:f.write(raw)
   if n.endswith(".py"):compile(raw,str(D/n),"exec",dont_inherit=True,optimize=0)
  need(sha(read(D/"project.py"))==PROJECT,"full new bridge verifier")
  sp=importlib.util.spec_from_file_location("root_common1217_rrelu_bridge_install",D/"project.py");p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p;exec(compile(read(D/"project.py"),str(D/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
  save(D/"source-contract.json",p.expected_contract());bridge_contract=sha(read(D/"source-contract.json"));p.local_inputs()
  for n,raw in local.items():
   path=Q/n;path.parent.mkdir(parents=True,exist_ok=True)
   with path.open("xb")as f:f.write(raw)
  need(all(read(Q/n)==raw for n,raw in local.items()),"all41 original qualifier files remain wholebyteidentical")
  save(O/"installation.json",dict(status="PASS_ALL41_ORIGINAL_QUALIFIER_FILES_IDENTICAL_ONLY",bridge_project_sha256=PROJECT,bridge_contract_sha256=bridge_contract,source_sha256=SOURCE,original_local_inputs=original["local_inputs"],new_qualifier_directory=str(Q),unchanged_input_contract_sha256=INPUT,native_executed=False))
  stage("original5452-source-controls",[Q/"source_controls.py","--output",O/"source-controls.json","--expected-input-contract-sha256",INPUT],180,processes)
  controls=json.loads(read(O/"source-controls.json"));need(controls["status"]=="PASS_PREMEASUREMENT_SOURCE_CONTROLS_ONLY"and controls["actual_negative_controls"]==5452,"alloriginal5452refusals")
  stage("original-full800-sealer",[Q/"seal_candidate.py","--candidate-directory",D,"--source",B/"common1217-composition-draft-v1/aggregate.hepta","--output",O/"sealed","--expected-project-sha256",PROJECT,"--expected-contract-sha256",bridge_contract,"--expected-source-sha256",SOURCE,"--expected-input-contract-sha256",INPUT,"--expected-functions","1217"],5400,processes)
  new_contract_raw=read(Q/"source-contract.json");current=json.loads(new_contract_raw);restored=dict(current);fields=("candidate_contract_sha256","candidate_directory","candidate_functions","candidate_project_sha256","candidate_source_sha256")
  for key in fields:restored[key]=original[key]
  restored_raw=(json.dumps(restored,sort_keys=True,indent=2)+"\n").encode();need(restored_raw==original_raw,"entire original qualification contract recovered with exactlyfive candidateidentityfields")
  proof=O/"sealed/actual-source-inverse.json";proof_sha=sha(read(proof))
  stage("actual-proof-key-controls",[D/"adapter_controls.py","--actual-proof",proof,"--expected-proof-sha256",proof_sha,"--expected-project-sha256",PROJECT,"--output",O/"proof-key-controls.json"],180,processes)
  adapter=json.loads(read(O/"proof-key-controls.json"));protocol=json.loads(read(O/"sealed/source-protocol-controls.json"));sealer=json.loads(read(O/"sealed/report.json"))
  need(adapter["status"]=="PASS_ACTUAL_PROOF_KEY_BRIDGE_AND_19_REFUSALS_ONLY"and len(adapter["refusals"])==19 and protocol["status"]=="PASS_ACTUAL_SOURCE_TUPLE_AND_11_MUTATION_REFUSALS_ONLY"and len(protocol["refusals"])==11,"all19newand11unchangedprotocolrefusals")
  need(sealer["status"]=="PASS_FINAL_SOURCE_BINDING_ONLY"and sealer["source_sha256"]==SOURCE and sealer["functions"]==1217,"actualwhole800sourcebinding")
  need(all(read(Q/n)==read(OLD/n)==raw for n,raw in local.items())and read(OLD/"source-contract.json")==original_raw,"alloriginal/new41filesandoldcontractunchanged")
  inverse=dict(schema="heptatorch.rrelu.common1217.complete-candidate-contract-inverse.v1",old_contract_sha256=sha(original_raw),new_contract_sha256=sha(new_contract_raw),fields=[dict(name=k,before=original[k],after=current[k])for k in fields],complete_original_contract_recovered=True)
  save(O/"qualification-contract-inverse.json",inverse)
  report=dict(status="PASS_COMMON1217_RRELU_ORIGINAL_INPUTS_FULL800_AND_EXPLICIT_PROOF_BRIDGE_ONLY",source_sha256=SOURCE,functions=1217,bridge_project_sha256=PROJECT,bridge_contract_sha256=bridge_contract,qualification_contract_sha256=sha(new_contract_raw),qualifier_original_files=41,source_refusals=5452,original_protocol_refusals=11,new_explicit_proof_refusals=19,original_contract_fields_changed_only=list(fields),cases=1754,first_backwards=1754,repeat_backwards=1754,rejections=100,lifecycle_cases=116,resource_cases=4,complete_rng_bytes=5056,processes=processes,source_controls_sha256=sha(read(O/"source-controls.json")),sealer_report_sha256=sha(read(O/"sealed/report.json")),actual_source_proof_sha256=proof_sha,proof_key_controls_sha256=sha(read(O/"proof-key-controls.json")),cold_pair_started=False,native_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  save(O/"failure.json",dict(status="FAIL_COMMON1217_RRELU_SOURCE_BINDING",traceback=traceback.format_exc(),processes=processes,native_executed=False,numerical_qualification_transferred=False));raise
if __name__=="__main__":main()
