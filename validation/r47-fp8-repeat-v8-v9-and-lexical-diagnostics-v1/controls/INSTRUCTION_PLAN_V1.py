"""Exact reached-line lexical projection for the pinned complete Owner interpreter.
Every HIA instruction, dynamic operation, check, edge and call still executes.
Only immutable line classification, regular matches and capture tuples are cached.
"""
import hashlib,json,marshal,re,types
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
  self.relation=verify(raw,S);self.V=V;self.raw=raw;self.spec=S;self.memo={};self.hits=0;self.misses=0;self.fallback=0
  self.before=code_map(V);self.original_call=V.VM.call
  reference=types.ModuleType("_fixed_original_owner_vm")
  exec(compile(raw,V.__file__,"exec"),reference.__dict__)
  need(set(self.before)==set(code_map(reference))and all(marshal.dumps(c)==marshal.dumps(code_map(reference)[n])for n,c in self.before.items()),"all interpreter functions are the original full code")
  need(V.MASK==reference.MASK and V.PRIMITIVES==reference.PRIMITIVES,"original arithmetic and approved primitive constants")
  for name in("_r47_lexical_instruction","_r47_projected_call"):need(name not in V.__dict__,"fresh exact lexical namespace")
  self.bound_decoder=self.decode;V._r47_lexical_instruction=self.bound_decoder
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
 def finish(self):
  V=self.V
  need(V.VM.call is self.original_call and V._r47_projected_call is self.projected_call and self.projected_call.__code__ is self.generated_code and V._r47_lexical_instruction is self.bound_decoder and code_map(V)==self.before,"original VM untouched and exact separate lexical callable retained")
  rows=[]
  for line,value in self.memo.items():
   fresh=original_decode(line);need(signature(value)==signature(fresh),"every complete reached line re-parsed by original expressions")
   rows.append(dict(whole_line_utf8=line,exact_original_parse=signature(fresh)))
  del V._r47_lexical_instruction;del V._r47_projected_call
  need(code_map(V)==self.before and V.VM.call is self.original_call,"complete original executable namespace restored")
  return dict(schema="r47.fp8-original-owner-vm-reached-line-lexical-proof.v1",original_vm=VM_PIN,relation=self.relation,whole_control_spec=self.spec,hits=self.hits,misses=self.misses,fallback=self.fallback,entries=rows,complete_original_reparse=True,original_namespace_restored=True,original_VM_executable_never_replaced=True,separate_lexically_projected_ordinary_call=True,full_instruction_execution_preserved=True,all_original_dynamic_assertions_retained=True,no_owner_value_result_branch_or_function_result_cached=True)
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
 return dict(schema="r47.fp8-original-owner-lexical-projection-boundary.v1",controls=rows,negative_controls=negative,fixtures=fixtures,projection=relation,source_gate_executed=False,compiler_executed=False,native_executed=False)
