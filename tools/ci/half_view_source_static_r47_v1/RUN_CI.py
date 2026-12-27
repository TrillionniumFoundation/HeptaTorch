"""Run five new, explicitly bounded source-only stages from exact published bytes.

This orchestrator preserves the original materializer budgets, then runs the
half-view source-static entry. It never invokes an HIA compiler or native image.
Each command executes only after STAGE_ENTRY observes the actual system cgroup.
"""
import argparse,hashlib,json,os,pathlib,re,stat,subprocess,sys,time,traceback,types
from pathlib import Path

def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {key:row[key]for key in("bytes","sha256")}
def unique(rows):
 result={}
 for key,value in rows:
  need(key not in result,"duplicate JSON key");result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def relative(name):
 p=pathlib.PurePosixPath(name)
 need(name and str(p)==name and not p.is_absolute()and".."not in p.parts,"normalized relative path")
 return p
def read(path):
 p=Path(path)
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute non-symlink path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  raw=f.read();b=os.fstat(f.fileno())
 c=p.lstat()
 need(all(getattr(a,k)==getattr(b,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete read")
 return raw
def entry(path):return dict(path=str(path),**pin(read(path)))
def put(path,value):
 raw=value if isinstance(value,bytes)else enc(value)
 need(not any(x.is_symlink()for x in(path,*path.parents)),"output symbolic path")
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(read(path)==raw,"complete output readback");return dict(path=str(path),**pin(raw))
def member_names(root):
 result=set()
 for path in root.rglob("*"):
  need(not path.is_symlink(),"symbolic member")
  mode=path.lstat().st_mode;need(stat.S_ISDIR(mode)or stat.S_ISREG(mode),"ordinary member")
  if stat.S_ISREG(mode):result.add(path.relative_to(root).as_posix())
 return result
def select(value,keys):
 for key in keys:value=value[key]
 return value

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--repository",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"invoke /usr/bin/python3 -I -S -B")
 repo=a.repository.absolute();out=a.output.absolute();code=Path(__file__).absolute().parent
 for p in(repo,code):need(p.is_dir()and not any(x.is_symlink()for x in(p,*p.parents)),"real checkout and code directories")
 need(not out.exists()and out!=repo and repo not in out.parents and out not in repo.parents and not any(x.is_symlink()for x in(out,*out.parents)),"fresh output outside checkout")
 out.mkdir(parents=True)
 R=dict(schema="r47.half-view.new-ci-source-static.v1",status="PREPARING",stages=[],new_CI_execution=True,
  original_ai395_readback=False,original_jobs_restarted=False,compiler_executed=False,linker_executed=False,
  native_executed=False,Torch_executed=False,cold_qualification=None,native318_qualification=None,
  full_SOURCE_admission=None,historical_native_qualification_transferred=False,started_time_ns=time.time_ns())
 def check(path,expected):
  raw=read(path);need(pin(raw)==ident(expected),"whole fixed input "+str(path));return raw
 def capacity():
  s=os.statvfs(out);return dict(available_bytes=s.f_bavail*s.f_frsize,available_inodes=s.f_favail,block_size=s.f_frsize)
 try:
  identity={key:os.environ.get(name,"")for key,name in(("run_id","GITHUB_RUN_ID"),("run_attempt","GITHUB_RUN_ATTEMPT"),("commit","GITHUB_SHA"),("workflow","GITHUB_WORKFLOW"),("repository","GITHUB_REPOSITORY"))}
  need(re.fullmatch("[0-9]+",identity["run_id"])and re.fullmatch("[0-9]+",identity["run_attempt"])and re.fullmatch("[0-9a-f]{40}",identity["commit"]),"actual GitHub identity")
  need(identity["repository"]=="TrillionniumFoundation/HeptaTorch","fixed repository")
  head=subprocess.run(["/usr/bin/git","-C",str(repo),"rev-parse","HEAD"],capture_output=True,check=True)
  need(not head.stderr and head.stdout.decode().strip()==identity["commit"],"actual checked-out commit")
  R.update(identity=identity,host=dict(uname=list(os.uname()),python=sys.version,executable=sys.executable),initial_capacity=capacity())
  need(Path("/sys/fs/cgroup/cgroup.controllers").is_file(),"unified cgroup v2 required")
  sudo=subprocess.run(["/usr/bin/sudo","-n","true"],capture_output=True,timeout=10)
  need(sudo.returncode==0,"passwordless system-service supervisor required")
  lock=parse(read(code/"LOCK.json"));manifest_raw=check(code/"PACKAGE_MANIFEST.json",lock["manifest"]);M=parse(manifest_raw)
  need(member_names(code)==set(M["files"])|{"PACKAGE_MANIFEST.json","LOCK.json"},"exact CI directory members")
  for name,expected in M["files"].items():check(code/relative(name),expected)
  cfg=parse(read(code/"INPUTS.json"));need(cfg["stage_count"]==5,"five distinct stages")
  for name,expected in cfg["repository_inputs"].items():check(repo/relative(name),expected)
  for name,expected in cfg["scripts"].items():check(code/relative(name),expected)
  # These are published original CLI resource records, not new execution receipts.
  budgets=[]
  for row in cfg["original_budgets"]:
   raw=check(repo/relative(row["document"]),row["document_identity"]);doc=parse(raw)
   resource=select(doc,row["selector"])
   if row["json_string"]:resource=parse(resource)
   need(resource["timeout_seconds"]==row["timeout_seconds"]and resource["memory_max_bytes"]==row["memory_max_bytes"],"original per-stage budget "+row["name"])
   budgets.append(dict(row,whole_document=entry(repo/row["document"]),selected_original_resource=resource))
  put(out/"ORIGINAL_BUDGET_BINDINGS.json",budgets)
  declaration=parse(check(repo/relative(cfg["portable_declaration"]),cfg["repository_inputs"][cfg["portable_declaration"]]))
  need(declaration["timeout_seconds"]==180 and declaration["memory_max_bytes"]==2147483648 and declaration["stdin"]is None,"original view32 declaration")
  put(out/"VIEW32_DECLARED_CLI.json",check(repo/cfg["portable_declaration"],cfg["repository_inputs"][cfg["portable_declaration"]]))
  expected_budgets={r["name"]:(r["timeout_seconds"],r["memory_max_bytes"])for r in cfg["original_budgets"]}
  expected_budgets["halfview-source"]=(180,2147483648)
  need(len(cfg["stages"])==len(expected_budgets)and {s["name"]for s in cfg["stages"]}==set(expected_budgets),"exact original budget population")
  for stage in cfg["stages"]:need((stage["timeout_seconds"],stage["memory_max_bytes"])==expected_budgets[stage["name"]],"stage budget equals original record")
  put(out/"INPUTS.json",read(code/"INPUTS.json"));put(out/"PORTABLE_STEP_REVISION.json",read(code/"PORTABLE_STEP_REVISION.json"))
  module=types.ModuleType("original_cast_system_cgroup_runner");module.__file__=str(code/"ORIGINAL_CGROUP_RUNNER.py");sys.modules[module.__name__]=module
  exec(compile(check(code/"ORIGINAL_CGROUP_RUNNER.py",cfg["scripts"]["ORIGINAL_CGROUP_RUNNER.py"]),module.__file__,"exec"),module.__dict__)
  need(callable(module.run_bounded),"original supervisor function")
  py=["/usr/bin/python3","-I","-S","-B"]
  previous=None
  for stage in cfg["stages"]:
   name=stage["name"];destination=out/stage["output"]
   command=py+[str(repo/relative(stage["script"]))]
   if stage.get("base_assembly")is not None:command+=["--base-assembly",str(out/relative(stage["base_assembly"]))]
   if stage.get("repository"):command+=["--repository",str(repo)]
   command+=["--output",str(destination)]
   if stage.get("parent_package"):command+=["--parent-package",str(repo/relative(stage["parent_package"]))]
   plan=dict(name=name,argv=command,stdin=None,cwd=str(repo),timeout_seconds=stage["timeout_seconds"],
    memory_max_bytes=stage["memory_max_bytes"],whole_script=entry(repo/stage["script"]),prior_receipt=previous,
    command_changed_only_by_published_entry_and_explicit_checkout_output_paths=True,new_CI_execution=True)
   put(out/"controls"/(name+".json"),plan)
   receipt,result=module.run_bounded(name,command,None,stage["timeout_seconds"],stage["memory_max_bytes"],repo,out,code,identity)
   R["stages"].append(receipt);previous=receipt
   need(result["observed_cgroup"]is not None,"actual cgroup observation "+name)
   need(result["output_complete"]and not result["supervisor_timeout"]and result["error"]is None,"complete actual stage "+name)
   need(result["exit_code"]==0,"original stage returned nonzero "+name)
   report_path=destination/relative(stage["report"]);report_raw=read(report_path);report=parse(report_raw)
   need(report["status"]==stage["expected_status"],"exact terminal report "+name)
   R.setdefault("stage_reports",[]).append(dict(name=name,report=entry(report_path),status=report["status"]))
   if name=="halfview-source":
    need(report["compiler_executed"]is False and report["native_executed"]is False and report["original_H_job_replayed"]is False,"source-only terminal boundary")
    need(report["cold_qualification"]is None and report["native318_qualification"]is None and report["full_SOURCE_admission"]is None,"qualification stays separate")
    R["view32_report"]=entry(report_path);R["source_index"]=report["source_index"];R["original14limits"]=report["original14limits"]
  need(len(R["stages"])==5,"all five actual stages")
  R.update(status="PASS_NEW_CI_EXACT_HALF18_AND_VIEW32_SOURCE_STATIC",exact_half18_reconstructed=True,
   source_static_executed=True,cold_executed=False,original318_executed=False)
 except BaseException as error:
  R.update(status="FAIL_NEW_CI_HALF_VIEW_PREPARATION_OR_STATIC",error=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();R["final_capacity"]=capacity()
  rp=put(out/"FINAL_REPORT.json",R)
  print(json.dumps(dict(status=R["status"],report=rp,stages=len(R["stages"]),new_CI_execution=True),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_NEW_CI_EXACT_HALF18_AND_VIEW32_SOURCE_STATIC"else 1

if __name__=="__main__":raise SystemExit(main())
