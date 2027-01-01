"""Propose only branches whose two complete successor edges are identical."""
PROTECTED=frozenset(("r56_sgd_rankn_shared_cached_permutation_v4","r56_sgd_rankn_guarded_metadata_address_v5"))
def propose(before,vm,text_tools):
 f,h,labels,headers,lines=text_tools.split_text(before,vm)
 if f["name"]in PROTECTED:
  return before,{"schema":"heptatorch.identical-successor-branch-proposal.v1","name":f["name"],"protected":True}
 changed=[];newlines={n:list(v)for n,v in lines.items()}
 for label,b in f["blocks"].items():
  t=b["code"][-1]
  if t[0]=="branch"and t[2]==t[4]and t[3]==t[5]:
   newlines[label][-1]="  jump "+t[2]+"("+",".join(t[3])+")";changed.append(label)
 return text_tools.render(h,labels,headers,newlines),{
  "schema":"heptatorch.identical-successor-branch-proposal.v1","name":f["name"],"protected":False,
  "rewritten_blocks":changed,"semantics_admitted":False}
