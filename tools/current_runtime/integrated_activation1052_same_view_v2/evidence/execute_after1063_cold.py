#!/usr/bin/env python3
"""One bounded dependency chain: frozen1063 cold pair, original1092/resource, same-image same-view24."""
import argparse,concurrent.futures,hashlib,json,os,subprocess,sys,threading,time,traceback
from pathlib import Path
BASE=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ROOT=BASE/"HeptaTorch"
ATTEMPT=BASE/"integrated-activation1063/attempt-v1"
OUTPUT=BASE/"integrated-activation1063/mixed-sameview-dependency-v1"
MIXED_OUTPUT=BASE/"integrated-activation1063/mixed-qualification-v1"
SAMEVIEW_OUTPUT=BASE/"integrated-activation1063/same-view-qualification-v1"
CANDIDATE=ROOT/"tools/current_runtime/integrated_activation1063"
MIXED=ROOT/"tools/current_runtime/integrated_activation1052_mixed_ownership1063"
SAMEVIEW=ROOT/"tools/current_runtime/integrated_activation1063_same_view"
SOURCE="272307f55c8176591fa72ab28c6281107c499c5f9272d905faa454c319b30a14"
PROJECT="a7493178b36970c88b364b29959b45c8d52471a0d656e963a71e868e7b2a6cbb"
CONTRACT="7e3b2e4588f2edda5ceb53451d5fb50a83226eaac00f77349075703e9d8cb286"
MASTER=ROOT/"tools/current_runtime/integrated_activation1052_mixed/evidence/run_candidate1063_mixed_and_resource_v1.py"
MASTER_SHA="2b0155db4efcde6b1b82e55c48c0c22e667482f2c35b30eb78c29d278ec16189"
ADAPTER=ROOT/"tools/current_runtime/integrated_activation1052_same_view_v2/evidence/rebind_integrated1063_pool3.py"
ADAPTER_SHA="164c4128227b8a6d7ac1033d3dcc8c326fabf23346f634fa1255f22c6e6d5e94"
POOL2=BASE/"oracle-replicas/parallel-v2"
POOL3=BASE/"parallel-v3"
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_file() and not path.is_symlink() and a.st_nlink==1,"regular single-link declared evidence")
 raw=path.read_bytes();b=path.lstat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns)
      and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"complete stable exact bytes: "+str(path))
 return raw
def data(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(path,value):
 raw=data(value);temporary=path.with_name(path.name+".new")
 with temporary.open("wb") as f:f.write(raw)
 temporary.replace(path)
def main():
 need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and sys.flags.isolated
      and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
      and Path.cwd().resolve()==ROOT and "torch" not in sys.modules,"fresh source-only coordinator")
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--expected-coordinator-sha256",required=True)
 args=parser.parse_args();this=read(Path(__file__).resolve(),args.expected_coordinator_sha256)
 OUTPUT.mkdir(parents=True,exist_ok=False)
 (OUTPUT/"executed-coordinator.py").write_bytes(this)
 records=[];guard=threading.Lock();native_started=False;pending=[]
 environment=dict(PATH="/bin:/usr/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8",
  ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
 def stage(name,argv):
  argv=[str(x) for x in argv];start=time.monotonic()
  process=subprocess.Popen(argv,cwd=ROOT,env=environment,stdin=subprocess.DEVNULL,
   stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  with guard:
   print(json.dumps(dict(stage=name,status="RUNNING",pid=process.pid,argv=argv),sort_keys=True),flush=True)
   save(OUTPUT/(name+"-launch.json"),dict(stage=name,pid=process.pid,argv=argv,cwd=str(ROOT)))
  stdout,stderr=process.communicate()
  (OUTPUT/(name+".stdout")).write_bytes(stdout);(OUTPUT/(name+".stderr")).write_bytes(stderr)
  row=dict(stage=name,pid=process.pid,argv=argv,cwd=str(ROOT),exit_code=process.returncode,
   seconds=time.monotonic()-start,stdout_bytes=len(stdout),stderr_bytes=len(stderr),
   stdout_sha256=sha(stdout),stderr_sha256=sha(stderr),stdout_EOF=True,stderr_EOF=True)
  with guard:
   records.append(row);save(OUTPUT/(name+"-process.json"),row);save(OUTPUT/"processes.json",records)
   print(json.dumps(row,sort_keys=True),flush=True)
  return row
 try:
  read(CANDIDATE/"project.py",PROJECT);read(CANDIDATE/"source-contract.json",CONTRACT)
  read(MASTER,MASTER_SHA);read(ADAPTER,ADAPTER_SHA)
  for pool in (POOL2,POOL3):
   need((pool/"oracle/bin/python").is_file() and (pool/"python-base/bin/python3.12").is_file()
        and (pool/"strict-oracle.lock").is_file(),"actual same-pool Python and lock")
  need(all(not p.exists() for p in (MIXED_OUTPUT,SAMEVIEW_OUTPUT,MIXED,SAMEVIEW)),
       "fresh bounded native outputs and source-identity derivatives; no duplicate run")
  dependency=dict(status="WAITING_FOR_ONE_ACTUAL_COLD_PAIR",job_id="1a25fd57b4e-10ced-3848",
   path=str(ATTEMPT),source_sha256=SOURCE,project_sha256=PROJECT,source_contract_sha256=CONTRACT,
   original1092_pool=str(POOL2),same_view24_pool=str(POOL3),automatic_native_retries=False,
   no_new_build_job_created=True)
  save(OUTPUT/"dependency.json",dependency);print(json.dumps(dependency,sort_keys=True),flush=True)
  started=time.monotonic()
  while not (ATTEMPT/"chain.json").exists():
   need(not (ATTEMPT/"failure.json").exists(),"the unique frozen1063 cold dependency failed; no native launch")
   need(time.monotonic()-started<=21600,"one actual cold dependency exceeds21600 seconds")
   time.sleep(5)

  need(not (ATTEMPT/"failure.json").exists(),"unique cold failure never reused")
  chain_raw=read(ATTEMPT/"chain.json");chain=json.loads(chain_raw)
  pair_root=ATTEMPT/"two-cold";pair_raw=read(pair_root/"report.json");pair=json.loads(pair_raw)
  need(chain["status"]=="PASS_COMPLETE_SOURCE_SEAL_AND_TWO_COLD_BUILDS_ONLY"
       and chain["source_sha256"]==SOURCE and chain["source_contract_sha256"]==CONTRACT
       and chain["pair_report_sha256"]==sha(pair_raw)
       and pair["status"]=="PASS_TWO_COLD_BUILDS_ONLY" and pair["source_sha256"]==SOURCE
       and pair["functions"]==1063 and pair["native_sha256"]==chain["native_sha256"],
       "same unique complete source seal and actual cold pair before native execution")
  builds=[pair_root/"native-1",pair_root/"native-2"]
  build_shas=[sha(read(p/"build.json")) for p in builds]
  need(build_shas==pair["build_sha256"],"complete actual two cold receipt identities")
  native_sha=pair["native_sha256"]
  for path in builds:
   read(path/"heptatorch",native_sha);read(path/"runtime.hepta",SOURCE)
  (OUTPUT/"actual-cold-chain.json").write_bytes(chain_raw)
  (OUTPUT/"actual-cold-pair.json").write_bytes(pair_raw)
  save(OUTPUT/"declared-native-identity.json",dict(source_sha256=SOURCE,native_sha256=native_sha,
   project_sha256=PROJECT,source_contract_sha256=CONTRACT,functions=1063,
   build_directories=[str(x) for x in builds],build_sha256=build_shas,
   chain_sha256=sha(chain_raw),pair_report_sha256=sha(pair_raw),
   original_profile_admit_pair_still_required_in_each_actual_producer=True))
  native_started=True
  mixed_argv=[POOL2/"python-base/bin/python3.12","-I","-S","-B",MASTER,
   "--candidate-directory",CANDIDATE,"--source-sha256",SOURCE,"--native-sha256",native_sha,
   "--project-sha256",PROJECT,"--contract-sha256",CONTRACT,"--functions","1063",
   "--build",builds[0],"--second-build",builds[1],
   "--first-build-sha256",build_shas[0],"--second-build-sha256",build_shas[1],
   "--mixed-directory",MIXED,"--output",MIXED_OUTPUT,"--expected-coordinator-sha256",MASTER_SHA]
  with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
   mixed_future=executor.submit(stage,"original1092-and-resource",mixed_argv)
   pending.append(mixed_future)
   started=time.monotonic()
   while not (MIXED/"derivation-verification.json").exists():
    if mixed_future.done():
     row=mixed_future.result()
     raise RuntimeError("mixed source derivation failed before same-view launch; exit="+str(row["exit_code"]))
    need(time.monotonic()-started<=3600,"complete same-candidate mixed source derivation exceeds3600 seconds")
    time.sleep(1)
   verification=json.loads(read(MIXED/"derivation-verification.json"))
   mixed_raw=read(MIXED/"source-contract.json");mixed_sha=sha(mixed_raw);mixed=json.loads(mixed_raw)
   need(verification["status"]=="PASS_SOURCE_IDENTITY_DERIVATION_ONLY"
        and verification["source_sha256"]==SOURCE and verification["native_sha256"]==native_sha
        and verification["functions"]==1063 and verification["cases"]==1092
        and verification["source_contract_sha256"]==mixed_sha
        and mixed["candidate_source_sha256"]==SOURCE and mixed["candidate_project_sha256"]==PROJECT
        and mixed["candidate_contract_sha256"]==CONTRACT and mixed["candidate_functions"]==1063,
        "all and only complete verified original1092 identity edits before same-view binding")
   binding=stage("same-view24-source-binding",[POOL3/"python-base/bin/python3.12","-I","-S","-B",ADAPTER,
    "--candidate-directory",CANDIDATE,"--mixed-directory",MIXED,"--source-sha256",SOURCE,
    "--native-sha256",native_sha,"--project-sha256",PROJECT,"--contract-sha256",CONTRACT,
    "--mixed-contract-sha256",mixed_sha,"--build",builds[0],"--second-build",builds[1],
    "--first-build-sha256",build_shas[0],"--second-build-sha256",build_shas[1],
    "--expected-generator-sha256",ADAPTER_SHA,"--output",SAMEVIEW])
   need(binding["exit_code"]==0,"complete same-view identity source binding")
   same_raw=read(SAMEVIEW/"source-contract.json");same=json.loads(same_raw)
   need(same["inputs"]["gate.py"]=="9f840e6d83da571f25c7625dc7564809ae1fe92e6ac4dcd885dbba42c5cf18b0"
        and same["total_cases"]==24 and same["cases_per_operator"]==6,
        "same complete24 gate/observer fixture source")
   same_future=executor.submit(stage,"same-image-same-view24",[POOL3/"python-base/bin/python3.12","-I","-S","-B",
    SAMEVIEW/"run.py","--output",SAMEVIEW_OUTPUT,"--expected-source-contract-sha256",sha(same_raw)])
   pending.append(same_future)
   finished=[future.result() for future in pending]
  need(all(row["exit_code"]==0 for row in finished),"both independent actual native pipelines completed")
  mixed_report=read(MIXED_OUTPUT/"report.json");mixed_result=json.loads(mixed_report)
  same_report=read(SAMEVIEW_OUTPUT/"report.json");same_result=json.loads(same_report)
  need(mixed_result["status"]=="PASS_ACTUAL_ORIGINAL1092_AND_ADDITIONAL_RESOURCE_WITH_COMPLETE_PURE_REPLAYS"
       and mixed_result["source_sha256"]==SOURCE and mixed_result["native_sha256"]==native_sha
       and mixed_result["original_cases"]==1092 and mixed_result["additional_resource_cases"]==2,
       "original full1092 and all additional real allocation gates plus independent reads passed")
  need(same_result["status"]=="DIAGNOSTIC_COMPLETED" and same_result["observed_case_passes"]==24
       and same_result["observed_case_failures"]==0 and same_result["source_contract_sha256"]==sha(same_raw),
       "all24 gates actually pass on the one repaired native image")
  registry=json.loads(read(SAMEVIEW/"registry.json",same["inputs"]["registry.json"]))
  need(len(registry["candidates"])==4 and all(
   row["source_sha256"]==SOURCE and row["native_sha256"]==native_sha
   and row["project_sha256"]==PROJECT and row["contract_sha256"]==CONTRACT
   and row["build"]==str(builds[0]) and row["second_build"]==str(builds[1])
   for row in registry["candidates"].values()),"all four operators use this same actual candidate")
  read(MASTER,MASTER_SHA);read(ADAPTER,ADAPTER_SHA);read(Path(__file__).resolve(),args.expected_coordinator_sha256)
  report=dict(status="PASS_ACTUAL_MIXED_RESOURCE_AND_SAME_VIEW_GATES_SAME_VIEW_PURE_REPLAY_PENDING",
   source_sha256=SOURCE,native_sha256=native_sha,functions=1063,
   original_mixed_cases=1092,additional_resource_cases=2,same_view_cases=24,
   mixed_report_sha256=sha(mixed_report),same_view_report_sha256=sha(same_report),
   same_view_independent_pure_replay_completed=False,
   all_numeric_executions_used_original_strict_reference_admission=True,
   no_cross_pool_lock_pairing=True,original1092_and_resource_independent_replay_completed=True,
   original_failing_native_results_transferred=False,processes=records,
   full_pytorch_rewrite_complete=False)
  save(OUTPUT/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  save(OUTPUT/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),
   native_pipeline_launched=native_started,processes=records,automatic_native_retries=False,
   full_pytorch_rewrite_complete=False))
  raise
if __name__=="__main__":main()
