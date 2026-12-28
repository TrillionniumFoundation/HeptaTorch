"""Fork only whole original Owner fixtures. One inherited total180s/2GiB cgroup."""
def _owner_parallel_cgroup(unit):
 import os
 from pathlib import Path
 lines=Path("/proc/self/cgroup").read_text().splitlines();rows=[x[3:]for x in lines if x.startswith("0::")]
 need(len(rows)==1 and rows[0].endswith("/"+unit),"one original total model cgroup")
 root=Path("/sys/fs/cgroup")/rows[0].lstrip("/")
 need((root/"memory.max").read_text().strip()=="2147483648","original total2GiB memory.max")
 return dict(path=rows[0],root=str(root),memory_max="2147483648",cpu_max=(root/"cpu.max").read_text().strip())
def _owner_parallel_memory(cg):
 from pathlib import Path
 root=Path(cg["root"]);answer={}
 for name in("memory.current","memory.peak","memory.events","cpu.stat"):
  answer[name]=(root/name).read_text()
 answer["smaps_rollup"]=Path("/proc/self/smaps_rollup").read_text()
 return answer
def _owner_parallel_write(path,data):
 import os
 from pathlib import Path
 path=Path(path)
 with path.open("xb")as f:f.write(data);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==data,"complete new worker record")
 return dict(path=str(path),**pin(data))
def _owner_parallel_read(e):
 from pathlib import Path
 p=Path(e["path"]);need(not p.is_symlink(),"ordinary worker output");raw=p.read_bytes()
 need(pin(raw)==ident(e),"complete worker output pin");return raw
def _owner_run_jobs(jobs,streams,all_calls,lexical):
 import os,resource,signal,sys,traceback
 from pathlib import Path
 cfg=globals().get("_OWNER_PARALLEL_CONFIG")
 need(type(cfg)is dict and cfg["max_workers"]==4 and cfg["total_wall_seconds"]==180 and cfg["total_memory_bytes"]==2147483648,"one fixed original aggregate resource envelope")
 need(len(jobs)==42 and len(cfg["jobs"])==42,"all original42 complete constructs")
 for ordinal,(phase,values,work)in enumerate(jobs):
  e=cfg["jobs"][ordinal]
  need(e["ordinal"]==ordinal and e["phase"]==phase and e["arguments"]==list(values)and work.__name__=="_owner_job_"+phase,"complete original job identity/order")
 root=Path(cfg["output"]);need(root.is_absolute()and not root.exists()and not any(p.is_symlink()for p in(root,*root.parents)),"fresh separate worker record directory");root.mkdir()
 parent_pid=os.getpid();parent_cgroup=_owner_parallel_cgroup(cfg["unit"]);parent_env=dict(os.environ);parent_argv=list(sys.orig_argv)
 source_raw=Path(__file__).read_bytes();need(pin(source_raw)==cfg["model"],"whole scheduled model identity")
 baseline_streams={k:enc(v)for k,v in streams.items()};prefix={k:len(v)for k,v in streams.items()};baseline_calls=set(all_calls)
 base_comparisons=enc(lexical["proof"]["comparisons"]);comparison_count=len(lexical["proof"]["comparisons"])
 launch=dict(schema="r47.owner196.original42-fork-launch.v1",parent_pid=parent_pid,unit=cfg["unit"],parent_cgroup=parent_cgroup,parent_memory=_owner_parallel_memory(parent_cgroup),parent_argv=parent_argv,environment=parent_env,max_workers=4,resource_scope="one total original180s/2GiB cgroup; no per-worker grant",jobs=cfg["jobs"],model=cfg["model"],prefix_lengths=prefix,all_original_fixture_bodies_unchanged=True)
 launch_pin=_owner_parallel_write(root/"LAUNCH.json",enc(launch))
 active={};waits={};next_job=0;peak_workers=0;clock=time.monotonic_ns()
 def start(ordinal):
  phase,values,work=jobs[ordinal];where=root/("%03d"%ordinal);where.mkdir()
  so=(where/"stdout.log").open("xb");se=(where/"stderr.log").open("xb")
  sys.stdout.flush();sys.stderr.flush()
  try:pid=os.fork()
  except BaseException:so.close();se.close();raise
  if pid==0:
   os.dup2(so.fileno(),1);os.dup2(se.fileno(),2);so.close();se.close()
   begin=time.monotonic_ns();cpu=time.process_time_ns();status=1;err=None;result=None;restored=False
   record=dict(schema="r47.owner196.complete-fixture-worker.v1",ordinal=ordinal,phase=phase,arguments=list(values),pid=os.getpid(),ppid=os.getppid(),launch=launch_pin,model=cfg["model"],same_total_resource_scope=True)
   try:
    record["initial_cgroup"]=_owner_parallel_cgroup(cfg["unit"]);record["initial_memory"]=_owner_parallel_memory(parent_cgroup)
    need(os.getppid()==parent_pid and record["initial_cgroup"]==parent_cgroup and dict(os.environ)==parent_env and list(sys.orig_argv)==parent_argv,"same original process environment and cgroup")
    need(Path(__file__).read_bytes()==source_raw,"whole model unchanged at worker start")
    value=work(*values);need(value is None,"whole original fixture has no new return")
    status=0
   except BaseException as e:
    err=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,"hia_stack",None))
   finally:
    try:
     restore=globals().pop("_ACTIVE_LEXICAL_RESTORE",None);need(restore is not None,"one inherited original lexical restore");restore();restored=True
    except BaseException as e:
     status=1;record["restoration_error"]=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
   try:
    for key,items in streams.items():need(enc(items[:prefix[key]])==baseline_streams[key],"unchanged parent output prefix "+key)
    need(enc(lexical["proof"]["comparisons"][:comparison_count])==base_comparisons,"unchanged original lexical comparisons")
    need(baseline_calls<=all_calls,"original prevalidation function names retained")
    record["final_cgroup"]=_owner_parallel_cgroup(cfg["unit"]);record["final_memory"]=_owner_parallel_memory(parent_cgroup)
    need(record["final_cgroup"]==parent_cgroup and dict(os.environ)==parent_env and list(sys.orig_argv)==parent_argv and Path(__file__).read_bytes()==source_raw,"unchanged worker envelope and source")
    result=dict(schema="r47.owner196.complete-fixture-result.v1",ordinal=ordinal,phase=phase,arguments=list(values),streams={k:v[prefix[k]:]for k,v in streams.items()},all_calls=sorted(all_calls),lexical_proof=lexical["proof"],lexical_statistics=lexical["statistics"](),comparison_delta=lexical["proof"]["comparisons"][comparison_count:],original_interpreter_restored=restored,error=err)
    if err is not None:
     last=globals().get("LAST_VM");state={}
     if last is not None:
      for key in("steps","reads","depth","stack","calls","request_reads","release_phase_splits"):state[key]=getattr(last,key,None)
      for key in("memory","output"):
       v=getattr(last,key,None)
       if isinstance(v,(bytes,bytearray)):
        data=bytes(v);state[key]=dict(**pin(data),encoding="zlib-base64",data=base64.b64encode(zlib.compress(data,6)).decode())
     result["failure_state"]=state
    decoded=enc(result);packed=zlib.compress(decoded,6);need(zlib.decompress(packed)==decoded,"entire worker result compression inverse")
    record["result"]=dict(file=_owner_parallel_write(where/"RESULT.json.zlib",packed),decoded=pin(decoded),encoding="zlib-json-utf8")
   except BaseException as e:
    status=1;record["recording_error"]=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
   record.update(exit_code=status,error=err,original_interpreter_restored=restored,elapsed_ns=time.monotonic_ns()-begin,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
   try:
    ap=_owner_parallel_write(where/"ACTUAL.json",enc(record));print("OWNER_FIXTURE_TERMINAL="+json.dumps(dict(ordinal=ordinal,phase=phase,exit_code=status,actual=ap),sort_keys=True),flush=True);sys.stderr.flush();os.fsync(1);os.fsync(2)
   except BaseException:traceback.print_exc();sys.stderr.flush();status=1
   os._exit(status)
  so.close();se.close();need(pid>0,"real child pid");active[pid]=dict(ordinal=ordinal,path=where,launch_ns=time.monotonic_ns())
 try:
  while next_job<len(jobs)or active:
   while next_job<len(jobs)and len(active)<4:
    start(next_job);next_job+=1;peak_workers=max(peak_workers,len(active))
   ready=[]
   for pid,entry in list(active.items()):
    got,code,usage=os.wait4(pid,os.WNOHANG)
    if got:
     need(got==pid,"wait exact own child")
     row=dict(pid=pid,ordinal=entry["ordinal"],status=code,exit_code=os.waitstatus_to_exitcode(code),user_cpu_seconds=usage.ru_utime,system_cpu_seconds=usage.ru_stime,maxrss_kib=usage.ru_maxrss,elapsed_since_launch_ns=time.monotonic_ns()-entry["launch_ns"])
     for key in("stdout","stderr"):
      p=entry["path"]/(key+".log");raw_stream=p.read_bytes();row[key]=dict(path=str(p),**pin(raw_stream))
     row["both_streams_EOF"]=True;waits[entry["ordinal"]]=row;del active[pid];ready.append(entry["ordinal"])
   if ready:print("OWNER_FIXTURE_WAIT="+json.dumps(dict(completed=sorted(waits),new=sorted(ready),active=len(active),elapsed_ns=time.monotonic_ns()-clock),sort_keys=True),flush=True)
   elif active:time.sleep(0.01)
 finally:
  cancelled=[]
  for pid,entry in list(active.items()):
   try:os.kill(pid,signal.SIGKILL)
   except ProcessLookupError:pass
   got,code,usage=os.wait4(pid,0);need(got==pid,"reap exact own cancelled child")
   cancelled.append(dict(pid=pid,ordinal=entry["ordinal"],status=code,exit_code=os.waitstatus_to_exitcode(code),cancelled_due_to_parent_failure=True,user_cpu_seconds=usage.ru_utime,system_cpu_seconds=usage.ru_stime,maxrss_kib=usage.ru_maxrss))
  if cancelled:_owner_parallel_write(root/"CANCELLED.json",enc(cancelled))
 wait_pin=_owner_parallel_write(root/"WAIT4.json",enc(dict(schema="r47.owner196.all42-wait4.v1",waits=[waits[k]for k in sorted(waits)],max_simultaneous_workers=peak_workers,elapsed_ns=time.monotonic_ns()-clock,memory=_owner_parallel_memory(parent_cgroup))))
 need(len(waits)==42 and set(waits)==set(range(42))and peak_workers<=4,"all42 completed exactly once")
 receipts=[];errors=[];initial_lengths={k:len(v)for k,v in streams.items()};expected_lengths=dict(initial_lengths);names=set(all_calls)
 for ordinal,(phase,values,work)in enumerate(jobs):
  where=root/("%03d"%ordinal);w=waits[ordinal];ap=where/"ACTUAL.json"
  need(ap.is_file(),"worker complete actual record "+str(ordinal));ab=ap.read_bytes();a=json.loads(ab)
  need(a["ordinal"]==ordinal and a["phase"]==phase and a["arguments"]==list(values)and a["pid"]==w["pid"]and a["ppid"]==parent_pid and a["launch"]==launch_pin,"complete ordered worker identity")
  need(a["initial_cgroup"]==a["final_cgroup"]==parent_cgroup and a["model"]==cfg["model"]and a["original_interpreter_restored"]is True,"all original worker namespaces restored")
  packed=_owner_parallel_read(a["result"]["file"]);dz=zlib.decompressobj();decoded=dz.decompress(packed)+dz.flush()
  need(dz.eof and not dz.unused_data and not dz.unconsumed_tail and pin(decoded)==a["result"]["decoded"],"whole worker result decoded identity")
  r=json.loads(decoded);need(r["ordinal"]==ordinal and r["phase"]==phase and r["arguments"]==list(values)and set(r["streams"])==set(streams),"whole42 result membership")
  need(r["lexical_proof"]["before"]==lexical["proof"]["before"]and r["lexical_proof"]["after"]==lexical["proof"]["after"]and r["lexical_proof"]["exact_edits"]==lexical["proof"]["exact_edits"],"same whole interpreter and lexical projection")
  need(r["lexical_proof"]["restoration"]["status"]=="PASS_ORIGINAL_INTERPRETER_RESTORED"and r["lexical_proof"]["reached_line_classification"]["complete_original_reparse"]is True,"complete per-worker original lexer proof")
  need(r["lexical_proof"]["comparisons"][:comparison_count]==json.loads(base_comparisons)and r["comparison_delta"]==r["lexical_proof"]["comparisons"][comparison_count:],"exact complete comparison prefix/delta")
  for key,rows in r["streams"].items():
   need(type(rows)is list,"ordered original output list");streams[key].extend(rows);expected_lengths[key]+=len(rows)
  all_calls.update(r["all_calls"]);names.update(r["all_calls"]);lexical["proof"]["comparisons"].extend(r["comparison_delta"])
  receipts.append(dict(ordinal=ordinal,phase=phase,arguments=list(values),actual=dict(path=str(ap),**pin(ab)),result=a["result"],wait4=w,stream_lengths={k:len(v)for k,v in r["streams"].items()},lexical_statistics=r["lexical_statistics"]))
  if w["exit_code"]!=0 or a["exit_code"]!=0 or r["error"]is not None:errors.append(dict(ordinal=ordinal,phase=phase,error=r["error"],recording_error=a.get("recording_error"),wait4_exit=w["exit_code"]))
 need(all(len(streams[k])==expected_lengths[k]for k in streams)and all_calls==names,"complete stable ordered concatenation and function union")
 proof=dict(schema="r47.owner196.original42-parallel-execution.v1",launch=launch_pin,wait4=wait_pin,receipts=receipts,final_memory=_owner_parallel_memory(parent_cgroup),max_workers=4,max_simultaneous_workers=peak_workers,completed=len(receipts),initial_stream_lengths=initial_lengths,final_stream_lengths=expected_lengths,original_all196_retained=True,all42_tasks_and_all_predicates_retained=True,each_fixture_body_and_internal_state_order_unchanged=True,stable_original_result_order=True,primitive_whitelist_unchanged=True,all_hia_and_model_result_cache_forbidden=True,lexical_statistics_scope="The original top-level lexical statistics describe the parent prevalidation only. Complete per-worker statistics and original restoration/reparse proofs remain in all42 exact result records.",errors=errors)
 lexical["proof"]["parallel_execution"]=proof;globals()["PARALLEL_EXECUTION"]=proof
 need(not errors,"original whole fixture failed; complete ordered original errors retained "+repr(errors))
 need(_owner_parallel_cgroup(cfg["unit"])==parent_cgroup and Path(__file__).read_bytes()==source_raw,"same total resource envelope and model at completion")
 return proof
