"""Only delete internal block formals and matching edge actuals."""
def transform(C,raw):
 original=C.owner(raw);edits=[];facts=[]
 for a,b,name in original["spans"]:
  f=original["by_name"][name];live=set(n for n,t in f["by_name"][f["entry"]]["params"])
  for block in f["blocks"]:
   for op in block["ops"]:live.update(op["args"])
   term=block["term"];live.update(term["returns"])
   if term["condition"]:live.add(term["condition"])
  rounds=0
  while True:
   before=len(live);rounds+=1
   for block in f["blocks"]:
    for edge in block["term"]["edges"]:
     target=f["by_name"][edge["target"]]
     for actual,(formal,typ)in zip(edge["args"],target["params"]):
      if formal in live:live.add(actual)
   if len(live)==before:break
   C.need(rounds<=len(f["definitions"])+1,"non-monotone fixed point")
  keep={block["name"]:tuple(i for i,(n,t)in enumerate(block["params"])if n in live)for block in f["blocks"]}
  C.need(keep[f["entry"]]==tuple(range(len(f["by_name"][f["entry"]]["params"]))),"entry deletion")
  rows=[];local=[]
  for block in f["blocks"]:
   indices=keep[block["name"]];old=f["raw"][slice(*block["param_span"])]
   new=b",".join((n+":"+t).encode()for i,(n,t)in enumerate(block["params"])if i in indices)
   if old!=new:local.append(dict(offset=block["param_span"][0],before=old,after=new,kind="block_parameters",block=block["name"]))
   for ordinal,e in enumerate(block["term"]["edges"]):
    indices_target=keep[e["target"]];i,j=e["span"];old=block["term"]["raw"][i:j]
    new=b",".join(e["args"][k].encode()for k in indices_target)
    if old!=new:local.append(dict(offset=block["term_offset"]+i,before=old,after=new,kind="edge_arguments",block=block["name"],edge_ordinal=ordinal,target=e["target"]))
   rows.append(dict(block=block["name"],kept=list(indices),removed=[i for i in range(len(block["params"]))if i not in indices]))
  rewritten=C.edit(f["raw"],local)
  C.function(rewritten)
  for e in local:edits.append(dict(e,offset=e["offset"]+a,function=name))
  facts.append(dict(function=name,fixed_point_rounds=rounds,blocks=rows,removed_parameters=sum(len(r["removed"])for r in rows),
   before=C.pin(f["raw"]),after=C.pin(rewritten)))
 after=C.edit(raw,edits);C.owner(after)
 delta=0;manifest=[]
 for e in sorted(edits,key=lambda e:e["offset"]):
  manifest.append({**{k:v for k,v in e.items()if k not in("before","after")},"before_offset":e["offset"],
   "after_offset":e["offset"]+delta,"before":e["before"].decode(),"after":e["after"].decode()})
  delta+=len(e["after"])-len(e["before"])
 return after,dict(schema="hia-internal-dead-block-parameters-fixed-point-v1",functions=facts,exact_edits=manifest,
  removed_parameters=sum(x["removed_parameters"]for x in facts),changed_functions=[x["function"]for x in facts if x["before"]!=x["after"]],
  before=C.pin(raw),after=C.pin(after),all_operations_preserved=True,entry_parameters_and_function_ABI_preserved=True)
def inverse(raw,proof):
 out=raw
 for e in sorted(proof["exact_edits"],key=lambda e:e["after_offset"],reverse=True):
  a=e["after"].encode();b=e["before"].encode();at=e["after_offset"]
  if out[at:at+len(a)]!=a:raise ValueError("inverse byte mismatch")
  out=out[:at]+b+out[at+len(a):]
 return out
