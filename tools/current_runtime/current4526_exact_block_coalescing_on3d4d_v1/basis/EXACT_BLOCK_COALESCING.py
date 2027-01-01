"""Propose alpha-equivalent basic-block coalescing with exact opaque operations."""
import json
PROTECTED=frozenset(("r56_sgd_rankn_shared_cached_permutation_v4","r56_sgd_rankn_guarded_metadata_address_v5"))
def key(f,label,representative):
 b=f["blocks"][label];env={n:k for k,(n,t)in enumerate(b["params"])};next_id=len(env);ops=[]
 assert len(env)==len(b["params"])
 for i in b["code"]:
  if i[0]=="op":
   operands=[env[n]for n in i[3]];outtypes=[t for n,t in i[1]];ids=[]
   for n,t in i[1]:env[n]=next_id;ids.append(next_id);next_id+=1
   ops.append(["op",outtypes,i[2],operands,i[4]])
  elif i[0]=="ret":ops.append(["ret",[env[n]for n in i[1]]])
  elif i[0]=="jump":ops.append(["jump",representative[i[1]],[env[n]for n in i[2]]])
  else:
   assert i[0]=="branch"
   ops.append(["branch",env[i[1]],representative[i[2]],[env[n]for n in i[3]],representative[i[4]],[env[n]for n in i[5]]])
 return json.dumps([[t for n,t in b["params"]],ops],sort_keys=True,separators=(",",":"),allow_nan=False)
def propose(before,vm,text_tools):
 f,header,labels,heads,lines=text_tools.split_text(before,vm)
 if f["name"]in PROTECTED:return before,{"schema":"heptatorch.exact-block-coalescing-proposal.v1","name":f["name"],"protected":True}
 rep={b:b for b in labels};rounds=0
 while True:
  signatures={};newrep={};rounds+=1
  for label in labels:
   if label==f["entry"]:newrep[label]=label;continue
   signature=key(f,label,rep)
   if signature not in signatures:signatures[signature]=label
   newrep[label]=signatures[signature]
  if newrep==rep:break
  assert rounds<=len(labels)+1
  # Each step may merge existing classes, never split one.
  for b in labels:assert newrep[b]==newrep[rep[b]]
  rep=newrep
 kept=[b for b in labels if rep[b]==b];out={b:list(lines[b])for b in kept}
 for b in kept:
  t=f["blocks"][b]["code"][-1]
  if t[0]=="jump"and rep[t[1]]!=t[1]:out[b][-1]="  jump "+rep[t[1]]+"("+",".join(t[2])+")"
  elif t[0]=="branch"and(rep[t[2]]!=t[2]or rep[t[4]]!=t[4]):
   out[b][-1]="  branch "+t[1]+" "+rep[t[2]]+"("+",".join(t[3])+") "+rep[t[4]]+"("+",".join(t[5])+")"
 after=text_tools.render(header,kept,heads,out)
 return after,{"schema":"heptatorch.exact-block-coalescing-proposal.v1","name":f["name"],"protected":False,
  "representative":rep,"rounds":rounds,"removed_blocks":[b for b in labels if rep[b]!=b],"semantics_admitted":False}
