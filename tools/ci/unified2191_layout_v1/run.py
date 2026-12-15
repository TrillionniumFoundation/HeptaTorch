#!/usr/bin/env python3
"""Execute the full guarded2191 layout population using independently rebuilt CI artifacts."""
import argparse, contextlib, hashlib, importlib.util, json, os, stat, sys, traceback
from pathlib import Path
parser=argparse.ArgumentParser(description=__doc__)
for name in("source","binding","prefix","manifest","output"):
 parser.add_argument("--"+name,type=Path,required=True)
args=parser.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
source=args.source.resolve(strict=True)
output=args.output.absolute();assert output==output.resolve() and not output.exists();output.mkdir(parents=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),str(p)
 raw=p.read_bytes();b=p.lstat()
 assert all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
 return raw,dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(b.st_mode))
self_path=Path(__file__).resolve();self_identity=read(self_path)[1]
(output/"driver.py").write_bytes(read(self_path)[0])
stage_raw,stage_id=read(source/"unified2191-layout-staging.json")
assert sha(stage_raw)=="82eb3ad4c1a60b9fbae497dbf6975c42cc617d23c9dae54033a510a30398cec7"
stage=json.loads(stage_raw);sources=stage["files"];assert len(sources)==491
binding_path=args.binding.resolve(strict=True)
binding_raw,build_id=read(binding_path);binding=json.loads(binding_raw)
assert binding["status"]=="PASS_COMPLETE_UNIFIED2191_COLD_PAIR"
assert binding["runtime_native_sha256"]=="7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18"
assert binding["runtime_source_sha256"]=="e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d"
assert binding["source_files"]==491 and binding["cold_builds"]==2 and binding["artifacts_per_build"]==527
cold=binding["binding"];first=Path(cold["first"]["root"]);fresh=Path(cold["second"]["root"])
assert first!=fresh and first.resolve(strict=True)==first and fresh.resolve(strict=True)==fresh
inventory=cold["second"]["files"];assert len(inventory)==527
binary=fresh/"native/heptatorch";mode="ci_layout"
def verify_inputs():
 changes=[]
 for root,rows in((source,sources),(first,cold["first"]["files"]),(fresh,inventory)):
  for name,row in rows.items():
   try:assert read(root/name)[1]=={k:row[k]for k in("bytes","sha256","mode")}
   except BaseException as e:changes.append(dict(path=str(root/name),error=repr(e)))
 for p,row in((source/"unified2191-layout-staging.json",stage_id),(binding_path,build_id),(self_path,self_identity)):
  try:assert read(p)[1]==row
  except BaseException as e:changes.append(dict(path=str(p),error=repr(e)))
 return changes
supervisor=source/"tests/current_runtime_process.py"
assert sha(read(supervisor)[0])=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
spec=importlib.util.spec_from_file_location("fixed2191_ci_supervisor",supervisor)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
prefix=args.prefix.resolve(strict=True);python=prefix/"bin/python3.12"
manifest=args.manifest.resolve(strict=True)
private_manifest_entries=json.loads(read(manifest)[0])
assert isinstance(private_manifest_entries,dict) and len(private_manifest_entries)>12567
private_expected_count=len(private_manifest_entries)+1
executions={};failures=[];reference_before=None;private_before=None;manifest_id=None
report=dict(status="RUNNING",mode=mode,source_root=str(source),git_commit=stage["git_commit"],source_files=len(sources),whole_build_files=len(inventory),cold_pair_binding=build_id,staging=stage_id,executions=executions,failures=failures,canonical_default_runtime_changed=False,full_pytorch_rewrite_complete=False,independent_ci_job=True,ci_commit=os.environ.get("GITHUB_SHA"),complete_PyTorch_contracts_closed=0)
def dump(p,value):p.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def phase(name,command,budget):
 directory=output/(name+"-execution");directory.mkdir()
 try:
  with open(os.devnull,"w")as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):
   receipt=module.execute(command,directory,budget,cwd=source,mirror_stderr=False)
 finally:
  if(directory/"runner.json").is_file():executions[name]=json.loads(read(directory/"runner.json")[0])
 assert executions.get(name)==receipt
 assert receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
 assert not receipt.get("timed_out") and not receipt["forced_cleanup"] and not receipt["cleanup_errors"] and receipt["stderr_bytes"]==0
 for channel in("stdout","stderr"):
  raw,_=read(directory/("runner."+channel));assert len(raw)==receipt[channel+"_bytes"] and sha(raw)==receipt[channel+"_sha256"]
 return receipt
def custody(label):
 checker=source/"tests/common2019_base270_v1/reference.py"
 assert sha(read(checker)[0])=="3a5ff459c59be588b67a2e98ee0d1f963cde534394435762f2bdad3ef51ce954"
 phase(label,[str(python),"-I","-B",str(checker),"--prefix",str(prefix),"--manifest",str(manifest),"--output",str(output/(label+".json"))],1200)
 value=json.loads(read(output/(label+".json"))[0])
 assert value["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION" and value["wheel_members"]==12567 and value["installation_files"]==private_expected_count
 return value
def census(root):
 rows={};inodes=set()
 for p in sorted(root.rglob("*")):
  s=p.lstat()
  if stat.S_ISDIR(s.st_mode):continue
  assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
  inode=(s.st_dev,s.st_ino);assert inode not in inodes;inodes.add(inode)
  rows[str(p.relative_to(root))]=dict(**read(p)[1],device=s.st_dev,inode=s.st_ino,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
 return rows
try:
 report["input_changes_before"]=verify_inputs();assert not report["input_changes_before"]
 assert read(binary)[1]["sha256"]=="7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18"
 manifest_id=read(manifest)[1]
 reference_before=custody("reference-before")
 private_before=census(prefix);assert len(private_before)==private_expected_count and set(private_before)==set(private_manifest_entries)|{"strict-oracle.lock"}
 dump(output/"private-inventory-before.json",private_before)
 report["reference_before"]=reference_before
 wheel=prefix/"pytorch-reference-wheel.whl"
 assert read(wheel)[1]["bytes"]==209530490 and read(wheel)[1]["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
 report["references"]={};report["gates"]={}
 for label,package,expected,count,key,extra in(
  ("repeat-reference","rankn_repeat_v1","PASS_ACTUAL_TORCH_FINITE_REFERENCE",2004,"cases",[]),
  ("boundary-reference","repeat_empty_guard_v1","PASS_ACTUAL_TORCH_BOUNDARY_REFERENCE",432,"cases",[]),
  ("expand-reference","rankn_expand_v1","PASS_ACTUAL_PINNED_TORCH_EXPAND_REFERENCE",2676,"count",["--wheel",str(wheel),"--repository",str(source)]),
  ("unfold-reference","rankn_unfold_v1","PASS_ACTUAL_TORCH_UNFOLD_REFERENCE",1800,"cases",["--wheel",str(wheel)])):
  phase(label,[str(python),"-I","-B",str(source/"tests"/package/"reference.py"),"--output",str(output/label),*extra],1200)
  result=json.loads(read(output/label/"report.json")[0])
  assert result["status"]==expected and result[key]==count and result["torch_executed"] is True
  report["references"][label]=dict(status=result["status"],cases=count,report=read(output/label/"report.json")[1])
 phase("expand-reference-review",[sys.executable,"-I","-S","-B",str(source/"tests/rankn_expand_v1/review.py"),"--reference",str(output/"expand-reference/cases.jsonl"),"--output",str(output/"expand-reference-review.json")],1200)
 review=json.loads(read(output/"expand-reference-review.json")[0])
 assert review["status"]=="PASS_EXPAND_REFERENCE_GEOMETRY_REVIEW" and review["count"]==2676
 build_report=fresh/"native/build.json"
 configurations=(
  ("repeat2004","rankn_repeat_v1/native.py","PASS_NATIVE_REPEAT_FINITE_DIFFERENTIAL",2004,["--binary",str(binary),"--build-report",str(build_report),"--reference",str(output/"repeat-reference")]),
  ("boundary432","repeat_empty_guard_v1/native.py","PASS_NATIVE_REPEAT_BOUNDARY_DIFFERENTIAL",432,["--binary",str(binary),"--build-report",str(build_report),"--reference",str(output/"boundary-reference"),"--expected-source-sha","e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d","--expected-native-sha","7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18"]),
  ("expand2814","rankn_expand_v1/run.py","PASS_NATIVE_EXPAND_SCOPED_TESTS",2814,["--runtime",str(binary),"--reference",str(output/"expand-reference/cases.jsonl"),"--owner-cas"]),
  ("unfold1800","rankn_unfold_v1/native.py","PASS_NATIVE_UNFOLD_ACTUAL_DIFFERENTIAL",1800,["--runtime",str(binary),"--build-report",str(build_report),"--reference",str(output/"unfold-reference")]))
 for label,script,expected,count,extra in configurations:
  phase(label,[sys.executable,"-I","-S","-B",str(source/"tests"/script),*extra,"--output",str(output/label)],7200)
  result=json.loads(read(output/label/"report.json")[0])
  assert result["status"]==expected and result["cases"]==count
  if label!="expand2814":
   assert result["actual_torch_comparison"] is True and result["build"]["native_sha256"]=="7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18"
  if label=="repeat2004":assert result["smoke"] is False
  if label=="boundary432":assert result["successes"]==288 and result["errors"]==144 and result["complete_failure_owner_rollbacks"]==144
  if label=="expand2814":assert result["fixed_cases"]==138 and result["supplied_reference_cases"]==2676 and result["exit_code"]==0 and result["owner_storage"]["kind"]=="whole-owner-cas"
  if label=="unfold1800":assert result["actual_accepted_domain_comparisons"]==1800 and result["population_representation_refusals"]==0
  report["gates"][label]=dict(status=result["status"],cases=count,frames=result["frames"],owner_observations=result["owner_observations"],report=read(output/label/"report.json")[1])
  if label=="expand2814":
   phase("expand-owner-replay",[sys.executable,"-I","-S","-B",str(source/"tests/rankn_expand_v1/owner_replay.py"),"--directory",str(output/label),"--output",str(output/"expand-owner-replay.json")],7200)
   replay=json.loads(read(output/"expand-owner-replay.json")[0]);assert replay["status"]=="PASS_COMPLETE_OWNER_STORAGE_READBACK"
   report["expand_complete_owner_storage_replay"]=replay
 phase("repeat-controls",[sys.executable,"-I","-S","-B",str(source/"tests/rankn_repeat_v1/controls.py"),"--binary",str(binary),"--build-report",str(build_report),"--output",str(output/"repeat-controls")],3600)
 controls=json.loads(read(output/"repeat-controls/report.json")[0])
 assert controls["status"]=="PASS_NATIVE_REPEAT_CONTROLS"
 assert controls["counts"]==dict(protocol_refusals=210,dimension_cap_successes=12,dimension_cap_refusals=12,autograd_refusals=26,actual_allocation_failures=6,same_child_recoveries=6)
 report["gates"]["repeat-controls"]=dict(status=controls["status"],counts=controls["counts"],report=read(output/"repeat-controls/report.json")[1])
 phase("isolation8",[sys.executable,"-I","-S","-B",str(source/"tests/unified_autograd_isolation_v1/run.py"),"--binary",str(binary),"--repository",str(source),"--output",str(output/"isolation8")],3600)
 isolation=json.loads(read(output/"isolation8/report.json")[0])
 assert isolation["status"]=="PASS_NATIVE_AUTOGRAD_SESSION_ISOLATION" and isolation["complete8"] is True and isolation["cases_executed"]==8
 report["gates"]["isolation8"]=dict(status=isolation["status"],cases=8,frames=isolation["frames"],report=read(output/"isolation8/report.json")[1])
 phase("integration36",[sys.executable,"-I","-S","-B",str(source/"tests/rankn_expand_v1/integration_repeat.py"),"--runtime",str(binary),"--output",str(output/"integration36")],3600)
 result=json.loads(read(output/"integration36/report.json")[0])
 assert result["status"]=="PASS_NATIVE_EXPAND_REPEAT_INTEGRATION" and len(result["cases"])==36
 assert result["native_executed"] is True and result["torch_executed"] is False
 assert result["native_sha256"]=="7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18"
 assert {(r["dtype"],r["rank"],r["action"])for r in result["cases"]}=={(d,r,a)for d in(0,1,2,4,5,6)for r in(2,5,64)for a in(1,2)}
 assert all(r["status"]=="PASS" and r["copy_survives_source_mutation_and_release"] and r["all_owners_reclaimed"] for r in result["cases"])
 assert result["exit_code"]==0 and result["stdout_EOF"] and result["stderr_EOF"]
 report["gates"]["integration36"]=dict(status=result["status"],cases=36,frames=result["frames"],owner_observations=result["owner_observations"],report=read(output/"integration36/report.json")[1])
 report["status"]="PASS_UNIFIED2191_CI_LAYOUT_SCOPE"

except BaseException as e:
 failures.append(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
finally:
 if reference_before is not None:
  try:
   report["reference_after"]=custody("reference-after")
   assert report["reference_after"]==reference_before
   private_after=census(prefix);dump(output/"private-inventory-after.json",private_after)
   assert private_after==private_before and read(manifest)[1]==manifest_id
   report["private_installation_files_unchanged"]=private_expected_count
   report["private_inventory_before"]=read(output/"private-inventory-before.json")[1]
   report["private_inventory_after"]=read(output/"private-inventory-after.json")[1]
   report["private_manifest"]=manifest_id
  except BaseException as e:failures.append(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 report["input_changes_after"]=verify_inputs()
 if failures or report["input_changes_after"]:report["status"]="FAIL"
 dump(output/"driver-report.json",report)
raise SystemExit(0 if report["status"]=="PASS_UNIFIED2191_CI_LAYOUT_SCOPE"else 1)
