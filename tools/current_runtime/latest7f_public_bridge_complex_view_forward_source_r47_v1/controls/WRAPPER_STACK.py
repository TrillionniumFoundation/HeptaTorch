"""Complete64 call-graph stack upper bound under the unchanged pinned frame limit.
This is a source upper bound, never a decoded new native frame qualification.
"""
import collections,hashlib
FRAME_INSPECTOR=dict(bytes=4962,sha256="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92")
LIMITS=dict(stack_path_bytes=8384512,stack_bytes=8388608,stack_reserve_bytes=4096)
MAX_HIGHEST_SLOT=2047
MAX_FRAME=(MAX_HIGHEST_SLOT+2)*16+576
CALL_RETURN_BYTES=16
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def graph(M,units):
 exports={};nodes={};edges={}
 for e,raw,u in units:
  for name in u["exports"]:
   need(name not in exports,"one full64 export provider");exports[name]=(e["name"],name)
 for e,raw,u in units:
  unit=e["name"]
  for name in u["signatures"]:
   key=(unit,name);imported=name in u["imports"]
   need(key not in nodes,"unique unit-scoped function")
   nodes[key]=dict(unit=unit,name=name,imported=imported,body=None if imported else pin(u["definitions"][name]))
   if imported:
    need(name in exports,"actual resolved external");edges[key]={exports[name]}
   else:
    calls={x.decode()for x in M.CALL.findall(u["definitions"][name])};need(calls<=u["signatures"].keys(),"all exact declared callees")
    # The fixed original inspector omits the compiler's self-tail edge.
    edges[key]={(unit,target)for target in calls if target!=name}
 need(set(nodes)==set(edges)and all(t in nodes for ts in edges.values()for t in ts),"whole graph domain")
 return nodes,edges
def longest(nodes,edges,weight):
 parents={};pending={n:len(e)for n,e in edges.items()}
 for n,targets in edges.items():
  for t in targets:parents.setdefault(t,set()).add(n)
 ready=collections.deque(sorted(n for n,c in pending.items()if not c));value={};choice={}
 while ready:
  n=ready.popleft();ts=sorted(edges[n]);best=max(ts,key=lambda x:value[x])if ts else None
  value[n]=weight(n,nodes[n])+(value[best]if best is not None else 0);choice[n]=best
  for parent in sorted(parents.get(n,())):
   pending[parent]-=1
   if not pending[parent]:ready.append(parent)
 need(len(value)==len(nodes),"complete source call graph is acyclic")
 first=max(sorted(value),key=lambda x:value[x]);path=[];at=first
 while at is not None:path.append(list(at));at=choice[at]
 return dict(maximum=value[first],path=path,per_function={u+"::"+n:value[(u,n)]for u,n in sorted(value)})
def verify(M,before,after,spec,inspector_raw,parent_cold=None):
 need(pin(inspector_raw)==FRAME_INSPECTOR,"complete pinned original machine-frame inspector")
 for k,v in LIMITS.items():need(M.LIMITS[k]==v,"original stack limit "+k)
 need(b'frame==declared_frame==(slots+2)*16+576'in inspector_raw and b"record['decoded_frame']+16"in inspector_raw,"original exact frame and call overhead formula")
 old,oe=graph(M,before);new,ne=graph(M,after);need(set(old)==set(new),"all original unit-scoped function identities")
 wrappers={(r["owner"].rsplit("/",1)[-1][:-6],r["name"]):(r["owner"].rsplit("/",1)[-1][:-6],r["canonical"]["name"])for r in spec["pairs"]}
 need(len(wrappers)==2,"exact two same-unit edges")
 for n in old:
  need(old[n]["imported"]==new[n]["imported"],"import/definition ownership unchanged")
  if n in wrappers:
   c=wrappers[n];need(c in old and c not in wrappers,"existing unchanged canonical")
   need(oe[n]==oe[c],"canonical original entire direct call set")
   need(ne[n]=={c},"wrapper has precisely one local callee")
   need(old[c]==new[c],"canonical entire source unchanged")
  else:need(old[n]==new[n]and oe[n]==ne[n],"other body and complete call edges unchanged")
 fixed=lambda n,r:0 if r["imported"]else MAX_FRAME+CALL_RETURN_BYTES
 parent=longest(old,oe,fixed);candidate=longest(new,ne,fixed)
 need(candidate["maximum"]<=M.LIMITS["stack_path_bytes"],"complete candidate stack source upper bound")
 need(candidate["maximum"]+M.LIMITS["stack_reserve_bytes"]<=M.LIMITS["stack_bytes"],"reserve remains inside original stack")
 extra=longest(new,ne,lambda n,r:int(n in wrappers))
 additive=None
 if parent_cold is not None:
  need(parent_cold["status"]=="PASS_NATIVE_BUILD_ONLY"and parent_cold["compiler_sha256"]==M.COMPILER and parent_cold["linker_sha256"]==M.LINKER,"recorded parent tool identities")
  need(parent_cold["limits"]==M.LIMITS and parent_cold["stack_inspector_sha256"]==FRAME_INSPECTOR["sha256"],"recorded parent original stack inspector and limits")
  actual={row["name"]:row["source_sha256"]for row in parent_cold["units"]}
  need(actual=={e["name"]:pin(b)["sha256"]for e,b,u in before},"recorded parent every64 source identity")
  additive=parent_cold["stack"]["maximum_path_bytes"]+extra["maximum"]*(MAX_FRAME+CALL_RETURN_BYTES)
  need(additive<=M.LIMITS["stack_path_bytes"],"recorded parent plus conservative wrapper upper bound")
 return dict(schema="r47.two-forward-complete64-source-stack-bound.v1",status="PASS_COMPLETE64_SOURCE_STACK_UPPER_BOUND_ONLY",
  source_node_count=len(new),defined_functions=sum(not r["imported"]for r in new.values()),original_highest_ssa_slot_bound=MAX_HIGHEST_SLOT,
  original_inspector=FRAME_INSPECTOR,maximum_frame_upper_bound=MAX_FRAME,call_return_bytes=CALL_RETURN_BYTES,
  source_parent_bound=parent,source_candidate_bound=candidate,maximum_wrapper_visits=extra,
  recorded_parent_stack=None if parent_cold is None else parent_cold["stack"],recorded_parent_plus_wrapper_upper_bound=additive,limits=LIMITS,
  all_edges_before={u+"::"+n:[list(t)for t in sorted(oe[(u,n)])]for u,n in sorted(oe)},
  all_edges_after={u+"::"+n:[list(t)for t in sorted(ne[(u,n)])]for u,n in sorted(ne)},
  new_decoded_machine_frames=None,new_native_qualification=None,compiler_executed=False,native_executed=False)
