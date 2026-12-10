#!/usr/bin/env python3
"""Run one admitted final1083 inherited diagnostic without rerunning the frozen24."""
import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];POOL=ROOT.parent/"parallel-v3"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise AssertionError(message)
def dump(path,row):path.write_text(json.dumps(row,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules and Path.cwd().resolve()==ROOT,"isolated actual pure coordinator")
 parser=argparse.ArgumentParser();parser.add_argument("--output",type=Path,required=True);parser.add_argument("--expected-source-contract-sha256",required=True);args=parser.parse_args()
 out=args.output.absolute();need(out.resolve()==out and not out.exists(),"new canonical diagnostic output")
 raw=(HERE/"source-contract.json").read_bytes();need(sha(raw)==args.expected_source_contract_sha256,"external source contract pin")
 own=json.loads(raw)
 for name,digest in own["inputs"].items():need(sha((HERE/name).read_bytes())==digest,"every declared original diagnostic source")
 out.mkdir(parents=True);(out/"executed-run.py").write_bytes(Path(__file__).read_bytes());(out/"declared-source-contract.json").write_bytes(raw)
 argv=[str(POOL/"oracle/bin/python"),"-I","-B",str(HERE/"qualify.py"),"--operator","all","--output",str(out/"all"),"--oracle-lock",str(POOL/"strict-oracle.lock"),"--expected-source-contract-sha256",args.expected_source_contract_sha256]
 env=dict(PATH="/bin:/usr/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8",ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
 print(json.dumps(dict(status="RUNNING_FINAL1083_SOURCE_ADMISSION_THEN_SAME_POOL3_LOCK",argv=argv),sort_keys=True),flush=True)
 start=time.monotonic()
 with (out/"worker.stdout").open("xb") as stdout,(out/"worker.stderr").open("xb") as stderr:
  p=subprocess.Popen(argv,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr)
  dump(out/"running-process.json",dict(argv=argv,pid=p.pid,source_contract_sha256=args.expected_source_contract_sha256))
  code=p.wait()
 stdout=(out/"worker.stdout").read_bytes();stderr=(out/"worker.stderr").read_bytes()
 record=dict(argv=argv,pid=p.pid,exit_code=code,seconds=time.monotonic()-start,stdout_bytes=len(stdout),stderr_bytes=len(stderr),
  stdout_sha256=sha(stdout),stderr_sha256=sha(stderr),both_process_output_files_closed_after_actual_wait=True,source_contract_sha256=args.expected_source_contract_sha256)
 child=out/"all/report.json"
 if child.exists():
  report_raw=child.read_bytes();report=json.loads(report_raw);record.update(report_sha256=sha(report_raw),cases=report["cases"],passed=report["passed"],failed=report["failed"],status=report["status"])
 dump(out/"process.json",record);print(json.dumps(record,sort_keys=True),flush=True)
 need(code==0 and record.get("cases")==12,"one complete twelve-case softmax diagnostic process")
 for name,digest in own["inputs"].items():need(sha((HERE/name).read_bytes())==digest,"all source inputs unchanged")
 dump(out/"report.json",dict(status="DIAGNOSTIC_COMPLETED",worker=record,
  observed_case_passes=record["passed"],observed_case_failures=record["failed"],
  diagnostic_exit0_not_equal_to_native_gate_PASS=True,single_final1083_candidate=True,
  qualification_transferred_to1083=False,original24_gate_unchanged=True,full_native_qualification_claimed=False))
if __name__=="__main__":main()
