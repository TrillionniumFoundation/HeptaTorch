#!/usr/bin/env python3
"""Fresh complete preserve-repaired Expm1104 and two independent native cold builds."""
from pathlib import Path
import hashlib,importlib.util,json,os,stat,subprocess,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
COMPONENT=T/"expm1_f32_preserve";OUT=B/"expm1-preserve1104-cold-v1"
FIXED=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858")
PARENT=B/"expm11104-independent-cold-v3/aggregate.hepta"
SOURCE="649ecc98f4077218d774096e7860e5e7669db6ade4c4a55d2478d9b01177ffdb"
PROJECT="2c4994f783be7e3fce251e26814806b73e670e893b81f5b21cce56fdfe507214"
CONTRACT="e63dcefb89d558aac18adbea29ee58d117e1a4590cb42d26b0a88aa9b4f2c43e"
BUILD="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
COMMON="4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER="761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,pin=None):
 p=Path(p);a=p.lstat()
 need(p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical regular single-link full input "+str(p))
 raw=p.read_bytes();z=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
 need(key(a)==key(z) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"complete stable identity "+str(p));return raw
watched={}
def bind(p,pin=None):
 p=Path(p);raw=read(p,pin);need(p not in watched or watched[p]==raw,"one bound physical identity");watched[p]=raw;return raw
def module(p,pin,name):
 raw=bind(p,pin);spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def save(p,v):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 raw=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with p.open("xb") as f:f.write(raw)
 need(p.read_bytes()==raw,"entire report write");return sha(raw)
def emit(v):print(json.dumps(v,sort_keys=True),flush=True)
def unchanged():
 need(all(read(p)==raw for p,raw in watched.items()),"every original whole input remains unchanged")
def main():
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and __debug__,"isolated unoptimized CPython3.12")
 OUT.mkdir(exist_ok=False);logs=OUT/"logs";logs.mkdir();processes=[];core=[sys.executable,"-I","-S","-B"];stage_name="initial-admission"
 def stage(label,argv,timeout):
  nonlocal stage_name
  stage_name=label;unchanged();argv=[str(x) for x in argv];stdout=logs/(label+".stdout");stderr=logs/(label+".stderr")
  emit(dict(stage=label,status="RUNNING"));started=time.monotonic();timed_out=False;code=None
  with stdout.open("xb") as out,stderr.open("xb") as err:
   try:child=subprocess.run(argv,cwd=R,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=timeout,check=False);code=child.returncode
   except subprocess.TimeoutExpired:timed_out=True
  row=dict(name=label,argv=argv,cwd=str(R),exit_code=code,timed_out=timed_out,timeout_seconds=timeout,
   seconds=time.monotonic()-started,stdout_EOF=True,stderr_EOF=True,stdout_bytes=stdout.stat().st_size,stderr_bytes=stderr.stat().st_size,
   stdout_sha256=sha(stdout.read_bytes()),stderr_sha256=sha(stderr.read_bytes()))
  processes.append(row);save(logs/(label+".process.json"),row);emit(row)
  need(not timed_out and code==0,"actual stage did not succeed: "+label);unchanged()
 try:
  disk=os.statvfs(B);mem={r.split(":",1)[0]:int(r.split(":",1)[1].split()[0])*1024 for r in Path("/proc/meminfo").read_text().splitlines()}
  resources=dict(available_disk_bytes=disk.f_bavail*disk.f_frsize,available_memory_bytes=mem["MemAvailable"],available_cpu_count=len(os.sched_getaffinity(0)),
   separate_output=str(OUT),Torch_processes_started=False,oracle_lock_needed=False)
  save(OUT/"resource-admission.json",resources)
  need(resources["available_disk_bytes"]>=16*1024**3 and resources["available_memory_bytes"]>=8*1024**3 and resources["available_cpu_count"]>=2,"actual independent cold-build resources")
  bind(Path(__file__).resolve());bind(COMPONENT/"source-contract.json",CONTRACT);p=module(COMPONENT/"project.py",PROJECT,"root_expm11104_frozen_project")
  parent=bind(PARENT,p.PARENT);candidate=p.apply_extension(parent)
  need(sha(candidate)==SOURCE and p.function_count()==1104,"whole frozen candidate")
  need(bind(B/"expm1-preserve1104-source-v1/formal-v1/sealed/aggregate.hepta",SOURCE)==candidate,"entire prior sealed source identity")
  prior=json.loads(bind(B/"expm1-preserve1104-source-v1/formal-v1/report.json","5a8e9171232ecfd3f3d56b5af473844ca5fd611a379e20b2cac4af41d64eda41"))
  authority=json.loads(bind(B/"expm1-preserve1104-source-v1/formal-v1/authoritative-terminal.json","26e1b900cc43d4605267046e1fa68a0eca49d9d9e31f2c29cdb68de821f0583a"))
  need(prior["status"]=="PASS_COMPLETE_PRESERVE_SOURCE_COMPILER_AND_ORIGINAL800_ONLY" and prior["source_sha256"]==SOURCE and prior["source_contract_sha256"]==CONTRACT
   and authority["job_id"]=="1a26379e046-10ced-7084" and authority["state"]=="succeeded" and authority["exit_code"]==0
   and authority["output_complete"] and authority["output_durable"] and not authority["timed_out"] and not authority["cancelled"],"original actually completed source admission")
  prior_seal_raw=bind(B/"expm1-preserve1104-source-v1/formal-v1/logs/complete-original800-source-seal.stdout","025c1afe1b3aca915d28bc77809a70dbb7485874f36c765de4d9c725f6916c54")
  prior_seal=json.loads(prior_seal_raw)
  need(next(row for row in prior["processes"] if row["name"]=="complete-original800-source-seal")["stdout_sha256"]==sha(prior_seal_raw)
   and prior_seal["status"]=="SEALED_SOURCE_ONLY" and prior_seal["source_sha256"]==SOURCE
   and prior_seal["source_contract_sha256"]==CONTRACT and prior_seal["functions"]==1104
   and prior_seal["original800_sha256"]=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
   and prior_seal["source_input_files"]==808,"entire actual original source-seal stdout and its original process binding")
  builder=module(T/"build.py",BUILD,"root_expm11104_frozen_build");bind(T/"partition.py",PARTITION)
  common=module(T/"unified_cpu/qualify.py",COMMON,"root_expm11104_frozen_build_reader")
  compiler=(FIXED/"inputs/stack-module-compiler").resolve(strict=True);linker=(FIXED/"inputs/generator-session-linker").resolve(strict=True)
  bind(compiler,COMPILER);bind(linker,LINKER);bind(Path(sys.executable).resolve(strict=True))
  fixed=bind(FIXED/"candidate/aggregate.hepta",p.FIXED858)
  parsed=builder.parse_source(candidate)
  need(parsed["functions"]==1104 and builder.LIMITS["parameters"]==16,"frozen generic parser and unchanged16-parameter limit")
  header=b"block expm1_negative_parameter_limit("+b",".join(("p"+str(i)+":u64").encode() for i in range(17))+b")\n"
  first=next(iter(parsed["definitions"].values()));needle=first[:first.index(b"\n")+1];damaged=candidate.replace(needle,needle+header,1)
  try:builder.parse_source(damaged)
  except ValueError as exc:need("block exceeds parameter limit" in str(exc),"original parser exact17-parameter refusal")
  else:raise AssertionError("original parser limit weakened")
  abi=module(p.base().HERE/"check_source_abi.py","643afb7161a93da58ca2a5dacc640da4eb213562d085c1296628f8188b7b4a11","root_expm11104_interfaces").observe(p,candidate)
  need(abi["calls"]==13 and len(abi["functions"])==1 and abi["functions"][0]["function"]==p.TARGET,"complete sole changed HIA interface domain")
  save(OUT/"parser-and-interface-admission.json",dict(source_sha256=SOURCE,functions=1104,blocks=parsed["blocks"],interfaces=abi,original17_parameter_control_refused=True,native_executed=False))
  stage_name="fresh-complete-original800-source-readback";emit(dict(stage=stage_name,status="RUNNING"));started=time.monotonic();source_inputs={}
  def source_bind(path,pin=None):
   path=Path(path);raw=bind(path,pin);need(path not in source_inputs or source_inputs[path]==raw,"entire frozen source identity");source_inputs[path]=raw;return raw
  original,proof=p.verify_source(candidate,source_bind)
  save(OUT/"source-readback-observation.json",dict(observed_source_input_count=len(source_inputs),
   expected_source_input_count=prior_seal["source_input_files"],original800_sha256=sha(original),
   source_proof=proof,full_source_inputs={str(path):dict(bytes=len(raw),sha256=sha(raw)) for path,raw in source_inputs.items()},
   prior_complete_source_seal_stdout_sha256=sha(prior_seal_raw),native_runtime_executed=False))
  need(proof["whole_actual_to_original800_source_chain_verified"] and proof["source_sha256"]==SOURCE
   and sha(original)=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c" and len(source_inputs)==prior_seal["source_input_files"]==808,"complete actual808 source inputs and exact original800 inverse")
  unchanged()
  source_report=dict(status="PASS_FRESH_COMPLETE_SOURCE_ONLY",source_sha256=SOURCE,functions=1104,complete_source_files=len(source_inputs),
   seconds=time.monotonic()-started,source_proof=proof,full_source_inputs={str(path):dict(bytes=len(raw),sha256=sha(raw)) for path,raw in source_inputs.items()},
   native_executed=False,numerical_qualification_transferred=False)
  save(OUT/"source-readback.json",source_report);emit({k:source_report[k] for k in ("status","source_sha256","functions","complete_source_files","seconds")})
  aggregate=OUT/"aggregate.hepta"
  with aggregate.open("xb") as f:f.write(candidate)
  bind(aggregate,SOURCE)
  snapshot=OUT/"input-snapshots";snapshot.mkdir();source_manifest={}
  for path,raw in list(watched.items()):
   h=sha(raw);dest=snapshot/h
   if dest.exists():need(dest.read_bytes()==raw,"whole repeated snapshot identity")
   else:
    with dest.open("xb") as f:f.write(raw)
   source_manifest[str(path)]=dict(bytes=len(raw),sha256=h,mode=stat.S_IMODE(path.lstat().st_mode),snapshot=str(dest))
  save(OUT/"complete-input-snapshot-manifest.json",source_manifest)
  stage("complete-expm1-preserve-local271-controls",[*core,COMPONENT/"source_controls.py","--parent-source",PARENT,"--output",OUT/"local-controls.json"],1800)
  local=json.loads(bind(OUT/"local-controls.json"))
  need(local["status"]=="PASS_EXPM1_PRESERVE_LOCAL_SOURCE_CONTROLS_ONLY" and local["corrupted_candidates"]==271 and local["production_refusals"]==542
   and local["all_inputs_unchanged"] and local["source_sha256"]==SOURCE,"all271 actual preserve and lifted Expm1/CELU mutants")
  original_expm=p.base();celu=original_expm.base();celu_source=original_expm.recover_parent(parent)
  module1083=celu.base();original1083=celu.recover_parent(celu_source)
  module1063=module1083.base();original1063=module1083.recover_parent(original1083);original1056=module1063.recover_parent(original1063)
  old_parent=OUT/"inherited111-parent1056.hepta"
  with old_parent.open("xb") as f:f.write(original1056)
  bind(old_parent,sha(original1056));bind(module1063.HERE/"source_controls.py")
  stage("original111-inherited-controls-once",[*core,module1063.HERE/"source_controls.py","--parent-source",old_parent,"--fixed858-source",FIXED/"candidate/aggregate.hepta","--output",OUT/"inherited111.json"],7200)
  inherited=json.loads(bind(OUT/"inherited111.json"))
  need(inherited["status"]=="PASS_SOURCE_CONTROLS_ONLY" and inherited["source_sha256"]==sha(original1063) and inherited["functions"]==1063
   and inherited["corrupted_candidates"]==111 and inherited["production_refusals"]==222 and inherited["all_inputs_unchanged"],"all original111 source controls exactly once")
  stage("original-physical-partition",[*core,T/"partition.py","--runtime",aggregate,"--name","expm1-f32-preserve-independent1104","--prefix","expm1preserve1104","--output",OUT/"source"],600)
  manifest=json.loads(bind(OUT/"source/manifest.json"));partition=json.loads(bind(OUT/"source/partition.json"))
  runtime,units,summary=builder.check_sources(manifest,OUT/"source",bind)
  need(runtime==candidate and summary["functions"]==summary["complete_core_bodies_matched"]==1104
   and partition["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN" and partition["compiler_executed"] is False and partition["source_sha256"]==SOURCE,"complete original partition admission")
  for path,pin in partition["inputs"].items():bind(Path(path),pin)
  builds=[];physical={}
  for number in (1,2):
   directory=OUT/("native-"+str(number))
   stage("cold-build-"+str(number),[*core,T/"build.py","--manifest",OUT/"source/manifest.json","--source-root",OUT/"source","--compiler",compiler,"--linker",linker,"--output",directory],1800)
   built,inputs=common.admit_build(R,directory)
   need(built==json.loads(bind(directory/"build.json")) and built["status"]=="PASS_NATIVE_BUILD_ONLY"
    and built["source_sha256"]==SOURCE and built["functions"]==built["complete_core_bodies_matched"]==1104
    and built["objects_reused"] is False and built["all_inputs_unchanged"] is True and len(built["processes"])==len(units)+1,"complete original independent physical build admission")
   for path,raw in inputs.items():
    need(path not in physical or physical[path]==raw,"unchanged shared build inputs");physical[path]=raw
   builds.append(built)
  need(builds[0]["units"]==builds[1]["units"] and builds[0]["native_sha256"]==builds[1]["native_sha256"],"ordered source/object records and native identities agree")
  names=["runtime.hepta","heptatorch"]
  for unit in builds[0]["units"]:names.extend((unit["name"]+".hepta",unit["name"]+".o"))
  comparisons=[]
  for name in names:
   left,right=[OUT/label/name for label in ("native-1","native-2")];raw=read(left);other=read(right)
   need(raw==other and (left.stat().st_dev,left.stat().st_ino)!=(right.stat().st_dev,right.stat().st_ino),"independent complete cold artifacts "+name)
   comparisons.append(dict(name=name,bytes=len(raw),sha256=sha(raw),complete_bytes_equal=True,independent_file_identity=True))
  unchanged();need(all(read(path)==raw for path,raw in physical.items()),"every original physical build input unchanged")
  result=dict(schema="heptatorch.expm1-preserve1104.independent-two-cold.v1",status="PASS_TWO_COLD_BUILDS_ONLY",source_sha256=SOURCE,project_sha256=PROJECT,source_contract_sha256=CONTRACT,
   functions=1104,units=len(units),native_sha256=builds[0]["native_sha256"],build_sha256=[sha((OUT/n/"build.json").read_bytes()) for n in ("native-1","native-2")],
   cold_directories=[str(OUT/n) for n in ("native-1","native-2")],complete_source_inputs=len(source_inputs),original_seal_stdout_sha256=sha(prior_seal_raw),full_source_readback_sha256=sha((OUT/"source-readback.json").read_bytes()),
   local_corrupted_candidates=271,local_production_refusals=542,inherited111_executions=1,inherited_corrupted_candidates=111,inherited_production_refusals=222,
   total_source_corrupted_candidates=382,total_source_production_refusals=764,processes=processes,full_byte_comparisons=comparisons,
   original_generic_reader_sha256=COMMON,original_builder_sha256=BUILD,original_generic_reader_modified=False,objects_reused=False,
   compiler_and_linker_executed=True,native_runtime_executed=False,Torch_executed=False,numerical_qualification_transferred=False,
   automatic_retry=False,full_pytorch_rewrite_complete=False)
  save(OUT/"report.json",result);emit({k:result[k] for k in ("status","source_sha256","functions","units","native_sha256","build_sha256","total_source_corrupted_candidates","total_source_production_refusals")})
 except BaseException:
  save(OUT/"failure.json",dict(status="FAIL",stage=stage_name,traceback=traceback.format_exc(),processes=processes,automatic_retry=False,native_runtime_executed=False,numerical_qualification_transferred=False));raise
if __name__=="__main__":main()
