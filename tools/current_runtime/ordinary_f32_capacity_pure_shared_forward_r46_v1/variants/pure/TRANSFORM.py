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
