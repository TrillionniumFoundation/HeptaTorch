import argparse,concurrent.futures,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,indent=2,sort_keys=True)+"\n").encode()
def stable(p,keep=True):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonsymlink input")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary unique regular input "+str(p))
  ph={k:str(getattr(s,k))for k in FIELDS};h=hashlib.sha256();parts=[];size=0
  while True:
   b=f.read(1<<20)
   if not b:break
   size+=len(b);h.update(b)
   if keep:parts.append(b)
  need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in FIELDS},"descriptor changed while hashing "+str(p))
 need(ph=={k:str(getattr(p.lstat(),k))for k in FIELDS},"path changed while hashing "+str(p))
 return b"".join(parts)if keep else None,dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode),physical=ph)
def put(p,v):
 raw=enc(v)
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 back,pin=stable(p);need(back==raw,"complete output readback");return pin
def inventory(root):
 names=[]
 for directory,dirs,files in os.walk(root,followlinks=False):
  for d in dirs:need(not(Path(directory)/d).is_symlink(),"no source directory links")
  names.extend(str((Path(directory)/name).relative_to(root))for name in files)
 need(len(names)==len(set(names)),"source path inventory unique")
 def one(rel):return rel,stable(root/rel,keep=False)[1]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:rows=dict(pool.map(one,sorted(names)))
 return rows
def main():
 q=json.load(sys.stdin);root=Path(q["output"]);need(root.is_absolute()and not root.exists(),"fresh isolated run root");root.mkdir(parents=True)
 report=dict(schema="heptatorch.r40.original-r3-native-root-controller.v1",status="RUNNING",native_executed=None,all_resource7_qualified=False,full_pytorch_rewrite_complete=False,phases=[])
 original=None;build_before=None;expected_raw=None;expected_identity=None
 try:
  need(not sys.flags.optimize and __debug__,"all original assertions enabled")
  repo=Path(q["repository"]);build=Path(q["build"])
  expected_raw,expected_identity=stable(Path(q["inventory"]["path"]))
  need({k:expected_identity[k]for k in("bytes","sha256")}=={k:q["inventory"][k]for k in("bytes","sha256")},"exact prepared candidate inventory")
  expected=json.loads(expected_raw);need(len(expected)==18943,"all 18943 prepared source files")
  original=inventory(repo);need(set(original)==set(expected),"complete original source membership before native")
  for rel,row in expected.items():
   need(set(row)<={"bytes","sha256","mode","physical"}and{"bytes","sha256"}<=set(row),"known complete source inventory representation")
   need(all(original[rel][key]==value for key,value in row.items()),"complete prepared source byte/mode/physical identity "+rel)
  before_pin=put(root/"complete-source-before-native.json",original)
  build_before=inventory(build);need("build.json"in build_before and build_before["build.json"]["bytes"]==q["build_bytes"] and build_before["build.json"]["sha256"]==q["build_sha256"],"original cold receipt complete")
  need(build_before["runtime.hepta"]["sha256"]==q["source_sha256"]and build_before["heptatorch"]["sha256"]==q["image_sha256"],"same original source/image")
  build_pin=put(root/"complete-build-before-native.json",build_before)
  supervisor=repo/"tests/current_runtime_process.py";sr,sp=stable(supervisor)
  need(sp["sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","whole original process supervisor")
  entry=repo/"tests/current_runtime_resources/qualify.py";er,ep=stable(entry)
  need(ep["bytes"]==20332 and ep["sha256"]=="b6651bc2c2c483f3cc96eca5af04b21d226d54666d9f5b49f9e6acba47496268","whole original qualifier and all its numerical/transport predicates")
  spec=importlib.util.spec_from_file_location("root_original_r3_supervisor",supervisor);P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P
  exec(compile(sr,str(supervisor),"exec",dont_inherit=True,optimize=0),P.__dict__)
  phase=root/"process";phase.mkdir()
  argv=[sys.executable,"-I","-S","-B",str(entry),"--repository",str(repo),"--build-directory",str(build),"--expected-build-sha256",q["build_sha256"],"--output",str(root/"qualification"),"--suite","r3"]
  put(root/"request.json",dict(argv=argv,cwd=str(repo),timeout_seconds=1800))
  terminal=P.execute(argv,phase,1800,cwd=repo,mirror_stderr=False);report["phases"].append(dict(name="original-r3-native-and-independent-qualifier",terminal=terminal));put(root/"terminal.json",terminal)
  rp=root/"qualification/report.json"
  if rp.is_file():
   raw,pin=stable(rp);actual=json.loads(raw);report["native_executed"]=actual.get("native_executed");report["original_qualifier_report"]=dict(path=str(rp),**pin)
   report["observed_original_status"]=actual.get("status");report["observed_original_failures"]=actual.get("failures")
  else:actual=None
  bad=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
  need(terminal["started"]and terminal["exit_code"]==0 and terminal["stdout_EOF"]and terminal["stderr_EOF"]and terminal["stderr_bytes"]==0 and not any(terminal.get(k)for k in bad),"original qualifier must terminate successfully and durably")
  need(actual and actual["status"]=="PASS_SELECTED_RESOURCES"and actual["native_executed"]is True and actual["selected_suites"]==["r3"]and actual["cases"]==3 and not actual["failures"],"all original three R3 cases plus original qualifier")
  suite=actual["suites"][0];need(suite["status"]=="PASS"and suite["cases"]==3 and suite["physical_original_domain"]["status"]=="PASS_COMPLETE_RESOURCE_ORIGINAL_RAW_DOMAIN","full original recipe, owners and raw domain")
  raw,pin=stable(root/"qualification/r3/actual/report.json");native=json.loads(raw)
  need(native["case_count"]==native["passed"]==3 and native["status"]=="PASS","original whole native case denominator")
  report.update(status="PASS_ORIGINAL_R3_NATIVE_AND_INDEPENDENT_QUALIFIER",native_executed=True,cases=3,frames=actual["frames"],checks=actual["checks"],
   native_report=dict(path=str(root/"qualification/r3/actual/report.json"),**pin),native_case_names=[c["name"]for c in native["cases"]],
   source_inventory_before=before_pin,build_inventory_before=build_pin,source_files=len(original),build_files=len(build_before),
   original_recipe_and_numeric_thresholds_unchanged=True,original_source_budget_unchanged=True,
   OOM_limit_restored=next(c for c in native["cases"]if c["name"]=="preserve_capacity_oom_recovery")["original_limit_restored"])
 except BaseException as e:report.update(status="FAIL_ORIGINAL_R3_ROOT",error=repr(e),traceback=traceback.format_exc())
 finally:
  try:
   if original is not None:
    after=inventory(Path(q["repository"]));report["source_inventory_after"]=put(root/"complete-source-after-native.json",after)
    diff=sorted(k for k in set(original)|set(after)if original.get(k)!=after.get(k))
    report["source_changes"]=diff;need(not diff,"whole source membership/bytes/nine fields changed")
    report["all18943_source_files_and_nine_fields_unchanged"]=True
   if build_before is not None:
    after=inventory(Path(q["build"]));report["build_inventory_after"]=put(root/"complete-build-after-native.json",after)
    diff=sorted(k for k in set(build_before)|set(after)if build_before.get(k)!=after.get(k))
    report["build_changes"]=diff;need(not diff,"whole build membership/bytes/nine fields changed")
    report["all_actual_build_bytes_and_nine_fields_unchanged"]=True
   if expected_raw is not None:need(stable(Path(q["inventory"]["path"]))==(expected_raw,expected_identity),"prepared inventory bytes and nine fields unchanged")
  except BaseException as e:report.update(status="FAIL_ORIGINAL_R3_ROOT",fence_error=repr(e),fence_traceback=traceback.format_exc())
 receipt=put(root/"REPORT.json",report);print(json.dumps(dict(status=report["status"],cases=report.get("cases"),frames=report.get("frames"),checks=report.get("checks"),error=report.get("error"),fence_error=report.get("fence_error"),report=dict(path=str(root/"REPORT.json"),bytes=receipt["bytes"],sha256=receipt["sha256"])),sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_ORIGINAL_R3_NATIVE_AND_INDEPENDENT_QUALIFIER"else 1
if __name__=="__main__":raise SystemExit(main())
