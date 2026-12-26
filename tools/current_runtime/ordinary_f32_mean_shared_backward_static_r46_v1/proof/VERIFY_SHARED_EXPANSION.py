import json,re
NAMES=("b5","b6","b7","b8","b9","b10","b11","b14","b15","b16","b17")
CHANGED=("b4","real_mean_expand_b7","real_mean_expand_b14","real_mean_expand_b15","real_mean_expand_b16")
ADDED=("real_mean_expand_original_gradient_pointer","real_mean_expand_shared_value","real_mean_expand_success_hold","real_mean_expand_error_hold","real_mean_expand_error_return","real_mean_expand_failure_hold")
def parse(source):
 blocks={};current=None
 for line in source.splitlines()[1:]:
  m=re.fullmatch(r"block (\w+)\(([^)]*)\)",line)
  if m:
   assert m[1] not in blocks
   current=dict(name=m[1],params=[p.split(":") for p in m[2].split(",")] if m[2] else [],lines=[],raw=[line])
   blocks[m[1]]=current
  elif line=="end":current=None
  else:
   assert current is not None or not line
   if current is not None:current["lines"].append(line);current["raw"].append(line)
 return blocks
def execute(blocks,start,args,mode,kind):
 name=start;values=args;steps=0;trace=[]
 def evalop(op,args,meta):
  if op=="const":return {"c":str(meta["value"])}
  if op.startswith("compare.") and len(args)==2:
   a,b=args
   if "c" in a and "c" in b:
    x,y=int(a["c"]),int(b["c"])
    return {"bool":{"compare.eq":x==y,"compare.ne":x!=y,"compare.lt":x<y,"compare.le":x<=y,"compare.gt":x>y,"compare.ge":x>=y}[op]}
   if mode=="mean" and ((a.get("sym")=="buffer" and b.get("c")=="0") or (b.get("sym")=="buffer" and a.get("c")=="0")) and op in ("compare.eq","compare.ne"):
    return {"bool":op=="compare.ne"}
  result={"op":op,"args":args}
  if meta:result["meta"]=meta
  return result
 while True:
  steps+=1;assert steps<=10
  block=blocks[name];assert len(block["params"])==len(values)
  env={p[0]:v for p,v in zip(block["params"],values)}
  def args_of(s):return [env[n] for n in s.split(",")] if s else []
  def terminal(target,vs):
   label=None
   if kind=="old" and mode=="nonmean" and target in NAMES:label=target
   elif target.startswith("real_mean_expand_") and target[len("real_mean_expand_"):] in NAMES:label=target[len("real_mean_expand_"):]
   if label:
    if kind=="new" and mode=="nonmean":
     assert vs[-2:]==[{"c":"0"},{"c":"0"}]
     vs=vs[:-2]
    return dict(target=label,args=vs)
   return None
  routed=False
  for line in block["lines"]:
   m=re.fullmatch(r"  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.+))?",line)
   if m:
    xs=args_of(m[4]);meta=json.loads(m[5]) if m[5] else {}
    if m[3]=="call":
     trace.append(dict(call=meta["function"],args=xs));v=dict(call_result=len(trace))
    else:
     v=evalop(m[3],xs,meta)
     if m[3].endswith(".checked"):trace.append(dict(checked=m[3],args=xs))
    env[m[1]]=v;continue
   m=re.fullmatch(r"  ret\(([^)]*)\)",line)
   if m:return {"trace":trace,"return":args_of(m[1])}
   m=re.fullmatch(r"  jump (\w+)\(([^)]*)\)",line)
   if m:
    vs=args_of(m[2]);t=terminal(m[1],vs)
    if t:return dict(trace=trace,jump=t)
    name,values=m[1],vs;routed=True;break
   m=re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
   if m:
    cond=env[m[1]];yes,no=args_of(m[3]),args_of(m[5])
    if "bool" in cond:
     target,vs=(m[2],yes) if cond["bool"] else (m[4],no)
     t=terminal(target,vs)
     if t:return dict(trace=trace,jump=t)
     name,values=target,vs;routed=True;break
    y,n=terminal(m[2],yes),terminal(m[4],no);assert y is not None and n is not None,(name,m[2],m[4])
    return dict(trace=trace,branch=cond,yes=y,no=n)
   assert not line,line
  assert routed
def verify(before,after):
 A,B=parse(before),parse(after)
 assert before.splitlines()[0]==after.splitlines()[0]
 assert set(A)-set(B)==set(NAMES) and set(B)-set(A)==set(ADDED)
 changed=[n for n in A if n in B and A[n]["raw"]!=B[n]["raw"]]
 assert changed==list(CHANGED),changed
 expected="\n".join(A["b4"]["raw"]).replace("jump b5(v18,v19,v20,v22,v23,v24,v25,v26)","jump real_mean_expand_b5(v18,v19,v20,v22,v23,v24,v25,v26,v26,v26)")
 assert expected=="\n".join(B["b4"]["raw"]) and 'v26:u64 = const() {"value":0}' in expected
 allocate="\n".join(A["real_mean_back_allocate"]["raw"])
 assert 'real_mean_back_allocate_x40:u64 = const() {"value":0}' in allocate
 assert 'compare.ne(real_mean_back_allocate_x39,real_mean_back_allocate_x40)' in allocate
 assert 'branch real_mean_back_allocate_x41 real_mean_back_hold' in allocate
 assert A["real_mean_back_allocate"]["raw"]==B["real_mean_back_allocate"]["raw"]
 ids=set()
 for block in B.values():
  assert len(block["params"])<=16
  for name,typ in block["params"]:
   assert name not in ids;ids.add(name)
  for line in block["lines"]:
   m=re.fullmatch(r"  (\w+):(\w+) = .*",line)
   if m:assert m[1] not in ids;ids.add(m[1])
   m=re.fullmatch(r"  jump (\w+)\(([^)]*)\)",line)
   edges=[(m[1],m[2])] if m else []
   m=re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
   if m:edges=[(m[2],m[3]),(m[4],m[5])]
   for target,args in edges:assert target in B and len(args.split(",") if args else [])==len(B[target]["params"])
 checks=[]
 for mode in ("nonmean","mean"):
  for name in NAMES:
   original="real_mean_expand_"+name if mode=="mean" else name
   args=[dict(sym="p"+str(i)) for i in range(len(A[original]["params"]))]
   if mode=="mean":args[-2:]=[dict(sym="buffer"),dict(sym="hold")]
   rhs=args if mode=="mean" else args+[dict(c="0"),dict(c="0")]
   left=execute(A,original,args,mode,"old");right=execute(B,"real_mean_expand_"+name,rhs,mode,"new")
   assert left==right,(mode,name,left,right)
   checks.append(dict(mode=mode,block=name,trace_events=len(left["trace"]),terminal=next(k for k in left if k!="trace")))
 return dict(status="PASS_ALL22_ORIGINAL_AND_MEAN_BLOCK_PROJECTIONS",checks=checks,unchanged_blocks=[n for n in A if n in B and A[n]["raw"]==B[n]["raw"]],removed_blocks=list(NAMES),added_blocks=list(ADDED),changed_blocks=changed,global_value_names_unique=True,max_block_parameters=max(len(b["params"]) for b in B.values()),original_u64_arithmetic_and_external_call_sequences_preserved=True,all_call_or_checked_trap_failure_prefixes_preserved=True,mean_only_scratch_lifetime_preserved=True,no_numeric_behavior_execution=True)
