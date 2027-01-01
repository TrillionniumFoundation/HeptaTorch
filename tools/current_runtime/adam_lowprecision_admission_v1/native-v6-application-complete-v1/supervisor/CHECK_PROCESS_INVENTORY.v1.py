#!/usr/bin/env python3
"""Pure Python process-inventory exit/negative checks plus ordinary rapid-exit pipe fixture."""
import argparse,hashlib,importlib.util,json,os,resource,signal,sys,time,types
from pathlib import Path
OLD=(15402,"803b353a1b3f3c443d8bc34b84a96de18e7ada0697a5a3d6551d0c2af6bbb739")
NEW=(15445,"26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0")
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete fixture output")
 need(p.read_bytes()==b,"complete fixture readback")
def load(p,label,want):
 b=p.read_bytes();need((len(b),pin(b)["sha256"])==want,"whole original/new control");s=importlib.util.spec_from_file_location(label,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m,b
def row(pid,ppid=1,start=123):return dict(pid=pid,ppid=ppid,pgrp=pid,session=pid,start_ticks=start,state="R",raw="fixture")
def one(m,scenario):
 original_path,original_identity=m.Path,m.identity;seen=[]
 entries=scenario.get("entries",[10,20]);parents=iter(scenario.get("parents",[row(10),row(10),row(10)]))
 class FakePath:
  def __init__(self,*args):need(args==("/proc",),"only proc enumeration")
  def iterdir(self):
   if scenario.get("enumeration_error"):raise PermissionError("visible proc inventory denied")
   return iter(types.SimpleNamespace(name=str(x))for x in entries)
 def ident(pid):
  seen.append(pid)
  if pid==10:return next(parents)
  if scenario.get("child_error"):raise PermissionError("child stat denied")
  return None if scenario.get("child_absent")else row(pid,10 if pid==20 else 1)
 try:
  m.Path,m.identity=FakePath,ident
  try:value=m.direct_children(10);result=dict(kind="return",value=value)
  except BaseException as e:result=dict(kind=type(e).__name__,message=str(e))
 finally:m.Path,m.identity=original_path,original_identity
 result["identity_reads"]=seen;return result
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--base",type=Path,required=True);a=ap.parse_args();root=a.base;out=root/"supervisor-inventory-race-v3/actual-v1";out.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));t,c=time.monotonic(),time.process_time()
 old,ob=load(root/"PROC_EXIT_PIPE_SUPERVISOR.v2.py","old_pipe",OLD);new,nb=load(root/"PROC_EXIT_PIPE_SUPERVISOR.v3.py","new_pipe",NEW)
 cases=[
 ("stable",{},("return","return")),
 ("before_exit",dict(parents=[None]),("FileNotFoundError","FileNotFoundError")),
 ("exit_between_identity_and_listing",dict(entries=[20],parents=[row(10),None]),("AssertionError","FileNotFoundError")),
 ("live_parent_missing",dict(entries=[20],parents=[row(10),row(10)]),("AssertionError","AssertionError")),
 ("duplicate_PID",dict(entries=[10,10,20]),("AssertionError","AssertionError")),
 ("PID_reused",dict(parents=[row(10),row(10),row(10,start=124)]),("AssertionError","AssertionError")),
 ("parent_exits_during_full_reads",dict(parents=[row(10),None,None]),("FileNotFoundError","FileNotFoundError")),
 ("inventory_permission",dict(enumeration_error=True),("PermissionError","PermissionError")),
 ("child_stat_permission",dict(child_error=True),("PermissionError","PermissionError")),
 ("vanished_child",dict(child_absent=True),("return","return")),
 ("unrelated_process",dict(entries=[10,21]),("return","return")),
 ("reused_missing_parent",dict(entries=[20],parents=[row(10),row(10,start=124)]),("AssertionError","AssertionError"))
 ]
 results=[]
 for name,scenario,want in cases:
  ro,rn=one(old,scenario),one(new,scenario);need((ro["kind"],rn["kind"])==want,"exact exit/rejection scenario "+name)
  if name=="stable":need(ro["value"]==rn["value"]==[20],"whole direct children return")
  if name in("vanished_child","unrelated_process"):need(ro["value"]==rn["value"]==[],"no phantom child")
  results.append(dict(name=name,old=ro,new=rn,expected=list(want)))
 old_path,old_id,old_os=new.Path,new.identity,new.os
 try:
  new.os=types.SimpleNamespace(getpid=lambda:10)
  new.direct_children_original=new.direct_children
  new.direct_children=lambda pid:(_ for _ in()).throw(FileNotFoundError("own identity absent"))
  try:new.descendants()
  except AssertionError:own_refusal=True
  else:own_refusal=False
  need(own_refusal,"own supervisor disappearance remains rejection")
 finally:
  new.direct_children=new.direct_children_original;del new.direct_children_original;new.Path,new.identity,new.os=old_path,old_id,old_os
 child_code="import subprocess,sys\nfor _ in range(24):\n p=subprocess.Popen([sys.executable,'-I','-S','-c','pass'],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True);assert p.wait(timeout=1)==0\nsys.stdout.write('all24-fast-exits\\n');sys.stderr.write('exact-stderr\\n')\n"
 fixture=out/"FAST_EXIT_FIXTURE.py";put(fixture,child_code.encode());fd=out/"actual-fast-exits";fd.mkdir()
 terminal=new.supervise([sys.executable,"-I","-S","-B",str(fixture)],fd,outer_seconds=5,CPU_seconds=4)
 put(fd/"TERMINAL.json",enc(terminal));need(terminal["protocol_pass"] and terminal["cleanup_complete"]and terminal["stdout_EOF"]and terminal["stderr_EOF"],"real rapid-exit original pipe protocol")
 need((fd/"stdout.original.log").read_bytes()==b"all24-fast-exits\n"and(fd/"stderr.original.log").read_bytes()==b"exact-stderr\n","exact full real streams")
 need((root/"PROC_EXIT_PIPE_SUPERVISOR.v2.py").read_bytes()==ob and(root/"PROC_EXIT_PIPE_SUPERVISOR.v3.py").read_bytes()==nb,"whole controls unchanged")
 report=dict(schema="heptatorch.process-inventory-exit-race.actual-checks.v3",status="PASS_PURE_PYTHON_EXIT_AND_REFUSAL_CHECKS",cases=results,own_disappearance_rejected=own_refusal,original=pin(ob),candidate=pin(nb),rapid_exit_children=24,actual_fixture_terminal=pin((fd/"TERMINAL.json").read_bytes()),new_native_or_Torch_or_VM_executed=False,CPU_seconds=time.process_time()-c,wall_seconds=time.monotonic()-t,limits=dict(CPU=10,wall=15,AS=268435456,nice=19))
 need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"same bounded pure checker");put(out/"REPORT.json",enc(report));print(json.dumps({k:report[k]for k in("status","rapid_exit_children","CPU_seconds","wall_seconds")}),flush=True)
if __name__=="__main__":main()
