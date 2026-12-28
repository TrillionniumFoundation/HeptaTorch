"""Differential lifecycle checks using exact client request/graph methods and a modeled transport."""
import gc,hashlib,importlib,json,pathlib,struct,sys,threading,types,weakref
P=pathlib.Path;ROOT=P(__file__).absolute().parents[1]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def load_package(name,path):
 p=types.ModuleType(name);p.__path__=[str(path)];sys.modules[name]=p
 return importlib.import_module(name+"._tensor"),importlib.import_module(name+"._native"),importlib.import_module(name+"._grad_mode")
def simulate(T,N,G,case):
 class Owner:
  _sync_native_graph_owners=T.TensorSession._sync_native_graph_owners
  _clear_native_graph_owners=T.TensorSession._clear_native_graph_owners
  _release_owned_public_reference=T.TensorSession._release_owned_public_reference
  @property
  def closed(self):return self.native.closed
 class Node:pass
 owner=Owner();owner._gate=threading.RLock();owner._grad_nodes=weakref.WeakValueDictionary();owner._native_graph_owners={};owner._syncing_graph_owners=False;owner._graph_sync_again=False;owner._closing_graph=False
 native=T._OwnedGraphNativeSession.__new__(T._OwnedGraphNativeSession);native._graph_owner=weakref.ref(owner);native._closed=False;owner.native=native
 class OrderedLock:
  def __init__(self):self.inner=threading.RLock()
  def __enter__(self):
   if native._graph_owner()is not None:assert owner._gate._is_owned(),"request transport before Session gate"
   self.inner.acquire();return self
  def __exit__(self,*a):self.inner.release()
 native._lock=OrderedLock()
 retain={};live={};nodes=[];finalizers=[];log=[];probes=[];modes=[];mutated=False;aborted=False
 old_exchange=N.NativeSession.exchange;old_abort=N.NativeSession._abort;old_mode=G.is_grad_enabled
 def exchange(self,body,*,expected_opcodes=None):
  nonlocal mutated
  assert self is native
  if self._graph_owner()is not None:assert owner._gate._is_owned(),"Session lock precedes transport"
  with self._lock:
   if self._closed:raise N.ProtocolError("native session is closed")
   body=bytes(body);magic=body[:8];count,length,version=struct.unpack_from("<3Q",body,8);assert length==len(body)
   cmds=[struct.unpack_from("<8Q",body,32+64*i)for i in range(count)]
   if expected_opcodes is not None:assert tuple(c[0]for c in cmds)==tuple(expected_opcodes)
   out=[]
   for c in cmds:
    op=c[0];value=1
    if op==96 and c[2]==7 and c[3]in(2,3):
     assert magic==b"HTINSP01"and count==1
     if c[3]==2:
      probes.append(c[1]);value=int(retain.get(c[1],False))
      if case.get("bad_probe"):value=2
     else:value=int(live.get(c[1],False))
    else:
     log.append(body.hex())
     if op==60130:
      modes.append(c[1]);value=c[1]
      if case.get("bad_disable")and c[1]==0:value=1
      if case.get("bad_restore")and c[1]==1:value=0
     elif op==41:
      live[c[1]]=False;retain[c[1]]=False
     elif op==92000:
      if case.get("live_error"):raise ValueError("modeled application error")
      if case.get("closed_error"):self._closed=True;raise N.ProtocolError("modeled transport abort")
      if case.get("drop"):
       for h in retain:retain[h]=False
       mutated=True
      if case.get("acquire"):
       for h in retain:retain[h]=True
       mutated=True
      if case.get("close_success"):self._closed=True
     else:assert False,("unexpected command",op)
    out.append(types.SimpleNamespace(opcode=op,value=value,payload=b""))
   return out
 def abort(self):
  nonlocal aborted
  self._closed=True;aborted=True
 N.NativeSession.exchange=exchange;N.NativeSession._abort=abort;G.is_grad_enabled=lambda:not case.get("no_grad",False)
 try:
  for k in range(case["nodes"]):
   h=((k+1)<<32)|(1<<24)|(k+1);n=Node();n._lease=h;n._identity=("owned-native-node",k+1);retain[h]=not case.get("acquire",False);live[h]=True;owner._grad_nodes[n._identity]=n
   if retain[h]:owner._native_graph_owners[n._identity]=n
   else:nodes.append(n)
   finalizers.append(weakref.finalize(n,T._release_native_graph_lease,weakref.ref(owner),h))
  n=None
  if case.get("orphan"):native._graph_owner=lambda:None
  error=None;value=None
  try:
   if case.get("invalid"):native.request([(92000,0,0,0,0,0,0,0,0)])
   elif case.get("direct"):value=native.exchange(N.encode_packet([(92000,)]),expected_opcodes=(92000,))[0].value
   else:value=native.command(92000).value
  except BaseException as e:error=dict(type=type(e).__name__,text=str(e))
  gc.collect()
  result=dict(value=value,error=error,closed=native.closed,closing=owner._closing_graph,retained=sorted(k[1]for k in owner._native_graph_owners),weak_nodes=sorted(k[1]for k in owner._grad_nodes),live={str(k):v for k,v in live.items()},native_retains={str(k):v for k,v in retain.items()},finalizers_alive=[f.alive for f in finalizers],public_and_mode_wire=log,mode_sequence=modes,aborted=aborted,mutated=mutated,sync_guard=owner._syncing_graph_owners)
  return result,len(probes)
 finally:
  native._closed=True;owner._closing_graph=True
  for f in finalizers:f.detach()
  owner._native_graph_owners.clear();nodes.clear();gc.collect()
  N.NativeSession.exchange=old_exchange;N.NativeSession._abort=old_abort;G.is_grad_enabled=old_mode
def main():
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=P,required=True);args=ap.parse_args()
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
 def guard(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("lifecycle model excludes native/process/network execution")
 sys.addaudithook(guard)
 H=json.loads((ROOT/"client-proposal-v1/HANDOFF.json").read_bytes());raw=P(H["report"]["path"]).read_bytes();assert pin(raw)=={k:H["report"][k]for k in("bytes","sha256")};R=json.loads(raw)
 parent=R["source_parent_index"];b=P(parent["path"]).read_bytes();assert pin(b)=={k:parent[k]for k in("bytes","sha256")};I=json.loads(b)
 cases=[dict(name="retained_"+str(n),nodes=n)for n in(0,1,2,16,128)]
 cases+=[dict(name=name,nodes=3,**flags)for name,flags in[
  ("direct",dict(direct=True)),("no_grad",dict(no_grad=True)),
  ("drop_finalizers",dict(drop=True)),("drop_finalizers_no_grad",dict(drop=True,no_grad=True)),
  ("acquire",dict(acquire=True)),("acquire_no_grad",dict(acquire=True,no_grad=True)),
  ("live_error",dict(live_error=True)),("closed_error",dict(closed_error=True)),
  ("close_success",dict(close_success=True)),("bad_probe",dict(bad_probe=True)),
  ("bad_disable",dict(no_grad=True,bad_disable=True)),("bad_restore",dict(no_grad=True,bad_restore=True)),
  ("invalid_before_wire",dict(invalid=True)),("orphan_owner",dict(orphan=True)),
  ("direct_no_grad",dict(direct=True,no_grad=True))]]
 results=[];negative=[];modules=[]
 for group in("client14","canonical_client14"):
  for rows in(I[group],R["client_files"][group]):
   assert len(rows)==14
   for e in rows.values():assert pin(P(e["path"]).read_bytes())=={k:e[k]for k in("bytes","sha256")}
  old=load_package("baseline_"+group,P(I[group]["heptatorch/__init__.py"]["path"]).parent)
  new=load_package("corrected_"+group,P(R["client_files"][group]["heptatorch/__init__.py"]["path"]).parent)
  modules.extend([old,new])
  for c in cases:
   a,pa=simulate(*old,c);b,pb=simulate(*new,c)
   assert a==b,(group,c["name"],a,b)
   assert pb<=pa,(group,c["name"],pa,pb)
   if c["name"].startswith("retained_"):assert pa==2*c["nodes"]and pb==c["nodes"]
   if c["name"]=="no_grad":assert pa==4*c["nodes"]and pb==3*c["nodes"]
   if c["name"].startswith("direct"):assert pa==pb
   assert not b["sync_guard"]
   results.append(dict(role=group,case=c,all_final_owner_and_lifecycle_states_equal=True,all_application_and_grad_mode_wire_equal=True,before_probes=pa,after_probes=pb,result=b))
  T,N,G=new;original=T._OwnedGraphNativeSession.request
  def missing_closed_cleanup(self,commands):
   owner=self._graph_owner()
   if owner is None:return N.NativeSession.request(self,commands)
   with owner._gate:return N.NativeSession.request(self,commands)
  T._OwnedGraphNativeSession.request=missing_closed_cleanup
  try:
   c=dict(name="mutant_missing_closed_cleanup",nodes=3,no_grad=True,bad_restore=True)
   wanted,_=simulate(*old,c);got,_=simulate(*new,c);assert wanted!=got
   negative.append(dict(role=group,mutation="remove outer closed-error cleanup",rejected=True,expected=wanted,actual=got))
  finally:T._OwnedGraphNativeSession.request=original
  def missing_gate(self,commands):return N.NativeSession.request(self,commands)
  T._OwnedGraphNativeSession.request=missing_gate
  try:
   c=dict(name="mutant_missing_request_gate",nodes=3,no_grad=True)
   wanted,_=simulate(*old,c);got,_=simulate(*new,c)
   assert wanted!=got and got["error"]==dict(type="AssertionError",text="request transport before Session gate")
   negative.append(dict(role=group,mutation="remove request Session gate",rejected=True,expected=wanted,actual=got))
  finally:T._OwnedGraphNativeSession.request=original
 out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
 proof=enc(dict(schema="r47.graph-owner-request-sync.lifecycle-model-proof.v1",cases=results,negative_controls=negative,model_transport=True,native_executed=False))
 pp=out/"COMPLETE_PROOF.json";pp.write_bytes(proof);assert pp.read_bytes()==proof
 report=dict(schema="r47.graph-owner-request-sync.lifecycle-model.v1",status="PASS_DIFFERENTIAL_CLIENT_LIFECYCLE_MODEL",comparison_count=len(results),negative_controls=[{k:v for k,v in x.items()if k not in("expected","actual")}for x in negative],before_probes=sum(x["before_probes"]for x in results),after_probes=sum(x["after_probes"]for x in results),all_application_grad_mode_and_finalizer_effects_equal=True,all_owner_final_states_equal=True,original_per_frame_sync_unchanged=True,exact_original_client_methods_used=True,transport_modeled=True,native_executed=False,Torch_executed=False,compiler_executed=False,native_equivalence_not_yet_qualified=True,proof=dict(path=str(pp),**pin(proof)))
 rb=enc(report);rp=out/"REPORT.json";rp.write_bytes(rb);assert rp.read_bytes()==rb
 h=enc(dict(status=report["status"],report=dict(path=str(rp),**pin(rb)),actual_native=None));hp=out/"HANDOFF.json";hp.write_bytes(h);print(json.dumps(dict(status=report["status"],handoff=dict(path=str(hp),**pin(h))),sort_keys=True),flush=True)
if __name__=="__main__":raise SystemExit(main())
