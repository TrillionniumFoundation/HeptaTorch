import copy,json,re
def pnames(s):
 if not s:return []
 out=[]
 for item in s.split(","):
  m=re.fullmatch(r"(\w+):(mutbuf|u64|bool|f32|f64)",item);assert m,("parameter",item)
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
def role(bn,p):
 assert p.startswith(bn+"_"),(bn,p)
 r=p[len(bn)+1:];assert r in("s","input","target","weight","out","mode"),(bn,p)
 return r
def alpha_ops(b,mode=None):
 env={p:("p",role(b["name"],p),ty)for p,ty in b["params"]}
 if mode is not None and b["name"]+"_mode"in env:env[b["name"]+"_mode"]=("constant","u64",mode)
 sequence=[]
 for i,o in enumerate(b["ops"]):
  sequence.append(dict(type=o["type"],op=o["op"],arguments=[env[v]for v in o["args"]],attrs=o["attrs"],rawattrs=o["rawattrs"]))
  env[o["dst"]]=("result",i,o["type"])
 return sequence,env
def plain_term(t,env):
 if t["kind"]=="ret":return dict(kind="ret",values=[env[v]for v in t["values"]])
 out=dict(kind=t["kind"],edges=[dict(target=d,arguments=[env[v]for v in a])for d,a in t["edges"]])
 if t["kind"]=="branch":out["condition"]=env[t["condition"]]
 return out
def helper_edge(hm,om,d,values,mode):
 walked=[]
 while d in("weight_dispatch","weight_mode"):
  b=hm[d];assert len(values)==len(b["params"])
  env={p:v for(p,t),v in zip(b["params"],values)};events=[]
  for op in b["ops"]:
   if op["op"]=="const":
    assert op["type"]=="u64"and not op["args"]and set(op["attrs"])=={"value"}and op["attrs"]["value"]in(0,1)
    value=("constant","u64",op["attrs"]["value"])
   else:
    assert op["op"]=="compare.eq"and op["type"]=="bool"and op["attrs"]=={}and len(op["args"])==2
    a,c=[env[v]for v in op["args"]];assert a[:2]==("constant","u64")and c[:2]==("constant","u64")
    value=("constant","bool",a[2]==c[2])
   env[op["dst"]]=value;events.append(dict(line=op["line"],result=value))
  t=b["term"];assert t["kind"]=="branch";c=env[t["condition"]];assert c[:2]==("constant","bool")
  nd,aa=t["edges"][0 if c[2]else 1]
  walked.append(dict(whole_block=b["raw"],events=events,destination=nd))
  values=[env[x]for x in aa];d=nd
 assert d in om,(mode,d)
 by_role={role(d,p):v for(p,ty),v in zip(hm[d]["params"],values)}
 return dict(target=d,arguments=[by_role[role(d,p)]for p,ty in om[d]["params"]]),walked
def helper_term(hm,om,t,env,mode):
 if t["kind"]=="ret":return plain_term(t,env),[]
 rows=[];walks=[]
 for d,a in t["edges"]:
  row,walk=helper_edge(hm,om,d,[env[x]for x in a],mode);rows.append(row);walks+=walk
 out=dict(kind=t["kind"],edges=rows)
 if t["kind"]=="branch":out["condition"]=env[t["condition"]]
 return out,walks
def prefix_guard(parsed,guard,success="create"):
 b=parsed["blocks"]["start"];ops=b["ops"];t=b["term"]
 assert len(ops)==3 and ops[0]["op"]=="call"and ops[0]["attrs"]=={"function":guard}
 assert ops[1]["op"]=="const"and ops[1]["type"]=="u64"and ops[1]["attrs"]=={"value":0}
 assert ops[2]["op"]=="compare.ne"and ops[2]["args"]==[ops[0]["dst"],ops[1]["dst"]]and not ops[2]["attrs"]
 assert t["kind"]=="branch"and t["condition"]==ops[2]["dst"]and[d for d,a in t["edges"]]==[success,"zero"]
 zero=parsed["blocks"]["zero"];assert len(zero["ops"])==1 and zero["ops"][0]["op"]=="const"and zero["ops"][0]["attrs"]=={"value":0}and zero["term"]==dict(kind="ret",values=[zero["ops"][0]["dst"]])
 return dict(whole_start=b["raw"],callee=guard,all_u64_guard_results_partitioned=dict(zero="zero",arbitrary_nonzero=success),zero_block=zero["raw"])
def saved_block_order(hp,bn,slot,source_role,creator):
 b=hp["blocks"][bn];ops=b["ops"];calls=[(i,o)for i,o in enumerate(ops)if o["op"]=="call"]
 assert [o["attrs"]["function"]for i,o in calls]==[creator,"dptr","putw"]
 (ci,c),(di,d),(wi,w)=calls
 assert c["args"][:2]==[bn+"_s",bn+"_"+source_role]
 consts={o["dst"]:o["attrs"]["value"]for o in ops if o["op"]=="const"}
 if creator=="saved_create":assert len(c["args"])==3 and consts[c["args"][2]]==0
 else:assert len(c["args"])==2
 assert d["args"]==[bn+"_s",bn+"_out"]
 assert w["args"][0]==bn+"_s"and w["args"][2]==c["dst"]
 address=next(o for o in ops if o["dst"]==w["args"][1])
 assert address["op"]=="int.add.wrap"and address["args"][0]==d["dst"]and consts[address["args"][1]]==slot
 checks=[(i,o)for i,o in enumerate(ops)if o["op"]=="compare.ne"and o["args"][0]==c["dst"]]
 assert len(checks)==1
 qi,cq=checks[0];assert consts[cq["args"][1]]==0 and ci<di<wi<qi
 assert b["term"]["kind"]=="branch"and b["term"]["condition"]==cq["dst"]and b["term"]["edges"][1]==("zero",[])
 return dict(whole_block=b["raw"],saved_source_role=source_role,slot=slot,creator=creator,creator_index=ci,dptr_index=di,putw_index=wi,failure_compare_index=qi,zero_saved_handle_is_written_before_failure_return=True,original_checked_or_wrapping_address_operations_preserved=True)
def independent_tail_proof(before,after,helper,modes):
 hp=parse_whole(helper);hm=hp["blocks"]
 assert hp["name"]=="capacity_f32_nll_saved_tail_r46_v1"and hp["entry"]=="record"and[ty for p,ty in hp["params"]]==["mutbuf","u64","u64","u64","u64","u64"]
 assert hp["order"]==["record","needs_saved","save_input","save_target","weight_dispatch","weight_mode","weight_needed","save_weight","done","zero"]
 guard_names={0:"classnll3410_admit",1:"classweight3471_admit",2:"classnd3595_admit_optional"}
 proofs={}
 for name,mode in modes.items():
  bp=parse_whole(before[name]);ap=parse_whole(after[name]);om=bp["blocks"]
  assert bp["name"]==name==ap["name"]and bp["header"]==ap["header"]
  prefix=["start","create","forward","none","reduced"]
  assert bp["order"][:5]==ap["order"][:5]==prefix and ap["order"]==prefix+["record","zero"]
  assert all(om[n]["raw"]==ap["blocks"][n]["raw"]for n in prefix+["zero"])
  assert {"start","create","forward"}<=set(ap["dominators"]["record"])
  guard=prefix_guard(ap,guard_names[mode]);wr=ap["blocks"]["record"];assert wr["params"]==om["record"]["params"]
  wops=wr["ops"];expected=[("const","u64",{"value":mode})]
  if mode==0:expected.append(("const","u64",{"value":0}))
  assert len(wops)==len(expected)+1
  for op,(kind,ty,attrs)in zip(wops,expected):assert op["op"]==kind and op["type"]==ty and op["attrs"]==attrs and not op["args"]
  call=wops[-1];assert call["op"]=="call"and call["type"]=="u64"and call["attrs"]=={"function":hp["name"]}
  expected_args=["record_s","record_input","record_target",wops[1]["dst"]if mode==0 else"record_weight","record_out",wops[0]["dst"]]
  assert call["args"]==expected_args and wr["term"]==dict(kind="ret",values=[call["dst"]])
  rows={}
  for bn in bp["order"][5:]:
   ob=om[bn];nb=hm[bn];oo,oe=alpha_ops(ob);no,ne=alpha_ops(nb,mode)
   assert oo==no,(name,bn,"every original typed operation and raw attributes")
   ot=plain_term(ob["term"],oe);nt,walks=helper_term(hm,om,nb["term"],ne,mode)
   assert ot==nt,(name,bn,"complete symbolic terminator",ot,nt)
   rows[bn]=dict(whole_before=ob["raw"],whole_helper=nb["raw"],complete_alpha_operations=oo,identical_specialized_terminator=ot,dispatch_walk=walks,all_original_opaque_results_uninterpreted=True)
  dispatch_input=[("p",role("weight_dispatch",p),ty)if role("weight_dispatch",p)!="mode"else("constant","u64",mode)for p,ty in hm["weight_dispatch"]["params"]]
  edge,walk=helper_edge(hm,om,"weight_dispatch",dispatch_input,mode)
  assert edge["target"]=={0:"done",1:"save_weight",2:"weight_needed"}[mode]
  proofs[name]=dict(mode=mode,weight_contract={0:"no_weight",1:"required_weight",2:"optional_weight"}[mode],prefix_guard=guard,dominating_blocks=ap["dominators"]["record"],prefix_whole={n:om[n]["raw"]for n in prefix},literal_wrapper=wr["raw"],whole_before=before[name],whole_after=after[name],tail_bisimulation=rows,pure_dispatch=edge,pure_dispatch_walk=walk,arbitrary_u64_opaque_returns_and_failure_values=True)
 order={bn:saved_block_order(hp,bn,slot,role_,creator)for bn,slot,role_,creator in[("save_input",280,"input","saved_create"),("save_target",288,"target","saved_create"),("save_weight",296,"weight","save_public")]}
 record=hm["record"];rc=[o for o in record["ops"]if o["op"]=="call"];assert len(rc)==1 and rc[0]["attrs"]=={"function":"record"}
 consts={o["dst"]:o["attrs"]["value"]for o in record["ops"]if o["op"]=="const"};assert consts[rc[0]["args"][2]]==63270
 wn=hm["weight_needed"];assert len(wn["ops"])==2 and wn["ops"][0]["attrs"]=={"value":0}
 assert wn["ops"][1]["op"]=="compare.ne"and wn["ops"][1]["args"]==["weight_needed_weight",wn["ops"][0]["dst"]]
 assert [d for d,a in wn["term"]["edges"]]==["save_weight","done"]
 done=hm["done"];assert[o["op"]for o in done["ops"]]==["const","call","compare.eq","select"]
 assert done["ops"][0]["attrs"]=={"value":0}and done["ops"][1]["attrs"]=={"function":"r43_local_getw_scan3920v1_19"}
 assert done["ops"][1]["args"]==["done_s",done["ops"][0]["dst"]]
 assert done["ops"][2]["args"]==[done["ops"][1]["dst"],done["ops"][0]["dst"]]
 assert done["ops"][3]["args"]==[done["ops"][2]["dst"],"done_out",done["ops"][0]["dst"]]
 assert done["term"]==dict(kind="ret",values=[done["ops"][3]["dst"]])
 return dict(schema="independent_nll_saved_tail_block_bisimulation_r46_v1",parsed_helper=hp,three_modes=proofs,saved_orders=order,optional_weight_zero_nonzero_branch=wn["raw"],final_error_check=done["raw"],entry_abi_unchanged=True,only_added_operations_are_total_const_compare_and_literal_mode_forwarding=True,no_memory_or_native_witness_used=True)

