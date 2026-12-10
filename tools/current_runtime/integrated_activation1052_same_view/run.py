#!/usr/bin/env python3
"""Parallel source admissions, one locked actual oracle, all four preserved diagnostic outcomes."""
import argparse,concurrent.futures,hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
POOL=ROOT.parent/"native-activation-oracle-v1"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise AssertionError(message)
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules,"fresh pure coordinator")
 parser=argparse.ArgumentParser()
 parser.add_argument("--output",type=Path,required=True)
 parser.add_argument("--expected-source-contract-sha256",required=True)
 args=parser.parse_args()
 root=args.output.absolute()
 need(root.resolve()==root and not root.exists() and Path.cwd().resolve()==ROOT,"fresh canonical diagnostic root")
 raw=(HERE/"source-contract.json").read_bytes();need(sha(raw)==args.expected_source_contract_sha256,"external declared same-view contract")
 own=json.loads(raw)
 for name,digest in own["inputs"].items():need(sha((HERE/name).read_bytes())==digest,"complete actual frozen same-view source")
 root.mkdir(parents=True)
 (root/"executed-run.py").write_bytes(Path(__file__).read_bytes())
 (root/"declared-source-contract.json").write_bytes(raw)
 environment=dict(PATH="/bin:/usr/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8",ATEN_CPU_CAPABILITY="avx2",
                  OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
 records=[]
 def worker(name):
  argv=[str(POOL/"oracle/bin/python"),"-I","-B",str(HERE/"qualify.py"),"--operator",name,
        "--output",str(root/name),"--oracle-lock",str(POOL/"strict-oracle.lock"),
        "--expected-source-contract-sha256",args.expected_source_contract_sha256]
  print(json.dumps(dict(operator=name,status="RUNNING_SOURCE_ADMISSION_THEN_SHARED_ORACLE_LOCK"),sort_keys=True),flush=True)
  start=time.monotonic()
  p=subprocess.Popen(argv,cwd=ROOT,env=environment,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  out,err=p.communicate()
  (root/(name+".stdout")).write_bytes(out);(root/(name+".stderr")).write_bytes(err)
  row=dict(operator=name,argv=argv,pid=p.pid,exit_code=p.returncode,seconds=time.monotonic()-start,
           stdout_bytes=len(out),stderr_bytes=len(err),stdout_sha256=sha(out),stderr_sha256=sha(err),
           stdout_EOF=True,stderr_EOF=True)
  report=root/name/"report.json"
  if report.exists():
   body=report.read_bytes();j=json.loads(body)
   row.update(report_sha256=sha(body),cases=j["cases"],passed=j["passed"],failed=j["failed"],status=j["status"])
  dump(root/(name+"-process.json"),row)
  return row
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  futures=[pool.submit(worker,name) for name in ("mish","tanhshrink","softsign","logsigmoid")]
  for future in concurrent.futures.as_completed(futures):
   row=future.result();records.append(row)
   dump(root/"progress.json",dict(completed=records))
   print(json.dumps(row,sort_keys=True),flush=True)
 need(len(records)==4,"all actual diagnostic worker processes terminated")
 for name,digest in own["inputs"].items():need(sha((HERE/name).read_bytes())==digest,"all original same-view source bytes unchanged")
 success=all(row["exit_code"]==0 and row.get("cases")==6 for row in records)
 result=dict(schema="heptatorch.same-view.independent-four-native-diagnostic.v1",
  status="DIAGNOSTIC_COMPLETED" if success else "DIAGNOSTIC_EXECUTION_INCOMPLETE",
  source_contract_sha256=args.expected_source_contract_sha256,workers=records,
  observed_case_passes=sum(row.get("passed",0) for row in records),
  observed_case_failures=sum(row.get("failed",0) for row in records),
  actual_same_pool_oracle_workers_serialized_by_shared_lock=True,
  original_mixed1092_pool_untouched=True,full_native_qualification_claimed=False,
  diagnostic_exit0_not_equal_to_native_gate_PASS=True,full_pytorch_rewrite_complete=False)
 dump(root/"report.json",result)
 print(json.dumps({key:result[key] for key in ("status","observed_case_passes","observed_case_failures")},sort_keys=True),flush=True)
 need(success,"all four actual reference/native diagnostic producers must finish")
if __name__=="__main__":main()
