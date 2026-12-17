#!/usr/bin/env python3
"""Execute complete original876 once on the frozen actual2912 image."""
import hashlib,importlib.util,json,os,resource,sys,traceback
from pathlib import Path
ROOT=Path("/dev/shm/heptatorch-fiveaxis2912-original876-v1")
REPO=ROOT/"repo";OUT=ROOT/"execution-v1"
BUILD=Path("/dev/shm/heptatorch-fiveaxis2912-native-v1/cold")
PREFIX=Path("/workspace/scratch/c10d27f434b9/torch-reference-recovery/selected-reference-v2/prefix")
TEST="tests/typed_leaf_five_axis2904_v1"
SOURCE="d902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033"
NATIVE="9b4a37157ad9bbd072298dc2147d224e3a8dcc25701cfbaae9b257ccc713bdcd"
def need(x,m):
 if not x:raise AssertionError(m)
def pin(p):
 p=Path(p)
 with p.open("rb") as f:return {"bytes":p.stat().st_size,"sha256":hashlib.file_digest(f,"sha256").hexdigest()}
def save(p,d):p.write_text(json.dumps(d,indent=2,sort_keys=True)+"\n")
def census(r):return {p.relative_to(r).as_posix():pin(p) for p in sorted(r.rglob("*")) if p.is_file()}
def load(p,tag,expected):
 need(pin(p)["sha256"]==expected,"whole fixed module")
 spec=importlib.util.spec_from_file_location(tag,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 need(pin(p)["sha256"]==expected,"whole module unchanged");return m
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"-I -S -B")
prep=json.loads((ROOT/"preparation-report.json").read_text())
need(prep["status"]=="PASS_ACTUAL2912_COMPLETE_ORIGINAL876_PREPARATION_ONLY" and prep["new_native_or_Torch_cases_executed"]==0,"actual full source preparation")
before=census(REPO);need(before==prep["all_current_repository_inputs"],"entire independently prepared source corpus")
OUT.mkdir(exist_ok=False);save(OUT/"source-inputs-before.json",before)
allowed=sorted(os.sched_getaffinity(0));os.sched_setaffinity(0,{allowed[-1]})
save(OUT/"cpu-affinity.json",{"initial":allowed,"selected":sorted(os.sched_getaffinity(0))})
builder=load(REPO/"tools/current_runtime/typed_leaf_five_axis2904_v1/build.py","current2912_original_capture","7adb39a2ce997edb03b5afe3f212fbb477a5c6418e2db47ae816da17c42b4c6a")
binding_path=REPO/TEST/"binding.py"
binder=load(binding_path,"current2912_full_original_binding","a7ed6eae7501ca206b877dbe7b05d1634e377b1ec2df02455e10cb47dd2535d9")
bound=binder.bind(BUILD/"build.json",BUILD/"native/heptatorch")
need(bound["source_sha256"]==SOURCE and bound["native_sha256"]==NATIVE and bound["objects"]==55 and bound["functions"]==2912,"complete2912 current image")
save(OUT/"complete-build-binding-before.json",bound)
terminals=[];reports={};after_bound=None
try:
 commands=[
 ("01-original-four-reference",1200,[sys.executable,"-I","-S","-B",str(REPO/"tests/typed_leaf_four_active4_v1/reference.py"),
  "--python",str(PREFIX/"bin/python3.12"),"--wheel",str(PREFIX/"pytorch-reference-wheel.whl"),
  "--fixture",str(REPO/"tests/typed_leaf_four_active4_v1/fixture/four-active4.py"),
  "--basis",str(REPO/"tests/typed_leaf_interleave32_v1/fixture/interleaved32.py"),
  "--source-admission",str(REPO/"tests/typed_leaf_four_active4_v1/source-admission.json"),"--output",str(OUT/"four-reference")]),
 ("02-original-four-native",1200,[sys.executable,"-I","-S","-B",str(REPO/TEST/"run-four.py"),
  "--build",str(BUILD),"--binding",str(binding_path),
  "--fixture",str(REPO/"tests/typed_leaf_four_active4_v1/fixture/four-active4.py"),
  "--reference",str(OUT/"four-reference/actual/report.json"),"--output",str(OUT/"four-native")]),
 ("03-original56",5000,[sys.executable,"-I","-S","-B",str(REPO/TEST/"run-inherited56.py"),
  "--repository",str(REPO),"--build",str(BUILD),"--python",str(PREFIX/"bin/python3.12"),
  "--wheel",str(PREFIX/"pytorch-reference-wheel.whl"),"--output",str(OUT/"original56")]),
 ("04-original816",15000,[sys.executable,"-I","-S","-B",str(REPO/TEST/"original816/run.py"),
  "--basis",str(ROOT/"original816-basis"),"--manifest",str(ROOT/"original816-manifest.jsonl.gz"),
  "--binding",str(binding_path),"--inputs",str(ROOT/"original816-inputs"),
  "--admission",str(ROOT/"original816-source-admission.json"),"--build",str(BUILD),"--output",str(OUT/"original816")])]
 for name,deadline,argv in commands:
  print(json.dumps({"stage":"starting","name":name,"original_outer_deadline_seconds":deadline}),flush=True)
  terminal=builder.run(argv,OUT/"processes"/name,deadline);terminals.append(terminal)
  if name=="01-original-four-reference":
   r=json.loads((OUT/"four-reference/qualification.json").read_text())
   need(r["status"]=="PASS_FRESH_FOUR_ACTIVE4_COMPLETE_THREE_LOADED_TORCH_REFERENCE" and r["cases"]==4 and r["backward_calls"]==12 and r["actual_Torch_executed"],"all original four reference")
  elif name=="02-original-four-native":
   r=json.loads((OUT/"four-native/qualification.json").read_text())
   need(r["status"]=="PASS_ACTUAL2912_FOUR_ACTIVE4_COMPLETE_NATIVE_PREDICATES" and r["cases"]==4 and r["frames"]==168 and r["owner_observations"]==636 and r["complete_build_binding_before_after_identical"] and r["all_owner_gzip_crc_and_EOF"],"all original four native")
  elif name=="03-original56":
   r=json.loads((OUT/"original56/qualification.json").read_text())
   need(r["status"]=="PASS_ACTUAL2912_COMPLETE_ORIGINAL32_AND24" and r["cases"]==56 and r["backward_calls"]==168 and r["frames"]==2352 and r["owner_observations"]==8904 and r["all_original_numeric_Version_physical_storage_held_Owner_release_assertions"] and r["complete_source_and_build_before_after"],"all original32 and24")
  else:
   r=json.loads((OUT/"original816/qualification.json").read_text())
   need(r["status"]=="PASS_ACTUAL2912_ALL816_COMPLETE_ORIGINAL_NATIVE_GATES" and r["cases"]==816 and r["populations"]==8 and r["frames"]==33372 and r["owner_snapshots"]==121224 and r["all_original_numerical_Version_held_storage_Owner_release_assertions_preserved"] and r["all_unique_Owner_capsules_full_SHA_length_GZIP_CRC_EOF_read"],"all original816 full assertions")
  reports[name]=r
  save(OUT/(name+"-completed.json"),{"stage":name,"status":r["status"],"qualification":r,"terminal":terminal})
  print(json.dumps({"stage":"complete","name":name,"status":r["status"],"cases":r["cases"]}),flush=True)
 after_bound=binder.bind(BUILD/"build.json",BUILD/"native/heptatorch")
 save(OUT/"complete-build-binding-after.json",after_bound);need(after_bound==bound,"all source/cold artifacts unchanged")
 after=census(REPO);save(OUT/"source-inputs-after.json",after);need(after==before,"all original and current source bytes unchanged")
 result={"status":"PASS_ACTUAL2912_COMPLETE_ORIGINAL876_UNCHANGED_PREDICATES","cases":876,
  "frames":35892,"owner_observations":130764,"source_sha256":SOURCE,"native_sha256":NATIVE,
  "functions":2912,"objects":55,"native_processes":56,"outside_inputs":17,
  "original_four_and_original56_fresh_fixed_Torch_references_executed":True,
  "original816_complete_immutable_references_reused":True,
  "complete_build_before_after_equal":True,"all_original_source_inverses_and_full_Owner_predicates_preserved":True,
  "groups":reports,"terminals":terminals,"maxrss_children_KiB":resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
  "new_five_cases_included_in_876":False,"old_UNKNOWN_jobs_restarted":False,"prior_qualification_transferred":False,
  "complete_private17467_environment_claimed":False,"full_PyTorch_rewrite_complete":False}
 save(OUT/"qualification.json",result)
 print(json.dumps({k:result[k] for k in ("status","cases","frames","owner_observations","source_sha256","native_sha256")}),flush=True)
except BaseException:
 save(OUT/"failure.json",{"status":"FAIL_ACTUAL2912_COMPLETE_ORIGINAL876","traceback":traceback.format_exc(),"completed_stages":reports,"terminals":terminals})
 raise
finally:
 if after_bound is None:
  after=binder.bind(BUILD/"build.json",BUILD/"native/heptatorch");save(OUT/"complete-build-binding-after-failure.json",after)
  need(after==bound,"full cold retained after failure")
