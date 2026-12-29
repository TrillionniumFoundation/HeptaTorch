"""Exact-byte memo for the unchanged original source parser.
No HIA execution, state cache, semantic model, or compiler shortcut.
Every retained key is re-parsed by the original callable before restoration.
"""
import hashlib,time
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
KEYS=("definitions","imports","signatures","exports","calls","functions","blocks","instructions")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def equal(a,b,path=""):
 need(type(a)is type(b),"exact parser field type "+path)
 if type(a)is dict:
  need(list(a)==list(b),"exact ordered dictionary keys "+path)
  for(ka,va),(kb,vb)in zip(a.items(),b.items()):equal(ka,kb,path+"/key");equal(va,vb,path+"/"+str(ka))
 elif type(a)in(list,tuple):
  need(len(a)==len(b),"exact sequence length "+path)
  for i,(x,y)in enumerate(zip(a,b)):equal(x,y,path+"/"+str(i))
 elif type(a)is set:
  need(a==b and tuple(a)==tuple(b),"exact set values and original construction order "+path)
  for x,y in zip(a,b):equal(x,y,path+"/set")
 else:
  need(type(a)in(str,bytes,bytearray,int,bool,type(None))and a==b,"exact scalar parser field "+path)
class ParserMemo:
 def __init__(self,M,raw,max_keys=256,max_input_bytes=268435456,cache_units=True):
  need(type(raw)is bytes and pin(raw)==BUILDER,"entire unchanged original builder")
  need(type(cache_units)is bool,"explicit boolean unit-cache scope")
  self.cache_units=cache_units
  self.M=M;base_original=M.parse_source;self.original=base_original;self.rows={};self.total=0;self.max_keys=max_keys;self.max_bytes=max_input_bytes
  self.calls=self.hits=self.misses=self.bypasses=0;self.original_cpu_ns=self.clone_cpu_ns=0;self.closed=False
  need(self.original.__globals__ is M.__dict__ and self.original.__name__=="parse_source","original module parser binding")
  self.original_code=self.original.__code__;self.state=self.global_state()
  def dispatch(*args,**kwargs):
   self.calls+=1
   canonical=False;raw_value=None;unit=False
   if len(args)==1 and (not kwargs or set(kwargs)=={"unit"}):raw_value=args[0];unit=kwargs.get("unit",False);canonical=True
   elif len(args)==2 and not kwargs:raw_value,unit=args;canonical=True
   if self.closed or not canonical or type(raw_value)is not bytes or type(unit)is not bool or (unit and not self.cache_units) or self.global_state()!=self.state:
    self.bypasses+=1;return self.original(*args,**kwargs)
   key=(raw_value,unit)
   if key in self.rows:
    self.hits+=1;t=time.process_time_ns();result=self.thaw(self.rows[key]["template"]);self.clone_cpu_ns+=time.process_time_ns()-t;return result
   self.misses+=1;t=time.process_time_ns()
   result=self.original(*args,**kwargs);self.original_cpu_ns+=time.process_time_ns()-t
   if len(self.rows)<self.max_keys and self.total+len(raw_value)<=self.max_bytes:
    template=self.freeze(result);fresh=self.thaw(template);equal(result,fresh)
    self.rows[key]=dict(template=template);self.total+=len(raw_value)
   return result
  self.dispatch=dispatch;M.parse_source=dispatch
 def global_state(self):
  M=self.M
  simple=(M.NAME,M.HEADER.pattern,M.HEADER.flags,M.CALL.pattern,M.CALL.flags,M.re.M)
  return(tuple((type(x),x)for x in simple),type(M.HEADER),type(M.CALL),type(M.LIMITS),
   tuple((type(k),k,type(v),v)for k,v in M.LIMITS.items()),
   M.require,M.require.__code__,M.signature,M.signature.__code__,M.re,
   M.re.match,M.re.fullmatch,M.re.findall,self.original.__code__)
 def freeze(self,p):
  need(type(p)is dict and tuple(p)==KEYS,"all original parser fields retained")
  for field in("definitions","imports","signatures","calls"):need(type(p[field])is dict,"original dictionary field")
  need(type(p["exports"])is list and all(type(n)is str for n in p["exports"]),"original ordered exports")
  need(all(type(p[k])is int for k in("functions","blocks","instructions")),"original integer counts")
  defs=tuple(p["definitions"].items());sigs=tuple(p["signatures"].items());imports=tuple(p["imports"])
  for n,b in defs:need(type(n)is str and type(b)is bytes,"entire immutable definition")
  for n,s in sigs:
   need(type(n)is str and type(s)is tuple and len(s)==3,"exact immutable signature")
   need(all(type(x)is tuple and all(type(y)is bytes for y in x)for x in s),"all original signature fields")
  for n in imports:need(p["imports"][n]is p["signatures"][n],"original import signature alias")
  need(tuple(p["calls"])==tuple(p["definitions"]),"all original ordered call rows")
  targets=tuple((n,tuple(self.M.CALL.findall(b)))for n,b in defs)
  for n,seq in targets:
   need(type(p["calls"][n])is set and all(type(x)is bytes for x in seq),"original set and complete target bytes")
   need(p["calls"][n]=={x.decode("ascii")for x in seq}and tuple(p["calls"][n])==tuple({x.decode("ascii")for x in seq}),"exact original call-set insertion history")
  return(defs,imports,sigs,tuple(p["exports"]),targets,p["functions"],p["blocks"],p["instructions"])
 def thaw(self,t):
  defs,imports,sigs,exports,targets,functions,blocks,instructions=t;signatures=dict(sigs)
  return dict(definitions=dict(defs),imports={n:signatures[n]for n in imports},signatures=signatures,
   exports=list(exports),calls={n:{target.decode("ascii")for target in seq}for n,seq in targets},
   functions=functions,blocks=blocks,instructions=instructions)
 def restore(self):
  need(self.M.parse_source is self.dispatch,"only declared temporary parser binding")
  self.M.parse_source=self.original;self.closed=True
  need(self.M.parse_source is self.original and self.original.__code__ is self.original_code,"complete original parser restored")
 def seal(self):
  rows=[];t=time.process_time_ns()
  try:
   need(self.M.parse_source is self.dispatch and self.global_state()==self.state,"entire original parser dependency state retained")
   for(raw,unit),r in self.rows.items():
    actual=self.original(raw,unit);fresh=self.thaw(r["template"]);equal(actual,fresh)
    need(self.freeze(actual)==r["template"],"every complete immutable template rebuilt with the original callable")
    rows.append(dict(input=pin(raw),unit=unit,functions=actual["functions"],blocks=actual["blocks"],instructions=actual["instructions"],
     all_fields_types_values_orders_equal=True,complete_original_reparse=True))
   need(self.global_state()==self.state,"all original parser globals unchanged after every reparse")
  finally:self.restore()
  return dict(schema="r47.fp8-query8106.preparation-parser-memo.v2",builder=BUILDER,
   calls=self.calls,hits=self.hits,misses=self.misses,bypasses=self.bypasses,keys=len(rows),input_bytes=self.total,
   maximum_keys=self.max_keys,maximum_input_bytes=self.max_bytes,cache_units=self.cache_units,original_parse_cpu_ns=self.original_cpu_ns,
   fresh_container_cpu_ns=self.clone_cpu_ns,seal_original_reparse_cpu_ns=time.process_time_ns()-t,complete_original_rows=rows,
   all_input_keys_complete_bytes_and_strict_bool=True,failures_not_cached=True,all_original_global_dependencies_checked=True,
   all_returned_mutable_containers_independent=True,call_set_original_target_order_retained=True,original_callable_restored=True,
   SOURCE_or_HIA_executed=False)
def boundary(M,raw):
 original=M.parse_source
 a=b"hia-asm.v1 hepta.hia.program.v8 memo_boundary\nfn f(x:u64) -> (u64) effects() entry(b0)\nblock b0(x:u64)\n  ret(x)\nend\n"
 u=b"hia-asm.v1 hepta.hia.program.v8 memo_boundary\nexports(f)\nfn h(x:u64) -> (u64) effects() external()\nfn f(x:u64) -> (u64) effects() entry(b0)\nblock b0(x:u64)\n  y:u64 = call(x) {\"function\":\"h\"}\n  z:u64 = call(y) {\"function\":\"h\"}\n  ret(z)\nend\n"
 rows=[
 ("aggregate",(a,),{}),("unit",(u,),{"unit":True}),("duplicate_hit",(u,True),{}),
 ("raw_keyword",(),{"raw":a}),("bytearray_bypass",(bytearray(a),),{}),("integer_unit_bypass",(u,1),{}),
 ("invalid_header",(b"broken"+a,),{}),("exports_flag",(u,),{}),("duplicate_export",(u.replace(b"exports(f)",b"exports(f,f)"),True),{}),
 ("unknown_callee",(u.replace(b'{"function":"h"}',b'{"function":"missing"}'),True),{}),
 ("malformed_call",(u.replace(b'{"function":"h"}',b'{"callee":"h"}'),True),{}),
 ("duplicate_definition",(a+a[a.index(b"fn f"):],),{}),
 ("unexpected_keyword",(a,),{"other":False}),("missing_argument",(),{}),("excess_argument",(a,False,False),{})]
 def run(fn,args,kwargs):
  try:return dict(kind="value",value=fn(*args,**kwargs))
  except BaseException as e:return dict(kind="error",class_name=type(e).__name__,message=str(e))
 expected=[run(original,args,kw)for _,args,kw in rows];memo=ParserMemo(M,raw);results=[]
 try:
  for(n,args,kw),want in zip(rows,expected):
   got=run(M.parse_source,args,kw);equal(got,want);results.append(dict(name=n,kind=got["kind"],complete_types_values_error_equal=True))
  first=M.parse_source(u,unit=True);first["definitions"]["f"]=b"caller mutation";first["calls"]["f"].add("caller_mutation")
  first["exports"].append("caller_mutation");first["imports"]["h"]=((),(),());first["functions"]=999
  second=M.parse_source(u,unit=True);equal(second,original(u,True))
  need(second["imports"]["h"]is second["signatures"]["h"],"original immutable signature sharing")
  results.append(dict(name="all_mutable_return_fields_isolated",kind="value",complete_types_values_error_equal=True))
  old_multiline=M.re.M
  try:
   M.re.M=0;before_bypasses=memo.bypasses
   want=run(original,(u,),{"unit":True});got=run(M.parse_source,(u,),{"unit":True})
   equal(got,want)
   need(got["kind"]=="error"and memo.bypasses==before_bypasses+1,"changed complete re.M dependency uses original parser error")
   results.append(dict(name="warm_key_changed_re_M_uses_original_error",kind="error",complete_types_values_error_equal=True,original_parser_bypass=True))
  finally:M.re.M=old_multiline
  proof=memo.seal()
 except BaseException:
  if not memo.closed:memo.restore()
  raise
 need(M.parse_source is original,"original boundary parser restored")
 return dict(schema="r47.fp8-query8106.preparation-parser-boundary.v2",controls=results,actual_controls=len(results),memo=proof,
  no_HIA_semantic_model_or_native_executed=True)

def aggregate_scope_boundary(M,raw):
 original=M.parse_source
 a=b"hia-asm.v1 hepta.hia.program.v8 memo_aggregate_scope\nfn f(x:u64) -> (u64) effects() entry(b0)\nblock b0(x:u64)\n  ret(x)\nend\n"
 u=b"hia-asm.v1 hepta.hia.program.v8 memo_unit_scope\nexports(f)\nfn f(x:u64) -> (u64) effects() entry(b0)\nblock b0(x:u64)\n  ret(x)\nend\n"
 expected_a=original(a);expected_u=original(u,True);memo=ParserMemo(M,raw,cache_units=False)
 try:
  equal(M.parse_source(u,True),expected_u);equal(M.parse_source(u,unit=True),expected_u)
  equal(M.parse_source(a),expected_a);equal(M.parse_source(a),expected_a)
  need(memo.calls==4 and memo.hits==1 and memo.misses==1 and memo.bypasses==2,"only aggregate may reuse original parse")
  need(len(memo.rows)==1 and all(unit is False for _,unit in memo.rows),"no unit template retained")
  proof=memo.seal()
 except BaseException:
  if not memo.closed:memo.restore()
  raise
 need(M.parse_source is original,"aggregate-only boundary restores complete original callable")
 return dict(schema="r47.f32-view.aggregate-only-parser-scope.v1",original_calls=4,aggregate_reuse_positive=1,unit_original_bypasses=2,all_fields_and_original_signatures_exact=True,memo=proof,no_HIA_or_source_or_native_executed=True)
