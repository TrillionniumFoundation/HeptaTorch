"""Unchanged fixed58 saved-view observations and separate144 owned action5/6 queries; outside original3043."""
import ast,base64,hashlib,json,math,os,stat,struct,sys,traceback,types,warnings,weakref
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
assert read(q["controller"])==Path(__file__).read_bytes()
read(q["python"]);assert Path(sys.executable)==Path(q["python"]["path"])
read(q["original3043_controller"])
R=json.loads(read(q["reference"]));reference_code=read(q["reference_controller"]).decode()
run=authority(q["reference_authority"])
assert run["args"]==["-I","-S","-B","-c",reference_code]and run["executable"]==q["python"]["path"]
assert run["timeout_seconds"]==300 and run["memory_max_bytes"]==4294967296
assert R["status"]=="COMPLETE_FIXED_TORCH_SEMANTIC_OBSERVATIONS_ONLY"and R["calls"]==58 and not R["native_executed"]
assert len(R["eleven_checks"])==11 and all(R["eleven_checks"].values())
assert R["torch"]=={"version":"2.15.0+cpu","git":"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"}
plan=json.loads(read(q["plan"]));expected=json.loads(read(R["observations"]))
raw_plan=json.loads(read(q["raw_query_plan"]))
assert raw_plan["schema"]=="heptatorch.saved-axes-query-original58-supplement.r47.v1"
assert raw_plan["frozen_cases"]==q["plan"]and raw_plan["total_queries"]==144
assert raw_plan["stages"]==["before","after_backward","after_output_reference_deleted"]
assert raw_plan["representatives"]==[0,6,9,15,28,34]and raw_plan["reserved_representatives"]==[6,9,28]
assert raw_plan["counts"]=={"positive":90,"known_unsupported_low_transpose":30,"wrong_action":6,"reserved_nonzero":12,"released_holder":6}
assert len(plan["cases"])==len(expected)==58
assert [r["case_id"]for r in expected]==list(range(58))
assert [r["case"]for r in expected]==plan["cases"]
binding=types.ModuleType("cast_saved58_complete_candidate");binding.__file__=q["binding"]["path"]
exec(compile(read(q["binding"]),binding.__file__,"exec"),binding.__dict__)
bq=json.loads(read(q["binding_request"]));M,ix,bound_fact=binding.verify(read,bq)
assert ix==json.loads(read(q["source_index"]))and bq["source_index"]==q["source_index"]
assert bq["native"]==q["native"]and bq["cold_report"]==q["cold_report"]
client14=ix["client14"];assert len(client14)==14
for rel,e in client14.items():assert e["path"]==str(Path(q["client_root"])/rel);read(e)
read(q["native"])
for e in q["owner_dependencies"].values():read(e)
children=[]
def audit(event,args):
 if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("no external numerical fallback")
 if event=="subprocess.Popen":
  assert len(children)<2 and args[0]==q["native"]["path"]and list(args[1])==[q["native"]["path"]]
  assert args[2]is None and args[3]=={"PATH":""}
  children.append(dict(executable=args[0],argv=list(args[1]),cwd=args[2],env=args[3]))
 if event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("no extra process or network execution")
sys.addaudithook(audit);sys.path.insert(0,q["client_root"])
import heptatorch as L
op=q["owner_dependencies"]["observer"];OWNER=types.ModuleType("saved58_original_owner");OWNER.__file__=op["path"]
exec(compile(read(op),op["path"],"exec"),OWNER.__dict__)
def terminal(p):
 t=json.loads(p.read_bytes())
 assert t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None and t["cleanup_errors"]==[]
 assert t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0
 return t
def replay():
 src=batch_root/"native";dst=batch_root/"replay";wire=(src/"requests.frames.bin").read_bytes();at=count=0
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

def original_function(text,name):
 nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name==name];assert len(nodes)==1
 n=nodes[0];return "".join(text.splitlines(keepends=True)[n.lineno-1:n.end_lineno])


functions={n:original_function(reference_code,n)for n in("value","err","metadata")}
for s in functions.values():exec(compile(s,q["reference_controller"]["path"],"exec"),globals())
strict_body=original_function(read(q["strict_comparer"]).decode(),"diff")
exec(compile(strict_body,q["strict_comparer"]["path"],"exec"),globals())
put(O/"ORIGINAL_FUNCTION_CUSTODY.json",{"reference":q["reference_controller"],"functions":functions,"whole_original_diff":strict_body,"strict_comparer":q["strict_comparer"],"original_cases":q["plan"],"part_of_original3043":False,"raw_action5_separate":True,"raw_query_plan":q["raw_query_plan"],"numeric_fallback":False})
held=[];session=collector=None;batch_root=O
raw_checks=[];raw_leases={};evidence=[];rows=[];differences=[]
def release_since(mark):
 for t in reversed(held[mark:]):
  if not t._released:t.release()
 del held[mark:]
def ones(shape,requires_grad=False):
 shape=tuple(shape)
 return session.from_bytes(struct.pack("<f",1.0)*math.prod(shape),shape,dtype=L.float32,requires_grad=requires_grad)

def raw_one(case_id,case,stage,lease,action,category,expected_words=None,expected_status=None,reserved=(0,0,0,0),object_gone=None):
 entry={"case_id":case_id,"stage":stage,"case":case,"category":category,"action":action,
        "api":"native.command(96,lease,7,action,*reserved)","bypasses_python_getter_cache":True,
        "expected_payload_words":expected_words,"expected_status":expected_status,"reserved":list(reserved)}
 if object_gone is not None:entry["python_node_gone"]=object_gone
 label="raw-"+str(len(raw_checks))+"-"+str(case_id)+"-"+stage+"-"+category
 before=collector.capture(label+"-before");entry["owner_before"]=before["record"]
 entry["frame_before"]=session.native._completed
 try:
  assert type(lease)is int and lease>0
  command=(96,lease,7,action,*reserved);entry["command"]=list(command)
  row=session.native.command(*command)
  assert len(row.payload)%8==0
  words=list(struct.unpack("<%dQ"%(len(row.payload)//8),row.payload))
  entry.update(kind="value",lease=lease,opcode=row.opcode,value=row.value,payload_hex=row.payload.hex(),payload_words=words,
               result_matched=expected_status is None and row.opcode==96 and row.value==1 and words==expected_words)
 except L.NativeError as e:
  entry.update(kind="native_error",lease=lease,status=e.status,error=err(e),
               result_matched=expected_status is not None and e.status==expected_status)
 except Exception as e:entry.update(kind="observer_error",error=err(e),result_matched=False)
 entry["frame_after"]=session.native._completed
 after=collector.capture(label+"-after");entry["owner_after"]=after["record"]
 entry["whole_owner_bytes_equal"]=before["raw"]==after["raw"]
 entry["owner_pointer_equal"]=before["record"]["pointer"]==after["record"]["pointer"]
 entry["matched"]=entry["result_matched"]and entry["whole_owner_bytes_equal"]and entry["owner_pointer_equal"]and object_gone is not False
 raw_checks.append(entry)

def raw_action_axes(case_id,case,stage,fn):
 if case["kind"]not in("permute","transpose"):return
 lease=getattr(fn,"_lease",None)
 saved=expected[case_id][stage]["saved"]
 if case["kind"]=="permute":
  wanted=saved["_saved_dims"];assert wanted["kind"]=="value"
  action=5;words=[1,case["rank"]]+wanted["value"];status=None;category="positive"
 else:
  first,second=saved["_saved_dim0"],saved["_saved_dim1"]
  assert first["kind"]==second["kind"]=="value"
  action=6;words=[1,2,first["value"],second["value"]]
  status=7 if case["rank"]<=4 else None
  category="known_unsupported_low_transpose"if status is not None else"positive"
 raw_one(case_id,case,stage,lease,action,category,words if status is None else None,status)
 if stage=="before":
  if case_id in raw_plan["representatives"]:
   raw_leases[case_id]=(lease,weakref.ref(fn),action)
   raw_one(case_id,case,stage,lease,6 if action==5 else 5,"wrong_action",expected_status=7)
  if case_id in raw_plan["reserved_representatives"]:
   for field in range(4):
    reserved=[0]*4;reserved[field]=1
    raw_one(case_id,case,stage,lease,action,"reserved_nonzero",expected_status=7,reserved=reserved)

def raw_after_release(case_id,case):
 if case_id not in raw_plan["representatives"]:return
 held_lease=raw_leases.get(case_id)
 if held_lease is None:
  raw_checks.append({"case_id":case_id,"stage":"after_case_release","category":"released_holder","matched":False,"missing_original_lease":True})
  return
 lease,ref,action=held_lease
 raw_one(case_id,case,"after_case_release",lease,action,"released_holder",expected_status=1,object_gone=ref()is None)
def observe_case(case_id,c):
 row={"case_id":case_id,"case":c};root=x=y=fn=seed=None
 try:
  if c["kind"]in("permute","transpose"):
   x=ones(c["shape"],requires_grad=True)
   y=x.permute(tuple(c["axes"]))if c["kind"]=="permute"else x.transpose(c["dim0"],c["dim1"])
  else:
   root=ones((16,),requires_grad=True)
   x=root.as_strided((4,),(1,),c["base_offset"])
   if c["offset_mode"]=="omitted":y=x.as_strided(tuple(c["shape"]),tuple(c["strides"]))
   else:y=x.as_strided(tuple(c["shape"]),tuple(c["strides"]),c["offset"])
  fn=y.grad_fn;m=y.metadata()
  row.update(kind="value",resolved_storage_offset=m.storage_offset_bytes//m.dtype.itemsize,before=metadata(fn))
  raw_action_axes(case_id,c,"before",fn)
  try:
   seed=ones(m.shape);y.backward(seed);row["backward"]={"kind":"value"}
  except Exception as e:row["backward"]={"kind":"error","error":err(e)}
  row["after_backward"]=metadata(fn);raw_action_axes(case_id,c,"after_backward",fn)
  ref=weakref.ref(y);handle=y._handle
  held[:]=[t for t in held if t is not y]
  del y
  evidence[-1]["deleted_output"]={"handle":handle,"python_object_gone":ref()is None}
  assert ref()is None,"held public output not actually deleted"
  row["after_output_reference_deleted"]=metadata(fn)
  raw_action_axes(case_id,c,"after_output_reference_deleted",fn)
 except Exception as e:row.update(kind="error",error=err(e))
 finally:root=x=y=fn=seed=None
 return row
report={"schema":"heptatorch.saved-view-parameter-native.r47.v1","status":"RUNNING","part_of_original3043":False,"original3043_passes_added":0,"reference":q["reference"],"reference_authority":q["reference_authority"],"plan":q["plan"],"controller":q["controller"],"source_index":q["source_index"],"native":q["native"],"cold_report":q["cold_report"],"binding":bound_fact,"client14":client14,"scope":"All58 original metadata observations, original strict comparison and reference functions unchanged. Separate144 raw action5/6 protocol checks:90 positive,30 explicitly unsupported low-kind10 transpose,6 wrong action,12 reserved words,6 released holder. Known optional-offset/low-transpose differences remain failures.","raw_query_plan":q["raw_query_plan"],"numeric_fallback":False,"Torch_executed":False}
try:
 session=L.TensorSession(q["native"]["path"],expected_sha256=q["native"]["sha256"],trace_directory=O/"native",timeout=30)
 wrap=session._wrap
 def traced_wrap(response,*,rankn=False):
  t=wrap(response,rankn=rankn);held.append(t);return t
 session._wrap=traced_wrap
 root=session.tensor(1.0,dtype=L.float32)
 collector=OWNER.Collector(session.native,O/"native"/"owners");collector.bind_root(root._handle)
 for i,(c,want)in enumerate(zip(plan["cases"],expected)):
  mark=len(held);ev={"case_id":i,"owner_before":collector.capture("case-"+str(i)+"-before")["record"],"frame_before":session.native._completed};evidence.append(ev)
  got=observe_case(i,c);rows.append(got);ds=diff(want,got)
  if ds:differences.append({"case_id":i,"case":c,"expected":want,"actual":got,"fields":ds})
  ev["owner_after"]=collector.capture("case-"+str(i)+"-after")["record"];ev["frame_after"]=session.native._completed
  release_since(mark);ev["owner_released"]=collector.capture("case-"+str(i)+"-released")["record"]
  raw_after_release(i,c)
  ev["matched"]=not ds
 release_since(0);report["audit_after_release"]=session.audit();report["owner_summary"]=collector.finish_after_release()
 session.close();report["native_terminal"]=terminal(O/"native"/"transport.json");report["replay"]=replay()
 assert len(children)==2 and len(rows)==58
 categories={name:{"expected":count,"observed":sum(x.get("category")==name for x in raw_checks),"matched":sum(x.get("category")==name and x["matched"]for x in raw_checks)}for name,count in raw_plan["counts"].items()}
 report["counts"]={"cases":58,"matched":58-len(differences),"mismatched":len(differences),"fields":sum(len(x["fields"])for x in differences),"raw_queries_expected":144,"raw_queries_observed":len(raw_checks),"raw_queries_matched":sum(x["matched"]for x in raw_checks),"raw_categories":categories}
 report["raw_query_status"]="PASS_RAW144"if len(raw_checks)==144 and all(x["matched"]for x in raw_checks)and all(x["observed"]==x["expected"]for x in categories.values())else"FAIL_RAW_QUERY_DIFFERENCES"
 report["status"]="PASS_NATIVE_SAVED_PARAMETER58_AND_RAW144"if not differences and report["raw_query_status"]=="PASS_RAW144"else"FAIL_NATIVE_SAVED_PARAMETER_DIFFERENCES"
except BaseException as e:report.update(status="FAIL_NATIVE_SAVED_PARAMETER_EXECUTION",failure=err(e),traceback=traceback.format_exc())
finally:
 if session is not None and not session.closed:
  try:session.close()
  except Exception as e:report["cleanup_failure"]=err(e)
report["actual_children"]=children
for name,data in(("OBSERVATIONS.json",rows),("DIFFERENCES.json",differences),("EVIDENCE.json",evidence),("RAW_ACTION5_ACTION6_QUERIES.json",raw_checks)):report[name]=put(O/name,data)
for e in list(watched.values()):read(e)
report["watched_inputs"]=watched
report["artifacts"]={str(p.relative_to(O)):dict(path=str(p),**pin(p.read_bytes()))for p in sorted(O.rglob("*"))if p.is_file()and p.name!="REPORT.json"}
rp=put(O/"REPORT.json",report)
print(json.dumps({"status":report["status"],"report":rp,"counts":report.get("counts"),"failure":report.get("failure")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_NATIVE_SAVED_PARAMETER58_AND_RAW144"else 1)
