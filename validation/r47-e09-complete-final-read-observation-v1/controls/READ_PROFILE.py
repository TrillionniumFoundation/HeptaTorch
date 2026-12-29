"""Observe the unchanged SOURCE V2 final-read block, sequentially and with four bounded pending reads. No models or SOURCE admission."""
import ast,concurrent.futures,hashlib,json,os,resource,signal,sys,textwrap,time,traceback,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
def alarm(signum,frame):raise TimeoutError("original sixty-second observation alarm")
signal.signal(signal.SIGALRM,alarm);signal.alarm(60)
ROOT=Path("/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1")
OUT=ROOT/"terminal-read-profile-v1"
SOURCE={"bytes":35889,"sha256":"42bd82e406886f04d9036ea0104327eee931cdd8b6beb3931c6d58e2cd276988"}
TAIL={"bytes":2662,"sha256":"2dc132dcaa820add2b962097047119646443e5e220797413531fc5c7c6e2f26e"}
RECEIPT={"bytes":3888,"sha256":"f040133b5a843e7a2d1ff3728f8cdfc9d709fde96b54130bd1476236d37ef12e"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(n,v):
 b=v if type(v)is bytes else enc(v);p=OUT/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"observation output readback")
 return dict(path=str(p),**pin(b))
OUT.mkdir(exist_ok=False)
start=time.monotonic_ns();cpu=time.process_time_ns();phases=[]
def mark(n):
 r=dict(name=n,wall_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu)
 phases.append(r);print(json.dumps(r,sort_keys=True),flush=True)
R=dict(schema="r47.e09.original-final-read-profile.v1",status="STARTING",source=SOURCE,original_tail=TAIL,limits=dict(cpu_seconds=30,address_space_bytes=2147483648,alarm_seconds=60),SOURCE_reexecuted=False,HIA_executed=False,native_executed=False,source_qualification=None,comparison_scope="The complete original final-read statements execute twice; expected bytes are independently reloaded with their frozen pins. This does not execute or replace any SOURCE gate.")
jobs=[];sequential=[];parallel=[]
try:
 source_path=ROOT/"controls-v2/SOURCE.py";raw=source_path.read_bytes();need(pin(raw)==SOURCE,"entire current SOURCE pin")
 S=types.ModuleType("_frozen_source_tail_observer");S.__file__=str(source_path)
 exec(compile(raw,str(source_path),"exec"),S.__dict__)
 original_read=S.read
 a=raw.index(b'  phase="final complete input/output readback"')
 b=raw.index(b'  index_pin=put(out/"STATIC_SOURCE_INDEX.json"',a)
 tail=raw[a:b];need(pin(tail)==TAIL,"complete original final-read statement range")
 block=textwrap.dedent(tail.decode());tail_ast=ast.parse(block)
 code=compile(block,str(source_path)+":original-final-read-block","exec")
 need(sum(isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="read"for n in ast.walk(tail_ast))==24,"all original syntactic read sites")
 need(sum(isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="need"for n in ast.walk(tail_ast))==16,"all original syntactic comparison sites")
 ns=S.__dict__.copy()
 receipt_path=ROOT/"actual-v2/receipts/complex-real-export-copy-format-source-precision-v2/RECEIPT.json"
 receipt=S.parse(original_read(receipt_path,RECEIPT));argv=receipt["command"]
 need(argv[:5]==["/usr/bin/python3","-I","-S","-B",str(source_path)],"actual complete source command")
 args=dict(zip(argv[5::2],argv[6::2]));need(set(args)=={"--package","--base-assembly","--base-index","--physical-parent-assembly","--physical-parent-index","--output"},"original six input locations")
 q=types.SimpleNamespace(base_index=Path(args["--base-index"]),physical_parent_index=Path(args["--physical-parent-index"]))
 here=source_path.parent;package=Path(args["--package"]);out=Path(args["--output"])
 root_dir=here/"root_component";core_root=here/"semantic_core";query_root=here/"query_core"
 def fixed(name,p):
  v=original_read(here/name,p);return v
 root_program=fixed("ROOT_INTEGRATION.py",S.ROOT_INTEGRATION);root_input_raw=fixed("ROOT_INPUTS.json",S.ROOT_INPUTS);root_input=S.parse(root_input_raw)
 root_fixed={n:original_read(root_dir/S.relative(n),r)for n,r in root_input["files"].items()};need(len(root_fixed)==12,"all12 root controls")
 core_program=fixed("FULL_SEMANTIC_CORE.py",S.FULL_CORE);core_input_raw=fixed("FULL_SEMANTIC_INPUTS.json",S.FULL_INPUTS);core_contract_raw=fixed("FULL_SEMANTIC_CONTRACT.json",S.FULL_CONTRACT);core_task_program=fixed("CORE_GROUP_TASK.py",S.CORE_TASK)
 core_config=S.parse(core_input_raw);core_fixed={n:original_read(core_root/S.relative(n),r)for n,r in core_config["files"].items()};need(len(core_fixed)==35,"all35 original Core inputs")
 query_program=fixed("FP8_QUERY_INTEGRATION.py",S.QUERY_INTEGRATION);query_gate_program=fixed("QUERY_PHYSICAL_GATE.py",S.QUERY_PHYSICAL_GATE);query_task_program=fixed("QUERY_GROUP_TASK.py",S.QUERY_TASK);query_input_raw=fixed("QUERY_FIXED_INPUTS.json",S.QUERY_FIXED_INPUTS)
 query_input=S.parse(query_input_raw);query_fixed={n:original_read(query_root/S.relative(n),r)for n,r in query_input["files"].items()};need(len(query_fixed)==163,"all163 original query inputs")
 physical_parent_raw=original_read(q.physical_parent_index.absolute(),S.PHYSICAL_PARENT)
 ix=original_read(q.base_index.absolute(),S.PARENT)
 seen={}
 for base,index in [(Path(args["--base-assembly"]),S.parse(ix)),(Path(args["--physical-parent-assembly"]),S.parse(physical_parent_raw))]:
  for g,d,count in S.GROUPS:
   need(len(index[g])==count,"original parent full membership")
   for n,r in index[g].items():
    path=base/d/S.relative(n);original_read(path,r);seen[str(path)]=S.ident(r)
 need(len(seen)==220,"all220 original parent paths")
 model_code=fixed("MODEL_BINDING_CHECK.py",S.MODEL_CHECK);model_input_raw=fixed("MODEL_SOURCE_INPUTS.json",S.MODEL_INPUTS);model_inputs=S.parse(model_input_raw)
 fixed_model_index=original_read(here/"MODELED_PHYSICAL_INDEX.original.json",model_inputs["physical_index"])
 need(fixed_model_index==original_read(model_inputs["physical_index"]["path"],model_inputs["physical_index"]),"both original modeled index locations")
 obligation_raw=fixed("SEMANTIC_OBLIGATIONS.json",S.OBLIGATIONS);obligation=S.parse(obligation_raw)
 historical={name:original_read(here/S.relative(r["file"]),r)for name,r in obligation["historical_source_evidence"].items()};need(set(historical)=={"ef9b","getter32"},"two original historical source files")
 lkraw=original_read(package/"LOCK.json");lk=S.parse(lkraw);mr=original_read(package/"MANIFEST.json",lk["manifest"]);manifest=S.parse(mr)
 blobs={n:original_read(package/S.relative(n),r)for n,r in manifest["files"].items()};blobs["LOCK.json"]=lkraw;blobs["MANIFEST.json"]=mr;need(len(blobs)==28,"all28 component controls")
 target=S.parse(root_fixed["E09_DIAGNOSTIC_SOURCE_INDEX.original.json"])
 after_rows={};root_joint={"after":{}}
 for g,d,count in S.GROUPS:
  need(len(target[g])==count,"all110 target membership");after_rows[g]={};root_joint["after"][g]={}
  for n,r in target[g].items():
   path=out/"candidate"/d/S.relative(n);value=original_read(path,r)
   root_joint["after"][g][n]=value;after_rows[g][n]=dict(path=str(path),**S.ident(r))
 for name in ("q","here","package","root_dir","core_root","query_root","root_program","root_input_raw","root_input","root_fixed","core_program","core_input_raw","core_contract_raw","core_task_program","core_config","core_fixed","query_program","query_gate_program","query_task_program","query_input_raw","query_input","query_fixed","physical_parent_raw","ix","seen","model_code","model_input_raw","model_inputs","fixed_model_index","obligation_raw","obligation","historical","blobs","after_rows","root_joint"):
  ns[name]=locals()[name]
 mark("all_original_expected_values_loaded_from_frozen_pins")
 def call_key(args):
  need(len(args)in(1,2),"original read arity")
  return dict(path=str(Path(args[0])),arity=len(args),expected=None if len(args)==1 else S.ident(args[1]))
 def observed(*args):
  t=time.monotonic_ns();c=time.thread_time_ns();value=original_read(*args);row=dict(index=len(jobs),call=call_key(args),result=pin(value),wall_ns=time.monotonic_ns()-t,thread_cpu_ns=time.thread_time_ns()-c)
  jobs.append(tuple(args));sequential.append(row);return value
 ns["read"]=observed;t=time.monotonic_ns();c=time.process_time_ns()
 exec(code,ns)
 seq_time=dict(wall_ns=time.monotonic_ns()-t,cpu_ns=time.process_time_ns()-c)
 need(len(jobs)==587,"all587 complete original logical reads, including repeated roles")
 mark("complete_original_sequential_read_block")
 # At most four reads/results are pending. The original parent consumes results in original call order.
 cursor=0;pending={}
 def worker(i):
  args=jobs[i];t=time.monotonic_ns();c=time.thread_time_ns();value=original_read(*args)
  return value,dict(index=i,call=call_key(args),result=pin(value),wall_ns=time.monotonic_ns()-t,thread_cpu_ns=time.thread_time_ns()-c)
 t=time.monotonic_ns();c=time.process_time_ns()
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
  for i in range(min(4,len(jobs))):pending[i]=pool.submit(worker,i)
  def planned(*args):
   global cursor
   i=cursor;need(i<len(jobs)and call_key(args)==call_key(jobs[i]),"same original logical read order, arity and entire pin")
   value,row=pending.pop(i).result();parallel.append(row);cursor+=1
   if i+4<len(jobs):pending[i+4]=pool.submit(worker,i+4)
   return value
  ns["read"]=planned
  try:exec(code,ns)
  finally:ns["read"]=original_read
  need(cursor==len(jobs)and not pending,"all original logical results collected")
 par_time=dict(wall_ns=time.monotonic_ns()-t,cpu_ns=time.process_time_ns()-c)
 need([{k:v for k,v in x.items()if k not in("wall_ns","thread_cpu_ns")}for x in sequential]==[{k:v for k,v in x.items()if k not in("wall_ns","thread_cpu_ns")}for x in parallel],"all587 exact calls/results in original order")
 need(original_read(source_path,SOURCE)==raw and pin(raw[a:b])==TAIL,"entire original SOURCE/tail unchanged")
 R.update(status="PASS_COMPLETE_ORIGINAL_TAIL_SEQUENTIAL_AND_FOUR_PENDING_READS",logical_reads=len(jobs),total_read_bytes=sum(x["result"]["bytes"]for x in sequential),sequential=seq_time,four_threads=par_time,speedup_wall=seq_time["wall_ns"]/par_time["wall_ns"],all_call_arities_order_pins_comparisons_equal=True,original_whole_tail_ast_unchanged=True,repeat_order="sequential_then_four_threads",cache_order_limit="The second run follows the first on the same frozen files; this observation does not establish cold-cache speed or SOURCE qualification.",expected_reload_is_not_original_inprocess_model_state=True)
 mark("complete_four_thread_read_block_and_original_comparisons")
 proof=put("COMPLETE_READ_RECORDS.json",dict(original_tail_utf8=tail.decode(),source=SOURCE,original_tail=TAIL,original_read_method_ast=ast.dump(ast.parse(raw).body[[getattr(n,"name",None)for n in ast.parse(raw).body].index("read")],include_attributes=False),logical_population=dict(root12=12,core35=35,query163=163,parent220=220,target110=110,component28=28),sequential=sequential,parallel=parallel))
 R["proof"]=proof
except BaseException as e:
 R.update(status="FAIL_ORIGINAL_FINAL_READ_OBSERVATION",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),completed_sequential=len(sequential),completed_parallel=len(parallel))
finally:
 R.update(phases=phases,elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 rp=put("REPORT.json",R);print(json.dumps(dict(status=R["status"],report=rp),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
