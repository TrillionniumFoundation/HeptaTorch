"""Fixed 3043-case cast/autograd observations through native HIA; no numerical fallback."""
import ast,base64,hashlib,json,math,os,stat,struct,sys,traceback,types,warnings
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


raw=sys.stdin.buffer.read();q=json.loads(raw)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
assert read(q["worker"])==Path(__file__).read_bytes()
bridge=types.ModuleType("_original3043_same_run_ci_bridge");bridge.__file__=q["bridge"]["path"]
exec(compile(read(q["bridge"]),bridge.__file__,"exec",dont_inherit=True,optimize=0),bridge.__dict__)
globals().update(bridge.prepare_worker(q,read,authority,Path(__file__).read_bytes()))
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"REQUEST.raw.json",raw)
put(O/"CI_EXECUTION_BINDING.json",ci_execution_binding)
reference_code=read(q["fixed_reference_controller"]).decode();comparer_code=read(q["strict_comparer"]).decode()
batch_size=128;expected_native_sessions=(len(plan["cases"])+batch_size-1)//batch_size
children=[]
def audit(event,args):
 if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("no external numerical fallback")
 if event=="subprocess.Popen":
  assert len(children)<2*expected_native_sessions and args[0]==q["native"]["path"]and list(args[1])==[q["native"]["path"]]
  assert args[2]is None and args[3]=={"PATH":""}
  children.append(dict(executable=args[0],argv=list(args[1]),cwd=args[2],env=args[3]))
 if event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("no extra process or network execution")
sys.addaudithook(audit);sys.path.insert(0,q["client_root"])
import heptatorch as L
op=q["owner_dependencies"]["observer"];OWNER=types.ModuleType("rankn_to_original_owner");OWNER.__file__=op["path"];exec(compile(read(op),op["path"],"exec"),OWNER.__dict__)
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

functions={n:original_function(reference_code,n)for n in("need","atom","scalar","error","warnrows","observe")}
strict_body=original_function(comparer_code,"diff")
for s in functions.values():exec(compile(s,q["fixed_reference_controller"]["path"],"exec"),globals())
exec(compile(strict_body,q["strict_comparer"]["path"],"exec"),globals())
exec(compile(read(q["common"]),q["common"]["path"],"exec"),globals())
class NativeAPI:
 def dtype(self,name):return getattr(L,name)
 def memory_format(self,name):return getattr(L,name)
 def no_grad(self):return L.no_grad()
 def is_tensor(self,v):return isinstance(v,L.Tensor)
 def option_text(self,v):return str(v)
 def source(self,c):
  root=session.from_bytes(bytes.fromhex(c["raw_hex"]),tuple(c["base_shape"]),dtype=self.dtype(c["source"]),requires_grad=c["requires_grad"])
  x=root
  if c["as_strided"]is not None:
   a=c["as_strided"];x=x.as_strided(tuple(a["shape"]),tuple(a["strides"]),a["offset"])
  elif c["permutation"]!=list(range(c["rank"])):x=x.permute(tuple(c["permutation"]))
  return root,x
 def seed(self,a):
  return session.from_bytes(bytes.fromhex(a["seed_raw_hex"]),tuple(a["seed_shape"]),dtype=self.dtype(a["seed_dtype"]))
 def snapshot(self,x):
  m=x.metadata()
  return {"dtype":"torch."+m.dtype.name,"shape":list(m.shape),"strides":list(m.strides),"requires_grad":bool(m.requires_grad),"is_leaf":bool(m.is_leaf),"version":m.version,"storage_offset":m.storage_offset_bytes//m.dtype.itemsize,"raw_hex":x.to_bytes().hex()}
 def shared_storage(self,x,y):return x.metadata().storage_id==y.metadata().storage_id
 def checkpoint(self,case_id,label):
  result=collector.capture("case-"+str(case_id)+"-"+label)["record"]
  checkpoints.append({"case_id":case_id,"label":label,"owner":result,"frame":session.native._completed})

api=NativeAPI();L.set_warn_always(True);assert L.is_warn_always_enabled() is True
put(O/"ORIGINAL_FUNCTION_CUSTODY.json",{"fixed_reference_controller":q["fixed_reference_controller"],"functions":functions,"strict_comparer":q["strict_comparer"],"whole_original_diff":strict_body,"whole_common":read(q["common"]).decode(),"original_native_worker":q["original_worker"],"unchanged_owner_functions":{n:original_function(oldworker.decode(),n)for n in("terminal","replay","release_since","open_batch","close_batch")},"numeric_fallback":False,"numeric_or_diagnostic_normalization":False})
observations=[];differences=[];evidence=[];batches=[];checkpoints=[];held=[];session=collector=None;batch_root=None
counts={"cases":len(plan["cases"]),"observed":0,"matched":0,"mismatched":0,"fields":0,"values":0,"errors":0}
report={"schema":"heptatorch.cast-autograd-native.r46.v1","status":"RUNNING","purpose":q["purpose"],"reference":q["reference"],"reference_authority":q["reference_authority"],"source_index":q["source_index"],"static_binding":bound_fact,"cold_report":q["cold_report"],"native":q["native"],"client_kind":q["client_kind"],"client14":client14,"client_overlay":client_overlay_fact,"plan":q["plan"],"common":q["common"],"strict_comparer":q["strict_comparer"],"counts":counts,"batches":batches,"batch_size":batch_size,"expected_native_sessions":expected_native_sessions,"Python_numerical_fallback":False,"Torch_executed":False,"SOURCE_admission":False,"full_PyTorch_qualification":False,"upstream_original_pass_count":None,"scope":plan["scope"]}
def release_since(mark):
 for t in reversed(held[mark:]):
  if not t._released:t.release()
def open_batch(label):
 global session,collector,held,batch_root
 assert session is None and collector is None
 held=[];batch_root=O/"batches"/("%04d"%len(batches))
 session=L.TensorSession(q["native"]["path"],expected_sha256=q["native"]["sha256"],trace_directory=batch_root/"native",timeout=30)
 wrap=session._wrap
 def traced_wrap(response,*,rankn=False):
  t=wrap(response,rankn=rankn);held.append(t);return t
 session._wrap=traced_wrap
 root=session.tensor(1.0,dtype=L.float32);collector=OWNER.Collector(session.native,batch_root/"native"/"owners");collector.bind_root(root._handle)
 batches.append(dict(index=len(batches),label=label,root=str(batch_root),first_child=len(children)-1,status="RUNNING"))
def close_batch():
 global session,collector
 release_since(0);r=batches[-1];r["audit_after_release"]=session.audit();r["owner_summary"]=collector.finish_after_release();session.close()
 r["native_terminal"]=terminal(batch_root/"native"/"transport.json");r["replay"]=replay()
 assert len(children)==r["first_child"]+2
 r["status"]="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY";session=collector=None

try:
 for c,want in zip(plan["cases"],expected):
  if session is None:open_batch("case-"+str(c["id"]))
  mark=len(held);label="case-"+str(c["id"]);owner_before=collector.capture(label+"-before")["record"];first=session.native._completed
  got=observe_case(c,api);last=session.native._completed;owner_after=collector.capture(label+"-after")["record"]
  release_since(mark);owner_release=collector.capture(label+"-released")["record"]
  ds=diff(want,got);observations.append(got)
  if ds:differences.append({"case":c,"fields":ds,"expected":want,"actual":got})
  counts["observed"]+=1;counts["matched"if not ds else"mismatched"]+=1;counts["fields"]+=len(ds);counts["values"if got["kind"]=="value"else"errors"]+=1
  evidence.append({"case_id":c["id"],"owner_before":owner_before,"owner_after":owner_after,"owner_released":owner_release,"frames":{"start":first,"end":last},"matched":not ds})
  if (c["id"]+1)%batch_size==0 or c["id"]+1==len(expected):
   close_batch();print(json.dumps({"stage":"batch_complete","batch":len(batches),"observed":counts["observed"],"matched":counts["matched"],"mismatched":counts["mismatched"]},sort_keys=True),flush=True)
 assert session is None and collector is None and len(batches)==expected_native_sessions and len(children)==2*expected_native_sessions
 assert all(b["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"for b in batches)
 assert counts["observed"]==counts["cases"]==3043
 report["status"]="PASS_NATIVE_CAST_AUTOGRAD_3043"if counts["mismatched"]==0 else"FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES"
except BaseException as exc:report.update(status="FAIL_NATIVE_CAST_AUTOGRAD_EXECUTION",failure=error(exc),traceback=traceback.format_exc())
finally:
 if session is not None and not session.closed:
  try:session.close()
  except Exception as exc:report["cleanup_failure"]=error(exc)
report["actual_children"]=children;report["observations"]=put(O/"OBSERVATIONS.json",observations);report["differences"]=put(O/"DIFFERENCES.json",differences);report["evidence"]=put(O/"EVIDENCE.json",evidence);report["autograd_owner_checkpoints"]=put(O/"AUTOGRAD_OWNER_CHECKPOINTS.json",checkpoints)
assert not[n for n in sys.modules if n in("torch","numpy")or n.startswith(("torch.","numpy."))]
for e in list(watched.values()):read(e)
report["watched_inputs"]=watched;report["artifacts"]={str(p.relative_to(O)):dict(path=str(p),**pin(p.read_bytes()))for p in sorted(O.rglob("*"))if p.is_file()and p.name!="REPORT.json"}
rp=put(O/"REPORT.json",report)
print(json.dumps({"status":report["status"],"report":rp,"counts":counts,"failure":report.get("failure")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_NATIVE_CAST_AUTOGRAD_3043"else 1)
