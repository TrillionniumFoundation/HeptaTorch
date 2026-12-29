"""Exact lexical cache for the pinned complete Owner HIA model.
The original VM bytecode, model states, branches and results remain uncached.
Every cached token is re-parsed by the original Python parser before success.
"""
import hashlib,json,marshal,re,types
VM_PIN={"bytes":16602,"sha256":"6614bd95e85d36414a433cf6a8250203f8e1d287df0520f34f8360e556fb75f1"}
LEXICAL_DONOR={"bytes":7220,"sha256":"d349bcadbade82d0ce271a37974cd266d96a13f9b4e5fa3d9b16b18c747eac00"}
ENGINES=[]
PATTERNS=frozenset((
 r"jump (\w+)\((.*)\)",
 r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",
 r"ret\((.*)\)",
 r"_ = buffer\.(store|fill_range)\(([^)]*)\)",
 r"(\w+:\w+(?:,\w+:\w+)+) = call\(([^)]*)\) (.*)",
 r"(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?",
))
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def result(m):
 return None if m is None else dict(group0=m.group(0),groups=m.groups(),span=m.span(),regs=m.regs)
def code_map(m):
 output={"VM."+n:v.__code__ for n,v in vars(m.VM).items()if type(v)is types.FunctionType}
 for n in("need","pin","split","cast_unsigned"):output[n]=getattr(m,n).__code__
 return output
class Regex:
 def __init__(self,original):self.original=original;self.memo={};self.hits=0;self.misses=0;self.fallback=0
 def fullmatch(self,pattern,text,flags=0):
  if type(pattern)is str and pattern in PATTERNS and type(text)is str and flags==0 and len(text)<=65536:
   key=(pattern,text,flags)
   if key in self.memo:self.hits+=1;return self.memo[key]
   if len(self.memo)<16384:
    value=self.original.fullmatch(pattern,text,flags);self.memo[key]=value;self.misses+=1;return value
  self.fallback+=1;return self.original.fullmatch(pattern,text,flags)
 def __getattr__(self,n):return getattr(self.original,n)
 def proof(self):
  rows=[]
  for(pattern,text,flags),cached in self.memo.items():
   fresh=self.original.fullmatch(pattern,text,flags);need(result(cached)==result(fresh),"every lexical match equals original")
   rows.append(dict(pattern=pattern,text=text,flags=flags,result=result(cached)))
  return dict(hits=self.hits,misses=self.misses,fallback=self.fallback,entries=rows,all_keys_reparsed_exact=True)
class Attributes:
 def __init__(self,original):self.original=original;self.memo={};self.hits=0;self.misses=0;self.fallback=0
 def loads(self,text,*args,**kwargs):
  if type(text)is str and not args and not kwargs and len(text)<=65536:
   if text in self.memo:self.hits+=1;return self.memo[text]
   value=self.original.loads(text)
   # The pinned VM only reads these two one-key scalar attribute mappings.
   if type(value)is dict and len(value)==1 and(set(value)=={"function"}and type(value["function"])is str or set(value)=={"value"}and type(value["value"])in(int,bool,str)):
    if len(self.memo)<4096:
     frozen=types.MappingProxyType(value);self.memo[text]=frozen;self.misses+=1;return frozen
   self.fallback+=1;return value
  self.fallback+=1;return self.original.loads(text,*args,**kwargs)
 def __getattr__(self,n):return getattr(self.original,n)
 def proof(self):
  rows=[]
  for text,cached in self.memo.items():
   fresh=self.original.loads(text);need(dict(cached)==fresh and all(type(cached[k])is type(fresh[k])for k in fresh),"every exact scalar JSON equals original")
   rows.append(dict(text=text,value=dict(cached)))
  return dict(hits=self.hits,misses=self.misses,fallback=self.fallback,entries=rows,all_keys_reparsed_exact=True,immutable=True)
def install(module,raw,label):
 need(pin(raw)==VM_PIN,"exact complete original interpreter identity")
 need(module.re is re and module.json is json,"original lexical namespaces")
 need(not any(e["module"]is module for e in ENGINES),"one cache installation")
 before=code_map(module);rx=Regex(module.re);js=Attributes(module.json)
 module.re=rx;module.json=js
 need(code_map(module)==before,"unchanged complete Owner VM code objects")
 ENGINES.append(dict(module=module,label=label,raw=raw,before=before,regex=rx,attributes=js))
 return module
def boundary(raw):
 need(pin(raw)==VM_PIN,"fixed boundary interpreter")
 A=types.ModuleType("_owner_lexical_original_control");B=types.ModuleType("_owner_lexical_cached_control")
 exec(compile(raw,"OWNER_VM.original.py","exec"),A.__dict__);exec(compile(raw,"OWNER_VM.cached.py","exec"),B.__dict__);install(B,raw,"cache-boundary")
 body='fn probe_model(s:mutbuf,value:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,x:u64)\n  z:usize = const() {"value":0}\n  byte:u8 = buffer.load(s,z)\n  wide:u64 = int.cast(byte) {"mode":"wrap"}\n  total:u64 = int.add.wrap(x,wide)\n  ret(total)\nend\n'
 rows=[]
 for x in(0,1,2,(1<<63),(1<<64)-1):
  for delta in(0,1):
   raw_state=bytearray(180000);raw_state[0]=delta;raw_state[8:16]=(1).to_bytes(8,"little");raw_state[139280:139288]=(64).to_bytes(8,"little")
   a=A.VM({"probe_model":body},raw_state);b=B.VM({"probe_model":body},raw_state)
   av=a.call("probe_model",[1,x]);bv=b.call("probe_model",[1,x])
   need(av==bv==((x+delta)&((1<<64)-1))and a.calls==b.calls and a.steps==b.steps and a.reads==b.reads and bytes(a.memory)==bytes(b.memory)==bytes(raw_state),"fresh state/arguments/results never cached")
   rows.append(dict(input=x,state_byte=delta,result=av,calls=a.calls,steps=a.steps,reads=a.reads,state=pin(bytes(raw_state))))
 bad=body.replace('z:usize = const() {"value":0}','z:usize = const() {"value":true}')
 rejected=[]
 for m in(A,B):
  try:m.VM({"probe_model":bad},raw_state).call("probe_model",[1,0])
  except AssertionError:rejected.append(True)
  else:rejected.append(False)
 need(rejected==[True,True],"original unsigned type failure preserved")
 mutations=[]
 def reject(label,operation):
  try:operation()
  except AssertionError:mutations.append(dict(name=label,detected=True))
  else:raise AssertionError("lexical mutation not detected "+label)
 rx=Regex(re);pattern=r"ret\((.*)\)";rx.fullmatch(pattern,"ret(x)")
 rx.memo[(pattern,"ret(x)",0)]=re.fullmatch(pattern,"ret(y)")
 reject("wrong cached complete match",rx.proof)
 js=Attributes(json);js.loads('{"value":1}');js.memo['{"value":1}']=types.MappingProxyType({"value":2})
 reject("wrong cached scalar value",js.proof)
 js2=Attributes(json);js2.loads('{"value":1}');js2.memo['{"value":1}']=types.MappingProxyType({"value":True})
 reject("wrong cached scalar exact type",js2.proof)
 return dict(states=rows,original_type_error_preserved=True,mutations=mutations,model_population_removed=0)
def finish():
 rows=[]
 for e in ENGINES:
  m=e["module"];need(m.re is e["regex"]and m.json is e["attributes"]and code_map(m)==e["before"],"exact interpreter code/state hooks retained")
  rp=e["regex"].proof();jp=e["attributes"].proof()
  m.re=e["regex"].original;m.json=e["attributes"].original
  need(m.re is re and m.json is json and code_map(m)==e["before"],"complete original namespace restored")
  rows.append(dict(label=e["label"],module_name=m.__name__,whole_interpreter=pin(e["raw"]),code_objects_before_after={n:pin(marshal.dumps(c))for n,c in e["before"].items()},regex=rp,attributes=jp,all_code_objects_unchanged=True,only_readonly_lexical_namespaces_changed=True,whole_namespace_inverse=True))
 return dict(schema="r47.fp8.owner.exact-lexical-cache-proof.v1",status="PASS_FIXED_BYTES_TOKEN_CACHE_AND_COMPLETE_ORIGINAL_REPARSE",engines=rows,no_state_environment_result_or_branch_cached=True,all_model_loops_assertions_and_populations_unchanged=True)
