#!/usr/bin/env python3
"""Complete1119 source seal and exact actual-source controls after prior physical/model admission."""
import hashlib,importlib.util,json,pathlib,subprocess,sys,time,traceback
BASE=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d");ROOT=BASE/"HeptaTorch"
OWN=ROOT/"tools/current_runtime/integrated_activation1119"
OUT=BASE/"integrated-activation1119/source-only-v1"
PARENT=BASE/"integrated-prelu1102-abi/source-only-v1/sealed/aggregate.hepta"
MODEL=BASE/"integrated-activation1119/preflight-v1"
PAYLOAD=BASE/"continuation-inputs/integrated1119-seal-source-v1.json"
PURE=BASE/"native-activation-oracle-v1/python-base/bin/python3.12"
FIXED=pathlib.Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/candidate/aggregate.hepta")
EXPECTED="a34c68c178956dab15d130ace1fae98b6465c6548ab255b6a80409e48e3d2a17"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def save(path,obj):
 with path.open("x") as f:json.dump(obj,f,sort_keys=True,indent=2);f.write("\n")
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
OUT.mkdir(parents=True,exist_ok=False);logs=OUT/"logs";logs.mkdir();processes=[]
def stage(name,argv,timeout):
 started=time.monotonic();argv=[str(x) for x in argv];out=logs/(name+".stdout");err=logs/(name+".stderr")
 print(json.dumps(dict(stage=name,status="RUNNING")),flush=True)
 with out.open("xb") as stdout,err.open("xb") as stderr:
  child=subprocess.run(argv,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=timeout,check=False)
 row=dict(name=name,argv=argv,cwd=str(ROOT),exit_code=child.returncode,seconds=time.monotonic()-started,
  stdout_EOF=True,stderr_EOF=True,stdout_bytes=out.stat().st_size,stderr_bytes=err.stat().st_size,
  stdout_sha256=sha(out.read_bytes()),stderr_sha256=sha(err.read_bytes()),timeout_seconds=timeout,timed_out=False)
 processes.append(row);save(logs/(name+".process.json"),row);print(json.dumps(row,sort_keys=True),flush=True)
 need(child.returncode==0,"actual1119 source seal/control stage failed: "+name)
try:
 payload=PAYLOAD.read_bytes();need(sha(payload)=="20281ae2b28f1fe3c8a4afa1fb5c4a828b6a4806aed9330ed80cf596b0175dd0","complete1119 control/seal source payload")
 for name,text in json.loads(payload)["files"].items():
  compile(text,str(OWN/name),"exec",dont_inherit=True,optimize=0)
  with (OWN/name).open("xb") as f:f.write(text.encode())
 original_payload=(BASE/"continuation-inputs/integrated1119-preflight-source-v1.json").read_bytes()
 need(sha(original_payload)=="24b2dd3d40f5e46ae6ff167a994d70e02f9c72aeae893aaf0f6180e28e225600","whole original preflight source payload")
 for name,text in json.loads(original_payload)["files"].items():need((OWN/name).read_bytes()==text.encode(),"unchanged actually modeled source: "+name)
 snapshots=OUT/"source-inputs";snapshots.mkdir()
 for name in ("project.py","source_controls.py","seal.py","build_pair.py","build-driver-derivation.json","preflight.py","preflight-driver-derivation.json"):
  (snapshots/name).write_bytes((OWN/name).read_bytes())
 model_raw=(MODEL/"report.json").read_bytes();need(sha(model_raw)=="7d19bc1903216a5c8271e732f12f6ec6d4d9461ab8f65c321f67e4284e53474e","entire actual1119 physical/model admission report")
 model=json.loads(model_raw)
 need(model["status"]=="PASS_COMBINED1119_ORIGINAL_PARSER_PARTITION_AND_SOURCE_MODELS_ONLY"
  and model["source_sha256"]==EXPECTED and model["functions"]==1119 and model["static_functions"]==42
  and model["prelu_word_comparisons"]==62916 and model["prelu_phase_cases"]==360 and model["prelu_phase_word_comparisons"]==18960
  and model["prelu_backward_cases"]==126 and model["prelu_backward_words"]==1206 and model["prelu_backward_layouts"]==126
  and [row["comparisons"] for row in model["nan_model_reports"]]==[[384,20160,585,1755],[0,0,6920,20760]]
  and all(row["exit_code"]==0 for row in model["processes"]),"all actual original model gates and original parse/partition")
 p=load(OWN/"project.py","actual1119_preseal_full_composition")
 parent=p.read(PARENT,p.PARENT);candidate=p.construct(parent)
 need(p.sha(candidate)==EXPECTED and (MODEL/"aggregate.hepta").read_bytes()==candidate,"same complete actually interpreted1119 source")
 p.generic_parse(candidate);(OUT/"aggregate.hepta").write_bytes(candidate)
 controls=load(OWN/"source_controls.py","actual1119_preseal_control_generation")
 derivation=controls.verify_legacy_predicate_derivation(p)
 memberships=controls.shared_semantics(p,parent,candidate);routes=controls.incoming_routes(p,candidate)
 semantic_refusals=[]
 for name,damaged in controls.composition_variants(p,candidate)[:3]:
  try:controls.incoming_routes(p,damaged)
  except (ValueError,KeyError):semantic_refusals.append(name)
  else:raise ValueError("actual source dispatch predicate admitted damaged arguments: "+name)
 need(len(semantic_refusals)==3,"all incoming semantic false controls refused")
 variants=controls.local_variants(p,parent,candidate);need(len(variants)==285,"all285 exact actual-source mutants before expensive source seal")
 rows=[]
 for name,damaged,origin in variants:
  try:p.recover_parent(damaged)
  except (ValueError,KeyError):pass
  else:raise ValueError("early complete source inverse admitted mutation: "+name)
  rows.append(dict(name=name,sha256=p.sha(damaged),origin=origin))
 save(OUT/"preseal-mutation-layout.json",dict(status="PASS_PRESEAL_SOURCE_MUTATION_LAYOUT_ONLY",mutants=rows,
  source_sha256=EXPECTED,corrupted_candidates=285,original_predicate_derivation=derivation,
  memberships=memberships,incoming_routes=routes,incoming_semantic_refusals=semantic_refusals,native_execution_performed=False))
 print(json.dumps(dict(stage="preseal-actual-source-mutations",status="PASS",mutants=285,
  membership_cases=memberships["cases"],incoming_route_cases=routes["cases"])),flush=True)
 core=[PURE,"-I","-S","-B"]
 stage("complete-original800-source-seal",[*core,OWN/"seal.py","--parent-source",PARENT,"--output",OUT/"sealed"],1800)
 stage("all285-actual-source-controls",[*core,OWN/"source_controls.py","--parent-source",PARENT,
  "--fixed858-source",FIXED,"--local-only","--output",OUT/"source-controls.json"],1800)
 sealed=json.loads((OUT/"sealed/report.json").read_bytes());controlled=json.loads((OUT/"source-controls.json").read_bytes())
 need(sealed["status"]=="PASS_COMPLETE_SOURCE_SEAL_ONLY" and sealed["source_sha256"]==EXPECTED
  and sealed["whole_actual_to_original800_source_chain_verified"],"entire1119 successful original800 source ancestry")
 need(controlled["status"]=="PASS_LOCAL_SOURCE_CONTROLS_ONLY" and controlled["source_sha256"]==EXPECTED
  and controlled["corrupted_candidates"]==285 and controlled["production_refusals"]==570
  and controlled["inherited111_executions"]==0,"all285 actual mutants; inherited111 reserved for the unique successor cold")
 need(all((OWN/name).read_bytes()==(snapshots/name).read_bytes() for name in p.LOCAL),"every source input unchanged")
 final=dict(status="PASS_COMPLETE1119_SOURCE_ONLY",source_sha256=EXPECTED,functions=1119,
  source_contract_sha256=sealed["source_contract_sha256"],project_sha256=sealed["project_sha256"],
  source_proof_sha256=sealed["source_proof_sha256"],source_controls_sha256=sha((OUT/"source-controls.json").read_bytes()),
  complete_source_files=sealed["complete_source_files"],whole_actual_to_original800_source_chain_verified=True,
  original_parser_partition_model_report_sha256=sha(model_raw),local_corruptions=285,local_refusals=570,
  inherited111_executions=0,processes=processes,cold_build_started=False,native_execution_performed=False,
  numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(OUT/"report.json",final);print(json.dumps(final,sort_keys=True),flush=True)
except BaseException:
 save(OUT/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes));raise
