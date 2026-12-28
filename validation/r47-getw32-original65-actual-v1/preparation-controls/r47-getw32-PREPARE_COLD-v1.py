"""Create fixed32 cold controls and verify the complete current source without compiler/native."""
import argparse,ast,concurrent.futures,contextlib,hashlib,io,json,os,pathlib,resource,stat,sys,time,traceback,types
P=pathlib.Path
WATCH={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=P(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary complete input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input");b=f.read();z=os.fstat(f.fileno())
 now=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(now,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 need(pin(b)==ident(e),"complete fixed input "+str(p));WATCH[str(p)]=dict(path=str(p),**pin(b));return b
def write(p,b):
 raw=b if isinstance(b,bytes)else enc(b);p.parent.mkdir(parents=True,exist_ok=True)
 need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary create-only output")
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 e=dict(path=str(p),**pin(raw));need(read(e)==raw,"complete published output");return e
def mod(name,path,raw):
 ast.parse(raw);compile(raw,str(path),"exec");m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,str(path),"exec"),m.__dict__);return m
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--bundle",required=True);ap.add_argument("--bundle-sha256",required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated preparation")
 p=P(a.bundle);raw=p.read_bytes();need(hashlib.sha256(raw).hexdigest()==a.bundle_sha256,"whole frozen materialization bundle")
 Q=json.loads(read(dict(path=str(p),**pin(raw))));out=P(Q["output"]);controls=P(Q["controls"]);need(not out.exists()and not controls.exists(),"fresh controls and preparation")
 out.mkdir(parents=True);controls.mkdir(parents=True)
 R=dict(schema="r47.getw32.original65-controls-preflight.v1",status="STARTING",compiler_executed=False,native_executed=False,SOURCE_reexecuted=False,semantic_models_reexecuted=False,started_time_ns=time.time_ns(),observed_process=dict(pid=os.getpid(),session=os.getsid(0),rlimit_as=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.getpriority(os.PRIO_PROCESS,0),cwd=str(P.cwd()),env=dict(os.environ)),files={})
 try:
  need(len(Q["files"])==11,"all frozen11 controls")
  tasks=[]
  for name,e in Q["files"].items():
   rel=P(name);need(not rel.is_absolute()and ".."not in rel.parts and str(rel)==name,"relative unique control")
   b=e["whole_utf8"].encode();need(pin(b)==ident(e),"complete transported control "+name)
   if name.endswith(".py"):ast.parse(b,filename=name);compile(b,name,"exec")
   elif name.endswith(".json"):json.loads(b)
   tasks.append((name,controls/rel,b))
  need(len({str(p)for n,p,b in tasks})==11,"unique independent control targets")
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   fs=[pool.submit(write,p,b)for n,p,b in tasks]
   for(n,p,b),future in zip(tasks,fs):R["files"][n]=future.result()
  manifest=json.loads(read(R["files"]["CONTROL_MANIFEST.json"]))
  need(set(manifest["files"])==set(Q["files"])-{"CONTROL_MANIFEST.json"},"complete cold control manifest")
  for name,e in manifest["files"].items():need(e==ident(R["files"][name]),"manifest exact file")
  inverse=json.loads(read(R["files"]["COMPLETE_CONTROL_INVERSE.json"]))
  for name,e in inverse["files"].items():
   before=e["whole_before_utf8"].encode();after=e["whole_after_utf8"].encode()
   need(pin(before)==e["before"]and pin(after)==e["after"]and read(R["files"][name])==after,"whole old/new control "+name)
   if name.endswith(".py"):ast.parse(before);compile(before,name,"exec")
   if"edits"in e:
    x=before
    for edit in e["edits"]:
     b=edit["before_utf8"].encode();c=edit["after_utf8"].encode();need(x.count(b)==1,"unique complete forward control");x=x.replace(b,c,1)
    need(x==after,"whole control forward")
    for edit in reversed(e["edits"]):
     b=edit["before_utf8"].encode();c=edit["after_utf8"].encode();need(x.count(c)==1,"unique complete reverse control");x=x.replace(c,b,1)
    need(x==before,"whole original control restored")
  b=read(R["files"]["SOURCE_COLD_BINDING.py"]);verify=b[b.index(b"def verify("):]
  need(pin(verify)=={"bytes":3503,"sha256":"a85a59627c2d06f4f470b68def953d05785ec3782c60666b997d0bacc9ba218f"}and verify==inverse["original_verify"]["whole_utf8"].encode(),"complete original65 verify unchanged")
  need(ident(R["files"]["COLD.py"])=={"bytes":6852,"sha256":"e6a359d141ab52c7712e6d461d0ffc1fedcc7492c02838f142bb4828e79dabf1"},"original complete COLD unchanged")
  core=inverse["whole_original_donor_construction_core"]["whole_utf8"].encode();need(pin(core)==ident(inverse["whole_original_donor_construction_core"])and b.count(core)==1,"original4900 construction predicate core unchanged")
  def audit(event,args):
   if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("preflight cannot launch compiler/native/process")
  sys.addaudithook(audit)
  BM=mod("_getw32_original65_source_binding",controls/"SOURCE_COLD_BINDING.py",b)
  q=json.loads(read(R["files"]["REQUEST.json"]));launch=json.loads(read(R["files"]["LAUNCH.json"]))
  need(launch["args"]==["-I","-S","-B","-c",read(R["files"]["COLD.py"]).decode()]and launch["stdin"].encode()==read(R["files"]["REQUEST.json"]),"original full code and stdin interface")
  print("GETW32_COLD_READONLY_BINDING_START",flush=True)
  v=BM.source(read,q)
  R["read_only_source_binding"]=write(out/"COMPLETE_READONLY_SOURCE_BINDING.json",v["fact"])
  need(v["fact"]["status"]=="PASS_EXACT_COMPLETED_GETW32_SOURCE_BINDING_ONLY","complete exact source binding")
  print("GETW32_COLD_READONLY_BINDING_PASS",flush=True)
  runner=mod("_getw32_original65_prepare_runner",controls/"RUN_LOCAL_TASK.py",read(R["files"]["RUN_LOCAL_TASK.py"]))
  args=[str(controls/"RUN_LOCAL_TASK.py"),"--launch",str(controls/"LAUNCH.json"),"--launch-sha256",R["files"]["LAUNCH.json"]["sha256"],"--controller",str(controls/"COLD.py"),"--controller-sha256",R["files"]["COLD.py"]["sha256"],"--task-kind","cold","--unit",Q["unit"],"--output",Q["prepared_output"]]
  need("--execute"not in args,"prepare never executes original65")
  saved=sys.argv;capture=io.StringIO()
  try:
   sys.argv=args
   with contextlib.redirect_stdout(capture):rc=runner.main()
  finally:sys.argv=saved
  write(out/"PREPARED_RUNNER_STDOUT.log",capture.getvalue().encode());need(rc==0,"real frozen-launch prepare path")
  rr=P(Q["prepared_output"])/"FINAL_REPORT.json";rb=rr.read_bytes();re=dict(path=str(rr),**pin(rb));actual=json.loads(read(re))
  need(actual["status"]=="PREPARED_ORIGINAL_TASK_NOT_EXECUTED"and actual["compiler_executed"]is False and actual["native_executed"]is False and actual["actual_receipt"]is None,"prepared original task has no unit execution")
  for e in list(WATCH.values()):read(e)
  R.update(status="PASS_GETW32_COMPLETE_SOURCE_BINDING_AND_ORIGINAL65_PREPARE_ONLY",all11_control_identities=True,complete_control_inverses=True,whole_original_COLD_verify_preserved=True,all_source_inputs_unchanged=True,prepared_report=re,prepared_argv=args,original_limits=v["builder"].LIMITS,counts=v["fact"]["counts"],watched_inputs=WATCH.copy())
 except BaseException as e:R.update(status="FAIL_GETW32_COMPLETE_SOURCE_BINDING_ORIGINAL65_PREPARE",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()),watched_inputs=WATCH.copy())
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R);hp=write(out/"HANDOFF.json",dict(status=R["status"],report=rp,source_index=Q["source_index"],compiler_executed=False,native_executed=False))
  print(json.dumps(dict(status=R["status"],report=rp,handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_GETW32_COMPLETE_SOURCE_BINDING_AND_ORIGINAL65_PREPARE_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
