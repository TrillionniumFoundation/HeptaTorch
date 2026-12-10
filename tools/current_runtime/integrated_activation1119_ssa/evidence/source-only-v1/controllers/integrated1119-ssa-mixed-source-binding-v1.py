#!/usr/bin/env python3
import hashlib,importlib.util,json,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
BASE=R/"tools/current_runtime/integrated_activation1052_mixed_ownership1119_ssa"
READER=R/"tools/current_runtime/integrated_activation1119_ssa_mixed_contract_readback"
CANDIDATE=R/"tools/current_runtime/integrated_activation1119_ssa"
O=B/"integrated-activation1119-ssa/mixed-source-binding-v1"
def sha(x):return hashlib.sha256(x).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
def save(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2);f.write("\n")
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec"),m.__dict__);return m
O.mkdir(parents=True,exist_ok=False);logs=O/"logs";logs.mkdir();processes=[];expected={}
try:
 for label,directory,pin in (
  ("base",BASE,"3c4e60f72f01936fa762b93412ec8ce794732ec79bc4dfb86de458fd62a8393b"),
  ("reader",READER,"ea485e950c06abb7bd4130f3d6400fdab9115db1f4ced44c9397f423b4ad0c47")):
  path=B/("continuation-inputs/integrated1119-ssa-mixed-"+label+"-v1.json")
  raw=path.read_bytes();need(sha(raw)==pin,"complete materialization payload")
  payload=json.loads(raw);directory.mkdir(parents=True,exist_ok=False)
  for name,row in payload["files"].items():
   data=row["text"].encode();need(len(data)==row["bytes"] and sha(data)==row["sha256"],"complete source bytes")
   if name.endswith(".py"):compile(data,str(directory/name),"exec")
   with (directory/name).open("xb") as f:f.write(data)
  expected[label]=payload["expected_source_contract_utf8"].encode()
 def stage(name,argv,timeout):
  out=logs/(name+".stdout");err=logs/(name+".stderr");start=time.monotonic()
  print(json.dumps(dict(stage=name,status="RUNNING")),flush=True)
  with out.open("xb") as stdout,err.open("xb") as stderr:
   child=subprocess.run([str(x) for x in argv],cwd=R,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=timeout,check=False)
  row=dict(name=name,argv=[str(x) for x in argv],exit_code=child.returncode,seconds=time.monotonic()-start,
   stdout_EOF=True,stderr_EOF=True,stdout_bytes=out.stat().st_size,stdout_sha256=sha(out.read_bytes()),
   stderr_bytes=err.stat().st_size,stderr_sha256=sha(err.read_bytes()),timeout_seconds=timeout,timed_out=False)
  processes.append(row);save(logs/(name+".process.json"),row);need(child.returncode==0,"actual source stage failed: "+name)
 core=[sys.executable,"-I","-S","-B"]
 stage("original1092-base-seal",[*core,BASE/"seal.py"],120)
 need((BASE/"source-contract.json").read_bytes()==expected["base"],"whole expected producer source contract")
 stage("original1092-pure-identity-seal",[*core,READER/"prepare.py","--output",O/"reader-seal"],300)
 need((READER/"source-contract.json").read_bytes()==expected["reader"],"whole expected pure reader source contract")
 stage("all57-original-source-controls",[*core,READER/"source_controls.py","--output",O/"reader-controls.json"],300)
 p=load(CANDIDATE/"project.py","actual_ssa1092_complete_source_binding");watched={}
 def bind(path,pin=None):
  raw=p.read(path,pin);need(path not in watched or watched[path]==raw,"one full source identity");watched[path]=raw;return raw
 need(sha((CANDIDATE/"project.py").read_bytes())=="94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53"
  and sha((CANDIDATE/"source-contract.json").read_bytes())=="1010913e2193a082581e4b37dabc08ba0e14af361714bf19b18df7aba0d3282a","exact final SSA framework")
 candidate=bind(B/"integrated-activation1119-ssa/source-only-v1/sealed/aggregate.hepta",
  "10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71")
 print(json.dumps(dict(stage="complete-actual-original800-source-binding",status="RUNNING")),flush=True)
 original,proof=p.verify_source(candidate,bind)
 need(proof["whole_actual_to_original800_source_chain_verified"] and all(p.read(path)==raw for path,raw in watched.items()),
 "complete exact target source inverse")
 save(O/"source-proof.json",proof)
 save(O/"source-inputs.json",{str(path):dict(bytes=len(raw),sha256=p.sha(raw)) for path,raw in watched.items()})
 result=dict(status="PASS_ORIGINAL1092_AND_PURE_SSA_IDENTITY_BINDING_ONLY",source_sha256=p.sha(candidate),functions=1119,
  producer_source_contract_sha256=sha(expected["base"]),producer_sha256=sha((BASE/"qualify.py").read_bytes()),
  reader_source_contract_sha256=sha(expected["reader"]),reader_sha256=sha((READER/"read_record.py").read_bytes()),
  original_cases_and_gate_unchanged=True,original57_controls_source_sha256=sha((READER/"source_controls.py").read_bytes()),
  source_controls_report_sha256=sha((O/"reader-controls.json").read_bytes()),
  whole_actual_to_original800_source_chain_verified=True,canonical800_sha256=p.sha(original),source_inputs=len(watched),
  complete_source_proof_sha256=sha((O/"source-proof.json").read_bytes()),processes=processes,
  native_runtime_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 save(O/"report.json",result);print(json.dumps({k:result[k] for k in ("status","source_sha256","producer_source_contract_sha256","producer_sha256","reader_source_contract_sha256","reader_sha256")},sort_keys=True),flush=True)
except BaseException:
 save(O/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes,native_runtime_executed=False));raise
