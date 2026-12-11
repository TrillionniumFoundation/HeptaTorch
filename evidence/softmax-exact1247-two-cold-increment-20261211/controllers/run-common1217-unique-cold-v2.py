#!/usr/bin/env python3
"""One common1217 source readback and independent cold pair.
No native runtime, Torch execution, qualification transfer, object reuse or retry.
The source terminal and whole source report must be supplied by their actual hashes.
"""
import argparse,hashlib,importlib.util,json,os,pathlib,subprocess,sys,time,traceback
B=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ROOT=B/"HeptaTorch";D=ROOT/"tools/current_runtime/integrated_activation1217_common"
SEALED=B/"common1217-source-v1/formal-v1"
PARENT=B/"view-saved1177-source-v1/source-only-v1/sealed/aggregate.hepta"
OUT=B/"integrated-activation1217-common/cold-v1"
FIXED=pathlib.Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858")
PURE=B/"native-activation-oracle-v1/python-base/bin/python3.12"
SOURCE="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
FUNCTIONS=1217
BLOCKS=16447
SOURCE_JOB="1a26479f99e-10ced-851c"
FORMAL_PROJECT="9826d22e29e3781afbf7c235df5359de7b196c5d62f70fd509f0205da8604e3a"
FORMAL_CONTRACT="af2e7ec680d2c60e7c89665e484d422b41ce7943cb48b6b45f263f61e033bae4"
SOURCE_WRAPPER=B/"continuation-inputs/run-common1217-source-v1.py"
SOURCE_WRAPPER_SHA256="f671828bd2ce3e9ff451b93cc9ef4b1f34874056058ad638c9aab608acdcd72b"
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
 for pin in (args.expected_source_report_sha256,args.expected_source_terminal_sha256,PROJECT,CONTRACT):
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
  prior=json.loads(capture(SEALED/"report.json",args.expected_source_report_sha256))
  need(set(prior)=={"status","source_sha256","project_sha256","source_contract_sha256","functions","blocks",
   "compiler_units","processes","local_controls_sha256","compiler_report_sha256","seal_report_sha256",
   "source_proof_sha256","complete_source_files","whole_actual_to_original800_source_chain_verified",
   "inherited861_controls_deferred_to_single_combined_cold","native_runtime_executed","numerical_qualification_transferred"},
   "entire exact actual source-wrapper report schema")
  need(prior["status"]=="PASS_COMMON1217_SOURCE_CONTROLS_ALL_COMPILER_AND_COMPLETE800_ONLY"
   and prior["source_sha256"]==SOURCE and prior["project_sha256"]==PROJECT
   and prior["source_contract_sha256"]==CONTRACT and prior["functions"]==FUNCTIONS and prior["blocks"]==BLOCKS
   and type(prior["compiler_units"]) is int and prior["compiler_units"]>=3
   and type(prior["complete_source_files"]) is int and prior["complete_source_files"]>0
   and prior["inherited861_controls_deferred_to_single_combined_cold"] is True
   and prior["whole_actual_to_original800_source_chain_verified"] is True
   and prior["native_runtime_executed"] is False and prior["numerical_qualification_transferred"] is False,
   "complete actual source prerequisite, no native or cold credit")
  expected_stages=[("local65-controls",1800),
   ("all-physical-compiler-units",3600),("whole800-source-seal",5400)]
  need([(x["stage"],x["timeout_seconds"]) for x in prior["processes"]]==expected_stages,
   "entire original source-stage order and fixed budgets")
  for row in prior["processes"]:
   need(row["exit_code"]==0 and row["stdout_EOF"] and row["stderr_EOF"] and row["stderr_bytes"]==0
    and not row["timed_out"],"actual source subprocess complete and successful")
   for stream in ("stdout","stderr"):
    raw=capture(SEALED/"logs"/(row["stage"]+"."+stream),row[stream+"_sha256"])
    need(len(raw)==row[stream+"_bytes"],"complete original source log bytes")
  report_pins={"local-controls.json":prior["local_controls_sha256"],
   "compiler-preflight/report.json":prior["compiler_report_sha256"],
   "sealed/report.json":prior["seal_report_sha256"]}
  reports={name:json.loads(capture(SEALED/name,pin)) for name,pin in report_pins.items()}
  source_seal=reports["sealed/report.json"]
  need(source_seal["source_proof_sha256"]==prior["source_proof_sha256"]
   and source_seal["complete_source_files"]==prior["complete_source_files"],"same complete source proof and physical census")
  report_pins["sealed/aggregate.source-proof.json"]=source_seal["source_proof_sha256"]
  report_pins["sealed/source-inputs.json"]=source_seal["source_inputs_sha256"]
  for name in ("sealed/aggregate.source-proof.json","sealed/source-inputs.json"):
   reports[name]=json.loads(capture(SEALED/name,report_pins[name]))

  local=reports["local-controls.json"];lc=local["local_controls"]
  need(local["status"]=="PASS_LOCAL_SOURCE_CONTROLS_ONLY" and local["source_sha256"]==SOURCE
   and local["functions"]==FUNCTIONS and local["corrupted_candidates"]==65 and local["production_refusals"]==130
   and local["inherited111_executions"]==0 and local["inherited_controls"] is None
   and local["inherited_process"] is None and local["all_inputs_unchanged"]
   and lc["status"]=="PASS_LOCAL_SOURCE_CONTROLS_ONLY" and lc["source_sha256"]==SOURCE
   and lc["functions"]==FUNCTIONS and lc["corrupted_candidates"]==65 and lc["production_refusals"]==130
   and lc["original_parser_refusals"]==3 and len(lc["rows"])==65
   and len({row["source_sha256"] for row in lc["rows"]})==65
   and {role:sum(row["role"]==role for row in lc["rows"]) for role in
    ("original-function","added-function","shared-hook","complete-alias","duplicate-binding")}
    =={"original-function":13,"added-function":40,"shared-hook":6,"complete-alias":3,"duplicate-binding":3}
   and all(row["inverse_refusal"] is not None and row["projection_refusal"] is not None
    and (row["role"]!="duplicate-binding" or row["original_parser_refusal"] is not None) for row in lc["rows"])
   and lc["actual_common_model_receipts_bound"]==4 and lc["models_reexecuted"] is False
   and lc["actual_terminal_refusals"]==32
   and lc["authority_controls"]["status"]=="PASS_MODEL_AUTHORITY_TERMINAL_CONTROLS_ONLY"
   and len(lc["authority_controls"]["rows"])==32
   and all(row["refusal"] is not None for row in lc["authority_controls"]["rows"])
   and {(row["model"],row["field"]) for row in lc["authority_controls"]["rows"]}
    =={(model,field) for model in ("rrelu","incoming-cache","preserve-marker","softmin-saved-alias")
     for field in ("state","exit_code","output_complete","output_durable","timed_out","cancelled","job_id","terminal_publication_confirmed")}
   and lc["authority_controls"]["native_executed"] is False
   and lc["native_runtime_executed"] is False and lc["numerical_qualification_transferred"] is False,
   "all actual65/130 source refusals and four complete actual interaction-model prerequisites")
  compiler=reports["compiler-preflight/report.json"]
  need(compiler["status"]=="PASS_FIXED1217_COMMON_GLOBAL_SSA_AND_ALL_DECLARED_NATIVE_COMPILER_UNITS_ONLY"
   and compiler["source_sha256"]==SOURCE and compiler["functions"]==FUNCTIONS and compiler["blocks"]==BLOCKS
   and compiler["units"]==prior["compiler_units"] and compiler["compiler_sha256"]==COMPILER
   and compiler["original_parser_partition_report"]["units"]==compiler["units"]
   and compiler["original_parser_partition_report"]["functions"]==FUNCTIONS
   and compiler["original_parser_partition_report"]["source_sha256"]==SOURCE
   and compiler["all_block_parameters_and_instruction_definitions_unique"]
   and len(compiler["processes"])==compiler["units"]
   and all(x["exit_code"]==0 and x["stderr_bytes"]==0 and x["stdout_EOF"] and x["stderr_EOF"]
    and not x["timed_out"] for x in compiler["processes"])
   and compiler["linker_executed"] is False and compiler["native_runtime_executed"] is False
   and compiler["objects_reused_by_cold_build"] is False,
   "all actual declared frozen-compiler units; cold must create new independent objects")
  seal=reports["sealed/report.json"]
  need(seal["status"]=="PASS_COMPLETE1217_COMMON_SOURCE_SEAL_ONLY"
   and seal["source_sha256"]==SOURCE and seal["source_contract_sha256"]==CONTRACT
   and seal["project_sha256"]==PROJECT and seal["functions"]==FUNCTIONS and seal["blocks"]==BLOCKS
   and seal["canonical800_sha256"]==CANONICAL800 and seal["whole_actual_to_original800_source_chain_verified"]
   and seal["complete_final1177_byte_inverse"] and seal["all_declared_component_sources_restored_exactly"]
   and seal["all1217_function_ssa_unique"] and seal["added_functions"]==40
   and seal["changed_parent_functions"]==13 and seal["additional_alpha_renames"]==0,
   "actual complete six-layer common source seal and original800 inverse")
  need(report_pins["sealed/aggregate.source-proof.json"]==seal["source_proof_sha256"]
   and report_pins["sealed/source-inputs.json"]==seal["source_inputs_sha256"]
   and len(reports["sealed/source-inputs.json"])==seal["complete_source_files"],
   "whole source proof and complete physical source census")
  contract_raw=capture(D/"source-contract.json",CONTRACT);contract=json.loads(contract_raw)
  need(contract["schema"]=="heptatorch.common1217.source-contract.v1"
   and contract["source_sha256"]==contract["candidate_source_sha256"]==SOURCE
   and contract["functions"]==contract["candidate_functions"]==FUNCTIONS
   and len(contract["changed_functions"])==13 and len(set(contract["changed_functions"]))==13
   and len(contract["added_functions"])==40 and len(set(contract["added_functions"]))==40
   and contract["unchanged_original_functions"]==1164
   and contract["complete_layer_byte_inverses"] and contract["all_independent_component_production_constructors_checked"]
   and contract["all_native_kernel_suffixes_unchanged"] and contract["original_parser_parameter_limit"]==16
   and contract["shared_hooks_explicit_union_of_graph82_and_graph83"]
   and contract["native_execution_performed"] is False and contract["native_qualification_transferred"] is False,
   "entire formal common source contract; actual926/1852 control receipts are checked below")
  for name,pin in contract["local_inputs"].items():capture(D/name,pin)
  capture(D/"project.py",PROJECT)
  capture(FIXED/"inputs/stack-module-compiler",COMPILER)
  capture(FIXED/"inputs/generator-session-linker",LINKER)
  for original_path,row in reports["sealed/source-inputs.json"].items():
   need(len(capture(pathlib.Path(original_path),row["sha256"]))==row["bytes"],"all sealed source bytes physically unchanged")
  fs=os.statvfs(B);memory={line.split(":",1)[0]:int(line.split(":",1)[1].split()[0])*1024
   for line in pathlib.Path("/proc/meminfo").read_text().splitlines()}
  resources=dict(available_disk_bytes=fs.f_bavail*fs.f_frsize,available_memory_bytes=memory["MemAvailable"],
   available_cpu_count=len(os.sched_getaffinity(0)),distinct_build_directory=str(OUT/"two-cold"),oracle_lock_required=False)
  save(OUT/"resource-admission.json",resources)
  need(resources["available_disk_bytes"]>=16*1024**3 and resources["available_memory_bytes"]>=8*1024**3
   and resources["available_cpu_count"]>=2,"same explicit independent cold resource thresholds")
  spec=importlib.util.spec_from_file_location("common1217_unique_cold_source",D/"project.py")
  p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
  exec(compile(capture(D/"project.py",PROJECT),str(D/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
  source_watched={}
  def bind(path,pin=None):
   raw=p.read(path,pin)
   need(path not in source_watched or source_watched[path]==raw,"one complete actual source identity")
   source_watched[path]=raw;return raw
  started=time.monotonic();candidate=p.read((SEALED/"sealed/aggregate.hepta").resolve(strict=True),SOURCE)
  print(json.dumps(dict(stage="fresh-complete800-source-readback",status="RUNNING")),flush=True)
  original,proof=p.verify_source(candidate,bind)
  need(sha(original)==CANONICAL800 and proof==reports["sealed/aggregate.source-proof.json"]
   and proof["whole_actual_to_original800_source_chain_verified"]
   and proof["complete_parent_byte_inverse"] and len(source_watched)==seal["complete_source_files"]
   and all(p.read(path)==raw for path,raw in source_watched.items()),
   "entire fresh source input and original800 proof reproduction")
  for path,raw in source_watched.items():
   need(path not in watched or watched[path]==raw,"same source and prerequisite bytes");watched[path]=raw
  readback=dict(status="PASS_FRESH_COMPLETE_SOURCE_READBACK_ONLY",source_sha256=SOURCE,functions=FUNCTIONS,
   source_contract_sha256=CONTRACT,original800_sha256=sha(original),seconds=time.monotonic()-started,
   complete_source_files=len(source_watched),source_proof_sha256=seal["source_proof_sha256"],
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
  need(controls["status"]=="PASS_SOURCE_CONTROLS_ONLY" and controls["source_sha256"]==SOURCE
   and controls["functions"]==FUNCTIONS and controls["corrupted_candidates"]==926
   and controls["production_refusals"]==1852 and controls["inherited111_executions"]==1
   and controls["all_inputs_unchanged"] and controls["local_controls"]["corrupted_candidates"]==65
   and controls["local_controls"]["production_refusals"]==130
   and controls["local_controls"]["actual_terminal_refusals"]==32
   and controls["local_controls"]["actual_common_model_receipts_bound"]==4
   and controls["inherited_controls"]["corrupted_candidates"]==861
   and controls["inherited_controls"]["production_refusals"]==1722
   and controls["inherited_controls"]["inherited111_executions"]==1,
   "all926/1852 actual source refusals, including one original111 ancestor execution")
  unchanged()
  result=dict(status="PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY",functions=FUNCTIONS,
   source_sha256=SOURCE,project_sha256=PROJECT,source_contract_sha256=CONTRACT,
   native_sha256=pair["native_sha256"],pair_report_sha256=sha((OUT/"two-cold/report.json").read_bytes()),
   build_sha256=pair["build_sha256"],source_readback_sha256=sha((OUT/"source-readback.json").read_bytes()),
   source_controls_sha256=sha((OUT/"two-cold/source-controls.json").read_bytes()),
   source_prerequisite_report_sha256=args.expected_source_report_sha256,
   source_prerequisite_terminal_sha256=args.expected_source_terminal_sha256,
   source_prerequisite_wrapper_sha256=SOURCE_WRAPPER_SHA256,source_prerequisite_job_id=SOURCE_JOB,
   complete_all_six_component_and_final1177_parent_inverses_verified=True,
   complete_original800_inverse_verified=True,all_frozen_component_kernel_suffixes_preserved=True,
   all_four_actual_common_interaction_models_bound=True,
   all926_source_controls_executed=True,inherited111_executions=1,
   processes=processes,automatic_retry=False,native_runtime_executed=False,Torch_executed=False,
   numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(OUT/"chain.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  save(OUT/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes,
   automatic_retry=False,native_runtime_executed=False,numerical_qualification_transferred=False))
  raise
if __name__=="__main__":main()
