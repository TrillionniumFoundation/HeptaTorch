import copy,hashlib,json,re
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pnames(s):
 if not s:return []
 out=[]
 for item in s.split(","):
  m=re.fullmatch(r"(\w+):(readbuf|mutbuf|u64|bool|f32|f64)",item);assert m,("parameter",item)
  out.append((m[1],m[2]))
 assert len(dict(out))==len(out)
 return out
def arguments(s):return s.split(",")if s else[]
def one_instruction(line):
 m=re.fullmatch(r"  (\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (.*))?",line);assert m,("instruction",line)
 dst,ty,op,args,rawattrs=m.groups()
 return dict(dst=dst,type=ty,op=op,args=arguments(args),attrs=json.loads(rawattrs)if rawattrs else{},rawattrs=rawattrs,line=line)
def one_term(line):
 m=re.fullmatch(r"  ret\(([^()]*)\)",line)
 if m:return dict(kind="ret",values=arguments(m[1]))
 m=re.fullmatch(r"  jump (\w+)\(([^()]*)\)",line)
 if m:return dict(kind="jump",edges=[(m[1],arguments(m[2]))])
 m=re.fullmatch(r"  branch (\w+) (\w+)\(([^()]*)\) (\w+)\(([^()]*)\)",line);assert m,("terminator",line)
 return dict(kind="branch",condition=m[1],edges=[(m[2],arguments(m[3])),(m[4],arguments(m[5]))])
def parse_whole(text):
 assert text.endswith("\nend\n")
 lines=text.splitlines();h=lines[0]
 m=re.fullmatch(r"fn (\w+)\(([^()]*)\) -> \(([^()]*)\) effects\(([^()]*)\) entry\((\w+)\)",h);assert m,h
 fn,hps,hrets,heffects,entry=m.groups();blocks={};order=[];i=1
 while i<len(lines)-1:
  bm=re.fullmatch(r"block (\w+)\(([^()]*)\)",lines[i]);assert bm,lines[i]
  bn=bm[1];assert bn not in blocks;ps=pnames(bm[2]);start=i;i+=1
  while i<len(lines)-1 and not lines[i].startswith("block "):i+=1
  raw=lines[start:i];assert len(raw)>=2
  ops=[one_instruction(z)for z in raw[1:-1]];term=one_term(raw[-1]);env=dict(ps)
  for op in ops:
   assert set(op["args"])<=set(env)and op["dst"]not in env,(fn,bn,op)
   if op["op"]=="const":
    assert not op["args"]and set(op["attrs"])=={"value"}
    v=op["attrs"]["value"];assert(op["type"]=="u64"and type(v)is int and 0<=v<2**64)or(op["type"]=="bool"and type(v)is bool)
   env[op["dst"]]=op["type"]
  if term["kind"]=="ret":
   assert [env[v]for v in term["values"]]==arguments(hrets),(fn,bn,"return")
  else:
   if term["kind"]=="branch":assert env[term["condition"]]=="bool"
   for d,a in term["edges"]:assert set(a)<=set(env)
  blocks[bn]=dict(name=bn,params=ps,ops=ops,term=term,raw="\n".join(raw)+"\n",types=env);order.append(bn)
 assert lines[-1]=="end"and entry in blocks and blocks[entry]["params"]==pnames(hps)
 for bn,b in blocks.items():
  for d,a in b["term"].get("edges",[]):
   assert d in blocks and[b["types"][v]for v in a]==[ty for p,ty in blocks[d]["params"]],(fn,bn,d,"typed edge")
 reached={entry};todo=[entry];pred={n:set()for n in blocks}
 for n,b in blocks.items():
  for d,a in b["term"].get("edges",[]):pred[d].add(n)
 while todo:
  n=todo.pop()
  for d,a in blocks[n]["term"].get("edges",[]):
   if d not in reached:reached.add(d);todo.append(d)
 dom={n:({entry}if n==entry else set(reached))for n in reached}
 while True:
  old=copy.deepcopy(dom)
  for n in reached-{entry}:
   pp=pred[n]&reached;assert pp
   dom[n]={n}|set.intersection(*(old[p]for p in pp))
  if old==dom:break
 return dict(name=fn,header=h,entry=entry,params=pnames(hps),returns=arguments(hrets),effects=arguments(heffects),order=order,blocks=blocks,reachable=sorted(reached),dominators={n:sorted(v)for n,v in dom.items()})



# Independent expression interpreter. Calls and checked arithmetic are
# always ordered opaque events, including duplicate reads of one address.
PURE={"compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge","select","int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or","bit.xor","bool.and","bool.or","bool.not"}
def constant(ty,value):return ("constant",ty,value)
def is_constant(x):return isinstance(x,tuple)and len(x)==3 and x[0]=="constant"
def pure_expression(op,ty,aa,attrs):
 if op=="const":
  assert not aa and set(attrs)=={"value"};return constant(ty,attrs["value"])
 assert op in PURE and attrs=={},("unapproved pure operation",op,attrs)
 if op=="select"and is_constant(aa[0]):
  assert aa[0][1]=="bool";return aa[1]if aa[0][2]else aa[2]
 if all(is_constant(a)for a in aa):
  vv=[a[2]for a in aa]
  if op.startswith("compare."):
   assert len(vv)==2
   value={"compare.eq":lambda a,b:a==b,"compare.ne":lambda a,b:a!=b,"compare.lt":lambda a,b:a<b,"compare.le":lambda a,b:a<=b,"compare.gt":lambda a,b:a>b,"compare.ge":lambda a,b:a>=b}[op](*vv)
  elif op in("int.add.wrap","int.sub.wrap","int.mul.wrap"):
   assert ty=="u64";value={"int.add.wrap":lambda a,b:a+b,"int.sub.wrap":lambda a,b:a-b,"int.mul.wrap":lambda a,b:a*b}[op](*vv)%(2**64)
  elif op in("bit.and","bit.or","bit.xor"):
   value={"bit.and":lambda a,b:a&b,"bit.or":lambda a,b:a|b,"bit.xor":lambda a,b:a^b}[op](*vv)
  elif op in("bool.and","bool.or","bool.not"):
   assert all(type(v)is bool for v in vv)
   value={"bool.and":lambda *a:all(a),"bool.or":lambda *a:any(a),"bool.not":lambda a:not a}[op](*vv)
  else:
   assert op=="select"and type(vv[0])is bool;return aa[1]if vv[0]else aa[2]
  return constant(ty,value)
 return("expression",op,ty,tuple(aa),json.dumps(attrs,sort_keys=True,separators=(",",":")))
BOTTOM=("no_incoming_value_yet",);UNKNOWN=("arbitrary_value",)
def abstract_join(a,b):
 if a==BOTTOM:return b
 if b==BOTTOM:return a
 return a if a==b else UNKNOWN
def constant_parameters(p):
 states={n:{a:(UNKNOWN if n==p["entry"]else BOTTOM)for a,t in b["params"]}for n,b in p["blocks"].items()}
 iteration=0
 while True:
  iteration+=1;assert iteration<1000
  previous=copy.deepcopy(states)
  for n,b in p["blocks"].items():
   env=dict(previous[n])
   for o in b["ops"]:
    aa=[env[a]for a in o["args"]]
    if o["op"]=="const":v=pure_expression(o["op"],o["type"],aa,o["attrs"])
    elif o["op"]in PURE:
     if any(a==BOTTOM for a in aa):v=BOTTOM
     elif all(is_constant(a)for a in aa):v=pure_expression(o["op"],o["type"],aa,o["attrs"])
     else:v=UNKNOWN
    else:v=UNKNOWN
    env[o["dst"]]=v
   for dest,actuals in b["term"].get("edges",[]):
    for (formal,ty),actual in zip(p["blocks"][dest]["params"],actuals):
     states[dest][formal]=abstract_join(states[dest][formal],env[actual])
  if states==previous:break
 for n in p["reachable"]:assert all(v!=BOTTOM for v in states[n].values()),(p["name"],n)
 return states,iteration
def run_block(b,env,helper=None):
 events=[];inlined=[];snapshots={}
 def run_ops(ops,e):
  for o in ops:
   aa=[e[a]for a in o["args"]]
   if helper is not None and o["op"]=="call"and o["attrs"]=={"function":helper["name"]}:
    assert len(helper["blocks"])==1 and len(aa)==3 and aa[2]in(constant("u64",0),constant("u64",1))
    hb=helper["blocks"][helper["entry"]];he={n:a for(n,t),a in zip(hb["params"],aa)}
    start=len(events);run_ops(hb["ops"],he);assert hb["term"]["kind"]=="ret"and len(hb["term"]["values"])==1
    v=he[hb["term"]["values"][0]]
    inlined.append(dict(call_line=o["line"],mode=aa[2][2],events_start=start,events_end=len(events),return_value=v))
   elif o["op"]=="const"or o["op"]in PURE:
    v=pure_expression(o["op"],o["type"],aa,o["attrs"])
   else:
    # Fail closed: only actual calls and checked integer operators are
    # accepted opaque operations in this restricted proof.
    assert o["op"]=="call"or(o["op"].startswith("int.")and o["op"].endswith(".checked")),(b["name"],o)
    events.append(dict(op=o["op"],type=o["type"],arguments=aa,attrs=o["attrs"],rawattrs=o["rawattrs"]))
    v=("ordered_opaque_result",len(events)-1,o["type"])
   e[o["dst"]]=v
   snapshots[o["dst"]]=v
 run_ops(b["ops"],env)
 t=b["term"]
 if t["kind"]=="ret":term=dict(kind="ret",values=[env[a]for a in t["values"]])
 else:
  term=dict(kind=t["kind"],edges=[dict(destination=d,values=[env[a]for a in aa])for d,aa in t["edges"]])
  if t["kind"]=="branch":term["condition"]=env[t["condition"]]
 return dict(events=events,term=term,inlined=inlined),snapshots
def normalized_boundary(term,p,other,states):
 if term["kind"]=="ret":return term
 out=dict(kind=term["kind"],edges=[])
 if "condition"in term:out["condition"]=term["condition"]
 for e in term["edges"]:
  dest=e["destination"];ps=p["blocks"][dest]["params"];values=e["values"]
  assert len(ps)==len(values)
  mapping=dict(zip([n for n,t in ps],values))
  for n,ty in ps:
   if is_constant(states[dest][n]):assert mapping[n]==states[dest][n],(p["name"],dest,n,mapping[n],states[dest][n])
  keep=[n for n,ty in other["blocks"][dest]["params"]]
  out["edges"].append(dict(destination=dest,values=[mapping[n]for n in keep]))
 return out
def independent_cfg_equivalence(before,after):
 bp,ap=parse_whole(before),parse_whole(after)
 assert bp["header"]==ap["header"]and bp["order"]==ap["order"]and bp["entry"]==ap["entry"]
 states,iterations=constant_parameters(bp);rows={};removed=[]
 for n in bp["order"]:
  b,a=bp["blocks"][n],ap["blocks"][n]
  assert all(p in b["params"]for p in a["params"])
  absent=[p for p in b["params"]if p not in a["params"]]
  for formal,ty in absent:assert is_constant(states[n][formal]),(bp["name"],n,formal,states[n][formal])
  removed.extend(dict(block=n,parameter=f,type=t,value=states[n][f])for f,t in absent)
  benv={f:(states[n][f]if is_constant(states[n][f])else("block_argument",n,f,t))for f,t in b["params"]}
  aenv={f:benv[f]for f,t in a["params"]}
  bt,_=run_block(b,benv);at,_=run_block(a,aenv)
  assert bt["events"]==at["events"],(bp["name"],n,"opaque event order")
  bb=normalized_boundary(bt["term"],bp,ap,states);ab=normalized_boundary(at["term"],ap,ap,states)
  assert bb==ab,(bp["name"],n,"edge/return")
  rows[n]=dict(before_complete=b["raw"],after_complete=a["raw"],ordered_opaque_events=bt["events"],same_boundary=bb,removed_parameters=absent,arbitrary_values_not_sampled=True)
 return dict(name=bp["name"],whole_before=before,whole_after=after,constant_fixedpoint_iterations=iterations,constant_parameter_states=states,removed_constant_parameters=removed,blocks=rows,all_original_blocks_related=True,all_FP_memory_Saved_and_checked_events_in_same_order=True,typed_edges_and_return_values_equal=True)
def independent_dimensions(before,after,helper,effect):
 bp,ap,hp=parse_whole(before),parse_whole(after),parse_whole(helper)
 assert bp["header"]==ap["header"]and bp["order"]==ap["order"]
 assert hp["name"]=="capacity_f32_nll_dimensions_r46_v1"and hp["params"]==[("dim_s","mutbuf"),("dim_input","u64"),("dim_mode","u64")]
 assert hp["returns"]==["u64"]and hp["effects"]==["read","write","trap"]and hp["order"]==["dim"]
 hb=hp["blocks"]["dim"];assert all(o["op"]in PURE|{"const","call"}for o in hb["ops"])
 calls=[o for o in hb["ops"]if o["op"]=="call"]
 assert [o["attrs"]for o in calls]==[{"function":"dptr"}]+[{"function":"r43_local_getw_scan3920v1_19"}]*4
 assert [o["args"]for o in calls]==[["dim_s","dim_input"],["dim_s","dim_p"],["dim_s","dim_a96"],["dim_s","dim_a96"],["dim_s","dim_a104"]]
 hb_defs={o["dst"]:o for o in hb["ops"]}
 for off in(96,104):
  assert hb_defs["dim_"+str(off)]["attrs"]=={"value":off}
  o=hb_defs["dim_a"+str(off)];assert o["op"]=="int.add.wrap"and o["args"]==["dim_p","dim_"+str(off)]and not o["attrs"]
 expected_modes={n:(1 if n=="selected"else 0)for n in("start","loop","selected","cascade0","cascade1","cascade2","cascade3","cascade4","cascade5","cascade6")}
 rows={};modes={};spliced=before
 edits=sorted(effect["edits"],key=lambda e:e["old_offset"]);last=0;parts=[];shift=0
 assert len(edits)==10 and {e["block"]:e["mode"]for e in edits}==expected_modes
 for e in edits:
  at=e["old_offset"];assert at>=last and before[at:at+len(e["before"])]==e["before"]
  assert e["new_offset"]==at+shift
  parts.extend((before[last:at],e["after"]));last=at+len(e["before"]);shift+=len(e["after"])-len(e["before"])
 parts.append(before[last:]);assert "".join(parts)==after
 back=after
 for e in reversed(edits):
  at=e["new_offset"];assert back[at:at+len(e["after"])]==e["after"];back=back[:at]+e["before"]+back[at+len(e["after"]):]
 assert back==before
 for n in bp["order"]:
  b,a=bp["blocks"][n],ap["blocks"][n]
  assert b["params"]==a["params"]and b["term"]==a["term"]
  env={f:("block_argument",n,f,t)for f,t in b["params"]}
  bt,_=run_block(b,dict(env));at,_=run_block(a,dict(env),hp)
  assert bt["events"]==at["events"]and bt["term"]==at["term"],(n,"dimension event/boundary")
  if n in expected_modes:
   assert len(at["inlined"])==1
   call=at["inlined"][0];assert call["mode"]==expected_modes[n]and call["events_end"]-call["events_start"]==5
   events=at["events"][call["events_start"]:call["events_end"]]
   assert [x["attrs"]["function"]for x in events]==["dptr"]+["r43_local_getw_scan3920v1_19"]*4
   assert events[2]["arguments"]==events[3]["arguments"]and events[2]is not events[3]
   modes[n]=call
  else:assert b["raw"]==a["raw"]and not at["inlined"]
  rows[n]=dict(before_complete=b["raw"],after_complete=a["raw"],ordered_opaque_events=bt["events"],complete_boundary=bt["term"],fixed_mode_expansion=at["inlined"])
 assert {n:r["mode"]for n,r in modes.items()}==expected_modes
 return dict(whole_before=before,whole_after=after,complete_helper=helper,blocks=rows,modes=modes,all10_calls_proved_for_arbitrary_u64_read_returns=True,duplicate_offset96_return_tokens_distinct=True,no_checked_or_floating_operation_added_to_helper=True,full_function_inverse=True)

def entry_origins(parsed):
 states={n:{v:({("entry",i)}if n==parsed["entry"]else set())for i,(v,t)in enumerate(b["params"])}for n,b in parsed["blocks"].items()}
 count=0
 while True:
  old=copy.deepcopy(states);count+=1;assert count<1000
  for n,b in parsed["blocks"].items():
   env={v:set(x)for v,x in old[n].items()}
   for o in b["ops"]:env[o["dst"]]={("local",n,o["dst"])}
   for d,aa in b["term"].get("edges",[]):
    for(p,t),a in zip(parsed["blocks"][d]["params"],aa):states[d][p]|=env[a]
  if old==states:break
 return states,count
def reachable_omitting(parsed,edge=None):
 seen=set();queue=[parsed["entry"]]
 while queue:
  n=queue.pop()
  if n in seen:continue
  seen.add(n)
  for i,(dest,args)in enumerate(parsed["blocks"][n]["term"].get("edges",[])):
   if edge!=(n,i):queue.append(dest)
 return seen
def constructor_gate_and_sites(body,guard,targets):
 p=parse_whole(body);b=p["blocks"]["start"];ops=b["ops"];t=b["term"]
 assert len(ops)==3 and ops[0]["op"]=="call"and ops[0]["attrs"]=={"function":guard}
 assert ops[1]["op"]=="const"and ops[1]["attrs"]=={"value":0}and ops[1]["type"]=="u64"
 assert ops[2]["op"]=="compare.ne"and ops[2]["args"]==[ops[0]["dst"],ops[1]["dst"]]and not ops[2]["attrs"]
 assert t["kind"]=="branch"and t["condition"]==ops[2]["dst"]and[d for d,aa in t["edges"]]==["create","zero"]
 assert p["blocks"]["zero"]["term"]["kind"]=="ret"
 states,iterations=entry_origins(p);sites={}
 for n,b in p["blocks"].items():
  env={a:set(v)for a,v in states[n].items()}
  for o in b["ops"]:
   if o["op"]=="call"and o["attrs"].get("function")in targets:
    target_name=o["attrs"]["function"];assert target_name not in sites
    assert n not in reachable_omitting(p,("start",0))and"create"in p["dominators"][n]
    for i,a in enumerate(o["args"][:3]):assert env[a]=={("entry",i)}
    if guard!="classnll3410_admit":assert env[o["args"][3]]=={("entry",3)}
    sites[target_name]=dict(block=n,line=o["line"],parameter_origins=[sorted(env[a])for a in o["args"]],create_dominates=True,zero_guard_route_cannot_reach=True)
   env[o["dst"]]={("local",n,o["dst"])}
 assert set(sites)==set(targets)
 return dict(whole_body=body,start_whole=p["blocks"]["start"]["raw"],guard_result_zero_branch="zero",arbitrary_u64_nonzero_branch="create",origin_fixedpoint_iterations=iterations,sites=sites,all_call_sites_guarded=True)
