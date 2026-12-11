#!/usr/bin/env python3
"""Await the only repaired cold pair and original native255 PASS, then four fixed C/F resources and pure."""
from pathlib import Path
import hashlib,json,os,signal,stat,subprocess,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
T=R/"tools/current_runtime/expm1_f32_preserve_resource_v1"
TARGET=T.parent/"expm1_f32_preserve_batch4080"
COLD=B/"expm1-preserve1104-cold-v1"
COLD_JOB="1a263850030-10ced-7146"
OUT=B/"expm1-preserve-four-c-f-resource-native-v1"
MAIN=B/"expm1-preserve-native255-then6394-and42-v1"
RESOURCE_REFERENCE="9ba7c3d37a61a771079f590e7de87d346485335e96a6eebf3aacc8ce37b257c9"
TARGET_CONTRACT="58d0ccf69ee32f2f08f158190098825c70aead35423eb694c543d0beb860eb20"
TARGET_QUALIFIER="47a5bb754885bfddc6a0277f8ef06fc43e826258235e27b5532742e8afdfd6e7"
TARGET_READER="ee192431fb22e43b47334f571dd64d0395f4533e3970040bb67349ee31b59aff"
NATIVE_PROJECT="2c4994f783be7e3fce251e26814806b73e670e893b81f5b21cce56fdfe507214"
NATIVE_CONTRACT="e63dcefb89d558aac18adbea29ee58d117e1a4590cb42d26b0a88aa9b4f2c43e"
WAIT_SECONDS=21600
POOL=B/"native-activation-oracle-v1"
PREREQUISITES=B/"continuation-inputs/expm1-native6394-actual-prerequisites-v1.json"
PREREQUISITE_SHA="9ee35dfea8255400fc0b09c0761b0149bbe8a3f7f41fe60584b1c8cab4d93efd"
SOURCE="649ecc98f4077218d774096e7860e5e7669db6ade4c4a55d2478d9b01177ffdb"
NATIVE=None
CONTRACT="31fca6ff28f7d7370f64aa0739c42ec546dcdba382836697c5a252ac437d281f"
QUALIFIER="3110a49de900d8cadb87d73ecabda211d82473f1d9784e5ebb43426ac5cedd8e"
READER="3af15faf0cf20e50df7304d23c9371642259ce36372d195b665924282682567a"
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
def main():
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
  bind(Path(__file__).resolve());prereq=json.loads(bind(PREREQUISITES,PREREQUISITE_SHA))
  source_log=authority(prereq["source20_actual_status"],prereq["source20_actual_complete_log"],"1a26348159f-10ced-6bcc",885)
  need(json.loads(source_log)["contract_sha256"]=="84312e51c5cd1dc2c8147d19114a95b84d4201189f778110319908d567c7c32f",
   "original20 qualifier source success retained only as framework evidence")
  target_source=B/"expm1-preserve1104-batch4080-source-v1"
  target_status=json.loads(bind(target_source/"authoritative-terminal.json","c6c51c4bcc86df7571b84a3c245eab5fb88d8e13ddc88e0a7d2a5b83736df84a"))
  target_output=json.loads(bind(target_source/"authoritative-output.json","615ae5e8c364988c5c35028820f56bbac6c629bd050e62cb3b13634c581f04fa"))
  authority(target_status,target_output,"1a2638fd101-10ced-722e",491)
  target_source_report=json.loads(bind(target_source/"controls/report.json","e82268a823aaf09eb1803282d41b91531b807a7496858f984b9c0d60a7234388"))
  need(target_source_report["status"]=="PASS_EXACT_ORIGINAL_NATIVE255_SCOPE_SOURCE_ONLY"
   and target_source_report["source_contract_sha256"]==TARGET_CONTRACT
   and target_source_report["source_controls"]==38 and target_source_report["complete_reader_inverse"]
   and target_source_report["complete_original_per_case_call_AST_equal"]
   and not target_source_report["native_executed"] and not target_source_report["Torch_executed"],
   "complete original16 scope SOURCE gate")
  target_contract=json.loads(bind(TARGET/"source-contract.json",TARGET_CONTRACT))
  for name,pin in target_contract["local_inputs"].items():bind(TARGET/name,pin)
  need(target_contract["candidate_source_sha256"]==SOURCE and target_contract["indices"]==list(range(4080,4096))
   and target_contract["gradient_cases"]==16 and target_contract["native_processes"]==1,
   "one exact same-process original native255 batch")
  resource_source=B/"expm1-preserve-resource-source-v1"
  resource_status=json.loads(bind(resource_source/"authoritative-terminal.json","738089996fb1767fdd541d2d5fbf2a2bd431ed2609cb15e65064892db850e4d7"))
  resource_output=json.loads(bind(resource_source/"authoritative-output.json","8806497b1d7d1fc0fa59b032900de4a406db63ea477bccc308dd0ce16f8b76d7"))
  authority(resource_status,resource_output,"1a263a9f7e6-10ced-7416",1489)
  resource_source_report=json.loads(bind(resource_source/"report.json","c25b7040991dd669a03a12b7fa6fd465271173ab813b9e313b0f2cf9dd7d1b4b"))
  need(resource_source_report["status"]=="PASS_FOUR_EXPM_RESOURCE_SOURCE_ONLY"
   and resource_source_report["source_contract_sha256"]==CONTRACT and resource_source_report["source_controls_count"]==99
   and resource_source_report["qualifier_sha256"]==QUALIFIER and resource_source_report["reader_sha256"]==READER
   and resource_source_report["fixed_resource_reference_report_sha256"]==RESOURCE_REFERENCE
   and not resource_source_report["native_executed"] and not resource_source_report["Torch_executed"]
   and not resource_source_report["resource_limits_changed"],"actual complete independent resource SOURCE gate")
  refdir=B/"expm1-preserve-resource-reference-v1"
  ref_status=json.loads(bind(refdir/"authoritative-terminal.json","222de1165e377c8eaa4557da94ecb0b18548b816e792fbebf30fd86eaf4e5be1"))
  ref_output=json.loads(bind(refdir/"authoritative-output.json","07f442de110c52ba297f15e98f6b44882bf76bccff8f7f37c99ac345a727aef5"))
  authority(ref_status,ref_output,"1a263a02d5e-10ced-7368",1047)
  reference=json.loads(bind(refdir/"reference/report.json",RESOURCE_REFERENCE))
  need(reference["status"]=="PASS_FOUR_DECLARED_C_F_RESOURCE_REFERENCES_ONLY"
   and reference["resource_cases"]==4 and not reference["native_executed"] and not reference["resource_limits_changed"],
   "all four real fixed references, without old native or OOM qualification")
  stage_name="waiting-unique-repaired-cold-authority"
  save(OUT/"dependency.json",dict(cold_job_id=COLD_JOB,cold_directory=str(COLD),wait_seconds=WAIT_SECONDS,
   expected_source_sha256=SOURCE,expected_project_sha256=NATIVE_PROJECT,expected_contract_sha256=NATIVE_CONTRACT,
   native_started=False,automatic_retry=False))
  emit(dict(stage=stage_name,status="WAITING",job_id=COLD_JOB,native_started=False))
  deadline=time.monotonic()+WAIT_SECONDS
  while True:
   need(not (COLD/"failure.json").exists(),"unique repaired cold failed; native not started")
   if (COLD/"authoritative-terminal.json").exists():
    cold_status=json.loads(bind(COLD/"authoritative-terminal.json"))
    terminal=tooldata(cold_status)
    need(terminal["job_id"]==COLD_JOB and terminal["state"]=="succeeded" and terminal["exit_code"]==0
     and terminal["output_complete"] and terminal["output_durable"] and terminal["terminal_publication_confirmed"]
     and not terminal["cancelled"] and not terminal["timed_out"],
     "only original actual successful repaired cold authority")
    if (COLD/"authoritative-output.json").exists():break
   need(time.monotonic()<deadline,"unique cold dependency timed out without fallback")
   time.sleep(10)
  cold_output=json.loads(bind(COLD/"authoritative-output.json"))
  cold_log=authority(cold_status,cold_output,COLD_JOB,terminal["log_bytes"]["stdout"]["stored"])
  cold=json.loads(bind(COLD/"report.json"))
  NATIVE=cold["native_sha256"];BUILDS=tuple(cold["build_sha256"])
  need(type(NATIVE) is str and len(NATIVE)==64 and all(x in "0123456789abcdef" for x in NATIVE)
   and len(BUILDS)==2 and all(type(v) is str and len(v)==64 and all(x in "0123456789abcdef" for x in v) for v in BUILDS),
   "actual complete image and both build SHA256 values")
  need(json.loads(cold_log.splitlines()[-1])["native_sha256"]==NATIVE,
   "original successful actual cold stdout binds the new image")
  need(cold["status"]=="PASS_TWO_COLD_BUILDS_ONLY" and cold["source_sha256"]==SOURCE and cold["native_sha256"]==NATIVE
   and cold["project_sha256"]==NATIVE_PROJECT and cold["source_contract_sha256"]==NATIVE_CONTRACT
   and cold["functions"]==1104 and cold["units"]==23 and cold["complete_source_inputs"]==808
   and cold["inherited111_executions"]==1 and cold["total_source_corrupted_candidates"]==382
   and cold["total_source_production_refusals"]==764 and cold["build_sha256"]==list(BUILDS)
   and not cold["objects_reused"] and not cold["native_runtime_executed"] and not cold["numerical_qualification_transferred"],
   "complete actual repaired two-cold admission, no old image fallback")
  fresh=json.loads(bind(COLD/"source-readback.json",cold["full_source_readback_sha256"]))
  need(fresh["status"]=="PASS_FRESH_COMPLETE_SOURCE_ONLY" and fresh["source_sha256"]==SOURCE
   and fresh["functions"]==1104 and fresh["complete_source_files"]==808
   and fresh["source_proof"]["whole_actual_to_original800_source_chain_verified"]
   and not fresh["native_executed"],"fresh entire repaired source-to800 inverse")
  for spelling,row in fresh["full_source_inputs"].items():
   need(len(bind(spelling,row["sha256"]))==row["bytes"],
    "every actual full source body from this cold chain")
  for row in prereq["reports"]:
   raw=bind(row["path"],row["sha256"]);need(raw==row["text"].encode() and len(raw)==row["bytes"],"entire actual prerequisite reports")
  review=prereq["static_review"]
  need(bind(review["path"],"fa2dc106cc9e77b3b70932180996a852dce9d33f784abc7d9f9d7289db3b6db5")==review["text"].encode(),"whole independent interface review")
  for i,pin in enumerate(BUILDS,1):bind(COLD/("native-"+str(i))/"build.json",pin)
  for row in cold["full_byte_comparisons"]:
   paths=[COLD/n/row["name"] for n in ("native-1","native-2")]
   pair=[bind(p,row["sha256"]) for p in paths]
   need(pair[0]==pair[1] and len(pair[0])==row["bytes"] and row["complete_bytes_equal"] and row["independent_file_identity"]
    and (paths[0].stat().st_dev,paths[0].stat().st_ino)!=(paths[1].stat().st_dev,paths[1].stat().st_ino),"entire independent physical cold artifact")
  need(len(cold["full_byte_comparisons"])==48,"all23 source units and objects plus source and executable")
  for row in cold["processes"]:
   need(row["exit_code"]==0 and not row["timed_out"] and row["stdout_EOF"] and row["stderr_EOF"],"all original cold stages succeeded")
   for name in ("stdout","stderr"):
    raw=bind(COLD/"logs"/(row["name"]+"."+name),row[name+"_sha256"])
    need(len(raw)==row[name+"_bytes"],"complete original cold subprocess output")
  contract=json.loads(bind(T/"source-contract.json",CONTRACT))
  need(contract["native_source_sha256"]==SOURCE and contract["native_sha256"] is None and contract["functions"]==1104
   and contract["operators"]==["expm1"] and contract["labels"]==["C","F"] and contract["resource_cases_per_operator"]==4
   and contract["external_actual_native_sha256_required"] and contract["fixed_capacity_algorithm_unchanged"]
   and not contract["budget_adaptive_retries_allowed"] and contract["original_6394_and42_gate_unchanged"]
   and contract["fixed_resource_reference_report_sha256"]==RESOURCE_REFERENCE,
   "all and only four declared fixed-window resources on the separately admitted actual image")
  for name,pin in contract["local_inputs"].items():bind(T/name,pin)
  need({p.relative_to(T).as_posix() for p in T.rglob("*") if p.is_file()}==set(contract["local_inputs"])|{"source-contract.json"},
   "entire frozen13 resource production directory")
  bind(T/"qualify.py",QUALIFIER);bind(T/"read_record.py",READER)
  stage_name="waiting-original-native255-actual-and-pure"
  emit(dict(stage=stage_name,status="WAITING",native_started=False,original_indices=list(range(4080,4096))))
  deadline=time.monotonic()+WAIT_SECONDS
  while not all((MAIN/name).exists() for name in ("target-native255/report.json","target-native255-pure/report.json",
   "logs/original-native255-cases4080-to4095.process.json","logs/original-native255-complete-pure.process.json")):
   need(not (MAIN/"failure.json").exists(),"original native255 prerequisite failed; no resource execution")
   need(time.monotonic()<deadline,"original native255 prerequisite timeout; no fallback")
   time.sleep(10)
  target_raw=bind(MAIN/"target-native255/report.json");target=json.loads(target_raw)
  target_pure_raw=bind(MAIN/"target-native255-pure/report.json");target_pure=json.loads(target_pure_raw)
  need(target["status"]=="PASS_ORIGINAL_NATIVE255_CASES4080_TO4095"
   and target["source_sha256"]==SOURCE and target["native_sha256"]==NATIVE
   and target["target_source_contract_sha256"]==TARGET_CONTRACT
   and target["indices"]==list(range(4080,4096)) and target["cases"]==target["gradient_cases"]==16
   and target["first_backwards"]==target["repeat_backwards"]==16 and target["native_processes"]==1
   and target["lifecycle_cases"]==0 and not target["full6394_and42_native_qualification_claimed"],
   "exact original same-process native255 sixteen cases truly passed on this image")
  need(target_pure["status"]=="PASS_ORIGINAL_NATIVE255_ALL16_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY"
   and target_pure["source_sha256"]==SOURCE and target_pure["native_sha256"]==NATIVE
   and target_pure["native_report_sha256"]==sha(target_raw)
   and target_pure["cases"]==target_pure["first_backwards"]==target_pure["repeat_backwards"]==16
   and target_pure["native_processes"]==1 and target_pure["lifecycle_cases"]==0
   and target_pure["complete_numerical_checks"]==target["numerical_checks"]
   and target_pure["all_original_requests_responses_and_owner_bytes_consumed"]
   and target_pure["complete_execution_directory_verified"]
   and not target_pure["native_executed_by_reader"] and not target_pure["Torch_executed_by_reader"],
   "all original native255 predicates and complete physical replay precede new OOM scope")
  for label in ("original-native255-cases4080-to4095","original-native255-complete-pure"):
   row=json.loads(bind(MAIN/"logs"/(label+".process.json")))
   need(row["name"]==label and row["exit_code"]==0 and not row["timed_out"]
    and row["stdout_EOF"] and row["stderr_EOF"],"actual complete original native255 child terminal")
   for stream in ("stdout","stderr"):
    raw=bind(MAIN/"logs"/(label+"."+stream),row[stream+"_sha256"])
    need(len(raw)==row[stream+"_bytes"],"all original native255 actual child logs")
  for p in (POOL/"oracle/bin/python",POOL/"python-base/bin/python3.12"):bind(p.resolve(strict=True))
  disk=os.statvfs(B);mem={line.split(":",1)[0]:int(line.split(":",1)[1].split()[0])*1024 for line in Path("/proc/meminfo").read_text().splitlines()}
  resources=dict(available_disk_bytes=disk.f_bavail*disk.f_frsize,available_memory_bytes=mem["MemAvailable"],
   available_cpu_count=len(os.sched_getaffinity(0)),hardware_snapshot_unix_ms=tooldata(prereq["hardware"])["sampled_at_unix_ms"],
   unique_output=str(OUT),strict_oracle_lock=str(POOL/"strict-oracle.lock"))
  save(OUT/"resource-admission.json",resources)
  need(resources["available_disk_bytes"]>=16*1024**3 and resources["available_memory_bytes"]>=8*1024**3
   and resources["available_cpu_count"]>=2,"resources for one native child at a time and full physical evidence")
  native_argv=[POOL/"oracle/bin/python","-I","-B",T/"qualify.py","--operator","expm1",
   "--build",COLD/"native-1","--second-build",COLD/"native-2","--output",OUT/"native",
   "--oracle-lock",POOL/"strict-oracle.lock","--reference-directory",B/"expm1-native-draft-v1/reference-execution-v1",
   "--resource-reference-directory",B/"expm1-preserve-resource-reference-v1/reference",
   "--expected-first-build-sha256",BUILDS[0],"--expected-second-build-sha256",BUILDS[1],
   "--expected-native-sha256",NATIVE,"--expected-qualifier-sha256",QUALIFIER,
   "--expected-fixture-contract-sha256",CONTRACT,"--expected-resource-reference-sha256",RESOURCE_REFERENCE]
  save(OUT/"execution-plan.json",dict(schema="heptatorch.expm1-preserve.four-c-f-resources.plan.v1",
   native_argv=[str(x) for x in native_argv],fixed_environment=ENV,
   excluded_ambient_override_keys=sorted(k for k in os.environ if k.startswith("HEPTA_")),
   resource_cases=4,labels=["C","F"],directions=["forward","backward"],native_children=4,
   original_native255_actual_report_sha256=sha(target_raw),original_native255_pure_report_sha256=sha(target_pure_raw),
   source_sha256=SOURCE,native_sha256=NATIVE,source_contract_sha256=CONTRACT,
   actual_prerequisites_sha256=PREREQUISITE_SHA,cold_reexecution=False,automatic_retry=False,
   full6394_or42_qualification_transferred=False,fixed_capacity_algorithm_unchanged=True,budget_adaptive_retries_allowed=False))
  save(OUT/"controller-inputs.json",{str(p):dict(sha256=v[0],bytes=v[1],mode=v[2]) for p,v in watched.items()})
  execute("four-fixed-C-F-forward-backward-resources-native",native_argv,14400)
  native_raw=bind(OUT/"native/report.json");native=json.loads(native_raw)
  need(native["status"]=="PASS_FOUR_EXPM1_C_F_CAPACITY_RESOURCE_CASES_ONLY"
   and native["source_sha256"]==SOURCE and native["native_sha256"]==NATIVE and native["functions"]==1104
   and native["fixture_contract_sha256"]==CONTRACT and native["qualifier_sha256"]==QUALIFIER
   and native["resource_cases"]==native["native_processes"]==4 and native["operator"]=="expm1"
   and native["roles"]==["forward:C","backward:C","forward:F","backward:F"]
   and native["resource_reference_report_sha256"]==RESOURCE_REFERENCE
   and native["fixed_capacity_algorithm_unchanged"] and not native["budget_adaptive_retries_allowed"]
   and native["original_6394_and42_gate_unchanged"] and native["external_actual_native_sha256_required"]
   and native["original_loop128_and_successful_pressure_requirement_unchanged"]
   and native["original_whole_Owner_rollback_and_exact_recovery_predicates_unchanged"]
   and native["native_executed"] and native["Torch_executed"]
   and native["raw_F32_words_exact"] and native["relative_tolerance"]==native["absolute_tolerance"]==0
   and not native["main_matrix_rerun"] and not native["lifecycle_rerun"] and not native["rejection_matrix_rerun"]
   and not native["original_failed_qualification_reclassified"],"all four actual fixed resource roles with original exact recovery")
  pure_argv=[POOL/"python-base/bin/python3.12","-I","-S","-B",T/"read_record.py","--directory",OUT/"native","--output",OUT/"pure",
   "--expected-report-sha256",sha(native_raw),"--expected-reader-sha256",READER,
   "--expected-fixture-contract-sha256",CONTRACT,"--expected-native-sha256",NATIVE,
   "--expected-resource-reference-sha256",RESOURCE_REFERENCE]
  execute("four-fixed-C-F-resources-complete-pure",pure_argv,14400)
  pure_raw=bind(OUT/"pure/report.json");pure=json.loads(pure_raw)
  need(pure["status"]=="PASS_FOUR_EXPM1_C_F_CAPACITY_RESOURCE_CASES_AND_COMPLETE_PHYSICAL_REPLAY_ONLY"
   and pure["source_sha256"]==SOURCE and pure["native_sha256"]==NATIVE and pure["functions"]==1104
   and pure["native_report_sha256"]==sha(native_raw) and pure["fixture_contract_sha256"]==CONTRACT
   and pure["resource_cases"]==pure["native_processes"]==4 and pure["operator"]=="expm1"
   and pure["complete_numerical_checks"]==native["numerical_checks"]
   and pure["all_original_requests_responses_and_owners_consumed"] and pure["complete_execution_directory_verified"]
   and pure["complete_capacity_evidence_recomputed"] and pure["fixed_capacity_algorithm_unchanged"]
   and not pure["budget_adaptive_retries_allowed"] and not pure["native_executed_by_reader"]
   and not pure["Torch_executed_by_reader"],"all original resource predicates and every physical frame/Owner/capacity byte replayed")
  unchanged()
  result=dict(schema="heptatorch.expm1-preserve.four-c-f-resources-actual-and-pure.v1",
   status="PASS_FOUR_FIXED_C_F_RESOURCE_CASES_AND_COMPLETE_PHYSICAL_PURE",
   repaired_cold_job_id=COLD_JOB,repaired_cold_report_sha256=sha(read(COLD/"report.json")),
   target_native_report_sha256=sha(target_raw),target_pure_report_sha256=sha(target_pure_raw),
   source_sha256=SOURCE,native_sha256=NATIVE,functions=1104,resource_cases=4,native_processes=4,
   source_contract_sha256=CONTRACT,native_report_sha256=sha(native_raw),pure_report_sha256=sha(pure_raw),
   frames=pure["frames"],physical_owner_files=pure["physical_owner_files"],physical_owner_bytes=pure["physical_owner_bytes"],
   numerical_checks=native["numerical_checks"],processes=processes,actual_prerequisites_sha256=PREREQUISITE_SHA,
   all_controller_inputs_unchanged=True,fixed_original_resource_observations_unchanged=True,
   fixed_capacity_algorithm_unchanged=True,budget_adaptive_retries_allowed=False,
   cold_reexecuted=False,automatic_retry=False,original_failure_records_overwritten=False,
   qualification_of_other_candidates_transferred=False,full6394_or42_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(OUT/"report.json",result);emit(result)
 except BaseException:
  save(OUT/"failure.json",dict(status="FAIL",stage=stage_name,traceback=traceback.format_exc(),processes=processes,
   automatic_retry=False,partial_run_qualified=False,original_failure_records_overwritten=False));raise
if __name__=="__main__":main()
