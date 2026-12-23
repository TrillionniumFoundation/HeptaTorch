import sys,json,hashlib,stat,types,traceback,fcntl
from pathlib import Path
q=json.load(sys.stdin);repo=Path(q["repository"]);out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise ValueError(m)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def facts(p):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
 b=p.read_bytes();r=dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode),physical={k:getattr(s,k)for k in F})
 need(r["physical"]=={k:getattr(p.lstat(),k)for k in F},"whole stable9");return r
def inventory(p):return{str(x.relative_to(p)):facts(x)for x in sorted(p.rglob("*"))if x.is_file()}
def public(r):return{k:r[k]for k in("bytes","sha256","mode")}
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete output")
 need(p.read_bytes()==b,"complete output readback")
def expected(path,pin):
 r=Path(path).read_bytes();need(len(r)==pin["bytes"]and sha(r)==pin["sha256"],"entire fixed inventory");return json.loads(r)
put(out/"controller.py",q["controller"].encode());put(out/"REQUEST.json",js(q))
report=dict(status="RUNNING",selected_original_suites=["original76","sum32","half47"],original35_qualified=False,full_pytorch_rewrite_complete=False,phases=[])
before=build_before=None
try:
 before=inventory(repo);need(len(before)==18997 and before==expected(q["physical_inventory"],q["physical_inventory_pin"])
  and{k:public(v)for k,v in before.items()}==expected(q["inventory"],q["inventory_pin"]),"complete exact frozen E46 source membership and9fields")
 B=Path(q["build"]);build_before=inventory(B);need(build_before["build.json"]["sha256"]==q["build_sha256"]and build_before["heptatorch"]["sha256"]==q["image_sha256"],"same frozen actual f846 build")
 put(out/"complete-source-before.json",js(before));put(out/"complete-build-before.json",js(build_before))
 p=repo/"tests/qualify_current_runtime.py";raw=p.read_bytes();need(sha(raw)==q["coordinator_sha256"],"entire original coordinator code retained")
 sys.path.insert(0,str(repo/"tests"));C=types.ModuleType("selected_original35_coordinator");C.__file__=str(p);sys.modules[C.__name__]=C
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),C.__dict__)
 need(C.ROOT==repo and C.GROUPS==tuple(q["all35_names"]),"entire original35 group inventory unchanged")
 inputs=C.Inputs();inputs.bind(p,q["coordinator_sha256"]);build_sha=C.build_binding(B,inputs);need(build_sha==q["build_sha256"],"original full build admission")
 fixtures=C.Fixtures(out,inputs,Path(q["torch_python"]))
 for name in report["selected_original_suites"]:
  row=dict(name=name,status="RUNNING",qualified=False);report["phases"].append(row)
  execution=out/(name+"-execution");execution.mkdir();directory=out/name
  print(json.dumps(dict(suite=name,state="starting_original_entry")),flush=True)
  try:
   with Path(q["oracle_lock"]).open("a+b")as lock:
    fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
    argv=C.runner_command(name,B,build_sha,directory,fixtures,inputs,Path(q["torch_python"]))
    intent=None
    if name=="half47":intent,row["execution_intent"]=C.observer_intent(argv,execution,inputs)
    row["argv"]=argv;terminal=C.execute(argv,execution,C.SUITE_TIMEOUT_SECONDS[name]);row["runner"]=terminal
   path=directory/"report.json";observed=json.loads(inputs.bind(path))if path.is_file()else None
   row["original_report"]=dict(path=str(path),**facts(path))if observed else None
   row["original_status"]=observed.get("status")if observed else None
   C.require(terminal["started"]is True and terminal["exit_code"]==0 and terminal["stdout_EOF"]is True and terminal["stderr_EOF"]is True and terminal["stderr_bytes"]==0 and not terminal.get("timed_out")and not terminal.get("forced_cleanup")and not terminal.get("cleanup_errors")and not terminal.get("running_descendants_after_cleanup"),"original complete process and both EOF")
   C.require(observed is not None and observed["source_sha256"]==C.SOURCE and observed["native_sha256"]==C.IMAGE,"original source/image report binding")
   if intent is not None:C.check_observer_intent(intent,terminal,execution,inputs)
   if name=="original76":counts=C.qualify_legacy(observed,build_sha)
   elif name=="sum32":counts=C.qualify_sum32(observed,build_sha)
   else:
    source=fixtures.half47();proof=C.qualify_half47(observed,repo,B,build_sha,directory,source["source"],source["root"],inputs,execution)
    counts=C.save_physical_qualification(name,proof,build_sha,directory,inputs)
   need(counts["cases"]=={"original76":76,"sum32":32,"half47":47}[name],"complete original selected group denominator")
   row.update(status="PASS",qualified=True,counts=counts)
  except BaseException as e:row.update(status="FAIL",error=repr(e),traceback=traceback.format_exc())
  print(json.dumps(dict(suite=name,status=row["status"],qualified=row["qualified"],error=row.get("error"),counts=row.get("counts"))),flush=True)
  put(out/(name+"-outer-result.json"),js(row))
 recheck=inputs.recheck();need(recheck is None or recheck==[],"complete original physical input recheck")
 report["original_inputs"]=inputs.records
 report["status"]="PASS_ACTUAL_THREE_SELECTED_ORIGINAL_OUTERS_ONLY"if all(x["qualified"]for x in report["phases"])else"FAIL_SELECTED_ORIGINAL_OUTERS"
except BaseException as e:report.update(status="FAIL",error=repr(e),traceback=traceback.format_exc())
try:
 if before is not None:
  after=inventory(repo);put(out/"complete-source-after.json",js(after))
  need(not(set(before)-set(after))and set(after)-set(before)<=set(q["allowed_new_locators"])and all(after[k]==v for k,v in before.items()),"all original source bytes and9fields unchanged; only explicit new strict reference locators")
  manifest={k:public(v)for k,v in after.items()};put(out/"complete-source-after-public.json",js(manifest))
  report.update(all_source_bytes_and9fields_unchanged=True,created_reference_locators={k:after[k]for k in set(after)-set(before)},next_source_inventory=dict(path=str(out/"complete-source-after-public.json"),bytes=len(js(manifest)),sha256=sha(js(manifest))))
 if build_before is not None:
  build_after=inventory(Path(q["build"]));put(out/"complete-build-after.json",js(build_after));need(build_after==build_before,"entire build bytes and9fields unchanged");report["all_build_bytes_and9fields_unchanged"]=True
except BaseException as e:report.update(status="FAIL",fence_error=repr(e),fence_traceback=traceback.format_exc())
put(out/"REPORT.json",js(report));print(json.dumps(dict(status=report["status"],error=report.get("error"),fence_error=report.get("fence_error"),original35_qualified=False,report=dict(path=str(out/"REPORT.json"),**public(facts(out/"REPORT.json"))))),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS")else 1)
