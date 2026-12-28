"""Run one explicit original cold or native318 request under its unchanged observed limits."""
import argparse,hashlib,json,os,re,signal,stat,subprocess,sys,time,traceback,types
from pathlib import Path
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(e):return {k:e[k] for k in("bytes","sha256")}
def unique(rows):
 out={}
 for k,v in rows:
  need(k not in out,"duplicate JSON key");out[k]=v
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected=None):
 p=Path(path);need(p.is_absolute() and not any(x.is_symlink() for x in(p,*p.parents)),"absolute non-symlink input")
 with p.open("rb") as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link input");raw=f.read();b=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(b,k)==getattr(c,k) for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 if expected is not None:need(pin(raw)==ident(expected),"complete fixed file "+str(p))
 return raw
def entry(path):return dict(path=str(path),**pin(read(path)))
def put(path,value):
 raw=value if isinstance(value,bytes) else enc(value)
 need(not any(x.is_symlink() for x in(path,*path.parents)),"ordinary output")
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(read(path)==raw,"complete output readback");return dict(path=str(path),**pin(raw))
def relative(name):
 p=Path(name);need(name and str(p)==name and not p.is_absolute() and ".." not in p.parts,"normalized relative path");return p
def members(root):
 result=set()
 for path in root.rglob("*"):
  need(not path.is_symlink(),"symbolic member")
  mode=path.lstat().st_mode;need(stat.S_ISDIR(mode) or stat.S_ISREG(mode),"ordinary member")
  if stat.S_ISREG(mode):result.add(path.relative_to(root).as_posix())
 return result
def manager_query(unit,env):
 argv=["/usr/bin/systemctl","--user","show",unit,"--property=Id,LoadState,ActiveState,SubState,Result,ExecMainCode,ExecMainStatus,MainPID,ControlGroup,MemoryMax,RuntimeMaxUSec"]
 try:
  p=subprocess.run(argv,capture_output=True,timeout=10,env=env)
  return dict(argv=argv,exit_code=p.returncode,stdout=p.stdout.decode(),stderr=p.stderr.decode())
 except BaseException as e:return dict(argv=argv,error_type=type(e).__name__,error=str(e))
def kill_own_unit(unit,env):
 argv=["/usr/bin/systemctl","--user","kill","--kill-whom=all",unit]
 try:
  p=subprocess.run(argv,capture_output=True,timeout=10,env=env)
  return dict(argv=argv,exit_code=p.returncode,stdout=p.stdout.decode(),stderr=p.stderr.decode())
 except BaseException as e:return dict(argv=argv,error_type=type(e).__name__,error=str(e))
def run_bounded(original,original_pin,controller,interpreter,kind,unit,out,code,env,execute):
 timeout,memory={"cold":(600,4294967296),"native318":(1200,4294967296),"native16":(1200,4294967296),"native3043":(1200,4294967296),"native196":(1200,4294967296),"native344":(1200,4294967296),"diagnostic128":(1200,4294967296)}[kind]
 command=[original["executable"],*original["args"]];cwd=original["cwd"]
 inp=put(out/"stdin.bin",original["stdin"].encode())
 q=dict(schema="r47.original318.local-task-request.v1",task_kind=kind,unit=unit,command=command,cwd=cwd,
  uid=os.getuid(),gid=os.getgid(),timeout_seconds=timeout,memory_max_bytes=memory,stdin=inp,
  original_launch=original_pin,controller=controller,interpreter=interpreter,interpreter_invocation_path=command[0],
  execution_mode="code"if kind=="cold"else"script",env=original["env"],new_local_execution=True,GitHub_execution=False,
  historical_H_job_restarted=False,original_resource_limits_unchanged=True,
  stdin_delivery="verified-original-regular-file-fd0")
 rq=put(out/"REQUEST.json",q);obs=out/"OBSERVED_CGROUP.json"
 argv=["/usr/bin/systemd-run","--user","--quiet","--wait","--pipe","--service-type=exec","--unit="+unit,
  "--working-directory="+cwd,"--property=MemoryAccounting=yes","--property=MemoryMax="+str(memory),
  "--property=RuntimeMaxSec="+str(timeout),"--property=Nice=0","--property=KillMode=control-group",
  "--property=TimeoutStopSec=15s","--property=OOMPolicy=stop",
  "--setenv=XDG_RUNTIME_DIR="+env["XDG_RUNTIME_DIR"],"--setenv=DBUS_SESSION_BUS_ADDRESS="+env["DBUS_SESSION_BUS_ADDRESS"],
  "/usr/bin/python3","-I","-S","-B",str(code/"LOCAL_TASK_STAGE_ENTRY.py"),rq["path"],str(obs)]
 if not execute:
  pp=put(out/"PREPARED_TASK.json",dict(schema="r47.original318.prepared-local-task.v1",status="PREPARED_NOT_EXECUTED",
   request=rq,planned_supervisor_argv=argv,actual_receipt=None,native_executed=False,compiler_executed=False))
  return pp,None
 before=manager_query(unit,env);bp=put(out/"UNIT_BEFORE.json",before)
 need(before.get("exit_code")in(0,1,4)and "LoadState=not-found"in before.get("stdout",""),"unit must not already exist")
 launch=put(out/"LAUNCH.json",dict(argv=argv,stdin=inp,stdin_transport="verified-original-regular-file-fd0",
  supervisor_stdin="/dev/null",cwd=cwd,environment=env,new_local_execution=True,unit_before=bp))
 p=None;error=None;timed_out=False;cleanup=[];start=time.monotonic();so=out/"stdout.log";se=out/"stderr.log"
 try:
  with so.open("xb")as stdout,se.open("xb")as stderr,open(os.devnull,"rb")as no_input:
   p=subprocess.Popen(argv,stdin=no_input,stdout=stdout,stderr=stderr,cwd=cwd,env=env,start_new_session=True)
   try:p.wait(timeout=timeout+45)
   except subprocess.TimeoutExpired:
    timed_out=True;cleanup.append(kill_own_unit(unit,env))
    if p.poll()is None:os.killpg(p.pid,signal.SIGKILL)
    p.wait(timeout=10)
   stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
 except BaseException as e:
  error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
  if p is not None and p.poll()is None:
   cleanup.append(kill_own_unit(unit,env))
   if p.poll()is None:os.killpg(p.pid,signal.SIGKILL)
   p.wait(timeout=10)
 observed=entry(obs)if obs.is_file()else None;observation_check=None
 if observed:
  try:
   a=parse(read(obs));need(a["unit"]==unit and a["actual_command"]==command and a["memory_max"]==str(memory)and a["runtime_max_seconds"]==timeout,"whole actual resource observation")
   need(a["task_kind"]==kind and a["new_local_execution"]is True and a["GitHub_execution"]is False and a["old_H_job_replayed"]is False,"new task execution scope")
   need(a["stdin"]==inp and a["stdin_delivery"]=="verified-original-regular-file-fd0","complete original stdin delivery")
   observation_check=True
  except BaseException as e:
   observation_check=False;error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
 after=put(out/"UNIT_AFTER.json",manager_query(unit,env))
 record=dict(schema="r47.original318.actual-local-task.v1",task_kind=kind,name=unit,unit=unit,command=command,cwd=cwd,stdin=inp,
  request=rq,launch=launch,unit_before=bp,unit_after=after,timeout_seconds=timeout,memory_max_bytes=memory,
  observed_cgroup=observed,observation_check=observation_check,exit_code=None if p is None else p.poll(),
  supervisor_timeout=timed_out,elapsed_seconds=time.monotonic()-start,supervisor_pid=None if p is None else p.pid,
  output_complete=p is not None and p.poll()is not None and so.is_file()and se.is_file(),
  stdout=entry(so)if so.is_file()else None,stderr=entry(se)if se.is_file()else None,cleanup=cleanup,error=error,
  new_local_execution=True,GitHub_execution=False,old_H_job_replayed=False)
 rp=put(out/"RECEIPT.json",record)
 print("R47_ORIGINAL_TASK="+json.dumps(dict(task_kind=kind,exit_code=record["exit_code"],receipt=rp,observed_cgroup=observed),sort_keys=True),flush=True)
 return rp,record
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--launch",type=Path,required=True);ap.add_argument("--launch-sha256",required=True)
 ap.add_argument("--controller",type=Path,required=True);ap.add_argument("--controller-sha256",required=True)
 ap.add_argument("--task-kind",choices=("diagnostic128",),required=True)
 ap.add_argument("--unit",required=True);ap.add_argument("--output",type=Path,required=True)
 ap.add_argument("--execute",action="store_true",help="Run only this already frozen explicit request; default prepares records without execution")
 a=ap.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated supervisor without optimization")
 code=Path(__file__).absolute().parent;out=a.output.absolute();need(not out.exists(),"fresh output; never restart an unknown previous task")
 need(re.fullmatch(r"heptatorch-r47-[a-z0-9-]{1,100}\.service",a.unit)is not None,"explicit unique task unit")
 for h in(a.launch_sha256,a.controller_sha256):need(re.fullmatch("[0-9a-f]{64}",h)is not None,"complete requested hash")
 out.mkdir(parents=True,exist_ok=False)
 final=dict(schema="r47.original318.local-task-supervision-report.v1",status="PREPARING",new_local_execution=bool(a.execute),
  GitHub_execution=False,old_H_job_replayed=False,task_kind=a.task_kind,actual_receipt=None,new318_qualification=None)
 rc=1
 try:
  entry_pin={"bytes":8290,"sha256":"9d745b879e915e17de30217d335852b0b555713c9e868c3fa0b290b96821b7ec"}
  verifier_pin={"bytes":13621,"sha256":"58ea3ae6241c1f73711c9667abd202de46d82dbc3a6f943b0601c95a25ec5e8f"}
  read(code/"LOCAL_TASK_STAGE_ENTRY.py",entry_pin);verifier_raw=read(code/"OPERATOR_RECORDS.py",verifier_pin)
  launch_path=a.launch.absolute();raw=read(launch_path)
  need(pin(raw)["sha256"]==a.launch_sha256,"exact frozen original launch")
  original=parse(raw);original_pin=entry(launch_path);put(out/"ORIGINAL_LAUNCH.json",raw)
  controller_path=a.controller.absolute();controller_raw=read(controller_path)
  need(pin(controller_raw)["sha256"]==a.controller_sha256,"exact complete controller");controller=entry(controller_path)
  put(out/"ORIGINAL_CONTROLLER.py",controller_raw)
  command=[original["executable"],*original["args"]];kind=a.task_kind
  timeout,memory={"cold":(600,4294967296),"native318":(1200,4294967296),"native16":(1200,4294967296),"native3043":(1200,4294967296),"native196":(1200,4294967296),"native344":(1200,4294967296),"diagnostic128":(1200,4294967296)}[kind]
  need(original["timeout_seconds"]==timeout and original["memory_max_bytes"]==memory,"unchanged original total budget")
  need(original.get("nice",0)==0 and original.get("cpu_quota_percent")is None,"original unrestricted CPU policy")
  need(original["env"]==({}if kind=="cold"else{"PYTHONHASHSEED":"0"}),"unchanged original environment")
  need(Path(original["cwd"]).is_absolute()and Path(original["cwd"]).is_dir(),"original existing working directory")
  need(type(original["stdin"])is str and command[1:4]==["-I","-S","-B"],"complete original stdin and interpreter flags")
  need(Path(command[0]).is_absolute()and os.access(command[0],os.X_OK),"original executable invocation")
  interpreter=entry(Path(command[0]).resolve(strict=True))
  need(read(interpreter["path"])[:4]==b"\x7fELF","complete original interpreter ELF")
  if kind=="cold":
   need(len(command)==6 and command[4]=="-c"and command[5].encode()==controller_raw,"original cold complete-code argv")
  elif kind=="native318":
   need(len(command)==5 and command[4]==str(controller_path),"original318 complete script argv")
   need(pin(controller_raw)=={"bytes":24677,"sha256":"c1090e9bbd6ceb281bef409b30e5d5fa3927d189a056c6a829874542b8c4edf6"},"frozen318 observer controller")
   need(ident(interpreter)=={"bytes":31062600,"sha256":"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d"},"original318 interpreter byte identity")
  else:
   need(len(command)==5 and command[4]==str(controller_path),"explicit original16 or original3043 script argv")
   need(pin(controller_raw)=={"diagnostic128":{"bytes":39798,"sha256":"d648711bd3269d265e867c1de6a3a4ea6c1c70d4bc2bdb893a7426bed2352f9f"},"native16":{"bytes":26798,"sha256":"db4f5842d961099aa8d923303cbc01aca61f76fd51d61ff57c124e841b5b707e"},"native3043":{"bytes":29175,"sha256":"f5cdbcf4ecde73794819f3201b6b8128cfa572976faac07c5553c8350f37bb7f"},"native196":{"bytes":26367,"sha256":"1b404250e4dee7d0a144ac5dd87601d95e27bea71f8ccedde12a3c028727dd62"},"native344":{"bytes":27999,"sha256":"10e19bc2938e4c6b0e7bd0a7705cb381afd5677881f8bdd65e84eef6e2aba0d7"}}[kind],"fixed complete original16 or original3043 controller")
   need(ident(interpreter)=={"bytes":31062600,"sha256":"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d"},"unchanged native interpreter byte identity")
  uid=os.getuid();runtime=Path("/run/user")/str(uid)
  env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","XDG_RUNTIME_DIR":str(runtime),"DBUS_SESSION_BUS_ADDRESS":"unix:path="+str(runtime/"bus")}
  identity=dict(uid=uid,gid=os.getgid(),pid=os.getpid(),python=sys.version,flags=str(sys.flags),uname=list(os.uname()),
   boot_id=Path("/proc/sys/kernel/random/boot_id").read_text().strip(),cwd=str(Path.cwd()),user_bus=str(runtime/"bus"))
  put(out/"IDENTITY.json",identity)
  if a.execute:
   need(Path("/sys/fs/cgroup/cgroup.controllers").is_file(),"actual unified cgroup v2")
   need(runtime.is_dir()and runtime.stat().st_uid==uid and(runtime/"bus").exists(),"actual account-owned user manager")
  plan=dict(original_launch=original_pin,controller=controller,interpreter=interpreter,
   observer=entry(code/"LOCAL_TASK_STAGE_ENTRY.py"),record_verifier=entry(code/"OPERATOR_RECORDS.py"),
   resources=dict(timeout_seconds=timeout,memory_max_bytes=memory,nice=0,cpu_quota_percent=None),
   original_command=command,original_cwd=original["cwd"],original_env=original["env"],original_stdin=pin(original["stdin"].encode()),
   whole_argv_and_stdin_preserved=True,stdin_transport_adaptation="Byte-identical verified original regular file is opened at fd0 by the observer before execve; supervisor stdin is /dev/null",
   actual_H_job_id=None,actual_H_nonce=None)
  final["input_plan"]=put(out/"INPUT_PLAN.json",plan)
  rp,record=run_bounded(original,original_pin,controller,interpreter,kind,a.unit,out,code,env,a.execute)
  if record is None:
   final.update(status="PREPARED_ORIGINAL_TASK_NOT_EXECUTED",prepared=rp,compiler_executed=False,native_executed=False);rc=0
  else:
   final["actual_receipt"]=rp;final["actual_exit_code"]=record["exit_code"]
   need(record["output_complete"]and not record["supervisor_timeout"]and record["error"]is None,"complete original task terminal record")
   need(record["observed_cgroup"]is not None and record["observation_check"]is True,"actual original limits observed")
   verifier=types.ModuleType("_complete_actual_operator_receipt");verifier.__file__=str(code/"OPERATOR_RECORDS.py")
   exec(compile(verifier_raw,verifier.__file__,"exec"),verifier.__dict__)
   expected=dict(task_kind=kind,timeout_seconds=timeout,memory_max_bytes=memory,command=command,cwd=original["cwd"],env=original["env"],
    controller=controller,interpreter=interpreter,execution_mode="code"if kind=="cold"else"script",original_launch=original_pin,
    stdin=record["stdin"],exit_code=record["exit_code"],unit=a.unit)
   def bound_read(e):return read(e["path"],e)
   fact=verifier.verify(bound_read,dict(receipt=rp,observer=entry(code/"LOCAL_TASK_STAGE_ENTRY.py")),expected)
   final["record_verification"]=put(out/"RECORD_VERIFICATION.json",fact)
   final.update(status="ORIGINAL_TASK_EXIT_ZERO"if record["exit_code"]==0 else"ORIGINAL_TASK_NONZERO_PRESERVED",
    original_process_success=record["exit_code"]==0)
   rc=record["exit_code"]if 0<=record["exit_code"]<=255 else 1
 except BaseException as e:
  final.update(status="FAIL_LOCAL_TASK_PREPARATION_OR_SUPERVISION",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
 finally:
  fp=put(out/"FINAL_REPORT.json",final)
  inventory={name:entry(out/relative(name))for name in sorted(members(out))}
  ip=put(out/"ALL_ARTIFACTS.json",dict(schema="r47.original318.complete-operator-records.v1",files=inventory))
  hp=put(out/"HANDOFF.json",dict(status=final["status"],report=fp,artifacts=ip,actual_receipt=final.get("actual_receipt"),
   task_kind=a.task_kind,new318_qualification=None,old_H_job_replayed=False))
  print("R47_ORIGINAL_TASK_FINAL="+json.dumps(dict(status=final["status"],handoff=hp,report=fp),sort_keys=True),flush=True)
 return rc
if __name__=="__main__":raise SystemExit(main())
