#!/usr/bin/env python3
"""Two bounded branches on one authoritative1119 cold pair; no compile or automatic retry."""
import argparse,hashlib,importlib.util,json,os,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=ROOT.parent
SOURCE="a34c68c178956dab15d130ace1fae98b6465c6548ab255b6a80409e48e3d2a17"
PROJECT="133597d8e6b774081b44d72bc9b7631991539a7c833ec7d4c8b78e40bca97bf0"
CONTRACT="027193c3e00baaf07470d8e9b0ec78eb7d1fa103940d2c84c5c1e12686be839a"
COLD=BASE/"integrated-activation1119/cold-v1"
JOB="1a260f365c8-10ced-507f"
DIRECTORIES=dict(resource="integrated_activation1119_mixed_resource_v4",
 additional="integrated_activation1119_additional_mixed",cross="integrated_activation1119_cross_ops_mixed_v2")
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def data(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def dump(p,v):p.write_bytes(data(v))
def read(p,pin=None):
 a=p.lstat();need(p.is_file() and not p.is_symlink() and a.st_nlink==1,"regular private qualification input")
 b=p.read_bytes();z=p.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(z) and len(b)==a.st_size and (pin is None or sha(b)==pin),"entire immutable qualified input")
 return b
def load(p,name,pin):
 b=read(p,pin);s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m
 exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and sys.flags.isolated
  and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and Path.cwd().resolve()==ROOT
  and "torch" not in sys.modules,"isolated unoptimized source-only coordinator")
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--branch",choices=("base-resource","additional-cross"),required=True)
 parser.add_argument("--expected-coordinator-sha256",required=True)
 parser.add_argument("--expected-execution-contract-sha256",required=True)
 a=parser.parse_args();this=read(Path(__file__).resolve(),a.expected_coordinator_sha256)
 manifest_raw=read(HERE/"execution-contract.json",a.expected_execution_contract_sha256);manifest=json.loads(manifest_raw)
 need(manifest["schema"]=="heptatorch.final1119.two-branch-execution-source.v1"
  and manifest["source_sha256"]==SOURCE and manifest["project_sha256"]==PROJECT
  and manifest["source_contract_sha256"]==CONTRACT and manifest["functions"]==1119
  and manifest["cold_job_id"]==JOB and manifest["native_qualification_transferred"] is False,
  "one predeclared final candidate execution source")
 def unchanged():
  need(read(Path(__file__).resolve())==this and read(HERE/"execution-contract.json")==manifest_raw,"entire coordinator contract unchanged")
  for relative,pin in manifest["static_inputs"].items():
   p=ROOT/relative;need(p.resolve()==p and p.is_relative_to(ROOT/"tools/current_runtime"),"bounded repository source")
   read(p,pin)
 unchanged()
 mixed=ROOT/"tools/current_runtime/integrated_activation1052_mixed_ownership1119"
 mo=json.loads(read(mixed/"source-contract.json",manifest["mixed_contract_sha256"]))
 need(mo["candidate_source_sha256"]==SOURCE and mo["candidate_project_sha256"]==PROJECT
  and mo["candidate_contract_sha256"]==CONTRACT and mo["candidate_functions"]==1119
  and mo["inputs"]["qualify.py"]==manifest["mixed_qualifier_sha256"],"frozen original1092 producer identity")
 out=BASE/("integrated-activation1119/mixed-"+a.branch+"-v1")
 need(not out.exists(),"fresh branch output");out.mkdir(parents=True)
 (out/"executed-coordinator.py").write_bytes(this);(out/"execution-contract.json").write_bytes(manifest_raw)
 pool=BASE/("oracle-replicas/parallel-v2" if a.branch=="base-resource" else "parallel-v3")
 actual_python=pool/"oracle/bin/python";pure_python=pool/"python-base/bin/python3.12";lock=pool/"strict-oracle.lock"
 need(actual_python.is_file() and pure_python.is_file(),"the assigned private interpreter and matching lock")
 env=dict(os.environ,ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",
  PATH="/bin:/usr/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8")
 records=[];reports={};native_sha=None
 def stage(name,argv):
  unchanged();dump(out/"progress.json",dict(stage=name,status="RUNNING",completed=records))
  print(json.dumps(dict(stage=name,status="RUNNING"),sort_keys=True),flush=True)
  started=time.monotonic();op=out/(name+".stdout");ep=out/(name+".stderr")
  with op.open("xb") as stdout,ep.open("xb") as stderr:
   child=subprocess.Popen([str(v) for v in argv],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr)
   exit_code=child.wait()
  stdout=op.read_bytes();stderr=ep.read_bytes()
  row=dict(stage=name,argv=[str(v) for v in argv],pid=child.pid,exit_code=exit_code,seconds=time.monotonic()-started,
   stdout_bytes=len(stdout),stderr_bytes=len(stderr),stdout_sha256=sha(stdout),stderr_sha256=sha(stderr),
   stdout_EOF=True,stderr_EOF=True,automatic_retry=False)
  records.append(row);dump(out/(name+"-process.json"),row)
  dump(out/"progress.json",dict(stage=name,status="COMPLETE" if exit_code==0 else "FAIL",completed=records))
  print(json.dumps(row,sort_keys=True),flush=True);need(exit_code==0,"actual stage failed: "+name);unchanged()
 def check_report(path,status,counts,pure=False):
  raw=read(path);v=json.loads(raw)
  need(v["status"]==status and v["source_sha256"]==SOURCE and v["native_sha256"]==native_sha and v["functions"]==1119,
   "actual report for the exact final image")
  for key,value in counts.items():need(v[key]==value,"complete report denominator: "+key)
  if pure:
   need(v["native_executed_by_reader"] is False and v["Torch_executed_by_reader"] is False
    and v["compiler_executed_by_reader"] is False and v["producer_numerical_counters_exactly_equal"] is True
    and v["complete_two_cold_and_actual_source_inverse_replayed"] is True,"complete independent physical/numeric pure replay")
  else:need(v["native_executed"] is True and v["Torch_executed"] is True and v["two_complete_cold_builds_checked"] is True,
   "actual complete native and reference execution")
  reports[str(path.relative_to(out))]=dict(bytes=len(raw),sha256=sha(raw),status=status,counts=counts)
  return raw,v
 try:
  started=time.monotonic();last=-61.
  while not ((COLD/"chain.json").is_file() and (COLD/"authoritative-terminal.json").is_file()):
   need(not (COLD/"failure.json").exists(),"unique final1119 cold failed; no native qualification")
   elapsed=time.monotonic()-started;need(elapsed<21600,"bounded single authoritative cold wait")
   if elapsed-last>=60:
    dump(out/"progress.json",dict(stage="waiting-unique-final1119-cold",seconds=elapsed,cold_job_id=JOB,native_started=False))
    print(json.dumps(dict(stage="waiting-unique-final1119-cold",seconds=elapsed,cold_job_id=JOB)),flush=True);last=elapsed
   time.sleep(5)
  chain=json.loads(read(COLD/"chain.json"));native_sha=chain["native_sha256"]
  role="resource" if a.branch=="base-resource" else "additional"
  directory=ROOT/"tools/current_runtime"/DIRECTORIES[role]
  binder=load(directory/"candidate_identity.py","final1119_unique_cold_binding",manifest["candidate_identity_sha256"])
  identity=json.loads(read(mixed/"candidate-derivation.json",mo["inputs"]["candidate-derivation.json"]))["candidate"]
  bound,cold=binder.bind_candidate(identity,native_sha);dump(out/"actual-cold-identity-binding.json",cold)
  builds=[Path(p) for p in cold["build_directories"]];build_shas=cold["build_sha256"]
  common=["--build",builds[0],"--second-build",builds[1],"--expected-first-build-sha256",build_shas[0],
   "--expected-second-build-sha256",build_shas[1],"--expected-qualifier-sha256",manifest["mixed_qualifier_sha256"],
   "--expected-source-contract-sha256",manifest["mixed_contract_sha256"],"--oracle-lock",lock]
  def seal(role):
   d=ROOT/"tools/current_runtime"/DIRECTORIES[role]
   argv=[pure_python,"-I","-S","-B",d/"candidate_seal.py","--expected-mixed-contract-sha256",manifest["mixed_contract_sha256"],
    "--expected-native-sha256",native_sha]
   if role=="resource":argv+=["--mixed-directory",mixed]
   stage("seal-"+role,argv)
   raw=read(d/"source-contract.json");own=json.loads(raw)
   need(own["source_sha256"]==SOURCE and own["native_sha256"]==native_sha and own["functions"]==1119
    and own["mixed_contract_sha256"]==manifest["mixed_contract_sha256"],"fresh actual image binding")
   for n,p in own["inputs"].items():read(d/n,p)
   dump(out/(role+"-source-contract.json"),own);return d,sha(raw),own
  if a.branch=="base-resource":
   stage("actual-original1092",[actual_python,"-I","-B",mixed/"qualify.py",*common,"--output",out/"strict1092"])
   raw,actual=check_report(out/"strict1092/report.json","PASS_STRICT_MIXED_GRAPHS_ALIASES_RELEASE_AND_ROLLBACK",
    dict(cases=1092,backward_attempts=2002,backward_successes=1848,saved_version_refusals=154,native_processes=137))
   reader=ROOT/manifest["original_reader"]
   stage("pure-original1092",[pure_python,"-I","-S","-B",reader,"--directory",out/"strict1092",
    "--expected-report-sha256",sha(raw),"--expected-reader-sha256",manifest["original_reader_sha256"],
    "--expected-reader-contract-sha256",manifest["original_reader_contract_sha256"],
    "--expected-native-sha256",native_sha,"--output",out/"readback1092"])
   check_report(out/"readback1092/report.json","PASS_ALL1092_NUMERICAL_LIFECYCLE_AND_COMPLETE_PHYSICAL_REPLAY",
    dict(cases=1092,backward_attempts=2002,backward_successes=1848,saved_version_refusals=154,native_processes=137),True)
   d,pin,own=seal("resource")
   stage("actual-resource2",[actual_python,"-I","-B",d/"qualify.py",*common,
    "--expected-resource-contract-sha256",pin,"--output",out/"resource2"])
   raw,actual=check_report(out/"resource2/report.json","PASS_ACTUAL_MIXED_BACKWARD_OOM_ROLLBACK_AND_RECOVERY",
    dict(cases=2,backward_successes=4,real_allocation_refusals=6,native_processes=2))
   stage("pure-resource2",[pure_python,"-I","-S","-B",d/"read_record.py","--directory",out/"resource2",
    "--expected-report-sha256",sha(raw),"--output",out/"readback-resource2"])
   check_report(out/"readback-resource2/report.json","PASS_ALL_ADDITIONAL_MIXED_RESOURCE_AND_ORIGINAL_NUMERIC_PREDICATES",
    dict(cases=2,backward_successes=4,real_allocation_refusals=6,native_processes=2),True)
  else:
   for role,total,backwards,saved,children,actual_status,pure_status,reader_relative in (
    ("additional",844,1496,0,106,"PASS_ADDITIONAL844_MISH_SELU_MIXED_GRAPHS","PASS_ALL_ADDITIONAL844_MISH_SELU_MIXED_PREDICATES","readback_v3/read_record.py"),
    ("cross",4014,5826,1082,502,"PASS_CROSS4014_GLU_PRELU_NAN_MIXED_GRAPHS","PASS_ALL_CROSS4014_GLU_PRELU_NAN_MIXED_PREDICATES","readback/read_record.py")):
    d,pin,own=seal(role);actual_dir=out/(role+"-actual");readback=out/(role+"-readback")
    stage("actual-"+role,[actual_python,"-I","-B",d/"qualify.py",*common,
     "--expected-additional-contract-sha256",pin,"--output",actual_dir])
    raw,actual=check_report(actual_dir/"report.json",actual_status,
     dict(cases=total,backward_attempts=backwards+saved,backward_successes=backwards,saved_version_refusals=saved,native_processes=children))
    reader=d/reader_relative;proof=reader.with_suffix(".derivation.json")
    stage("pure-"+role,[pure_python,"-I","-S","-B",reader,"--directory",actual_dir,"--expected-report-sha256",sha(raw),
     "--expected-reader-sha256",own["inputs"][reader_relative],"--expected-derivation-sha256",sha(read(proof)),
     "--output",readback])
    check_report(readback/"report.json",pure_status,
     dict(cases=total,backward_successes=backwards,saved_version_refusals=saved,native_processes=children),True)
  unchanged()
  result=dict(schema="heptatorch.final1119.mixed-executed-branch.v1",status="PASS_COMPLETE_"+a.branch.upper().replace("-","_")+"_NATIVE_AND_PURE",
   source_sha256=SOURCE,project_sha256=PROJECT,source_contract_sha256=CONTRACT,native_sha256=native_sha,functions=1119,
   branch=a.branch,oracle_pool=str(pool),oracle_lock=str(lock),cold_job_id=JOB,
   execution_contract_sha256=a.expected_execution_contract_sha256,coordinator_sha256=sha(this),
   actual_cold_binding_sha256=sha(read(out/"actual-cold-identity-binding.json")),stages=records,reports=reports,
   automatic_retry=False,compiler_executed=False,prior_native_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  dump(out/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  dump(out/"failure.json",dict(status="FAIL",branch=a.branch,source_sha256=SOURCE,native_sha256=native_sha,
   traceback=traceback.format_exc(),stages=records,completed_reports=reports,
   automatic_retry=False,prior_native_qualification_transferred=False,full_pytorch_rewrite_complete=False))
  raise
if __name__=="__main__":main()
