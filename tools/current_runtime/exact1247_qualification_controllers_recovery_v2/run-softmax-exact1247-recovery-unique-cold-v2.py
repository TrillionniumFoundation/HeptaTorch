#!/usr/bin/env python3
"""One exact1247 source readback and independent cold pair.
No native runtime, Torch execution, qualification transfer, object reuse or retry.
The source terminal and whole source report must be supplied by their actual hashes.
"""
import argparse,hashlib,importlib.util,json,os,pathlib,subprocess,sys,time,traceback
B=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ROOT=B/"HeptaTorch";D=ROOT/"tools/current_runtime/softmax_exact_f32_v2"
SEALED=B/"softmax-exact1247-source-v2/recovery-v1"
PARENT=B/"softmin-protocol-canonical-source-v1/sealed/aggregate.hepta"
OUT=B/"softmax-exact1247-recovery-unique-cold-v2"
FIXED=pathlib.Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858")
PURE=B/"native-activation-oracle-v1/python-base/bin/python3.12"
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
FUNCTIONS=1247
BLOCKS=16670
SOURCE_JOB="1a2658f0f51-10ced-9794"
FORMAL_PROJECT="0b5622b96e1f3444e5c2e0196dac11296532797bd532844b50e325ca7c558d6e"
FORMAL_CONTRACT="44726b8272aa5edeaae4c399438649240b953b3e59a14549919f3eb89f5a51b9"
SOURCE_WRAPPER=B/"continuation-inputs/run-softmax-exact1247-source-recovery-v1.py"
SOURCE_WRAPPER_SHA256="a887d384147ce852a9fa707ecba2f38459dc6dda795aca4c3607d3532a6b83d0"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER="761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"
CANONICAL800="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def save(path,obj):
 with path.open("x") as f:json.dump(obj,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def pinned(path,pin):
 raw=path.read_bytes();need(sha(raw)==pin,"entire prerequisite identity: "+str(path));return raw
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument("--expected-source-report-sha256",required=True)
 a.add_argument("--expected-source-terminal-sha256",required=True)
 a.add_argument("--expected-source-output-sha256",required=True)
 a.add_argument("--expected-source-job-id",required=True)
 a.add_argument("--expected-project-sha256",required=True)
 a.add_argument("--expected-source-contract-sha256",required=True)
 args=a.parse_args()
 PROJECT=args.expected_project_sha256
 CONTRACT=args.expected_source_contract_sha256
 need(args.expected_source_job_id==SOURCE_JOB and PROJECT==FORMAL_PROJECT and CONTRACT==FORMAL_CONTRACT,
  "one frozen actual common source task and its complete production source identities")
 need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12),
  "fixed isolated unoptimized CPython3.12")
 for pin in (args.expected_source_report_sha256,args.expected_source_terminal_sha256,args.expected_source_output_sha256,PROJECT,CONTRACT):
  need(len(pin)==64 and all(c in "0123456789abcdef" for c in pin),"explicit complete SHA256")
 OUT.mkdir(parents=True,exist_ok=False);logs=OUT/"coordinator-logs";logs.mkdir();processes=[]
 watched={}
 def capture(path,pin=None):
  path=path.resolve(strict=True);raw=path.read_bytes()
  need(pin is None or sha(raw)==pin,"whole captured file identity")
  need(path not in watched or watched[path]==raw,"one complete input identity")
  watched[path]=raw;return raw
 def unchanged():
  need(all(path.read_bytes()==raw for path,raw in watched.items()),"all complete prerequisites and source inputs unchanged")
  raw=pinned(D/"source-contract.json",CONTRACT)
  for name,pin in json.loads(raw)["local_inputs"].items():pinned(D/name,pin)
 def stage(name,argv,timeout):
  unchanged();command=[str(x) for x in argv];started=time.monotonic()
  out=logs/(name+".stdout");err=logs/(name+".stderr")
  print(json.dumps(dict(stage=name,status="RUNNING",argv=command)),flush=True)
  with out.open("xb") as stdout,err.open("xb") as stderr:
   child=subprocess.run(command,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,
    timeout=timeout,check=False)
  row=dict(name=name,argv=command,cwd=str(ROOT),exit_code=child.returncode,seconds=time.monotonic()-started,
   timeout_seconds=timeout,timed_out=False,stdout_EOF=True,stderr_EOF=True,
   stdout_bytes=out.stat().st_size,stdout_sha256=sha(out.read_bytes()),
   stderr_bytes=err.stat().st_size,stderr_sha256=sha(err.read_bytes()))
  processes.append(row);save(logs/(name+".process.json"),row);print(json.dumps(row,sort_keys=True),flush=True)
  need(child.returncode==0,"actual final cold stage failed: "+name);unchanged()
 try:
  capture(pathlib.Path(__file__))
  capture(SOURCE_WRAPPER,SOURCE_WRAPPER_SHA256)
  terminal_raw=capture(SEALED/"authoritative-terminal.json",args.expected_source_terminal_sha256)
  terminal=json.loads(terminal_raw)
  need(terminal["job_id"]==args.expected_source_job_id and terminal["state"]=="succeeded"
   and terminal["exit_code"]==0 and terminal["output_complete"] and terminal["output_durable"]
   and terminal["terminal_publication_confirmed"] and not terminal["timed_out"] and not terminal["cancelled"]
   and terminal["log_bytes"]["stderr"]["seen"]==terminal["log_bytes"]["stderr"]["stored"]==0
   and all(terminal["log_synced"].values()) and not any(terminal["log_truncated"].values())
   and all(x is None for x in terminal["log_errors"].values()),"actual unique combined source job completed")
  source_output=json.loads(capture(SEALED/"authoritative-output.json",args.expected_source_output_sha256))
  prior=json.loads(capture(SEALED/"report.json",args.expected_source_report_sha256))
  need(set(prior)=={"status","source_sha256","project_sha256","source_contract_sha256","functions","blocks",
   "compiler_units","processes","local_controls_sha256","compiler_report_sha256","seal_report_sha256",
   "source_proof_sha256","complete_source_files","whole_actual_to_original800_source_chain_verified",
   "source_input_manifest_sha256","inherited984_controls_deferred_to_single_combined_cold",
   "combined_cold_variants","combined_cold_refusals","original111_executions_in_this_source_stage",
   "original111_executions_in_combined_cold","native_runtime_executed","numerical_qualification_transferred"},
   "entire exact actual source-wrapper report schema")
  need(prior["status"]=="PASS_SOFTMAX_EXACT1247_SOURCE_CONTROLS_ALL_COMPILER_AND_COMPLETE800_ONLY"
   and prior["source_sha256"]==SOURCE and prior["project_sha256"]==PROJECT
   and prior["source_contract_sha256"]==CONTRACT and prior["functions"]==FUNCTIONS and prior["blocks"]==BLOCKS
   and type(prior["compiler_units"]) is int and prior["compiler_units"]>=3
   and type(prior["complete_source_files"]) is int and prior["complete_source_files"]>0
   and prior["inherited984_controls_deferred_to_single_combined_cold"] is True
   and prior["combined_cold_variants"]==1030 and prior["combined_cold_refusals"]==2060
   and prior["original111_executions_in_this_source_stage"]==0
   and prior["original111_executions_in_combined_cold"]==1
   and prior["whole_actual_to_original800_source_chain_verified"] is True
   and prior["native_runtime_executed"] is False and prior["numerical_qualification_transferred"] is False,
   "complete actual source prerequisite, no native or cold credit")
  expected_stages=[("local46-controls",1800),
   ("all-physical-compiler-units",3600),("whole800-source-seal",5400)]
  need([(x["stage"],x["timeout_seconds"]) for x in prior["processes"]]==expected_stages,
   "entire original source-stage order and fixed budgets")
  for row in prior["processes"]:
   need(row["exit_code"]==0 and row["stdout_EOF"] and row["stderr_EOF"] and row["stderr_bytes"]==0
    and not row["timed_out"],"actual source subprocess complete and successful")
   for stream in ("stdout","stderr"):
    raw=capture(SEALED/"logs"/(row["stage"]+"."+stream),row[stream+"_sha256"])
    need(len(raw)==row[stream+"_bytes"],"complete original source log bytes")
  report_pins={"local-controls/report.json":prior["local_controls_sha256"],
   "compiler-preflight/report.json":prior["compiler_report_sha256"],
   "sealed/report.json":prior["seal_report_sha256"]}
  reports={name:json.loads(capture(SEALED/name,pin)) for name,pin in report_pins.items()}
  source_seal=reports["sealed/report.json"]
  need(source_seal["complete_proof_sha256"]==prior["source_proof_sha256"]
   and source_seal["source_input_files"]==prior["complete_source_files"]
   and source_seal["source_input_manifest_sha256"]==prior["source_input_manifest_sha256"],
   "same complete source proof and physical census")
  report_pins["sealed/aggregate.source-proof.json"]=source_seal["complete_proof_sha256"]
  report_pins["sealed/source-input-manifest.json"]=source_seal["source_input_manifest_sha256"]
  for name in ("sealed/aggregate.source-proof.json","sealed/source-input-manifest.json"):
   reports[name]=json.loads(capture(SEALED/name,report_pins[name]))
  local=reports["local-controls/report.json"]
  need(local["status"]=="PASS_LOCAL_COMPLETE_SOURCE_REFUSALS_ONLY" and local["source_sha256"]==SOURCE
   and local["functions"]==FUNCTIONS and local["corrupted_candidates"]==46 and local["production_refusals"]==92
   and len(local["controls"])==46 and len({x["name"] for x in local["controls"]})==46
   and len({x["source_sha256"] for x in local["controls"]})==46
   and all(len(x["production_refusals"])==2
    and {r["entry"] for r in x["production_refusals"]}=={"recover_parent","verify_parent"}
    and all(r["error_type"] in ("ValueError","AssertionError") and r["message"] for r in x["production_refusals"])
    for x in local["controls"])
   and local["complete_source_inverse_positive"] is True
   and local["original_parser_and_global_SSA_positive"] is True
   and local["actual_model_receipt_refusals"]==32 and len(local["receipt_controls"])==32
   and {x["index"] for x in local["receipt_controls"]}==set(range(32))
   and len({(x["object"],tuple(x["path"]),x["index"]) for x in local["receipt_controls"]})==32
   and all(x["error_type"] in ("ValueError","AssertionError","KeyError") and x["message"] for x in local["receipt_controls"])
   and local["all_four_same_source_model_receipts_verified"] is True
   and local["native_executed"] is False and local["compiler_executed"] is False
   and local["reference_or_model_rewritten"] is False,
   "all actual46/92 complete source refusals and32 separate model receipt refusals")
  compiler=reports["compiler-preflight/report.json"]
  need(compiler["status"]=="PASS_SOFTMAX_EXACT1247_GLOBAL_SSA_AND_ALL_DECLARED_NATIVE_COMPILER_UNITS_ONLY"
   and compiler["source_sha256"]==SOURCE and compiler["functions"]==FUNCTIONS and compiler["blocks"]==BLOCKS
   and compiler["units"]==prior["compiler_units"] and compiler["compiler_sha256"]==COMPILER
   and compiler["original_parser_partition_report"]["units"]==compiler["units"]
   and compiler["original_parser_partition_report"]["functions"]==FUNCTIONS
   and compiler["original_parser_partition_report"]["source_sha256"]==SOURCE
   and compiler["all_block_parameters_and_instruction_definitions_unique"]
   and len(compiler["processes"])==compiler["units"]
   and all(x["exit_code"]==0 and x["stderr_bytes"]==0 and x["stdout_EOF"] and x["stderr_EOF"]
    and not x["timed_out"] and x["timeout_seconds"]==120 for x in compiler["processes"])
   and compiler["linker_executed"] is False and compiler["native_runtime_executed"] is False
   and compiler["objects_reused_by_cold_build"] is False,
   "all actual declared frozen-compiler units; cold must create new independent objects")
  for row in compiler["processes"]:
   name=row["name"]
   need(isinstance(name,str) and pathlib.PurePosixPath(name).name==name,"one complete compiler unit filename")
   for suffix,size_key,pin_key in ((".hepta","input_bytes","input_sha256"),(".o","stdout_bytes","stdout_sha256"),(".stderr","stderr_bytes","stderr_sha256")):
    need(len(capture(SEALED/"compiler-preflight/objects"/(name+suffix),row[pin_key]))==row[size_key],
     "complete actual source-stage compiler unit stream")
   need(json.loads(capture(SEALED/"compiler-preflight/objects"/(name+".process.json")))==row,
    "actual complete compiler-unit process record")
  seal=reports["sealed/report.json"]
  need(seal["status"]=="PASS_COMPLETE_SOFTMAX_EXACT_F32_SOURCE_TO_ORIGINAL800_ONLY"
   and seal["source_sha256"]==SOURCE and seal["source_contract_sha256"]==CONTRACT
   and seal["project_sha256"]==PROJECT and seal["functions"]==FUNCTIONS
   and seal["canonical800_source_sha256"]==CANONICAL800
   and seal["native_executed"] is False and seal["compiler_executed"] is False
   and seal["numerical_qualification_transferred"] is False,
   "actual complete exact1247 source seal and original800 inverse")
  proof=reports["sealed/aggregate.source-proof.json"]
  need(proof["source_sha256"]==SOURCE and proof["functions"]==FUNCTIONS and proof["blocks"]==BLOCKS
   and proof["whole_actual_to_original800_source_chain_verified"] is True
   and proof["canonical800_source_sha256"]==CANONICAL800 and proof["complete_parent_byte_inverse"] is True
   and proof["complete_intermediate_normalization_inverse"] is True and proof["numerical_bodies_changed"] is True
   and proof["native_execution_performed"] is False,
   "complete changed-math proof; no unchanged-kernel or native equivalence claim")
  need(report_pins["sealed/aggregate.source-proof.json"]==seal["complete_proof_sha256"]
   and report_pins["sealed/source-input-manifest.json"]==seal["source_input_manifest_sha256"]
   and len(reports["sealed/source-input-manifest.json"])==seal["source_input_files"],
   "whole source proof and complete physical source census")
  contract_raw=capture(D/"source-contract.json",CONTRACT);contract=json.loads(contract_raw)
  need(contract["schema"]=="heptatorch.softmax-exact-f32.source-contract.v2"
   and contract["source_sha256"]==contract["candidate_source_sha256"]==SOURCE
   and contract["functions"]==contract["candidate_functions"]==FUNCTIONS
   and len(contract["changed_functions"])==len(set(contract["changed_functions"]))==4
   and len(contract["added_functions"])==len(set(contract["added_functions"]))==14
   and contract["unchanged_parent_functions"]==1229
   and contract["complete_parent_byte_inverse"] is True
   and contract["complete_intermediate_normalization_inverse"] is True
   and contract["global_shared_add_sub_mul_div_exp_helpers_unchanged"] is True
   and contract["numerical_bodies_changed"] is True
   and contract["all_original_references_and_strict_bit_comparisons_unchanged"] is True
   and contract["last_axis_test"]=="normalized_axis + 1 == effective_rank; never inner_size == 1"
   and contract["log_softmax_mathematical_operation21_original_path_preserved"] is True
   and contract["model_denominators"]==dict(actual_wrong_axis_negative_controls=1,additional_axis_cases=36,
    alias_cases=40,dimension_refusals=136,five_geometry_frames=205,forward_cases=1576,forward_successes=1440,lifecycle_cases=110)
   and contract["source_control_counts"]==dict(ancestor861=861,common65=65,exact_math46=46,
    math_actual_terminal_refusals=32,original111_executions=1,protocol58=58,total_production_refusals=2060,total_variants=1030)
   and contract["original_compiler_unit_seconds"]==120 and contract["original_each_cold_seconds"]==1800
   and contract["original_projection_seconds"]==1800 and contract["original_source_controls_seconds"]==7200
   and contract["native_execution_performed"] is False and contract["native_qualification_transferred"] is False,
   "entire frozen exact-math contract and original budgets; actual1030/2060 receipts are checked below")
  for name,pin in contract["local_inputs"].items():capture(D/name,pin)
  capture(D/"project.py",PROJECT)
  capture(FIXED/"inputs/stack-module-compiler",COMPILER)
  capture(FIXED/"inputs/generator-session-linker",LINKER)
  for original_path,row in reports["sealed/source-input-manifest.json"].items():
   need(len(capture(pathlib.Path(original_path),row["sha256"]))==row["bytes"]
    and pathlib.Path(original_path).stat().st_mode&511==row["mode"],"all sealed source bytes and modes physically unchanged")
  fs=os.statvfs(B);memory={line.split(":",1)[0]:int(line.split(":",1)[1].split()[0])*1024
   for line in pathlib.Path("/proc/meminfo").read_text().splitlines()}
  resources=dict(available_disk_bytes=fs.f_bavail*fs.f_frsize,available_memory_bytes=memory["MemAvailable"],
   available_cpu_count=len(os.sched_getaffinity(0)),distinct_build_directory=str(OUT/"two-cold"),oracle_lock_required=False)
  save(OUT/"resource-admission.json",resources)
  need(resources["available_disk_bytes"]>=16*1024**3 and resources["available_memory_bytes"]>=8*1024**3
   and resources["available_cpu_count"]>=2,"same explicit independent cold resource thresholds")
  spec=importlib.util.spec_from_file_location("softmax_exact1247_unique_cold_source",D/"project.py")
  p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
  exec(compile(capture(D/"project.py",PROJECT),str(D/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
  p.validate_terminal(terminal,source_output,SOURCE_JOB)
  need(terminal["automatic_retry"] is False,"original unique source task has no automatic retry")
  source_watched={}
  def bind(path,pin=None):
   raw=p.read(path,pin)
   need(path not in source_watched or source_watched[path]==raw,"one complete actual source identity")
   source_watched[path]=raw;return raw
  started=time.monotonic();candidate=p.read((SEALED/"sealed/aggregate.hepta").resolve(strict=True),SOURCE)
  print(json.dumps(dict(stage="fresh-complete800-source-readback",status="RUNNING")),flush=True)
  bind(PARENT.resolve(strict=True),p.PARENT)
  original,proof=p.verify_source(candidate,bind)
  need(sha(original)==CANONICAL800 and proof==reports["sealed/aggregate.source-proof.json"]
   and proof["whole_actual_to_original800_source_chain_verified"]
   and proof["complete_parent_byte_inverse"] and len(source_watched)==seal["source_input_files"]
   and all(p.read(path)==raw for path,raw in source_watched.items()),
   "entire fresh source input and original800 proof reproduction")
  fresh_manifest={str(path):dict(bytes=len(raw),sha256=sha(raw),mode=path.stat().st_mode&511,
   snapshot="source-inputs/"+sha(raw)+".bin") for path,raw in source_watched.items()}
  need(fresh_manifest==reports["sealed/source-input-manifest.json"],"every exact source path, mode, full byte identity and census reproduced")
  for path,raw in source_watched.items():
   need(path not in watched or watched[path]==raw,"same source and prerequisite bytes");watched[path]=raw
  readback=dict(status="PASS_FRESH_COMPLETE_SOURCE_READBACK_ONLY",source_sha256=SOURCE,functions=FUNCTIONS,
   source_contract_sha256=CONTRACT,original800_sha256=sha(original),seconds=time.monotonic()-started,
   complete_source_files=len(source_watched),source_proof_sha256=seal["complete_proof_sha256"],
   full_source_inputs={str(path):dict(bytes=len(raw),sha256=sha(raw)) for path,raw in source_watched.items()},
   native_execution_performed=False)
  save(OUT/"source-readback.json",readback)
  print(json.dumps({k:readback[k] for k in ("status","source_sha256","functions","seconds","complete_source_files")}),flush=True)
  stage("two-cold-build-pair",[PURE,"-I","-S","-B",D/"build_pair.py","--parent-source",PARENT,
   "--fixed858-source",FIXED/"candidate/aggregate.hepta","--compiler",FIXED/"inputs/stack-module-compiler",
   "--linker",FIXED/"inputs/generator-session-linker","--output",OUT/"two-cold"],18000)
  pair=json.loads((OUT/"two-cold/report.json").read_bytes())
  controls=json.loads((OUT/"two-cold/source-controls.json").read_bytes())
  need(pair["status"]=="PASS_TWO_COLD_BUILDS_ONLY" and pair["functions"]==FUNCTIONS and pair["units"]==compiler["units"]
   and pair["source_sha256"]==SOURCE and pair["objects_reused"] is False
   and pair["native_runtime_executed"] is False and pair["Torch_executed"] is False
   and pair["numerical_qualification_transferred"] is False,"actual new independent pair; no native credit")
  need([(x["name"],x["timeout_seconds"]) for x in pair["processes"]]==[
   ("frozen-parser-and-partition",600),("source-controls",7200),("complete-source-projection",1800),
   ("cold-build-1",1800),("cold-build-2",1800)] and all(x["exit_code"]==0 and not x["timed_out"]
   and x["stdout_EOF"] is True and x["stderr_EOF"] is True for x in pair["processes"]),
   "complete original five-stage cold order, actual success and unchanged per-stage budgets")
  need(pair["source_controls_sha256"]==sha((OUT/"two-cold/source-controls.json").read_bytes())
   and pair["schema"]=="heptatorch.softmax-exact1247.two-cold.v2"
   and pair["original_generic_reader_modified"] is False
   and all(x["complete_bytes_equal"] is True and x["independent_file_identity"] is True
    for x in pair["full_byte_comparisons"])
   and len(pair["full_byte_comparisons"])==2+2*compiler["units"],
   "complete independent pair files and exact source-control report binding")
  need(controls["status"]=="PASS_SOURCE_CONTROLS_ONLY" and controls["source_sha256"]==SOURCE
   and controls["functions"]==FUNCTIONS and controls["corrupted_candidates"]==1030
   and controls["production_refusals"]==2060 and controls["inherited111_executions"]==1
   and controls["all_inputs_unchanged"] is True and controls["actual_math_model_receipt_refusals"]==32
   and controls["local_controls"]["corrupted_candidates"]==46
   and controls["local_controls"]["production_refusals"]==92
   and controls["local_controls"]==local
   and controls["protocol_controls"]["corrupted_candidates"]==58
   and controls["protocol_controls"]["production_refusals"]==116
   and controls["inherited_controls"]["corrupted_candidates"]==926
   and controls["inherited_controls"]["production_refusals"]==1852
   and controls["inherited_controls"]["inherited111_executions"]==1
   and controls["inherited_controls"]["local_controls"]["corrupted_candidates"]==65
   and controls["inherited_controls"]["local_controls"]["production_refusals"]==130
   and controls["inherited_controls"]["local_controls"]["actual_terminal_refusals"]==32
   and controls["inherited_controls"]["local_controls"]["actual_common_model_receipts_bound"]==4
   and controls["inherited_controls"]["inherited_controls"]["corrupted_candidates"]==861
   and controls["inherited_controls"]["inherited_controls"]["production_refusals"]==1722
   and controls["inherited_controls"]["inherited_controls"]["inherited111_executions"]==1
   and controls["native_runtime_executed"] is False and controls["numerical_qualification_transferred"] is False,
   "all1030/2060 actual source refusals,32 separate math receipt refusals and one original111 execution")
  unchanged()
  result=dict(status="PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY",functions=FUNCTIONS,
   source_sha256=SOURCE,project_sha256=PROJECT,source_contract_sha256=CONTRACT,
   native_sha256=pair["native_sha256"],pair_report_sha256=sha((OUT/"two-cold/report.json").read_bytes()),
   build_sha256=pair["build_sha256"],source_readback_sha256=sha((OUT/"source-readback.json").read_bytes()),
   source_controls_sha256=sha((OUT/"two-cold/source-controls.json").read_bytes()),
   source_prerequisite_report_sha256=args.expected_source_report_sha256,
   source_prerequisite_terminal_sha256=args.expected_source_terminal_sha256,
   source_prerequisite_output_sha256=args.expected_source_output_sha256,
   source_prerequisite_wrapper_sha256=SOURCE_WRAPPER_SHA256,source_prerequisite_job_id=SOURCE_JOB,
   complete_strict1233_parent_and_intermediate_normalization_inverses_verified=True,
   complete_original800_inverse_verified=True,numerical_bodies_changed=True,
   global_shared_add_sub_mul_div_exp_helpers_unchanged=True,
   all_four_same_source_exact_math_models_bound=True,
   all1030_source_controls_executed=True,actual_math_receipt_refusals=32,inherited111_executions=1,
   processes=processes,automatic_retry=False,native_runtime_executed=False,Torch_executed=False,
   numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(OUT/"chain.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  save(OUT/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes,
   automatic_retry=False,native_runtime_executed=False,numerical_qualification_transferred=False))
  raise
if __name__=="__main__":main()
