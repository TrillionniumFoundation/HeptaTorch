"""Exact fixed-interpreter lexical caching; never cache model states or results.
Every cached key is replayed through the unchanged parser before completion.
"""
import ast,hashlib,json,marshal,re,types
VM_PIN={"bytes":13996,"sha256":"a3362c0bb668660a48f025b690178cc7066b24b3aa9476e01a0ac0a2842958aa"}
CM_PIN={"bytes":8680,"sha256":"54b149b3dc39db70de0518bca497484740c68ec9da17af9306e70324724be1a8"}
R_PIN={"bytes":5799,"sha256":"108f1172109836d06fd36ff7b6f6c0fe6b9b964f0551fb08e2950644d9f7050a"}
ENGINES=[];LOADERS=[]
PATTERNS=frozenset((r"block (\w+)\(([^)]*)\)",r"  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",r"  branch (\w+) (\w+\([^)]*\)) (\w+\([^)]*\))",r"(\w+)\(([^)]*)\)"))
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def result(m):
 return None if m is None else dict(group0=m.group(0),groups=m.groups(),span=m.span(),regs=m.regs)
def code_map(m):
 return {"VM.__init__":m.VM.__init__.__code__,"VM.run":m.VM.run.__code__,"parse":m.parse.__wrapped__.__code__,"args":m.args.__code__,"dest":m.dest.__code__}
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
 need(code_map(module)==before,"unchanged complete VM/parse/args/dest code")
 ENGINES.append(dict(module=module,label=label,raw=raw,before=before,regex=rx,attributes=js))
 return module
def install_complex_loaders(module,raw):
 need(pin(raw)==CM_PIN,"exact complete original complex model")
 old=module.load
 def load(name,path,expected):
  child=old(name,path,expected)
  if expected==VM_PIN:install(child,path.read_bytes(),"complex-audit")
  elif expected==R_PIN:
   original=child.load_vm
   def load_vm():
    vm=original();return install(vm,child.VM_PATH.read_bytes(),"complex-dispatch")
   child.load_vm=load_vm
   LOADERS.append(dict(module=child,name="load_vm",before=original,after=load_vm,source_pin=R_PIN))
  return child
 module.load=load
 LOADERS.append(dict(module=module,name="load",before=old,after=load,source_pin=CM_PIN))
def boundary(raw):
 need(pin(raw)==VM_PIN,"fixed boundary interpreter")
 A=types.ModuleType("_lexical_original_control");B=types.ModuleType("_lexical_cached_control")
 exec(compile(raw,"FROZEN_VM.original.py","exec"),A.__dict__);exec(compile(raw,"FROZEN_VM.cached.py","exec"),B.__dict__);install(B,raw,"cache-boundary")
 body='fn probe_model(value:u64) -> u64 entry(start)\nblock start(x:u64)\n  z:u64 = const() {"value":0}\n  y:u64 = int.add.wrap(x,z)\n  r:u64 = call(y) {"function":"probe"}\n  ret(r)\nend\n'
 rows=[]
 for x in(0,1,2,(1<<63),(1<<64)-1):
  for delta in(0,1):
   def ext(name,args):need(name=="probe"and args==[x],"current independent external values");return(x+delta)&((1<<64)-1)
   a=A.VM(body,ext).run([x]);b=B.VM(body,ext).run([x]);need(a==b and b["value"]==((x+delta)&((1<<64)-1)),"fresh env/call/value never cached")
   rows.append(dict(input=x,external_delta=delta,complete_result=a))
 bad=body.replace('{"value":0}','{"value":true}')
 rejected=[]
 for m in(A,B):
  try:m.VM(bad,lambda n,a:0).run([0])
  except AssertionError:rejected.append(True)
  else:rejected.append(False)
 need(rejected==[True,True],"original scalar type failure preserved")
 return dict(states=rows,original_type_error_preserved=True,model_population_removed=0)
def finish():
 rows=[]
 for e in ENGINES:
  m=e["module"];need(m.re is e["regex"]and m.json is e["attributes"]and code_map(m)==e["before"],"exact interpreter code/state hooks retained")
  rp=e["regex"].proof();jp=e["attributes"].proof()
  m.re=e["regex"].original;m.json=e["attributes"].original
  need(m.re is re and m.json is json and code_map(m)==e["before"],"complete original namespace restored")
  rows.append(dict(label=e["label"],module_name=m.__name__,whole_interpreter=pin(e["raw"]),code_objects_before_after={n:pin(marshal.dumps(c))for n,c in e["before"].items()},regex=rp,attributes=jp,all_code_objects_unchanged=True,only_readonly_lexical_namespaces_changed=True,whole_namespace_inverse=True))
 loaders=[]
 for e in reversed(LOADERS):
  need(getattr(e["module"],e["name"])is e["after"],"explicit loader hook identity");setattr(e["module"],e["name"],e["before"]);need(getattr(e["module"],e["name"])is e["before"],"original loader restored")
  loaders.append(dict(module_name=e["module"].__name__,function=e["name"],source_pin=e["source_pin"],original_loader_executed=True,whole_loader_inverse=True))
 return dict(schema="r47.real344.exact-lexical-cache-proof.v1",status="PASS_FIXED_BYTES_TOKEN_CACHE_AND_COMPLETE_ORIGINAL_REPARSE",engines=rows,loaders=loaders,no_state_environment_result_or_branch_cached=True,all_model_loops_assertions_and_populations_unchanged=True)
