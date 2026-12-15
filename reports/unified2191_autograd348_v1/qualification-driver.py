import contextlib,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
mode=sys.argv[2];assert mode in("finite284","torch64")
source=Path("/data/heptatorch-1b03-unified2191-src-v1")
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
stage_raw,stage_id=read(source/"unified2191-staging.json")
assert sha(stage_raw)=="24f40639704172082827541fdfe186023b2329cc714416dabb2fbd054f5bb03c"
stage=json.loads(stage_raw);sources=stage["files"];assert len(sources)==488
inventory_raw,inventory_id=read(buildroot/"fresh-build-inventory.json")
assert sha(inventory_raw)=="499e9ac4f78af56889bbcdba01ad7ea414d2d8a9401df22b703ad10be655e825"
inventory=json.loads(inventory_raw);assert len(inventory)==527
build_raw,build_id=read(buildroot/"driver-report.json")
assert sha(build_raw)=="e3da911a53fcfd1c1673dc7fe1e8e98a2ec8e00188adc539b944d0807da0b244"
build=json.loads(build_raw);assert build["status"]=="PASS_FRESH_GUARDED_UNIFIED2191_NATIVE_BUILD_DRIVER"
def verify_inputs():
 changes=[]
 for root,rows in((source,sources),(fresh,inventory)):
  for name,row in rows.items():
   try:assert read(root/name)[1]=={k:row[k]for k in("bytes","sha256","mode")}
   except BaseException as e:changes.append(dict(path=str(root/name),error=repr(e)))
 for name,row in build["external_inputs"].items():
  try:assert read(Path(name))[1]==row
  except BaseException as e:changes.append(dict(path=name,error=repr(e)))
 for p,row in((source/"unified2191-staging.json",stage_id),(buildroot/"fresh-build-inventory.json",inventory_id),(buildroot/"driver-report.json",build_id)):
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
 if mode=="finite284":
  phase("finite284",[sys.executable,"-I","-S","-B",str(source/"tests/typed_backward_original_finite_v1/run.py"),"--binary",str(binary),"--output",str(output/"native"),"--repository",str(source)],18000)
  result=json.loads(read(output/"native/report.json")[0])
  assert result["status"]=="PASS_NATIVE_ORIGINAL_FINITE_SUCCESSOR_REGRESSION" and result["complete284"] is True and result["cases_executed"]==284
  assert result["counts"]=={"leaf":{"cases":136,"original_finite":120,"retained_refusals":12,"explicit_nonfinite_migrations":4},"chain":{"cases":148,"original_finite":132,"retained_refusals":12,"explicit_nonfinite_migrations":4}}
  assert result["actual_torch_executed"] is False and result["original_results_modified"] is False and result["frozen_original_qualification_replayed"] is False
  report["result"]={k:result[k]for k in("status","complete284","counts","cases_executed","backwards","full17_images","transaction_rollbacks","frames","final_reclaimed_cases")}
  report["native_report"]=read(output/"native/report.json")[1]
 else:
  manifest_id=read(manifest)[1]
  reference_before=custody("reference-before")
  private_before=census(prefix);assert len(private_before)==17482
  dump(output/"private-inventory-before.json",private_before)
  report["reference_before"]=reference_before
  report["gates"]={}
  for label,package,expected,count,budget in(
   ("branching12","typed_backward_branching_v1","PASS_TORCH_AND_NATIVE_BRANCHING_REGRESSION",12,7200),
   ("ieee52","typed_backward_ieee_v1","PASS_TORCH_AND_NATIVE_IEEE_REGRESSION",52,7200)):
   command=[sys.executable,"-I","-S","-B",str(source/"tests"/package/"run.py"),"--binary",str(binary),"--output",str(output/label),"--torch-python",str(python),"--require-torch"]
   if label=="branching12":command+=["--repository",str(source)]
   phase(label,command,budget)
   result=json.loads(read(output/label/"report.json")[0])
   reference=json.loads(read(output/label/"reference.json")[0])
   assert result["status"]==expected and result["case_count"]==count
   assert result["actual_torch_executed"] is True and result["torch_differential_passed"] is True
   assert len(result["cases"])==count and all(row["actual_torch_differential_passed"] is True for row in result["cases"])
   assert reference["torch_version"]=="2.15.0+cpu" and reference["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and reference["python"]==str(python)
   assert result["reference_process"]["exit_code"]==0 and result["reference_process"]["argv"]==[str(python),"-I","-B",str(source/"tests"/package/"reference.py"),"--output",str(output/label/"reference.json")]
   assert not read(output/label/"reference.stderr")[0]
   if label=="branching12":
    assert result["complete12"] and result["backward_calls"]==84 and result["transaction_rollbacks"]==108
    assert reference["torch_cuda"] is None and Path(reference["torch_path"]).is_relative_to(prefix)
    assert read(Path(reference["torch_path"]))[1]["sha256"]==reference["torch_module_sha256"]
   else:assert result["backward_calls"]==208 and result["all65536_patterns_each_opcode_dtype"] is True and reference["cpu_capability"]=="AVX2"
   report["gates"][label]=dict(status=result["status"],cases=count,backward_calls=result["backward_calls"],actual_torch_executed=True,torch_differential_passed=True,report=read(output/label/"report.json")[1],reference=read(output/label/"reference.json")[1],reference_stdout=read(output/label/"reference.stdout")[1],reference_stderr=read(output/label/"reference.stderr")[1])
 report["status"]="PASS_FRESH_GUARDED_UNIFIED2191_"+mode.upper()+"_DRIVER"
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
