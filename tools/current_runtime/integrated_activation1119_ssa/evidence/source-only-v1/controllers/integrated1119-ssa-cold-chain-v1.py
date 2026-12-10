#!/usr/bin/env python3
"""One1119 full source readback and independent cold pair; no native runtime or automatic retry."""
import hashlib,importlib.util,json,os,pathlib,subprocess,sys,time,traceback
BASE=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ROOT=BASE/"HeptaTorch";OWN=ROOT/"tools/current_runtime/integrated_activation1119_ssa"
OUT=BASE/"integrated-activation1119-ssa/cold-v1";SEALED=BASE/"integrated-activation1119-ssa/source-only-v1"
PARENT=BASE/"integrated-activation1119/source-only-v1/sealed/aggregate.hepta"
FIXED=pathlib.Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858")
PURE=BASE/"native-activation-oracle-v1/python-base/bin/python3.12"
SOURCE="10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71"
CONTRACT="1010913e2193a082581e4b37dabc08ba0e14af361714bf19b18df7aba0d3282a"
PROJECT="94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def save(path,obj):
 with path.open("x") as f:json.dump(obj,f,sort_keys=True,indent=2);f.write("\n")
OUT.mkdir(parents=True,exist_ok=False);logs=OUT/"coordinator-logs";logs.mkdir();processes=[]
def unchanged():
 raw=(OWN/"source-contract.json").read_bytes();need(sha(raw)==CONTRACT,"same sealed contract")
 for name,pin in json.loads(raw)["local_inputs"].items():need(sha((OWN/name).read_bytes())==pin,"same complete local input")
def stage(name,argv,timeout):
 unchanged();command=[str(x) for x in argv];started=time.monotonic();out=logs/(name+".stdout");err=logs/(name+".stderr")
 print(json.dumps(dict(stage=name,status="RUNNING",argv=command)),flush=True)
 with out.open("xb") as stdout,err.open("xb") as stderr:
  child=subprocess.run(command,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=timeout,check=False)
 row=dict(name=name,argv=command,cwd=str(ROOT),exit_code=child.returncode,seconds=time.monotonic()-started,
  stdout_EOF=True,stderr_EOF=True,stdout_bytes=out.stat().st_size,stderr_bytes=err.stat().st_size,
  stdout_sha256=sha(out.read_bytes()),stderr_sha256=sha(err.read_bytes()),timed_out=False,timeout_seconds=timeout)
 processes.append(row);save(logs/(name+".process.json"),row);print(json.dumps(row,sort_keys=True),flush=True)
 need(child.returncode==0,"actual cold stage failed");unchanged()
try:
 unchanged();need(sha((OWN/"project.py").read_bytes())==PROJECT,"whole current1119 project")
 v=os.statvfs(BASE);memory={r.split(":",1)[0]:int(r.split(":",1)[1].split()[0])*1024 for r in pathlib.Path("/proc/meminfo").read_text().splitlines()}
 resources=dict(available_disk_bytes=v.f_bavail*v.f_frsize,available_memory_bytes=memory["MemAvailable"],
  available_cpu_count=len(os.sched_getaffinity(0)),distinct_build_directory=str(OUT/"two-cold"),oracle_lock_required=False)
 need(resources["available_disk_bytes"]>=16*1024**3 and resources["available_memory_bytes"]>=8*1024**3
  and resources["available_cpu_count"]>=2,"sufficient actual independent build resources")
 save(OUT/"resource-admission.json",resources)
 model_raw=(BASE/"integrated-activation1119/preflight-v1/report.json").read_bytes()
 need(sha(model_raw)=="7d19bc1903216a5c8271e732f12f6ec6d4d9461ab8f65c321f67e4284e53474e","entire original parser/partition and actual-source model report")
 model=json.loads(model_raw)
 need(model["status"]=="PASS_COMBINED1119_ORIGINAL_PARSER_PARTITION_AND_SOURCE_MODELS_ONLY"
  and model["source_sha256"]=="a34c68c178956dab15d130ace1fae98b6465c6548ab255b6a80409e48e3d2a17" and model["functions"]==1119 and model["static_functions"]==42
  and all(row["exit_code"]==0 for row in model["processes"]),"actual complete1119 original physical/model prerequisites")
 compiler_raw=(BASE/"integrated-activation1119-ssa/preflight-draft-v4/report.json").read_bytes()
 need(sha(compiler_raw)=="d6fd7c3356d98d0fbe565325c21ef7015788e9a26b40ef7c6e856dc5de7a4dee","complete actual23 compiler prerequisite")
 compiler=json.loads(compiler_raw)
 need(compiler["status"]=="PASS_FULL_GLOBAL_SSA_AND_ALL23_COMPILER_UNITS_ONLY" and compiler["source_sha256"]==SOURCE
  and len(compiler["processes"])==23 and all(x["exit_code"]==0 and x["stderr_bytes"]==0 for x in compiler["processes"]),
  "all actual corrected23 physical units compiled")
 review_raw=(BASE/"integrated-activation1119-ssa/independent-review-v2/report.json").read_bytes()
 need(sha(review_raw)=="fcda9119095339fff1fdf77cf5ddebb02fb201bb497ff5d1c4e31e9affad6bad","whole independent alpha semantic review")
 review=json.loads(review_raw)
 need(review["source_sha256"]==SOURCE and review["all1119_function_wide_SSA_binders_unique"] and
  review["complete_parent_byte_inverse"] and review["changed_functions"]==11 and review["mappings"]==12 and
  all(x["whole_block_positional_semantics_identical"] and x["whole_body_inverse"] and
      x["all_attributes_literals_call_targets_branch_targets_and_instruction_order_identical"]
      for x in review["changed_body_reviews"]),"whole source alpha equivalence, no numerical qualification transfer")
 terminal_raw=(SEALED/"authoritative-terminal.json").read_bytes()
 need(sha(terminal_raw)=="dccab555b115e6c2f3fb8c1bd3dfb15e2ccec4533314b3f167e55ebf955db15b","unaltered authoritative source terminal")
 terminal=json.loads(terminal_raw)
 need(terminal["job_id"]=="1a261511ce4-10ced-54c7" and terminal["state"]=="succeeded" and terminal["exit_code"]==0
  and terminal["output_complete"] and terminal["output_durable"] and terminal["terminal_publication_confirmed"]
  and not terminal["timed_out"] and not terminal["cancelled"],"source stage actually succeeded with complete durable logs")
 prior_raw=(SEALED/"report.json").read_bytes()
 need(sha(prior_raw)=="33f14d6dcce7db300d47c78db44f1957ec31c14375e2d1b5d0987eba4e0c827f","entire actual corrected source prerequisite")
 prior=json.loads(prior_raw)
 local=json.loads((SEALED/"source-controls.json").read_bytes())
 need(prior["status"]=="PASS_COMPLETE_SOURCE_SEAL_AND_LOCAL_CONTROLS_ONLY" and prior["source_sha256"]==SOURCE
  and prior["source_contract_sha256"]==CONTRACT and prior["new_cold_started"] is False and
  prior["source_seal"]["whole_actual_to_original800_source_chain_verified"] and
  local["status"]=="PASS_LOCAL_SOURCE_CONTROLS_ONLY" and local["corrupted_candidates"]==61 and
  local["production_refusals"]==122 and local["actual_alpha_negative_controls"]==23,
  "complete successful actual corrected source prerequisite")
 spec=importlib.util.spec_from_file_location("actual1119_unique_cold_source",OWN/"project.py")
 p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
 exec(compile((OWN/"project.py").read_bytes(),str(OWN/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
 started=time.monotonic();watched={}
 def bind(path,pin=None):
  raw=p.read(path,pin);need(path not in watched or watched[path]==raw,"one physical full source identity")
  watched[path]=raw;return raw
 print(json.dumps(dict(stage="fresh-complete800-source-readback",status="RUNNING")),flush=True)
 candidate=p.read((SEALED/"sealed/aggregate.hepta").resolve(strict=True),SOURCE)
 original,proof=p.verify_source(candidate,bind)
 need(proof==json.loads((SEALED/"sealed/aggregate.source-proof.json").read_bytes()) and
  proof["whole_actual_to_original800_source_chain_verified"] and all(p.read(path)==raw for path,raw in watched.items()),
  "all actual source bytes and entire original800 proof freshly reproduced")
 source=dict(status="PASS_FRESH_COMPLETE_SOURCE_READBACK_ONLY",source_sha256=SOURCE,functions=1119,
  source_contract_sha256=CONTRACT,original800_sha256=p.sha(original),seconds=time.monotonic()-started,
  complete_source_files=len(watched),source_proof_sha256=prior["source_seal"]["source_proof_sha256"],
  full_source_inputs={str(path):dict(bytes=len(raw),sha256=p.sha(raw)) for path,raw in watched.items()},native_execution_performed=False)
 save(OUT/"source-readback.json",source)
 print(json.dumps({k:source[k] for k in ("status","source_sha256","functions","seconds","complete_source_files")}),flush=True)
 stage("two-cold-build-pair",[PURE,"-I","-S","-B",OWN/"build_pair.py","--parent-source",PARENT,
  "--fixed858-source",FIXED/"candidate/aggregate.hepta","--compiler",FIXED/"inputs/stack-module-compiler",
  "--linker",FIXED/"inputs/generator-session-linker","--output",OUT/"two-cold"],18000)
 pair=json.loads((OUT/"two-cold/report.json").read_bytes())
 need(pair["status"]=="PASS_TWO_COLD_BUILDS_ONLY" and pair["functions"]==1119 and pair["source_sha256"]==SOURCE,
  "complete actual1119 independent cold pair")
 controls=json.loads((OUT/"two-cold/source-controls.json").read_bytes())
 need(controls["status"]=="PASS_SOURCE_CONTROLS_ONLY" and controls["corrupted_candidates"]==457 and
  controls["production_refusals"]==914 and controls["inherited111_executions"]==1,"all457/914 source controls with one inherited execution")
 result=dict(status="PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY",functions=1119,source_sha256=SOURCE,
  source_contract_sha256=CONTRACT,project_sha256=PROJECT,native_sha256=pair["native_sha256"],
  pair_report_sha256=sha((OUT/"two-cold/report.json").read_bytes()),build_sha256=pair["build_sha256"],
  source_readback_sha256=sha((OUT/"source-readback.json").read_bytes()),
  source_controls_sha256=sha((OUT/"two-cold/source-controls.json").read_bytes()),processes=processes,
  native_runtime_executed=False,Torch_executed=False,automatic_retry=False,numerical_qualification_transferred=False,
  parent_source_models_preserved_as_original_evidence=True,alpha_equivalence_verified=True,
  numerical_model_PASS_transferred=False,full_pytorch_rewrite_complete=False)
 save(OUT/"chain.json",result);print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
 save(OUT/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes,
  automatic_retry=False,native_runtime_executed=False,numerical_qualification_transferred=False))
 raise
