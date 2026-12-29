"""Diagnose both complete client source paths after the narrow dtype13 rank-N gate edit."""
import gc,hashlib,json,math,os,resource,signal,sys,time,traceback,warnings
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
signal.alarm(90)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
watched={}
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  s=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
  assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 watched[str(p)]=dict(e);return b
def put(p,x):
 b=x if isinstance(x,bytes)else enc(x);p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
raw=Path(sys.argv[1]).read_bytes();assert pin(raw)["sha256"]==sys.argv[2];q=json.loads(raw)
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"REQUEST.raw.json",raw)
assert read(q["controller"])==Path(__file__).read_bytes()
assert str(Path(sys.executable).absolute())==q["python"]["path"];read(q["python"])
I=json.loads(read(q["source_index"]));read(q["native"])
build=json.loads(read(q["build_report"]));childbuild=json.loads(read(build["build"]))
assert build["status"]=="PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"and build["error"]is None
assert build["source_index"]==q["source_index"]and build["native"]==q["native"]and build["all65_children_completed"]and build["all65_products_fully_read"]
assert len(childbuild["processes"])==65 and childbuild["objects_reused"]is False
assert I["functions"]==4461 and I["blocks"]==44278 and I["instructions"]==211465 and I["unit_count"]==64
for group,count in(("source82",82),("client14",14),("canonical_client14",14)):
 assert len(I[group])==count
 for e in I[group].values():read(e)
parents=json.loads(read(q["all257_cases"]));cases=[c for c in parents if c["id"]in(804,807)]
assert cases==q["cases"]and [c["rank"]for c in cases]==[5,6]
assert all(c["source"]=="complex32"and c["layout"]=="dense"and c["requires_grad"]and c["mutation"]is None and c["as_strided"]is None and c["permutation"]==list(range(c["rank"]))for c in cases)
inverse=json.loads(read(q["inverse"]));clients={}
for role,group in(("canonical","canonical_client14"),("matching","client14")):
 original=I[group];root=O/"candidate-clients"/role
 inv=inverse["roles"][group];before=read(original["heptatorch/_rankn.py"]);after=inv["whole_after_utf8"].encode()
 assert before==inv["whole_before_utf8"].encode()and pin(before)==inv["before"]and pin(after)==inv["after"]
 value=before
 for e in inv["edits"]:
  a=e["before"].encode();b=e["after"].encode();assert value.count(a)==e["count"]==1 and value.index(a)==e["offset"];value=value.replace(a,b,1)
 assert value==after
 for e in reversed(inv["edits"]):value=value.replace(e["after"].encode(),e["before"].encode(),1)
 assert value==before
 pins={}
 for name,e in original.items():
  data=after if name=="heptatorch/_rankn.py"else read(e);pins[name]=put(root/name,data)
 clients[role]=dict(original_root=str(Path(original["heptatorch/__init__.py"]["path"]).parent.parent),candidate_root=str(root),candidate_files=pins)
put(O/"COMPLETE_CLIENT_OVERLAYS.json",clients)
children=[]
def audit(event,args):
 if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("no numerical fallback")
 if event=="subprocess.Popen":
  assert len(children)<4 and args[0]==q["native"]["path"]and list(args[1])==[q["native"]["path"]]and args[2]is None and args[3]=={"PATH":""}
  children.append(dict(executable=args[0],argv=list(args[1]),cwd=args[2],env=args[3]))
 if event in("os.system","os.fork","os.forkpty")or event.startswith(("os.exec","os.spawn","socket.connect")):raise RuntimeError("unexpected execution")
sys.addaudithook(audit)
def error(e):return dict(type=type(e).__name__,message=str(e))
def observe(fn):
 with warnings.catch_warnings(record=True)as ws:
  warnings.simplefilter("always")
  try:row=dict(kind="value",value=fn())
  except Exception as e:row=dict(kind="error",error=error(e))
  row["warnings"]=[dict(type=type(w.message).__name__,message=str(w.message))for w in ws];return row
def snapshot(x):
 m=x.metadata();return dict(dtype=m.dtype.name,shape=list(m.shape),strides=list(m.strides),requires_grad=bool(m.requires_grad),is_leaf=bool(m.is_leaf),version=m.version,storage_offset_bytes=m.storage_offset_bytes,raw_hex=x.to_bytes().hex())
started=time.monotonic();rows=[];sessions=[];fatal=None
try:
 for mode in("original","candidate"):
  for role in("canonical","matching"):
   root=clients[role][mode+"_root"];sys.path.insert(0,root)
   import heptatorch as L
   L.set_warn_always(True);assert L.is_warn_always_enabled()
   trace=O/"traces"/mode/role
   session=L.TensorSession(q["native"]["path"],expected_sha256=q["native"]["sha256"],trace_directory=trace,timeout=30)
   held=[];wrap=session._wrap
   def traced(response,*,rankn=False):
    t=wrap(response,rankn=rankn);held.append(t);return t
   session._wrap=traced
   try:
    for case in cases:
     for flag in(False,True):
      mark=len(held);x=None;row=dict(mode=mode,role=role,original_case_id=case["id"],shape=case["base_shape"],requires_grad=flag,derived_no_grad_control=not flag,first_frame=session.native._completed)
      with warnings.catch_warnings(record=True)as ws:
       warnings.simplefilter("always")
       try:
        x=session.from_bytes(bytes.fromhex(case["raw_hex"]),tuple(case["base_shape"]),dtype=L.complex32,requires_grad=flag);row["source"]=dict(kind="value")
       except Exception as e:row["source"]=dict(kind="error",error=error(e))
       row["source"]["warnings"]=[dict(type=type(w.message).__name__,message=str(w.message))for w in ws]
      if x is not None:
       row["snapshot"]=observe(lambda:snapshot(x));row["requires_grad_property"]=observe(lambda:bool(x.requires_grad))
      for t in reversed(held[mark:]):
       if not t._released:t.release()
      row["last_frame"]=session.native._completed;rows.append(row)
    audit_result=observe(session.audit)
   finally:session.close()
   transport=json.loads((trace/"transport.json").read_bytes())
   assert transport["exit_code"]==0 and transport["clean_eof"]and transport["process_stopped"]and transport["error"]is None and transport["cleanup_errors"]==[]
   assert transport["stderr"]["bytes"]==transport["stdout_after_responses"]["bytes"]==0
   sessions.append(dict(mode=mode,role=role,audit=audit_result,transport=transport))
   sys.path.pop(0)
   for name in list(sys.modules):
    if name=="heptatorch"or name.startswith("heptatorch."):del sys.modules[name]
   del session,L;gc.collect()
 assert len(rows)==16 and len(sessions)==len(children)==4
except BaseException as e:fatal=dict(**error(e),traceback=traceback.format_exc())
for e in list(watched.values()):read(e)
for role,row in clients.items():
 for e in row["candidate_files"].values():read(e)
R=dict(schema="r47.complex32.highrank-source-gate-diagnostic.v1",status="COMPLETE_SOURCE_GATE_DIAGNOSTIC_ONLY"if fatal is None else"FAIL_DIAGNOSTIC_EXECUTION",fatal=fatal,rows=rows,sessions=sessions,children=children,inputs=q,watched_inputs=watched,elapsed_seconds=time.monotonic()-started,strict_population_qualification=None,full_SOURCE_admission=None,compiler_executed=False,limits=dict(cpu_seconds=60,alarm_seconds=90,address_space_bytes=4294967296),scope="Only source construction, complete metadata/raw and release on original cases804/807 plus explicit no-grad controls. No full numerical or graph pass is claimed.")
rp=put(O/"REPORT.json",R);signal.alarm(0)
print(json.dumps(dict(status=R["status"],fatal=fatal,report=rp,rows=len(rows),sessions=len(sessions),elapsed_seconds=R["elapsed_seconds"],source_outcomes=[dict(mode=r["mode"],role=r["role"],case=r["original_case_id"],requires_grad=r["requires_grad"],source=r["source"])for r in rows]),sort_keys=True),flush=True)
raise SystemExit(0 if fatal is None else 1)
