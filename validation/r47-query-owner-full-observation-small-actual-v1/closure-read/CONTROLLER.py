"""Read exact e09 physical HIA call closure for a later whole-Owner observation.
This does not execute HIA, a model, SOURCE, compiler, linker or native code.
"""
import hashlib,json,os,re,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def pin(v):return dict(bytes=len(v),sha256=hashlib.sha256(v).hexdigest())
def whole(p):
 p=Path(p);need(p.is_absolute(),"absolute fixed path")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)and len(b)==a.st_size,"stable whole input")
 finally:os.close(fd)
 return b
def bound(d):
 b=whole(d["path"]);need(pin(b)=={k:d[k]for k in("bytes","sha256")},"fixed whole pin "+d["path"]);return b
def put(p,b):
 with open(p,"xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(whole(p)==b,"complete output readback")
 return dict(path=str(p),**pin(b))
def signature(v):
 out=[[x.hex()for x in part]for part in v]
 need(tuple(tuple(bytes.fromhex(x)for x in part)for part in out)==v,"complete original signature representation inverse")
 return out
q=json.loads(sys.argv[1]);resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
start=time.time_ns();cpu=time.process_time_ns();out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
R=dict(schema="r47.query-owner-whole-closure-read.v1",status="STARTED_READONLY",started_ns=start,limits=dict(cpu_seconds=15,memory_bytes=536870912,alarm_seconds=30),HIA_executed=False,model_executed=False,SOURCE_executed=False,compiler_executed=False,native_executed=False,python=dict(executable=sys.executable,version=sys.version))
error=None
try:
 put(out/"CONTROLLER.py",Path(__file__).read_bytes()if "__file__"in globals()and Path(__file__).is_file()else q["controller_utf8"].encode())
 put(out/"REQUEST.raw.json",sys.argv[1].encode())
 ir=bound(q["index"]);I=json.loads(ir);need(I["external_calls"]==25246,"independent corrected metadata endpoint")
 braw=bound(q["builder"]);M=types.ModuleType("_fixed_query_owner_builder");M.__file__=q["builder"]["path"];exec(compile(braw,M.__file__,"exec"),M.__dict__)
 before={n:getattr(M,n)for n in("parse_source","check_sources","require","signature")}
 inputs={q["index"]["path"]:pin(ir),q["builder"]["path"]:pin(braw)}
 raw=bound(I["source82"]["tools/current_runtime/source/runtime.hepta"]);inputs[I["source82"]["tools/current_runtime/source/runtime.hepta"]["path"]]=pin(raw)
 A=M.parse_source(raw);need(A["functions"]==4460,"full current runtime definition population")
 names=q["roots"];need(names==["native_f32_graph_external_owner_r46_v1","native_f32_graph_lease_r46_v1"],"two explicit observer roots")
 need(pin(A["definitions"][names[0]])==q["target_body"],"unchanged complete Owner body")
 units={};providers={};core={};details={}
 unit_rows=[(p,d)for p,d in I["source82"].items()if p.startswith("tools/current_runtime/source/units/")and p.endswith(".hepta")]
 need(len(unit_rows)==64,"exact physical unit population")
 for p,d in sorted(unit_rows):
  u=Path(p).stem;ur=bound(d);inputs[d["path"]]=pin(ur);P=M.parse_source(ur,unit=True);units[u]=P
  details[u]=dict(source=dict(path=d["path"],**pin(ur)),definitions=len(P["definitions"]),imports=len(P["imports"]),exports=list(P["exports"]))
  if u not in M.SUPPORT:
   for n,body in P["definitions"].items():
    need(n not in core and A["definitions"].get(n)==body,"complete core ownership and actual runtime body");core[n]=u
  else:need(pin(ur)["sha256"]==M.SUPPORT[u],"whole unchanged support")
  for n in P["exports"]:
   need(n not in providers,"unique physical export");providers[n]=u
 need(set(core)==set(A["definitions"]),"all runtime bodies mapped to physical owners")
 todo=[(core[n],n)for n in names];seen=set();rows={};edges=[]
 while todo:
  owner,name=todo.pop()
  if(owner,name)in seen:continue
  seen.add((owner,name));P=units[owner];body=P["definitions"][name];text=body.decode("utf-8");calls=M.CALL.findall(body);targets=[]
  for called_raw in calls:
   called=called_raw.decode("ascii")
   if called in P["definitions"]:dest=owner;kind="local"
   else:
    need(called in P["imports"]and called in providers,"complete imported callee");dest=providers[called];kind="imported"
    need(P["signatures"][called]==units[dest]["signatures"][called],"exact imported signature/effects")
   targets.append(dict(name=called,owner=dest,kind=kind))
   todo.append((dest,called));edges.append(dict(caller=owner+"::"+name,callee=dest+"::"+called,kind=kind))
  rows[owner+"::"+name]=dict(owner=owner,name=name,whole_utf8=text,**pin(body),signature_hex=signature(P["signatures"][name]),call_sites=targets,buffer_write_lines=[line for line in text.splitlines()if "buffer.store("in line or "buffer.fill_range("in line])
 writes={n:r["buffer_write_lines"]for n,r in rows.items()if r["buffer_write_lines"]}
 need(all(getattr(M,n)is f for n,f in before.items()),"original parser callables unchanged")
 proof=dict(schema="r47.query-owner-complete-physical-call-closure.v1",index=dict(path=q["index"]["path"],**pin(ir)),runtime=pin(raw),builder=dict(path=q["builder"]["path"],**pin(braw)),roots={n:core[n]+"::"+n for n in names},units=details,functions=rows,call_sites=edges,reachable_byte_writers=writes,full_current_runtime_functions=len(core),all64_full_source_identities=inputs,HIA_executed=False,model_executed=False,SOURCE_qualification=None,native_qualification=None)
 pr=enc(proof);packed=zlib.compress(pr,1);proof_desc=put(out/"COMPLETE_CLOSURE.json.zlib",packed)
 important={}
 for n in ["graph_parent_at","gradient_parent_at","graph_edge_enabled","rankn_previous_public_node","native_half_complex_owned_graph_type_admit_r47_v1","native_softmin_protocol_public_count","terror","dptr","r43_local_getw_scan3920v1_27"]:
  selected=[v for v in rows.values()if v["name"]==n];need(len(selected)==1,"unique requested full callee "+n);important[n]=selected[0]
 selected=put(out/"SELECTED_WHOLE_BODIES.json",enc(important))
 for path,d in inputs.items():need(pin(whole(path))==d,"complete input second read "+path)
 R.update(status="PASS_READONLY_COMPLETE_OWNER_CALL_CLOSURE",physical_units=64,runtime_functions=len(core),closure_functions=len(rows),call_sites=len(edges),reachable_byte_writer_functions=sorted(writes),proof=dict(compressed=proof_desc,decoded=pin(pr)),selected_whole_bodies=selected,roots=proof["roots"],all_input_identities=inputs,all_input_whole_second_read=True,original_parser_methods_unchanged=True)
except BaseException as e:
 error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc());R.update(status="FAIL_READONLY_COMPLETE_OWNER_CALL_CLOSURE",error=error)
R.update(finished_ns=time.time_ns(),cpu_elapsed_ns=time.process_time_ns()-cpu)
rr=put(out/"REPORT.json",enc(R));signal.alarm(0);print(json.dumps(dict(status=R["status"],error=error,report=rr),sort_keys=True),flush=True);raise SystemExit(0 if error is None else 1)
