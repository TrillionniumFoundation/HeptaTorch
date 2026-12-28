"""Exact reached-line lexical projection for the pinned complete Owner interpreter.
Every HIA instruction, dynamic operation, check, edge and call still executes.
Only immutable line classification, regular matches and capture tuples are cached.
"""
import hashlib,json,re,struct,types
VM_PIN={"bytes":16098,"sha256":"cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3"}
PREFIXES=(("jump ","jump",r"jump (\w+)\((.*)\)"),("branch ","branch",r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)"),("ret(","ret",r"ret\((.*)\)"),("_ = buffer.","buffer",r"_ = buffer\.(store|fill_range)\(([^)]*)\)"))
MULTI=r"(\w+:\w+(?:,\w+:\w+)+) = call\(([^)]*)\) (.*)"
INSTRUCTION=r"(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?"
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def code_map(m):
 d={"VM."+n:v.__code__ for n,v in vars(m.VM).items()if type(v)is types.FunctionType}
 for n in("need","pin","split","cast_unsigned"):d[n]=getattr(m,n).__code__
 return d
CODE_FIELDS=("co_argcount","co_posonlyargcount","co_kwonlyargcount","co_nlocals","co_stacksize","co_flags","co_code","co_consts","co_names","co_varnames","co_filename","co_name","co_qualname","co_firstlineno","co_linetable","co_exceptiontable","co_freevars","co_cellvars")
def typed_code_value(v):
 t=type(v)
 if v is None:return{"kind":"none"}
 if v is Ellipsis:return{"kind":"ellipsis"}
 if t is bool:return{"kind":"bool","value":v}
 if t is int:return{"kind":"int","decimal":str(v)}
 if t is float:return{"kind":"float64","bits_big_endian":struct.pack(">d",v).hex()}
 if t is complex:return{"kind":"complex128","real_bits_big_endian":struct.pack(">d",v.real).hex(),"imag_bits_big_endian":struct.pack(">d",v.imag).hex()}
 if t is str:return{"kind":"str","value":v}
 if t is bytes:return{"kind":"bytes","hex":v.hex()}
 if t is tuple:return{"kind":"tuple","items":[typed_code_value(x)for x in v]}
 if t is frozenset:return{"kind":"frozenset","items":sorted([typed_code_value(x)for x in v],key=lambda x:json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False))}
 if t is types.CodeType:
  data_fields={n for n in dir(v)if n.startswith("co_")and not callable(getattr(v,n))}
  need(data_fields==set(CODE_FIELDS)|{"co_lnotab"},"complete supported public code data fields")
  fields={n:typed_code_value(getattr(v,n))for n in CODE_FIELDS}
  fields["co_lnotab"]=typed_code_value(v.co_lnotab)
  fields["co_lines"]=typed_code_value(tuple(v.co_lines()))
  fields["co_positions"]=typed_code_value(tuple(v.co_positions()))
  return{"kind":"code","fields":fields}
 raise TypeError("unsupported complete code field type "+t.__name__)
def equal_typed_code_value(a,b):
 t=type(a)
 if t is not type(b):return False
 if a is None or a is Ellipsis:return a is b
 if t in(bool,int,str,bytes):return a==b
 if t is float:return struct.pack(">d",a)==struct.pack(">d",b)
 if t is complex:return struct.pack(">d",a.real)==struct.pack(">d",b.real)and struct.pack(">d",a.imag)==struct.pack(">d",b.imag)
 if t is tuple:return len(a)==len(b)and all(equal_typed_code_value(x,y)for x,y in zip(a,b))
 if t is frozenset:return typed_code_value(a)==typed_code_value(b)
 if t is types.CodeType:
  for v in(a,b):
   fields={n for n in dir(v)if n.startswith("co_")and not callable(getattr(v,n))}
   need(fields==set(CODE_FIELDS)|{"co_lnotab"},"complete supported public code data fields")
  return all(equal_typed_code_value(getattr(a,n),getattr(b,n))for n in CODE_FIELDS)and equal_typed_code_value(a.co_lnotab,b.co_lnotab)and equal_typed_code_value(tuple(a.co_lines()),tuple(b.co_lines()))and equal_typed_code_value(tuple(a.co_positions()),tuple(b.co_positions()))
 raise TypeError("unsupported complete code field type "+t.__name__)
def complete_code_identity(actual,expected):
 need(set(actual)==set(expected),"all original interpreter function names")
 need(all(type(c)is types.CodeType and type(expected[n])is types.CodeType and equal_typed_code_value(c,expected[n])for n,c in actual.items()),"all interpreter functions are the original full typed code")
 return {n:typed_code_value(c)for n,c in actual.items()}
def code_identity_boundary(raw):
 m=types.ModuleType("identity_original");exec(compile(raw,"fixed_identity_source.py","exec"),m.__dict__);base=code_map(m);c=base["VM.call"]
 edits=[
  ("co_argcount",dict(co_argcount=c.co_argcount+1)),
  ("co_posonlyargcount",dict(co_posonlyargcount=c.co_posonlyargcount+1)),
  ("co_kwonlyargcount",dict(co_kwonlyargcount=c.co_kwonlyargcount+1)),
  ("co_nlocals",dict(co_nlocals=c.co_nlocals+1,co_varnames=c.co_varnames+("unused_identity_probe",))),
  ("co_stacksize",dict(co_stacksize=c.co_stacksize+1)),
  ("co_flags",dict(co_flags=c.co_flags^1)),
  ("co_code",dict(co_code=c.co_code+b"\x09\x00")),
  ("co_consts",dict(co_consts=c.co_consts+(123456789,))),
  ("co_names",dict(co_names=c.co_names+("identity_probe",))),
  ("co_varnames",dict(co_varnames=c.co_varnames[:-1]+(c.co_varnames[-1]+"_identity",))),
  ("co_filename",dict(co_filename=c.co_filename+".different")),
  ("co_name",dict(co_name=c.co_name+"_identity")),
  ("co_qualname",dict(co_qualname=c.co_qualname+"_identity")),
  ("co_firstlineno",dict(co_firstlineno=c.co_firstlineno+1)),
  ("co_linetable",dict(co_linetable=c.co_linetable+b"\x00")),
  ("co_exceptiontable",dict(co_exceptiontable=c.co_exceptiontable+b"\x00")),
  ("co_freevars",dict(co_freevars=c.co_freevars+("identity_free",))),
  ("co_cellvars",dict(co_cellvars=c.co_cellvars+("identity_cell",)))]
 rows=[]
 for label,change in edits:
  altered=dict(base);altered["VM.call"]=c.replace(**change)
  need(typed_code_value(c)["fields"][label]!=typed_code_value(altered["VM.call"])["fields"][label],"actual exact code-field mutation")
  try:complete_code_identity(altered,base)
  except AssertionError:rows.append(dict(field=label,detected=True,changed_fields=sorted(change)))
  else:raise AssertionError("code-field mutation undetected "+label)
 need(typed_code_value(True)!=typed_code_value(1)and typed_code_value(-0.0)!=typed_code_value(0.0)and typed_code_value(b"a")!=typed_code_value("a")and typed_code_value((1,))!=typed_code_value(frozenset({1})),"lossless distinct code constant types and float bits")
 unchanged=complete_code_identity(base,base)
 return dict(stored_constructor_fields=list(CODE_FIELDS),derived_fields=["co_lnotab","co_lines","co_positions"],private_runtime_cache_not_source_identity=["_co_code_adaptive"],all_public_co_data_fields_checked=True,mutation_controls=rows,strict_type_distinctions=True,identity=pin((json.dumps(unchanged,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()))
def signature(value):
 kind,match,groups=value
 return dict(kind=kind,match=None if match is None else dict(group0=match.group(0),groups=match.groups(),span=match.span(),regs=match.regs),instruction_groups=groups)
def original_decode(line):
 for prefix,kind,pattern in PREFIXES:
  if line.startswith(prefix):return(kind,re.fullmatch(pattern,line),None)
 multi=re.fullmatch(MULTI,line)
 if multi:return("multi",multi,None)
 match=re.fullmatch(INSTRUCTION,line)
 return("instruction",match,None if match is None else match.groups())
def verify(raw,S):
 need(pin(raw)==VM_PIN==S["original_vm"],"whole original VM identity")
 t=raw.decode();a=t.index(" def call(self,name,args):");b=t.index("\nPRIMITIVES=",a)
 need(t[a:b]==S["whole_method_before"]and pin(t[a:b].encode())==S["method_before"],"complete original call method")
 p=S["whole_method_before"]
 for e in S["exact_edits"]:need(p.count(e["before"])==1,"unique lexical control edit");p=p.replace(e["before"],e["after"],1)
 need(p==S["whole_method_after"]and pin(p.encode())==S["method_after"],"complete projected method")
 installed="\n".join(x[1:]if x.startswith(" ")else x for x in p.split("\n"))
 need(installed.startswith("def call("),"same full callable signature")
 installed=installed.replace("def call(","def _r47_projected_call(",1)
 need(installed==S["installed_function_utf8"]and pin(installed.encode())==S["installed_function"],"exact dedent and one function-name projection")
 for e in reversed(S["exact_edits"]):need(p.count(e["after"])==1,"unique lexical control restoration");p=p.replace(e["after"],e["before"],1)
 need(p==S["whole_method_before"],"whole original call restoration")
 need(S["only_readonly_lexical_expressions_changed"]is True and S["all_dynamic_operation_assertion_call_branch_and_counter_statements_retained"]is True and S["no_function_or_state_result_cache"]is True,"declared bounded lexical scope")
 return dict(before=S["method_before"],after=S["method_after"],installed=S["installed_function"],edits=len(S["exact_edits"]),whole_inverse=True)
class Engine:
 def __init__(self,V,raw,S):
  self.relation=verify(raw,S);self.V=V;self.raw=raw;self.spec=S;self.memo={};self.hits=0;self.misses=0;self.fallback=0;self.operand_memo={};self.operand_hits=0;self.operand_misses=0;self.operand_fallback=0
  self.before=code_map(V);self.original_call=V.VM.call
  reference=types.ModuleType("_fixed_original_owner_vm")
  exec(compile(raw,V.__file__,"exec"),reference.__dict__)
  self.complete_code_before=complete_code_identity(self.before,code_map(reference))
  need(V.MASK==reference.MASK and V.PRIMITIVES==reference.PRIMITIVES,"original arithmetic and approved primitive constants")
  for name in("_r47_lexical_instruction","_r47_projected_call","_r47_lexical_operands"):need(name not in V.__dict__,"fresh exact lexical namespace")
  self.bound_decoder=self.decode;V._r47_lexical_instruction=self.bound_decoder
  self.original_split=V.split;self.bound_operands=self.operands;V._r47_lexical_operands=self.bound_operands
  exec(compile(S["installed_function_utf8"],"R47_ORIGINAL_OWNER_VM_EXACT_LEXICAL_CALL.py","exec"),V.__dict__)
  self.projected_call=V._r47_projected_call;self.generated_code=self.projected_call.__code__
  need(code_map(V)==self.before and V.VM.call is self.original_call,"every original VM executable remains unchanged")
 def call(self,vm,name,args):
  return self.projected_call(vm,name,args)
 def decode(self,line):
  if type(line)is str and len(line)<=65536:
   try:value=self.memo[line]
   except KeyError:pass
   else:self.hits+=1;return value
   value=original_decode(line)
   if len(self.memo)<32768:self.memo[line]=value;self.misses+=1;return value
  self.fallback+=1;return original_decode(line)
 def operands(self,text):
  if type(text)is str and len(text)<=65536:
   try:value=self.operand_memo[text]
   except KeyError:pass
   else:self.operand_hits+=1;return value
   value=tuple(self.original_split(text))
   if len(self.operand_memo)<32768:self.operand_memo[text]=value;self.operand_misses+=1;return value
  self.operand_fallback+=1;return self.original_split(text)
 def finish(self):
  V=self.V
  need(V.VM.call is self.original_call and V._r47_projected_call is self.projected_call and self.projected_call.__code__ is self.generated_code and V._r47_lexical_instruction is self.bound_decoder and code_map(V)==self.before,"original VM untouched and exact separate lexical callable retained")
  need(V.split is self.original_split and V._r47_lexical_operands is self.bound_operands,"original split and exact operand namespace")
  current=code_map(V);need(set(current)==set(self.before)and all(current[n]is self.before[n]for n in current),"same immutable original code objects")
  need(complete_code_identity(current,self.before)==self.complete_code_before,"all original full typed code fields unchanged")
  rows=[]
  for line,value in self.memo.items():
   fresh=original_decode(line);need(signature(value)==signature(fresh),"every complete reached line re-parsed by original expressions")
   rows.append(dict(whole_line_utf8=line,exact_original_parse=signature(fresh)))
  operand_rows=[]
  for text,value in self.operand_memo.items():
   fresh=self.original_split(text);need(type(value)is tuple and all(type(x)is str for x in value)and tuple(fresh)==value,"every exact operand tuple re-parsed by original split")
   operand_rows.append(dict(whole_operands_utf8=text,original_values=fresh,cached_tuple_immutable=True))
  del V._r47_lexical_instruction;del V._r47_projected_call;del V._r47_lexical_operands
  need(code_map(V)==self.before and V.VM.call is self.original_call,"complete original executable namespace restored")
  return dict(schema="r47.fp8-original-owner-vm-reached-line-lexical-proof.v1",original_vm=VM_PIN,relation=self.relation,whole_control_spec=self.spec,complete_typed_code_identity=self.complete_code_before,original_code_objects_retained=True,operand_parse=dict(entries=operand_rows,hits=self.operand_hits,misses=self.operand_misses,fallback=self.operand_fallback,all_original_reparsed=True),hits=self.hits,misses=self.misses,fallback=self.fallback,entries=rows,complete_original_reparse=True,original_namespace_restored=True,original_VM_executable_never_replaced=True,separate_lexically_projected_ordinary_call=True,full_instruction_execution_preserved=True,all_original_dynamic_assertions_retained=True,no_owner_value_result_branch_or_function_result_cached=True)
def boundary(raw,S):
 verify(raw,S)
 def vm(label):
  V=types.ModuleType(label);V.__file__=label+".py";exec(compile(raw,V.__file__,"exec"),V.__dict__);return V
 A=vm("lexical_boundary_original");B=vm("lexical_boundary_projected");E=Engine(B,raw,S)
 class Projected(B.VM):
  def call(self,name,args):return E.call(self,name,args)
 fixtures={}
 fixtures["probe_read"]='fn probe_read(s:mutbuf,x:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,x:u64)\n  at:usize = const() {"value":0}\n  byte:u8 = buffer.load(s,at)\n  wide:u64 = int.cast(byte) {"mode":"wrap"}\n  total:u64 = int.add.wrap(x,wide)\n  ret(total)\nend\n'
 fixtures["probe_flow"]='fn probe_flow(s:mutbuf,x:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,x:u64)\n  z:u64 = const() {"value":0}\n  yes:bool = compare.eq(x,z)\n  branch yes zero(x) other(x)\nblock zero(a:u64)\n  one:u64 = const() {"value":1}\n  jump done(one)\nblock other(b:u64)\n  two:u64 = const() {"value":2}\n  jump done(two)\nblock done(result:u64)\n  ret(result)\nend\n'
 fixtures["probe_write"]='fn probe_write(s:mutbuf,x:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,x:u64)\n  at:usize = const() {"value":0}\n  size:usize = const() {"value":3}\n  byte:u8 = int.cast(x) {"mode":"wrap"}\n  _ = buffer.store(s,at,byte)\n  _ = buffer.fill_range(s,at,size,byte)\n  wide:u64 = int.cast(byte) {"mode":"wrap"}\n  ret(wide)\nend\n'
 fixtures["probe_pair"]='fn probe_pair(x:u64) -> (u64,bool) effects(read,write,trap) entry(start)\nblock start(x:u64)\n  z:u64 = const() {"value":0}\n  yes:bool = compare.eq(x,z)\n  ret(x,yes)\nend\n'
 fixtures["probe_multi"]='fn probe_multi(s:mutbuf,x:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,x:u64)\n  value:u64,yes:bool = call(x) {"function":"probe_pair"}\n  one:u64 = const() {"value":1}\n  result:u64 = select(yes,one,value)\n  ret(result)\nend\n'
 fixtures["probe_unreached"]='fn probe_unreached(s:mutbuf,x:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,x:u64)\n  z:u64 = const() {"value":0}\n  yes:bool = compare.eq(x,z)\n  branch yes good(x) bad(x)\nblock good(g:u64)\n  ret(g)\nblock bad(b:u64)\n  malformed reached instruction\n  ret(b)\nend\n'
 fixtures["probe_json"]='fn probe_json(s:mutbuf,x:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,x:u64)\n  z:u64 = const() {"value":0}\n  yes:bool = compare.eq(x,z)\n  branch yes good(x) bad(x)\nblock good(g:u64)\n  ret(g)\nblock bad(b:u64)\n  wrong:u64 = const() {"value":}\n  ret(wrong)\nend\n'
 rows=[]
 def memory(delta):
  r=bytearray(180000);r[0]=delta;r[8:16]=(1).to_bytes(8,"little");r[139280:139288]=(64).to_bytes(8,"little");return bytes(r)
 def compare(name,x,delta,fs=fixtures,label="base"):
  r=memory(delta);a=A.VM(fs,r);b=Projected(fs,r)
  def run(v):
   try:return dict(value=v.call(name,[1,x]))
   except (AssertionError,KeyError,IndexError,TypeError,ValueError)as e:return dict(error=type(e).__name__,message=str(e))
  av=run(a);bv=run(b)
  need(av==bv and a.calls==b.calls and a.steps==b.steps and a.reads==b.reads and bytes(a.memory)==bytes(b.memory),"full dynamic lexical control "+name+"/"+label)
  rows.append(dict(name=name,input=x,state_byte=delta,label=label,outcome=av,calls=a.calls,steps=a.steps,reads=a.reads,owner_before=pin(r),owner_after=pin(bytes(a.memory))))
 for name in("probe_read","probe_flow","probe_write","probe_multi","probe_unreached","probe_json"):
  for x in(0,1,(1<<64)-1):
   for delta in(0,1):compare(name,x,delta)
 variants=[
  ("unsigned exact type",fixtures["probe_read"].replace('{"value":0}','{"value":true}',1)),
  ("buffer read bound",fixtures["probe_read"].replace('{"value":0}','{"value":180000}',1)),
  ("unsupported dynamic operation",fixtures["probe_read"].replace("int.add.wrap","integer.unknown",1)),
  ("bad cast mode",fixtures["probe_read"].replace('{"mode":"wrap"}','{"mode":"unknown"}',1)),
  ("bad return arity",fixtures["probe_read"].replace("ret(total)","ret(total,wide)",1)),
  ("duplicate scalar declaration",fixtures["probe_read"].replace("total:u64","wide:u64",1).replace("ret(total)","ret(wide)",1))]
 for label,body in variants:
  fs=dict(fixtures);fs["probe_read"]=body;compare("probe_read",1,1,fs,label)
 relation=E.finish();negative=[]
 def reject(label,f):
  try:f()
  except (AssertionError,KeyError,ValueError):negative.append(dict(name=label,detected=True))
  else:raise AssertionError("lexical mutation undetected "+label)
 for label,poison in(
  ("wrong cached lexical tag",lambda value:("jump",value[1],value[2])),
  ("wrong complete regular match",lambda value:(value[0],re.fullmatch(INSTRUCTION,'z:u64 = const() {"value":2}'),value[2])),
  ("wrong immutable capture tuple",lambda value:(value[0],value[1],("z","u64","const","","wrong")))):
  V=vm("lexical_negative");e=Engine(V,raw,S);line='z:u64 = const() {"value":1}';value=e.decode(line);e.memo[line]=poison(value);reject(label,e.finish)
 V=vm("lexical_code_negative");e=Engine(V,raw,S);V.VM.call=lambda self,name,args:0;reject("changed projected executable",e.finish)
 V=vm("lexical_namespace_negative");e=Engine(V,raw,S);V._r47_lexical_instruction=lambda line:("ret",None,None);reject("changed lexical namespace",e.finish)
 bad=dict(S);bad["installed_function_utf8"]+=" ";reject("changed complete installed function",lambda:verify(raw,bad))
 operand_controls=[];operand_negative=[]
 V=vm("operand_boundary");e=Engine(V,raw,S)
 for text in("","x","x,y","x, y","x,,y",",","a,"," ","\t","_","field.value,other","x"*65537):
  actual=e.operands(text);original=V.split(text);need(list(actual)==original,"every exact original operand list")
  operand_controls.append(dict(text=text,original_values=original))
 e.finish()
 for label,bad_value in(("wrong exact operand",("wrong",)),("wrong operand tuple type",["x"]),("wrong operand element type",(1,))):
  V=vm("operand_negative");e=Engine(V,raw,S);e.operands("x");e.operand_memo["x"]=bad_value
  try:e.finish()
  except AssertionError:operand_negative.append(dict(name=label,detected=True))
  else:raise AssertionError("operand mutation undetected "+label)
 return dict(schema="r47.fp8-original-owner-lexical-projection-boundary.v1",operand_controls=operand_controls,operand_negative_controls=operand_negative,controls=rows,negative_controls=negative,identity_guard=code_identity_boundary(raw),fixtures=fixtures,projection=relation,source_gate_executed=False,compiler_executed=False,native_executed=False)
