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

SHARED_NAME="capacity_f32_pointwise_forward_r46_v1"
KINDS={"native_f32_negative_preserve":6,"native_f32_silu":69,"native_f32_softsign":72,"native_f32_selu":76,"native_f32_expm1":82,"native_f32_rsqrt":83}
CHECKPOINTS=("refresh","start","failure","layout","loop","element","complete","result","record_node")
def _rename(text,mapping):
 dst,ty,op,argv,attrs,attrtext=instruction(text)
 return "  "+mapping.get(dst,dst)+":"+ty+" = "+op+"("+",".join(mapping.get(v,v)for v in argv)+")"+(" "+attrtext if attrtext else"")
def _row(name,params,lines):
 return "block "+name+"("+",".join(n+":"+t for n,t in params)+")\n"+"\n".join(lines)+"\n"
def _state(prefix,number):
 return [(prefix+"s","mutbuf"),*[(prefix+x,"u64")for x in("x","y","g","n","i")[:number-1]]]
def _names(params):return ",".join(n for n,t in params)
def _kind_params(base,prefix,word=False,value=False):
 ps=_state(prefix,base)+[(prefix+"k","u64")]
 if word:ps.append((prefix+"word","u64"))
 if value:ps.append((prefix+"value","u64"))
 return ps
def build_shared(bodies):
 assert set(bodies)==set(KINDS)
 base=bodies["native_f32_expm1"];h,rows=split_function(base)
 blockmap={n:(ps,ls)for n,ps,ls in rows}
 assert tuple(blockmap)==CHECKPOINTS
 out=[]
 for block,params,lines in rows:
  if block in("failure","result"):out.append("\n".join(lines)+"\n");continue
  kindvar="shared_kind_"+block
  par=params+[(kindvar,"u64")]
  if block=="layout":
   out.append(_row("layout",par,[
    '  layout_silu_tag:u64 = const() {"value":69}',
    "  layout_is_silu:bool = compare.eq("+kindvar+",layout_silu_tag)",
    "  branch layout_is_silu layout_silu("+_names(par)+") layout_check_softsign("+_names(par)+")"]))
   cp=_kind_params(5,"lc_")
   out.append(_row("layout_check_softsign",cp,[
    '  lc_softsign_tag:u64 = const() {"value":72}',
    "  lc_is_softsign:bool = compare.eq(lc_k,lc_softsign_tag)",
    "  branch lc_is_softsign layout_softsign("+_names(cp)+") layout_integer("+_names(cp)+")"]))
   for label,prefix,callee,extra in(
    ("layout_silu","ls_","native_hard_activation_output_layout",""),
    ("layout_softsign","lt_","native_f32_softsign_layout",""),
    ("layout_integer","li_","integer_pointwise_layout",",li_x")):
    lp=_kind_params(5,prefix)
    out.append(_row(label,lp,[
     "  "+prefix+'ready:u64 = call('+prefix+"s,"+prefix+"y,"+prefix+"x"+extra+') {"function":"'+callee+'"}',
     "  jump layout_ready("+_names(lp)+","+prefix+"ready)"]))
   rp=_kind_params(5,"lr_")+[("ready","u64")]
   out.append(_row("layout_ready",rp,[
    '  zero_l:u64 = const() {"value":0}',
    "  layout_failed:bool = compare.eq(ready,zero_l)",
    "  branch layout_failed failure() loop(lr_s,lr_x,lr_y,lr_g,lr_n,zero_l,lr_k)"]))
   continue
  if block=="element":
   out.append(_row("element",par,[
    lines[1],
    "  jump element_select_6("+_names(par)+",word)"]))
   selections=[6,69,72,76,82]
   for number,kind in enumerate(selections):
    pp="ec"+str(kind)+"_";ep=_kind_params(6,pp,word=True)
    nxt="element_select_"+str(selections[number+1])if number+1<len(selections)else"element_math_83"
    out.append(_row("element_select_"+str(kind),ep,[
     "  "+pp+'tag:u64 = const() {"value":'+str(kind)+"}",
     "  "+pp+"match:bool = compare.eq("+pp+"k,"+pp+"tag)",
     "  branch "+pp+"match element_math_"+str(kind)+"("+_names(ep)+") "+nxt+"("+_names(ep)+")"]))
   for name,kind in sorted(KINDS.items(),key=lambda x:x[1]):
    _,original=split_function(bodies[name]);source_element={n:ls for n,ps,ls in original}["element"]
    assert source_element[1]=='  word:u64 = call(se,xe,ie) {"function":"tget"}'
    stop=source_element.index('  address:u64 = call(se,ye,ie) {"function":"taddr"}')
    math=source_element[2:stop]
    pp="em"+str(kind)+"_";ep=_kind_params(6,pp,word=True)
    mapping={"se":pp+"s","xe":pp+"x","ye":pp+"y","ge":pp+"g","ne":pp+"n","ie":pp+"i","word":pp+"word"}
    for line in math:mapping[instruction(line)[0]]=pp+instruction(line)[0]
    produced=[_rename(line,mapping)for line in math]
    out.append(_row("element_math_"+str(kind),ep,produced+[
     "  jump element_store("+",".join(n for n,t in ep[:-1])+","+pp+"value)"]))
   ep=_kind_params(6,"es_",value=True)
   out.append(_row("element_store",ep,[
    '  address:u64 = call(es_s,es_y,es_i) {"function":"taddr"}',
    '  stored:u64 = call(es_s,address,es_value) {"function":"put4"}',
    '  one:u64 = const() {"value":1}',
    "  next:u64 = int.add.wrap(es_i,one)",
    "  jump loop(es_s,es_x,es_y,es_g,es_n,next,es_k)"]))
   continue
  if block=="record_node":
   out.append(_row(block,par,[
    '  shared_softsign_tag:u64 = const() {"value":72}',
    "  shared_second_parent:bool = compare.eq("+kindvar+",shared_softsign_tag)",
    "  shared_parent:u64 = select(shared_second_parent,xr,zr)",
    '  recorded:u64 = call(sr,yr2,'+kindvar+',xr,shared_parent) {"function":"record"}',
    "  ret(recorded)"]))
   continue
  newlines=lines[1:-1]
  term=lines[-1]
  def carry(m):
   target,argv=m[1],m[2]
   if target in("failure","result"):return m[0]
   return target+"("+argv+(","if argv else"")+kindvar+")"
  term=re.sub(r"(\w+)\(([^()]*)\)",carry,term)
  out.append(_row(block,par,newlines+[term]))
 header='fn '+SHARED_NAME+'(s0:mutbuf,x0:u64,shared_kind_refresh:u64) -> (u64) effects(read,write,trap) entry(refresh)'
 shared=header+"\n"+"".join(out)+"end\n"
 _,allblocks=split_function(shared);seen=set()
 for bn,ps,ls in allblocks:
  for name,ty in ps:
   assert name not in seen,("duplicate parameter",name);seen.add(name)
  for line in ls[1:-1]:
   name=instruction(line)[0];assert name not in seen,("duplicate value",name);seen.add(name)
 wrappers={}
 for name,kind in KINDS.items():
  oh,ob=split_function(bodies[name]);entry,ps,lines=ob[0]
  wrappers[name]=oh+"\n"+_row(entry,ps,[
   '  shared_operation:u64 = const() {"value":'+str(kind)+"}",
   "  shared_result:u64 = call("+_names(ps)+',shared_operation) {"function":"'+SHARED_NAME+'"}',
   "  ret(shared_result)"])+"end\n"
 return shared,wrappers
class FlowModel(Symbolic):
 def pure(self,op,ty,args,attrs):
  assert attrs=={} and op in PURE
  vals=[self.constants.get(v)for v in args]
  if op.startswith("compare.")and all(v is not None for v in vals):
   assert len(vals)==2 and vals[0][0]==vals[1][0];a,b=[v[1]for v in vals]
   value={"compare.eq":lambda:a==b,"compare.ne":lambda:a!=b,"compare.lt":lambda:a<b,"compare.le":lambda:a<=b,"compare.gt":lambda:a>b,"compare.ge":lambda:a>=b}[op]()
   return self.const("bool",value)
  if op=="select":
   if vals[0]is not None:assert vals[0][0]=="bool";return args[1 if vals[0][1]else 2]
  return super().pure(op,ty,args,attrs)
 def execute(self,params,lines,values,events):
  assert len(params)==len(values);env={n:v for(n,t),v in zip(params,values)}
  for line in lines[1:-1]:
   dst,ty,op,argv,attrs,_=instruction(line);args=[env[x]for x in argv]
   if op=="const":assert args==[]and set(attrs)=={"value"};value=self.const(ty,attrs["value"])
   elif op in PURE:value=self.pure(op,ty,args,attrs)
   else:
    events.append([op,ty,args,attrs]);value=self.node(["opaque_result",len(events)-1,op,ty,args,attrs])
   assert dst not in env;env[dst]=value
  term=lines[-1]
  if term.startswith("  ret("):return ["ret",[env[n]for n in term_names(term)]]
  edges=[[m[1],[env[n]for n in m[2].split(",")]if m[2]else[]]for m in re.finditer(r"(\w+)\(([^()]*)\)",term)]
  if term.startswith("  branch "):return ["branch",env[term.split()[1]],edges]
  assert term.startswith("  jump ");return ["jump",edges]
def verify_shared(bodies,shared,wrappers):
 assert set(bodies)==set(KINDS)==set(wrappers)
 _,hb=split_function(shared);H={n:(ps,ls)for n,ps,ls in hb};coverage=set();proof={}
 for name,kind in KINDS.items():
  oh,ob=split_function(bodies[name]);wh,wb=split_function(wrappers[name])
  assert wh==oh and len(wb)==1 and wb[0][0]==ob[0][0]and wb[0][1]==ob[0][1]
  wi=[instruction(x)for x in wb[0][2][1:-1]]
  assert len(wi)==2 and wi[0][0:4]==("shared_operation","u64","const",[])and wi[0][4]=={"value":kind}
  assert wi[1][0:4]==("shared_result","u64","call",[n for n,t in ob[0][1]]+["shared_operation"])and wi[1][4]=={"function":SHARED_NAME}
  assert wb[0][2][-1]=="  ret(shared_result)"
  rows={}
  for bn,ps,ls in ob:
   start="refresh"if bn=="early_refresh"else bn;assert start in CHECKPOINTS
   model=FlowModel();values=[model.node(["arbitrary_block_parameter",i,t])for i,(n,t)in enumerate(ps)]
   original_events=[];ot=model.execute(ps,ls,values,original_events)
   def old_edge(e):return ["refresh"if e[0]=="early_refresh"else e[0],e[1]]
   if ot[0]in("branch","jump"):ot[-1]=[old_edge(e)for e in ot[-1]]
   tag=model.const("u64",kind);current=start;args=values+([]if start in("failure","result")else[tag]);events=[];path=[];visited=set()
   def checkpoint_edge(e):
    target,av=e
    assert target in CHECKPOINTS
    if target not in("failure","result"):assert av[-1]==tag,(name,bn,target,"lost operation");av=av[:-1]
    return [target,av]
   while True:
    assert current not in visited,(name,bn,current);visited.add(current);coverage.add(current);path.append(current)
    hp,hl=H[current];ht=model.execute(hp,hl,args,events)
    if ht[0]=="ret":break
    if ht[0]=="branch":
     cv=model.constants.get(ht[1])
     if cv is None:
      assert all(e[0]in CHECKPOINTS for e in ht[2]),(name,bn,"unproved branch",ht)
      ht=["branch",ht[1],[checkpoint_edge(e)for e in ht[2]]];break
     assert cv[0]=="bool";edge=ht[2][0 if cv[1]else 1]
    else:assert ht[0]=="jump"and len(ht[1])==1;edge=ht[1][0]
    if edge[0]in CHECKPOINTS:ht=["jump",[checkpoint_edge(edge)]];break
    current,args=edge
   assert original_events==events and ot==ht,("whole block effect mismatch",name,bn,original_events,events,ot,ht)
   rows[bn]={"complete_original_block":"\n".join(ls)+"\n","shared_path":path,"ordered_opaque_events":events,"terminator":ht,"symbolic_nodes":model.nodes,"arbitrary_original_parameters_and_opaque_results":True}
  proof[name]={"kind":kind,"whole_before":bodies[name],"whole_after":wrappers[name],"block_proofs":rows}
 assert coverage==set(H),("unproved helper blocks",set(H)-coverage)
 return {"complete_helper":shared,"functions":proof,"all_helper_blocks_proved":sorted(coverage),"same_FP_memory_call_and_trap_order_for_each_real_caller":True,"all_control_destinations_and_values_preserved":True,"supported_private_kinds":sorted(KINDS.values()),"case_samples_or_native_execution":False}
def transform_shared(bodies):
 helper,wrappers=build_shared(bodies)
 proof=verify_shared(bodies,helper,wrappers)
 return helper,wrappers,proof
