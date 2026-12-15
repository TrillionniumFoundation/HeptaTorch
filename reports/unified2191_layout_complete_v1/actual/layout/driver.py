import contextlib,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
mode="layout"
source=Path("/data/heptatorch-1b03-unified2191-layout-src-v2")
buildroot=Path("/data/heptatorch-1b03-unified2191-build-v1")
fresh=buildroot/"fresh";binary=fresh/"native/heptatorch"
output=Path("/data/heptatorch-1b03-unified2191-"+mode+"-v1")
assert not output.exists();output.mkdir()
authority=json.load(sys.stdin)
assert json.loads(authority["build_status"])["state"]=="succeeded"
(output/"build-authority.json").write_text(json.dumps(authority,sort_keys=True,indent=2)+"\n")
(output/"driver.py").write_text(sys.argv[1])
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p)
 b=p.read_bytes();t=p.lstat()
 assert(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns)
 return b,dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode))
stage_raw,stage_id=read(source/"unified2191-layout-staging.json")
assert sha(stage_raw)=="82eb3ad4c1a60b9fbae497dbf6975c42cc617d23c9dae54033a510a30398cec7"
stage=json.loads(stage_raw);sources=stage["files"];assert len(sources)==491
inventory_raw,inventory_id=read(buildroot/"fresh-build-inventory.json")
assert sha(inventory_raw)=="499e9ac4f78af56889bbcdba01ad7ea414d2d8a9401df22b703ad10be655e825"
inventory=json.loads(inventory_raw);assert len(inventory)==527
build_raw,build_id=read(buildroot/"driver-report.json")
assert sha(build_raw)=="e3da911a53fcfd1c1673dc7fe1e8e98a2ec8e00188adc539b944d0807da0b244"
build=json.loads(build_raw);assert build["status"]=="PASS_FRESH_GUARDED_UNIFIED2191_NATIVE_BUILD_DRIVER"
base=Path("/data/heptatorch-1b03-unified2191-src-v1")
base_raw,base_id=read(base/"unified2191-staging.json")
assert sha(base_raw)=="24f40639704172082827541fdfe186023b2329cc714416dabb2fbd054f5bb03c"
base_files=json.loads(base_raw)["files"];assert len(base_files)==488
def verify_inputs():
 changes=[]
 for root,rows in((source,sources),(base,base_files),(fresh,inventory)):
  for name,row in rows.items():
   try:assert read(root/name)[1]=={k:row[k]for k in("bytes","sha256","mode")}
   except BaseException as e:changes.append(dict(path=str(root/name),error=repr(e)))
 for name,row in build["external_inputs"].items():
  try:assert read(Path(name))[1]==row
  except BaseException as e:changes.append(dict(path=name,error=repr(e)))
 for p,row in((source/"unified2191-layout-staging.json",stage_id),(buildroot/"fresh-build-inventory.json",inventory_id),(buildroot/"driver-report.json",build_id)):
  try:assert read(p)[1]==row
  except BaseException as e:changes.append(dict(path=str(p),error=repr(e)))
 return changes
supervisor=source/"tests/current_runtime_process.py"
assert sha(read(supervisor)[0])=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
spec=importlib.util.spec_from_file_location("fixed2191_qualification_supervisor",supervisor);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
prefix=Path("/data/heptatorch-1b03-original35/private-v2")
python=prefix/"bin/python3.12"
manifest=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
executions={};failures=[];reference_before=None;private_before=None;manifest_id=None
report=dict(status="RUNNING",mode=mode,source_root=str(source),git_commit=stage["git_commit"],source_files=len(sources),whole_build_files=len(inventory),build_driver=build_id,staging=stage_id,executions=executions,failures=failures,canonical_default_runtime_changed=False,full_pytorch_rewrite_complete=False)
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
 assert value["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION" and value["wheel_members"]==12567 and value["installation_files"]==17482
 return value
def census(root):
 rows={};inodes=set()
 for p in sorted(root.rglob("*")):
  s=p.lstat()
  if stat.S_ISDIR(s.st_mode):continue
  assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
  inode=(s.st_dev,s.st_ino);assert inode not in inodes;inodes.add(inode)
  rows[str(p.relative_to(root))]=read(p)[1]
 return rows
try:
 report["input_changes_before"]=verify_inputs();assert not report["input_changes_before"]
 assert read(binary)[1]["sha256"]=="7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18"
 manifest_id=read(manifest)[1]
 reference_before=custody("reference-before")
 private_before=census(prefix);assert len(private_before)==17482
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
   phase("expand-owner-replay",[sys.executable,"-I","-S","-B",str(source/"tests/rankn_expand_v1/owner_replay.py"),"--directory",str(output/label),"--output",str(output/"expand-owner-replay.json")],3600)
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
 report["status"]="PASS_FRESH_GUARDED_UNIFIED2191_LAYOUT_DRIVER"

except BaseException as e:
 failures.append(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
finally:
 if reference_before is not None:
  try:
   report["reference_after"]=custody("reference-after")
   assert report["reference_after"]==reference_before
   private_after=census(prefix);dump(output/"private-inventory-after.json",private_after)
   assert private_after==private_before and read(manifest)[1]==manifest_id
   report["private_installation_files_unchanged"]=17482
   report["private_inventory_before"]=read(output/"private-inventory-before.json")[1]
   report["private_inventory_after"]=read(output/"private-inventory-after.json")[1]
   report["private_manifest"]=manifest_id
  except BaseException as e:failures.append(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 report["input_changes_after"]=verify_inputs()
 if failures or report["input_changes_after"]:report["status"]="FAIL"
 dump(output/"driver-report.json",report)
raise SystemExit(0 if report["status"]=="PASS_FRESH_GUARDED_UNIFIED2191_"+mode.upper()+"_DRIVER"else 1)
