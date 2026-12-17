#!/usr/bin/env python3
"""Run the unchanged fresh-reference and native four-case supervisors on the frozen actual2912 image."""
import hashlib,importlib.util,json,os,resource,shutil,sys,traceback
from pathlib import Path
ROOT=Path("/dev/shm/heptatorch-fiveaxis2912-fourgate-v1")
S=Path("/dev/shm/heptatorch-fiveaxis2912-source-hosted-v1/readback-v1/selected/execution")
C=Path("/dev/shm/heptatorch-fiveaxis2912-native-v1")
PREFIX=Path("/workspace/scratch/c10d27f434b9/torch-reference-recovery/selected-reference-v2/prefix")
def need(x,m):
 if not x:raise AssertionError(m)
def pin(p):
 p=Path(p)
 with p.open("rb") as f:return {"bytes":p.stat().st_size,"sha256":hashlib.file_digest(f,"sha256").hexdigest()}
def save(p,d):p.write_text(json.dumps(d,sort_keys=True,indent=2)+"\n")
def load(p,digest):
 need(pin(p)["sha256"]==digest,"fixed capture producer")
 spec=importlib.util.spec_from_file_location("actual2912_original_complete_capture",p)
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 need(pin(p)["sha256"]==digest,"producer unchanged on load")
 return m
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"-I -S -B")
need(not (ROOT/"reference-v1").exists() and not (ROOT/"native-v1").exists(),"unique new population execution")
repo=S/"repository"
five=repo/"tests/typed_leaf_five_active4_v1"
support=C/"repo/tests/typed_leaf_five_axis2904_v1"
copies={
 five/"fixture/five-active4.py":ROOT/"fixture/five-active4.py",
 five/"reference.py":ROOT/"reference.py",
 five/"source-admission.json":ROOT/"source-admission.json",
 five/"reference-source-inverse.json":ROOT/"reference-source-inverse.json",
 repo/"tests/typed_leaf_four_active4_v1/fixture/four-active4.py":ROOT/"basis-four-active4.py",
 support/"run-five.py":ROOT/"run-five.py",
 support/"run-five-source-inverse.json":ROOT/"run-five-source-inverse.json",
 support/"binding.py":ROOT/"fixed-binding-original.py",
 support/"binding-source-inverse.json":ROOT/"binding-source-inverse.json",
}
for p in sorted((five/"fixture/source").iterdir()):
 if p.is_file():copies[p]=ROOT/"fixture/source"/p.name
copy_report=[]
for source,target in copies.items():
 need(not target.exists(),"copy destination fresh")
 target.parent.mkdir(parents=True,exist_ok=True)
 before=pin(source);shutil.copy2(source,target)
 need(pin(source)==before==pin(target),"entire source copied without transformation")
 copy_report.append({"source":str(source),"copy":str(target),**before})
save(ROOT/"original-source-copies.json",copy_report)
builder_path=S/"candidate-producer/build.py"
builder=load(builder_path,"7adb39a2ce997edb03b5afe3f212fbb477a5c6418e2db47ae816da17c42b4c6a")
need(pin(ROOT/"fixture/five-active4.py")=={"bytes":25600,"sha256":"b9b43a9e40f7a1e8170b4cf5895c42748086df79093b9a2303806bdc315ad635"},"exact new4 fixture")
need(pin(ROOT/"run-five.py")["sha256"]=="3306dcb0f0b0341729b2d4ed0fc8f8bebac1405e04c2cf79007f2ba5a76e9011","original frozen native supervisor")
need(pin(support/"binding.py")["sha256"]=="a7ed6eae7501ca206b877dbe7b05d1634e377b1ec2df02455e10cb47dd2535d9","complete actual2912 binding")
paths=[Path(__file__).resolve(),builder_path,support/"binding.py",*copies.values()]
before={str(p):pin(p) for p in paths};save(ROOT/"inputs-before.json",before)
allowed=sorted(os.sched_getaffinity(0));need(bool(allowed),"one actual allowed CPU")
os.sched_setaffinity(0,{allowed[-1]})
save(ROOT/"cpu-affinity.json",{"initial":allowed,"selected":sorted(os.sched_getaffinity(0))})
try:
 r=builder.run([sys.executable,"-I","-S","-B",str(ROOT/"reference.py"),
  "--python",str(PREFIX/"bin/python3.12"),"--wheel",str(PREFIX/"pytorch-reference-wheel.whl"),
  "--fixture",str(ROOT/"fixture/five-active4.py"),"--basis",str(ROOT/"basis-four-active4.py"),
  "--source-admission",str(ROOT/"source-admission.json"),"--output",str(ROOT/"reference-v1")],
  ROOT/"reference-supervisor-process",900)
 rq=json.loads((ROOT/"reference-v1/qualification.json").read_text())
 need(rq["status"]=="PASS_FRESH_FIVE_ACTIVE4_COMPLETE_THREE_LOADED_TORCH_REFERENCE" and rq["cases"]==4,"fresh reference four complete")
 n=builder.run([sys.executable,"-I","-S","-B",str(ROOT/"run-five.py"),
  "--build",str(C/"cold"),"--binding",str(support/"binding.py"),
  "--fixture",str(ROOT/"fixture/five-active4.py"),"--reference",str(ROOT/"reference-v1/actual/report.json"),
  "--output",str(ROOT/"native-v1")],ROOT/"native-supervisor-process",900)
 nq=json.loads((ROOT/"native-v1/qualification.json").read_text())
 need(nq["status"]=="PASS_ACTUAL2912_FIVE_ACTIVE4_COMPLETE_NATIVE_PREDICATES" and nq["cases"]==4 and nq["backward_calls"]==12,"four complete native cases")
 after={str(p):pin(p) for p in paths};need(after==before,"all complete producer inputs unchanged")
 save(ROOT/"inputs-after.json",after)
 report={"status":"PASS_FIRST_ACTUAL2912_FRESH_FIVE_ACTIVE4_AND_COMPLETE_NATIVE_PREDICATES",
  "source_sha256":"d902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033",
  "native_sha256":"9b4a37157ad9bbd072298dc2147d224e3a8dcc25701cfbaae9b257ccc713bdcd",
  "cases":4,"backward_calls":12,"frames":nq["frames"],"owner_observations":nq["owner_observations"],
  "unique_owner_files":nq["unique_owner_files"],"owner_logical_bytes":nq["owner_logical_bytes"],
  "all_unique_owner_bytes_read":nq["all_unique_owner_bytes_read"],
  "original_all_numeric_Version_physical_Storage_held_clear_release_Owner_predicates":True,
  "complete_build_binding_before_after_identical":nq["complete_build_binding_before_after_identical"],
  "fresh_reference_terminal":r,"native_supervisor_terminal":n,
  "maxrss_children_KiB":resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
  "native_old_876_qualification_transferred":False,"old_UNKNOWN_jobs_restarted":False,
  "inherited_876_cases_executed_on_this_image":0,"complete_fixed_private_environment_verified":False,
  "full_PyTorch_rewrite_complete":False}
 save(ROOT/"qualification.json",report)
 print(json.dumps({k:report[k] for k in ("status","cases","backward_calls","frames","owner_observations","unique_owner_files")}),flush=True)
except BaseException:
 save(ROOT/"failure.json",{"status":"FAIL_FIRST_ACTUAL2912_FIVE_ACTIVE4_COORDINATOR","traceback":traceback.format_exc(),
  "existing_reference_and_native_raw_preserved":True})
 raise
