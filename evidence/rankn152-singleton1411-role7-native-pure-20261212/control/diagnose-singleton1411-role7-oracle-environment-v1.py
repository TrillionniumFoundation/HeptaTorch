#!/usr/bin/env python3
"""Readonly diagnosis of e524 oracle setup; no HIA process, no numerical case, no budget changes."""
from pathlib import Path
import ast,fcntl,hashlib,json,os,runpy,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs"
O=B/"rankn152-singleton1411-role7-oracle-environment-diagnosis-v1"
FAILED=B/"rankn152-singleton1411-original-role7-native-v1"
PINS={
 str(T/"parameterized_elu_layout_f32/qualify.py"):"83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539",
 str(R/"tests/pytorch_oracle.py"):"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae",
 str(C/"rankn152-resource12-native-v2-actual-authority.json"):"b0268c17f802c287302cf6838f47a2649900b5dc66ff3ad9abdeddaab470470c",
 str(C/"rankn152-singleton1411-original-role7-native-actual-authority-v1.json"):"6f1d55d1abf1f97b5fa2da7e873a45679ce1dd747c3c96b8f9ac4fa3375c7648",
 str(C/"rankn152-singleton1411-original-role7-native-intent-v1.json"):"5c8bb32ea2da8f5e7e197438e32b4278081a6ca6a5f1bee3b1e7c92a14f0934f",
 str(FAILED/"failure.json"):"105fc5ee8c4585000a64c6aabb94625363e56540b14983da1c7b13280614421d",
 str(T/"rankn_i64_dims_singleton_role7_v1/qualify.py"):"63d598904f638228742917d2d9b4d88f77849ec461683c901c09a463f72f4a42"
}
READS={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(path,pin=None):
 path=Path(path);before=path.lstat();need(stat.S_ISREG(before.st_mode)and not path.is_symlink()and before.st_nlink==1,"regular original input")
 raw=path.read_bytes();after=path.lstat()
 need((before.st_dev,before.st_ino,before.st_size,before.st_mode,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mode,after.st_mtime_ns,after.st_ctime_ns),"complete unchanged read")
 need(pin is None or sha(raw)==pin,"full original pin "+str(path))
 row=dict(bytes=len(raw),sha256=sha(raw));need(str(path)not in READS or READS[str(path)]==row,"one input identity");READS[str(path)]=row;return raw
def dump(path,obj):
 with Path(path).open("xb")as f:f.write((json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def tool(value):
 need(value["isError"]is False,"actual original H success")
 texts=[x["text"]for x in value["content"]if x["type"]=="text"];need(len(texts)==1,"whole original H text");return json.loads(texts[0])
def deny(event,args):
 if event in("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty","os.exec","resource.prlimit","resource.setrlimit"):
  raise RuntimeError("diagnosis forbids all candidate execution and resource limit changes")
def main():
 need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch"not in sys.modules and Path.cwd()==R,"same isolated interpreter before Torch")
 O.mkdir(exist_ok=False);sys.addaudithook(deny)
 for path,pin in PINS.items():read(path,pin)
 old=json.loads(read(C/"rankn152-resource12-native-v2-actual-authority.json"))
 failed=json.loads(read(C/"rankn152-singleton1411-original-role7-native-actual-authority-v1.json"))
 intent=json.loads(read(C/"rankn152-singleton1411-original-role7-native-intent-v1.json"))
 terminal=tool(failed["terminal"]);request=failed["launch_request"]
 need(terminal["job_id"]=="1a269eb350a-10ced-e524"and terminal["state"]=="failed"and terminal["exit_code"]==1
  and terminal["terminal_publication_confirmed"]is True and terminal["output_complete"]is True,"retained e524 genuine failed terminal")
 need(request==intent["launch_request"]and old["job_id"]=="1a2698a7f1e-10ced-db47","whole failed request and original resource request")
 fr=json.loads(read(FAILED/"failure.json"));need(fr["stage"]=="actual-strict-oracle"and fr["completed_cases"]==0 and fr["processes"]==[]and fr["owner_files"]=={}and fr["cleanup_errors"]==[],"failure happened before any native child")
 need(not any(FAILED.glob("native-*"))and not(FAILED/"actual.jsonl").exists(),"no native process directory or actual case record")
 need(request["env"]=={"PYTHONDONTWRITEBYTECODE":"1"},"exact original failed explicit environment")
 need(old["request"]["env"]=={"PYTHONHASHSEED":"0","ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"},"all and only original fixed oracle environment")
 def lock_arg(r):
  return r["args"][r["args"].index("--oracle-lock")+1]
 lock_path=B/"native-activation-oracle-v1/strict-oracle.lock"
 need(lock_arg(request)==lock_arg(old["request"])==str(lock_path),"same unchanged original exclusive oracle lock")
 strict=read(T/"parameterized_elu_layout_f32/qualify.py").decode();module=ast.parse(strict)
 fn=next(n for n in module.body if isinstance(n,ast.FunctionDef)and n.name=="start_oracle")
 calls=[n for n in ast.walk(fn)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="need"and len(n.args)==2
  and isinstance(n.args[1],ast.Constant)and n.args[1].value=="exact locked wheel, AVX2 backend and one CPU thread"]
 need(len(calls)==1 and isinstance(calls[0].args[0],ast.BoolOp)and isinstance(calls[0].args[0].op,ast.And)and len(calls[0].args[0].values)==4,"whole frozen exact joint predicate")
 oracle=R/"tests/pytorch_oracle.py";lockfile=R/"compatibility/pytorch-oracle-lock.json";read(lockfile);read(R/"compatibility/upstream-lock.json")
 # The exact original module runs its eleven provenance checks and one-thread setup.
 # Its main numerical/native entry is not called; the audit hook forbids all process creation.
 with lock_path.open("a+b")as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  argv=sys.argv
  try:
   sys.argv=[str(oracle),str(O/"NO_NATIVE_EXECUTABLE"),str(O/"oracle-error.json"),str(lockfile)]
   original=runpy.run_path(str(oracle),run_name="heptatorch_elu_layout_actual_oracle")
  finally:sys.argv=argv
  torch=original["torch"];provenance=original["PROVENANCE"]
  need(provenance["status"]=="PASS"and len(provenance["checks"])==11 and all(v is True for v in provenance["checks"].values()),"all unchanged eleven original provenance checks")
  observations=dict(version=str(torch.__version__),git_version=torch.version.git_version,cpu_capability=torch.backends.cpu.get_cpu_capability(),threads=torch.get_num_threads())
  results=[]
  for node in calls[0].args[0].values:
   expression=ast.get_source_segment(strict,node);actual=eval(compile(ast.Expression(body=node),str(T/"parameterized_elu_layout_f32/qualify.py"),"eval"),{"torch":torch})
   need(type(actual)is bool,"actual original predicate boolean")
   results.append(dict(expression=expression,result=actual))
  joint=eval(compile(ast.Expression(body=calls[0].args[0]),str(T/"parameterized_elu_layout_f32/qualify.py"),"eval"),{"torch":torch})
  need(joint==all(x["result"]for x in results),"original full expression and exact conjuncts")
 names=sorted(set(old["request"]["env"])|set(request["env"]))
 environment={k:os.environ.get(k)for k in names}
 for path,row in list(READS.items()):need(len(read(path,row["sha256"]))==row["bytes"],"all original inputs unchanged")
 report=dict(schema="heptatorch.rankn152.singleton1411.role7.oracle-environment-diagnosis.v1",
  status="PASS_READONLY_ORIGINAL_PREDICATE_OBSERVATION_ONLY",retained_failed_job="1a269eb350a-10ced-e524",
  original_failed_request=request,original_resource_request=old["request"],actual_interpreter=sys.executable,actual_named_environment=environment,
  original_oracle_lock=str(lock_path),original_joint_predicate=ast.get_source_segment(strict,calls[0].args[0]),
  observations=observations,original_conjuncts=results,original_joint_result=joint,original_provenance=provenance,
  candidate_processes_executed=0,native_executed=False,reference_cases_executed=0,numerical_qualification=False,
  old_or_new_resource_limits_changed=False,original_failure_unchanged=True,source_inputs=READS)
 dump(O/"report.json",report);print(json.dumps(report,sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.is_dir()and not(O/"failure.json").exists():dump(O/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),native_executed=False))
  raise
