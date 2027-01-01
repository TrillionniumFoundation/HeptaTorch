"""Propose finite empty-jump forwarding elimination, preserving all operations."""
PROTECTED=frozenset(("r56_sgd_rankn_shared_cached_permutation_v4","r56_sgd_rankn_guarded_metadata_address_v5"))
def propose(before,V,T):
 f,h,labels,heads,lines=T.split_text(before,V)
 if f["name"]in PROTECTED:return before,{"schema":"heptatorch.finite-empty-forwarder-proposal.v1","name":f["name"],"protected":True}
 possible={n:b for n,b in f["blocks"].items()if n!=f["entry"]and len(b["code"])==1 and b["code"][0][0]=="jump"}
 paths={}
 for name in possible:
  path=[];at=name
  while at in possible and at not in path:path.append(at);at=possible[at]["code"][0][1]
  if at not in possible:paths[name]=path+[at]
 removed=set(paths);kept=[n for n in labels if n not in removed];result={n:list(lines[n])for n in kept}
 def resolve(target,args):
  while target in removed:
   b=f["blocks"][target];values=dict(zip([n for n,t in b["params"]],args));jump=b["code"][0]
   target,args=jump[1],[values[n]for n in jump[2]]
  return target,args
 def edge(target,args):
  dst,vs=resolve(target,args);return dst+"("+",".join(vs)+")"
 for label in kept:
  t=f["blocks"][label]["code"][-1]
  if t[0]=="jump":result[label][-1]="  jump "+edge(t[1],t[2])
  elif t[0]=="branch":result[label][-1]="  branch "+t[1]+" "+edge(t[2],t[3])+" "+edge(t[4],t[5])
 return T.render(h,kept,heads,result),{"schema":"heptatorch.finite-empty-forwarder-proposal.v1","name":f["name"],
  "protected":False,"semantics_admitted":False,"removed_blocks":[n for n in labels if n in removed],"forwarding_paths":paths}
