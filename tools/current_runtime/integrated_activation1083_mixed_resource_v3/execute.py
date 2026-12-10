#!/usr/bin/env python3
"""Run the frozen two real OOM fixtures only after complete same-image original1092 replay."""
import argparse,hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKAGE=HERE
ROOT=PACKAGE.parents[2]
BASE=ROOT.parent
SOURCE="c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214"
NATIVE="672d7d3bfafa29f4a470e81a9babef62951c59635219ef1f545376c6470d5289"
CONTRACT="c08ab5f6c90078aa0689d45a444e43b6c720603b06b71f6b575b21c150181294"
MIXED_CONTRACT="dcb354c0d9d408d03578251ee35922bf5feb2a22e49519fec54d96661b7a609c"
MIXED_QUALIFIER="2d8638747c5ee7df4c72a50987a370650e3e03f2436f888808efcfe949373254"
PRIOR_REPORT="75101904f0ceca3ed8fd4a2eed5b9765f8abd91f017eba4f008c2097873fdd3d"
PRIOR_READER="70301df78bd98b0223d02710d33531253251205b751176aa35e5ea3e6c973372"
PRIOR_READER_CONTRACT="ecd97fe6864b6fb602599452cef387d5e35d675f9dfe99b8353ac5e637122188"
BUILD_SHAS=("263b41b07ab3424380bc62d6a4170ecb96e33da9a03fa9b6955c8dc4a64e34d6",
"c59fa6237f9cbcd635666e5b2f8fce75867b81388313905206924a5defc531da")
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def data(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def dump(p,x):
 with p.open("xb") as f:f.write(data(x))
def main():
 need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and sys.flags.isolated
  and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
  and "torch" not in sys.modules and Path.cwd().resolve()==ROOT,"isolated complete resource coordinator")
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--output",required=True,type=lambda x:Path(x).absolute())
 ap.add_argument("--expected-coordinator-sha256",required=True)
 ap.add_argument("--expected-prior-pure-sha256",required=True)
 a=ap.parse_args();this=Path(__file__).read_bytes()
 need(sha(this)==a.expected_coordinator_sha256,"complete predeclared coordinator")
 need(a.output.resolve()==a.output and not a.output.exists(),"fresh resource evidence")
 prior=BASE/"integrated-activation1083/mixed-qualification-v3"
 raw=(prior/"strict1092/report.json").read_bytes()
 need(sha(raw)==PRIOR_REPORT,"entire already-completed original1092 native report")
 native=json.loads(raw)
 rb=(prior/"readback1092/report.json").read_bytes()
 need(sha(rb)==a.expected_prior_pure_sha256,"externally pinned entire successful original1092 pure report")
 pure=json.loads(rb)
 need(native["status"]=="PASS_STRICT_MIXED_GRAPHS_ALIASES_RELEASE_AND_ROLLBACK"
  and pure["status"]=="PASS_ALL1092_NUMERICAL_LIFECYCLE_AND_COMPLETE_PHYSICAL_REPLAY",
  "original1092 actual and full physical replay completed")
 for value in (native,pure):
  need(value["source_sha256"]==SOURCE and value["native_sha256"]==NATIVE
   and value["functions"]==1083 and value["cases"]==1092 and value["native_processes"]==137
   and value["backward_attempts"]==2002 and value["backward_successes"]==1848
   and value["saved_version_refusals"]==154,"entire fixed original mixed qualification scope")
 need(pure["native_report_sha256"]==PRIOR_REPORT and pure["reader_sha256"]==PRIOR_READER
  and pure["supplemental_reader_contract_sha256"]==PRIOR_READER_CONTRACT
  and pure["original_producer_source_contract_sha256"]==MIXED_CONTRACT
  and pure["producer_numerical_counters_exactly_equal"] and pure["complete_execution_directory_verified"]
  and pure["all_original_requests_responses_and_owner_bytes_consumed"]
  and pure["all_mutation_release_rollback_and_recovery_predicates_replayed"]
  and pure["complete_two_cold_and_actual_source_inverse_replayed"]
  and pure["numerical_checks"]==native["numerical_checks"],"all prior predicates and complete evidence readback")
 own_raw=(PACKAGE/"source-contract.json").read_bytes()
 need(sha(own_raw)==CONTRACT,"resource contract sealed before execution")
 own=json.loads(own_raw)
 need(own["source_sha256"]==SOURCE and own["native_sha256"]==NATIVE
  and own["functions"]==1083 and own["cases"]==2
  and own["mixed_contract_sha256"]==MIXED_CONTRACT and own["mixed_qualifier_sha256"]==MIXED_QUALIFIER,
  "same exact source/image and unmodified original admission")
 for name,pin in own["inputs"].items():need(sha((PACKAGE/name).read_bytes())==pin,"all frozen resource inputs")
 pair=BASE/"integrated-activation1083/attempt-v1/two-cold"
 builds=[pair/("native-%d"%n) for n in (1,2)]
 for build,pin in zip(builds,BUILD_SHAS,strict=True):
  need(sha((build/"build.json").read_bytes())==pin and sha((build/"heptatorch").read_bytes())==NATIVE,
   "entire original two cold-build images and receipts")
 pool=BASE/"oracle-replicas/parallel-v2"
 actual_python=pool/"oracle/bin/python";pure_python=pool/"python-base/bin/python3.12";lock=pool/"strict-oracle.lock"
 need(actual_python.is_file() and pure_python.is_file(),"paired private pool and interpreter")
 a.output.mkdir(parents=True)
 (a.output/"executed-coordinator.py").write_bytes(this)
 dump(a.output/"prior-qualification.json",dict(native_report_sha256=PRIOR_REPORT,
  pure_report_sha256=a.expected_prior_pure_sha256,reader_sha256=PRIOR_READER,reader_contract_sha256=PRIOR_READER_CONTRACT,
  source_sha256=SOURCE,native_sha256=NATIVE,complete_original1092_actual_and_pure_verified=True))
 env=dict(os.environ,ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
 stages=[]
 def stage(name,argv):
  print(json.dumps(dict(stage=name,status="RUNNING"),sort_keys=True),flush=True)
  start=time.monotonic();p=subprocess.Popen(argv,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  stdout,stderr=p.communicate()
  (a.output/(name+".stdout")).write_bytes(stdout);(a.output/(name+".stderr")).write_bytes(stderr)
  row=dict(stage=name,argv=argv,pid=p.pid,exit_code=p.returncode,seconds=time.monotonic()-start,
   stdout_bytes=len(stdout),stderr_bytes=len(stderr),stdout_sha256=sha(stdout),stderr_sha256=sha(stderr),
   stdout_EOF=True,stderr_EOF=True)
  stages.append(row);dump(a.output/(name+"-process.json"),row)
  print(json.dumps(row,sort_keys=True),flush=True)
  need(p.returncode==0,"entire actual stage succeeded: "+name)
 try:
  actual=a.output/"actual"
  stage("actual-resource2",[str(actual_python),"-I","-B",str(PACKAGE/"qualify.py"),
   "--build",str(builds[0]),"--second-build",str(builds[1]),"--expected-first-build-sha256",BUILD_SHAS[0],
   "--expected-second-build-sha256",BUILD_SHAS[1],"--expected-qualifier-sha256",MIXED_QUALIFIER,
   "--expected-source-contract-sha256",MIXED_CONTRACT,"--expected-resource-contract-sha256",CONTRACT,
   "--oracle-lock",str(lock),"--output",str(actual)])
  nr=(actual/"report.json").read_bytes();n=json.loads(nr)
  need(n["status"]=="PASS_ACTUAL_MIXED_BACKWARD_OOM_ROLLBACK_AND_RECOVERY"
   and n["cases"]==2 and n["backward_successes"]==4 and n["real_allocation_refusals"]==6
   and n["native_processes"]==2 and n["source_sha256"]==SOURCE and n["native_sha256"]==NATIVE,
   "all actual second-backward OOM and same-graph recovery cases")
  stage("complete-resource2-pure",[str(pure_python),"-I","-S","-B",str(PACKAGE/"read_record.py"),
   "--directory",str(actual),"--expected-report-sha256",sha(nr),"--output",str(a.output/"readback")])
  rr=(a.output/"readback/report.json").read_bytes();r=json.loads(rr)
  need(r["status"]=="PASS_ALL_ADDITIONAL_MIXED_RESOURCE_AND_ORIGINAL_NUMERIC_PREDICATES"
   and r["native_report_sha256"]==sha(nr) and r["reader_sha256"]==own["inputs"]["read_record.py"]
   and r["complete_resource_pressure_rollback_and_same_backward_recovery_replayed"]
   and r["complete_execution_directory_verified"] and r["all_original_frames_and_owner_bytes_consumed"]
   and r["complete_two_cold_and_actual_source_inverse_replayed"]
   and r["source_sha256"]==SOURCE and r["native_sha256"]==NATIVE and r["cases"]==2
   and r["backward_successes"]==4 and r["real_allocation_refusals"]==6 and r["native_processes"]==2
   and r["producer_numerical_counters_exactly_equal"] and r["numerical_checks"]==n["numerical_checks"],
   "all original resource predicates and full numerical counters independently replayed")
  need(Path(__file__).read_bytes()==this and (PACKAGE/"source-contract.json").read_bytes()==own_raw,
   "unchanged complete coordinator and premeasurement contract")
  for name,pin in own["inputs"].items():need(sha((PACKAGE/name).read_bytes())==pin,"all complete resource sources unchanged")
  result=dict(schema="heptatorch.final1083.resource2.executed-chain.v3",
   status="PASS_RESOURCE2_ACTUAL_AND_COMPLETE_PURE_REPLAY",source_sha256=SOURCE,native_sha256=NATIVE,
   functions=1083,cases=2,backward_successes=4,real_allocation_refusals=6,native_processes=2,
   resource_contract_sha256=CONTRACT,native_report_sha256=sha(nr),pure_report_sha256=sha(rr),
   coordinator_sha256=sha(this),prior_original1092_native_report_sha256=PRIOR_REPORT,
   prior_original1092_pure_report_sha256=a.expected_prior_pure_sha256,stages=stages,
   no_new_compiler_execution=True,same_original_native_reference_resource_predicates=True,
   full_pytorch_rewrite_complete=False)
  dump(a.output/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  dump(a.output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),stages=stages,
   original1092_result_unchanged=True,qualification_transferred=False,full_pytorch_rewrite_complete=False));raise
if __name__=="__main__":main()
