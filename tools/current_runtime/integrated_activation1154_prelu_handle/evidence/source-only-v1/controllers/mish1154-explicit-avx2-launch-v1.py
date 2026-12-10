#!/usr/bin/env python3
"""Launch the unchanged frozen Mish producer/pure chain with its required AVX2 process environment."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");ROOT=B/"HeptaTorch"
R=ROOT/"tools/current_runtime/integrated_activation1154_prelu_handle_mish"
OUT=B/"integrated-prelu-public-handle1154/mish-launch-v1"
ACTUAL=B/"integrated-prelu-public-handle1154/mish-qualification-v1"
SETTINGS={"ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"}
PINS={"run.py":"7ee6e6ed80c95da3172dde018df8815f4c5e82c4c3d949267dfe85a7bbd807a9",
 "qualify_mish.py":"5b1e3aa48708415ae5f0015bc2f8be6f1ede53b5aae3fc9724b9f4cff9836799",
 "source-contract.json":"2707b8636ecf767ffacf014bf2d4f226b05cae91dc3f8dc737865b0c09398d59",
 "read_mish_record.py":"d6d72ed5f252c6b3dfb05104b9d591cd1cbd148bc211129ba8b8157a19ad83ad"}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
for name,pin in PINS.items():assert sha(R/name)==pin
failure=B/"integrated-activation1119-ssa/mish-qualification-v1/failure.json"
diagnostic=B/"integrated-activation1119-ssa/mish-oracle-environment-v1/report.json"
assert sha(failure)=="fb21ebd62e4fdc49fe8ec48fcbf88c0c4e8420a2a1f12e3870770b8e5ae8610a"
assert sha(diagnostic)=="f9aa1d45c11573e8a3182c9d66350d0ef8f9bc3f3c59ae0a58ba554c76b9f09f"
observed=json.loads(diagnostic.read_bytes())["records"]
assert observed[0]["observation"]["capability"]=="AVX512" and observed[1]["observation"]["capability"]=="AVX2"
OUT.mkdir(parents=True,exist_ok=False);assert not ACTUAL.exists()
env=dict(os.environ);env.update(SETTINGS)
argv=[sys.executable,"-I","-S","-B",str(R/"run.py"),"--expected-cold-job-id","1a261d68a04-10ced-5879","--output",str(ACTUAL)]
save(OUT/"launch.json",dict(source_inputs=PINS,explicit_environment=SETTINGS,argv=argv,cwd=str(ROOT),
 wrapper_sha256=sha(Path(__file__).resolve()),prior_failure_sha256=sha(failure),diagnostic_sha256=sha(diagnostic),
 HIA_modified=False,qualification_sources_modified=False,all_numerical_and_custody_predicates_unchanged=True))
try:
 started=time.monotonic()
 with (OUT/"stdout").open("xb") as out,(OUT/"stderr").open("xb") as err:
  child=subprocess.run(argv,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=28000)
 process=dict(exit_code=child.returncode,seconds=time.monotonic()-started,timeout_seconds=28000,timed_out=False,
  stdout_EOF=True,stderr_EOF=True,stdout_bytes=(OUT/"stdout").stat().st_size,stdout_sha256=sha(OUT/"stdout"),
  stderr_bytes=(OUT/"stderr").stat().st_size,stderr_sha256=sha(OUT/"stderr"))
 save(OUT/"process.json",process);assert child.returncode==0,"unchanged Mish qualification/pure chain failed"
 for name,pin in PINS.items():assert sha(R/name)==pin
 report=json.loads((ACTUAL/"report.json").read_bytes())
 assert report["status"]=="PASS_FIXED2632_MISH_AND26_LIFECYCLE_RESOURCE_AND_COMPLETE_PURE_REPLAY"
 result=dict(status=report["status"],original_chain_report_sha256=sha(ACTUAL/"report.json"),
  source_sha256=report["source_sha256"],native_sha256=report["native_sha256"],explicit_environment=SETTINGS,
  unchanged_original_qualification_sources=PINS,process=process,numerical_qualification_transferred=False)
 save(OUT/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
 save(OUT/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),no_automatic_retry=True));raise
