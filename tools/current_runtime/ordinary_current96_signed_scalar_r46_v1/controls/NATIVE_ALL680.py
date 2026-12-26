"""All 680 original fill inputs against one frozen HIA image; no numerical fallback."""
import hashlib,json,math,os,stat,struct,sys,traceback,types,warnings
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
watched={}
def read(e):
 p=Path(e["path"]);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with p.open("rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1,str(p)
  physical=lambda v:tuple(getattr(v,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"))
  before=physical(s);b=f.read();assert before==physical(os.fstat(f.fileno()))==physical(p.stat())
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 watched[str(p)]=e;return b
def put(p,x):
 p=Path(p);b=x if isinstance(x,bytes)else enc(x);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def error(e):return dict(type=type(e).__module__+"."+type(e).__qualname__,text=str(e))
def authority(a):
 six={n:read(e)for n,e in a["six"].items()};e=json.loads(six["exit.json"]);w=json.loads(six["exit.witness.json"])
 assert e["job_id"]==a["job_id"]and e["launch_nonce"]==a["nonce"]and e["exit_code"]==0
 assert e["output_complete"]and e["output_durable"]and not e["cancelled"]and not e["timed_out"]and not six["stderr.log"]
 assert w["exit_sha256"]==pin(six["exit.json"])["sha256"]
 assert all(b==a["whole_six_utf8"][n].encode()for n,b in six.items())
 assert json.loads(six["stdout.log"].splitlines()[-1])["report"]==a["report"]
 return json.loads(six["request.json"])
raw=sys.stdin.buffer.read();q=json.loads(raw);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"REQUEST.raw.json",raw)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
read(q["worker"]);assert pin(Path(sys.executable).read_bytes())=={k:q["python"][k]for k in("bytes","sha256")}
ra=authority(q["reference_authority"]);assert ra["timeout_seconds"]==300 and ra["memory_max_bytes"]==4294967296
assert q["reference_authority"]["report"]==q["reference"]
ref=json.loads(read(q["reference"]));assert ref["status"]=="PASS_ALL680_FILL_FIXED_REFERENCE"and ref["complete_method_executed"]
assert ref["all_dtype_original_fill_calls"]==680 and ref["all_dtype_original_assertion_calls"]==ref["complete_original_assertion_calls"]==1360
assert len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values())
assert ref["original_method"]==q["original_method"]
assert pin(ref["original_method"]["whole_method_utf8"].encode())==dict(bytes=815,sha256="74642dd78875dc9c3de29b4563e966e350a8a270b895519046b548f87426bf6b")
refs=ref["all_dtype_original_records"];dtypes=ref["all_dtype_selection"]
assert len(dtypes)==len(set(dtypes))==17 and len(refs)==len(ref["all_dtype_original_assertions"])==680
assert [r["id"]for r in refs]==["all-dtype-"+str(i)for i in range(680)]
assert [r["dtype"]for r in refs]==ref["all_dtype_original_assertions"]==[d for d in dtypes for _ in range(40)]
assert all(r["after"]==r["expected"]and r["version_after"]==r["version_before"]+1 for r in refs)
for di,dtype in enumerate(dtypes):
 bound=100 if dtype in("torch.uint8","torch.int8","torch.float8_e4m3fn","torch.float8_e4m3fnuz","torch.float8_e5m2","torch.float8_e5m2fnuz")else 2000
 for si,shape in enumerate(([2],[10000])):
  rr=refs[di*40+si*20:di*40+si*20+20]
  assert [r["shape"]for r in rr]==[shape]*20 and [int(r["value"]["decimal"])for r in rr]==list(range(-bound,bound,bound//10))
  assert all(r["strides"]==[1]and r["storage_offset"]==0 and not r["requires_grad"]for r in rr)
  assert all(a["after"]==b["initial_hex"]for a,b in zip(rr,rr[1:]))
H=json.loads(read(q["combined_handoff"]));ix=json.loads(read(q["source_index"]));cold=json.loads(read(q["cold_report"]))
assert H["status"]=="PASS_INTEGER_DTYPE_STATIC_ONLY"and H["source_index"]==cold["source_index"]==q["source_index"]
assert cold["native"]==q["native"]and cold["static_handoff"]==q["combined_handoff"]
assert cold["status"]=="PASS_INTEGER_DTYPE_ORIGINAL64_COLD_BUILD_ONLY"
assert cold["all65_original_child_records_preserved"]and cold["unchanged_objects"]==61 and len(cold["children"])==65
assert set(cold["changed_objects"])==set(H["changed_owners"])=={"scan3920v1_00","scan3920v1_27","f64_bcast_union_r38_v1"}
assert len(ix["source82"])==82 and {k:ix[k]for k in("functions","blocks","instructions","external_calls")}==H["counts"]
for e in ix["source82"].values():read(e)
scalar_client_proposal=json.loads(read(q["client_proposal"]))
assert scalar_client_proposal["status"]=="PASS_INTEGER_SCALAR_CLIENT_STATIC_ONLY"
assert scalar_client_proposal["source_index"]==q["source_index"]and scalar_client_proposal["cold_report"]==q["cold_report"]and scalar_client_proposal["native"]==q["native"]
assert scalar_client_proposal["source82_unchanged"]and scalar_client_proposal["native_unchanged"]
assert scalar_client_proposal["before_client14"]=={"canonical":ix["canonical_client14"],"matching":ix["client14"]}
assert scalar_client_proposal["unchanged_file_count"]==26 and set(scalar_client_proposal["changed_files"])=={"canonical/heptatorch/_tensor.py","matching/heptatorch/_tensor.py"}
read(scalar_client_proposal["client_inverse"])
for scalar_client_group in (scalar_client_proposal["canonical_client14"],scalar_client_proposal["matching_client14"]):
 assert len(scalar_client_group)==14
 for scalar_client_entry in scalar_client_group.values():read(scalar_client_entry)
assert len(q["client14"])==14 and q["client14"]==scalar_client_proposal["canonical_client14"if q["client_kind"]=="canonical"else"matching_client14"]
for rel,e in q["client14"].items():assert e["path"]==str(Path(q["client_root"])/rel);read(e)
ca=authority(q["cold_authority"]);assert ca["timeout_seconds"]==600 and ca["memory_max_bytes"]==4294967296
assert q["cold_authority"]["native"]==q["native"]and q["cold_authority"]["report"]==q["cold_report"]
read(q["native"])
for e in q["owner_dependencies"].values():read(e)
children=[]
def audit(event,args):
 if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("no external numerical fallback")
 if event=="subprocess.Popen":
  assert len(children)<2 and args[0]==q["native"]["path"]and list(args[1])==[q["native"]["path"]]
  children.append(dict(executable=args[0],argv=list(args[1]),cwd=args[2],env=args[3]))
 if event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("no extra process or network execution")
sys.addaudithook(audit);sys.path.insert(0,q["client_root"])
import heptatorch as L
op=q["owner_dependencies"]["observer"];OWNER=types.ModuleType("all680_original_owner");OWNER.__file__=op["path"];exec(compile(read(op),op["path"],"exec"),OWNER.__dict__)
def snapshot(t,dt):
 m=t.metadata()
 return dict(raw=t.to_bytes().hex(),shape=list(m.shape),strides=list(m.strides),storage_offset=t.storage_offset(),
  dtype_name="torch."+m.dtype.name,public_dtype_identity=m.dtype is dt and t.dtype is dt,dtype_display=str(t.dtype),
  requires_grad=bool(m.requires_grad),version=m.version,storage=m.storage_id,version_id=m.version_id)
def terminal(p):
 t=json.loads(p.read_bytes())
 assert t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None and t["cleanup_errors"]==[]
 assert t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0
 return t
def replay():
 src=O/"native";dst=O/"replay";wire=(src/"requests.frames.bin").read_bytes();at=count=0
 with OWNER.replay_type(L.NativeSession)(q["native"]["path"],expected_sha256=q["native"]["sha256"],trace_directory=dst,timeout=10)as s:
  while at<len(wire):
   magic,n=struct.unpack_from("<8sQ",wire,at);assert magic==b"HTOWNR01"and at+16+n<=len(wire)
   body=wire[at+16:at+16+n];at+=16+n
   try:s.exchange(body)
   except L.NativeError:pass
   count+=1
 for name in("requests.frames.bin","responses.frames.bin"):assert(src/name).read_bytes()==(dst/name).read_bytes()
 r=json.loads((dst/"full-owner-replay.json").read_bytes());assert r["status"]=="PASS"
 return dict(frames=count,owner_reads=r["reads"],all_wire_bytes_equal=True,owner=r,terminal=terminal(dst/"transport.json"))
rows=[];groups=[];held=[];session=collector=None
report=dict(schema="heptatorch.original-all680-fill-native.r46.v1",status="RUNNING",reference=q["reference"],
 source_index=q["source_index"],native=q["native"],client_kind=q["client_kind"],client14=q["client14"],original_method=q["original_method"],
 original_reference_fill_calls=680,original_reference_assertions=1360,native_original_method_executed=False,
 scope="Execute every representable original input in original order; unsupported public dtypes remain explicit unexecuted gaps.",
 Python_numerical_fallback=False,Torch_executed=False,SOURCE_admission=False,full_PyTorch_qualification=False,rows=rows,groups=groups)
try:
 session=L.TensorSession(q["native"]["path"],expected_sha256=q["native"]["sha256"],trace_directory=O/"native",timeout=10)
 wrap=session._wrap
 def traced_wrap(response,*,rankn=False):
  t=wrap(response,rankn=rankn);held.append(t);return t
 session._wrap=traced_wrap
 root=session.tensor(1.0,dtype=L.float32);collector=OWNER.Collector(session.native,O/"native"/"owners");collector.bind_root(root._handle)
 for gi in range(34):
  rr=refs[20*gi:20*gi+20];dtype=rr[0]["dtype"];assert dtype.startswith("torch.");name=dtype[6:];dt=getattr(L,name,None)
  group=dict(group=gi,dtype=dtype,shape=rr[0]["shape"],first_id=rr[0]["id"],last_id=rr[-1]["id"],public_dtype_available=dt is not None);groups.append(group)
  if dt is None:
   for r in rr:rows.append(dict(id=r["id"],group=gi,dtype=dtype,status="UNSUPPORTED_PUBLIC_DTYPE",native_fill_called=False,matched=False))
   continue
  mark=len(held)
  try:x=session.from_bytes(bytes.fromhex(rr[0]["initial_hex"]),rr[0]["shape"],dtype=dt)
  except Exception as e:
   group["creation_error"]=error(e)
   for r in rr:rows.append(dict(id=r["id"],group=gi,dtype=dtype,status="NATIVE_CREATION_FAILED",native_fill_called=False,matched=False,error=error(e)))
  else:
   for r in rr:
    row=dict(id=r["id"],group=gi,dtype=dtype,status="CAPTURED",native_fill_called=False,matched=False)
    try:
     before=snapshot(x,dt);ob=collector.capture(r["id"]+"-before");first=session.native._completed
     with warnings.catch_warnings(record=True)as ws:
      warnings.simplefilter("always")
      try:
       row["native_fill_called"]=True;result=x.fill_(int(r["value"]["decimal"]));outcome=dict(kind="value",same_object=result is x)
      except Exception as e:outcome=dict(kind="error",error=error(e))
     last=session.native._completed;after=snapshot(x,dt);oa=collector.capture(r["id"]+"-after")
     warnings_rows=[dict(type=w.category.__module__+"."+w.category.__qualname__,text=str(w.message))for w in ws]
     checks=dict(original_value_bytes=after["raw"]==r["expected"],original_dtype_identity=after["public_dtype_identity"]and after["dtype_name"]==r["dtype"],
      before_bytes=before["raw"]==r["initial_hex"],before_shape=before["shape"]==r["shape"],after_shape=after["shape"]==r["shape"],
      before_strides=before["strides"]==r["strides"],after_strides=after["strides"]==r["strides"],
      storage_offset=before["storage_offset"]==after["storage_offset"]==r["storage_offset"],
      requires_grad=before["requires_grad"]==after["requires_grad"]==r["requires_grad"],
      before_version=before["version"]==r["version_before"],after_version=after["version"]==r["version_after"],
      version_increment=after["version"]==before["version"]+1,stable_storage=before["storage"]==after["storage"],
      stable_version_object=before["version_id"]==after["version_id"],same_object=outcome==dict(kind="value",same_object=True),no_warnings=warnings_rows==[])
     row.update(before=before,after=after,outcome=outcome,warnings=warnings_rows,checks=checks,matched=all(checks.values()),
      original_assertions_matched=int(checks["original_value_bytes"])+int(checks["original_dtype_identity"]),
      owner_before=ob["record"],owner_after=oa["record"],frame_range=dict(start=first,end=last))
    except Exception as e:row.update(status="CAPTURE_FAILED",error=error(e),traceback=traceback.format_exc())
    rows.append(row)
  for t in reversed(held[mark:]):
   if not t._released:t.release()
  group["after_release"]=collector.capture("group-"+str(gi)+"-released")["record"]
 for t in reversed(held):
  if not t._released:t.release()
 report["audit_after_release"]=session.audit();report["owner_summary"]=collector.finish_after_release();session.close()
 report["native_terminal"]=terminal(O/"native"/"transport.json");report["replay"]=replay()
 assert len(rows)==680 and [r["id"]for r in rows]==[r["id"]for r in refs]
 report.update(captured=sum(r["status"]=="CAPTURED"for r in rows),native_fill_calls=sum(r["native_fill_called"]for r in rows),
  matched=sum(r["matched"]for r in rows),unsupported=sum(r["status"]=="UNSUPPORTED_PUBLIC_DTYPE"for r in rows),
  creation_failed=sum(r["status"]=="NATIVE_CREATION_FAILED"for r in rows),capture_failed=sum(r["status"]=="CAPTURE_FAILED"for r in rows),
  original_assertions_matched=sum(r.get("original_assertions_matched",0)for r in rows))
 report["status"]="PASS_ALL680_FILL_NATIVE"if report["matched"]==680 else"FAIL_ALL680_FILL_NATIVE_GAPS"
except BaseException as e:report.update(status="FAIL_ALL680_FILL_OBSERVER_EXECUTION",error=error(e),traceback=traceback.format_exc())
finally:
 if session is not None and not session.closed:
  try:session.close()
  except Exception as e:report["cleanup_error"]=error(e)
report["actual_children"]=children
assert not [n for n in sys.modules if n in("torch","numpy")or n.startswith(("torch.","numpy."))]
for e in list(watched.values()):read(e)
report["watched_inputs"]=watched
report["artifacts"]={str(p.relative_to(O)):dict(path=str(p),**pin(p.read_bytes()))for p in sorted(O.rglob("*"))if p.is_file()and p.name!="REPORT.json"}
rp=put(O/"REPORT.json",report)
print(json.dumps(dict(status=report["status"],report=rp,counts={k:report.get(k)for k in("captured","native_fill_calls","matched","unsupported","creation_failed","capture_failed","original_assertions_matched")},error=report.get("error")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_ALL680_FILL_NATIVE"else 1)
