import contextlib,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
source=Path("/data/heptatorch-1b03-unified2191-src-v1")
output=Path("/data/heptatorch-1b03-unified2191-build-v1")
assert not output.exists();output.mkdir()
authority=json.load(sys.stdin)
assert json.loads(authority["stage_status"])["state"]=="succeeded"
(output/"source-stage-authority.json").write_text(json.dumps(authority,sort_keys=True,indent=2)+"\n")
(output/"driver.py").write_text(sys.argv[1])
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p)
 b=p.read_bytes();t=p.lstat()
 assert(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns)
 return b,dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode))
raw,stage_identity=read(source/"unified2191-staging.json")
assert sha(raw)=="24f40639704172082827541fdfe186023b2329cc714416dabb2fbd054f5bb03c"
stage=json.loads(raw);rows=stage["files"];assert len(rows)==488
def check():
 changes=[]
 for name,row in rows.items():
  try:assert read(source/name)[1]=={k:row[k]for k in("bytes","sha256","mode")}
  except BaseException as e:changes.append(dict(path=name,error=repr(e)))
 if read(source/"unified2191-staging.json")[1]!=stage_identity:changes.append(dict(path="unified2191-staging.json",error="changed"))
 return changes
supervisor=source/"tests/current_runtime_process.py"
assert sha(read(supervisor)[0])=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
spec=importlib.util.spec_from_file_location("fixed2191_build_supervisor",supervisor);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
external={
"/home/qian-qi/heptatorch-1b03-typed-vjp-src/common1988-a/native/toolchain/stack-module-compiler":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
"/home/qian-qi/heptatorch-1b03-typed-vjp-src/common1988-a/native/toolchain/stack-linker-session":"8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
"/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/source/runtime.hepta":"0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6",
"/data/heptatorch-1b03-unified2191-historical-input-v1/original1572.hepta":"50a3589caf4fac22f33144dd6fa6f7f1f62ed78c78aeae7bf6d03250fb2da102"}
bound={}
execution=output/"execution";execution.mkdir()
report=dict(status="RUNNING",source_root=str(source),git_commit=stage["git_commit"],staging=stage_identity,source_files=len(rows),runtime_qualified=False,full_pytorch_rewrite_complete=False)
try:
 report["source_changes_before"]=check();assert not report["source_changes_before"]
 for name,digest in external.items():
  bound[name]=read(Path(name))[1];assert bound[name]["sha256"]==digest
 command=[sys.executable,"-I","-S","-B",str(source/"tools/current_runtime/unified_autograd_v1/build.py"),
 "--compiler",list(external)[0],"--linker",list(external)[1],"--source2019",list(external)[2],
 "--original1572",list(external)[3],"--output",str(output/"fresh"),"--timeout","1800"]
 with open(os.devnull,"w")as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):
  receipt=module.execute(command,execution,7200,cwd=source,mirror_stderr=False)
 report["execution"]=receipt
 assert receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
 assert receipt["stderr_bytes"]==0 and not receipt.get("timed_out") and not receipt["forced_cleanup"] and not receipt["cleanup_errors"]
 for name in("stdout","stderr"):
  data,_=read(execution/("runner."+name));assert len(data)==receipt[name+"_bytes"] and sha(data)==receipt[name+"_sha256"]
 result=json.loads(read(output/"fresh/report.json")[0])
 build=json.loads(read(output/"fresh/native/build.json")[0])
 assert result["status"]=="PASS_UNIFIED_NATIVE_BUILD_ONLY" and build["status"]=="PASS_NATIVE_BUILD_ONLY"
 assert result["functions"]==build["functions"]==2191 and result["units"]==build["units_planned"]==40
 assert build["source_sha256"]=="e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d"
 assert build["native_sha256"]==read(output/"fresh/native/heptatorch")[1]["sha256"]
 assert build["objects_reused"] is False and build["all_inputs_unchanged"] is True
 assert len(build["processes"])==41 and all(p["started"] and p["exit_code"]==0 and p["stdout_EOF"] and p["stderr_EOF"] and p["stderr_bytes"]==0 for p in build["processes"])
 assert result["native_application_executed"] is False and result["tests_executed"] is False
 assert result["repeat_symint_guard_applied"] is True and result["final_source_stage"]=="repeat_guard2191"
 assert result["source2077_mode"]=="reconstructed" and result["historical1572_mode"]=="provided_exact_source"
 assert result["sources"]["unfold2191"]["sha256"]=="8e7e82e4afb7c3b7ad501ea654b72fb1a203ea7a5a157f8db3262912f1b1b4cf"
 allfiles={}
 for p in sorted((output/"fresh").rglob("*")):
  if p.is_dir():assert not p.is_symlink();continue
  allfiles[str(p.relative_to(output/"fresh"))]=read(p)[1]
 (output/"fresh-build-inventory.json").write_text(json.dumps(allfiles,sort_keys=True,indent=2)+"\n")
 report.update(status="PASS_FRESH_GUARDED_UNIFIED2191_NATIVE_BUILD_DRIVER",fresh_build_report=read(output/"fresh/report.json")[1],native_build_report=read(output/"fresh/native/build.json")[1],native=read(output/"fresh/native/heptatorch")[1],whole_build_inventory=read(output/"fresh-build-inventory.json")[1],whole_build_files=len(allfiles),compiler_and_linker_processes=41,functions=2191,units=40,native_application_executed=False)
except BaseException as e:
 report.update(status="FAIL",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 if(execution/"runner.json").is_file():report["execution"]=json.loads((execution/"runner.json").read_bytes())
finally:
 report["source_changes_after"]=check()
 report["external_changes"]=[name for name,row in bound.items()if read(Path(name))[1]!=row]
 report["external_inputs"]=bound
 if report["source_changes_after"]or report["external_changes"]:report["status"]="FAIL"
 (output/"driver-report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
raise SystemExit(0 if report["status"]=="PASS_FRESH_GUARDED_UNIFIED2191_NATIVE_BUILD_DRIVER"else 1)
