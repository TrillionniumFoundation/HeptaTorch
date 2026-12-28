"""Bounded four-process execution of the complete original 24 cast/autograd batches.
The original serial result is preserved. This is a separately identified parallel
controller, not an execution of the original serial program.
"""
import ast,copy,hashlib,io,json,os,resource,signal,stat,sys,time,traceback
from pathlib import Path
WORKER={"bytes":29175,"sha256":"f5cdbcf4ecde73794819f3201b6b8128cfa572976faac07c5553c8350f37bb7f"}
LAYOUT={"bytes":116283,"sha256":"46090f6e26288791d9d27af04057da9dac829fb4c5798f9581b19b823df43b2e"}
CONTRACT={"schema":"r47.original3043.bounded-parallel-contract.v1","population":3043,"batch_size":128,"tasks":24,"maximum_live_task_processes":4,"native_children_per_task":2,"native_children_total":48,"timeout_seconds":1200,"memory_max_bytes":4294967296,"capture_timeout_seconds":30,"replay_timeout_seconds":10,"original_serial_qualification_transferred":False,"no_native_parent":True,"original_child_audit_unchanged":True,"numerical_mismatch_continues_population":True}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def identity(s):return tuple(getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"))
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute regular input")
 with p.open("rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular singly linked input")
  before=identity(s);b=f.read();need(before==identity(os.fstat(f.fileno()))==identity(p.stat()),"stable complete input")
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole input identity "+str(p));return b
def put(p,o):
 p=Path(p);b=o if isinstance(o,bytes)else enc(o);p.parent.mkdir(parents=True,exist_ok=True)
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute regular output")
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete durable output");return dict(path=str(p),**pin(b))
def validate_layout(layout,original):
 need(pin(original)==WORKER and layout["original_worker"]["bytes"]==WORKER["bytes"]and layout["original_worker"]["sha256"]==WORKER["sha256"],"fixed complete original controller")
 need(layout["whole_original_worker_utf8"].encode()==original,"whole original worker in layout")
 parts=layout["complete_contiguous_partition"];need(len(parts)==11,"all eleven complete partitions")
 at=0;spans={}
 for row in parts:
  b=row["whole_utf8"].encode();need(row["start"]==at and row["end"]==at+len(b)and original[at:row["end"]]==b and pin(b)=={k:row[k]for k in("bytes","sha256")},"contiguous original span "+row["name"])
  need(row["name"]not in spans,"unique span");spans[row["name"]]=row["whole_utf8"];at=row["end"]
 need(at==len(original),"complete original coverage")
 for name,r in layout["extracted_body_relations"].items():
  before=spans[r["original_slice"]];body=r["whole_body_utf8"];need(pin(body.encode())==r["pin"],"body pin "+name)
  header=r.get("remove_header","");need(before.startswith(header),"body header "+name)
  expected="".join(line[r["remove_spaces"]:]if line.strip()else line for line in before[len(header):].splitlines(keepends=True))
  need(expected==body and header+"".join(" "*r["remove_spaces"]+line if line.strip()else line for line in body.splitlines(keepends=True))==before,"whole indentation forward and inverse "+name)
  compile(body,"<exact-original-"+name+">","exec")
 tasks=layout["tasks"];need(len(tasks)==24 and layout["maximum_live_task_processes"]==4,"fixed 24 tasks and four processes")
 for i,t in enumerate(tasks):
  start=i*128;end=min(start+128,3043)
  need(t["ordinal"]==i and t["start"]==start and t["end"]==end and t["case_ids"]==list(range(start,end))and t["native_capture_then_replay"]==2,"exact original contiguous task "+str(i))
 need([j for t in tasks for j in t["case_ids"]]==list(range(3043)),"complete ordered 3043 partition")
 need(spans["original_audit_install"]=="sys.addaudithook(audit);","whole unchanged child audit installation")
 need(len([n for n in ast.parse(original).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))])==13,"all original13 definitions")
 return spans
def cgroup_snapshot():
 rows=Path("/proc/self/cgroup").read_text().splitlines();paths=[s[3:]for s in rows if s.startswith("0::")];need(len(paths)==1,"one unified cgroup")
 root=Path("/sys/fs/cgroup")/paths[0].lstrip("/");result={"path":paths[0]}
 for n in("memory.max","memory.current","memory.peak","cpu.stat","pids.current"):
  p=root/n
  if p.is_file():result[n]=p.read_text()
 return result
class ProcessPolicy:
 def __init__(self,native):
  self.parent=os.getpid();self.native=native;self.ticket=None;self.used=[];self.children=[]
 def audit(self,event,args):
  if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("external numerical fallback is forbidden")
  if event=="os.fork":
   need(os.getpid()==self.parent and self.ticket is not None and self.ticket not in self.used and len(self.used)<24,"only a declared parent task fork")
   self.used.append(self.ticket)
  if event=="subprocess.Popen":
   need(os.getpid()!=self.parent and self.native is not None,"no parent or undeclared subprocess")
   need(args[0]==self.native["path"]and list(args[1])==[self.native["path"]]and args[2]is None and args[3]=={"PATH":""},"exact task-native process")
  if event in("os.system","os.forkpty","os.posix_spawn","os.posix_spawnp")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("no extra process or network")
def run_pool(tasks,worker,policy,root):
 active={};finished={};records=[];next_task=0;failure=None;max_live=0
 def collect(pid,status,usage):
  row=active.pop(pid);row.update(wait_status=status,exit_code=os.waitstatus_to_exitcode(status),ended_ns=time.monotonic_ns(),usage={k:getattr(usage,k)for k in("ru_utime","ru_stime","ru_maxrss","ru_minflt","ru_majflt","ru_nvcsw","ru_nivcsw")})
  records.append(row);finished[row["ordinal"]]=row
  return row
 try:
  while active or next_task<len(tasks):
   while failure is None and next_task<len(tasks)and len(active)<4:
    task=tasks[next_task];taskroot=root/("%04d"%task["ordinal"]);taskroot.mkdir(parents=True,exist_ok=False)
    sys.stdout.flush();sys.stderr.flush();policy.ticket=task["ordinal"];began=time.monotonic_ns()
    try:pid=os.fork()
    finally:policy.ticket=None
    if pid==0:
     code=1
     try:
      for fd,name in((1,"stdout.log"),(2,"stderr.log")):
       out=os.open(taskroot/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.dup2(out,fd);os.close(out)
      def cancelled(signum,frame):raise RuntimeError("parallel task cancelled by its parent")
      signal.signal(signal.SIGTERM,cancelled)
      code=worker(task,taskroot)
     except BaseException as e:
      try:put(taskroot/"UNHANDLED_FAILURE.json",{"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
      except BaseException:pass
     finally:
      try:sys.stdout.flush();sys.stderr.flush();os.fsync(1);os.fsync(2)
      except BaseException:pass
     os._exit(code)
    need(pid>0,"actual fork child");active[pid]={"ordinal":task["ordinal"],"pid":pid,"parent_pid":os.getpid(),"started_ns":began,"root":str(taskroot)}
    next_task+=1;max_live=max(max_live,len(active))
   collected=False
   for pid in list(active):
    result=os.wait4(pid,os.WNOHANG)
    if result[0]:
     row=collect(*result);collected=True
     if row["exit_code"]!=0 and failure is None:failure={"ordinal":row["ordinal"],"exit_code":row["exit_code"],"reason":"unexpected task execution failure"}
   if failure is not None:break
   if active and not collected:time.sleep(0.02)
 except BaseException as e:
  failure={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
 finally:
  if active:
   for pid in list(active):
    try:os.kill(pid,signal.SIGTERM)
    except ProcessLookupError:pass
   deadline=time.monotonic()+10
   while active and time.monotonic()<deadline:
    for pid in list(active):
     r=os.wait4(pid,os.WNOHANG)
     if r[0]:collect(*r)
    if active:time.sleep(0.02)
   for pid in list(active):
    try:os.kill(pid,signal.SIGKILL)
    except ProcessLookupError:pass
   for pid in list(active):collect(*os.wait4(pid,0))
 return {"records":sorted(records,key=lambda r:r["ordinal"]),"dispatched":next_task,"maximum_live":max_live,"failure":failure,"all_direct_children_reaped":not active}

def execute_task(task,root,ns,layout,original_path,parent_cgroup):
 try:
  need(ns["session"]is None and ns["collector"]is None and not ns["held"]and not ns["children"]and not ns["batches"],"fork begins before any native state")
  need(len(list(Path("/proc/self/task").iterdir()))==1,"single-threaded task entry")
  need(cgroup_snapshot()["path"]==parent_cgroup["path"],"task stays in the original total cgroup")
  ns["O"]=root;ns["expected_native_sessions"]=1;ns["report"]["expected_native_sessions"]=1
  ns["report"]["parallel_task"]={"ordinal":task["ordinal"],"case_ids":task["case_ids"],"expected_cases":len(task["case_ids"]),"local_batch_index":0,"parent_pid":os.getppid(),"pid":os.getpid(),"original_complete_population":3043,"all_original_case_body_bytes_unchanged":True}
  put(root/"TASK_REQUEST.json",ns["report"]["parallel_task"])
  exec("sys.addaudithook(audit);",ns)
  body=compile(layout["extracted_body_relations"]["case_suite"]["whole_body_utf8"],original_path+"::<whole-original-case-suite>","exec")
  cleanup=compile(layout["extracted_body_relations"]["finally_cleanup"]["whole_body_utf8"],original_path+"::<whole-original-finally>","exec")
  before_filters=list(ns["warnings"].filters);complete=False
  try:
   for index in task["case_ids"]:
    ns["c"]=ns["plan"]["cases"][index];ns["want"]=ns["expected"][index]
    need(ns["c"]["id"]==ns["want"]["case_id"]==index,"original case/reference pairing")
    exec(body,ns)
    need(ns["L"].is_grad_enabled()is True and ns["L"].is_warn_always_enabled()is True,"original grad and warning mode restored without resetting")
    need(ns["warnings"].filters==before_filters,"original warning context restored")
   need(ns["session"]is None and ns["collector"]is None and len(ns["batches"])==1 and len(ns["children"])==2,"complete one native capture and fresh replay")
   need(ns["counts"]["observed"]==len(task["case_ids"])and [r["case_id"]for r in ns["observations"]]==task["case_ids"],"complete task observations")
   need(ns["batches"][0]["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY","complete original Owner and wire predicates")
   ns["report"]["status"]="COMPLETE_PARALLEL_BATCH_WITH_DIFFERENCES"if ns["counts"]["mismatched"]else"PASS_PARALLEL_ORIGINAL_BATCH"
   complete=True
  except BaseException as e:
   ns["report"].update(status="FAIL_PARALLEL_BATCH_EXECUTION",failure=ns["error"](e),traceback=traceback.format_exc())
  finally:exec(cleanup,ns)
  if ns["report"].get("cleanup_failure")is not None:complete=False
  need(not[n for n in sys.modules if n in("torch","numpy")or n.startswith(("torch.","numpy."))],"no external numerical modules")
  local_inputs=[ns["q"]["native"],ns["q"]["fixed_reference_controller"],ns["q"]["strict_comparer"],ns["q"]["common"],*ns["q"]["owner_dependencies"].values(),*ns["client14"].values()]
  for e in local_inputs:ns["read"](e)
  report=ns["report"];report["actual_children"]=ns["children"];report["task_terminal_rechecked_inputs"]=local_inputs
  for name,key in(("OBSERVATIONS.json","observations"),("DIFFERENCES.json","differences"),("EVIDENCE.json","evidence"),("AUTOGRAD_OWNER_CHECKPOINTS.json","checkpoints")):
   report["autograd_owner_checkpoints"if key=="checkpoints"else key]=put(root/name,ns[key])
  report["task_cgroup"]=cgroup_snapshot();report["complete_original_watched_terminal_recheck_required_in_parent"]=True
  report["artifacts"]={str(p.relative_to(root)):dict(path=str(p),**pin(p.read_bytes()))for p in sorted(root.rglob("*"))if p.is_file()and p.name not in("REPORT.json","stdout.log","stderr.log")}
  rp=put(root/"REPORT.json",report)
  print(json.dumps({"stage":"parallel_task_finished","ordinal":task["ordinal"],"status":report["status"],"report":rp},sort_keys=True),flush=True)
  return 0 if complete else 1
 except BaseException as e:
  put(root/"TASK_BINDING_FAILURE.json",{"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()});return 1

def bind_original(inner_raw,original,spans,path):
 ns={"__name__":"_r47_bound_original3043","__file__":path}
 previous=sys.stdin;stream=io.TextIOWrapper(io.BytesIO(inner_raw),encoding="utf-8")
 try:
  sys.stdin=stream;exec(compile(spans["original_full_prefix"],path,"exec"),ns)
 finally:sys.stdin=previous;stream.close()
 exec(compile(spans["setup_before_original_audit"],path+"::<original-audit-definition>","exec"),ns)
 exec(compile(spans["setup_after_original_audit"],path+"::<original-setup-and-functions>","exec"),ns)
 need(ns["session"]is None and ns["collector"]is None and not ns["held"]and not ns["children"]and not ns["batches"],"all original binding completed without native state")
 need(ns["expected_native_sessions"]==24 and ns["batch_size"]==128,"original complete batch count")
 need(ns["L"].is_grad_enabled()is True and ns["L"].is_warn_always_enabled()is True,"unchanged original initial modes")
 need(len(list(Path("/proc/self/task").iterdir()))==1,"no active thread before any fork")
 return ns
def merge_complete(ns,pool,layout,root):
 need(pool["failure"]is None and pool["dispatched"]==24 and len(pool["records"])==24 and pool["maximum_live"]<=4 and pool["all_direct_children_reaped"],"all24 tasks terminated inside the four-process bound")
 counts=ns["counts"];mappings=[];raw_reports=[]
 for t,p in zip(layout["tasks"],pool["records"]):
  need(t["ordinal"]==p["ordinal"]and p["exit_code"]==0,"complete actual process in original order")
  tr=Path(p["root"]);report_raw=(tr/"REPORT.json").read_bytes();r=json.loads(report_raw);rp=dict(path=str(tr/"REPORT.json"),**pin(report_raw))
  need(r["status"]in("PASS_PARALLEL_ORIGINAL_BATCH","COMPLETE_PARALLEL_BATCH_WITH_DIFFERENCES"),"complete execution even on a numerical mismatch")
  need(r["parallel_task"]["case_ids"]==t["case_ids"]and r["parallel_task"]["pid"]==p["pid"],"exact task/process provenance")
  for e in r["artifacts"].values():read(e)
  arrays={key:json.loads(read(r[key]))for key in("observations","differences","evidence","autograd_owner_checkpoints")}
  got=arrays["observations"];evidence=arrays["evidence"];ds=arrays["differences"]
  need([o["case_id"]for o in got]==t["case_ids"]and [o["case_id"]for o in evidence]==t["case_ids"],"entire ordered observations and evidence")
  need(all(o["case_id"]in t["case_ids"]for o in arrays["autograd_owner_checkpoints"]),"every original checkpoint belongs to its task")
  exact=[];derived={"observed":0,"matched":0,"mismatched":0,"fields":0,"values":0,"errors":0}
  for i,o in zip(t["case_ids"],got):
   want=ns["expected"][i];d=ns["diff"](want,o)
   if d:exact.append({"case":ns["plan"]["cases"][i],"fields":d,"expected":want,"actual":o})
   derived["observed"]+=1;derived["matched"if not d else"mismatched"]+=1;derived["fields"]+=len(d);derived["values"if o["kind"]=="value"else"errors"]+=1
  need(enc(exact)==enc(ds)and all(r["counts"][k]==v for k,v in derived.items()),"unchanged strict comparer independently verifies merged task")
  need(len(r["batches"])==1 and len(r["actual_children"])==2,"one full capture and replay in task")
  original_batch=r["batches"][0];need(original_batch["index"]==0 and original_batch["first_child"]==0,"unmodified local batch indexes")
  batch=copy.deepcopy(original_batch);batch["index"]=t["ordinal"];batch["first_child"]=2*t["ordinal"]
  mappings.append({"task":t["ordinal"],"raw_task_report":rp,"local_index":0,"aggregate_index":t["ordinal"],"local_first_child":0,"aggregate_first_child":2*t["ordinal"],"only_two_derived_integer_fields_rebased":True})
  ns["batches"].append(batch);ns["children"].extend(r["actual_children"]);ns["observations"].extend(got);ns["differences"].extend(ds);ns["evidence"].extend(evidence);ns["checkpoints"].extend(arrays["autograd_owner_checkpoints"])
  for k,v in derived.items():counts[k]+=v
  raw_reports.append(rp)
 need([o["case_id"]for o in ns["observations"]]==list(range(3043)),"complete ordered global population")
 exec(compile(layout["extracted_body_relations"]["completed_population_assertions"]["whole_body_utf8"],"<whole-original-completed-population-predicates>","exec"),ns)
 original_status=ns["report"]["status"]
 ns["report"]["original_aggregate_predicate_status"]=original_status
 ns["report"]["status"]="PASS_PARALLEL_NATIVE_CAST_AUTOGRAD_3043"if original_status=="PASS_NATIVE_CAST_AUTOGRAD_3043"else"FAIL_PARALLEL_NATIVE_CAST_AUTOGRAD_DIFFERENCES"
 ns["report"]["parallel_aggregation"]={"original_serial_gate_qualification":None,"original_serial_timeout_preserved":True,"raw_task_reports":raw_reports,"derived_index_mappings":mappings,"numerical_or_diagnostic_normalization":False,"source_or_cold_qualification_transferred":False}
 return original_status=="PASS_NATIVE_CAST_AUTOGRAD_3043"

def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"Python -I -S -B")
 outer_raw=sys.stdin.buffer.read();Q=json.loads(outer_raw)
 need(Q["schema"]=="r47.original3043.parallel-parent-request.v1"and Q["mode"]in("prepare","execute"),"explicit separately recorded parallel request")
 need(Q["contract"]==CONTRACT,"fixed original population and total resource contract")
 need(read(Q["driver"])==Path(__file__).read_bytes(),"complete actual parent entry")
 original=read(Q["original_worker"]);layout_raw=read(Q["layout"])
 need(pin(layout_raw)==LAYOUT,"complete frozen static layout")
 layout=json.loads(layout_raw);spans=validate_layout(layout,original);inner_raw=read(Q["inner_request"]);inner=json.loads(inner_raw)
 need(inner["worker"]==Q["original_worker"],"inner verifier is the real unchanged original file")
 policy=ProcessPolicy(inner["native"]);sys.addaudithook(policy.audit)
 initial=cgroup_snapshot();start=time.monotonic();ns=None;passed=False;pool=None
 if Q["mode"]=="execute":
  need(initial.get("memory.max","").strip()=="4294967296"and Q["unit"]in initial["path"],"observed single original4GiB unit")
 try:
  ns=bind_original(inner_raw,original,spans,Q["original_worker"]["path"]);root=ns["O"]
  put(root/"PARALLEL_PARENT_REQUEST.raw.json",outer_raw)
  admission={"schema":"r47.original3043.parallel-admission.v1","actual_driver":Q["driver"],"original_verifier":Q["original_worker"],"layout":Q["layout"],"contract":CONTRACT,"mode":Q["mode"],"original_full_prefix_and13_definitions_preserved":True,"original_case_body_whole_indentation_inverse":True,"original_parent_source_reference_and_cold_checks_executed":True,"original_serial_gate_qualification":None,"original_serial_timeout_preserved":True,"new_parallel_qualification":None,"initial_cgroup":initial,"native_executed":False}
  put(root/"PARALLEL_ADMISSION.json",admission)
  if Q["mode"]=="prepare":
   for e in list(ns["watched"].values()):ns["read"](e)
   for e in(Q["driver"],Q["original_worker"],Q["layout"],Q["inner_request"]):read(e)
   need(not policy.used and not ns["children"],"preparation launches neither tasks nor native")
   result={**admission,"status":"PASS_COMPLETE_ORIGINAL_PREFIX_AND_PARALLEL_LAYOUT_ONLY","elapsed_seconds":time.monotonic()-start,"full_SOURCE_admission":False,"native_qualification":None,"all_inputs_unchanged":True,"watched_inputs":ns["watched"]}
   rp=put(root/"PREPARATION_REPORT.json",result);print(json.dumps({"status":result["status"],"report":rp},sort_keys=True),flush=True);return 0
  tasks_root=root/"parallel-tasks";tasks_root.mkdir()
  print(json.dumps({"stage":"complete_original_prefix_bound","tasks":24,"population":3043,"maximum_live":4},sort_keys=True),flush=True)
  pool=run_pool(layout["tasks"],lambda task,tr:execute_task(task,tr,ns,layout,Q["original_worker"]["path"],initial),policy,tasks_root)
  pp=put(root/"COMPLETE_PROCESS_POOL.json",pool)
  passed=merge_complete(ns,pool,layout,root)
  ns["report"]["parallel_execution"]={"pool":pp,"actual_driver":Q["driver"],"contract":CONTRACT,"elapsed_seconds":time.monotonic()-start,"initial_cgroup":initial,"final_cgroup":cgroup_snapshot(),"native_children":len(ns["children"]),"task_processes":len(policy.used),"full_source_admission":False,"full_PyTorch_qualification":False,"single_thread_speedup_claimed":False,"original_serial_timeout_preserved":True}
 except BaseException as e:
  if ns is None:
   failure_root=Path(Q["failure_output"]);failure_root.mkdir(parents=True,exist_ok=False)
   put(failure_root/"PARENT_FAILURE.json",{"status":"FAIL_PARALLEL_PREFIX_OR_LAYOUT","type":type(e).__name__,"error":str(e),"traceback":traceback.format_exc(),"native_executed":False,"original_serial_gate_qualification":None})
   raise
  ns["report"].update(status="FAIL_PARALLEL_NATIVE_CAST_AUTOGRAD_EXECUTION",failure={"type":type(e).__name__,"message":str(e)},traceback=traceback.format_exc(),parallel_process_pool=pool,partial_task_artifacts_preserved=True,original_serial_gate_qualification=None)
  if Q["mode"]=="prepare":put(ns["O"]/"PREPARATION_FAILURE.json",{"status":"FAIL_PARALLEL_PREFIX_PREPARATION","error":str(e),"traceback":traceback.format_exc(),"native_executed":False})
 finally:
  if ns is not None and Q["mode"]=="execute":
   try:
    ns["report"]["all_task_reports"]={p.relative_to(ns["O"]).as_posix():dict(path=str(p),**pin(p.read_bytes()))for p in sorted((ns["O"]/"parallel-tasks").rglob("REPORT.json"))if p.is_file()}
    for e in(Q["driver"],Q["original_worker"],Q["layout"],Q["inner_request"]):read(e)
    exec(compile(spans["original_final_reporting"],Q["original_worker"]["path"]+"::<whole-original-final-reporting>","exec"),ns)
   except BaseException as e:
    put(ns["O"]/"PARENT_FINALIZATION_FAILURE.json",{"type":type(e).__name__,"error":str(e),"traceback":traceback.format_exc()});passed=False
 return 0 if passed else 1
if __name__=="__main__":raise SystemExit(main())
