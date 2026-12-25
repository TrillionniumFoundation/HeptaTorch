import json,re
PURE=frozenset(("int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or","bit.xor","bool.and","bool.or","bool.not","compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge","select"))
MASK=(1<<64)-1
INSN=re.compile(r'  (\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (.*))?')
def split_function(text):
 header,tail=text.split("\nblock ",1);tail="block "+tail
 assert tail.endswith("end\n")
 parts=[p for p in re.split(r"(?=^block )",tail[:-4],flags=re.M)if p]
 rows=[]
 for part in parts:
  lines=part.splitlines();m=re.fullmatch(r"block (\w+)\(([^()]*)\)",lines[0]);assert m,lines[0]
  params=[p.split(":")for p in m[2].split(",")]if m[2]else[]
  assert all(len(p)==2 for p in params)
  for line in lines[1:-1]:assert INSN.fullmatch(line),line
  assert lines[-1].startswith(("  ret(","  jump ","  branch ")),lines[-1]
  rows.append((m[1],params,lines))
 return header,rows
def instruction(line):
 m=INSN.fullmatch(line);assert m,line
 dst,ty,op,argv,attrtext=m.groups()
 return dst,ty,op,argv.split(",")if argv else[],json.loads(attrtext)if attrtext else{},attrtext
def term_names(text):
 if text.startswith("  ret("):return [x for x in text[6:-1].split(",")if x]
 result=[]
 if text.startswith("  branch "):result.append(text.split()[1])
 for m in re.finditer(r"\w+\(([^()]*)\)",text):result.extend(m[1].split(",")if m[1]else[])
 return result
def replace_term(text,alias):
 if text.startswith("  ret("):return "  ret("+",".join(alias[x]for x in term_names(text))+")"
 if text.startswith("  branch "):
  m=re.fullmatch(r"  branch (\w+) (.*)",text);assert m;text="  branch "+alias[m[1]]+" "+m[2]
 def edge(m):return m[1]+"("+",".join(alias[x]for x in m[2].split(","))+")"if m[2]else m[0]
 return re.sub(r"(\w+)\(([^()]*)\)",edge,text)
class Symbolic:
 def __init__(self):
  self.nodes=[];self.intern={};self.constants={}
 def node(self,value):
  key=json.dumps(value,sort_keys=True,separators=(",",":"))
  if key not in self.intern:self.intern[key]=len(self.nodes);self.nodes.append(value)
  return self.intern[key]
 def const(self,ty,value):
  if ty=="u64":assert type(value)is int and 0<=value<=MASK
  n=self.node(["constant",ty,value]);self.constants[n]=(ty,value);return n
 def pure(self,op,ty,args,attrs):
  assert op in PURE and attrs=={}
  vals=[self.constants.get(v)for v in args]
  if ty=="u64":
   zero=self.const("u64",0);one=self.const("u64",1);mask=self.const("u64",MASK)
   if op in("int.add.wrap","bit.or","bit.xor"):
    assert len(args)==2
    if args[0]==zero:return args[1]
    if args[1]==zero:return args[0]
   if op=="int.sub.wrap"and args[1]==zero:return args[0]
   if op=="int.mul.wrap":
    if zero in args:return zero
    if args[0]==one:return args[1]
    if args[1]==one:return args[0]
   if op=="bit.and":
    if zero in args:return zero
    if args[0]==mask:return args[1]
    if args[1]==mask:return args[0]
   if len(args)==2 and all(v is not None and v[0]=="u64"for v in vals):
    a,b=[v[1]for v in vals]
    if op=="int.add.wrap":return self.const("u64",(a+b)&MASK)
    if op=="int.sub.wrap":return self.const("u64",(a-b)&MASK)
    if op=="int.mul.wrap":return self.const("u64",(a*b)&MASK)
    if op=="bit.and":return self.const("u64",a&b)
    if op=="bit.or":return self.const("u64",a|b)
    if op=="bit.xor":return self.const("u64",a^b)
  if op=="select"and args[1]==args[2]:return args[1]
  return self.node(["pure",op,ty,args,attrs])
 def run(self,params,lines):
  env={n:self.node(["parameter",n,t])for n,t in params};events=[]
  for line in lines[1:-1]:
   dst,ty,op,argv,attrs,_=instruction(line);args=[env[x]for x in argv]
   if op=="const":assert not args and set(attrs)=={"value"};v=self.const(ty,attrs["value"])
   elif op in PURE:v=self.pure(op,ty,args,attrs)
   else:events.append([op,ty,args,attrs]);v=self.node(["opaque_result",len(events)-1,op,ty,args,attrs])
   assert dst not in env;env[dst]=v
  term=lines[-1]
  if term.startswith("  ret("):terminator=["ret",[env[x]for x in term_names(term)]]
  else:
   edges=[[m[1],[env[x]for x in m[2].split(",")]if m[2]else[]]for m in re.finditer(r"(\w+)\(([^()]*)\)",term)]
   if term.startswith("  branch "):terminator=["branch",env[term.split()[1]],edges]
   else:assert term.startswith("  jump ");terminator=["jump",edges]
  return events,terminator
def verify_pair(before,after):
 bh,bb=split_function(before);ah,ab=split_function(after)
 assert bh==ah and [x[0]for x in bb]==[x[0]for x in ab]
 result={}
 for (name,params,bl),(an,ap,al)in zip(bb,ab):
  assert name==an and params==ap and bl[0]==al[0]
  model=Symbolic();be,bt=model.run(params,bl);ae,at=model.run(ap,al)
  assert be==ae and bt==at,("effect/control mismatch",name)
  result[name]={"complete_block_before":"\n".join(bl)+"\n","complete_block_after":"\n".join(al)+"\n","ordered_opaque_events":be,"terminator":bt,"symbolic_nodes":model.nodes,"arbitrary_parameters_and_opaque_results":True}
 return {"whole_before":before,"whole_after":after,"blocks":result,"unchanged_header_and_block_parameters":True,"all_memory_FP_calls_checks_and_opaque_operations_in_original_order":True,"all_control_destinations_and_values_preserved":True}
def transform_function(text):
 header,rows=split_function(text);out=[];changes=[]
 for name,params,lines in rows:
  model=Symbolic();env={n:model.node(["parameter",n,t])for n,t in params}
  alias={n:n for n,t in params};available={v:n for n,v in env.items()};events=[];made=[]
  for line in lines[1:-1]:
   dst,ty,op,argv,attrs,attrtext=instruction(line);args=[env[x]for x in argv];rewritten=[alias[x]for x in argv]
   if op=="const":
    assert not args and set(attrs)=={"value"};v=model.const(ty,attrs["value"])
   elif op in PURE:v=model.pure(op,ty,args,attrs)
   else:events.append([op,ty,args,attrs]);v=model.node(["opaque_result",len(events)-1,op,ty,args,attrs])
   assert dst not in env;env[dst]=v
   if op=="const"or op in PURE:
    if v in available:
     alias[dst]=available[v];changes.append({"block":name,"before_line":line,"after_line":None,"rule":"reuse_identical_immutable_value","replacement":available[v]});continue
    if v in model.constants:
     assert model.constants[v][0]==ty
     newline="  "+dst+":"+ty+' = const() {"value":'+json.dumps(model.constants[v][1],separators=(",",":"))+"}"
    else:newline="  "+dst+":"+ty+" = "+op+"("+",".join(rewritten)+")"+(" "+attrtext if attrtext else"")
   else:newline="  "+dst+":"+ty+" = "+op+"("+",".join(rewritten)+")"+(" "+attrtext if attrtext else"")
   available[v]=dst;alias[dst]=dst;made.append(newline)
   if newline!=line:changes.append({"block":name,"before_line":line,"after_line":newline,"rule":"constant_identity_or_same_value_operand_substitution"})
  term=replace_term(lines[-1],alias);needed=set(term_names(term));kept=[]
  for line in reversed(made):
   dst,ty,op,argv,attrs,attrtext=instruction(line)
   if (op=="const"or op in PURE)and dst not in needed:
    changes.append({"block":name,"before_line":line,"after_line":None,"rule":"unused_nontrapping_immutable_value"});continue
   needed.discard(dst);needed.update(argv);kept.append(line)
  assert needed<={n for n,t in params},(name,needed,params)
  if term!=lines[-1]:changes.append({"block":name,"before_line":lines[-1],"after_line":term,"rule":"same_value_terminator_operand_substitution"})
  out.append("\n".join([lines[0],*reversed(kept),term])+"\n")
 after=header+"\n"+"".join(out)+"end\n"
 proof=verify_pair(text,after)
 return after,changes,proof
def apply_full(defs,before_after):
 out=dict(defs)
 for name,row in before_after.items():
  assert out[name].decode()==row["before"]
  produced,changes,proof=transform_function(row["before"])
  assert produced==row["after"]
  out[name]=produced.encode()
 return out

def _edges(term):
 return [(m[1],m[2].split(",")if m[2]else[])for m in re.finditer(r"(\w+)\(([^()]*)\)",term)]
def project_dead_block_parameters(text):
 header,rows=split_function(text);entry=re.search(r" entry\((\w+)\)$",header)[1]
 blocks={n:(params,lines)for n,params,lines in rows};live={}
 for n,params,lines in rows:
  pnames={x for x,t in params};direct=set()
  for line in lines[1:-1]:direct.update(instruction(line)[3])
  term=lines[-1]
  if term.startswith("  ret("):direct.update(term_names(term))
  elif term.startswith("  branch "):direct.add(term.split()[1])
  else:assert term.startswith("  jump ")
  live[n]={i for i,(p,t)in enumerate(params)if p in direct}
  if n==entry:live[n]=set(range(len(params)))
 iterations=[]
 while True:
  old={n:set(v)for n,v in live.items()}
  for n,params,lines in rows:
   indices={p:i for i,(p,t)in enumerate(params)}
   if lines[-1].startswith("  ret("):continue
   for target,args in _edges(lines[-1]):
    tp=blocks[target][0];assert len(args)==len(tp)
    for i in old[target]:
     if args[i]in indices:live[n].add(indices[args[i]])
  iterations.append({n:sorted(v)for n,v in live.items()})
  if live==old:break
 assert live[entry]==set(range(len(blocks[entry][0])))
 out=[];changes={}
 for n,params,lines in rows:
  kept=[p for i,p in enumerate(params)if i in live[n]]
  newhead="block "+n+"("+",".join(p+":"+t for p,t in kept)+")"
  term=lines[-1]
  if not term.startswith("  ret("):
   def edge(m):
    target=m[1];args=m[2].split(",")if m[2]else[]
    return target+"("+",".join(v for i,v in enumerate(args)if i in live[target])+")"
   term=re.sub(r"(\w+)\(([^()]*)\)",edge,term)
  newlines=[newhead,*lines[1:-1],term]
  if newlines!=lines:changes[n]={"whole_block_before":"\n".join(lines)+"\n","whole_block_after":"\n".join(newlines)+"\n","kept_indices":sorted(live[n]),"removed_parameters":[{"index":i,"name":p,"type":t}for i,(p,t)in enumerate(params)if i not in live[n]]}
  out.append("\n".join(newlines)+"\n")
 after=header+"\n"+"".join(out)+"end\n"
 ah,ab=split_function(after);assert ah==header and [n for n,p,l in ab]==[n for n,p,l in rows]
 checks={}
 for (n,ps,ls),(an,aps,als)in zip(rows,ab):
  assert n==an and ls[1:-1]==als[1:-1]and aps==[p for i,p in enumerate(ps)if i in live[n]]
  defined={p for p,t in aps}
  for line in als[1:-1]:
   dst,ty,op,args,attrs,_=instruction(line);assert set(args)<=defined,(n,"undefined input",set(args)-defined);assert dst not in defined;defined.add(dst)
  assert set(term_names(als[-1]))<=defined,(n,"undefined terminator",set(term_names(als[-1]))-defined)
  if ls[-1].startswith("  ret("):assert ls[-1]==als[-1]
  else:
   if ls[-1].startswith("  branch "):assert ls[-1].split()[1]==als[-1].split()[1]
   else:assert ls[-1].startswith("  jump ")and als[-1].startswith("  jump ")
   olde=_edges(ls[-1]);newe=_edges(als[-1]);assert [d for d,a in olde]==[d for d,a in newe]
   for (target,args),(dest,nargs)in zip(olde,newe):assert nargs==[a for i,a in enumerate(args)if i in live[target]]
  removed={p for i,(p,t)in enumerate(ps)if i not in live[n]}
  raw_direct=set()
  for line in ls[1:-1]:raw_direct.update(instruction(line)[3])
  if ls[-1].startswith("  ret("):raw_direct.update(term_names(ls[-1]))
  elif ls[-1].startswith("  branch "):raw_direct.add(ls[-1].split()[1])
  assert not(removed&raw_direct)
  checks[n]={"kept_parameters":[{"index":i,"name":p,"type":t}for i,(p,t)in enumerate(ps)if i in live[n]],"all_original_instructions_unchanged":True,"all_original_control_destinations_and_conditions_unchanged":True,"removed_only_unconsumed_phi_parameters":True}
 assert [(op,args,attrs)for n,p,ls in rows for dst,ty,op,args,attrs,rawattr in map(instruction,ls[1:-1])]==[(op,args,attrs)for n,p,ls in ab for dst,ty,op,args,attrs,rawattr in map(instruction,ls[1:-1])]
 return after,{"whole_before":text,"whole_after":after,"entry_unchanged":entry,"liveness_iterations":iterations,"blocks":checks,"changed_blocks":changes,"all_instruction_bytes_unchanged":True,"public_function_header_exact":True,"arbitrary_values_and_all_original_control_paths":True}

def parse_terminator(term):
 if term.startswith("  ret("):return {"kind":"ret","args":term_names(term)}
 edges=_edges(term)
 if term.startswith("  jump "):
  assert len(edges)==1
  return {"kind":"jump","edges":edges}
 m=re.fullmatch(r"  branch (\w+) (\w+)\(([^()]*)\) (\w+)\(([^()]*)\)",term);assert m,term
 assert len(edges)==2
 return {"kind":"branch","condition":m[1],"edges":edges}
def render_terminator(t):
 if t["kind"]=="ret":return "  ret("+",".join(t["args"])+")"
 es=["%s(%s)"%(n,",".join(a))for n,a in t["edges"]]
 if t["kind"]=="jump":return "  jump "+es[0]
 return "  branch "+t["condition"]+" "+" ".join(es)
def substitute_terminator(t,m):
 if t["kind"]=="ret":return {"kind":"ret","args":[m[x]for x in t["args"]]}
 out={"kind":t["kind"],"edges":[(n,[m[x]for x in a])for n,a in t["edges"]]}
 if t["kind"]=="branch":out["condition"]=m[t["condition"]]
 return out
def cfg_forwarding_projection(text):
 header,rows=split_function(text);entry=re.search(r" entry\((\w+)\)$",header)[1]
 blocks={n:{"params":ps,"lines":list(ls)}for n,ps,ls in rows};assert len(blocks)==len(rows)
 original={n:{"params":list(ps),"lines":list(ls)}for n,ps,ls in rows}
 transitions=[];iteration=0;seen={}
 def validate():
  for n,b in blocks.items():
   defined={p for p,t in b["params"]}
   for line in b["lines"][1:-1]:
    dst,ty,op,args,attrs,_=instruction(line);assert set(args)<=defined and dst not in defined,(n,line);defined.add(dst)
   t=parse_terminator(b["lines"][-1]);assert set(term_names(b["lines"][-1]))<=defined,(n,"terminator")
   for dest,args in t.get("edges",[]):
    assert dest in blocks and len(args)==len(blocks[dest]["params"]),(n,dest)
 def transparent(dest,args):
  target=blocks[dest]
  if dest==entry or len(target["lines"])!=2:return None
  assert len(args)==len(target["params"])
  mapping={p:v for(p,t),v in zip(target["params"],args)}
  return target,mapping,substitute_terminator(parse_terminator(target["lines"][-1]),mapping)
 validate()
 while True:
  changed=False;iteration+=1;assert iteration<1000
  for n,_,_ in rows:
   b=blocks[n];old=b["lines"][-1];t=parse_terminator(old);new=None;reason=None
   if t["kind"]=="jump":
    dest,args=t["edges"][0];r=transparent(dest,args)
    if r is not None and dest!=n:
     target,mapping,resolved=r
     proposed=render_terminator(resolved)
     if proposed!=old and proposed not in seen.get(n,set()):
      new=proposed;reason={"rule":"inline_instruction_free_target","destination":dest,"whole_target_block":"\n".join(target["lines"])+"\n","parameter_mapping":mapping,"mapped_terminator":resolved}
   elif t["kind"]=="branch":
    for edge_index,(dest,args)in enumerate(t["edges"]):
     r=transparent(dest,args)
     if r is None or dest==n:continue
     target,mapping,resolved=r;chosen=None
     if resolved["kind"]=="jump":chosen=resolved["edges"][0];guard=None
     elif resolved["kind"]=="branch"and resolved["condition"]==t["condition"]:
      chosen=resolved["edges"][edge_index];guard={"same_original_condition":t["condition"],"value_on_taken_edge":edge_index==0}
     else:continue
     nt={"kind":"branch","condition":t["condition"],"edges":list(t["edges"])};nt["edges"][edge_index]=chosen
     proposed=render_terminator(nt)
     if proposed==old or proposed in seen.get(n,set()):continue
     new=proposed;reason={"rule":"inline_empty_edge_with_known_branch_value","edge_index":edge_index,"destination":dest,"whole_target_block":"\n".join(target["lines"])+"\n","parameter_mapping":mapping,"mapped_terminator":resolved,"guard":guard};break
   if new is not None:
    assert b["lines"][1:-1]==original[n]["lines"][1:-1]
    seen.setdefault(n,set()).add(old);seen[n].add(new)
    transitions.append({"iteration":iteration,"block":n,"before_terminator":old,"after_terminator":new,**reason})
    b["lines"][-1]=new;changed=True;validate()
  if not changed:break
 reachable={entry};pending=[entry]
 while pending:
  n=pending.pop()
  for dest,args in parse_terminator(blocks[n]["lines"][-1]).get("edges",[]):
   if dest not in reachable:reachable.add(dest);pending.append(dest)
 removed={n for n,b in blocks.items()if n not in reachable and len(b["lines"])==2}
 # Keep unreachable nonempty blocks byte-for-byte; only eliminate instruction-free forwarding blocks.
 kept=[n for n,ps,ls in rows if n not in removed]
 for n in kept:
  for dest,args in parse_terminator(blocks[n]["lines"][-1]).get("edges",[]):assert dest not in removed
 after=header+"\n"+"".join("\n".join(blocks[n]["lines"])+"\n"for n in kept)+"end\n"
 # Re-execute every individual step from complete original blocks independently.
 replay={n:list(ls)for n,ps,ls in rows};params={n:ps for n,ps,ls in rows}
 for step in transitions:
  n=step["block"];assert replay[n][-1]==step["before_terminator"]
  d=step["destination"];assert step["whole_target_block"]=="\n".join(replay[d])+"\n"and len(replay[d])==2 and d!=entry
  bt=parse_terminator(replay[n][-1])
  if step["rule"]=="inline_instruction_free_target":
   assert bt["kind"]=="jump";dest,args=bt["edges"][0];assert dest==d
   mapping={p:v for(p,t),v in zip(params[d],args)}
   result=substitute_terminator(parse_terminator(replay[d][-1]),mapping)
  else:
   assert bt["kind"]=="branch";ei=step["edge_index"];dest,args=bt["edges"][ei];assert dest==d
   mapping={p:v for(p,t),v in zip(params[d],args)}
   target=substitute_terminator(parse_terminator(replay[d][-1]),mapping);assert target==step["mapped_terminator"]
   if target["kind"]=="jump":chosen=target["edges"][0];assert step["guard"]is None
   else:
    assert target["kind"]=="branch"and target["condition"]==bt["condition"]
    assert step["guard"]=={"same_original_condition":bt["condition"],"value_on_taken_edge":ei==0}
    chosen=target["edges"][ei]
   result={"kind":"branch","condition":bt["condition"],"edges":list(bt["edges"])};result["edges"][ei]=chosen
  assert mapping==step["parameter_mapping"]and render_terminator(result)==step["after_terminator"]
  replay[n][-1]=step["after_terminator"]
 assert all(replay[n]==blocks[n]["lines"]for n in blocks)
 assert all(original[n]["lines"][1:-1]==blocks[n]["lines"][1:-1]for n in blocks)
 assert [(n,line)for n,ps,ls in rows for line in ls[1:-1]]==[(n,line)for n in kept for line in blocks[n]["lines"][1:-1]]
 proof={"whole_before":text,"whole_after":after,"public_header_and_entry_unchanged":True,"original_instruction_bytes_and_order_unchanged":True,"transitions":transitions,"reachable_after":sorted(reachable),"removed_instruction_free_blocks":sorted(removed),"termination_or_divergence_and_all_opaque_events_preserved_by_local_bisimulation":True}
 return after,proof

def constant_parameter_projection(text):
 header,rows=split_function(text);entry=re.search(r" entry\((\w+)\)$",header)[1]
 blocks={n:(ps,ls)for n,ps,ls in rows}
 reachable={entry};pending=[entry]
 while pending:
  n=pending.pop()
  for d,a in parse_terminator(blocks[n][1][-1]).get("edges",[]):
   if d not in reachable:reachable.add(d);pending.append(d)
 bottom=("bottom",);top=("arbitrary",)
 state={n:[top if n==entry or n not in reachable else bottom for p,t in ps]for n,ps,ls in rows}
 def join(a,b):
  if a==bottom:return b
  if b==bottom:return a
  return a if a==b else top
 def values(n):
  ps,ls=blocks[n];env={p:v for(p,t),v in zip(ps,state[n])}
  for line in ls[1:-1]:
   dst,ty,op,args,attrs,_=instruction(line)
   if op=="const"and ty in ("u64","bool"):
    assert not args and set(attrs)=={"value"}
    val=attrs["value"]
    assert (ty=="u64"and type(val)is int and 0<=val<=MASK)or(ty=="bool"and type(val)is bool)
    env[dst]=("constant",ty,val)
   else:env[dst]=top
  return env
 iterations=[]
 for iteration in range(1,1001):
  before={n:list(v)for n,v in state.items()}
  for n,ps,ls in rows:
   if n not in reachable:continue
   env=values(n)
   for target,args in parse_terminator(ls[-1]).get("edges",[]):
    assert len(args)==len(state[target])
    if target==entry:continue
    for i,arg in enumerate(args):state[target][i]=join(state[target][i],env[arg])
  iterations.append({n:[list(v)for v in a]for n,a in state.items()})
  if state==before:break
 else:raise AssertionError("constant dataflow did not converge")
 assert all(v!=bottom for n in reachable for v in state[n])
 assert all(v==top for v in state[entry])
 removed={n:{i:v for i,v in enumerate(vals)if v[0]=="constant"}if n!=entry else{}for n,vals in state.items()}
 incoming=[]
 for n,ps,ls in rows:
  if n not in reachable:continue
  env=values(n)
  for target,args in parse_terminator(ls[-1]).get("edges",[]):
   for i,val in removed[target].items():
    assert env[args[i]]==val,(n,target,i)
    incoming.append({"from":n,"to":target,"parameter":i,"argument":args[i],"proven_value":list(val)})
 out=[];changed={}
 for n,ps,ls in rows:
  kept=[v for i,v in enumerate(ps)if i not in removed[n]]
  newhead="block "+n+"("+",".join(p+":"+t for p,t in kept)+")"
  constants=[]
  for i,(p,t)in enumerate(ps):
   if i in removed[n]:
    _,ty,val=removed[n][i];assert t==ty
    constants.append("  "+p+":"+t+' = const() {"value":'+json.dumps(val,separators=(",",":"))+"}")
  term=ls[-1]
  if not term.startswith("  ret("):
   def edge(m):
    d=m[1];args=m[2].split(",")if m[2]else[]
    return d+"("+",".join(a for i,a in enumerate(args)if i not in removed[d])+")"
   term=re.sub(r"(\w+)\(([^()]*)\)",edge,term)
  newls=[newhead,*constants,*ls[1:-1],term]
  if newls!=ls:changed[n]={"whole_before":"\n".join(ls)+"\n","whole_after":"\n".join(newls)+"\n","removed_parameters":{str(i):{"name":ps[i][0],"type":ps[i][1],"value":list(v)}for i,v in removed[n].items()}}
  out.append("\n".join(newls)+"\n")
 after=header+"\n"+"".join(out)+"end\n"
 ah,ar=split_function(after);assert ah==header
 for(n,ps,ls),(an,aps,als)in zip(rows,ar):
  assert n==an and als[1+len(removed[n]):-1]==ls[1:-1]
  defined={p for p,t in aps}
  for line in als[1:-1]:
   dst,ty,op,args,attrs,_=instruction(line);assert set(args)<=defined and dst not in defined;defined.add(dst)
  assert set(term_names(als[-1]))<=defined
 return after,{"whole_before":text,"whole_after":after,"entry_public_ABI_unchanged":True,"arbitrary_entry_values_and_opaque_results":True,"reachable":sorted(reachable),"fixed_point_iterations":iterations,"every_reachable_incoming_value_verified":incoming,"blocks":changed,"all_original_instructions_and_their_order_unchanged":True,"only_nontrapping_const_definitions_added":True}
def terminal_block_projection(text):
 header,rows=split_function(text);entry=re.search(r" entry\((\w+)\)$",header)[1]
 def normalized(ps,ls):
  env={p:"parameter_"+str(i)for i,(p,t)in enumerate(ps)};ins=[]
  for i,line in enumerate(ls[1:-1]):
   dst,ty,op,args,attrs,rawattrs=instruction(line)
   ins.append([ty,op,[env[x]for x in args],rawattrs]);env[dst]="result_"+str(i)
  assert ls[-1].startswith("  ret(")
  return {"parameter_types":[t for p,t in ps],"instructions":ins,"return":[env[x]for x in term_names(ls[-1])]}
 groups={};duplicates={}
 for n,ps,ls in rows:
  if n==entry or not ls[-1].startswith("  ret("):continue
  norm=normalized(ps,ls);k=json.dumps(norm,sort_keys=True)
  if k in groups:
   dn,dps,dls=groups[k]
   assert norm==normalized(dps,dls)
   duplicates[n]={"canonical":dn,"whole_original_block":"\n".join(ls)+"\n","whole_canonical_block":"\n".join(dls)+"\n","complete_alpha_normalization":norm}
  else:groups[k]=(n,ps,ls)
 out=[];edges=[]
 for n,ps,ls in rows:
  if n in duplicates:continue
  term=ls[-1]
  if not term.startswith("  ret("):
   def edge(m):
    d=m[1]
    if d in duplicates:
     c=duplicates[d]["canonical"];edges.append({"from":n,"before":m[0],"after":c+"("+m[2]+")","argument_bytes_unchanged":True});return c+"("+m[2]+")"
    return m[0]
   term=re.sub(r"(\w+)\(([^()]*)\)",edge,term)
  out.append("\n".join([*ls[:-1],term])+"\n")
 after=header+"\n"+"".join(out)+"end\n";ah,ar=split_function(after);assert ah==header
 for n,ps,ls in ar:
  original=next((op,ol)for on,op,ol in rows if on==n);assert ps==original[0]and ls[:-1]==original[1][:-1]
  for d,a in parse_terminator(ls[-1]).get("edges",[]):assert d not in duplicates
 return after,{"whole_before":text,"whole_after":after,"entry_public_ABI_unchanged":True,"merged_blocks":duplicates,"incoming_edge_rebindings":edges,"complete_all_operations_calls_and_return_exact_under_parameter_SSA_alpha_renaming":True}
def full_local_cfg_projection(text):
 a,p1=cfg_forwarding_projection(text)
 b,p2=constant_parameter_projection(a)
 c,changes,p3=transform_function(b)
 d,p4=project_dead_block_parameters(c)
 e,p5=terminal_block_projection(d)
 f,p6=project_dead_block_parameters(e)
 return f,{"forwarding":p1,"constant_parameters":p2,"pure_constant_cleanup":p3,"pure_cleanup_changes":changes,"liveness1":p4,"terminal_blocks":p5,"liveness2":p6}
