"""Actual complete current static construction and physical64 diagnostic, original60CPU/90wall/2GiB."""
import ast,copy,hashlib,json,os,resource,signal,stat,sys,time,traceback,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def bootstrap_read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary file")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat()
  need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 finally:os.close(fd)
 if expected is not None:need(pin(b)==ident(expected),"complete byte identity "+str(p))
 return b
def valid_row(row):
 need(type(row)is dict and {"path","bytes","sha256"}<=set(row)
      and type(row["path"])is str and Path(row["path"]).is_absolute()
      and ".."not in Path(row["path"]).parts and type(row["bytes"])is int and row["bytes"]>=0
      and type(row["sha256"])is str and len(row["sha256"])==64
      and all(c in"0123456789abcdef"for c in row["sha256"]),"complete strict file row")
 return dict(path=row["path"],**ident(row))
q=json.loads(sys.stdin.buffer.read())
need(q["schema"]=="r47.ai-current-static-profile-request.v1"and q["ready"]is True
     and q["full_SOURCE_admission"]is None and q["native_qualification"]is None,"bound diagnostic request only")
alias_row=valid_row(q["aliases"]);alias_raw=bootstrap_read(alias_row["path"],alias_row);A_alias=json.loads(alias_raw)
need(A_alias["schema"]=="r47.ai-current-static-complete-read-aliases.v1"
     and A_alias["source_indices_unmodified"]is True and A_alias["logical_paths_unmodified"]is True
     and A_alias["full_SOURCE_admission"]is None and type(A_alias["aliases"])is list,"complete immutable read alias graph")
read_aliases={}
for item in A_alias["aliases"]:
 logical=valid_row(item["logical"]);actual=valid_row(item["actual"])
 need(item["complete_bytes_equal"]is True and ident(logical)==ident(actual)
      and logical["path"]not in read_aliases,"one full byte-equal alias per original logical path")
 read_aliases[logical["path"]]=dict(logical=logical,actual=actual)
need(read_aliases,"nonempty complete read alias graph")
own_path=str(Path(__file__).absolute());own_row=valid_row(q["controller"])
need(own_row["path"]==own_path and own_path not in read_aliases,"exact independent profile controller")
output_root=Path(q["output"])
need(output_root.is_absolute()and ".."not in output_root.parts,"absolute independent output root")
actual_input_paths={item["actual"]["path"]for item in read_aliases.values()}|{alias_row["path"],own_path}
def alias_input(path,row):
 logical_path=str(path)
 need(logical_path in read_aliases and row is not None,"unknown or unpinned logical input refused")
 binding=read_aliases[logical_path]
 need(type(row)is dict and ident(row)==ident(binding["logical"])
      and("path"not in row or row["path"]==logical_path)
      and ident(binding["logical"])==ident(binding["actual"]),"every logical row matches exact actual bytes")
 return binding
need(ident(q["original_source"])==dict(bytes=46957,sha256="0c91b110f862e81b87ec960c02059ef1b4fbff6b28c102c0c083c23bd03a40d2"),"entire unchanged original I/O source")
source_binding=alias_input(q["original_source"]["path"],q["original_source"])
sb=bootstrap_read(source_binding["actual"]["path"],source_binding["actual"])
need(pin(sb)==ident(q["original_source"]),"entire original I/O controller")
S=types.ModuleType("_original_complete_source_io");S.__file__=q["original_source"]["path"];exec(compile(sb,S.__file__,"exec"),S.__dict__)
original_S_read,original_S_put=S.read,S.put
alias_reads=[];pending_outputs=set();published_outputs={}
def aliased_read(path,row=None):
 logical_path=str(path)
 if logical_path==own_path:
  need(row is None or ident(row)==ident(own_row),"exact self read pin")
  return original_S_read(own_path,own_row)
 if logical_path in pending_outputs:
  need(row is None,"only original put internal complete read may validate a pending new output")
  return original_S_read(path)
 if logical_path in published_outputs:
  expected=published_outputs[logical_path]
  need(row is None or ident(row)==ident(expected),"exact previously published output")
  return original_S_read(path,expected)
 binding=alias_input(path,row)
 raw=original_S_read(binding["actual"]["path"],binding["actual"])
 alias_reads.append(dict(logical=binding["logical"],actual=binding["actual"]))
 return raw
def aliased_put(path,value):
 target=Path(path);name=str(target)
 need(target.is_absolute()and ".."not in target.parts and output_root in target.parents
      and name not in read_aliases and name not in actual_input_paths and name not in pending_outputs
      and name not in published_outputs,"only independent new output paths")
 pending_outputs.add(name)
 try:
  result=original_S_put(path,value)
  need(result["path"]==name,"original complete put returns exact output locator")
  published_outputs[name]=dict(result)
  return result
 finally:pending_outputs.remove(name)
S.read,S.put=aliased_read,aliased_put
try:
 cb=S.read(q["controller"]["path"],q["controller"]);need(cb==S.read(__file__),"actual frozen static diagnostic")
 qr=S.read(q["request"]["path"],q["request"]);need(pin(qr)==dict(bytes=154443,sha256="e807adba7c85503be4f486e29d72daceaed1642c21cdee4aafdd296a820f8332"),"entire original current static request bytes");Q=S.parse(qr);hb=S.read(Q["helper"]["path"],Q["helper"])
 need(ident(Q["helper"])==dict(bytes=33812,sha256="65a6b640d5ef43fc5b4395031ea45a0bd133f85c702d37c6910cfc9962ff806d")and ident(Q["parser_memo"])==dict(bytes=16415,sha256="a567aea1b19624e7c48cf6fef3a74bc103c07e871d8d65a522c85fd7e44c801b")and ident(Q["physical_gate"])==dict(bytes=15880,sha256="a725f2adf49b9b41411e73e417838132996f0fab64219985bd06269bb9bc8a13"),"all original helper memo and physical gate bytes fixed")
 ast.parse(hb);H=types.ModuleType("_actual_complete_current_static");H.__file__=Q["helper"]["path"];exec(compile(hb,H.__file__,"exec"),H.__dict__)
 out=Path(q["output"]);need(out.is_absolute()and not out.exists(),"new diagnostic output");out.mkdir(parents=True)
 start=time.monotonic_ns();cpu=time.process_time_ns();events=[];stages=[]
 cgtext=Path("/proc/self/cgroup").read_text();cgrows=[r[3:]for r in cgtext.splitlines()if r.startswith("0::")]
 need(len(cgrows)==1,"one diagnostic cgroup");cg=Path("/sys/fs/cgroup")/cgrows[0].lstrip("/")
 def progress(name):
  r=dict(name=name,elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
   memory={n:(cg/n).read_text()for n in("memory.current","memory.peak","memory.events","memory.max","cpu.stat")})
  stages.append(r);print(json.dumps(dict(static_profile=r),sort_keys=True),flush=True);return r
 semantic_calls=[];semantic_restorations=[]
 def semantic_delegate(original,args,kwargs):
  prepared=args[0]if args else kwargs["prepared"];M=prepared["legacy"]["context"]["M"]
  parse_original,once_original,pack_original=M.parse_source,H.once,H.pack
  need(type(parse_original)is types.FunctionType and parse_original.__name__=="parse_source","original parser restored before semantic-only timing")
  def emit(record):
   semantic_calls.append(record)
   print(json.dumps(dict(semantic_profile=record),sort_keys=True),flush=True)
  def parse_call(*a,**k):
   raw=a[0]if a else k.get("raw");unit=a[1]if len(a)>1 else k.get("unit",False)
   record=dict(kind="parse",input=pin(raw)if type(raw)is bytes else None,
               input_type=type(raw).__name__,unit=unit if type(unit)is bool else None,unit_type=type(unit).__name__)
   w=time.monotonic_ns();c=time.process_time_ns()
   try:
    value=parse_original(*a,**k)
    record["counts"]={name:value[name]for name in("functions","blocks","instructions")}
    return value
   except BaseException as error:
    record["error"]=dict(type=type(error).__name__,message=str(error));raise
   finally:
    record.update(cpu_ns=time.process_time_ns()-c,elapsed_ns=time.monotonic_ns()-w);emit(record)
  def once_call(*a,**k):
   raw=a[0]if a else k.get("raw");left=a[1]if len(a)>1 else k.get("a");right=a[2]if len(a)>2 else k.get("b")
   label=a[3]if len(a)>3 else k.get("label")
   record=dict(kind="once",label=label,input_bytes=len(raw)if type(raw)is bytes else None,
               before_bytes=len(left)if type(left)is bytes else None,after_bytes=len(right)if type(right)is bytes else None)
   w=time.monotonic_ns();c=time.process_time_ns()
   try:
    value=once_original(*a,**k);record["output_bytes"]=len(value)if type(value)is bytes else None;return value
   except BaseException as error:
    record["error"]=dict(type=type(error).__name__,message=str(error));raise
   finally:
    record.update(cpu_ns=time.process_time_ns()-c,elapsed_ns=time.monotonic_ns()-w);emit(record)
  def pack_call(*a,**k):
   path=a[1]if len(a)>1 else k.get("path");record=dict(kind="pack",path=str(path))
   w=time.monotonic_ns();c=time.process_time_ns()
   try:
    value=pack_original(*a,**k)
    record["compressed"]=dict(value["compressed"]);record["decoded"]=dict(value["decoded"]);return value
   except BaseException as error:
    record["error"]=dict(type=type(error).__name__,message=str(error));raise
   finally:
    record.update(cpu_ns=time.process_time_ns()-c,elapsed_ns=time.monotonic_ns()-w);emit(record)
  try:
   M.parse_source=parse_call;H.once=once_call;H.pack=pack_call
   return original(*args,**kwargs)
  finally:
   M.parse_source=parse_original;H.once=once_original;H.pack=pack_original
   restored=dict(parser=M.parse_source is parse_original,once=H.once is once_original,pack=H.pack is pack_original,
                 physical_gate_memo_scope_not_instrumented=True)
   semantic_restorations.append(restored)
   need(all(restored.values()),"all original semantic delegates restored")
 def profiled(name,original):
  def call(*args,**kwargs):
   progress(name+":start")
   try:return semantic_delegate(original,args,kwargs)if name=="verify_semantic_construction"else original(*args,**kwargs)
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
   target=Path(q["physical_destination"])/p;need(timed_read(target,row)==b,"complete existing immutable physical asset");assets[n]=dict(path=str(target),**pin(b))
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
 for row in(q["original_source"],q["controller"],q["request"],q["physical_assets"],Q["helper"],Q["parser_memo"]):S.read(row["path"],row)
 need(original_S_read(alias_row["path"],alias_row)==alias_raw,"complete read alias graph unchanged")
 ep=S.put(out/"COMPLETE_IO_TIMINGS.json",events)
 sp=S.put(out/"COMPLETE_SEMANTIC_TIMINGS.json",dict(calls=semantic_calls,restorations=semantic_restorations,physical_gate_memo_scope_not_instrumented=True,once_inputs_not_hashed=True,pack_inputs_not_encoded_by_profiler=True))
 ap=S.put(out/"COMPLETE_READ_ALIAS_AUDIT.json",dict(alias_graph=alias_row,aliases=len(read_aliases),logical_reads=alias_reads,only_original_strict_actual_reads=True,unknown_inputs_rejected=True,original_Q_bytes=pin(qr),logical_paths_unmodified=True,source_indices_unmodified=True))
 R.update(semantic_timings=sp,read_alias_audit=ap,profiled_original_callable_wrappers=list(profiled_names),resource_stages=stages,io_timings=ep,elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=dict(cpu_seconds=60,alarm_seconds=90,memory_max_bytes=2147483648))
 rp=S.put(out/"REPORT.json",R);S.put(out/"REQUEST.json",q);S.put(out/"CONTROLLER.py",cb);S.put(out/"CURRENT_STATIC_REQUEST.original.json",qr)
 print(json.dumps(dict(status=R["status"],report=rp),sort_keys=True),flush=True)
 raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
finally:
 S.read=original_S_read;S.put=original_S_put
