"""Finite SSA path projection. Calls remain explicit modular obligations.

This evaluates integer/control instructions and records every memory operation.
It is not a native interpreter, a whole-program memory proof, or a numerical
oracle. Unknown calls are never treated as pure. No branch is guessed.
"""
import collections, hashlib, itertools, json, re

MAX=(1<<64)-1
ID=r"[A-Za-z_][A-Za-z0-9_]*"
HEADER=re.compile(r"fn ("+ID+r")\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (entry\(("+ID+r")\)|external\(\))\n")
BLOCK=re.compile(r"block ("+ID+r")\(([^\n]*)\)\n")
ASSIGN=re.compile(r"  ((?:"+ID+r":[A-Za-z0-9_]+,)*"+ID+r":[A-Za-z0-9_]+|_) = ([A-Za-z0-9_.]+)\(([^\n]*)\)(?: (\{[^\n]*\}))?\n")
JUMP=re.compile(r"  jump ("+ID+r")\(([^\n]*)\)\n")
BRANCH=re.compile(r"  branch ("+ID+r") ("+ID+r")\(([^\n]*)\) ("+ID+r")\(([^\n]*)\)\n")
RET=re.compile(r"  ret\(([^\n]*)\)\n")

def need(condition,message):
 if not condition:raise ValueError(message)

def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def words(s):return tuple(s.split(",")) if s else ()
def params(s):
 rows=[]
 for word in words(s):
  pair=word.split(":");need(len(pair)==2,"complete typed argument")
  rows.append(tuple(pair))
 need(len({x[0] for x in rows})==len(rows),"unique block arguments")
 return tuple(rows)

def unit_parse(raw):
 definitions={};external={};exports=None;active=None;chunk=[];program=None
 for line in raw.decode().splitlines(keepends=True):
  if active is not None:
   need(not line.startswith("fn "),"no nested function")
   chunk.append(line)
   if line=="end\n":definitions[active]="".join(chunk).encode();active=None
  elif line.startswith("fn "):
   m=HEADER.fullmatch(line);need(m is not None,"complete function declaration")
   name=m[1];need(name not in definitions and name not in external,"unique local symbol")
   if m[5]=="external()":external[name]=line.encode()
   else:active=name;chunk=[line]
  elif line.startswith("exports("):
   need(exports is None and line.endswith(")\n"),"one complete exports line")
   exports=words(line[8:-2]);need(len(exports)==len(set(exports)),"unique exports")
  elif line.startswith("hia-asm."):
   need(program is None and line.endswith("\n"),"one complete program declaration")
   program=line.rstrip("\n")
  else:need(not line.strip(),"no ignored top-level source")
 need(active is None and program is not None,"terminated whole unit")
 need(set(exports or ())<=set(definitions),"all exports defined locally")
 return definitions,external,exports or (),program

def body_parse(raw):
 lines=raw.decode().splitlines(keepends=True);m=HEADER.fullmatch(lines[0])
 need(m is not None and m[6] is not None,"whole nonexternal body")
 need(lines[-1]=="end\n","terminated body")
 blocks={};active=None
 for line in lines[1:-1]:
  b=BLOCK.fullmatch(line)
  if b:
   need(b[1] not in blocks,"unique block")
   active=b[1];blocks[active]=[params(b[2]),[]]
  else:
   need(active is not None,"instruction belongs to a block")
   need(ASSIGN.fullmatch(line) or JUMP.fullmatch(line) or BRANCH.fullmatch(line) or RET.fullmatch(line),"every instruction parsed")
   blocks[active][1].append(line)
 need(m[6] in blocks,"entry exists")
 for label,(pp,lines) in blocks.items():
  need(lines and (JUMP.fullmatch(lines[-1]) or BRANCH.fullmatch(lines[-1]) or RET.fullmatch(lines[-1])),"one explicit terminator")
  need(all(ASSIGN.fullmatch(x) for x in lines[:-1]),"no early terminator")
 return m[1],m[6],params(m[2]),blocks

def type_proof(key,body,definitions,resolutions):
 """Check every block/instruction, including unreachable ones, before paths."""
 name,entry,pp,blocks=body_parse(body)
 header=HEADER.fullmatch(body.decode().splitlines(keepends=True)[0])
 result_types=words(header[3]);allowed={"u64","u32","u16","u8","usize","bool","mutbuf","readbuf"}
 need(all(t in allowed for v,t in pp) and all(t in allowed for t in result_types),"selected function signature types")
 need(blocks[entry][0]==pp,"entry exactly binds declared arguments")
 integer={"u64","u32","u16","u8","usize"};word64={"u64","usize"};buffers={"mutbuf","readbuf"};rows=[]
 numeric={"int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or","bit.xor","int.shr.checked","int.shl.checked","int.div.checked","int.rem.checked"}
 def equal_types(got,want,context):need(tuple(got)==tuple(want),context+" "+repr((tuple(got),tuple(want))))
 for label,(bp,lines) in blocks.items():
  need(all(t in allowed for v,t in bp),"selected block types")
  env={v:t for v,t in bp};instructions=[]
  for position,line in enumerate(lines):
   m=ASSIGN.fullmatch(line)
   if m:
    out,op=m[1],m[2];names=words(m[3]);need(all(x in env for x in names),"every operand defined in its SSA block")
    ins=tuple(env[x] for x in names);outputs=params(out) if out!="_" else ();outs=tuple(t for v,t in outputs)
    need(all(t in allowed for t in outs),"selected instruction result types")
    extra=json.loads(m[4]) if m[4] else {}
    if op=="const":
     need(not ins and len(outs)==1,"one typed constant");value=extra["value"];typ=outs[0]
     if typ=="bool":need(type(value)is bool,"exact boolean constant")
     else:
      need(typ in integer,"constant integer type");width=64 if typ=="usize" else int(typ[1:])
      need(type(value)is int and 0<=value<(1<<width),"finite in-range unsigned constant")
    elif op in numeric:
     need(len(ins)==2 and ins[0] in word64 and ins[1]==ins[0] and outs==(ins[0],),"only explicitly validated 64-bit arithmetic/bitwise operands and result")
    elif op.startswith("compare."):
     need(len(ins)==2 and ins[0]==ins[1] and ins[0] in word64|{"bool"} and outs==("bool",),"only same-type 64-bit integer or boolean comparison")
     need(op[8:] in ("eq","ne","lt","le","gt","ge"),"supported comparison")
     need(ins[0]!="bool" or op in ("compare.eq","compare.ne"),"boolean comparison is equality only")
    elif op in ("bool.and","bool.or"):
     equal_types(ins,("bool","bool"),"boolean operands");equal_types(outs,("bool",),"boolean result")
    elif op=="bool.not":
     equal_types(ins,("bool",),"boolean operand");equal_types(outs,("bool",),"boolean result")
    elif op=="select":
     need(len(ins)==3 and ins[0]=="bool" and ins[1]==ins[2] and outs==(ins[1],),"typed select arms and result")
    elif op=="int.cast":
     need(len(ins)==len(outs)==1 and ins[0] in integer and outs[0] in integer and extra.get("mode")=="wrap","supported typed integer wrapping conversion")
    elif op=="call":
     target=resolutions[(key,extra["function"])];th=HEADER.fullmatch(definitions[target].decode().splitlines(keepends=True)[0])
     equal_types(ins,[t for v,t in params(th[2])],"complete resolved call argument types");equal_types(outs,words(th[3]),"complete resolved call result types")
    elif op=="buffer.len":
     need(len(ins)==1 and ins[0] in buffers and outs==("usize",),"buffer length returns usize64")
    elif op=="buffer.load":
     need(len(ins)==2 and ins[0] in buffers and ins[1]=="usize" and outs==("u8",),"exact byte load types")
    elif op=="buffer.store":
     equal_types(ins,("mutbuf","usize","u8"),"exact byte store operands");need(not outs,"store has no result")
    elif op=="buffer.fill_range":
     equal_types(ins,("mutbuf","usize","usize","u8"),"exact byte fill operands");need(not outs,"fill has no result")
    elif op=="buffer.copy_range":
     need(len(ins)==5 and ins[0]=="mutbuf" and ins[1] in buffers and ins[2:]==("usize","usize","usize") and not outs,"exact byte copy operands")
    elif op=="buffer.move_within":
     equal_types(ins,("mutbuf","usize","usize","usize"),"exact byte move operands");need(not outs,"move has no result")
    else:raise ValueError("unsupported selected SSA operation "+op)
    for v,t in outputs:need(v not in env,"unique SSA assignment");env[v]=t
    instructions.append(dict(position=position,operation=op,argument_types=ins,result_types=outs,instruction=line))
   else:
    j=JUMP.fullmatch(line);b=BRANCH.fullmatch(line);r=RET.fullmatch(line);edges=[]
    if j:edges=[(j[1],words(j[2]))]
    elif b:
     need(env[b[1]]=="bool","branch condition is boolean");edges=[(b[2],words(b[3])),(b[4],words(b[5]))]
    else:
     need(r is not None,"complete terminator");equal_types([env[x] for x in words(r[1])],result_types,"complete return types")
    for target,names in edges:
     need(target in blocks and all(x in env for x in names),"complete edge arguments")
     equal_types([env[x] for x in names],[t for v,t in blocks[target][0]],"complete block edge types")
    instructions.append(dict(position=position,terminator=line,edges=[dict(target=t,argument_types=[env[x] for x in ns]) for t,ns in edges]))
  rows.append(dict(block=label,parameters=bp,instructions=instructions))
 return dict(status="PASS_WHOLE_SSA_TYPE_MAP",unit=key[0],function=name,body=pin(body),usize_bits=64,arithmetic_bits=64,narrow_arithmetic_supported=False,float_operations_supported=False,blocks=rows)

def expr(op,*args):
 def bounds(x):
  if type(x)is int:return (x,x)
  if isinstance(x,tuple) and x[0]=="interval":return x[1:3]
  return None
 if any(isinstance(x,tuple) and x[0]=="interval" for x in args):
  ranges=[bounds(x) for x in args]
  if all(x is not None for x in ranges):
   lo=hi=None
   if op=="int.add.wrap":lo=ranges[0][0]+ranges[1][0];hi=ranges[0][1]+ranges[1][1]
   elif op=="int.mul.wrap":lo=ranges[0][0]*ranges[1][0];hi=ranges[0][1]*ranges[1][1]
   elif op=="int.shr.checked" and type(args[1])is int and 0<=args[1]<64:lo=ranges[0][0]>>args[1];hi=ranges[0][1]>>args[1]
   elif op=="bit.and" and type(args[1])is int and args[1]>=0:lo=0;hi=min(ranges[0][1],args[1])
   elif op.startswith("compare."):
    a,b=ranges;pred=op[8:]
    if pred=="gt":
     if a[0]>b[1]:return True
     if a[1]<=b[0]:return False
    elif pred=="ge":
     if a[0]>=b[1]:return True
     if a[1]<b[0]:return False
    elif pred=="lt":
     if a[1]<b[0]:return True
     if a[0]>=b[1]:return False
    elif pred=="le":
     if a[1]<=b[0]:return True
     if a[0]>b[1]:return False
    elif pred in ("eq","ne") and (a[1]<b[0] or b[1]<a[0]):return pred=="ne"
   if lo is not None and 0<=lo<=hi<=MAX:return lo if lo==hi else ("interval",lo,hi,(op,*args))
 if op=="int.add.wrap":
  a,b=args
  if type(a)is int and type(b)is int:return (a+b)&MAX
  if type(a)is int:a,b=b,a
  if b==0:return a
  if type(b)is int and isinstance(a,tuple) and a[0]=="add" and type(a[2])is int:return expr(op,a[1],(a[2]+b)&MAX)
  return ("add",a,b)
 if op=="int.sub.wrap":
  a,b=args
  if type(a)is int and type(b)is int:return (a-b)&MAX
  if b==0:return a
  if type(b)is int:return expr("int.add.wrap",a,(-b)&MAX)
  return ("sub",a,b)
 if op=="int.mul.wrap":
  a,b=args
  if type(a)is int and type(b)is int:return (a*b)&MAX
  if a==0 or b==0:return 0
  if a==1:return b
  if b==1:return a
  if type(a)is int:a,b=b,a
  return ("mul",a,b)
 if op in ("bool.and","bool.or"):
  a,b=args
  if op=="bool.and":
   if a is False or b is False:return False
   if a is True:return b
   if b is True:return a
  else:
   if a is True or b is True:return True
   if a is False:return b
   if b is False:return a
  if a==b:return a
  return (op,*args)
 if op=="bool.not":return not args[0] if type(args[0])is bool else ("not",args[0])
 if op.startswith("compare."):
  a,b=args;pred=op[8:]
  need(pred in ("eq","ne","lt","le","gt","ge"),"known unsigned comparison")
  if a==b:return pred in ("eq","le","ge")
  if type(a)is int and type(b)is int:
   return {"eq":a==b,"ne":a!=b,"lt":a<b,"le":a<=b,"gt":a>b,"ge":a>=b}[pred]
  return ("compare",pred,a,b)
 if op in ("bit.and","bit.or","bit.xor","int.shr.checked","int.shl.checked","int.div.checked","int.rem.checked"):
  a,b=args
  if type(a)is int and type(b)is int:
   if op=="bit.and":return a&b
   if op=="bit.or":return a|b
   if op=="bit.xor":return a^b
   if op=="int.shr.checked":need(b<64,"valid checked shift");return a>>b
   if op=="int.shl.checked":need(b<64 and a<<b<=MAX,"valid checked shift");return a<<b
   need(b!=0,"nonzero checked divisor")
   return a//b if op=="int.div.checked" else a%b
  return (op,*args)
 raise ValueError("unsupported value operation "+op)

class Trace:
 def __init__(self,definitions,resolutions):
  self.definitions=definitions;self.resolutions=resolutions;self.parsed={};self.type_proofs={}

 def run(self,key,overrides=None,max_states=200000,max_steps=12000,start=None,initial_values=None,cuts=()):
  if key not in self.type_proofs:self.type_proofs[key]=type_proof(key,self.definitions[key],self.definitions,self.resolutions)
  if key not in self.parsed:self.parsed[key]=body_parse(self.definitions[key])
  name,entry,pp,blocks=self.parsed[key];overrides=overrides or {}
  allowed_types={"u64","u32","u16","u8","usize","bool","mutbuf","readbuf"}
  need(all(t in allowed_types for v,t in pp),"selected integer/buffer input types")
  need(all(t in allowed_types for bp,lines in blocks.values() for v,t in bp),"selected integer/buffer block types")
  start=start or entry;cuts=set(cuts)
  need(start in blocks and cuts<=set(blocks),"explicit complete-source segment endpoints")
  initial=tuple(overrides.get(i,("buffer",i) if t.endswith("buf") else ("parameter",i)) for i,(v,t) in enumerate(blocks[start][0]))
  if initial_values is not None:
   need(not overrides,"segment input values and index overrides are exclusive");initial=tuple(initial_values)
  todo=[(start,initial,{},0,(),0)];returns=[];events=[];event_ids={};visits=collections.Counter();states=0
  def event(label,pos,operation,args,target=None):
   row=(label,pos,operation,target,args)
   if row not in event_ids:event_ids[row]=len(events);events.append(dict(block=label,position=pos,operation=operation,target=list(target) if target else None,arguments=args,instruction=blocks[label][1][pos]))
   return event_ids[row]
  while todo:
   label,values,conditions,epoch,history,steps=todo.pop();states+=1
   need(states<=max_states,"finite source path state budget exhausted")
   need(steps<=max_steps,"finite source path instruction budget exhausted")
   if steps and label in cuts:
    returns.append(dict(target=label,values=values,events=history,conditions=tuple(conditions.items()),instructions=steps));continue
   block_params,lines=blocks[label];need(len(values)==len(block_params),"whole edge arity")
   env={v:a for (v,t),a in zip(block_params,values)};visits[label]+=1
   for pos,line in enumerate(lines):
    steps+=1
    j=JUMP.fullmatch(line);b=BRANCH.fullmatch(line);r=RET.fullmatch(line)
    if j:
     todo.append((j[1],tuple(env[x] for x in words(j[2])),conditions,epoch,history,steps));break
    if b:
     c=env[b[1]];decision=conditions.get(c,c)
     for truth,target,actual in ((True,b[2],b[3]),(False,b[4],b[5])):
      if type(decision)is bool and decision is not truth:continue
      more=dict(conditions);more[c]=truth
      todo.append((target,tuple(env[x] for x in words(actual)),more,epoch,history,steps))
     break
    if r:
     returns.append(dict(values=tuple(env[x] for x in words(r[1])),events=history,conditions=tuple(conditions.items()),instructions=steps));break
    m=ASSIGN.fullmatch(line);out,op=m[1],m[2];av=tuple(env[x] for x in words(m[3]));extra=json.loads(m[4]) if m[4] else {}
    result_params=params(out) if out!="_" else ()
    need(all(t in allowed_types for v,t in result_params),"selected integer/buffer result types")
    if op=="const":
     value=extra["value"];need(len(result_params)==1,"one typed constant")
     typ=result_params[0][1]
     if typ=="bool":need(type(value)is bool,"exact boolean constant")
     else:
      need(typ=="usize" or typ.startswith("u") and typ[1:].isdigit(),"integer constant type")
      width=64 if typ=="usize" else int(typ[1:])
      need(type(value)is int and 0<=value<(1<<width),"finite in-range unsigned constant")
    elif op=="call":
     target=self.resolutions[(key,extra["function"])];callee=target[1]
     history=history+(event(label,pos,"call",av,target),)
     if callee=="dptr":value=("descriptor",av[0],av[1])
     elif callee in ("getw","getr","so_uget","so_rget"):
      value=("read",callee,*av,0 if callee in ("getr","so_rget") else epoch)
     elif callee=="so_slot_lookup":value=("slot",*av)
     elif callee=="alloc":value=("allocation",key,label,pos,*av)
     elif callee=="so_data_base":value=expr("int.add.wrap",expr("int.mul.wrap",av[0],552),144)
     elif callee=="terror":value=0
     else:value=("call_result",key,label,pos,epoch,target,*av)
     # An uninterpreted callee may mutate the buffer. Never identify reads across
     # it. The certificate separately lists the callee's required effect contract.
     if callee not in ("dptr","getw","getr","so_uget","so_rget","so_data_base","so_slot_lookup","object_address","dtype_width","history_order","so_align16"):epoch+=1
    elif op=="select":
     c=conditions.get(av[0],av[0]);value=av[1] if c is True else av[2] if c is False else ("select",*av)
    elif op=="int.cast":
     need(extra.get("mode")=="wrap" and len(result_params)==1,"explicit cast semantics")
     typ=result_params[0][1];value=av[0]
     if typ.startswith("u") and typ[1:].isdigit() and int(typ[1:])<64:
      value=av[0]&((1<<int(typ[1:]))-1) if type(av[0])is int else ("cast",typ,av[0])
     else:need(typ in ("u64","usize"),"supported integer cast")
    elif op=="buffer.len":value=("buffer_length",*av)
    elif op=="buffer.load":value=("buffer_load",*av,tuple(sorted(extra.items())),epoch);history=history+(event(label,pos,op,av),)
    elif op in ("buffer.store","buffer.copy_range","buffer.fill_range","buffer.move_within"):
     history=history+(event(label,pos,op,av),);epoch+=1;value=None
    elif op in ("borrow.mut","borrow.read"):value=av[0]
    elif op=="loan.end":value=None
    else:value=expr(op,*av)
    need(len(result_params)<=1,"single result in selected finite projection")
    for v,t in result_params:env[v]=value
  need(returns,"at least one complete projected return")
  return dict(function=name,unit=key[0],body=pin(self.definitions[key]),input_overrides=overrides,segment_start=start,segment_inputs=initial,segment_cuts=sorted(cuts),states=states,return_paths=len(returns),blocks_total=len(blocks),blocks_visited=sorted(visits),events=events,returns=returns,complete=True)

def linked(unit_raw,manifest_raw):
 manifest=json.loads(manifest_raw);wanted={r["path"].split("/",1)[1]:r for r in manifest["units"]}
 need(len(wanted)==31 and set(unit_raw)==set(wanted),"exact all 31 unit input population")
 definitions={};exports={};locals_by_unit={};externals_by_unit={};unit_rows=[]
 for unit,raw in sorted(unit_raw.items()):
  need(hashlib.sha256(raw).hexdigest()==wanted[unit]["sha256"],"whole unit SHA "+unit)
  defs,ext,public,program=unit_parse(raw);locals_by_unit[unit]=defs;externals_by_unit[unit]=ext
  unit_rows.append(dict(unit=unit,**pin(raw),definitions=len(defs),exports=list(public)))
  for name,body in defs.items():definitions[(unit,name)]=body
  for name in public:need(name not in exports,"unique export");exports[name]=(unit,name)
 resolutions={};calls=[]
 for key,body in sorted(definitions.items()):
  _,_,_,blocks=body_parse(body)
  for label,(_,lines) in blocks.items():
   for pos,line in enumerate(lines):
    m=ASSIGN.fullmatch(line)
    if not m or m[2]!="call":continue
    callee=json.loads(m[4])["function"]
    if callee in locals_by_unit[key[0]]:target=(key[0],callee)
    else:
     need(callee in externals_by_unit[key[0]] and callee in exports,"complete actual external resolution");target=exports[callee]
    target_header=HEADER.fullmatch(definitions[target].decode().splitlines(keepends=True)[0])
    need(len(words(m[3]))==len(params(target_header[2])),"actual resolved call arity")
    resolutions[(key,callee)]=target
    calls.append(dict(caller=list(key),target=list(target),block=label,position=pos))
 need(len(definitions)==3775 and len({k[1] for k in definitions})==3769,"exact compiled local and distinct definition populations")
 return definitions,resolutions,exports,unit_rows,calls
