"""Propose finite single-predecessor straight-line region fusion.

No operation is removed, moved across a conditional edge, or evaluated early.
The complete untrusted region partition is checked by a separate module.
"""
PROTECTED=frozenset(("r56_sgd_rankn_shared_cached_permutation_v4","r56_sgd_rankn_guarded_metadata_address_v5"))
def targets(t):
 if t[0]=="jump":return [t[1]]
 if t[0]=="branch":return [t[2],t[4]]
 assert t[0]=="ret";return []
def propose(before,vm,text_tools):
 f,header,labels,headers,lines=text_tools.split_text(before,vm)
 if f["name"]in PROTECTED:return before,{"schema":"heptatorch.single-predecessor-region-proposal.v1","name":f["name"],"protected":True}
 regions={b:[b]for b in labels}
 while True:
  predecessors={b:set()for b in regions}
  for head,path in regions.items():
   for dst in targets(f["blocks"][path[-1]]["code"][-1]):
    assert dst in predecessors;predecessors[dst].add(head)
  pair=None
  for head,path in regions.items():
   t=f["blocks"][path[-1]]["code"][-1]
   if t[0]=="jump"and t[1]!=head and t[1]!=f["entry"]and predecessors[t[1]]=={head}:
    pair=(head,t[1]);break
  if pair is None:break
  first,second=pair;regions[first].extend(regions.pop(second))
 kept=[b for b in labels if b in regions];newlines={};reserved=set();counter=0
 for block in f["blocks"].values():
  reserved.update(n for n,t in block["params"])
  for i in block["code"]:
   if i[0]=="op":reserved.update(n for n,t in i[1])
 def fresh():
  nonlocal counter
  while True:
   name="_f"+str(counter);counter+=1
   if name not in reserved:reserved.add(name);return name
 def term(t,env):
  if t[0]=="ret":return "  ret("+",".join(env[n]for n in t[1])+")"
  if t[0]=="jump":return "  jump "+t[1]+"("+",".join(env[n]for n in t[2])+")"
  assert t[0]=="branch"
  return "  branch "+env[t[1]]+" "+t[2]+"("+",".join(env[n]for n in t[3])+") "+t[4]+"("+",".join(env[n]for n in t[5])+")"
 for head in kept:
  path=regions[head]
  if len(path)==1:newlines[head]=list(lines[head]);continue
  output=list(lines[head][:-1]);env={n:n for n,t in f["blocks"][head]["params"]}
  for i in f["blocks"][head]["code"][:-1]:
   assert i[0]=="op"
   for n,t in i[1]:env[n]=n
  previous=head
  for label in path[1:]:
   t=f["blocks"][previous]["code"][-1];assert t[0]=="jump"and t[1]==label
   values=[env[n]for n in t[2]];params=f["blocks"][label]["params"];assert len(values)==len(params)
   env=dict(zip([n for n,t in params],values))
   for i,line in zip(f["blocks"][label]["code"][:-1],lines[label][:-1]):
    assert i[0]=="op";names=[env[n]for n in i[3]];out=[(n,t,fresh())for n,t in i[1]]
    m=vm.EXPR.fullmatch(line[2:].split(" = ",1)[1]);assert m and m[1]==i[2]
    left=",".join(new+":"+typ for old,typ,new in out)if out else "_"
    output.append("  "+left+" = "+i[2]+"("+",".join(names)+")"+(" "+m[3]if m[3]is not None else ""))
    for old,typ,new in out:env[old]=new
   previous=label
  output.append(term(f["blocks"][previous]["code"][-1],env));newlines[head]=output
 after=text_tools.render(header,kept,headers,newlines)
 return after,{"schema":"heptatorch.single-predecessor-region-proposal.v1","name":f["name"],"protected":False,
  "regions":regions,"removed_blocks":[b for b in labels if b not in regions],"semantics_admitted":False}
