#!/usr/bin/env python3
"""One bounded final1083 continuation for the frozen inherited60+12 and their complete pure replays."""
import argparse,hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
BASE=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ROOT=BASE/"HeptaTorch"
POOL=BASE/"parallel-v3"
ATTEMPT=BASE/"integrated-activation1083/attempt-v1"
DEPENDENCY=BASE/"integrated-activation1083/mixed-sameview-dependency-v1"
SAME_ACTUAL=BASE/"integrated-activation1083/same-view-qualification-v1"
SAME_SOURCE=ROOT/"tools/current_runtime/integrated_activation1083_same_view"
OUTPUT=BASE/"integrated-activation1083/inherited-same-view-dependency-v1"
E=ROOT/"tools/current_runtime/integrated_activation1052_same_view_v2/evidence"
ADAPTER=E/"rebind_inherited1083.py"
ADAPTER_SHA="603dc0bc473b52b9d967cceecb92a193555189b65e109e0f7c132b4700781aac"
READER_SHA="4f0f07d84f41bf6aed15b9cdf97570a6960338702ca21fb6daee21fd0a6ff781"
READER_PROOF="751a059cdbfeacf3c22cf02f1df100ae392dc0c0ba561aba52bc4da7381c540a"
SOURCE="c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214"
PROJECT="427f2fe3d7ba54054a7f494e8fb1771efc460dd844edeab064b5556e6f7c211d"
CONTRACT="611532efcd68f27a6234f69ff36cc9896f54b3e911293bbeb57acb6c233c469b"
GROUPS=(
 ("integrated_activation1083_inherited_same_view","inherited-same-view-v1",60,"04046915fe4d039b05a62e2baf8aef616a1ab6447161f1fa405eaf9ceeff0f0c"),
 ("integrated_activation1083_inherited_softmax_same_view","inherited-softmax-same-view-v1",12,"bc34ea07196b61d77d8c67300941d38e21ef68ffb3566e02513daf74a234830b"))
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def data(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 a=path.lstat();need(path.is_file() and not path.is_symlink() and a.st_nlink==1,"regular single-link record")
 raw=path.read_bytes();b=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(key(a)==key(b) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"complete stable exact input")
 return raw
def save(path,v):
 raw=data(v);tmp=path.with_name(path.name+".new")
 with tmp.open("wb") as f:f.write(raw)
 tmp.replace(path)
def main():
 need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and sys.flags.isolated
  and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules
  and Path.cwd().resolve()==ROOT,"source-only isolated actual CPython3.12 coordinator")
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--expected-coordinator-sha256",required=True)
 args=p.parse_args();this=read(Path(__file__).resolve(),args.expected_coordinator_sha256)
 OUTPUT.mkdir(parents=True,exist_ok=False);(OUTPUT/"executed-coordinator.py").write_bytes(this)
 stages=[];completed=[]
 env=dict(PATH="/bin:/usr/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8",ATEN_CPU_CAPABILITY="avx2",
  OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
 def stage(name,argv):
  argv=[str(x) for x in argv];start=time.monotonic()
  child=subprocess.Popen(argv,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  save(OUTPUT/(name+"-launch.json"),dict(stage=name,argv=argv,pid=child.pid))
  print(json.dumps(dict(stage=name,status="RUNNING",pid=child.pid),sort_keys=True),flush=True)
  stdout,stderr=child.communicate()
  (OUTPUT/(name+".stdout")).write_bytes(stdout);(OUTPUT/(name+".stderr")).write_bytes(stderr)
  row=dict(stage=name,argv=argv,pid=child.pid,exit_code=child.returncode,seconds=time.monotonic()-start,
   stdout_bytes=len(stdout),stderr_bytes=len(stderr),stdout_sha256=sha(stdout),stderr_sha256=sha(stderr),
   stdout_EOF=True,stderr_EOF=True)
  stages.append(row);save(OUTPUT/(name+"-process.json"),row);save(OUTPUT/"processes.json",stages)
  print(json.dumps(row,sort_keys=True),flush=True)
  need(child.returncode==0,"actual complete child stage: "+name)
 try:
  read(ADAPTER,ADAPTER_SHA);read(E/"read_inherited1083.py",READER_SHA);read(E/"read_inherited1083.derivation.json",READER_PROOF)
  need((POOL/"oracle/bin/python").is_file() and (POOL/"python-base/bin/python3.12").is_file()
   and (POOL/"strict-oracle.lock").is_file(),"actual same pool3 reference Python and matching lock")
  for package,relative,count,pin in GROUPS:
   need(not (ROOT/"tools/current_runtime"/package).exists()
    and not (BASE/"integrated-activation1083"/relative).exists()
    and not (BASE/"integrated-activation1083"/(relative+"-pure")).exists(),"fresh unique inherited outputs")
  save(OUTPUT/"dependency.json",dict(status="WAITING_FOR_SAME_IMAGE_ORIGINAL24_TERMINAL",
   cold_job="1a26033b627-10ced-4146",native_dependency_job="1a260458260-10ced-4354",
   actual24_root=str(SAME_ACTUAL),source_sha256=SOURCE,no_new_cold_build=True,no_automatic_native_retry=True))
  began=time.monotonic()
  while not (SAME_ACTUAL/"report.json").exists():
   need(not (ATTEMPT/"failure.json").exists(),"unique final1083 cold failed")
   need(not (DEPENDENCY/"failure.json").exists(),"original24 dependency ended without its full actual report")
   need(time.monotonic()-began<=21600,"bounded same-image original24 dependency exceeded21600s")
   time.sleep(5)
  need(not (ATTEMPT/"failure.json").exists(),"no failed cold chain may be reused")
  chain=json.loads(read(ATTEMPT/"chain.json"));pair_raw=read(ATTEMPT/"two-cold/report.json");pair=json.loads(pair_raw)
  need(chain["status"]=="PASS_COMPLETE_SOURCE_SEAL_AND_TWO_COLD_BUILDS_ONLY"
   and chain["source_sha256"]==SOURCE and chain["source_contract_sha256"]==CONTRACT
   and chain["pair_report_sha256"]==sha(pair_raw) and pair["status"]=="PASS_TWO_COLD_BUILDS_ONLY"
   and pair["source_sha256"]==SOURCE and pair["functions"]==1083
   and pair["native_sha256"]==chain["native_sha256"],"same complete fixed source seal and actual cold pair")
  same_raw=read(SAME_ACTUAL/"report.json");same=json.loads(same_raw)
  own_raw=read(SAME_SOURCE/"source-contract.json",same["source_contract_sha256"]);own=json.loads(own_raw)
  need(same["status"]=="DIAGNOSTIC_COMPLETED"
   and same["observed_case_passes"]+same["observed_case_failures"]==24 and own["total_cases"]==24,
   "all original24 actually finished before using pool3")
  registry=json.loads(read(SAME_SOURCE/"registry.json",own["inputs"]["registry.json"]))
  entries=list(registry["candidates"].values())
  need(len(entries)==4 and len({json.dumps(x,sort_keys=True) for x in entries})==1,"one actual candidate for all original24")
  entry=entries[0]
  need(entry["source_sha256"]==SOURCE and entry["native_sha256"]==pair["native_sha256"]
   and entry["project_sha256"]==PROJECT and entry["contract_sha256"]==CONTRACT
   and entry["functions"]==1083,"all inherited fixtures use this exact same final native")
  (OUTPUT/"prior-original24-report.json").write_bytes(same_raw)
  (OUTPUT/"prior-original24-source-contract.json").write_bytes(own_raw)
  stage("bind-inherited72-sources",[POOL/"python-base/bin/python3.12","-I","-S","-B",ADAPTER,
   "--same-view-contract-sha256",sha(own_raw),"--expected-generator-sha256",ADAPTER_SHA,
   "--expected-reader-sha256",READER_SHA,"--expected-reader-derivation-sha256",READER_PROOF])
  for package,relative,count,gate_pin in GROUPS:
   source_dir=ROOT/"tools/current_runtime"/package;out=BASE/"integrated-activation1083"/relative
   raw=read(source_dir/"source-contract.json");contract=json.loads(raw)
   need(contract["total_cases"]==count and contract["inputs"]["gate.py"]==gate_pin
    and contract["inputs"]["evidence/read_record.py"]==READER_SHA,"unchanged fixed expanded fixtures and predeclared pure reader")
   stage(relative,[POOL/"python-base/bin/python3.12","-I","-S","-B",source_dir/"run.py",
    "--output",out,"--expected-source-contract-sha256",sha(raw)])
   actual_raw=read(out/"all/report.json");actual=json.loads(actual_raw)
   need(actual["cases"]==count and actual["passed"]+actual["failed"]==count
    and actual["source_sha256"]==SOURCE and actual["native_sha256"]==entry["native_sha256"]
    and actual["functions"]==1083 and actual["source_contract_sha256"]==sha(raw),
    "all actual inherited native cases retain exact candidate and source identity")
   pure=BASE/"integrated-activation1083"/(relative+"-pure")
   stage(relative+"-pure",[POOL/"python-base/bin/python3.12","-I","-S","-B",source_dir/"evidence/read_record.py",
    "--directory",out/"all","--expected-report-sha256",sha(actual_raw),"--source-directory",source_dir,"--output",pure])
   pure_raw=read(pure/"report.json");replayed=json.loads(pure_raw)
   need(replayed["status"]=="PASS_FAITHFUL_COMPLETE_SAME_VIEW_DIAGNOSTIC_REPLAY"
    and replayed["cases"]==count and replayed["original_native_passed"]==actual["passed"]
    and replayed["original_native_failed"]==actual["failed"] and replayed["source_sha256"]==SOURCE
    and replayed["native_sha256"]==entry["native_sha256"],"complete pure replay preserves every actual PASS and FAIL")
   completed.append(dict(package=package,cases=count,passed=actual["passed"],failed=actual["failed"],
    source_contract_sha256=sha(raw),actual_report_sha256=sha(actual_raw),pure_report_sha256=sha(pure_raw)))
   save(OUTPUT/"completed.json",completed)
  passed=sum(x["passed"] for x in completed);failed=sum(x["failed"] for x in completed)
  need(passed+failed==72,"all exact60 plus12 inherited fixtures completed")
  read(Path(__file__).resolve(),args.expected_coordinator_sha256);read(ADAPTER,ADAPTER_SHA)
  report=dict(status="PASS_ALL72_INHERITED_SAME_VIEW_AND_COMPLETE_PURE_REPLAYS" if failed==0 else "FAIL_INHERITED_SAME_VIEW_PRESERVED_BY_PURE_REPLAY",
   source_sha256=SOURCE,native_sha256=entry["native_sha256"],functions=1083,cases=72,passed=passed,failed=failed,
   original24_report_sha256=sha(same_raw),old_failed_fixtures_byte_identical=True,
   original_failures_reclassified=False,all_actual_native_and_reference_custody_checked=True,
   all_complete_pure_replays_passed=True,stages=stages,groups=completed,
   qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(OUTPUT/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
  need(failed==0,"all actual inherited same-view native predicates passed")
 except BaseException:
  save(OUTPUT/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),stages=stages,completed=completed,
   no_automatic_native_retry=True,qualification_transferred=False,full_pytorch_rewrite_complete=False))
  raise
if __name__=="__main__":main()
