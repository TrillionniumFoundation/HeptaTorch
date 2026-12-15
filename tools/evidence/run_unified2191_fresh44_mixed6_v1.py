import contextlib,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
mode="fresh44"
source=Path("/data/heptatorch-1b03-unified2191-fresh44-src-v1")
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
stage_raw,stage_id=read(source/"unified2191-fresh44-staging.json")
assert sha(stage_raw)=="9f3b0941dd12b382be7e32d87f4636416cc628808ccd11b71a69e3c2962b2bef"
stage=json.loads(stage_raw);sources=stage["files"];assert len(sources)==549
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
 for p,row in((source/"unified2191-fresh44-staging.json",stage_id),(buildroot/"fresh-build-inventory.json",inventory_id),(buildroot/"driver-report.json",build_id)):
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
 stage_authority=json.loads(authority["stage_status"])
 assert stage_authority["state"]=="succeeded" and stage_authority["exit_code"]==0 and stage_authority["output_complete"] is True
 report["stage_process_authority"]=stage_authority
 phase("fresh30",[sys.executable,"-I","-S","-B",str(source/"tests/unified_autograd_fresh_v1/collect.py"),"--torch-python",str(python),"--wheel",str(wheel),"--output",str(output/"fresh30")],1200)
 reference=json.loads(read(output/"fresh30/report.json")[0])
 assert reference["status"]=="PASS_ACTUAL_TORCH_FROZEN30_FINITE_REFERENCE" and reference["cases"]==30
 assert reference["actual_torch_executed"] is True and reference["immutable_installed_members"]==12567
 assert reference["complete_private_reference_custody"] is False and reference["original_private_collector_executed"] is False
 assert reference["supported_inputs"]==26 and reference["domain_observations"]==4
 report["references"]["fresh30"]=dict(status=reference["status"],cases=30,actual_counts=reference["actual_counts"],report=read(output/"fresh30/report.json")[1],original_collector_scope_preserved=True)
 phase("native44",[sys.executable,"-I","-S","-B",str(source/"tests/unified_autograd_fresh_v1/run.py"),"--binary",str(binary),"--expected-source-sha","e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d","--expected-native-sha","7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18","--reference",str(output/"fresh30"),"--output",str(output/"native44")],3600)
 result=json.loads(read(output/"native44/report.json")[0])
 assert result["status"]=="PASS_NEW_NATIVE44_AGAINST_FRESH_TORCH30"
 assert result["children"]==44 and result["supported_lifetimes"]==26 and result["native_domain_refusal_children"]==4 and result["native_control_children"]==14
 assert result["actual_torch_comparison"] is True and result["original_private_reference_qualification_replayed"] is False
 report["gates"]["native44"]={k:result[k]for k in("status","children","supported_lifetimes","native_domain_refusal_children","native_control_children","frames","owners","snapshots")}
 report["gates"]["native44"]["report"]=read(output/"native44/report.json")[1]
 phase("layout-mixed6",[sys.executable,"-I","-S","-B",str(source/"tests/layout_autograd_v1/run.py"),"--binary",str(binary),"--output",str(output/"layout-mixed6")],1800)
 mixed=json.loads(read(output/"layout-mixed6/report.json")[0])
 assert mixed["status"]=="PASS_NATIVE_LAYOUT_AUTOGRAD_INTERLEAVING" and mixed["case_count"]==6
 assert mixed["backward_calls"]==mixed["layout_successes"]==mixed["layout_complete_rollbacks"]==42 and mixed["original_branching_rollbacks"]==54
 report["gates"]["layout-mixed6"]={k:mixed[k]for k in("status","case_count","backward_calls","layout_successes","layout_complete_rollbacks","original_branching_rollbacks","frames")}
 report["gates"]["layout-mixed6"]["report"]=read(output/"layout-mixed6/report.json")[1]
 report["full_private_environment_supervision"]=True
 report["original_collector_complete_private_reference_custody_field_unchanged_false"]=True
 report["original_private_collector_executed"]=False
 report["status"]="PASS_FRESH_GUARDED_UNIFIED2191_FRESH44_DRIVER"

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
