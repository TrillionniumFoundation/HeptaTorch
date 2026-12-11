#!/usr/bin/env python3
"""One explicitly bound common image: additional case3, unchanged76, mode, all35/F64 and resource Owner readback."""
import argparse,hashlib,json,os,re,stat,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
COLD=None
JOB=None
EXECUTION_BINDING=None
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
PROJECT="0b5622b96e1f3444e5c2e0196dac11296532797bd532844b50e325ca7c558d6e"
CONTRACT="44726b8272aa5edeaae4c399438649240b953b3e59a14549919f3eb89f5a51b9"
VERIFIER_PROJECT="7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a"
VERIFIER_CONTRACT="03386b40ba681a7387c1f3cbb2fa8766c79f1ac87b7e3d1199bfd3d7e62baa99"
SOURCE_REPORT_SHA="42e3fb80162bdcfa93520b7829845515a6c78def7f1bc16b6fe29107a1787034"
SOURCE_UNITS=25
PREP=T/"original76_activation1247_exact_v2/prepare.py"
PREP_SHA="ab89dcb6d975c6c23897ff28ee7d2927865b17eba76389d2775d5c0c990f4dfb"
PREP_CONTROLS=B/"exact1247-original76-preparation-source-controls-v1"
# New preparation SOURCE receipts are mandatory in the externally pinned binding.
MODE=T/"integrated_activation1247_exact_gradfn_native_v2"
MODE_CONTRACT="81a974cf225edd981f78aaf1dc3516a6d4098abc4a0a5cdf2437f63147ea0ac4"
MODE_PRODUCER="7641c0c8f34fe5e3a1f457f7e9fc2b0d3f8ab8750c2c30fbb675d75dafc1f19d"
MODE_READER="a0ab91b42857dfac7c1dbd7bb94917682c48fbae1ffc941a3266cf657fd8fcf5"
EXPECTED_MODE=dict(geometries=3,reads=33,refusals=81)
def need(ok,message):
 if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def digest(value):return isinstance(value,str) and len(value)==64 and all(x in "0123456789abcdef" for x in value)
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"regular single-link physical file")
 raw=path.read_bytes();b=path.lstat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"stable full physical file")
 need(pin is None or sha(raw)==pin,"complete physical SHA: "+str(path));return raw
def save(path,obj):
 with path.open("x") as f:json.dump(obj,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def terminal_admission(value):
 need(value["job_id"]==JOB and value["state"]=="succeeded" and value["exit_code"]==0
  and value["output_complete"] is True and value["output_durable"] is True
  and value["terminal_publication_confirmed"] is True and value["timed_out"] is False and value["cancelled"] is False
  and all(set(value[k])=={"stdout","stderr"} for k in ("log_synced","log_truncated","log_errors","log_bytes"))
  and all(value["log_synced"].values()) and not any(value["log_truncated"].values())
  and all(x is None for x in value["log_errors"].values())
  and all(value["log_bytes"][s]["seen"]==value["log_bytes"][s]["stored"] for s in ("stdout","stderr")),
  "actual exact unique final cold terminal, complete durable output and no cancellation/timeout")
 return True
def chain_admission(value):
 need(value["status"]=="PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY"
  and value["source_sha256"]==SOURCE and value["project_sha256"]==PROJECT
  and value["source_contract_sha256"]==CONTRACT and value["functions"]==1247
  and value["source_controls_sha256"]==EXECUTION_BINDING["source_controls_sha256"]
  and value["native_runtime_executed"] is False and value["Torch_executed"] is False
  and all(value.get(k) is False for k in ("numerical_qualification_transferred","native_qualification_transferred") if k in value)
  and any(k in value for k in ("numerical_qualification_transferred","native_qualification_transferred"))
  and value["automatic_retry"] is False,
  "exact common source and externally pinned full cold-source control receipt; no old qualification transfer")
 need(digest(value["native_sha256"]) and digest(value["pair_report_sha256"])
  and isinstance(value["build_sha256"],list) and len(value["build_sha256"])==2
  and all(digest(x) for x in value["build_sha256"]) and len(set(value["build_sha256"]))==2,
  "two actual distinct complete build receipts and actual ELF")
 return True
def original76_admission(report,image,first_build):
 need(report["status"]=="PASS" and report["source_sha256"]==SOURCE and report["native_sha256"]==image
  and report["functions"]==1247 and report["native_units"]==25
  and report["actual_build_sha256"]==first_build and report["native_executed"] is True
  and report["all_inputs_unchanged"] is True and report["cases"]==report["passed_cases"]==76
  and report.get("failed_cases",0)==0 and report["assertions_or_expectations_modified"] is False
  and report["old_pass_transferred"] is False and report["torch_executed"] is False,
  "all original76 actual cases and unchanged predicates on this exact final image")
 rows=report["native_suites"]
 need([(x["name"],x["expected_cases"]) for x in rows]==[("view26",26),("scalar32",32),("view14",14),("input4",4)]
  and all(x["qualified"] is True and x["exit_code"]==0 and x["stdout_EOF"] is True and x["stderr_EOF"] is True
   and x["stderr_bytes"]==0 and x["status"]=="PASS" and x["cases"]==x["passed_cases"]==x["expected_cases"] for x in rows),
  "every whole original suite actually executed with complete successful subprocess output")
 return True

HERE=Path(__file__).resolve().parent
TARGET_READER=HERE/"replay_input4_case3.py"
TARGET_READER_SHA="a1d74f7a690baeb17b0425e1e4f17032def9551a57210eff6766faf05ae2affa"
TARGET_PARENT_SHA="6c4e999aa197417c5622b5c7156f85f08d4e397e848fdffe19e6a73c565db9b6"
PREP35=HERE/"prepare35.py"
PREP35_SHA="f7c80dcf0bbfc890bc2c3de7dada4496dcc456080e596c285ac1ad87b07ae717"
RESOURCE_READER=T/"original35_activation1247_exact_resource_readback_v2/read_record.py"
RESOURCE_READER_SHA="9afb4db718562bd1a9aa8aaebf9891b463bca9c73ae7f21c93df3ccc543d335e"
RESOURCE_DERIVATION_SHA="3994c60dee0aa23925e0bbc0c49e41d346b301e9975107375badf987eeef527b"
BINDING_KEYS=frozenset(("schema","source_sha256","project_sha256","source_contract_sha256","functions","units",
 "cold_root","cold_job_id","cold_terminal_sha256","chain_sha256","pair_report_sha256","native_sha256",
 "build_sha256","source_controls_sha256","source_variants","source_refusals","tool_build","tool_build_sha256",
 "stack_build","oracle_python","oracle_lock","source_verifier_project_sha256","source_verifier_contract_sha256",
 "math_source_report_sha256","preparation_source_report_sha256","preparation_source_terminal_sha256","preparation_source_job_id"))
ORACLE_PYTHON="/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/oracle/bin/python"
ORACLE_LOCK="/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/strict-oracle.lock"
def admit_execution_binding(value):
 need(type(value)is dict and set(value)==BINDING_KEYS and value["schema"]=="heptatorch.exact1247.unique-actual-cold-execution-binding.v1","entire externally pinned execution binding")
 need(value["source_sha256"]==SOURCE and value["project_sha256"]==PROJECT and value["source_contract_sha256"]==CONTRACT
  and type(value["functions"])is int and value["functions"]==1247 and type(value["units"])is int and value["units"]==25,"the exact independently admitted source population")
 need(value["source_verifier_project_sha256"]==VERIFIER_PROJECT and value["source_verifier_contract_sha256"]==VERIFIER_CONTRACT and value["math_source_report_sha256"]==SOURCE_REPORT_SHA,"fixed complete mathematical SOURCE and separate verifier")
 need(type(value["cold_job_id"])is str and re.fullmatch(r"[0-9a-f]+-[0-9a-f]+-[0-9a-f]+",value["cold_job_id"])is not None,"known exact unique cold job")
 need(type(value["preparation_source_job_id"])is str and re.fullmatch(r"[0-9a-f]+-[0-9a-f]+-[0-9a-f]+",value["preparation_source_job_id"])is not None,"known actual new preparation-source job")
 need(type(value["source_variants"])is int and value["source_variants"]>0 and type(value["source_refusals"])is int and value["source_refusals"]==2*value["source_variants"],"known complete original cold control population")
 need(value["source_variants"]==1030 and value["source_refusals"]==2060,"complete fixed exact1247 mathematical cold source population")
 for key in("cold_terminal_sha256","chain_sha256","pair_report_sha256","native_sha256","source_controls_sha256","tool_build_sha256","preparation_source_report_sha256","preparation_source_terminal_sha256"):
  need(digest(value[key]),"known complete externally pinned actual digest "+key)
 need(type(value["build_sha256"])is list and len(value["build_sha256"])==2 and len(set(value["build_sha256"]))==2 and all(digest(x)for x in value["build_sha256"]),"two distinct actual physical build receipts")
 for key in("cold_root","tool_build","stack_build"):
  need(type(value[key])is str and Path(value[key]).is_absolute()and str(Path(value[key]))==value[key]and ".."not in Path(value[key]).parts,"exact absolute role path "+key)
 need(Path(value["cold_root"]).is_relative_to(B)and value["oracle_python"]==ORACLE_PYTHON and value["oracle_lock"]==ORACLE_LOCK,"one independently coordinated oracle pool and unique cold root")
 return value
def original_tool_object(value):
 if type(value)is dict and "content"in value:
  need(value["isError"]is False and type(value["content"])is list and len(value["content"])==1,"complete original H result envelope")
  item=value["content"][0];need(item["type"]=="text"and type(item["text"])is str,"original JSON text, never rewritten uint64")
  value=json.loads(item["text"])
 need(type(value)is dict,"entire actual H object");return value
def preparation_source_admission(report,envelope):
 need(report["status"]=="PASS_SOURCE_DERIVATIONS_AND_COMPLETE_ORIGINAL76_INPUT_MAPPING_ONLY"
  and report["preparer_sha256"]==PREP_SHA and report["production_source_refusals"]==9
  and report["all_original_case_denominators"]==[26,32,14,4]
  and report["complete_original_driver_and_facade_byte_inverse"]is True
  and report["all_reference_and_probe_files_read"]is True
  and report["all_original_physical_build_predicates_preserved"]is True
  and report["original_source_admission_and_five_reader_mapping_executed"]is True
  and report["minimal_required_source_files"]==11
  and report["native_executed"]is report["Torch_executed"]is report["actual_cold_admission_executed"]is False,
  "entire new source-only preparation report and unchanged original gates")
 terminal=original_tool_object(envelope["status"]);output=original_tool_object(envelope["complete_output"])
 need(terminal["job_id"]==output["job_id"]==EXECUTION_BINDING["preparation_source_job_id"]
  and terminal["state"]=="succeeded"and type(terminal["exit_code"])is int and terminal["exit_code"]==0
  and terminal["output_complete"]is terminal["output_durable"]is terminal["terminal_publication_confirmed"]is True
  and terminal["timed_out"]is terminal["cancelled"]is terminal["automatic_retry"]is False,
  "one exact actual preparation job with durable completed output")
 for channel in("stdout","stderr"):
  row=output[channel];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["next_offset"]==row["size"]==len(raw)
   and row["text"].encode()==raw and row["eof"]is True
   and terminal["log_synced"][channel]is True and terminal["log_truncated"][channel]is False
   and terminal["log_errors"][channel]is None
   and terminal["log_bytes"][channel]["seen"]==terminal["log_bytes"][channel]["stored"]==len(raw),
   "all original preparation terminal and log bytes")
 need(output["stderr"]["size"]==0,"successful preparation has no stderr")
 need(json.loads(output["stdout"]["text"])==report,"the actual H process emitted the entire exact preparation report")
 return True

def replace_option(argv,option,value):
 need(argv.count(option)==1,"one exact prepared option "+option)
 result=list(argv);index=result.index(option)+1;need(index<len(result),"complete prepared option")
 result[index]=str(value);return result
def targeted_argv(row,output):
 need(row["name"]=="input4"and row["expected_cases"]==4 and row["status"]=="PREPARED_NOT_RUN"and row["qualified"]is True,"entire original four-case prepare-only stage")
 argv=list(row["argv"]);need(argv[:4]==[sys.executable,"-I","-S","-B"]and argv.count("--prepare-only")==1,"original isolated source-only reader argv")
 read(Path(argv[4]),TARGET_PARENT_SHA);argv[4]=str(TARGET_READER);argv.remove("--prepare-only")
 return replace_option(argv,"--output",output)
def targeted_admission(value,image):
 need(value["status"]=="PASS"and value["source_sha256"]==SOURCE and value["native_sha256"]==image and value["functions"]==1247 and value["native_units"]==25
  and value["expected_cases"]==value["cases"]==value["passed_cases"]==1 and value["failed_cases"]==0
  and value["reference_case_denominator"]==4 and value["selected_case_indices"]==[3]
  and value["additional_targeted_diagnostic_only"]is True and value["all_original_input4_qualified"]is False and value["all_original76_qualified"]is False
  and value["native_executed"]is True and value["all_inputs_unchanged"]is True and value["all_sessions_eof_exit_zero"]is True,"one complete original case3 diagnostic, not input4 or76 qualification")
 need(len(value["rows"])==1 and value["rows"][0]["index"]==3 and value["rows"][0]["name"]=="distinct_siblings_of_retained_intermediate_join"
  and value["rows"][0]["status"]=="PASS"and value["rows"][0]["error"]is None and value["rows"][0]["mismatches"]==[],"every original case3 predicate and original row")
 return True

def full35_followup(stage,capture,out,prep,chain,binding):
 profile=json.loads(capture(prep/"admission-profile.json"));physical=json.loads(capture(prep/"two-cold-admission.json"))
 image=chain["native_sha256"]
 need(profile["source_sha256"]==SOURCE and profile["native_sha256"]==image and profile["functions"]==1247 and profile["units"]==25
  and[profile["build_sha256"],profile["second_build_sha256"]]==chain["build_sha256"],"the same complete original76 admitted pair")
 need(physical["profile_sha256"]==sha((json.dumps(profile,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()),"complete actual profile bytes")
 callback=T/"original35_activation1247_exact_v2/source_callback.py"
 callback_sha="5b4ad296c1327f9e09640fcdb4303c334b078a35b4176ac13458338ec145415f"
 capture(callback,callback_sha)
 admission=dict(status="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY",profile=profile,profile_sha256=physical["profile_sha256"],
  source_inverse_implementation=dict(path=str(callback),sha256=callback_sha),numerical_qualification_transferred=False,
  source_admission_reused_from_original76=str(prep),physical_admission_sha256=sha(capture(prep/"two-cold-admission.json")),
  whole_original800_and_physical_pair_already_executed=True,separate_cold_started=False,old_image_qualification_transferred=False)
 admission_path=out/"original35-source-admission.json";save(admission_path,admission)
 context=dict(source_sha256=SOURCE,project_sha256=PROJECT,source_contract_sha256=CONTRACT,
  source_verifier_project_sha256=VERIFIER_PROJECT,source_verifier_contract_sha256=VERIFIER_CONTRACT,
  cold_root=str(COLD),cold_job_id=JOB,cold_terminal_sha256=binding["cold_terminal_sha256"],chain_sha256=binding["chain_sha256"],
  native_sha256=image,build_sha256=chain["build_sha256"],source_variants=binding["source_variants"],source_refusals=binding["source_refusals"],
  admission=str(admission_path),admission_sha256=sha(capture(admission_path)))
 context_path=out/"original35-preparation-context.json";save(context_path,context)
 prepared=out/"original35-prepared";preparation_output=out/"original35-source-preparation"
 python=[sys.executable,"-I","-S","-B"];capture(PREP35,PREP35_SHA)
 # These seven source children retain their original7200 budgets. No compiler or cold is launched.
 need(stage("original35-complete206-and-both-source-bindings",python+[str(PREP35),"--context",str(context_path),
  "--expected-context-sha256",sha(capture(context_path)),"--expected-self-sha256",PREP35_SHA,
  "--prepared",str(prepared),"--output",str(preparation_output)],50400),"all original206 and both full source extensions")
 receipt=json.loads(capture(preparation_output/"report.json"))
 need(receipt["status"]=="PREPARED_EXACT1247_UNIFIED206_WITH_RESOURCE_F64_AND_UNIQUE12570_ONLY"
  and receipt["source_sha256"]==SOURCE and receipt["native_sha256"]==image
  and(receipt["original_files"],receipt["original_groups"],receipt["original_cases"],receipt["F64_cases"],receipt["F64_sessions"])==(206,35,16365,1124,1175)
  and receipt["native_executed"]is receipt["Torch_executed"]is receipt["numerical_qualification_transferred"]is False,
  "all original source denominators and no inherited numerical qualification")
 dtype=Path(receipt["dtype_implementation"]);resources=Path(receipt["resource_implementation"])
 capture(dtype/"run_original35.py",receipt["original35_runner_sha256"])
 capture(dtype/"original35-source-contract.json",receipt["original35_source_contract_sha256"])
 capture(resources/"source-contract.json",receipt["resource_source_contract_sha256"])
 actual=out/"original35-complete"
 argv=python+[str(dtype/"run_original35.py"),"--prepared",str(prepared),"--source-repository",str(R),
  "--torch-python",binding["oracle_python"],"--oracle-lock",binding["oracle_lock"],
  "--tool-build",binding["tool_build"],"--expected-tool-build-sha256",binding["tool_build_sha256"],
  "--stack-build",binding["stack_build"],"--output",str(actual),
  "--expected-unified-preparation-sha256",receipt["unified_preparation_sha256"],
  "--expected-source-contract-sha256",receipt["original35_source_contract_sha256"]]
 # The original runner retains1800 custody,3600 source gates,9000 F64,45000 whole35;
 # this new outer64800 bound merely contains that unchanged sequence.
 need(stage("complete-original35-and-mandatory-F64",argv,64800),"complete original35 native and F64 physical qualification")
 full=json.loads(capture(actual/"report.json"))
 need(full["status"]=="PASS_ACTUAL_UNIFIED_ORIGINAL35_AND_F64"and full["source_sha256"]==SOURCE
  and full["native_sha256"]==image and full["build_sha256"]==chain["build_sha256"][0]
  and(full["groups"],full["cases"],full["mandatory_f64_cases"],full["mandatory_f64_sessions"])==(35,16365,1124,1175)
  and full["all_inputs_unchanged"]is True and full["historical_numerical_qualification_transferred"]is False,
  "all original35 and mandatory F64 actually passed on the same complete image")
 capture(actual/"F64/report.json",full["f64_report_sha256"])
 original=json.loads(capture(actual/"original35/report.json",full["original35_report_sha256"]))
 native=Path(original["native_directory"]);need(native==actual/"original35/native","the exact complete original native directory")
 resource_directory=native/"resource7";resource_report=capture(resource_directory/"report.json")
 capture(RESOURCE_READER,RESOURCE_READER_SHA);capture(RESOURCE_READER.with_suffix(".derivation.json"),RESOURCE_DERIVATION_SHA)
 pure=out/"original-resource7-pure"
 need(stage("original-resource7-complete-Owner-readback",python+[str(RESOURCE_READER),"--prepared",str(prepared),
  "--directory",str(resource_directory),"--expected-report-sha256",sha(resource_report),
  "--expected-preparation-sha256",receipt["resource_preparation_sha256"],"--output",str(pure),
  "--resource-implementation",str(resources),"--expected-resource-contract-sha256",receipt["resource_source_contract_sha256"],
  "--expected-reader-sha256",RESOURCE_READER_SHA,"--expected-derivation-sha256",RESOURCE_DERIVATION_SHA],7200),"all original resource Owner/stream/XZ/source predicates")
 rr=json.loads(capture(pure/"report.json"))
 need(rr["status"]=="PASS_ORIGINAL7_OUTER_AND_COMPLETE_MARKER_DOMAIN_READBACK"and rr["source_sha256"]==SOURCE and rr["native_sha256"]==image
  and rr["actual_build_sha256"]==chain["build_sha256"][0]and rr["functions"]==1247 and rr["units"]==25
  and rr["complete_same_owner_and_actual_request_root_replayed"]is True and rr["every_original_request_and_response_frame_consumed"]is True
  and rr["complete_marker_owner_bytes_consumed"]is True and rr["all_bound_inputs_unchanged"]is True
  and rr["native_executed"]is rr["Torch_executed"]is rr["historical_PASS_transferred"]is False,
  "complete original seven resource physical replay, without claiming extra whole-Owner replay")
 return dict(full_original35=dict(report_sha256=sha(capture(actual/"report.json")),groups=35,cases=16365,F64_cases=1124,F64_sessions=1175,native_sha256=image),
  resource7_pure=dict(report_sha256=sha(capture(pure/"report.json")),marker_domain_checks=rr["marker_domain_checks"],marker_owner_files=rr["marker_owner_files"],native_sha256=image))

def main(args):
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and Path.cwd()==R,"isolated pure CPython3.12 controller")
 global COLD,JOB,EXECUTION_BINDING
 EXECUTION_BINDING=admit_execution_binding(json.loads(read(args.execution_binding,args.expected_execution_binding_sha256)))
 COLD=Path(EXECUTION_BINDING["cold_root"]).resolve(strict=True);JOB=EXECUTION_BINDING["cold_job_id"]
 out=args.output.resolve();need(not out.exists(),"fresh one-time controller output");out.mkdir(parents=True)
 logs=out/"processes";logs.mkdir();snap=out/"source-inputs";snap.mkdir();watched={};processes=[];failures=[];passed={}
 def capture(path,pin=None):
  path=Path(path).resolve(strict=True);raw=read(path,pin);row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode),snapshot="source-inputs/"+sha(raw)+".bin")
  need(str(path) not in watched or watched[str(path)]==row,"one immutable full controller input")
  target=out/row["snapshot"]
  if target.exists():need(target.read_bytes()==raw,"identical full duplicate input")
  else:
   with target.open("xb") as f:f.write(raw)
   target.chmod(0o400)
  watched[str(path)]=row;return raw
 def unchanged():
  for spelling,row in watched.items():
   raw=read(spelling,row["sha256"]);need(len(raw)==row["bytes"] and stat.S_IMODE(Path(spelling).stat().st_mode)==row["mode"],"all controller inputs unchanged")
  need(not (COLD/"failure.json").exists(),"no final cold failure")
 def stage(name,argv,budget):
  unchanged();print(json.dumps(dict(stage=name,status="RUNNING",argv=[str(x) for x in argv])),flush=True)
  stdout=logs/(name+".stdout");stderr=logs/(name+".stderr");start=time.monotonic();error=None;rc=None;timeout=False
  with stdout.open("xb") as fo,stderr.open("xb") as fe:
   try:
    child=subprocess.run([str(x) for x in argv],cwd=R,env=dict(os.environ,ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1"),stdin=subprocess.DEVNULL,stdout=fo,stderr=fe,timeout=budget,check=False);rc=child.returncode
   except BaseException:
    error=traceback.format_exc();timeout="TimeoutExpired" in error
  row=dict(stage=name,argv=[str(x) for x in argv],timeout_seconds=budget,seconds=time.monotonic()-start,
   exit_code=rc,stdout_EOF=error is None,stderr_EOF=error is None,timed_out=timeout,error=error,
   stdout_bytes=stdout.stat().st_size,stdout_sha256=sha(stdout.read_bytes()),
   stderr_bytes=stderr.stat().st_size,stderr_sha256=sha(stderr.read_bytes()))
  save(logs/(name+".process.json"),row);processes.append(row);print(json.dumps(row,sort_keys=True),flush=True);unchanged()
  return rc==0 and not timeout and error is None
 def failed(label):
  item=dict(stage=label,traceback=traceback.format_exc());failures.append(item)
  save(out/(label+"-failure.json"),item);print(json.dumps(dict(stage=label,status="FAIL_PRESERVED")),flush=True)
 try:
  capture(Path(__file__).resolve(),args.expected_controller_sha256);capture(PREP,PREP_SHA)
  capture(args.execution_binding,args.expected_execution_binding_sha256)
  own=json.loads(capture(HERE/"source-contract.json",args.expected_source_contract_sha256))
  need(own["source_sha256"]==SOURCE and own["project_sha256"]==PROJECT and own["candidate_contract_sha256"]==CONTRACT,"frozen controller source identity")
  need(own["source_verifier_project_sha256"]==VERIFIER_PROJECT and own["source_verifier_contract_sha256"]==VERIFIER_CONTRACT and own["math_source_report_sha256"]==SOURCE_REPORT_SHA,"complete separate verifier and actual SOURCE identity")
  for name,pin in own["inputs"].items():capture(HERE/name,pin)
  for name,pin in own["dependencies"].items():capture(Path(name),pin)
  capture(TARGET_READER,TARGET_READER_SHA)
  capture(Path(EXECUTION_BINDING["tool_build"])/"build.json",EXECUTION_BINDING["tool_build_sha256"])
  preparation_source=json.loads(capture(PREP_CONTROLS/"report.json",EXECUTION_BINDING["preparation_source_report_sha256"]))
  need(preparation_source["status"]=="PASS_SOURCE_DERIVATIONS_AND_COMPLETE_ORIGINAL76_INPUT_MAPPING_ONLY"
   and preparation_source["production_source_refusals"]==9 and preparation_source["native_executed"] is False,
   "actual source-only original76 preparation controls")
  prior_envelope=json.loads(capture(PREP_CONTROLS/"authoritative-terminal-and-output.json",EXECUTION_BINDING["preparation_source_terminal_sha256"]))
  preparation_source_admission(preparation_source,prior_envelope)
  contract=json.loads(capture(MODE/"source-contract.json",MODE_CONTRACT))
  need(contract["candidate_source_sha256"]==SOURCE and contract["candidate_project_sha256"]==VERIFIER_PROJECT
   and contract["candidate_contract_sha256"]==VERIFIER_CONTRACT and contract["expected"]==EXPECTED_MODE,
   "frozen final-image explicit mode gate")
  for name,pin in contract["inputs"].items():capture(MODE/name,pin)
  for name,pin in contract["dependencies"].items():capture(R/name,pin)
  need(contract["inputs"]["qualify.py"]==MODE_PRODUCER and contract["inputs"]["read_record.py"]==MODE_READER,"unchanged actual producer and complete pure reader")
  started=time.monotonic();next_log=0
  while True:
   need(not (COLD/"failure.json").exists(),"unique final cold recorded failure")
   terminal_path=COLD/"authoritative-terminal.json"
   if terminal_path.exists():
    raw=capture(terminal_path,EXECUTION_BINDING["cold_terminal_sha256"]);terminal=json.loads(raw);terminal_admission(terminal);terminal_sha=sha(raw);break
   elapsed=time.monotonic()-started
   need(elapsed<args.maximum_wait_seconds,"bounded unique cold wait expired; no retry/fallback/native")
   if elapsed>=next_log:
    print(json.dumps(dict(stage="waiting-unique-final-cold",job_id=JOB,seconds=elapsed,cold=str(COLD))),flush=True);next_log=elapsed+600
   time.sleep(min(30,args.maximum_wait_seconds-elapsed))
  raw=capture(COLD/"chain.json",EXECUTION_BINDING["chain_sha256"]);chain=json.loads(raw);chain_admission(chain);chain_sha=sha(raw)
  need(chain["native_sha256"]==EXECUTION_BINDING["native_sha256"] and chain["pair_report_sha256"]==EXECUTION_BINDING["pair_report_sha256"] and chain["build_sha256"]==EXECUTION_BINDING["build_sha256"],"all complete actual image/build/pair roles")
  controls=json.loads(capture(COLD/"two-cold/source-controls.json",EXECUTION_BINDING["source_controls_sha256"]))
  need(controls["status"]=="PASS_SOURCE_CONTROLS_ONLY" and type(controls["corrupted_candidates"]) is int
   and controls["corrupted_candidates"]==EXECUTION_BINDING["source_variants"] and type(controls["production_refusals"]) is int
   and controls["production_refusals"]==EXECUTION_BINDING["source_refusals"] and controls["inherited111_executions"]==1,"all explicitly bound complete cold controls and original111 once")
  pair=json.loads(capture(COLD/"two-cold/report.json",chain["pair_report_sha256"]))
  need(pair["status"]=="PASS_TWO_COLD_BUILDS_ONLY" and pair["source_sha256"]==SOURCE and pair["functions"]==1247
   and pair["units"]==25 and pair["native_sha256"]==chain["native_sha256"] and pair["build_sha256"]==chain["build_sha256"]
   and pair["objects_reused"] is False and pair["native_runtime_executed"] is False and pair["Torch_executed"] is False,
   "one actual final physical cold pair")
  first=COLD/"two-cold/native-1";second=COLD/"two-cold/native-2";image=chain["native_sha256"]
  for directory,pin in zip((first,second),chain["build_sha256"]):
   built=json.loads(capture(directory/"build.json",pin));capture(directory/"heptatorch",image)
   need(built["source_sha256"]==SOURCE and built["native_sha256"]==image,"both actual source and image identities")
  save(out/"unique-cold-binding.json",dict(job_id=JOB,source_sha256=SOURCE,project_sha256=PROJECT,source_contract_sha256=CONTRACT,
   terminal_sha256=terminal_sha,chain_sha256=chain_sha,native_sha256=image,pair_report_sha256=chain["pair_report_sha256"],build_sha256=chain["build_sha256"]))
  python=[sys.executable,"-I","-S","-B"];prep=out/"original76-prepared";native76=out/"original76-native"
  try:
   argv=python+[str(PREP),"--cold-root",str(COLD),"--output",str(prep),"--native-output",str(native76),
    "--expected-script-sha256",PREP_SHA,"--expected-terminal-sha256",terminal_sha,"--expected-chain-sha256",chain_sha,
    "--expected-cold-job-id",JOB,"--expected-native-sha256",image,"--expected-first-build-sha256",chain["build_sha256"][0],
    "--expected-second-build-sha256",chain["build_sha256"][1]]
   need(stage("original76-complete-source-and-observer-preparation",argv,7200),"original76 preparation succeeded")
   report=json.loads(capture(prep/"report.json"));need(report["status"]=="PASS_COMPLETE_FINAL_SOURCE_COLD_AND_OBSERVER_PREPARATION_ONLY" and report["source_sha256"]==SOURCE and report["native_sha256"]==image and report["total_cases"]==76,"complete original76 preparation")
   for name in ("driver-derivation.json","facade-derivation.json","copied-source-inputs.json","source-input-manifest.json"):capture(prep/name)
   copied=json.loads(read(prep/"copied-source-inputs.json"))
   for relative,row in copied.items():capture(prep/"candidate"/relative,row["actual_sha256"])
   need(report["argv"][:5]==python+[str(prep/"candidate/tests/current_runtime_legacy/run.py")] and report["argv"][-2:]==["--output",str(native76)],"exact prepared original76 execution argv")
   screen=out/"original76-four-suite-source-preparation"
   screen_argv=replace_option(report["argv"],"--output",screen)+["--prepare-only"]
   need(stage("original76-all-four-source-only-readers",screen_argv,30600),"all original four reference and physical-source admissions before targeted native")
   screen_report=json.loads(capture(screen/"report.json"))
   need(screen_report["status"]=="PREPARED_NOT_RUN" and screen_report["native_executed"]is False
    and screen_report["all_inputs_unchanged"]is True and screen_report["expected_cases"]==76
    and[(row["name"],row["expected_cases"])for row in screen_report["native_suites"]]==[("view26",26),("scalar32",32),("view14",14),("input4",4)]
    and all(row["qualified"]is True and row["exit_code"]==0 and row["stdout_EOF"]is row["stderr_EOF"]is True and row["stderr_bytes"]==0 for row in screen_report["native_suites"]),
    "complete unchanged four-suite source admission, no original case excluded")
   try:
    diagnostic=out/"original-input4-case3-first"
    input4=next(row for row in screen_report["native_suites"]if row["name"]=="input4")
    need(stage("original-input4-case3-priority-native",targeted_argv(input4,diagnostic),7200),"original case3 raw predicates on the actual common image")
    targeted=json.loads(capture(diagnostic/"report.json"));targeted_admission(targeted,image)
    passed["targeted_case3"]=dict(report_sha256=sha(capture(diagnostic/"report.json")),cases=1,original_reference_cases=4,original_case_indices=[3],frames=targeted["frames"],native_sha256=image)
   except BaseException:failed("targeted-case3")
   need(stage("all-original76-native-cases",report["argv"],30600),"actual original76 driver succeeded")
   report76=json.loads(capture(native76/"report.json"));original76_admission(report76,image,chain["build_sha256"][0])
   for row in report76["native_suites"]:capture(native76/row["name"]/"report.json",row["report_sha256"])
   passed["original76"]=dict(report_sha256=sha(read(native76/"report.json")),cases=76,source_sha256=SOURCE,native_sha256=image)
  except BaseException:failed("original76")
  actual=out/"explicit-mode-native";pure=out/"explicit-mode-readback"
  try:
   argv=python+[str(MODE/"qualify.py"),"--build",str(first),"--second-build",str(second),"--output",str(actual),
    "--expected-first-build-sha256",chain["build_sha256"][0],"--expected-second-build-sha256",chain["build_sha256"][1],
    "--expected-native-sha256",image,"--expected-source-contract-sha256",MODE_CONTRACT]
   need(stage("explicit-mode-native-protocol",argv,7200),"complete actual explicit-getter native gate")
   raw=capture(actual/"report.json");report=json.loads(raw);report_sha=sha(raw)
   need(report["status"]=="PASS_ACTUAL_EXPLICIT_GRADFN_PROTOCOL_AND_OWNER_CONTROLS" and report["source_sha256"]==SOURCE
    and report["native_sha256"]==image and report["source_contract_sha256"]==MODE_CONTRACT and report["expected"]==EXPECTED_MODE
    and report["native_executed"] is True and report["all_source_inputs_unchanged"] is True
    and report["complete_two_cold_and_original800_admission"] is True,"all explicit mode actual producer predicates")
   passed["explicit_mode_native"]=dict(report_sha256=report_sha,expected=EXPECTED_MODE,frames=report["frames"],native_sha256=image)
   need(stage("explicit-mode-complete-pure-replay",python+[str(MODE/"read_record.py"),"--directory",str(actual),
    "--expected-report-sha256",report_sha,"--output",str(pure)],7200),"complete pure physical replay")
   rr=json.loads(capture(pure/"report.json"))
   need(rr["status"]=="PASS_ALL_EXPLICIT_GETTER_NATIVE_PROTOCOL_PREDICATES_REPLAYED" and rr["source_sha256"]==SOURCE
    and rr["native_sha256"]==image and rr["native_report_sha256"]==report_sha and rr["expected"]==EXPECTED_MODE
    and rr["whole_actual_result_and_counters_equal"] is True and rr["all_original_frames_and_owners_consumed"] is True
    and rr["complete_original800_and_two_cold_replayed"] is True and rr["native_executed_by_reader"] is False,
    "all original protocol, full Owner and physical replay predicates")
   passed["explicit_mode_pure"]=dict(report_sha256=sha(read(pure/"report.json")),frames=rr["frames"],physical_owner_files=rr["physical_owner_files"],native_sha256=image)
  except BaseException:failed("explicit-mode")
  required_prefix={"targeted_case3","original76","explicit_mode_native","explicit_mode_pure"}
  if required_prefix.issubset(passed) and not failures:
   try:passed.update(full35_followup(stage,capture,out,prep,chain,EXECUTION_BINDING))
   except BaseException:failed("full-original35")
  else:
   save(out/"full-original35-blocked.json",dict(status="NOT_STARTED_REQUIRED_ORIGINAL76_OR_MODE_GATE_FAILED",required=sorted(required_prefix),actually_passed=sorted(passed),native_qualification_granted=False))
  unchanged();save(out/"source-input-manifest.json",watched)
  good=set(passed)==required_prefix|{"full_original35","resource7_pure"} and not failures
  final=dict(status="PASS_EXACT1247_ORIGINAL_CASE3_76_MODE_ALL35_F64_AND_RESOURCE7" if good else "FAIL_PRESERVED_ACTUAL_GATE_RESULTS",
   source_sha256=SOURCE,project_sha256=PROJECT,source_contract_sha256=CONTRACT,native_sha256=image,functions=1247,
   cold_job_id=JOB,passed=passed,failures=failures,processes=processes,original76_expected_cases=76,
   explicit_mode_expected=EXPECTED_MODE,all_inputs_unchanged=True,native_image_shared_between_actual_gates=True,
   original804_separate_required=True,original804_pass_claimed=False,all_original35_qualified=good,
   original35_expected_groups=35,original35_expected_cases=16365,mandatory_F64_cases=1124,mandatory_F64_sessions=1175,additional_case3_does_not_reduce_original76=True,
   all_pytorch_complete=False,automatic_retry=False,new_cold_started=False,old_failed_runs_reclassified=False)
  save(out/"report.json",final);print(json.dumps(final,sort_keys=True),flush=True)
  return 0 if good else 1
 except BaseException:
  save(out/"failure.json",dict(status="FAIL_DEPENDENCY_OR_SOURCE",traceback=traceback.format_exc(),processes=processes,
   passed=passed,automatic_retry=False,new_cold_started=False,old_failed_runs_reclassified=False));raise
if __name__=="__main__":
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True)
 ap.add_argument("--expected-controller-sha256",required=True);ap.add_argument("--maximum-wait-seconds",type=int,default=21600)
 ap.add_argument("--execution-binding",type=Path,required=True);ap.add_argument("--expected-execution-binding-sha256",required=True)
 ap.add_argument("--expected-source-contract-sha256",required=True)
 a=ap.parse_args();need(0<a.maximum_wait_seconds<=21600,"bounded six-hour cold wait");raise SystemExit(main(a))
