#!/usr/bin/env python3
"""Only process observation tests: no HIA, VM, Torch, Owner or wire execution."""
import ast,errno,hashlib,importlib.util,json,os,resource,signal,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def put(p,d):
 b=(json.dumps(d,sort_keys=True,indent=2)+"\n").encode()
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only write")
 need(p.read_bytes()==b,"whole readback")
def main():
 out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)))
 def expired(*x):raise TimeoutError("15-second fixture bound")
 signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,15)
 start,cpu=time.monotonic(),time.process_time();d=dict(status="FAIL",native_HIA_executed=False,source_VM_executed=False,Torch_executed=False,damaged_Owner_or_wire_executed=False,checks=[],process_fixtures=[],original_cohort_caps_changed=False);inputs={}
 try:
  for old,new,fn in(("ORIGINAL_PIPE_SUPERVISOR.py","PROC_EXIT_PIPE_SUPERVISOR.v2.py","identity"),("ORIGINAL_NATIVE_HELPERS.py","PROC_EXIT_NATIVE_HELPERS.v2.py","process_identity")):
   for name,isnew in((old,False),(new,True)):
    raw=(R/name).read_bytes();inputs[name]=raw;n=next(x for x in ast.parse(raw).body if isinstance(x,ast.FunctionDef)and x.name==fn)
    for cls,num,absent in((FileNotFoundError,errno.ENOENT,True),(ProcessLookupError,errno.ESRCH,isnew),(PermissionError,errno.EACCES,False),(OSError,errno.EIO,False)):
     error=cls(num,"fixed OS error kind")
     class Fake:
      def read_text(self):raise error
     ns=dict(Path=lambda *x:Fake(),need=need);exec(compile(ast.Module(body=[n],type_ignores=[]),name,"exec"),ns);caught=None;value="no-return"
     try:value=ns[fn](123)
     except BaseException as e:caught=e
     need((caught is None and value is None)if absent else caught is error,"only ENOENT and new ESRCH mean absent")
     d["checks"].append(dict(file=name,error=cls.__name__,errno=num,absent_returned=absent,other_error_preserved=not absent))
  p=R/"PROC_EXIT_PIPE_SUPERVISOR.v2.py";sp=importlib.util.spec_from_file_location("proc_fixture",p);S=importlib.util.module_from_spec(sp);sp.loader.exec_module(S)
  need(S.LIMITS==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),"all original cohort limits")
  programs=[("rapid128","import os,sys\nfor i in range(128):\n p=os.fork()\n if p==0:os._exit(0)\n assert os.waitpid(p,0)==(p,0)\nprint('128 ordinary child exits',flush=True)\nprint('complete stderr',file=sys.stderr,flush=True)\n",0,b"128 ordinary child exits\n",b"complete stderr\n"),("exit7","import sys\nprint('ordinary exit7',flush=True)\nprint('complete failed stderr',file=sys.stderr,flush=True)\nsys.exit(7)\n",7,b"ordinary exit7\n",b"complete failed stderr\n")]
  for name,code,exit_code,stdout,stderr in programs:
   dest=out/name;dest.mkdir();r=S.supervise([sys.executable,"-I","-S","-B","-c",code],dest,outer_seconds=10,CPU_seconds=5)
   need(r["exit_code"]==exit_code and r["stdout_EOF"]and r["stderr_EOF"]and r["cleanup_complete"]and r["all_owned_process_identities_gone"]and not r["supervisor_errors"],"actual terminal/process completion")
   need(r["protocol_pass"]is(exit_code==0)and(dest/"stdout.original.log").read_bytes()==stdout and(dest/"stderr.original.log").read_bytes()==stderr,"exact actual pipe bytes and exit distinction")
   put(dest/"TERMINAL.json",r);d["process_fixtures"].append(dict(name=name,terminal=r))
  need(all((R/n).read_bytes()==b for n,b in inputs.items()),"whole source inputs unchanged");d["inputs"]={n:pin(b)for n,b in inputs.items()};d["status"]="PASS_PROC_EXIT_EXCEPTION_BOUNDARY_AND_ACTUAL_PIPES"
 except BaseException as e:d["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  signal.setitimer(signal.ITIMER_REAL,0);d.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);put(out/"REPORT.json",d);print(json.dumps({k:d.get(k)for k in("status","CPU_seconds","wall_seconds","failure")}),flush=True)
 return int(not d["status"].startswith("PASS_"))
if __name__=="__main__":raise SystemExit(main())

