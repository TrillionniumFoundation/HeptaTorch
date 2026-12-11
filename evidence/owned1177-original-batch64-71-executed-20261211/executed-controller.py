#!/usr/bin/env python3
"""Bounded actual original native008 batch64..71 and pure replay, after unique owned1177 cold."""
import hashlib,importlib.util,json,os,signal,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");ROOT=B/"HeptaTorch"
D=ROOT/"tools/current_runtime/integrated_activation1177_owned_view_case71"
OUT=B/"integrated-owned-view1177/case71-original-batch-v1";COLD=B/"integrated-owned-view1177/cold-v1"
POOL=B/"oracle-replicas/parallel-v2";ORACLE=POOL/"oracle/bin/python";PURE=POOL/"python-base/bin/python3.12";LOCK=POOL/"strict-oracle.lock"
SOURCE="3d93d169de26d3727d8b6477ecb98c516437d0df5d2c59fa26d7f4f24f244861"
PROJECT="6c7bd9641810c2bc647323897928267073343c654f2fedc1b553297160d3022b"
CANDIDATE_CONTRACT="5608f4b4a4d3aab5bea28203759783910a09ea68abccc91128281c5a7753fd4a"
CONTRACT="825932a9a44e174f5aad6b7c5705e8e92c22b0c469182badb504d4529e5c7468"
QUALIFIER="58bd9a5b4b1c734eb69c357ee25ac45c96be32beff5a209ed1503641a827476c"
RUNNER="8eb5380dee146724e6e5a3b2eded1d38349bd6307f32679ba0b20cce0a1c6cc8"
READER="62537e395645d0f7a2c7342cbf3908fcf8f841645c60ac50a5e0fec87175a1ae"
BINDING="4dd4ac374ddf5522d294d50d297f0861f8eec28dabbeac7f099ab16005e35f12"
COLD_JOB="1a262bab16d-10ced-5f2e";WAIT_SECONDS=14400;STAGE_SECONDS=10800
ENV=dict(ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",PATH="/bin:/usr/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8")
processes=[]
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise AssertionError(message)
def dump(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with Path(path).open("xb") as f:f.write(raw)
 need(Path(path).read_bytes()==raw,"complete report write");return sha(raw)
def pin(path,expected):
 raw=Path(path).read_bytes();need(sha(raw)==expected,"whole fixed input: "+str(path));return raw
def source_inputs():
 own=json.loads(pin(D/"source-contract.json",CONTRACT))
 for name,expected in own["inputs"].items():pin(D/name,expected)
 need(len(own["inputs"])==18 and own["candidate_functions"]==1177 and own["candidate_source_sha256"]==SOURCE
  and own["candidate_project_sha256"]==PROJECT and own["candidate_contract_sha256"]==CANDIDATE_CONTRACT,"all19 exact source files")
 for name,expected in (("qualify.py",QUALIFIER),("run_case71.py",RUNNER),("read_case71.py",READER),("binding.py",BINDING)):
  need(own["inputs"][name]==expected,"fixed complete entry point "+name)
 return own
def preflight():
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
  and not sys.flags.optimize and __debug__ and Path.cwd().resolve()==ROOT and "torch" not in sys.modules,"isolated CPython3.12 coordinator")
 need(not OUT.exists(),"one absent output; no automatic retry or reuse")
 source_inputs();prior=B/"owned-view1177-case71-source-v1"
 report=json.loads(pin(prior/"report.json","432e1ea3b4d3f44d61a72abc2bdce90e44485e0384b7518b7588f4bb8bc3bbfb"))
 controls=json.loads(pin(prior/"controls/report.json","6e05332739e0ea5975dd76569d43b10e2fdba9ea20541f84564d3830deb40c12"))
 terminal=json.loads(pin(prior/"authoritative-terminal.json","d9c6bb554259d1f58453dd0af4461d9e50f3bdccd43749836178253b43379221"))
 need(report["status"]=="PASS_EXACT_ORIGINAL_BATCH71_SOURCE_BINDING_ONLY" and report["source_contract_sha256"]==CONTRACT
  and report["production_files"]==19 and report["native_executed"] is report["Torch_executed"] is False,"complete source-only binding")
 need(controls["negative_controls"]==88 and controls["positive_controls"]==2 and controls["source_contract_sha256"]==CONTRACT
  and controls["source_whole_old_admission_inverse"] is controls["source_whole_old_reader_inverse"]
   is controls["untouched_original4014_generator_and_gate"] is True,"all original inverses and88 controls")
 need(terminal["job_id"]=="1a262ff139c-10ced-6576" and terminal["state"]=="succeeded" and terminal["exit_code"]==0
  and terminal["output_complete"] and terminal["output_durable"] and terminal["terminal_publication_confirmed"]
  and not terminal["timed_out"] and not terminal["cancelled"] and terminal["log_synced"]==dict(stdout=True,stderr=True)
  and terminal["log_truncated"]==dict(stdout=False,stderr=False) and terminal["log_errors"]==dict(stdout=None,stderr=None),"actual source terminal")
 pin(B/"owned-view1177-source-v1/cold-preparation-v1/controller.py","d5122ad5ae81c60703f8d81183e82e9144850ab3f0a301c0604a18ade480287c")
 raw=pin(D/"binding.py",BINDING);spec=importlib.util.spec_from_file_location("owned1177_targeted_wait_binding",D/"binding.py")
 binding=importlib.util.module_from_spec(spec);sys.modules[spec.name]=binding
 exec(compile(raw,str(D/"binding.py"),"exec",dont_inherit=True,optimize=0),binding.__dict__)
 fixed=binding.verify(CONTRACT)
 need(fixed["target"]["indices"]==list(range(64,72)) and fixed["target"]["backward_successes"]==16,"one complete original native008 batch")
 OUT.mkdir();(OUT/"logs").mkdir()
 with (OUT/"executed-coordinator.py").open("xb") as f:f.write(Path(__file__).read_bytes())
 dump(OUT/"execution-plan.json",dict(schema="heptatorch.owned1177.batch71-execution-plan.v1",
  coordinator_sha256=sha(Path(__file__).read_bytes()),source_contract_sha256=CONTRACT,source_sha256=SOURCE,
  target_contract=fixed["target"],unique_cold_job=COLD_JOB,unique_cold_directory=str(COLD),
  oracle_python=str(ORACLE),pure_python=str(PURE),oracle_lock=str(LOCK),environment=ENV,
  removed_inherited_environment_keys=sorted(k for k in os.environ if k.startswith("HEPTA_")),
  wait_seconds=WAIT_SECONDS,stage_timeout_seconds=STAGE_SECONDS,automatic_retry=False,
  full4014_execution=False,broad_families_started=False,old_failure_reclassified=False))
 return binding
def await_cold(binding):
 started=time.monotonic()
 print(json.dumps(dict(stage="waiting-only-unique-owned1177-cold",job_id=COLD_JOB,timeout_seconds=WAIT_SECONDS)),flush=True)
 while True:
  need(not(COLD/"failure.json").exists(),"unique cold failed; no native fallback")
  if (COLD/"authoritative-terminal.json").exists():
   terminal=json.loads((COLD/"authoritative-terminal.json").read_bytes())
   need(terminal["job_id"]==COLD_JOB and terminal["state"]=="succeeded" and terminal["exit_code"]==0,"exact successful dependency terminal")
   chain=json.loads((COLD/"chain.json").read_bytes());cold=binding.cold(chain["native_sha256"])
   dump(OUT/"actual-cold-binding.json",cold);dump(OUT/"cold-input-identities.json",binding.READS);return cold
  need(time.monotonic()-started<WAIT_SECONDS,"bounded cold wait expired; no native launched")
  time.sleep(5)
def execute(name,argv):
 source_inputs();argv=[str(x) for x in argv];started=time.monotonic();timed_out=False
 env={k:v for k,v in os.environ.items() if not k.startswith("HEPTA_")};env.update(ENV)
 need(not any(k.startswith("HEPTA_") for k in env),"runtime metadata excluded from child")
 stdout=OUT/"logs"/(name+".stdout");stderr=OUT/"logs"/(name+".stderr")
 print(json.dumps(dict(stage=name,status="RUNNING",argv=argv)),flush=True)
 with stdout.open("xb") as out,stderr.open("xb") as err:
  child=subprocess.Popen(argv,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=err,start_new_session=True)
  dump(OUT/"logs"/(name+".started.json"),dict(name=name,argv=argv,pid=child.pid,environment=ENV,timeout_seconds=STAGE_SECONDS))
  try:code=child.wait(timeout=STAGE_SECONDS)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(child.pid,signal.SIGTERM)
   try:code=child.wait(timeout=15)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
 row=dict(name=name,argv=argv,pid=child.pid,exit_code=code,timed_out=timed_out,timeout_seconds=STAGE_SECONDS,
  elapsed_seconds=time.monotonic()-started,environment=ENV,stdout_EOF=True,stderr_EOF=True)
 for stream,path in (("stdout",stdout),("stderr",stderr)):
  raw=path.read_bytes();row[stream+"_bytes"]=len(raw);row[stream+"_sha256"]=sha(raw)
 processes.append(row);dump(OUT/"logs"/(name+".process.json"),row);print(json.dumps(row,sort_keys=True),flush=True)
 need(code==0 and not timed_out,"targeted stage failed: "+name);source_inputs();return row
def main():
 try:
  binding=preflight();cold=await_cold(binding)
  native=cold["native_sha256"];first,second=cold["builds"];pin1,pin2=cold["build_sha256"]
  actual=[ORACLE,"-I","-B",D/"run_case71.py","--build",first,"--second-build",second,
   "--expected-first-build-sha256",pin1,"--expected-second-build-sha256",pin2,"--expected-native-sha256",native,
   "--expected-qualifier-sha256",QUALIFIER,"--expected-source-contract-sha256",CONTRACT,
   "--expected-runner-sha256",RUNNER,"--oracle-lock",LOCK,"--output",OUT/"actual"]
  execute("original-native008-batch64-to71",actual)
  raw=(OUT/"actual/report.json").read_bytes();report=json.loads(raw)
  need(report["status"]=="PASS_TARGETED_ORIGINAL_BATCH64_TO71_ONLY" and report["indices"]==list(range(64,72))
   and report["source_sha256"]==SOURCE and report["native_sha256"]==native and report["functions"]==1177
   and report["cases"]==8 and report["native_processes"]==1 and report["backward_successes"]==16
   and report["source_contract_sha256"]==CONTRACT and report["full4014_executed"] is False
   and report["old_failure_reclassified"] is False,"exact targeted batch only")
  pure=[PURE,"-I","-S","-B",D/"read_case71.py","--directory",OUT/"actual","--expected-report-sha256",sha(raw),
   "--expected-native-sha256",native,"--expected-reader-sha256",READER,
   "--expected-source-contract-sha256",CONTRACT,"--output",OUT/"pure"]
  execute("complete-targeted-physical-and-numerical-readback",pure)
  pure_raw=(OUT/"pure/report.json").read_bytes();readback=json.loads(pure_raw)
  need(readback["status"]=="PASS_TARGETED_BATCH64_TO71_AND_COMPLETE_PHYSICAL_REPLAY_ONLY"
   and readback["indices"]==list(range(64,72)) and readback["cases"]==8 and readback["native_processes"]==1
   and readback["backward_successes"]==16 and readback["source_sha256"]==SOURCE and readback["native_sha256"]==native
   and readback["native_report_sha256"]==sha(raw) and readback["reader_sha256"]==READER
   and readback["native_executed_by_reader"] is readback["Torch_executed_by_reader"]
    is readback["old_failure_reclassified"] is readback["full4014_executed"] is False,"complete matching pure result")
  result=dict(status="PASS_ORIGINAL_NATIVE008_BATCH64_TO71_AND_PURE_ONLY",source_sha256=SOURCE,
   project_sha256=PROJECT,candidate_contract_sha256=CANDIDATE_CONTRACT,native_sha256=native,functions=1177,
   source_contract_sha256=CONTRACT,indices=list(range(64,72)),primary_failure_index=71,cases=8,
   backward_successes=16,native_processes=1,native_report_sha256=sha(raw),pure_report_sha256=sha(pure_raw),
   processes=processes,unique_cold_job=COLD_JOB,automatic_retry=False,old_failure_reclassified=False,
   full4014_executed=False,broad_families_started=False,full_pytorch_rewrite_complete=False)
  dump(OUT/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True);return 0
 except BaseException:
  if OUT.is_dir():dump(OUT/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes,
   unique_cold_job=COLD_JOB,automatic_retry=False,old_failure_reclassified=False,full4014_executed=False))
  raise
if __name__=="__main__":raise SystemExit(main())
