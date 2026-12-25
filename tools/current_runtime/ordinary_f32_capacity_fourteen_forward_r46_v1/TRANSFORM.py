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


EXTENDED_NAME="capacity_f32_pointwise_parameter_forward_r46_v1"
EXTRA_KINDS={"native_f32_leaky_relu":58,"native_f32_clamp_activation":59,"native_f32_hard_sigmoid_swish":64}
ALL_KINDS={**KINDS,**EXTRA_KINDS}
def _carry_parameter(term,name):
 def edge(m):
  target,argv=m[1],m[2]
  return m[0]if target in("failure","result")else target+"("+argv+(","if argv else"")+name+")"
 return re.sub(r"(\w+)\(([^()]*)\)",edge,term)
def _ep(base,prefix,word=False,value=False):
 ps=_kind_params(base,prefix,word=word,value=value)
 ps.append((prefix+"parameter","u64"))
 return ps
def build_extended(bodies):
 assert set(bodies)==set(ALL_KINDS)
 old_helper,six_wrappers=build_shared({n:bodies[n]for n in KINDS})
 hh,old_rows=split_function(old_helper);out=[]
 dispatch=[("ex_s","mutbuf"),("ex_x","u64"),("ex_kind","u64"),("ex_parameter","u64")]
 out.append(_row("extended_entry",dispatch,[
  '  ex_leaky:u64 = const() {"value":58}',
  '  ex_clamp:u64 = const() {"value":59}',
  "  ex_is_leaky:bool = compare.eq(ex_kind,ex_leaky)",
  "  ex_is_clamp:bool = compare.eq(ex_kind,ex_clamp)",
  "  ex_without_refresh:bool = bool.or(ex_is_leaky,ex_is_clamp)",
  "  branch ex_without_refresh start("+_names(dispatch)+") refresh("+_names(dispatch)+")"]))
 for bn,ps,ls in old_rows:
  if bn in("failure","result"):
   out.append("\n".join(ls)+"\n");continue
  pv="xp_"+bn;ep=ps+[(pv,"u64")];lines=list(ls[1:-1]);term=_carry_parameter(ls[-1],pv)
  if bn=="layout":
   assert lines==['  layout_silu_tag:u64 = const() {"value":69}',"  layout_is_silu:bool = compare.eq(shared_kind_layout,layout_silu_tag)"]
   lines=[
    '  layout_silu_tag:u64 = const() {"value":69}',
    '  layout_hard_tag:u64 = const() {"value":64}',
    "  layout_is_silu:bool = compare.eq(shared_kind_layout,layout_silu_tag)",
    "  layout_is_hard:bool = compare.eq(shared_kind_layout,layout_hard_tag)",
    "  layout_hard_family:bool = bool.or(layout_is_silu,layout_is_hard)"]
   term=term.replace("branch layout_is_silu ","branch layout_hard_family ")
  if bn=="layout_check_softsign":
   assert "layout_integer("in term
   term=term.replace("layout_integer(","layout_check_clamp(")
  if bn=="element_select_82":
   assert "element_math_83("in term
   term=term.replace("element_math_83(","element_select_83(")
  if bn=="record_node":
   lines=['  record_leaky_tag:u64 = const() {"value":58}',"  record_is_leaky:bool = compare.eq(shared_kind_record_node,record_leaky_tag)"]
   term="  branch record_is_leaky record_leaky("+_names(ep)+") record_standard("+_names(ep)+")"
  out.append(_row(bn,ep,lines+[term]))
 lp=_ep(5,"lx_")
 out.append(_row("layout_check_clamp",lp,[
  '  lx_clamp_tag:u64 = const() {"value":59}',
  "  lx_is_clamp:bool = compare.eq(lx_k,lx_clamp_tag)",
  "  branch lx_is_clamp layout_clamp("+_names(lp)+") layout_integer("+_names(lp)+")"]))
 cp=_ep(5,"cl_")
 out.append(_row("layout_clamp",cp,[
  '  cl_ready:u64 = call(cl_s,cl_y,cl_x) {"function":"native_clamp_empty_layout"}',
  "  jump layout_ready(cl_s,cl_x,cl_y,cl_g,cl_n,cl_k,cl_ready,cl_parameter)"]))
 for mode,nxt in [(83,58),(58,59),(59,64)]:
  pp="xc"+str(mode)+"_";ap=_ep(6,pp,word=True)
  target="element_math_64"if nxt==64 else"element_select_"+str(nxt)
  out.append(_row("element_select_"+str(mode),ap,[
   "  "+pp+'tag:u64 = const() {"value":'+str(mode)+"}",
   "  "+pp+"match:bool = compare.eq("+pp+"k,"+pp+"tag)",
   "  branch "+pp+"match element_math_"+str(mode)+"("+_names(ap)+") "+target+"("+_names(ap)+")"]))
 for name,mode in EXTRA_KINDS.items():
  _,rows=split_function(bodies[name]);original={n:(p,l)for n,p,l in rows}
  ps,ls=original["element"]
  assert ps==[[n,t]for n,t in[("se","mutbuf"),("xe","u64"),("ae","u64"),("ye","u64"),("ge","u64"),("ne","u64"),("ie","u64")]]
  assert ls[1]=='  word:u64 = call(se,xe,ie) {"function":"tget"}'
  stop=ls.index('  address:u64 = call(se,ye,ie) {"function":"taddr"}')
  math=ls[2:stop];pp="xm"+str(mode)+"_";ap=_ep(6,pp,word=True)
  mapping={"se":pp+"s","xe":pp+"x","ye":pp+"y","ge":pp+"g","ne":pp+"n","ie":pp+"i","word":pp+"word","ae":pp+"parameter"}
  for line in math:mapping[instruction(line)[0]]=pp+instruction(line)[0]
  out.append(_row("element_math_"+str(mode),ap,[_rename(l,mapping)for l in math]+[
   "  jump element_store("+",".join(n for n,t in ap[:-2])+","+pp+"value,"+pp+"parameter)"]))
 rp=[("rl_s","mutbuf"),("rl_x","u64"),("rl_y","u64"),("rl_zero","u64"),("rl_kind","u64"),("rl_parameter","u64")]
 _,leaky_rows=split_function(bodies["native_f32_leaky_relu"])
 original={n:(p,l)for n,p,l in leaky_rows};ps,ls=original["record_node"]
 mapping={"sr":"rl_s","xr":"rl_x","ar":"rl_parameter","yr2":"rl_y","zr":"rl_zero"}
 for l in ls[1:-1]:mapping[instruction(l)[0]]="rl_"+instruction(l)[0]
 out.append(_row("record_leaky",rp,[_rename(l,mapping)for l in ls[1:-1]]+["  ret("+mapping["recorded"]+")"]))
 sp=[("rs_s","mutbuf"),("rs_x","u64"),("rs_y","u64"),("rs_zero","u64"),("rs_kind","u64"),("rs_parameter","u64")]
 out.append(_row("record_standard",sp,[
  '  rs_param_zero:u64 = const() {"value":0}',
  "  rs_is_first:bool = compare.eq(rs_parameter,rs_param_zero)",
  '  rs_clamp_first:u64 = const() {"value":59}',
  '  rs_clamp_second:u64 = const() {"value":60}',
  "  rs_clamp_graph:u64 = select(rs_is_first,rs_clamp_first,rs_clamp_second)",
  '  rs_hard_first:u64 = const() {"value":64}',
  '  rs_hard_second:u64 = const() {"value":65}',
  "  rs_hard_graph:u64 = select(rs_is_first,rs_hard_first,rs_hard_second)",
  "  rs_is_clamp:bool = compare.eq(rs_kind,rs_clamp_first)",
  "  rs_is_hard:bool = compare.eq(rs_kind,rs_hard_first)",
  "  rs_nonclamp_graph:u64 = select(rs_is_hard,rs_hard_graph,rs_kind)",
  "  rs_graph:u64 = select(rs_is_clamp,rs_clamp_graph,rs_nonclamp_graph)",
  '  rs_softsign_tag:u64 = const() {"value":72}',
  "  rs_second_parent:bool = compare.eq(rs_kind,rs_softsign_tag)",
  "  rs_parent:u64 = select(rs_second_parent,rs_x,rs_zero)",
  '  rs_recorded:u64 = call(rs_s,rs_y,rs_graph,rs_x,rs_parent) {"function":"record"}',
  "  ret(rs_recorded)"]))
 header="fn "+EXTENDED_NAME+"("+",".join(n+":"+t for n,t in dispatch)+") -> (u64) effects(read,write,trap) entry(extended_entry)"
 extended=header+"\n"+"".join(out)+"end\n"
 _,all_rows=split_function(extended);seen=set()
 for bn,ps,ls in all_rows:
  for n,t in ps:assert n not in seen,("duplicate parameter",bn,n);seen.add(n)
  for line in ls[1:-1]:
   n=instruction(line)[0];assert n not in seen,("duplicate SSA",bn,n);seen.add(n)
 wrappers=dict(six_wrappers)
 for n,mode in EXTRA_KINDS.items():
  h,rows=split_function(bodies[n]);bn,ps,ls=rows[0];assert len(ps)==3
  wrappers[n]=h+"\n"+_row(bn,ps,[
   '  parameter_forward_kind:u64 = const() {"value":'+str(mode)+"}",
   "  parameter_forward_result:u64 = call("+ps[0][0]+","+ps[1][0]+",parameter_forward_kind,"+ps[2][0]+') {"function":"'+EXTENDED_NAME+'"}',
   "  ret(parameter_forward_result)"])+"end\n"
 _,six_rows=split_function(old_helper);bn,ps,ls=six_rows[0]
 new_six=hh+"\n"+_row(bn,ps,[
  '  extended_zero:u64 = const() {"value":0}',
  "  extended_result:u64 = call("+_names(ps)+',extended_zero) {"function":"'+EXTENDED_NAME+'"}',
  "  ret(extended_result)"])+"end\n"
 return extended,new_six,wrappers,old_helper

class ExtendedFlowModel(FlowModel):
 def pure(self,op,ty,args,attrs):
  vals=[self.constants.get(v)for v in args]
  if op in("bool.and","bool.or","bool.not")and all(v is not None and v[0]=="bool"for v in vals):
   a=[v[1]for v in vals]
   if op=="bool.and":assert len(a)==2;return self.const("bool",a[0]and a[1])
   if op=="bool.or":assert len(a)==2;return self.const("bool",a[0]or a[1])
   assert len(a)==1;return self.const("bool",not a[0])
  return super().pure(op,ty,args,attrs)

def verify_extended(bodies,extended,new_six,wrappers,old_helper):
 assert set(bodies)==set(ALL_KINDS)==set(wrappers)
 _,rows=split_function(extended);H={n:(p,l)for n,p,l in rows};coverage=set();proof={}
 six_before,six_wrap=build_shared({n:bodies[n]for n in KINDS})
 assert old_helper==six_before and all(wrappers[n]==six_wrap[n]for n in KINDS)
 oh,orows=split_function(old_helper);nh,nrows=split_function(new_six)
 assert oh==nh and len(nrows)==1 and orows[0][0:2]==nrows[0][0:2]
 sn,sp,sl=nrows[0];si=[instruction(l)for l in sl[1:-1]]
 assert si[0][0:4]==("extended_zero","u64","const",[])and si[0][4]=={"value":0}
 assert si[1][0:4]==("extended_result","u64","call",[n for n,t in sp]+["extended_zero"])and si[1][4]=={"function":EXTENDED_NAME}and sl[-1]=="  ret(extended_result)"
 def canonical(bn):return "refresh"if bn=="early_refresh"else bn
 extra_positions={"refresh":[0,1,2],"start":[0,1,2],"layout":[0,1,3,4,5,2],"loop":[0,1,3,4,5,6,2],"element":[0,1,3,4,5,6,2],"complete":[0,1,3,4,2],"record_node":[0,1,3,4,2]}
 for name,kind in ALL_KINDS.items():
  bh,bb=split_function(bodies[name]);wh,wb=split_function(wrappers[name]);is_extra=name in EXTRA_KINDS
  assert bh==wh and wb[0][0:2]==bb[0][0:2]and len(wb)==1
  if is_extra:
   ins=[instruction(l)for l in wb[0][2][1:-1]];params=[n for n,t in wb[0][1]]
   assert ins[0][0:4]==("parameter_forward_kind","u64","const",[])and ins[0][4]=={"value":kind}
   assert ins[1][0:4]==("parameter_forward_result","u64","call",params[:2]+["parameter_forward_kind",params[2]])and ins[1][4]=={"function":EXTENDED_NAME}
   assert wb[0][2][-1]=="  ret(parameter_forward_result)"
  bp={}
  for bn,ps,ls in bb:
   cp=canonical(bn);assert cp in CHECKPOINTS
   model=ExtendedFlowModel();values=[model.node(["arbitrary_block_parameter",i,t])for i,(n,t)in enumerate(ps)]
   tag=model.const("u64",kind);zero=model.const("u64",0)
   original_events=[];ot=model.execute(ps,ls,values,original_events)
   if ot[0]in("jump","branch"):ot[-1]=[[canonical(t),av]for t,av in ot[-1]]
   if cp in("failure","result"):args=values
   elif not is_extra:args=values+[tag,zero]
   else:
    positions=extra_positions[cp];front=[values[i]for i in positions[:-1]];parameter=values[positions[-1]];args=front+[tag,parameter]
   events=[];path=[];current=cp;visited=set()
   def project(edge):
    target,av=edge;assert target in CHECKPOINTS
    if target in("failure","result"):return [target,av]
    assert av[-2]==tag,(name,bn,target,"lost mode")
    if not is_extra:
     assert av[-1]==zero,(name,bn,target,"changed unused parameter")
     return [target,av[:-2]]
    front=av[:-2];p=av[-1]
    if target in("refresh","start"):rest=[front[0],front[1],p]
    elif target in("layout","loop","element","complete","record_node"):rest=front[:2]+[p]+front[2:]
    else:assert False,target
    return [target,rest]
   while True:
    assert current not in visited,(name,bn,current);visited.add(current);coverage.add(current);path.append(current)
    hp,hl=H[current];ht=model.execute(hp,hl,args,events)
    if ht[0]=="ret":break
    if ht[0]=="branch":
     cv=model.constants.get(ht[1])
     if cv is None:
      assert all(e[0]in CHECKPOINTS for e in ht[2]),(name,bn,"unproved branch",ht)
      ht=["branch",ht[1],[project(e)for e in ht[2]]];break
     assert cv[0]=="bool";edge=ht[2][0 if cv[1]else 1]
    else:assert ht[0]=="jump"and len(ht[1])==1;edge=ht[1][0]
    if edge[0]in CHECKPOINTS:ht=["jump",[project(edge)]];break
    current,args=edge
   assert original_events==events and ot==ht,("whole block effect mismatch",name,bn,original_events,events,ot,ht)
   bp[bn]={"complete_original_block":"\n".join(ls)+"\n","helper_path":path,"ordered_opaque_events":events,"terminator":ht,"symbolic_nodes":model.nodes,"arbitrary_original_parameters_and_opaque_results":True}
  model=ExtendedFlowModel();entry_values=[model.node(["arbitrary_entry_parameter",i,t])for i,(n,t)in enumerate(bb[0][1])]
  tag=model.const("u64",kind);zero=model.const("u64",0);parameter=entry_values[2]if is_extra else zero
  args=entry_values[:2]+[tag,parameter];events=[];hp,hl=H["extended_entry"];term=model.execute(hp,hl,args,events);coverage.add("extended_entry")
  assert events==[]and term[0]=="branch";cv=model.constants.get(term[1]);assert cv and cv[0]=="bool"
  chosen=term[2][0 if cv[1]else 1];assert chosen[0]==canonical(bb[0][0])and chosen[1]==args
  proof[name]={"kind":kind,"whole_before":bodies[name],"whole_after":wrappers[name],"all_block_proofs":bp,"entry_dispatch":{"selected":chosen,"events":[],"symbolic_nodes":model.nodes},"parameter_remains_arbitrary_u64":is_extra}
 assert coverage==set(H),("unproved helper blocks",sorted(set(H)-coverage))
 return {"complete_extended_helper":extended,"complete_six_helper_before":old_helper,"complete_six_helper_after":new_six,"functions":proof,"all_helper_blocks_proved":sorted(coverage),"same_all_ordered_opaque_events":True,"same_all_control_destinations_and_values":True,"all_original_public_function_headers_preserved":True,"supported_private_kinds":sorted(ALL_KINDS.values()),"case_samples_or_native_execution":False}

def inline_silu_word(caller,callee):
 h,rows=split_function(callee);assert len(rows)==1
 bn,ps,ls=rows[0];assert len(ps)==1 and ps[0][1]=="u64"and len(ls)==3
 ins=instruction(ls[1]);assert ins[1:4]==("u64","call",[ps[0][0]])and ins[4]=={"function":"native_f32_silu_word"}
 assert ls[-1]=="  ret("+ins[0]+")"
 old='{"function":"native_f32_silu_inplace_word_v1"}';new='{"function":"native_f32_silu_word"}'
 assert caller.count(old)==1;after=caller.replace(old,new)
 bh,bb=split_function(caller);ah,ab=split_function(after);assert bh==ah and len(bb)==len(ab)
 proof=[]
 for (n,p,l),(an,ap,al)in zip(bb,ab):
  assert n==an and p==ap
  assert len(l)==len(al)
  model=ExtendedFlowModel();values=[model.node(["arbitrary_block_parameter",i,t])for i,(v,t)in enumerate(p)]
  expanded=[x.replace(old,new)for x in l]
  be=[];bt=model.execute(p,expanded,values,be);ae=[];at=model.execute(ap,al,values,ae)
  assert be==ae and bt==at
  proof.append({"block":n,"whole_original_block":"\n".join(l)+"\n","full_callee_expanded_block":"\n".join(expanded)+"\n","whole_after_block":"\n".join(al)+"\n","ordered_events":be,"terminator":bt,"symbolic_nodes":model.nodes})
 return after,{"whole_caller_before":caller,"whole_caller_after":after,"whole_callee":callee,"callee_remains_unchanged_global_owner_and_ABI":True,"complete_block_proofs":proof,"callsite_count":1}
def transform_extended(bodies,silu_caller,silu_word):
 helper,six,wrappers,old=build_extended(bodies)
 proof=verify_extended(bodies,helper,six,wrappers,old)
 inline,inline_proof=inline_silu_word(silu_caller,silu_word)
 return helper,six,wrappers,proof,inline,inline_proof


OPTIN5_NAME="capacity_f32_optin5_proof_r46_v1"
OPTIN5_KINDS={"opt_in_square_f32":151,"opt_in_round_f32":153,"opt_in_abs_f32":154,"opt_in_sign_f32":156,"opt_in_reciprocal_f32":157}
OPTIN5_POINTS=("admit","geometry","grad_route","allocate","failure","layout","start","loop","element","done","plain","record","no_ad")
def _opt_params(names):
 return [(n,"mutbuf"if n=="s"else"bool"if n=="flag"else"u64")for n in names.split(",")if n]
def _opt_row(name,names,lines,term):
 ps=_opt_params(names);defined={n for n,t in ps}
 for l in lines:
  n,ty,op,args,attrs,at=instruction(l);assert set(args)<=defined and n not in defined,(name,l);defined.add(n)
 assert set(term_names(term))<=defined,(name,term)
 mapping={n:"o_"+name+"_"+n for n in defined}
 rows=[_rename(l,mapping)for l in lines];rows.append(replace_term(term,mapping))
 return _row(name,[(mapping[n],t)for n,t in ps],rows)
def _opt_math(bodies,name):
 _,rows=split_function(bodies[name]);ps,ls={n:(p,l)for n,p,l in rows}["element"]
 ins=[instruction(x)for x in ls[1:-1]]
 assert ins[0][4]=={"function":"tget"}
 stop=[i for i,a in enumerate(ins)if a[4]=={"function":"taddr"}];assert len(stop)==1
 selected=ls[2:1+stop[0]]
 known={n for n,t in ps};known.update(instruction(l)[0]for l in ls[1:1+stop[0]])
 rename={n:n for n in known};rename[ins[0][0]]="w"
 if name in("opt_in_abs_f32","opt_in_round_f32"):rename[ps[5][0]]="q"
 new=[_rename(l,rename)for l in selected]
 assert instruction(new[-1])[0]=="value"
 return new
def build_optin5(bodies):
 assert set(bodies)==set(OPTIN5_KINDS)
 out=[]
 def emit(n,ps,ls,t):out.append(_opt_row(n,ps,ls,t))
 emit("admit","s,x,k,q",[
  '  p:u64 = call(s,x) {"function":"dptr"}',
  '  square:u64 = const() {"value":151}',
  '  rounding:u64 = const() {"value":153}',
  '  is_square:bool = compare.eq(k,square)',
  '  is_rounding:bool = compare.eq(k,rounding)',
  '  first_grad:bool = bool.or(is_square,is_rounding)',
  '  zero:u64 = const() {"value":0}',
  '  one:u64 = const() {"value":1}',
  '  unused_flag:bool = compare.eq(zero,one)'
 ],"  branch first_grad initial_grad(s,x,p,k,q) geometry(s,x,p,k,q,unused_flag)")
 emit("initial_grad","s,x,p,k,q",[
  '  offset:u64 = const() {"value":32}',
  '  address:u64 = int.add.wrap(p,offset)',
  '  grad:u64 = call(s,address) {"function":"r43_local_getw_silu_inplace_f32_forward_v1"}',
  '  zero:u64 = const() {"value":0}',
  '  flag:bool = compare.eq(grad,zero)',
  '  rounding:u64 = const() {"value":153}',
  '  is_rounding:bool = compare.eq(k,rounding)'
 ],"  branch is_rounding round_admission(s,x,p,k,q,flag) geometry(s,x,p,k,q,flag)")
 emit("round_admission","s,x,p,k,q,flag",[
  '  low:u64 = const() {"value":19}',
  '  high:u64 = const() {"value":22}',
  '  lower:bool = compare.ge(q,low)',
  '  upper:bool = compare.le(q,high)',
  '  allowed:bool = bool.and(lower,upper)',
  '  accepted:bool = bool.or(flag,allowed)'
 ],"  branch accepted geometry(s,x,p,k,q,flag) no_ad(s)")
 emit("no_ad","s",[
  '  code:u64 = const() {"value":5}',
  '  error:u64 = call(s,code) {"function":"terror"}'
 ],"  ret(error)")
 emit("geometry","s,x,p,k,q,flag",[
  '  square:u64 = const() {"value":151}',
  '  is_square:bool = compare.eq(k,square)',
  '  unused_grad:u64 = const() {"value":0}'
 ],"  branch is_square grad_route(s,x,p,k,q,flag) allocate(s,x,p,k,q,unused_grad)")
 emit("grad_route","s,x,p,k,q,flag",[
  '  zero:u64 = const() {"value":0}',
  '  one:u64 = const() {"value":1}',
  '  grad:u64 = select(flag,zero,one)'
 ],"  jump allocate(s,x,p,k,q,grad)")
 emit("allocate","s,x,p,k,q,g",[
  '  rank:u64 = call(s,p) {"function":"r43_local_getw_silu_inplace_f32_forward_v1"}',
  '  offset:u64 = const() {"value":96}',
  '  shape:u64 = int.add.wrap(p,offset)',
  '  square:u64 = const() {"value":151}',
  '  is_square:bool = compare.eq(k,square)'
 ],"  branch is_square create(s,x,p,k,q,g,rank,shape) allocation_grad(s,x,p,k,q,rank,shape)")
 emit("allocation_grad","s,x,p,k,q,rank,shape",[
  '  offset:u64 = const() {"value":32}',
  '  address:u64 = int.add.wrap(p,offset)',
  '  grad:u64 = call(s,address) {"function":"r43_local_getw_silu_inplace_f32_forward_v1"}'
 ],"  jump create(s,x,p,k,q,grad,rank,shape)")
 emit("create","s,x,p,k,q,g,rank,shape",[
  '  y:u64 = call(s,rank,shape,g) {"function":"tnew"}',
  '  zero:u64 = const() {"value":0}',
  '  failed:bool = compare.eq(y,zero)'
 ],"  branch failed failure() layout(s,x,p,y,k,q,g)")
 emit("failure","",['  zero:u64 = const() {"value":0}'],"  ret(zero)")
 emit("layout","s,x,p,y,k,q,g",[
  '  ready:u64 = call(s,y,x,x) {"function":"integer_pointwise_layout"}',
  '  zero:u64 = const() {"value":0}',
  '  failed:bool = compare.eq(ready,zero)'
 ],"  branch failed failure() start(s,x,p,y,k,q,g)")
 emit("start","s,x,p,y,k,q,g",[
  '  offset:u64 = const() {"value":8}',
  '  address:u64 = int.add.wrap(p,offset)',
  '  n:u64 = call(s,address) {"function":"r43_local_getw_silu_inplace_f32_forward_v1"}',
  '  zero:u64 = const() {"value":0}'
 ],"  jump loop(s,x,y,n,zero,k,q,g)")
 emit("loop","s,x,y,n,i,k,q,g",[
  '  more:bool = compare.lt(i,n)'
 ],"  branch more element(s,x,y,n,i,k,q,g) done(s,x,y,k,q,g)")
 emit("element","s,x,y,n,i,k,q,g",[
  '  w:u64 = call(s,x,i) {"function":"tget"}',
  '  square:u64 = const() {"value":151}',
  '  is_square:bool = compare.eq(k,square)'
 ],"  branch is_square square_word(s,x,y,n,i,k,q,g,w) word_select(s,x,y,n,i,k,q,g,w)")
 emit("word_select","s,x,y,n,i,k,q,g,w",[
  '  reciprocal:u64 = const() {"value":157}',
  '  is_reciprocal:bool = compare.eq(k,reciprocal)'
 ],"  branch is_reciprocal reciprocal_word(s,x,y,n,i,k,q,g,w) word_select_sign(s,x,y,n,i,k,q,g,w)")
 emit("word_select_sign","s,x,y,n,i,k,q,g,w",[
  '  sign:u64 = const() {"value":156}',
  '  is_sign:bool = compare.eq(k,sign)'
 ],"  branch is_sign sign_word(s,x,y,n,i,k,q,g,w) abs_round_word(s,x,y,n,i,k,q,g,w)")
 for label,name in (("square_word","opt_in_square_f32"),("reciprocal_word","opt_in_reciprocal_f32"),("sign_word","opt_in_sign_f32"),("abs_round_word","opt_in_abs_f32")):
  emit(label,"s,x,y,n,i,k,q,g,w",_opt_math(bodies,name),"  jump store_value(s,x,y,n,i,k,q,g,value)")
 assert _opt_math(bodies,"opt_in_abs_f32")==_opt_math(bodies,"opt_in_round_f32")
 emit("store_value","s,x,y,n,i,k,q,g,value",[
  '  address:u64 = call(s,y,i) {"function":"taddr"}',
  '  stored:u64 = call(s,address,value) {"function":"put4"}',
  '  one:u64 = const() {"value":1}',
  '  next:u64 = int.add.wrap(i,one)'
 ],"  jump loop(s,x,y,n,next,k,q,g)")
 emit("done","s,x,y,k,q,g",[
  '  square:u64 = const() {"value":151}',
  '  absolute:u64 = const() {"value":154}',
  '  is_square:bool = compare.eq(k,square)',
  '  is_absolute:bool = compare.eq(k,absolute)',
  '  use_carried:bool = bool.or(is_square,is_absolute)'
 ],"  branch use_carried done_check(s,x,y,k,q,g) done_read(s,x,y,k,q)")
 emit("done_read","s,x,y,k,q",[
  '  pointer:u64 = call(s,y) {"function":"dptr"}',
  '  offset:u64 = const() {"value":32}',
  '  address:u64 = int.add.wrap(pointer,offset)',
  '  grad:u64 = call(s,address) {"function":"r43_local_getw_silu_inplace_f32_forward_v1"}'
 ],"  jump done_check(s,x,y,k,q,grad)")
 emit("done_check","s,x,y,k,q,g",[
  '  zero:u64 = const() {"value":0}',
  '  no_grad:bool = compare.eq(g,zero)'
 ],"  branch no_grad plain(y) record(s,x,y,zero,k,q)")
 emit("plain","y",[],"  ret(y)")
 emit("record","s,x,y,z,k,q",[
  '  square:u64 = const() {"value":151}',
  '  absolute:u64 = const() {"value":154}',
  '  sign:u64 = const() {"value":156}',
  '  reciprocal:u64 = const() {"value":157}',
  '  is_square:bool = compare.eq(k,square)',
  '  is_absolute:bool = compare.eq(k,absolute)',
  '  is_sign:bool = compare.eq(k,sign)',
  '  is_reciprocal:bool = compare.eq(k,reciprocal)',
  '  fraction_wire:u64 = const() {"value":22}',
  '  is_fraction:bool = compare.eq(q,fraction_wire)',
  '  graph_square:u64 = const() {"value":51}',
  '  graph_round:u64 = const() {"value":53}',
  '  graph_absolute:u64 = const() {"value":54}',
  '  graph_fraction:u64 = const() {"value":55}',
  '  graph_sign:u64 = const() {"value":56}',
  '  graph_reciprocal:u64 = const() {"value":57}',
  '  round_kind:u64 = select(is_fraction,graph_fraction,graph_round)',
  '  reciprocal_kind:u64 = select(is_reciprocal,graph_reciprocal,round_kind)',
  '  sign_kind:u64 = select(is_sign,graph_sign,reciprocal_kind)',
  '  absolute_kind:u64 = select(is_absolute,graph_absolute,sign_kind)',
  '  graph_kind:u64 = select(is_square,graph_square,absolute_kind)',
  '  recorded:u64 = call(s,y,graph_kind,x,z) {"function":"record"}'
 ],"  ret(recorded)")
 head="fn "+OPTIN5_NAME+"(o_admit_s:mutbuf,o_admit_x:u64,o_admit_k:u64,o_admit_q:u64) -> (u64) effects(read,write,trap) entry(admit)"
 body=head+"\n"+"".join(out)+"end\n";split_function(body);return body
def optin5_wrappers(bodies):
 out={}
 for name,kind in OPTIN5_KINDS.items():
  head,rows=split_function(bodies[name]);bn,ps,ls=rows[0];params=[n for n,t in ps];assert len(params)==(3 if name in("opt_in_abs_f32","opt_in_round_f32")else 2)
  lines=['  optin_shared_mode:u64 = const() {"value":'+str(kind)+'}']
  if len(params)==2:lines.append('  optin_unused_parameter:u64 = const() {"value":0}')
  parameter=params[2]if len(params)==3 else"optin_unused_parameter"
  lines.extend(['  optin_shared_result:u64 = call('+",".join(params[:2]+["optin_shared_mode",parameter])+') {"function":"'+EXTENDED_NAME+'"}',"  ret(optin_shared_result)"])
  out[name]=head+"\n"+_row(bn,ps,lines)+"end\n"
 return out
def verify_optin5(bodies,helper,wrappers):
 _,rows=split_function(helper);H={n:(p,l)for n,p,l in rows};coverage=set();result={}
 for name,kind in OPTIN5_KINDS.items():
  oh,bb=split_function(bodies[name]);wh,wb=split_function(wrappers[name]);assert oh==wh and len(wb)==1 and wb[0][0:2]==bb[0][0:2]
  assert wrappers[name]==optin5_wrappers(bodies)[name]
  is_abs=name=="opt_in_abs_f32";is_round=name=="opt_in_round_f32";is_square=name=="opt_in_square_f32"
  def canonical(b):return "record"if b.startswith("record_")else b
  proofs={}
  for bn,ps,ls in bb:
   cp=canonical(bn);assert cp in OPTIN5_POINTS
   model=ExtendedFlowModel();v=[model.node(["arbitrary_original_block_parameter",i,t])for i,(n,t)in enumerate(ps)]
   tag=model.const("u64",kind);zero=model.const("u64",0);false=model.const("bool",False)
   uq=model.node(["arbitrary_unused_context","parameter","u64"]);ug=model.node(["arbitrary_unused_context","requires","u64"]);uf=model.node(["arbitrary_unused_context","flag","bool"])
   if cp=="admit":av=v[:2]+[tag,v[2]if is_abs or is_round else zero]
   elif cp in("geometry","grad_route"):av=v[:3]+[tag,v[3]if is_abs or is_round else uq,v[3]if is_square else uf]
   elif cp=="allocate":av=v[:3]+[tag,v[3]if is_abs or is_round else uq,v[3]if is_square else ug]
   elif cp in("layout","start"):
    av=v[:4]+[tag,v[4]if is_abs or is_round else uq,v[5]if is_abs else v[4]if is_square else ug]
   elif cp in("loop","element"):
    av=v[:5]+[tag,v[5]if is_abs or is_round else uq,v[6]if is_abs else v[5]if is_square else ug]
   elif cp=="done":av=v[:3]+[tag,v[3]if is_round else uq,v[3]if is_abs or is_square else ug]
   elif cp=="record":av=v[:4]+[tag,v[4]if is_round else uq]
   else:assert cp in("failure","plain","no_ad");av=v
   oe=[];ot=model.execute(ps,ls,v,oe)
   if ot[0]in("jump","branch"):ot[-1]=[[canonical(t),a]for t,a in ot[-1]]
   def project(edge):
    t,a=edge;assert t in OPTIN5_POINTS,(name,bn,t)
    if t in("failure","plain","no_ad"):return [t,a]
    ki={"admit":2,"geometry":3,"grad_route":3,"allocate":3,"layout":4,"start":4,"loop":5,"element":5,"done":3,"record":4}[t]
    assert a[ki]==tag,(name,bn,t,"mode")
    if t=="admit":ret=a[:2]+([a[3]]if is_abs or is_round else[])
    elif t in("geometry","grad_route"):ret=a[:3]+([a[5]]if is_square else[a[4]]if is_abs or is_round else[])
    elif t=="allocate":ret=a[:3]+([a[5]]if is_square else[a[4]]if is_abs or is_round else[])
    elif t in("layout","start"):ret=a[:4]+([a[5],a[6]]if is_abs else[a[5]]if is_round else[a[6]]if is_square else[])
    elif t in("loop","element"):ret=a[:5]+([a[6],a[7]]if is_abs else[a[6]]if is_round else[a[7]]if is_square else[])
    elif t=="done":ret=a[:3]+([a[5]]if is_abs or is_square else[a[4]]if is_round else[])
    elif t=="record":ret=a[:4]+([a[5]]if is_round else[])
    else:raise AssertionError(t)
    return [t,ret]
   events=[];path=[];visited=set();current=cp;args=av
   while True:
    assert current not in visited,(name,bn,current);visited.add(current);coverage.add(current);path.append(current)
    hp,hl=H[current];ht=model.execute(hp,hl,args,events)
    if ht[0]=="ret":break
    if ht[0]=="branch":
     cv=model.constants.get(ht[1])
     if cv is None:
      assert all(e[0]in OPTIN5_POINTS for e in ht[2]),(name,bn,"unknown internal branch",ht)
      ht=["branch",ht[1],[project(e)for e in ht[2]]];break
     assert cv[0]=="bool";edge=ht[2][0 if cv[1]else 1]
    else:assert ht[0]=="jump";edge=ht[1][0]
    if edge[0]in OPTIN5_POINTS:ht=["jump",[project(edge)]];break
    current,args=edge
   assert oe==events and ot==ht,("whole optin block differs",name,bn,oe,events,ot,ht)
   proofs[bn]={"whole_original_block":"\n".join(ls)+"\n","helper_path":path,"all_ordered_opaque_events":events,"terminator":ht,"symbolic_nodes":model.nodes,"arbitrary_original_parameters_and_opaque_results":True,"unused_carried_context_is_arbitrary":True}
  result[name]={"private_mode":kind,"whole_before":bodies[name],"whole_after":wrappers[name],"block_proofs":proofs}
 assert coverage==set(H),("optin helper coverage",sorted(set(H)-coverage))
 return {"complete_helper":helper,"functions":result,"all_helper_blocks_proved":sorted(coverage),"all_memory_FP_call_check_trap_event_order_preserved":True,"original_headers_preserved":True,"no_behavior_execution":True}
def alpha_region(body,prefix):
 h,rows=split_function(body);bnames={n:prefix+n for n,p,l in rows};variables={}
 for n,p,l in rows:
  for v,t in p:assert v not in variables;variables[v]=prefix+v
  for line in l[1:-1]:
   v=instruction(line)[0];assert v not in variables;variables[v]=prefix+v
 out=[]
 for n,p,l in rows:
  term=replace_term(l[-1],variables)
  term=re.sub(r"(\w+)(?=\()",lambda m:bnames.get(m[1],m[1]),term)
  out.append(_row(bnames[n],[(variables[v],t)for v,t in p],[_rename(a,variables)for a in l[1:-1]]+[term]))
 rendered="".join(out)
 invvars={v:k for k,v in variables.items()};invblocks={v:k for k,v in bnames.items()};recovered=[]
 dummy=h+"\n"+rendered+"end\n"
 for n,p,l in split_function(dummy)[1]:
  term=replace_term(l[-1],invvars);term=re.sub(r"(\w+)(?=\()",lambda m:invblocks.get(m[1],m[1]),term)
  recovered.append(_row(invblocks[n],[(invvars[v],t)for v,t in p],[_rename(a,invvars)for a in l[1:-1]]+[term]))
 assert h+"\n"+"".join(recovered)+"end\n"==body
 return rendered,{"whole_before":body,"whole_region_after":rendered,"blocks_bijection":bnames,"ssa_bijection":variables,"whole_inverse_byte_equal":True}
def combine_fourteen_helper(nine,optin):
 nh,nr=split_function(nine);oh,orr=split_function(optin)
 assert nr[0][0]=="extended_entry"and orr[0][0]=="admit"
 assert [t for n,t in nr[0][1]]==[t for n,t in orr[0][1]]==["mutbuf","u64","u64","u64"]
 ntext,np=alpha_region(nine,"n9_");otext,op=alpha_region(optin,"o5_")
 ps=nr[0][1];names=[n for n,t in ps];kind=names[2];lines=[];tests=[]
 for k in sorted(OPTIN5_KINDS.values()):
  var="fourteen_mode_"+str(k);test="fourteen_is_"+str(k)
  lines+=['  '+var+':u64 = const() {"value":'+str(k)+'}',"  "+test+":bool = compare.eq("+kind+","+var+")"];tests.append(test)
 current=tests[0]
 for i,t in enumerate(tests[1:]):
  v="fourteen_union_"+str(i);lines.append("  "+v+":bool = bool.or("+current+","+t+")");current=v
 lines.append("  branch "+current+" o5_admit("+",".join(names)+") n9_extended_entry("+",".join(names)+")")
 entry=_row("extended_entry",ps,lines);whole=nh+"\n"+entry+ntext+otext+"end\n"
 split_function(whole)
 proof={}
 for kind in sorted([*ALL_KINDS.values(),*OPTIN5_KINDS.values()]):
  model=ExtendedFlowModel();values=[model.node(["arbitrary_helper_parameter",i,t])for i,(n,t)in enumerate(ps)];values[2]=model.const("u64",kind)
  erows=split_function(nh+"\n"+entry+"end\n")[1];events=[];term=model.execute(erows[0][1],erows[0][2],values,events)
  assert not events and term[0]=="branch";cv=model.constants[term[1]];assert cv[0]=="bool"
  selected=term[2][0 if cv[1]else 1];target="o5_admit"if kind in OPTIN5_KINDS.values()else"n9_extended_entry"
  assert selected==[target,values]
  proof[str(kind)]={"selected":selected,"events":[],"symbolic_nodes":model.nodes}
 return whole,{"complete_nine_helper_before":nine,"complete_optin_helper_before":optin,"complete_helper_after":whole,"nine_region":np,"optin_region":op,"entry_dispatch":proof,"no_new_production_function_or_signature":True,"all_regions_whole_alpha_inverse":True,"existing_nine_effect_proof_preserved_by_exact_region_inverse":True}
def transform_fourteen(bodies9,bodies5,silu_caller,silu_word):
 nine,six,wrappers9,p9,inline,pi=transform_extended(bodies9,silu_caller,silu_word)
 optin=build_optin5(bodies5);wrappers5=optin5_wrappers(bodies5);p5=verify_optin5(bodies5,optin,wrappers5)
 helper,composition=combine_fourteen_helper(nine,optin)
 return helper,six,{**wrappers9,**wrappers5},{"nine":p9,"optin5":p5,"composition":composition},inline,pi

def verify_optin5_scope(defs):
 import collections
 callers=collections.defaultdict(set)
 for n,b in defs.items():
  for t in re.findall(r'\{"function":"([^"]+)"\}',b):callers[t].add(n)
 caller="half_sign_previous_unary";text=defs[caller];h,rows=split_function(text);B={n:(p,l)for n,p,l in rows};entry=re.search(r" entry\((\w+)\)$",h)[1];assert entry=="start"
 def term(line):
  if line.startswith("  ret("):return {"kind":"ret","args":term_names(line)}
  edges=[(m[1],m[2].split(",")if m[2]else[])for m in re.finditer(r"(\w+)\(([^()]*)\)",line)]
  if line.startswith("  jump "):assert len(edges)==1;return {"kind":"jump","edges":edges}
  m=re.fullmatch(r"  branch (\w+) (\w+)\(([^()]*)\) (\w+)\(([^()]*)\)",line);assert m and len(edges)==2
  return {"kind":"branch","condition":m[1],"edges":edges}
 pred=collections.defaultdict(list);succ={}
 for n,(p,l)in B.items():
  succ[n]=term(l[-1]).get("edges",[])
  for i,(t,a)in enumerate(succ[n]):pred[t].append((n,i,a))
 def reachable_without(block,index):
  seen=set();todo=[entry]
  while todo:
   n=todo.pop()
   if n in seen:continue
   seen.add(n);todo.extend(t for i,(t,a)in enumerate(succ[n])if(n,i)!=(block,index))
  return seen
 def origin(block,var,active=()):
  assert(block,var)not in active;(ps,ls)=B[block];active=active+((block,var),);names=[n for n,t in ps]
  if var in names:
   i=names.index(var)
   if block==entry:return ["entry",i,ps[i][1]]
   values=[origin(n,a[i],active)for n,ei,a in pred[block]]
   assert values and all(x==values[0]for x in values),(block,var,"multiple origins")
   return values[0]
  for line in ls[1:-1]:
   dst,ty,op,args,attrs,_=instruction(line)
   if dst==var:return [op,ty,[origin(block,x,active)for x in args],attrs]
  raise AssertionError((block,var))
 state=["entry",0,"mutbuf"];tensor=["entry",2,"u64"];zero=["const","u64",[],{"value":0}]
 expected=["compare.eq","bool",[["call","u64",[state,tensor],{"function":"tensor_dtype"}],zero],{}]
 st=term(B["start"][1][-1]);assert st["condition"]=="failed"and st["edges"]==[("failure",[]),("hr_select",["s","operation","input"])]
 assert origin("start","failed")==["compare.eq","bool",[["call","u64",[state,tensor],{"function":"valid"}],zero],{}]
 targets={"opt_in_abs_f32":("abs_common_f32","abs_common_dtype"),"opt_in_round_f32":("unified_round32","unified_round_dtype"),"opt_in_square_f32":("unified_square_native","unified_f32_only"),"opt_in_reciprocal_f32":("unified_reciprocal_native","unified_f32_only"),"opt_in_sign_f32":("unified_sign_native","unified_f32_only")}
 out={}
 for name,(callblock,typeblock)in targets.items():
  assert callers[name]=={caller}
  t=term(B[typeblock][1][-1]);assert t["kind"]=="branch"and origin(typeblock,t["condition"])==expected
  assert callblock not in reachable_without("start",1)and callblock not in reachable_without(typeblock,0)
  calls=[instruction(l)for l in B[callblock][1][1:-1]if instruction(l)[4].get("function")==name];assert len(calls)==1
  ins=calls[0];assert origin(callblock,ins[3][0])==state and origin(callblock,ins[3][1])==tensor
  out[name]={"actual_complete_callers":[caller],"caller_block":callblock,"dtype_gate_block":typeblock,"dtype_gate_true_edge_dominates_call":True,"valid_success_edge_dominates_call":True,"F32_condition_origin":expected,"input_origin":tensor}
 return {"whole_caller":text,"functions":out,"all_definition_callers_checked":len(defs),"full_dispatcher_unchanged":True}
