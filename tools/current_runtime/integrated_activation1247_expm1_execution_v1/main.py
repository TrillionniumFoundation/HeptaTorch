#!/usr/bin/env python3
"""Await one repaired cold pair, replay original native255 first, then all original6394+42 and pure."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,signal,stat,subprocess,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
T=R/"tools/current_runtime/integrated_activation1247_expm1_qualification_v2"
TARGET=T.parent/"integrated_activation1247_expm1_batch4080_v2"
COLD_ROOT=B/"softmax-exact1247-recovery-unique-cold-v2"
COLD=COLD_ROOT/"two-cold"
COLD_JOB="1a265c12fe6-10ced-9992"
OUT=B/"exact1247-expm-native255-then6394-and42-v1"
TARGET_CONTRACT="324a7e0f068384afa3ed5360b9542ad7360b5738ab0041e2a013533ebb6a1099"
TARGET_QUALIFIER="fc1817e30f5f778ca211ef0148b3a13d61c39b30fc5670c484ec99ba2c98344b"
TARGET_READER="46dad36c33ae44d0fc5666e9efefb609886ec226602000d072078e39e5132728"
NATIVE_PROJECT="0b5622b96e1f3444e5c2e0196dac11296532797bd532844b50e325ca7c558d6e"
NATIVE_CONTRACT="44726b8272aa5edeaae4c399438649240b953b3e59a14549919f3eb89f5a51b9"
WAIT_SECONDS=21600
POOL=B/"native-activation-oracle-v1"
PREREQUISITES=B/"continuation-inputs/expm1-native6394-actual-prerequisites-v1.json"
PREREQUISITE_SHA="9ee35dfea8255400fc0b09c0761b0149bbe8a3f7f41fe60584b1c8cab4d93efd"
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
NATIVE=None
CONTRACT="830798cabf52c4e374409e7c905e41d218814630eecc0b4b48d4df182c7f60a7"
QUALIFIER="e09b665d23fe3cfe27321acf38c2786a1c4db7432228e2d09eeed3376c113168"
READER="27e56af2b6f7a8cc754f52c574b89b45fdb8a236250f720f27b3045ff376498b"
BUILDS=()
ENV={"ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1",
     "OPENBLAS_NUM_THREADS":"1","PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"}
sha=lambda b:hashlib.sha256(b).hexdigest()
watched={}
def need(value,message):
 if not value:raise AssertionError(message)
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical complete regular file "+str(path))
 raw=path.read_bytes();z=path.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
 need(key(a)==key(z) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"stable full bytes "+str(path));return raw
def bind(path,pin=None):
 path=Path(path);raw=read(path,pin);row=(sha(raw),len(raw),stat.S_IMODE(path.lstat().st_mode))
 need(path not in watched or watched[path]==row,"same immutable input "+str(path));watched[path]=row;return raw
def unchanged():
 for path,(pin,size,mode) in list(watched.items()):
  raw=read(path,pin);need(len(raw)==size and stat.S_IMODE(path.lstat().st_mode)==mode,"complete input and physical mode unchanged")
def save(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with path.open("xb") as stream:stream.write(raw)
 need(read(path)==raw,"whole output written");return sha(raw)
def tooldata(value):
 return value if "job_id" in value else value.get("structuredContent") or json.loads(next(c["text"] for c in value["content"] if c["type"]=="text"))
def authority(status,log,job,stdout_bytes):
 t=tooldata(status);r=tooldata(log)
 need(t["job_id"]==r["job_id"]==job and t["state"]=="succeeded" and t["exit_code"]==0
  and t["output_complete"] and t["output_durable"] and t["terminal_publication_confirmed"]
  and not t["timed_out"] and not t["cancelled"],"actual independently obtained prerequisite terminal")
 for name,size in (("stdout",stdout_bytes),("stderr",0)):
  row=r[name];raw=row["text"].encode()
  need(row["offset"]==0 and row["next_offset"]==row["size"]==len(raw)==size and row["eof"]
   and bytes.fromhex(row["bytes_hex"])==raw and t["log_bytes"][name]["stored"]==size
   and not t["log_truncated"][name] and t["log_synced"][name],"entire authoritative prerequisite log")
 return r["stdout"]["text"]
def emit(value):print(json.dumps(value,sort_keys=True),flush=True)
def main(expected_execution_contract_sha256):
 global NATIVE,BUILDS
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"isolated pure controller interpreter")
 OUT.mkdir(exist_ok=False);logs=OUT/"logs";logs.mkdir();processes=[];stage_name="actual-prerequisite-admission"
 env={k:v for k,v in os.environ.items() if not k.startswith("HEPTA_")};env.update(ENV)
 need(not any(k.startswith("HEPTA_") for k in env),"child environment excludes ambient HEPTA overrides")
 def execute(label,argv,timeout):
  nonlocal stage_name
  stage_name=label;unchanged();argv=[str(x) for x in argv]
  stdout=logs/(label+".stdout");stderr=logs/(label+".stderr")
  emit(dict(stage=label,status="RUNNING"));started=time.monotonic();timed_out=False;process=None
  with stdout.open("xb") as out,stderr.open("xb") as err:
   process=subprocess.Popen(argv,cwd=R,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=err,start_new_session=True)
   try:code=process.wait(timeout=timeout)
   except subprocess.TimeoutExpired:
    timed_out=True
    try:os.killpg(process.pid,signal.SIGTERM)
    except ProcessLookupError:pass
    try:code=process.wait(timeout=10)
    except subprocess.TimeoutExpired:
     try:os.killpg(process.pid,signal.SIGKILL)
     except ProcessLookupError:pass
     code=process.wait()
  row=dict(name=label,argv=argv,cwd=str(R),pid=process.pid,exit_code=code,timed_out=timed_out,timeout_seconds=timeout,
   seconds=time.monotonic()-started,stdout_EOF=True,stderr_EOF=True,stdout_bytes=stdout.stat().st_size,stderr_bytes=stderr.stat().st_size,
   stdout_sha256=sha(read(stdout)),stderr_sha256=sha(read(stderr)),fixed_environment=ENV,ambient_HEPTA_overrides_excluded=True)
  processes.append(row);save(logs/(label+".process.json"),row);emit(row)
  need(not timed_out and code==0,"complete original execution stage failed: "+label);unchanged()
 try:
  bind(Path(__file__).resolve())
  admission_path=Path(__file__).resolve().parent/"admission.py"
  admission_raw=bind(admission_path,"1c71050ec8f7aaa8a8df5a3277773f98376248560222c1c6bb0801873b04d327")
  admission_spec=importlib.util.spec_from_file_location("exact1247_expm_explicit_cold_admission",admission_path)
  admission=importlib.util.module_from_spec(admission_spec);sys.modules[admission_spec.name]=admission
  exec(compile(admission_raw,str(admission_path),"exec",dont_inherit=True,optimize=0),admission.__dict__)
  admission.verify_framework(bind,expected_execution_contract_sha256)
  prereq=json.loads(bind(PREREQUISITES,PREREQUISITE_SHA))
  source_log=authority(prereq["source20_actual_status"],prereq["source20_actual_complete_log"],"1a26348159f-10ced-6bcc",885)
  need(json.loads(source_log)["contract_sha256"]=="84312e51c5cd1dc2c8147d19114a95b84d4201189f778110319908d567c7c32f",
   "original20 qualifier source success retained only as framework evidence")
  target_source=B/"expm1-preserve1104-batch4080-source-v1"
  target_status=json.loads(bind(target_source/"authoritative-terminal.json","c6c51c4bcc86df7571b84a3c245eab5fb88d8e13ddc88e0a7d2a5b83736df84a"))
  target_output=json.loads(bind(target_source/"authoritative-output.json","615ae5e8c364988c5c35028820f56bbac6c629bd050e62cb3b13634c581f04fa"))
  authority(target_status,target_output,"1a2638fd101-10ced-722e",491)
  target_source_report=json.loads(bind(target_source/"controls/report.json","e82268a823aaf09eb1803282d41b91531b807a7496858f984b9c0d60a7234388"))
  need(target_source_report["status"]=="PASS_EXACT_ORIGINAL_NATIVE255_SCOPE_SOURCE_ONLY"
   and target_source_report["source_contract_sha256"]=="58d0ccf69ee32f2f08f158190098825c70aead35423eb694c543d0beb860eb20"
   and target_source_report["source_controls"]==38 and target_source_report["complete_reader_inverse"]
   and target_source_report["complete_original_per_case_call_AST_equal"]
   and not target_source_report["native_executed"] and not target_source_report["Torch_executed"],
   "complete original16 scope SOURCE gate")
  target_contract=json.loads(bind(TARGET/"source-contract.json",TARGET_CONTRACT))
  for name,pin in target_contract["local_inputs"].items():bind(TARGET/name,pin)
  need(target_contract["candidate_source_sha256"]==SOURCE and target_contract["indices"]==list(range(4080,4096))
   and target_contract["gradient_cases"]==16 and target_contract["native_processes"]==1,
   "one exact same-process original native255 batch")
  stage_name="actual-source99b4-and-unique-cold9992-admission"
  save(OUT/"dependency.json",dict(cold_job_id=COLD_JOB,cold_directory=str(COLD_ROOT),wait_seconds=WAIT_SECONDS,
   expected_source_sha256=SOURCE,expected_project_sha256=NATIVE_PROJECT,expected_contract_sha256=NATIVE_CONTRACT,
   expected_candidate_verifier_project_sha256=admission.BRIDGE_PROJECT,
   expected_candidate_verifier_contract_sha256=admission.BRIDGE_CONTRACT,
   native_started=False,automatic_retry=False))
  emit(dict(stage=stage_name,status="READING_COMPLETED_ORIGINAL_AUTHORITY",job_id=COLD_JOB,native_started=False))
  admitted=admission.admit(bind);cold=admitted["pair"]
  NATIVE=cold["native_sha256"];BUILDS=tuple(cold["build_sha256"])
  need(admitted["chain"]["project_sha256"]==NATIVE_PROJECT
   and admitted["chain"]["source_contract_sha256"]==NATIVE_CONTRACT
   and admitted["chain"]["source_sha256"]==SOURCE
   and admitted["chain"]["build_sha256"]==list(BUILDS),
   "actual math cold identity is distinct from the complete source verifier bridge")
  save(OUT/"actual-prerequisite-admission.json",{key:value for key,value in admitted.items() if key not in ("chain","pair")})
  for row in prereq["reports"]:
   raw=bind(row["path"],row["sha256"]);need(raw==row["text"].encode() and len(raw)==row["bytes"],"entire actual prerequisite reports")
  review=prereq["static_review"]
  need(bind(review["path"],"fa2dc106cc9e77b3b70932180996a852dce9d33f784abc7d9f9d7289db3b6db5")==review["text"].encode(),"whole independent interface review")
  need(cold["native_sha256"]==NATIVE and cold["build_sha256"]==list(BUILDS),
   "complete actual pair and both immutable physical builds already independently reread")
  contract=json.loads(bind(T/"source-contract.json",CONTRACT))
  need(contract["candidate_source_sha256"]==SOURCE and contract["candidate_functions"]==1247
   and contract["cases"]==6394 and contract["gradient_cases"]==6321 and contract["lifecycle_cases"]==42,"entire original fixed qualification scope")
  for name,pin in contract["local_inputs"].items():bind(T/name,pin)
  for name,pin in contract["shared_sources"].items():bind(R/name,pin)
  need({p.relative_to(T).as_posix() for p in T.rglob("*") if p.is_file()}==set(contract["local_inputs"])|{"source-contract.json"},"entire frozen20 production directory")
  bind(T/"qualify.py",QUALIFIER);bind(T/"read_record.py",READER)
  for p in (POOL/"oracle/bin/python",POOL/"python-base/bin/python3.12"):bind(p.resolve(strict=True))
  disk=os.statvfs(B);mem={line.split(":",1)[0]:int(line.split(":",1)[1].split()[0])*1024 for line in Path("/proc/meminfo").read_text().splitlines()}
  resources=dict(available_disk_bytes=disk.f_bavail*disk.f_frsize,available_memory_bytes=mem["MemAvailable"],
   available_cpu_count=len(os.sched_getaffinity(0)),hardware_snapshot_unix_ms=tooldata(prereq["hardware"])["sampled_at_unix_ms"],
   unique_output=str(OUT),strict_oracle_lock=str(POOL/"strict-oracle.lock"))
  save(OUT/"resource-admission.json",resources)
  need(resources["available_disk_bytes"]>=16*1024**3 and resources["available_memory_bytes"]>=8*1024**3
   and resources["available_cpu_count"]>=2,"resources for one native child at a time and full physical evidence")
  native_argv=[POOL/"oracle/bin/python","-I","-B",T/"qualify.py","--build",COLD/"native-1","--second-build",COLD/"native-2",
   "--output",OUT/"native","--oracle-lock",POOL/"strict-oracle.lock","--reference-directory",B/"expm1-native-draft-v1/reference-execution-v1",
   "--expected-first-build-sha256",BUILDS[0],"--expected-second-build-sha256",BUILDS[1],
   "--expected-qualifier-sha256",QUALIFIER,"--expected-source-contract-sha256",CONTRACT]
  save(OUT/"execution-plan.json",dict(schema="heptatorch.expm1.full-native6394-and42.plan.v1",native_argv=[str(x) for x in native_argv],
   fixed_environment=ENV,excluded_ambient_override_keys=sorted(k for k in os.environ if k.startswith("HEPTA_")),
   all_original_cases=6394,gradient_cases=6321,lifecycle_cases=42,native_children=401,cold_reexecution=False,automatic_retry=False,
   actual_prerequisites_sha256=PREREQUISITE_SHA,source_sha256=SOURCE,native_sha256=NATIVE,qualification_source_contract_sha256=CONTRACT))
  save(OUT/"controller-inputs.json",{str(p):dict(sha256=v[0],bytes=v[1],mode=v[2]) for p,v in watched.items()})
  target_argv=list(native_argv)
  target_argv[3]=TARGET/"qualify.py"
  target_argv[target_argv.index("--output")+1]=OUT/"target-native255"
  target_argv.extend(("--expected-target-sha256",TARGET_QUALIFIER,
   "--expected-target-contract-sha256",TARGET_CONTRACT))
  execute("original-native255-cases4080-to4095",target_argv,14400)
  target_raw=bind(OUT/"target-native255/report.json");target=json.loads(target_raw)
  need(target["status"]=="PASS_ORIGINAL_NATIVE255_CASES4080_TO4095"
   and target["source_sha256"]==SOURCE and target["native_sha256"]==NATIVE
   and target["target_source_contract_sha256"]==TARGET_CONTRACT
   and target["indices"]==list(range(4080,4096)) and target["cases"]==target["gradient_cases"]==16
   and target["first_backwards"]==target["repeat_backwards"]==16
   and target["native_processes"]==1 and target["lifecycle_cases"]==0
   and not target["full6394_and42_native_qualification_claimed"],
   "all original native255 inputs and repeated backwards succeed before full qualification")
  target_pure_argv=[POOL/"python-base/bin/python3.12","-I","-S","-B",TARGET/"read_record.py",
   "--directory",OUT/"target-native255","--output",OUT/"target-native255-pure",
   "--expected-report-sha256",sha(target_raw),"--expected-reader-sha256",TARGET_READER,
   "--expected-target-contract-sha256",TARGET_CONTRACT]
  execute("original-native255-complete-pure",target_pure_argv,14400)
  target_pure_raw=bind(OUT/"target-native255-pure/report.json");target_pure=json.loads(target_pure_raw)
  need(target_pure["status"]=="PASS_ORIGINAL_NATIVE255_ALL16_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY"
   and target_pure["source_sha256"]==SOURCE and target_pure["native_sha256"]==NATIVE
   and target_pure["native_report_sha256"]==sha(target_raw)
   and target_pure["cases"]==target_pure["first_backwards"]==target_pure["repeat_backwards"]==16
   and target_pure["native_processes"]==1 and target_pure["lifecycle_cases"]==0
   and target_pure["complete_numerical_checks"]==target["numerical_checks"]
   and target_pure["all_original_requests_responses_and_owner_bytes_consumed"]
   and target_pure["complete_execution_directory_verified"]
   and not target_pure["native_executed_by_reader"] and not target_pure["Torch_executed_by_reader"],
   "all16 numerical predicates and every original target physical byte replayed")
  execute("complete-original6394-and42-native",native_argv,28800)
  native_raw=bind(OUT/"native/report.json");native=json.loads(native_raw)
  exact=dict(cases=6394,gradient_cases=6321,no_gradient_cases=73,first_backwards=6321,repeat_backwards=6321,lifecycle_cases=42,
   lifecycle_successful_backwards=35,lifecycle_backward_refusals=21,extra_freed_saved_engine_diagnostics=7,
   stale_handle_refusals=42,matrix_and_lifecycle_backward_commands=12705,native_processes=401)
  need(native["status"]=="PASS_ALL6394_EXACT_EXPM1_ROWS_AND42_LIFECYCLE_ROLES" and native["source_sha256"]==SOURCE and native["native_sha256"]==NATIVE
   and native["source_contract_sha256"]==CONTRACT and native["native_executed"] and native["Torch_executed"]
   and all(native[k]==v for k,v in exact.items()) and native["raw_F32_words_exact"]
   and native["finite_relative_tolerance"]==native["finite_absolute_tolerance"]==0,"entire original native matrix and lifecycle completed")
  pure_argv=[POOL/"python-base/bin/python3.12","-I","-S","-B",T/"read_record.py","--directory",OUT/"native","--output",OUT/"pure",
   "--expected-report-sha256",sha(native_raw),"--expected-reader-sha256",READER]
  execute("complete-original6436-pure-readback",pure_argv,21600)
  pure_raw=bind(OUT/"pure/report.json");pure=json.loads(pure_raw)
  need(pure["status"]=="PASS_ALL6436_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY" and pure["source_sha256"]==SOURCE and pure["native_sha256"]==NATIVE
   and pure["native_report_sha256"]==sha(native_raw) and all(pure[k]==v for k,v in exact.items())
   and pure["complete_numerical_checks"]==native["numerical_checks"] and pure["all_original_requests_responses_and_owner_bytes_consumed"]
   and pure["complete_execution_directory_verified"] and not pure["native_executed_by_reader"] and not pure["Torch_executed_by_reader"],"entire pure numerical and physical requalification")
  unchanged()
  result=dict(schema="heptatorch.expm1-preserve.original-native255-then6394-lifecycle42-and-pure.v1",
   repaired_cold_job_id=COLD_JOB,repaired_cold_report_sha256=sha(read(COLD/"report.json")),
   target_native_report_sha256=sha(target_raw),target_pure_report_sha256=sha(target_pure_raw),
   target_indices=list(range(4080,4096)),target_cases=16,target_native_children=1,
   status="PASS_ORIGINAL6394_EXPM1_AND42_LIFECYCLE_WITH_COMPLETE_PURE_REPLAY",source_sha256=SOURCE,native_sha256=NATIVE,functions=1247,
   qualification_source_contract_sha256=CONTRACT,**exact,native_report_sha256=sha(native_raw),pure_report_sha256=sha(pure_raw),
   frames=pure["frames"],physical_owner_files=pure["physical_owner_files"],physical_owner_bytes=pure["physical_owner_bytes"],
   numerical_checks=native["numerical_checks"],processes=processes,actual_prerequisites_sha256=PREREQUISITE_SHA,
   all_controller_inputs_unchanged=True,original_full_reference_observations_unchanged=True,
   native_direct_gradient_metadata_or_object_alias_observed=False,cold_reexecuted=False,automatic_retry=False,
   original_failure_records_overwritten=False,qualification_of_other_candidates_transferred=False,full_pytorch_rewrite_complete=False)
  save(OUT/"report.json",result);emit(result)
 except BaseException:
  save(OUT/"failure.json",dict(status="FAIL",stage=stage_name,traceback=traceback.format_exc(),processes=processes,
   automatic_retry=False,partial_run_qualified=False,original_failure_records_overwritten=False));raise
if __name__=="__main__":
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--expected-execution-contract-sha256",required=True)
 main(parser.parse_args().expected_execution_contract_sha256)
