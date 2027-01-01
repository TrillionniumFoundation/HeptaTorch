"""Propose deletion of internal block parameters with only dead forwarding uses."""
import collections
PROTECTED=frozenset(("r56_sgd_rankn_shared_cached_permutation_v4","r56_sgd_rankn_guarded_metadata_address_v5"))
def propose(before,vm,text_tools):
 f,header,labels,heads,lines=text_tools.split_text(before,vm)
 if f["name"]in PROTECTED:
  return before,{"schema":"heptatorch.dead-forward-parameter-proposal.v1","name":f["name"],"protected":True}
 predecessors=collections.defaultdict(set);roots=set();scope_by_block={}
 for label,b in f["blocks"].items():
  env={n:("parameter",label,k)for k,(n,t)in enumerate(b["params"])}
  if label==f["entry"]:roots.update(env.values())
  for ordinal,i in enumerate(b["code"]):
   if i[0]=="op":
    roots.update(env[n]for n in i[3])
    for slot,(n,t)in enumerate(i[1]):env[n]=("operation",label,ordinal,slot)
   else:
    edges=[]
    if i[0]=="ret":roots.update(env[n]for n in i[1])
    elif i[0]=="jump":edges=[(i[1],i[2])]
    else:
     assert i[0]=="branch";roots.add(env[i[1]]);edges=[(i[2],i[3]),(i[4],i[5])]
    for target,names in edges:
     assert len(names)==len(f["blocks"][target]["params"])
     for slot,n in enumerate(names):predecessors[("parameter",target,slot)].add(env[n])
 live=set(roots);queue=collections.deque(roots)
 while queue:
  value=queue.popleft()
  for parent in predecessors[value]:
   if parent not in live:live.add(parent);queue.append(parent)
 removed={}
 for label,b in f["blocks"].items():
  slots=[k for k,_ in enumerate(b["params"])if ("parameter",label,k)not in live]
  if slots:removed[label]=slots
 assert f["entry"]not in removed
 out={b:list(lines[b])for b in labels};newheads=dict(heads);edges_changed=[]
 for label,b in f["blocks"].items():
  if label in removed:
   newheads[label]="block "+label+"("+",".join(n+":"+t for k,(n,t)in enumerate(b["params"])if k not in removed[label])+")"
  term=b["code"][-1];changed=False
  def edge(target,names):
   nonlocal changed
   gone=removed.get(target,[])
   if gone:changed=True
   kept=[n for k,n in enumerate(names)if k not in gone]
   return target+"("+",".join(kept)+")"
  if term[0]=="jump":newline="  jump "+edge(term[1],term[2])
  elif term[0]=="branch":newline="  branch "+term[1]+" "+edge(term[2],term[3])+" "+edge(term[4],term[5])
  else:newline=out[label][-1]
  if changed:
   edges_changed.append({"block":label,"before":out[label][-1],"after":newline})
   out[label][-1]=newline
 after=text_tools.render(header,labels,newheads,out)
 return after,{"schema":"heptatorch.dead-forward-parameter-proposal.v1","name":f["name"],"protected":False,
   "removed_parameter_slots":removed,"removed_parameter_count":sum(map(len,removed.values())),
   "changed_control_lines":edges_changed,"semantics_admitted":False}
