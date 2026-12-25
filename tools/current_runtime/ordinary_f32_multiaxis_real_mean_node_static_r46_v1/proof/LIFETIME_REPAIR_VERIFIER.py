import ast
def trace(b):
 env={n:("parameter",i,t)for i,(n,t)in enumerate(b["params"])};events=[]
 for o in b["ops"]:
  args=tuple(env[n]for n in o["args"])
  if o["op"]=="const":v=("constant",o["type"],o["attrs"]["value"])
  elif o["op"]=="call":
   events.append({"function":o["attrs"]["function"],"arguments":args,"type":o["type"]});v=("opaque_return",len(events)-1,o["type"])
  else:v=(o["op"],o["type"],args,tuple(sorted(o["attrs"].items())))
  env[o["dst"]]=v
 t=b["term"];boundary={"kind":t["kind"]}
 if t["kind"]=="ret":boundary["values"]=[env[n]for n in t["values"]]
 else:
  if t["kind"]=="branch":boundary["condition"]=env[t["condition"]]
  boundary["edges"]=[{"destination":d,"values":[env[n]for n in a]}for d,a in t["edges"]]
 return{"whole_block":b["raw"],"parameters":b["params"],"ordered_events":events,"boundary":boundary}
def constants(b):return[o["attrs"]["value"]for o in b["ops"]if o["op"]=="const"]
def calls(b):return[o["attrs"]["function"]for o in b["ops"]if o["op"]=="call"]
def expression(b,n):
 ops={o["dst"]:o for o in b["ops"]};ps={x:("parameter",i,t)for i,(x,t)in enumerate(b["params"])}
 def go(x):
  if x in ps:return ps[x]
  o=ops[x]
  return("constant",o["attrs"]["value"])if o["op"]=="const"else(o["op"],o["attrs"].get("function"),tuple(go(a)for a in o["args"]))
 return go(n)
def funcs(t):
 out={}
 for n in ast.parse(t).body:
  if isinstance(n,ast.FunctionDef):out[n.name]=ast.get_source_segment(t,n)
  elif isinstance(n,ast.ClassDef):
   for f in n.body:
    if isinstance(f,ast.FunctionDef):out[n.name+"."+f.name]=ast.get_source_segment(t,f)
 return out
def verify(P,Base,bodies,changed,added,before,after,records,sigs):
 target="native_f32_owned_graph_query_r46_v1";helper="native_f32_graph_external_owner_r46_v1"
 assert set(changed)=={target}and set(added)=={helper}
 old=P.parse_whole(bodies[target]);new=P.parse_whole(changed[target]);h=P.parse_whole(added[helper])
 assert old["params"]==new["params"]and old["returns"]==new["returns"]and old["effects"]==new["effects"]
 assert new["entry"]=="life_query_entry"and h["entry"]=="life_owner_start"and len(h["blocks"])==15
 assert all(new["blocks"][n]["raw"]==b["raw"]for n,b in old["blocks"].items())
 assert new["blocks"]["life_query_entry"]["term"]["edges"][1][0]==old["entry"]
 allowed={"rankn_previous_public_node","dptr","r43_local_getw_scan3920v1_27","gradient_parent_at","graph_parent_at","graph_edge_enabled","native_softmin_protocol_public_count","terror"}
 assert set(f for b in h["blocks"].values()for f in calls(b))==allowed
 assert all(o["op"]in("const","call","compare.eq","compare.ne","compare.le","compare.lt","compare.ge","compare.gt","int.add.wrap","bool.and","bool.or","select")for b in h["blocks"].values()for o in b["ops"])
 b=h["blocks"]["life_owner_loop"];assert b["term"]["edges"][0][0]=="life_owner_scan"and b["term"]["edges"][1][0]=="life_owner_total"
 assert expression(b,b["term"]["condition"])==("compare.lt",None,(("parameter",4,"u64"),("parameter",3,"u64")))
 b=h["blocks"]["life_owner_next"];assert b["term"]["edges"][0][0]=="life_owner_loop";v=b["term"]["edges"][0][1]
 assert expression(b,v[4])==("int.add.wrap",None,(("parameter",4,"u64"),("constant",1)))
 for i in(0,1,2,3,5,6):assert expression(b,v[i])==("parameter",i,b["params"][i][1])
 b=h["blocks"]["life_owner_count"];assert calls(b)==["graph_edge_enabled"]and constants(b)==[0,1]and b["term"]["edges"][1][0]=="life_owner_bad"
 v=b["term"]["edges"][0][1]
 assert expression(b,v[5])==("int.add.wrap",None,(("parameter",5,"u64"),("constant",1)))
 assert expression(b,v[6])==("int.add.wrap",None,(("parameter",6,"u64"),("call","graph_edge_enabled",(("parameter",0,"mutbuf"),("parameter",4,"u64"),("constant",0)))))
 b=h["blocks"]["life_owner_target"];assert constants(b)==[576,304,0,1,8,4,65536]and b["term"]["edges"][0][0]=="life_owner_loop"
 v=b["term"]["edges"][0][1];assert expression(b,v[4])==("constant",1)and expression(b,v[5])==expression(b,v[6])==("constant",0)
 b=h["blocks"]["life_owner_scan"];assert calls(b)==["dptr","r43_local_getw_scan3920v1_27","r43_local_getw_scan3920v1_27"]and 304 in constants(b)and 63325 in constants(b)
 b=h["blocks"]["life_owner_lease"];assert calls(b)==["graph_parent_at"]and constants(b)==[0]and b["term"]["edges"][0][0]=="life_owner_count"
 assert expression(b,b["term"]["condition"])==("compare.eq",None,(("call","graph_parent_at",(("parameter",0,"mutbuf"),("parameter",4,"u64"),("constant",0))),("parameter",1,"u64")))
 b=h["blocks"]["life_owner_leaf"];assert calls(b)==[]and constants(b)==[1,0]
 assert expression(b,b["term"]["values"][0])==("select",None,(("compare.gt",None,(("parameter",0,"u64"),("parameter",1,"u64"))),("constant",1),("constant",0)))
 b=h["blocks"]["life_owner_nonleaf"];assert calls(b)==["r43_local_getw_scan3920v1_27","native_softmin_protocol_public_count"]and constants(b)==[200,0,1,0]
 assert 600 not in [v for b in h["blocks"].values()for v in constants(b)]
 assert set(h["dominators"]["life_owner_loop"])>={"life_owner_start","life_owner_holder","life_owner_parent","life_owner_target"}
 for n in("life_owner_class","life_owner_leaf","life_owner_nonleaf"):assert "life_owner_total"in h["dominators"][n]
 nb={n:b for n,b in new["blocks"].items()if n not in old["blocks"]}
 assert set(nb)=={"life_query_entry","life_query_validate","life_query_select","life_query_owned","life_query_public","life_query_public_type"}
 assert calls(nb["life_query_owned"])==[helper]and calls(nb["life_query_public"])==["rankn_previous_public_node"]
 assert calls(nb["life_query_public_type"])==["dptr","r43_local_getw_scan3920v1_27","r43_local_getw_scan3920v1_27"]and constants(nb["life_query_public_type"])==[576,0,4,1]
 assert nb["life_query_owned"]["term"]["edges"][0][0]==nb["life_query_public_type"]["term"]["edges"][0][0]=="b84"
 assert Base.inverse(after,records["client"]["tensor"])==before
 bf=funcs(before);af=funcs(after)
 changed_python={"_NativeGradNode.__init__","_release_native_graph_lease","AccumulateGrad.variable","_native_owned_grad_node","TensorSession.__init__","TensorSession._wrap"}
 for n,b in bf.items():
  if n not in changed_python:assert af[n]==b,n
 checks={"_NativeGradNode.__init__":["weakref.ref(_session)"],"_release_native_graph_lease":["session_ref()","session.native._graph_probe(handle, 3)","_release_owned_public_reference(handle)"],"TensorSession._attach_native_tensor_finalizer":["weakref.ref(self)","self.native._graph_probe(tensor._handle, 3)"],"_OwnedGraphNativeSession.__init__":["weakref.ref(owner)"],"TensorSession.__init__":["_grad_nodes = weakref.WeakValueDictionary()","_native_graph_owners = {}","self, _close_collected_tensor_session, self.native"],"_close_collected_tensor_session":["NativeSession.close(native)"],"TensorSession._wrap":["self._attach_native_tensor_finalizer(result)"],"TensorSession._sync_native_graph_owners":["if self.native._graph_probe(node._lease, 2):","self._native_graph_owners[node._identity] = node","self._native_graph_owners.pop(node._identity, None)","nodes.clear()","self._syncing_graph_owners = True","self._syncing_graph_owners = False"],"TensorSession._clear_native_graph_owners":["self._closing_graph = True","finalizer.detach()"],"_OwnedGraphNativeSession.request":["return self._observed(NativeSession.request, commands)"],"_OwnedGraphNativeSession._graph_probe":["NativeSession.exchange(","if self.closed and owner is not None:","owner._clear_native_graph_owners()","NativeSession._abort(self)","with self._lock:","finally:"]}
 for n,parts in checks.items():
  for p in parts:assert p in af[n],(n,p)
 assert af["Tensor.release"]==bf["Tensor.release"]and"_graph_variable_finalizer.detach()"in af["Tensor.release"]
 assert "result._graph_variable_finalizer = weakref.finalize"not in af["AccumulateGrad.variable"]
 assert all(x not in after for x in("getrefcount(","get_referrers(","gc.callbacks","gc.collect("))
 return{"status":"TYPED_STATIC_LIFETIME_REPAIR_STRUCTURE_ONLY_NO_GC_EXECUTION","all_native_helper_blocks":{n:trace(b)for n,b in h["blocks"].items()},"all_new_query_blocks":{n:trace(b)for n,b in nb.items()},"all_old_query_blocks_equal":{n:P.pin(b["raw"].encode())for n,b in old["blocks"].items()},"owner_loop_induction":{"domain":"actual native live descriptor table; held target admitted F32 rank<=4","initial":"i=1, raw63325=enabled63325=0","bound":"limit<=65536, i<limit: at most65535 steps, +1 and flag<=1 cannot wrap u64","raw":"live kind63325 rows with actual graph_parent_at(slot0)==held current logical parent","enabled":"sum of their actual enabled flags<=1","leaf":"held logical parent enabled88 > all enabled63325; no Variable600/public term","nonleaf":"held logical parent refs208 > all raw63325 OR original public_count(word200)>0","rebase":"each probe resolves holder gradient_parent_at after original history rebind"},"python_ownership":{"Node_and_Tensor_finalizer_registry":"weak Session + scalar handle","Session_finalizer_registry":"raw NativeSession; its owner reference is weak","conditional_cache":"strong Node iff native external ownership; weak lookup retained","revoke":"successful native request/exchange, actual Tensor/Node finalizer release fixed point, close/abort, Session collection","temporary_nodes":"cleared while sync guard active, so nested native release requests another pass","intermediate_Tensor":"no strong nonleaf Tensor held by Node; only AccumulateGrad caches actual leaf"},"complete_python_changed_functions":{n:{"whole_before":bf[n],"whole_after":af[n]}for n in changed_python},"complete_python_added_functions":{n:v for n,v in af.items()if n not in bf},"qualification":{"source":False,"compiler":False,"native":False,"Torch":False,"GC_tests":False},"boundary":"Independent lifetime reread and actual native/GC tests remain required; static evidence is not executed qualification."}
