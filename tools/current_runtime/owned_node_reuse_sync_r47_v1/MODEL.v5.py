"""Owned Node reuse synchronization: exact client methods, modeled wire, full lifecycle states."""
import ast,base64,gc,hashlib,importlib,json,os,pathlib,resource,signal,struct,sys,threading,time,types,weakref,zlib
P=pathlib.Path
ROOT=P(__file__).absolute().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=P(p);assert not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 b=p.read_bytes()
 if e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
def package(name,path):
 p=types.ModuleType(name);p.__path__=[str(x)for x in path]if isinstance(path,(list,tuple))else[str(path)];sys.modules[name]=p
 return tuple(importlib.import_module(name+"."+n)for n in("_tensor","_native","_grad_mode"))
def cases_original():
 out=[dict(name="retained_"+str(n),nodes=n)for n in(0,1,2,16,128)]
 out+=[dict(name=name,nodes=3,**flags)for name,flags in[
 ("direct",dict(direct=True)),("no_grad",dict(no_grad=True)),("drop_finalizers",dict(drop=True)),("drop_finalizers_no_grad",dict(drop=True,no_grad=True)),
 ("acquire",dict(acquire=True)),("acquire_no_grad",dict(acquire=True,no_grad=True)),("live_error",dict(live_error=True)),("closed_error",dict(closed_error=True)),
 ("close_success",dict(close_success=True)),("bad_probe",dict(bad_probe=True)),("bad_disable",dict(no_grad=True,bad_disable=True)),("bad_restore",dict(no_grad=True,bad_restore=True)),
 ("invalid_before_wire",dict(invalid=True)),("orphan_owner",dict(orphan=True)),("direct_no_grad",dict(direct=True,no_grad=True))]]
 assert len(out)==20
 return out
def simulate_node(T,N,G,case):
 class Owner:
  _sync_native_graph_owners=T.TensorSession._sync_native_graph_owners
  _clear_native_graph_owners=T.TensorSession._clear_native_graph_owners
  _release_owned_public_reference=T.TensorSession._release_owned_public_reference
  @property
  def closed(self):return self.native.closed
 owner=Owner();owner._gate=threading.RLock();owner._grad_nodes=weakref.WeakValueDictionary();owner._native_graph_owners={};owner._syncing_graph_owners=False;owner._graph_sync_again=False;owner._closing_graph=False
 native=T._OwnedGraphNativeSession.__new__(T._OwnedGraphNativeSession);native._graph_owner=weakref.ref(owner);native._closed=False;owner.native=native
 class OrderedLock:
  def __init__(self):self.inner=threading.RLock()
  def __enter__(self):
   assert owner._gate._is_owned(),"Session gate before native transport"
   self.inner.acquire();return self
  def __exit__(self,*args):self.inner.release()
 native._lock=OrderedLock()
 def handle(n):return(n<<32)|(1<<24)|n
 code=case.get("code",25);kind=63324 if code in(47,48)else 0 if code==49 else 64162
 arity=case.get("arity",1);m0=0;m1=(1<<56)if code==47 else 0
 desc=(code,kind,64162);saved=(m0,m1)if kind==63324 else None
 leases={};live={};external={};kept=[];finalizers=[];probes=[];public=[];released=[];modes=[];aborted=False;oldnode=None
 old_exchange=N.NativeSession.exchange;old_abort=N.NativeSession._abort;old_mode=G.is_grad_enabled
 def make(logical,lease,nodecode=25,description=None,logicalarity=1,words=None,hold=True):
  n=getattr(T,"_OWNED_GRAD_NODE_TYPES",T._GRAD_NODE_TYPES)[nodecode](("owned-native-node",logical),description or(25,64162,64162),_key=T._TOKEN,_session=owner,_lease=lease,_arity=logicalarity,_saved_words=words)
  owner._grad_nodes[n._identity]=n;leases[lease]=logical;live[lease]=True;external[logical]=bool(hold)
  if hold:owner._native_graph_owners[n._identity]=n
  else:kept.append(n)
  finalizers.append(n._finalizer)
  return n
 if case.get("reuse"):
  oldnode=make(1,handle(1),code,desc,None if arity==(1<<64)-1 else arity,saved,not case.get("not_retained",False))
  change=case.get("mismatch")
  if change=="type":
   oldnode._finalizer.detach();owner._native_graph_owners.clear();owner._grad_nodes.clear();kept.clear();oldnode=make(1,handle(1),8,(8,64162,64162),1,None,True)
  elif change=="description":object.__setattr__(oldnode,"_description",(code,kind,64163))
  elif change=="arity":object.__setattr__(oldnode,"_arity",0 if arity!=0 else 1)
  elif change=="saved":object.__setattr__(oldnode,"_mean_metadata_words",(1,0))
 for i in range(case.get("extra_nodes",0)):make(100+i,handle(10+i))
 next_lease=handle(1001);leases[next_lease]=1;live[next_lease]=True;external.setdefault(1,True)
 words=[2,next_lease,1027,1027,1,kind,64162,arity,m0,m1]
 malformed=case.get("malformed")
 if malformed in("abi","lease","node","birth","logical","provenance","kind","arity","metadata"):
  idx={"abi":0,"lease":1,"node":2,"birth":3,"logical":4,"provenance":6,"kind":5,"arity":7,"metadata":8}[malformed]
  words[idx]=3 if malformed in("abi","arity")else 1 if malformed=="metadata"else 0
 payload=struct.pack("<10Q",*words)
 if malformed=="length":payload=payload[:-1]
 if malformed=="unknown":code=999
 if malformed=="empty":code=0;payload=b""
 if malformed=="empty_payload":code=0
 def exchange(self,body,*,expected_opcodes=None):
  nonlocal aborted
  assert self is native and owner._gate._is_owned()
  with self._lock:
   if self._closed:raise N.ProtocolError("native session is closed")
   body=bytes(body);count,length,version=struct.unpack_from("<3Q",body,8)
   assert length==len(body)and version==int(body[:8]!=b"HTORCH03")
   commands=[struct.unpack_from("<8Q",body,32+64*i)for i in range(count)]
   if expected_opcodes is not None:assert tuple(c[0]for c in commands)==tuple(expected_opcodes)
   out=[]
   for c in commands:
    op=c[0];value=1;result_payload=b""
    if op==96 and c[2]==7 and c[3]in(2,3):
     assert count==1
     probes.append([c[1],c[3]])
     value=int(live.get(c[1],False)and(external.get(leases.get(c[1]),False)if c[3]==2 else True))
     if case.get("bad_probe")and c[3]==2:value=2
    else:
     public.append(body.hex())
     if op==60130:value=c[1];modes.append(value)
     elif op==92001:
      if case.get("public_error"):raise ValueError("modeled application error")
      if case.get("public_closed"):self._closed=True;raise N.ProtocolError("modeled transport abort")
      if case.get("drop_at_public"):
       for logical in external:external[logical]=False
      value=code;result_payload=payload
     elif op==41:
      if case.get("release_error")and c[1]==next_lease:raise ValueError("modeled release error")
      if case.get("release_closed")and c[1]==next_lease:self._closed=True;raise N.ProtocolError("modeled release abort")
      assert live.get(c[1],False),("double release",c[1])
      live[c[1]]=False;released.append(c[1])
      if case.get("drop_on_release")and c[1]==next_lease:
       for logical in external:external[logical]=False
     else:raise AssertionError(("unexpected public command",c))
    out.append(types.SimpleNamespace(opcode=op,value=value,payload=result_payload))
   return out
 def abort(self):
  nonlocal aborted
  self._closed=True;aborted=True
 N.NativeSession.exchange=exchange;N.NativeSession._abort=abort;G.is_grad_enabled=lambda:not case.get("no_grad",False)
 result=None;error=None
 def snapshot():
  return dict(closed=native.closed,closing=owner._closing_graph,weak_nodes=sorted(k[1]for k in owner._grad_nodes),retained=sorted(k[1]for k in owner._native_graph_owners),
   live={str(k):v for k,v in sorted(live.items())},external={str(k):v for k,v in sorted(external.items())},
   public_and_mode_wire=list(public),released=list(released),mode_sequence=list(modes),aborted=aborted,guard=owner._syncing_graph_owners,finalizers_alive=[f.alive for f in finalizers])
 try:
  try:
   with owner._gate:
    row=native.command(92001)
    result=T._native_owned_grad_node(owner,row)
    if result is not None and result._finalizer not in finalizers:finalizers.append(result._finalizer)
  except BaseException as exc:error=dict(type=type(exc).__name__,text=str(exc))
  before_drop=snapshot()
  returned=None if result is None else dict(identity=result._identity,description=result._description,arity=result._arity,saved=result._mean_metadata_words,lease=result._lease,name=result.name(),same_cached=(result is oldnode))
  if case.get("collect_returned"):
   result=None;oldnode=None;kept.clear();gc.collect()
  after_drop=snapshot()
  return dict(error=error,returned=returned,before_drop=before_drop,after_drop=after_drop),probes
 finally:
  native._closed=True;owner._closing_graph=True
  for f in finalizers:f.detach()
  for n in list(owner._grad_nodes.values()):
   if n._finalizer is not None:n._finalizer.detach()
  owner._native_graph_owners.clear();kept.clear();result=None;oldnode=None
  N.NativeSession.exchange=old_exchange;N.NativeSession._abort=old_abort;G.is_grad_enabled=old_mode
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(45)
 started=time.monotonic_ns();cpu=time.process_time_ns()
 def guard(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("model excludes subprocess/native/network execution")
 sys.addaudithook(guard)
 spec_raw=read(ROOT/"SPEC.json");spec=json.loads(spec_raw)
 packed_source=read(ROOT/"CLIENT28.json.zlib.b64",spec["source_archive"]["file"]);packed=base64.b64decode(packed_source.strip(),validate=True)
 assert pin(packed)==spec["source_archive"]["packed"]
 z=zlib.decompressobj();decoded=z.decompress(packed)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==spec["source_archive"]["decoded"]
 clients=json.loads(decoded);original_raw=read(ROOT/"GRAPH_MODEL.original.py",spec["original_graph_model"])
 original=types.ModuleType("original_graph_model");original.__file__=str(ROOT/"GRAPH_MODEL.original.py");exec(compile(original_raw,original.__file__,"exec"),original.__dict__)
 output=ROOT/"actual-v5";output.mkdir(exist_ok=False)
 modules={};physical=[]
 for role,files in clients["groups"].items():
  assert len(files)==14
  projection=spec["clients"][role];a=projection["whole_before_utf8"];b=projection["whole_after_utf8"];current=a
  assert pin(a.encode())==projection["before"]and pin(b.encode())==projection["after"]
  for e in projection["edits"]:
   assert current.encode()[e["offset"]:e["offset"]+len(e["before"].encode())]==e["before"].encode()
   assert current.count(e["before"])==e["count"]
   current=current[:e["offset"]]+e["after"]+current[e["offset"]+len(e["before"]):]
  assert current==b
  for e in reversed(projection["edits"]):
   assert current[e["offset"]:e["offset"]+len(e["after"])]==e["after"]
   current=current[:e["offset"]]+e["before"]+current[e["offset"]+len(e["after"]):]
  assert current==a
  for revision in("before","after"):
   base=ROOT/"actual-v4"/"modules"/revision/role
   directory=ROOT/"modules-addendum-v1"/role if revision=="after"and role=="client14"else base
   for rel,e in files.items():
    raw=e["whole_utf8"].encode();assert pin(raw)=={k:e["file"][k]for k in("bytes","sha256")}
    if rel=="heptatorch/_tensor.py":
     assert raw==a.encode();raw=(a if revision=="before"else b).encode()
    chosen=directory/rel
    if not chosen.is_file():chosen=base/rel
    present=read(chosen,pin(raw));assert present==raw
    ast.parse(present);compile(present,str(chosen),"exec")
    physical.append(dict(path=str(chosen),**pin(present)))
   modules[(role,revision)]=package("node_sync_"+revision+"_"+role,[directory/"heptatorch",base/"heptatorch"])
  old_defs=ast.parse(a);new_defs=ast.parse(b)
  def find(top,name):
   return next(n for n in top.body if getattr(n,"name",None)==name)
  for name in("_OwnedGraphNativeSession","TensorSession","_NativeGradNode","_release_native_graph_lease","AccumulateGrad"):
   assert ast.dump(find(old_defs,name),include_attributes=False)==ast.dump(find(new_defs,name),include_attributes=False),name
 del old_defs,new_defs
 prior=[];results=[];negative=[]
 cases=[]
 for reuse in(False,True):
  for n in(0,1,2,16):
   for nograd in(False,True):cases.append(dict(name=("reuse"if reuse else"new")+"_"+str(n)+("_no_grad"if nograd else""),reuse=reuse,extra_nodes=n,no_grad=nograd))
 for code in(1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,47,48):
  for reuse in(False,True):cases.append(dict(name="class_"+str(code)+("_reuse"if reuse else"_new"),code=code,reuse=reuse))
 cases.append(dict(name="accumulator_reuse",code=49,reuse=True))
 for arity in(0,2,(1<<64)-1):cases.append(dict(name="arity_"+str(arity),arity=arity,reuse=True))
 for change in("type","description","arity","saved"):cases.append(dict(name="mismatch_"+change,reuse=True,mismatch=change,code=48 if change=="saved"else 25))
 for bad in("abi","lease","node","birth","logical","provenance","kind","arity","metadata","length","unknown","empty","empty_payload"):
  cases.append(dict(name="malformed_"+bad,reuse=True,malformed=bad))
 for flag in("not_retained","drop_at_public","drop_on_release","release_error","release_closed","public_error","public_closed","bad_probe"):
  for nograd in(False,True):cases.append(dict(name=flag+("_no_grad"if nograd else""),reuse=True,extra_nodes=3,collect_returned=True,no_grad=nograd,**{flag:True}))
 cases.extend([dict(name="new_bad_probe",bad_probe=True),dict(name="new_collect_retained",collect_returned=True),dict(name="reuse_collect_unretained",reuse=True,not_retained=True,collect_returned=True)])
 for role in clients["groups"]:
  before=modules[(role,"before")];after=modules[(role,"after")]
  print(json.dumps(dict(phase="original40",role=role,cpu_seconds=time.process_time_ns()/1e9)),flush=True)
  for case in cases_original():
   a,pa=original.simulate(*before,case);b,pb=original.simulate(*after,case)
   assert a==b and pa==pb,(role,case["name"],a,b,pa,pb)
   prior.append(dict(role=role,case=case,before_probes=pa,after_probes=pb,all_states_equal=True,result=b))
  for case in cases:
   print(json.dumps(dict(phase="dedicated_node",role=role,case=case["name"],cpu_seconds=time.process_time_ns()/1e9)),flush=True)
   a,pa=simulate_node(*before,case);b,pb=simulate_node(*after,case)
   assert a==b,(role,case,a,b)
   expect_error=bool(case.get("mismatch")or(case.get("malformed")and case["malformed"]!="empty")or any(case.get(k)for k in("release_error","release_closed","public_error","public_closed","bad_probe")))
   assert bool(a["error"])==expect_error,(role,case,"unexpected success or error",a)
   assert len(pb)<=len(pa),(role,case,len(pa),len(pb))
   if case["name"].startswith("reuse_")and not case.get("collect_returned"):
    assert len(pa)-len(pb)==case["extra_nodes"]+1,(role,case,pa,pb)
   if case["name"].startswith("new_"):assert pa==pb,(role,case,pa,pb)
   results.append(dict(role=role,case=case,all_final_states_and_public_wire_equal=True,before_probes=pa,after_probes=pb,result=b))
  gc.collect()
  print(json.dumps(dict(phase="negative_controls",role=role,cpu_seconds=time.process_time_ns()/1e9)),flush=True)
  T,N,G=after;original_helper=T._native_owned_grad_node;whole=spec["clients"][role]["whole_after_utf8"]
  node=next(n for n in ast.parse(whole).body if isinstance(n,ast.FunctionDef)and n.name=="_native_owned_grad_node")
  lines=whole.splitlines(keepends=True);helper="".join(lines[node.lineno-1:node.end_lineno])
  mutants=[
   ("skip_new_node_sync",helper.replace("        if retained:\n            session._sync_native_graph_owners()\n",""),dict(name="new_node_retention",collect_returned=True)),
   ("omit_redundant_lease_release",helper.replace("            session._release_owned_public_reference(lease)","            pass"),dict(name="reuse_lease_release",reuse=True)),
  ]
  for name,code,case in mutants:
   assert code!=helper
   try:
    exec(compile(code,"<negative-control:"+name+">","exec"),T.__dict__)
    wanted,_=simulate_node(*before,case);got,_=simulate_node(*after,case)
    assert wanted!=got,("negative control not rejected",role,name)
    negative.append(dict(role=role,mutation=name,rejected=True,expected=wanted,actual=got))
   finally:T._native_owned_grad_node=original_helper
 proof=put(output/"COMPLETE_PROOF.json",dict(schema="r47.owned-node-reuse-sync.complete-model-proof.v1",original40_cases=prior,node_cases=results,negative_controls=negative))
 report=dict(schema="r47.owned-node-reuse-sync.model.v1",status="PASS_EXACT_CLIENT_METHOD_LIFECYCLE_DIFFERENTIAL_ONLY",spec=pin(spec_raw),
 original40_comparisons=len(prior),dedicated_node_comparisons=len(results),negative_controls=len(negative),new_node_cases_sync_preserved=True,
 all_original_public_frames_and_final_lifecycle_states_equal=True,all26_other_modules_unchanged=True,full_original_per_frame_class_unchanged=True,
 before_node_probe_count=sum(len(x["before_probes"])for x in results),after_node_probe_count=sum(len(x["after_probes"])for x in results),
 actual_transport_modeled=True,native_executed=False,torch_executed=False,compiler_executed=False,source_admission=None,new_native_qualification=None,
 resource=dict(cpu_seconds=30,address_space_bytes=536870912,wall_alarm_seconds=45),elapsed_seconds=(time.monotonic_ns()-started)/1e9,cpu_seconds=(time.process_time_ns()-cpu)/1e9,
 original_module_files=28,physical_modules=physical,complete_proof=proof)
 record=put(output/"REPORT.json",report);handoff=put(output/"HANDOFF.json",dict(status=report["status"],report=record,proof=proof,actual_native=None))
 print(json.dumps(dict(status=report["status"],report=record,handoff=handoff),sort_keys=True),flush=True)
if __name__=="__main__":main()
