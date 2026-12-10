#!/usr/bin/env python3
"""One source-only1102 preflight, full800 seal and complete combined local controls. No cold compiler."""
import hashlib,importlib.util,json,pathlib,subprocess,sys,time,traceback
BASE=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ROOT=BASE/"HeptaTorch";OWN=ROOT/"tools/current_runtime/integrated_activation1102"
OUT=BASE/"integrated-activation1102/source-only-v1"
PARENT=BASE/"integrated-activation1083/attempt-v1/sealed-v1/aggregate.hepta"
FIXED=pathlib.Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/candidate/aggregate.hepta")
PURE=BASE/"native-activation-oracle-v1/python-base/bin/python3.12"
PINS={"project.py":"02c6cd9849bf0f7c610c120b01e5522045ec0f6f818b4c25b3711720b0fb24a6",
"source_controls.py":"89df37974a892fde11c455aa734238ae5ec5479abbb216538393e26d9dc4823c",
"seal.py":"6d20a52e0804fb4a6f6a8fe26fa2a3cc6b361a68485a2e1f828dd66784a38f04",
"build_pair.py":"4463c37fc37a62310f960254d4295d1c02210de20d405e961ea29d51a7ab6498",
"build-driver-derivation.json":"ef14b47240359598835ce57d3a92f48e996012adc969ff0df80a5bd9abd7c013"}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def save(path,obj):
 with path.open("x") as f:json.dump(obj,f,sort_keys=True,indent=2);f.write("\n")
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
OUT.mkdir(parents=True,exist_ok=False);logs=OUT/"logs";logs.mkdir();snap=OUT/"original-source-files";snap.mkdir()
def unchanged():need(all(sha((OWN/name).read_bytes())==pin for name,pin in PINS.items()),"all original source-stage inputs unchanged")
processes=[]
def stage(name,argv,timeout):
 unchanged();print(json.dumps(dict(stage=name,status="RUNNING")),flush=True);start=time.monotonic()
 command=[str(x) for x in argv];stdout=logs/(name+".stdout");stderr=logs/(name+".stderr")
 with stdout.open("xb") as out,stderr.open("xb") as err:
  child=subprocess.run(command,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=timeout,check=False)
 row=dict(name=name,argv=command,cwd=str(ROOT),exit_code=child.returncode,seconds=time.monotonic()-start,
  stdout_EOF=True,stderr_EOF=True,stdout_bytes=stdout.stat().st_size,stderr_bytes=stderr.stat().st_size,
  stdout_sha256=sha(stdout.read_bytes()),stderr_sha256=sha(stderr.read_bytes()),timeout_seconds=timeout,timed_out=False)
 processes.append(row);save(logs/(name+".process.json"),row);print(json.dumps(row,sort_keys=True),flush=True)
 need(child.returncode==0,"actual source stage failed: "+name);unchanged()
try:
 unchanged()
 for name in PINS:(snap/name).write_bytes((OWN/name).read_bytes())
 p=load(OWN/"project.py","actual1102_preflight_project");c=load(OWN/"source_controls.py","actual1102_preflight_controls")
 parent=p.read(PARENT,p.PARENT);candidate=p.construct(parent)
 (OUT/"preflight-aggregate.hepta").write_bytes(candidate)
 common,_=p.standalone(parent)
 prelu=p.prelu_component();abi=c.load(prelu.HERE/"check_source_abi.py","actual1102_preflight_abi").observe(p,candidate)
 membership=c.shared_semantics(p,parent,candidate)
 variants=[]
 for name,damaged,origin in c.local_variants(p,parent,candidate):
  try:p.recover_parent(damaged)
  except (ValueError,KeyError):pass
  else:raise AssertionError("preflight inverse accepted: "+name)
  variants.append(dict(name=name,sha256=p.sha(damaged),origin=origin,inverse_rejected=True))
 need(len(variants)==197,"all197 exact combined mutations")
 save(OUT/"preflight.json",dict(status="PASS_COMPOSITION_SOURCE_PREFLIGHT_ONLY",source_sha256=p.sha(candidate),
  functions=len(p.bodies(candidate)),mutants=197,inverse_refusals=197,complete_parent_inverse=p.strip_layer(candidate)==parent,
  static_interfaces=abi,shared_membership=membership,controls=variants,native_execution_performed=False))
 print(json.dumps(dict(stage="preflight",status="PASS_SOURCE_ONLY",source_sha256=p.sha(candidate),functions=1102,
  mutants=197,membership_cases=2106)),flush=True)
 core=[PURE,"-I","-S","-B"]
 stage("complete800-source-seal",[*core,OWN/"seal.py","--parent-source",PARENT,
  "--output-source",OUT/"sealed/aggregate.hepta"],1800)
 stage("combined197-source-controls",[*core,OWN/"source_controls.py","--parent-source",PARENT,
  "--fixed858-source",FIXED,"--local-only","--output",OUT/"source-controls.json"],3600)
 report=json.loads((OUT/"source-controls.json").read_bytes())
 need(report["status"]=="PASS_LOCAL_SOURCE_CONTROLS_ONLY" and report["corrupted_candidates"]==197
  and report["production_refusals"]==394 and report["inherited111_executions"]==0,"complete197/394 with no duplicate ancestral run")
 proof=json.loads((OUT/"sealed/aggregate.source-proof.json").read_bytes())
 need(proof["whole_actual_to_original800_source_chain_verified"] and proof["functions"]==1102
  and (OUT/"sealed/aggregate.hepta").read_bytes()==candidate,"complete same candidate full800 chain")
 result=dict(status="PASS_COMPLETE1102_SOURCE_ONLY",source_sha256=p.sha(candidate),functions=1102,
  project_sha256=sha((OWN/"project.py").read_bytes()),source_contract_sha256=sha((OWN/"source-contract.json").read_bytes()),
  source_proof_sha256=sha((OUT/"sealed/aggregate.source-proof.json").read_bytes()),
  source_controls_sha256=sha((OUT/"source-controls.json").read_bytes()),local_corruptions=197,local_refusals=394,
  inherited111_required_once_before_any_future_cold=True,processes=processes,cold_build_started=False,
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(OUT/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
 save(OUT/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes,
  cold_build_started=False,native_execution_performed=False,numerical_qualification_transferred=False))
 raise
