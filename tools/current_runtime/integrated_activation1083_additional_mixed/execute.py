#!/usr/bin/env python3
"""One actual additional844 run and complete pure replay on the already built1083 image."""
import argparse,hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=ROOT.parent
SOURCE="c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214"
NATIVE="672d7d3bfafa29f4a470e81a9babef62951c59635219ef1f545376c6470d5289"
CONTRACT="712eab526ea1f3992015f6303a44bcb3b465b36a5d40d1d15454b3ef78643425"
MIXED_CONTRACT="dcb354c0d9d408d03578251ee35922bf5feb2a22e49519fec54d96661b7a609c"
BUILD_SHAS=("263b41b07ab3424380bc62d6a4170ecb96e33da9a03fa9b6955c8dc4a64e34d6",
 "c59fa6237f9cbcd635666e5b2f8fce75867b81388313905206924a5defc531da")
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def data(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def dump(path,value):Path(path).write_bytes(data(value))
def main():
 need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and sys.flags.isolated
  and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
  and "torch" not in sys.modules and Path.cwd().resolve()==ROOT,"isolated source-only coordinator")
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--output",type=lambda x:Path(x).absolute(),required=True)
 parser.add_argument("--expected-coordinator-sha256",required=True)
 args=parser.parse_args();this=Path(__file__).read_bytes()
 need(sha(this)==args.expected_coordinator_sha256,"predeclared complete coordinator source")
 need(args.output.resolve()==args.output and not args.output.exists(),"fresh actual additional evidence")
 own_raw=(HERE/"source-contract.json").read_bytes();need(sha(own_raw)==CONTRACT,"complete sealed additional inputs")
 own=json.loads(own_raw);need(own["source_sha256"]==SOURCE and own["native_sha256"]==NATIVE
  and own["functions"]==1083 and own["cases"]==844,"one exact final1083 additional gate")
 for name,pin in own["inputs"].items():need(sha((HERE/name).read_bytes())==pin,"every predeclared source unchanged")
 mixed=ROOT/own["mixed_directory"];mixed_raw=(mixed/"source-contract.json").read_bytes()
 need(sha(mixed_raw)==MIXED_CONTRACT==own["mixed_contract_sha256"],"same complete original admission")
 mixed_own=json.loads(mixed_raw)
 buildroot=BASE/"integrated-activation1083/attempt-v1/two-cold"
 builds=[buildroot/("native-%d"%n) for n in (1,2)]
 for build,pin in zip(builds,BUILD_SHAS,strict=True):
  need(sha((build/"build.json").read_bytes())==pin and sha((build/"heptatorch").read_bytes())==NATIVE,
   "both exact actual cold build receipts and entire native images")
 prior=json.loads((BASE/"integrated-activation1083/inherited-same-view-dependency-v1/report.json").read_bytes())
 need(prior["status"]=="PASS_ALL72_INHERITED_SAME_VIEW_AND_COMPLETE_PURE_REPLAYS"
  and prior["source_sha256"]==SOURCE and prior["native_sha256"]==NATIVE and prior["cases"]==72,
  "previous dedicated pool3 work actually completed before sequential reuse")
 pool=BASE/"parallel-v3";actual_python=pool/"oracle/bin/python";pure_python=pool/"python-base/bin/python3.12"
 lock=pool/"strict-oracle.lock"
 need(actual_python.is_file() and pure_python.is_file(),"same declared pool interpreter and lock")
 args.output.mkdir(parents=True);(args.output/"executed-coordinator.py").write_bytes(this)
 env=dict(os.environ,ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
 records=[]
 def stage(name,argv):
  print(json.dumps(dict(stage=name,status="RUNNING"),sort_keys=True),flush=True)
  dump(args.output/"progress.json",dict(stage=name,status="RUNNING",completed=records))
  start=time.monotonic();p=subprocess.Popen(argv,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  stdout,stderr=p.communicate()
  (args.output/(name+".stdout")).write_bytes(stdout);(args.output/(name+".stderr")).write_bytes(stderr)
  row=dict(stage=name,argv=argv,pid=p.pid,exit_code=p.returncode,seconds=time.monotonic()-start,
   stdout_bytes=len(stdout),stderr_bytes=len(stderr),stdout_sha256=sha(stdout),stderr_sha256=sha(stderr),
   stdout_EOF=True,stderr_EOF=True)
  records.append(row);dump(args.output/(name+"-process.json"),row)
  dump(args.output/"progress.json",dict(stage=name,status="COMPLETE" if p.returncode==0 else "FAIL",completed=records))
  print(json.dumps(row,sort_keys=True),flush=True)
  need(p.returncode==0,"complete actual stage succeeded: "+name)
 try:
  actual=args.output/"actual"
  stage("actual-additional844",[str(actual_python),"-I","-B",str(HERE/"qualify.py"),
   "--build",str(builds[0]),"--second-build",str(builds[1]),
   "--expected-first-build-sha256",BUILD_SHAS[0],"--expected-second-build-sha256",BUILD_SHAS[1],
   "--expected-qualifier-sha256",mixed_own["inputs"]["qualify.py"],
   "--expected-source-contract-sha256",MIXED_CONTRACT,"--expected-additional-contract-sha256",CONTRACT,
   "--oracle-lock",str(lock),"--output",str(actual)])
  report=(actual/"report.json").read_bytes();value=json.loads(report)
  need(value["status"]=="PASS_ADDITIONAL844_MISH_SELU_MIXED_GRAPHS"
   and value["cases"]==844 and value["backward_successes"]==1496 and value["native_processes"]==106,
   "all declared actual new cases and child processes")
  stage("complete-additional844-pure-replay",[str(pure_python),"-I","-S","-B",str(HERE/"read_record.py"),
   "--directory",str(actual),"--expected-report-sha256",sha(report),"--output",str(args.output/"readback")])
  replay=(args.output/"readback/report.json").read_bytes();result=json.loads(replay)
  need(result["status"]=="PASS_ALL_ADDITIONAL844_MISH_SELU_MIXED_PREDICATES"
   and result["source_sha256"]==SOURCE and result["native_sha256"]==NATIVE
   and result["cases"]==844 and result["backward_successes"]==1496
   and result["native_processes"]==106,"complete new numerical and physical readback")
  need(Path(__file__).read_bytes()==this and (HERE/"source-contract.json").read_bytes()==own_raw,
   "coordinator and whole additional source contract remain unchanged")
  for name,pin in own["inputs"].items():need(sha((HERE/name).read_bytes())==pin,"all complete source inputs unchanged")
  final=dict(schema="heptatorch.final1083.additional-mixed.executed-chain.v1",
   status="PASS_ADDITIONAL844_ACTUAL_AND_COMPLETE_PURE_REPLAY",source_sha256=SOURCE,native_sha256=NATIVE,
   functions=1083,cases=844,backward_successes=1496,native_processes=106,source_contract_sha256=CONTRACT,
   native_report_sha256=sha(report),pure_report_sha256=sha(replay),stages=records,
   coordinator_sha256=sha(this),same_original_native_and_reference_gate=True,
   no_new_compiler_execution=True,mutation_cases=0,glu_mixed_cases=0,
   original1092_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  dump(args.output/"report.json",final);print(json.dumps(final,sort_keys=True),flush=True)
 except BaseException:
  dump(args.output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),stages=records,
   qualification_transferred=False,full_pytorch_rewrite_complete=False));raise
if __name__=="__main__":main()
