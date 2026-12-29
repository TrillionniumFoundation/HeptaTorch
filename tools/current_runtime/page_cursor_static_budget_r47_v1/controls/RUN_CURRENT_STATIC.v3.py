"""Actual complete current static construction and physical64 diagnostic, original60CPU/90wall/2GiB."""
import ast,copy,hashlib,json,resource,signal,sys,time,traceback,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
q=json.loads(sys.stdin.buffer.read());sb=Path(q["original_source"]["path"]).read_bytes()
need(pin(sb)==ident(q["original_source"]),"entire original I/O controller")
S=types.ModuleType("_original_complete_source_io");S.__file__=q["original_source"]["path"];exec(compile(sb,S.__file__,"exec"),S.__dict__)
cb=S.read(q["controller"]["path"],q["controller"]);need(cb==S.read(__file__),"actual frozen static diagnostic")
qr=S.read(q["request"]["path"],q["request"]);Q=S.parse(qr);hb=S.read(Q["helper"]["path"],Q["helper"])
ast.parse(hb);H=types.ModuleType("_actual_complete_current_static");H.__file__=Q["helper"]["path"];exec(compile(hb,H.__file__,"exec"),H.__dict__)
out=Path(q["output"]);need(out.is_absolute()and not out.exists(),"new diagnostic output");out.mkdir(parents=True)
start=time.monotonic_ns();cpu=time.process_time_ns();events=[];stages=[]
cgtext=Path("/proc/self/cgroup").read_text();cgrows=[r[3:]for r in cgtext.splitlines()if r.startswith("0::")]
need(len(cgrows)==1,"one diagnostic cgroup");cg=Path("/sys/fs/cgroup")/cgrows[0].lstrip("/")
def progress(name):
 r=dict(name=name,elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
  memory={n:(cg/n).read_text()for n in("memory.current","memory.peak","memory.events","memory.max","cpu.stat")})
 stages.append(r);print(json.dumps(dict(static_profile=r),sort_keys=True),flush=True);return r
def profiled(name,original):
 def call(*args,**kwargs):
  progress(name+":start")
  try:return original(*args,**kwargs)
  finally:progress(name+":finish")
 return call
profiled_names=("construct_legacy","load_endpoint","fixed_files","inverse_page_cursor","prepare_physical_binding","run_physical_gate","verify_semantic_construction")
for name in profiled_names:setattr(H,name,profiled(name,getattr(H,name)))
progress("diagnostic_start")
R=dict(schema="r47.page-cursor.complete-static-diagnostic.v1",status="STARTING",SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
def timed_read(path,row=None):
 w=time.monotonic_ns();b=S.read(path,row);events.append(dict(kind="read",path=str(path),**pin(b),start_ns=w-start,elapsed_ns=time.monotonic_ns()-w))
 if len(events)%64==0:progress("complete_io_events_"+str(len(events)))
 return b
def timed_put(path,b):
 w=time.monotonic_ns();row=S.put(path,b);events.append(dict(kind="put",**row,start_ns=w-start,elapsed_ns=time.monotonic_ns()-w));return row
try:
 bundle=S.read(q["physical_assets"]["path"],q["physical_assets"]);A=S.parse(bundle)
 need(len(A["files"])==5,"all five complete physical control assets")
 assets={}
 for row in A["files"]:
  n=row["target_relative"];p=Path(n);need(not p.is_absolute()and ".."not in p.parts and p.parts[0]=="current-physical-gate-v1"and n not in assets,"exact safe physical asset names")
  b=row["data_utf8"].encode();need(row["encoding"]=="utf-8"and pin(b)==ident(row),"whole original physical asset")
  if n.endswith(".py"):ast.parse(b,filename=n)
  target=Path(q["physical_destination"])/p;assets[n]=timed_put(target,b)
 need(assets["current-physical-gate-v1/CURRENT_PHYSICAL_GATE.py"]==Q["physical_gate"],"exact complete physical gate path binding")
 inv=S.parse(timed_read(assets["current-physical-gate-v1/CURRENT_PHYSICAL_GATE_ADAPTATION.json"]["path"],assets["current-physical-gate-v1/CURRENT_PHYSICAL_GATE_ADAPTATION.json"]))
 a=timed_read(assets["current-physical-gate-v1/QUERY_PHYSICAL_GATE.original.py"]["path"],assets["current-physical-gate-v1/QUERY_PHYSICAL_GATE.original.py"])
 b=timed_read(Q["physical_gate"]["path"],Q["physical_gate"])
 need(len(inv["exact_edits"])==4 and ident(inv["original"])==pin(a)and inv["candidate"]==pin(b),"both whole physical endpoints and original four edits")
 v=a
 for e in inv["exact_edits"]:v=H.once(v,e["before"].encode(),e["after"].encode(),"whole physical gate forward")
 need(v==b,"whole physical gate forward")
 for e in reversed(inv["exact_edits"]):v=H.once(v,e["after"].encode(),e["before"].encode(),"whole physical gate reverse")
 need(v==a,"whole physical gate inverse")
 print(json.dumps(dict(stage="all_five_physical_assets_and_AST_and_whole_inverse",elapsed_ns=time.monotonic_ns()-start)),flush=True)
 result=H.verify_static_endpoint(Q,timed_read,timed_put,out/"complete-static")
 need(result["fact"]["status"]=="PASS_COMPLETE_CURRENT_CONSTRUCTION_AND_PHYSICAL64_ONLY"and result["fact"]["full_SOURCE_admission"]is None,"only actual complete static qualification")
 R.update(status="PASS_COMPLETE_CURRENT_STATIC_CONSTRUCTION_AND_ORIGINAL_PHYSICAL64",result=result,physical_assets=assets,whole_physical_gate_forward_reverse=True,all_python_AST=True)
except BaseException as e:R.update(status="FAIL_COMPLETE_CURRENT_STATIC_CONSTRUCTION",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
for row in(q["original_source"],q["controller"],q["request"],q["physical_assets"],Q["helper"]):S.read(row["path"],row)
ep=S.put(out/"COMPLETE_IO_TIMINGS.json",events)
R.update(profiled_original_callable_wrappers=list(profiled_names),resource_stages=stages,io_timings=ep,elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=dict(cpu_seconds=60,alarm_seconds=90,memory_max_bytes=2147483648))
rp=S.put(out/"REPORT.json",R);S.put(out/"REQUEST.json",q);S.put(out/"CONTROLLER.py",cb);S.put(out/"CURRENT_STATIC_REQUEST.original.json",qr)
print(json.dumps(dict(status=R["status"],report=rp),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
