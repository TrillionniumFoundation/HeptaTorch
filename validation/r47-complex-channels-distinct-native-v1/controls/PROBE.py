"""Distinct batch/channel complex layout diagnostic with independently checked dyadic oracle."""
import gc,hashlib,json,os,resource,signal,sys,time,traceback,warnings
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CPU,(60,60))
def alarm(s,f):raise TimeoutError("90-second diagnostic bound")
signal.signal(signal.SIGALRM,alarm);signal.alarm(90)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,x):
 b=x if isinstance(x,bytes)else enc(x)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
raw=Path(sys.argv[1]).read_bytes();assert pin(raw)["sha256"]==sys.argv[2];q=json.loads(raw)
out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=False);WATCH={};children=[];rows=[];transports=[];error=None
def read(e):
 b=Path(e["path"]).read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")};WATCH[e["path"]]=pin(b);return b
read(q["source_index"]);read(q["native"]);examples=json.loads(read(q["examples"]))
assert [r["case"]["id"]for r in examples]==[9910003,9910004]
oracle_ns={};exec(compile(read(q["analytic_oracle"]),q["analytic_oracle"]["path"],"exec"),oracle_ns)
oracle_review=oracle_ns["verify"](examples)
for members in q["clients"].values():
 assert len(members)==14
 for e in members.values():read(e)
def audit(event,args):
 if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("numerical fallback forbidden")
 if event=="subprocess.Popen":
  assert len(children)<2 and args[0]==q["native"]["path"]and list(args[1])==[q["native"]["path"]]and args[2]is None and args[3]=={"PATH":""}
  children.append(dict(executable=args[0],argv=list(args[1]),cwd=args[2],env=args[3]))
 if event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("unlisted execution")
sys.addaudithook(audit)
def observe(fn):
 with warnings.catch_warnings(record=True)as ws:
  warnings.simplefilter("always")
  try:r=dict(kind="value",value=fn())
  except Exception as e:r=dict(kind="error",error=dict(type=type(e).__name__,message=str(e)))
  r["warnings"]=[dict(type=type(w.message).__name__,message=str(w.message))for w in ws];return r
def meta(x):
 m=x.metadata();return dict(dtype="torch."+m.dtype.name,shape=list(m.shape),strides=list(m.strides),requires_grad=bool(m.requires_grad),is_leaf=bool(m.is_leaf),version=m.version,storage_offset=m.storage_offset_bytes//m.dtype.itemsize)
def state(x):
 if x is None:return None
 return dict(metadata=observe(lambda:meta(x)),raw=observe(lambda:x.to_bytes().hex()))
def grad_state(x):
 g=x.grad
 return state(g)
def equal_snapshot(observed,expected):
 if observed is None:return expected is None
 if expected is None or observed["metadata"]["kind"]!="value"or observed["raw"]["kind"]!="value":return False
 actual=dict(observed["metadata"]["value"],raw_hex=observed["raw"]["value"])
 return actual==expected
start=time.monotonic();cpu=time.process_time()
try:
 for role,files in q["clients"].items():
  path=str(Path(files["heptatorch/__init__.py"]["path"]).parent.parent);sys.path.insert(0,path)
  import heptatorch as L
  session=L.TensorSession(q["native"]["path"],expected_sha256=q["native"]["sha256"],trace_directory=out/role,timeout=30)
  held=[];wrap=session._wrap
  def traced(response,*,rankn=False):
   t=wrap(response,rankn=rankn);held.append(t);return t
  session._wrap=traced
  try:
   for example in examples:
    c=example["case"];want=example["expected"];assert c["mutation"]is None and c["as_strided"]is None and c["permutation"]==list(range(c["rank"]))and not c["no_grad"]
    mark=len(held);row=dict(role=role,case_id=c["id"],backward=[])
    x=session.from_bytes(bytes.fromhex(c["raw_hex"]),tuple(c["base_shape"]),dtype=getattr(L,c["source"]),requires_grad=c["requires_grad"])
    row["input_before"]=state(x)
    y=None
    with warnings.catch_warnings(record=True)as ws:
     warnings.simplefilter("always")
     try:y=x.to(dtype=getattr(L,c["target"]),copy=c["copy"],memory_format=getattr(L,c["memory_format"]));row["forward_result"]=dict(kind="value")
     except Exception as e:row["forward_result"]=dict(kind="error",error=dict(type=type(e).__name__,message=str(e)))
     row["forward_result"]["warnings"]=[dict(type=type(w.message).__name__,message=str(w.message))for w in ws]
    if y is not None:
     row["output"]=state(y);row["forward_snapshot_matches_frozen"]=equal_snapshot(row["output"],want["forward"]["state"]["output"]["value"])
     for i,a in enumerate(c["backward"]):
      seed=session.from_bytes(bytes.fromhex(a["seed_raw_hex"]),tuple(a["seed_shape"]),dtype=getattr(L,a["seed_dtype"]))
      step=dict(index=i,retain_graph=a["retain_graph"],seed_before=state(seed))
      step["result"]=observe(lambda:y.backward(seed,retain_graph=a["retain_graph"]))
      step["gradient"]=observe(lambda:grad_state(x));step["input_after"]=state(x);step["output_after"]=state(y);step["seed_after"]=state(seed)
      step["input_output_seed_unchanged"]=step["input_after"]==row["input_before"]and step["output_after"]==row["output"]and step["seed_after"]==step["seed_before"]
      w=want["backward"][i]
      step["result_matches_frozen"]=step["result"]["kind"]==w["result"]["kind"]and(step["result"]["kind"]!="value"or step["result"]["value"]==w["result"]["value"])
      step["gradient_snapshot_matches_frozen"]=step["gradient"]["kind"]=="value"and equal_snapshot(step["gradient"]["value"],w["after"]["root_grad"]["value"])
      row["backward"].append(step)
    row["release_results"]=[]
    for t in reversed(held[mark:]):
     if not t._released:row["release_results"].append(observe(lambda:t.release()))
    rows.append(row)
   put(out/(role+"-audit.json"),observe(lambda:session.audit()))
  finally:session.close()
  t=json.loads((out/role/"transport.json").read_bytes());assert t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None and t["cleanup_errors"]==[]and t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0
  transports.append(t);sys.path.pop(0)
  for name in list(sys.modules):
   if name=="heptatorch"or name.startswith("heptatorch."):del sys.modules[name]
  del session,L;gc.collect()
 assert len(rows)==4 and len(children)==len(transports)==2
 for p,e in WATCH.items():assert pin(Path(p).read_bytes())==e
except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
steps=[s for r in rows for s in r["backward"]]
report=dict(schema="r47.complex-channels-distinct.additional-native-diagnostic.v1",status="PASS_DIAGNOSTIC_EXECUTION_ONLY"if error is None else"FAIL_DIAGNOSTIC_EXECUTION",observations=rows,inputs=q,children=children,transports=transports,error=error,elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,counts=dict(cases=len(rows),backward_steps=len(steps),forward_snapshot_matches=sum(r.get("forward_snapshot_matches_frozen",False)for r in rows),backward_result_matches=sum(s["result_matches_frozen"]for s in steps),gradient_snapshot_matches=sum(s["gradient_snapshot_matches_frozen"]for s in steps),input_output_seed_unchanged=sum(s["input_output_seed_unchanged"]for s in steps)),complete_original3043=False,whole_graph_observer_executed=False,Owner_capture_replay_executed=False,qualification=None,watched_inputs=WATCH,analytic_oracle=oracle_review,oracle_kind="Independent dyadic complex cast identity and per-step prefix-sum gradients, distinct N/C coordinates; complete Python struct replay checked against frozen V8-generated rows",limits=dict(cpu_seconds=60,wall_seconds=90,address_space_bytes=4294967296,cgroup_claimed=False))
rp=put(out/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp,counts=report["counts"],error=error,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
signal.alarm(0);raise SystemExit(0 if error is None else 1)
