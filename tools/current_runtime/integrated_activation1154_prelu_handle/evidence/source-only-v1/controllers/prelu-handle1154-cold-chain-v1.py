#!/usr/bin/env python3
"""One repaired1154 complete source readback and independent cold pair; no native runtime or retry."""
import hashlib,importlib.util,json,os,pathlib,subprocess,sys,time,traceback
BASE=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ROOT=BASE/"HeptaTorch";OWN=ROOT/"tools/current_runtime/integrated_activation1154_prelu_handle"
OUT=BASE/"integrated-prelu-public-handle1154/cold-v1";SEALED=BASE/"integrated-prelu-public-handle1154/source-only-v1"
PARENT=BASE/"integrated-activation1154/source-only-v1/sealed/aggregate.hepta"
FIXED=pathlib.Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858")
PURE=BASE/"native-activation-oracle-v1/python-base/bin/python3.12"
SOURCE="2edc9813073ca1e4282028c7b8b06385619501fc1c028f70569be7e1989877f4"
CONTRACT="02dfa212f0ccfb0d763bf1c89fd6654724554239069a73fb2caa3a49adbdeca9"
PROJECT="8cf7397c021b15b5f259fb4eca6b94e1dbf795fb5e58bc96121c92244f1ac701"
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
 unchanged();need(sha((OWN/"project.py").read_bytes())==PROJECT,"whole current repaired1154 project")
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
 compiler_raw=(SEALED/"compiler-preflight/report.json").read_bytes()
 need(sha(compiler_raw)=="658955a4826978e48c685072ec6c9699c88913a07fd89e76a912d4deb5dd41c6","complete actual corrected1154 physical23 compiler prerequisite")
 compiler=json.loads(compiler_raw)
 need(compiler["status"]=="PASS_FIXED1154_HANDLE_GLOBAL_SSA_AND_ALL23_NATIVE_COMPILER_PREFLIGHT_ONLY" and compiler["source_sha256"]==SOURCE
  and compiler["functions"]==1154 and compiler["units"]==23 and compiler["all_block_parameters_and_instruction_definitions_unique"]
  and len(compiler["processes"])==23 and all(x["exit_code"]==0 and x["stderr_bytes"]==0 and not x["timed_out"]
      and x["stdout_EOF"] and x["stderr_EOF"] for x in compiler["processes"])
  and compiler["linker_executed"] is False and compiler["objects_reused_by_cold_build"] is False,
  "all actual repaired1154 physical units compiled, no reuse for cold")
 review_raw=(BASE/"integrated-activation1119-ssa/independent-review-v2/report.json").read_bytes()
 need(sha(review_raw)=="fcda9119095339fff1fdf77cf5ddebb02fb201bb497ff5d1c4e31e9affad6bad","whole independent alpha semantic review")
 review=json.loads(review_raw)
 need(review["source_sha256"]=="10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71" and review["all1119_function_wide_SSA_binders_unique"] and
  review["complete_parent_byte_inverse"] and review["changed_functions"]==11 and review["mappings"]==12 and
  all(x["whole_block_positional_semantics_identical"] and x["whole_body_inverse"] and
      x["all_attributes_literals_call_targets_branch_targets_and_instruction_order_identical"]
      for x in review["changed_body_reviews"]),"whole source alpha equivalence, no numerical qualification transfer")
 terminal_raw=(SEALED/"authoritative-terminal.json").read_bytes()
 need(sha(terminal_raw)=="75b112f3adcb916910aa7f23ba95f6466abebe43f36356db58756fbf6ad157d9","unaltered authoritative repaired1154 source terminal")
 terminal=json.loads(terminal_raw)
 need(terminal["job_id"]=="1a261c87dd0-10ced-582a" and terminal["state"]=="succeeded" and terminal["exit_code"]==0
  and terminal["output_complete"] and terminal["output_durable"] and terminal["terminal_publication_confirmed"]
  and not terminal["timed_out"] and not terminal["cancelled"],"source stage actually succeeded with complete durable logs")
 prior_raw=(SEALED/"report.json").read_bytes()
 need(sha(prior_raw)=="bfda0f1e5384db7412cb03166e513df10a32b956bddfa726ce9d37081c8aab43","entire actual repaired1154 source prerequisite")
 prior=json.loads(prior_raw)
 seal_raw=(SEALED/"sealed/report.json").read_bytes()
 need(sha(seal_raw)=="2d0b40a9afca0d78b3335024d5941e378ba2fc353c5c903e36c0226f75f27821","whole complete repaired1154 original800 seal report")
 seal=json.loads(seal_raw)
 local_raw=(SEALED/"source-controls.json").read_bytes()
 need(sha(local_raw)=="fb1d5229724133d20edf3c08876778736cc91a904e405db1c6dddb0da97fa346","whole actual19 rejection report")
 local=json.loads(local_raw)
 need(prior["status"]=="PASS_PRELU_HANDLE_SOURCE_ONLY" and prior["source_sha256"]==SOURCE
  and prior["contract_sha256"]==CONTRACT and prior["project_sha256"]==PROJECT and prior["functions"]==1154
  and prior["no_new_cold_build"] and not prior["native_execution_performed"] and
  [x["name"] for x in prior["processes"]]==["complete-source-seal","local-source-controls","all23-fixed-compiler-preflight"] and
  all(x["exit_code"]==0 and x["stdout_EOF"] and x["stderr_EOF"] and not x["timed_out"] for x in prior["processes"]) and
  seal["status"]=="PASS_PRELU_PUBLIC_HANDLE_SOURCE_SEAL_AND_COMPLETE_ORIGINAL800_INVERSE_ONLY" and
  seal["canonical800_source_sha256"]=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c" and
  seal["source_sha256"]==SOURCE and seal["source_contract_sha256"]==CONTRACT and seal["source_inputs"]==908 and
  local["status"]=="PASS_LOCAL_SOURCE_CONTROLS_ONLY" and local["corrupted_candidates"]==19 and
  local["production_refusals"]==38 and local["inherited111_executions"]==0 and local["all_inputs_unchanged"],
  "complete successful actual repaired1154 source, local19/38 and physical23 prerequisites")
 spec=importlib.util.spec_from_file_location("actual1154_prelu_handle_unique_cold_source",OWN/"project.py")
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
 source=dict(status="PASS_FRESH_COMPLETE_SOURCE_READBACK_ONLY",source_sha256=SOURCE,functions=1154,
  source_contract_sha256=CONTRACT,original800_sha256=p.sha(original),seconds=time.monotonic()-started,
  complete_source_files=len(watched),source_proof_sha256=seal["source_proof_sha256"],
  full_source_inputs={str(path):dict(bytes=len(raw),sha256=p.sha(raw)) for path,raw in watched.items()},native_execution_performed=False)
 save(OUT/"source-readback.json",source)
 print(json.dumps({k:source[k] for k in ("status","source_sha256","functions","seconds","complete_source_files")}),flush=True)
 stage("two-cold-build-pair",[PURE,"-I","-S","-B",OWN/"build_pair.py","--parent-source",PARENT,
  "--fixed858-source",FIXED/"candidate/aggregate.hepta","--compiler",FIXED/"inputs/stack-module-compiler",
  "--linker",FIXED/"inputs/generator-session-linker","--output",OUT/"two-cold"],18000)
 pair=json.loads((OUT/"two-cold/report.json").read_bytes())
 need(pair["status"]=="PASS_TWO_COLD_BUILDS_ONLY" and pair["functions"]==1154 and pair["source_sha256"]==SOURCE,
  "complete actual repaired1154 independent cold pair")
 controls=json.loads((OUT/"two-cold/source-controls.json").read_bytes())
 need(controls["status"]=="PASS_SOURCE_CONTROLS_ONLY" and controls["corrupted_candidates"]==628 and
  controls["production_refusals"]==1256 and controls["inherited111_executions"]==1,"all628/1256 source controls with one inherited execution")
 result=dict(status="PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY",functions=1154,source_sha256=SOURCE,
  source_contract_sha256=CONTRACT,project_sha256=PROJECT,native_sha256=pair["native_sha256"],
  pair_report_sha256=sha((OUT/"two-cold/report.json").read_bytes()),build_sha256=pair["build_sha256"],
  source_readback_sha256=sha((OUT/"source-readback.json").read_bytes()),
  source_controls_sha256=sha((OUT/"two-cold/source-controls.json").read_bytes()),processes=processes,
  native_runtime_executed=False,Torch_executed=False,automatic_retry=False,numerical_qualification_transferred=False,
  parent_source_models_preserved_as_original_evidence=True,alpha_equivalence_verified=True,
  prelu_public_handle_fix_complete_inverse_verified=True,physical23_preflight_inputs_unchanged=True,
  numerical_model_PASS_transferred=False,full_pytorch_rewrite_complete=False)
 save(OUT/"chain.json",result);print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
 save(OUT/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes,
  automatic_retry=False,native_runtime_executed=False,numerical_qualification_transferred=False))
 raise
